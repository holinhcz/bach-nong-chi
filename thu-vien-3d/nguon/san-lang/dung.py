"""Blender 4.3+   blender -b --factory-startup -P nguon/dung.py"""
import bpy, random
from math import *
from mathutils import Vector as V
from pathlib import Path
from functools import lru_cache
out=Path(__file__).resolve().parent.parent
for folder in ['tep','anh']: (out/folder).mkdir(exist_ok=True)
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
rng=random.Random(24)
rand=rng.uniform
def reset():
    global verts,faces,colors,attrs,materials
    bpy.ops.wm.read_factory_settings(use_empty=True)
    verts=[];faces=[];colors=[];attrs=[];materials={}
    for name,rough,metal in [('Thô',.84,0),('Gỗ',.59,0),('Sắt',.37,.63),('Men',.23,0),('Nước',.12,.2)]:
        m=bpy.data.materials.new(name);m.use_nodes=True
        tree=m.node_tree; bs=tree.nodes.get('Principled BSDF')
        c=tree.nodes.new('ShaderNodeVertexColor');c.layer_name='Color';c.location=(-520,180)
        tree.links.new(c.outputs[0],bs.inputs[0])
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Metallic'].default_value=metal
        materials[name]=m
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
@lru_cache(None)
def rgb(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def vert(p,c,f=1):
    verts.append(V(p));colors.append(tuple(min(1,x*f) for x in rgb(c))+(1,));return len(verts)-1
def face(ids,m=0,s=False):
    faces.append(tuple(ids));attrs.append((m,s))
def finish(name,origin=(0,0,0)):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([p-V(origin) for p in verts],[],faces)
    if mesh.validate():raise ValueError(name)
    col=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='POINT')
    for a,b in zip(col.data,colors):a.color=b
    mats=sorted(set(a for a,b in attrs))
    for i in mats:mesh.materials.append(list(materials.values())[i])
    for p,(m,s) in zip(mesh.polygons,attrs):p.material_index=mats.index(m);p.use_smooth=s
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);ob.location=origin
    verts.clear();colors.clear();faces.clear();attrs.clear()
    return ob
def basis(axis):
    w=V(axis).normalized()
    u=(Z if abs(w.z)<.98 else X).cross(w).normalized()
    return u,w.cross(u),w
def bridge(a,b,m,s=True,loop=True):
    for i in range(len(a) if loop else len(a)-1):
        j=(i+1)%len(a)
        face([a[i],a[j],b[j],b[i]],m,s)
def lathe(o,profile,c,m=0,n=24,axis=Z,cap=True,loop=False,smooth=True):
    u,v,w=basis(axis)
    rings=[]
    for j,(r,h,*rest) in enumerate(profile):
        color=rest[0] if rest else c
        ring=[]
        for i in range(n):
            a=tau*i/n
            ring.append(vert(V(o)+h*w+r*(cos(a)*u+sin(a)*v),color,1+.025*sin(3*a+2*h)+.015*cos(5*a)))
        if rings:bridge(rings[-1],ring,m,smooth)
        rings.append(ring)
    if loop:bridge(rings[-1],rings[0],m,smooth)
    elif cap:face(rings[0][::-1],m);face(rings[-1],m)
def rod(a,b,r,c,m=0,n=12,r2=None):
    d=V(b)-V(a)
    lathe(a,[(r,0),(r if r2 is None else r2,d.length)],c,m,n,d)
def ring(o,R,r,c,m=0,n=32,axis=Z,k=6):
    lathe(o,[(R+r*cos(i*tau/k),r*sin(i*tau/k)) for i in range(k)],c,m,n,axis,loop=True)
def pipe(path,r,c,m=0,n=8):
    points=list(map(V,path));rows=[]
    for i,p in enumerate(points):
        d=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        if i==0:u,v,_=basis(d)
        else:v=d.cross(u).normalized();u=v.cross(d)
        row=[vert(p+r*(u*cos(tau*j/n)+v*sin(tau*j/n)),c) for j in range(n)]
        if i:bridge(rows[-1],row,m)
        rows.append(row)
    face(rows[0][::-1],m);face(rows[-1],m)
wood=['92552f','995d36','a76939','aa6733','94502c','ab7041','af7140']
pick=rng.choice
dark='61381f'; iron='42403a'; gold='bc893e'; hemp='c39456'; straw='e5bb73'
def beam(a,b,width,depth,c=None,m=1,bevel=.007,grain=True):
    if not c:c=pick(wood)
    a=V(a);b=V(b);u,v,w=basis(b-a)
    x=width/2;y=depth/2;d=min(x*.36,y*.36,bevel,(b-a).length*.18)
    rows=[]
    for p,t in ((a,d*.6),(a+w*d,0),(b-w*d,0),(b,d*.6)):
        l=x-t;h=y-t
        row=[vert(p+u*i+v*j,c,rand(.9,1.09)) for i,j in [(l,-h+d),(l,h-d),(l-d,h),(-l+d,h),(-l,h-d),(-l,-h+d),(-l+d,-h),(l-d,-h)]]
        if rows:bridge(rows[-1],row,m,False)
        rows.append(row)
    face(rows[0][::-1],m);face(rows[-1],m)
    if m!=1 or not grain:return
    for side,across,A,B in [(u,v,x,y),(-u,v,x,y),(v,u,y,x),(-v,u,y,x)]:
        for i in range(3):
            start=rand(.07,.65);length=rand(.09,.92-start)
            p=a+(b-a)*start+side*(A+.00045)+across*rand(-.66,.66)*B
            q=(b-a)*length;g=across*rand(.018,.065)*B
            f=pick([.63,.76,1.24])
            ids=[vert(k,c,f) for k in (p,p+q*.43+g,p+q+g,p+q*.34-g)]
            if across.cross(q).dot(side)<0:ids.reverse()
            face(ids,1)
def block(center,size,c=None,m=1,**kw):
    x,y,z=size;v=V(center)
    if x>=max(y,z):beam(v-X*x/2,v+X*x/2,y,z,c,m,**kw)
    elif y>=z:beam(v-Y*y/2,v+Y*y/2,x,z,c,m,**kw)
    else:beam(v-Z*z/2,v+Z*z/2,y,x,c,m,**kw)
def bolt(pos,axis,r=.016):
    rod(pos,V(pos)+V(axis)*r*.6,r,iron,2,8,r*.82)

def jar():
    clay='b6683e';teal='28625d';light='539381';cream='f3d89b';ink='183f39'
    profile=[(.174,0,'753a24'),(.201,.008),(.206,.029),(.2,.046),(.22,.06),(.258,.105),
      (.286,.156,'633725'),(.322,.23,'7b3e25'),(.357,.328,'924929'),(.381,.43,'a15a2f'),
      (.392,.53,'a75e37'),(.39,.613,'96512d'),(.383,.66,'723921'),(.38,.67,ink),
      (.372,.707,teal),(.358,.749,light),(.34,.787,teal),(.318,.819,ink),(.289,.85,'944823'),
      (.252,.876,'a66033'),(.216,.892,'734029'),(.21,.905,ink),(.21,.935,teal),(.225,.94,light),
      (.228,.954,teal),(.222,.966,teal),(.198,.966,'995733'),(.187,.956),
      (.184,.912,'572b1d'),(.19,.879,'4b2b1c')]
    profile += [(r-.024,z,'69301e') for r,z,*_ in profile[17:3:-1]]
    profile += [(.157,.052,'44271e')]
    lathe((0,0,0),profile,clay,3,64)
    for r,z,t,c in [(.206,.035,.005,dark),(.282,.15,.004,gold),(.289,.164,.003,cream),(.382,.663,.008,ink),(.379,.677,.004,cream),(.324,.814,.005,cream),(.312,.829,.005,ink),(.29,.85,.004,gold),(.213,.915,.005,cream),(.393,.55,.002,'b77440'),(.392,.562,.002,'bc7442')]:
        ring((0,0,z),r,t,c,3,64)
    # Inlaid lotus petals on the shoulder
    def on(a,z,extra=.002):
        for (r,h,*_),(b,k,*_) in zip(profile[12:18],profile[13:19]):
            if h<=z<=k:
                R=r+(b-r)*(z-h)/(k-h)+extra
                return (R*cos(a),R*sin(a),z)
    for i in range(24):
        a=i*tau/24
        for da,h,w,tilt,c in [(0,.101,.044,0,cream),(-.041,.065,.026,-.06,'e8b065'),(.041,.065,.026,.06,'e8b065')]:
            last=None
            for k in range(6):
                t=k/5;z=.691+h*t;mid=a+da+tilt*t;dx=w*(.06+sin(pi*t)**1.4)
                ids=[vert(on(mid+d,z,.003),c) for d in (-dx,dx)]
                if last:bridge(last,ids,3,False,False)
                last=ids
        rod(on(a+pi/24,.78,0),on(a+pi/24,.78,.004),.008,cream,3,8)
    for s in (-1,1):
        pipe([(s*(.225+.112*sin(pi*k/14)+.082*k/14),.008,.851+.027*cos(pi*k/14)-.006*k/14) for k in range(15)],.019,'6d351e',3,10)
    finish('Lu gốm • sen vàng')
    lathe((0,0,0),[(.175,.933),(.182,.941),(.182,.964),(.224,.968),(.23,.976,ink),
          (.226,.99,teal),(.214,.997,light),(.19,1.013),(.156,1.031,light),(.11,1.048),(.052,1.06,ink),
          (.045,1.07),(.031,1.08),(.034,1.103),(.048,1.119),(.049,1.13,light),(.04,1.143),(.022,1.15)],teal,3,64)
    for r,z in [(.221,.993),(.182,1.019),(.171,1.024),(.051,1.062),(.048,1.122)]:ring((0,0,z),r,.0036,cream,3,56)
    finish('Nắp lu', (0,0,.967))

def sack(x,y,z,h,c,j):
    # Bulging woven sacks with a gathered neck and two dyed bands
    n=32;px=rand(-.04,.04);py=rand(-.03,.03);last=None
    for t,r,shade in [(0,.73,.58),(.036,.92,.81),(.12,.98,.95),(.26,1,1),(.47,.985,1),(.63,.96,1),(.75,.92,.97),(.84,.78,.96),(.91,.44,.92),(.95,.19,.7),(1,.21,1),(1.046,.34,.9),(1.055,.21,.68)]:
        row=[]
        for i in range(n):
            a=tau*i/n;u=r*(1+(.026+.1*t**5)*sin(7*a+j+t*3)+.02*cos(5*a+t))
            row.append(vert((x+px*t+.308*u*cos(a),y+py*t+.258*u*sin(a),z+h*(t+min(t,1)*.012*cos(a*6+j))),c,shade*rand(.85,1.12)))
        if last:
            for i in range(n):
                ix=[last[i-1],last[i],row[i],row[i-1]]
                if (i+j)%16 in [7,9,10] and t<=.95:
                    ix=[vert(verts[k],('447568' if j%3 else 'a44529'),shade) for k in ix]
                face(ix,0,True)
        else:face(row[::-1])
        last=row
    face(row)
    for k in range(3):ring((x+px,y+py,z+h*.964+.009*k),.058,.008,hemp,0,14)
    pipe([(x+px,y+py-.052,z+h*.97),(x+px+.07,y+py-.106,z+h*.918),(x+px+.09,y+py-.212,z+h*.84)],.007,hemp,0,6)
    finish('Bao lúa %02d'%(j+1),(x,y,z))
def cart():
    # axle along Y, drawbars facing +X
    ax=-.21;H=.687
    for j in range(8):block((-.1,(j-3.5)*.15,.878),(2.06,.146,.054))
    for j in [-.96,ax,.77]:block((j,0,.808),(.105,1.31,.088),dark)
    rod((ax,-.95,H),(ax,.95,H),.064,iron,2)
    for s in [-1,1]:
        block((-.12,.46*s,.726),(2.22,.102,.111),dark)
        for j in [-1.04,-.12,.84]:
            block((j,.616*s,1.178),(.074,.078,.685))
            block((j,.616*s,1.48),(.081,.084,.043),iron,2)
            for z in [.954,1.166,1.40]:bolt((j,s*.655,z),Y*s)
            for z in [.92,.94,.96,.98]:ring((j,s*.616,z),.05,.01,hemp,0,10)
        for z in [.968,1.175,1.414]:
            block((-.095,.563*s,z),(2.176,.06,.092))
        for x in [-1.076,.877]:
            for z in [.975,1.191,1.405]:bolt((x,s*.56,z),X*(-1 if x<0 else 1))
        pts=[(.6,.46*s,.72),(1.21,.447*s,.748),(1.95,.402*s,.828),(2.64,.382*s,.97),(3.057,.38*s,1.025)]
        for a,b in zip(pts,pts[1:]):beam(V(a)-.014*X,V(b)+.014*X,.074,.086,'a06334')
        for x in [1.13,2.794,2.93]:
            z=.744 if x<2 else .97+(x-2.64)*.132
            for k in range(4):ring((x+.015*k,(.449 if x<2 else .38)*s,z+.002*k),.05,.009,hemp if x>2 else iron,0,10,(1,0,.13))
        for k in range(4):ring((2.86,s*(.35+.022*k),1.063),.051,.012,hemp,0,10,Y)
    for x in (-1.099,.9):
        for z in [.972,1.19,1.403]:block((x,0,z),(.055,1.20,.086))
    # Curved yoke, iron end collars and a resting leg
    pipe([(2.86,i*.075,1.069+.144*max(0,cos(pi*i/7))**2) for i in range(-9,10)],.05,'814224',1,12)
    for s in [-1,1]:
        rod((2.86,s*.61,1.069),(2.86,s*.66,1.069),.054,iron,2)
        rod((2.86,s*.602,1.06),(2.86,s*.565,.86),.022,dark,1)
    block((1.17,0,.743),(.09,.987,.079))
    finish('Xe bò • sàn và càng')
    beam((1.12,0,.716),(1.34,0,.044),.077,.08,dark)
    block((1.34,0,.027),(.142,.27,.054),dark,grain=False)
    block((1.185,0,.688),(.116,.107,.089),iron,2)
    finish('Chân chống',(1.12,0,.716))
    for s in [-1,1]:
        o=V((ax,s*.806,H))
        lathe(o,[(.569,-.043),(.579,-.055),(.665,-.055),(.674,-.045),(.674,.045),(.665,.055),(.579,.055),(.569,.043)],'91502a',1,48,Y,loop=True)
        lathe(o,[(.67,-.054),(.687,-.047),(.687,.047),(.67,.054)],iron,2,48,Y,loop=True)
        for i in range(14):
            a=i*tau/14;u=V((cos(a),0,sin(a)))
            beam(o+.1*u,o+.591*u,.05,.055)
            bolt(o+.623*u+Y*s*.055,Y*s,.014)
        lathe(o,[(.117,-.154),(.136,-.131),(.14,-.075),(.149,0),(.137,.074),(.132,.124),(.119,.142)],'743d21',1,24,Y)
        for j in [-1,1]:
            rod(o+j*.079*Y,o+j*.112*Y,.14,iron,2,24)
        rod(o+.13*s*Y,o+.172*s*Y,.088,iron,2)
        rod(o+.171*s*Y,o+.189*s*Y,.051,gold,2,8)
        finish('Bánh '+('trái' if s==1 else 'phải'),o)
    for i in range(6):
        sack(-.746+(i%3)*.635,(-.253 if i<3 else .253),.905,[.75,.84,.708,.82,.765,.881][i],pick(['d3ae72','c39b60','e4c38c','dcc195']),i)

def wedge(R,r,a,b,z,h,c,d=.006):
    # Tapered masonry block with bevels on the top and bottom
    prev=None
    for H,inset in [(z,d),(z+d,0),(z+h-d,0),(z+h,d)]:
        ids=[]
        for radius,j in [(R-inset,1),(r+inset,-1)]:
            for i in (range(4) if j>0 else range(3,-1,-1)):
                t=a+inset/R+(b-a-2*inset/R)*i/3
                ids.append(vert((radius*cos(t),radius*sin(t),H),c,rand(.81,1.12)))
        if prev:bridge(prev,ids,0,False)
        else:face(ids[::-1])
        prev=ids
    face(ids)
def well():
    lathe((0,0,0),[(.735,.001),(.735,.725),(.601,.725),(.601,.001)],'867562',0,64,loop=True)
    for j in range(7):
        n=18
        for i in range(n):
            a=(i+.5*(j%2))*tau/n
            c=pick(['98462d','ae5839','b85d39','b96a49','934529','bd6744','a34d28','b26137'])
            if j<2 and rand(0,1)<.42:c=pick(['686139','7d6a43','796749'])
            wedge(.763+rand(-.01,.01),.582,a+.005,a+tau/n-.005,j*.103,.1,c)
    for i in range(14):
        a=i*tau/14
        wedge(.817,.548,a,a+tau/14,.721,.122,pick(['a39b7d','b4ac92','c1b392','b9a98b']),.012)
    finish('Giếng • gạch nung và đá')
    rod((0,0,.183),(0,0,.196),.603,'215156',4,48)
    for r in [.125,.21,.235,.437]:ring((0,0,.196),r,.0022,'43736c',4,40)
    finish('Mặt nước',(0,0,.196))
    for s in [-1,1]:
        x=s*.893
        block((x,0,.15),(.254,.305,.3),'79725e',0,bevel=.02)
        block((x,0,.314),(.26,.31,.066),'a99d82',0,bevel=.012)
        block((x,0,1.506),(.16,.173,2.38),'7b4425',bevel=.012)
        for z in [.39,1.53,1.84,2.09]:
            block((x,0,z),(.173,.188,.052),iron,2)
            bolt((x,-.094,z),-Y,.019)
        block((x,0,2.237),(.12,1.82,.123))
        for t in [-1,1]:
            beam((x,0,1.876),(x,t*.588,2.22),.075,.096,dark)
            beam((x,t*.91,2.19),(x,0,2.811),.096,.114)
            bolt((x+s*.081,t*.017,2.24),s*X,.026)
    for s in [-1,1]:block((0,s*.79,2.233),(2.427,.109,.121),dark)
    block((0,0,2.733),(2.47,.136,.171),dark)
    finish('Khung gỗ lim')
    rod((-1.097,0,1.68),(1.184,0,1.68),.082,'804223',1,24)
    for s in [-1,1]:
        for x in [.724,.989]:rod((s*x,0,1.68),(s*(x+.06),0,1.68),.113,iron,2,20)
        rod((s*.241,0,1.68),(s*.28,0,1.68),.136,dark,1,24)
    for i in range(22):ring((-.219+.0208*i,0,1.68),.091,.011,pick([hemp,'c69758','b48448']),0,20,X)
    beam((1.15,-.014,1.714),(1.15,-.172,1.375),.065,.063,dark)
    bolt((1.184,0,1.68),X,.035)
    rod((1.115,-.162,1.403),(1.397,-.162,1.403),.023,iron,2)
    rod((1.208,-.162,1.403),(1.38,-.162,1.403),.041,'a56431',1)
    finish('Trục cuốn và tay quay',(0,0,1.68))
    rod((0,-.093,1.69),(0,-.093,1.15),.011,hemp,0,8)
    for i in range(5):ring((0,-.093,1.158+.011*i),.019,.006,hemp,0,10)
    finish('Dây gầu',(0,-.093,1.68))
    for j in range(12):
        a=j*tau/12
        r1=.124;r2=.157
        rows=[]
        for r,h in [(r1,.727),(r2,.998),(r2-.015,.998),(r1-.015,.727)]:
            rows.extend([(r*cos(t),r*sin(t)-.093,h) for t in (a+.006,a+tau/12-.006)])
        color=pick(wood)
        ids=[vert(p,color) for p in rows]
        for k in [(0,1,3,2),(2,3,5,4),(4,5,7,6),(6,7,1,0),(0,2,4,6),(1,7,5,3)]:face([ids[i] for i in k],1)
    rod((0,-.093,.727),(0,-.093,.745),.12,dark,1)
    for z,r in [(.756,.127),(.963,.154)]:
        lathe((0,-.093,z),[(r-.007,0),(r+.003,0),(r+.007,.025),(r-.004,.025)],iron,2,12,loop=True)
    pipe([(.16*cos(pi*i/16),-.093,.97+.182*sin(pi*i/16)) for i in range(17)],.008,iron,2)
    for s in [-1,1]:bolt((s*.152,-.093,.97),s*X,.018)
    finish('Gầu gỗ',(0,-.093,1.152))
    # Layered rolled clay tiles
    for s in [-1,1]:
        for i in range(9):
            x=(i-4)*.28
            beam((x,0,2.847),(x,s*.977,2.178),.279,.056,'6b3420',1,grain=False)
        for i in range(18):
            x=(i-8.5)*.142
            for j in range(6):
                c=pick(['ab492c','b9502a','c56037','ce6539','b44e2a','b85733','bd502b'])
                a=-.021+j*.166; b=a+.198
                # curved channel, closed edges
                rows=[]
                for t,offset in [(a,-.028),(b,-.028),(b,0),(a,0)]:
                    row=[]
                    for k in range(7):
                        f=k/3-1
                        row.append(vert((x+s*f*.071,s*t,2.89-.68*t+.035*f*f+(t-a)*.126+offset),c,1-.17*f*f))
                    rows.append(row)
                for k in range(4):bridge(rows[k],rows[k-1],0,False,False)
                face([row[0] for row in rows[::-1]],0);face([row[-1] for row in rows],0)
        for i in range(19):
            x=(i-9)*.142
            rod((x,-s*.012,2.92),(x,s*1.014,2.25),.026,'aa4929',0,8,.032)
    rod((-1.31,0,2.92),(1.31,0,2.92),.084,'8b351f',0,16)
    for j in range(-6,7):ring((j*.207,0,2.92),.086,.013,'c1653a',0,14,X)
    for s in [-1,1]:
        pipe([(s*1.195,0,2.938),(s*1.304,0,2.967),(s*1.395,0,3.059)],.063,'9f4127',0,10)
    finish('Mái ngói âm dương',(0,0,2.8))

def render(name,view,width,center):
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=40
    scene.cycles.use_denoising=False
    scene.render.resolution_x=1000;scene.render.resolution_y=850
    if name=='san-lang':
        scene.render.resolution_x=1650
        scene.render.resolution_y=950
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new("Studio");scene.world.use_nodes=True
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.78,.83,.92,1)
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.68
    for loc,size,power,color in [((-3,-4,6),4,670,(1,.88,.72)),((3,2.5,5),3,600,(1,.95,.86)),((4,-2,2.7),3,180,(.83,.91,1))]:
        bpy.ops.object.light_add(type='AREA',location=loc)
        ob=bpy.context.object;ob.rotation_euler=(V((0,0,1))-V(loc)).to_track_quat('-Z','Y').to_euler()
        ob.data.shape='DISK';ob.data.size=size;ob.data.energy=power;ob.data.color=color
    bpy.ops.object.camera_add(location=V(center)+V(view))
    cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=width
    cam.rotation_euler=(-V(view)).to_track_quat('-Z','Y').to_euler();scene.camera=cam
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001))
    floor=bpy.context.object;mat=bpy.data.materials.new("Nền");mat.diffuse_color=(.69,.658,.565,1);floor.data.materials.append(mat)
    scene.render.filepath=str(out/'anh'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def build(name,fn,view,width,center):
    reset();rng.seed(170);fn();bpy.context.view_layer.update()
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.shading.color_type='VERTEX'
            space.region_3d.view_location=center;space.region_3d.view_distance=width*1.1
            space.region_3d.view_rotation=(-V(view)).to_track_quat('-Z','Y')
    parts=list(bpy.context.scene.objects)
    root=bpy.data.objects.new(name,None)
    bpy.context.collection.objects.link(root)
    root.empty_display_size=.1
    for part in parts:part.parent=root
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'tep'/(name+'.blend')),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(out/'tep'/(name+'.glb')),export_format='GLB',export_animations=False,export_vertex_color='MATERIAL')
    render(name,view,width,center)
build('lu-co-nap',jar,(2,-7,2.8),1.65,(0,0,.55))
build('xe-bo-cho-lua',cart,(4.5,-8,3.65),4.95,(.78,0,.94))
build('gieng-lang',well,(4,-8,2.7),4.31,(0,0,1.565))

def courtyard():
    reset()
    right=V((2,1,0)).normalized()
    back=Z.cross(right)
    for fn,x,y in [(cart,-2.12,-.6),(jar,-.06,2.10),(well,1.84,.95)]:
        old=set(bpy.context.scene.objects)
        fn()
        for ob in set(bpy.context.scene.objects)-old:ob.location+=x*right+y*back
    render('san-lang',(4,-8,3.5),7.87,(0,0,1.575))
courtyard()
