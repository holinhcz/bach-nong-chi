"""Run vat_lieu.py first, then blender -b --factory-startup -P dung.py"""
import bpy, random, sys, json, os
from math import *
from mathutils import Vector as V
from pathlib import Path
here=Path(__file__).resolve().parent
lib=here.parent.parent
for sub in ('tep','anh'): (lib/sub).mkdir(exist_ok=True)
renders=Path(os.getenv('RENDERS',str(here/'renders')))
renders.mkdir(exist_ok=True)
rng=random.Random()
U=rng.uniform
pick=rng.choice
X,Y,Z=map(V,((1,0,0),(0,1,0),(0,0,1)))
go='go';mud='dat';weave='phen';leaf='tranh'
dark='52321f';aged='754726';gold='c39350';rope='bd935b';red='904128';metal='393630';jade='38685e';stone='938574'
F=.18
def init(k):
    global mats,vs,fs,ms,uvs,blocks
    rng.seed(826+k)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.scene.unit_settings.system='METRIC'
    vs=[];fs=[];ms=[];uvs=[];mats={};blocks=[]
def mat(key):
    if key in mats:return mats[key]
    m=bpy.data.materials.new(key);m.use_nodes=True
    tree=m.node_tree;bs=tree.nodes.get('Principled BSDF')
    if key in (go,mud,weave,leaf):
        node=tree.nodes.new('ShaderNodeTexImage');node.location=(-610,240)
        node.image=bpy.data.images.load(str(here/(key+'.jpg')))
        node.image.pack()
        tree.links.new(node.outputs[0],bs.inputs[0])
    else:
        color=tuple((int(key[i:i+2],16)/255.)**2.2 for i in (0,2,4))+(1,)
        bs.inputs[0].default_value=color
        m.diffuse_color=color
    bs.inputs['Roughness'].default_value=.27 if key in (jade,'ae5e37','eee3c7') else .46 if key==metal else .86
    if key==metal:bs.inputs['Metallic'].default_value=.62
    mats[key]=m
    return m
def face(points,c,uv=None,smooth=False):
    i=len(vs)
    vs.extend(points)
    fs.append(tuple(range(i,len(vs))))
    ms.append((c,smooth))
    if uv is None:uv=([(0,0),(1,0),(1,1),(0,1)] if len(points)==4 else [(0.,0.)]*len(points))
    uvs.extend(uv)
def finish(name,origin=(0,0,0)):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([V(v)-V(origin) for v in vs],[],fs)
    if mesh.validate():raise RuntimeError(name)
    palette=list(dict.fromkeys(c for c,s in ms))
    for key in palette:mesh.materials.append(mat(key))
    for p,(key,smo) in zip(mesh.polygons,ms):p.material_index=palette.index(key);p.use_smooth=smo
    layer=mesh.uv_layers.new(name='UVMap')
    for l,uv in zip(layer.data,uvs):l.uv=uv
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);obj.location=origin
    vs.clear();fs.clear();ms.clear();uvs.clear()
    return obj
def axes(w):
    w=V(w).normalized()
    u=(Z if abs(w.z)<.98 else X).cross(w).normalized()
    return u,w.cross(u),w
def beam(a,b,w,h,c=go,bevel=0):
    a=V(a);b=V(b);u,v,z=axes(b-a)
    x=w/2;y=h/2;d=min(x*.65,y*.65,bevel)
    pts=[(x,-y),(x,y),(-x,y),(-x,-y)] if not d else [(x,-y+d),(x,y-d),(x-d,y),(-x+d,y),(-x,y-d),(-x,-y+d),(-x+d,-y),(x-d,-y)]
    ends=[[p+u*i+v*j for i,j in pts] for p in (a,b)]
    face(ends[0][::-1],c);face(ends[1],c)
    off=U(0,1);L=(b-a).length
    for i in range(len(pts)):
        j=(i+1)%len(pts)
        p,q=ends[0][i],ends[0][j];r,t=ends[1][j],ends[1][i]
        width=(q-p).length
        coords=[(off,.02),(off+width*1.55,.02),(off+width*1.55,.02+L*.49),(off,.02+L*.49)]
        if c==mud:coords=[(0,0),(width/2,0),(width/2,L/2),(0,L/2)]
        face([p,q,r,t],c,coords)
        off+=width
def box(x,y,z,sx,sy,sz,c=go,d=0):
    p=V((x,y,z))
    if sx>=max(sy,sz):beam(p-X*sx/2,p+X*sx/2,sy,sz,c,d)
    elif sy>=sz:beam(p-Y*sy/2,p+Y*sy/2,sx,sz,c,d)
    else:beam(p-Z*sz/2,p+Z*sz/2,sy,sx,c,d)
def lathe(pos,profile,c,n=14,axis=Z,cap=True):
    o=V(pos);u,v,w=axes(axis)
    prev=None;offset=U(0,1)
    for r,h,*col in profile:
        ring=[o+w*h+r*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)]
        if prev is None:
            if cap:face(ring[::-1],c)
        else:
            for i in range(n):
                j=(i+1)%n
                s=offset+i/n;t=offset+(i+1)/n
                face([prev[i],prev[j],ring[j],ring[i]],col[0] if col else c,[(s,h0*.52),(t,h0*.52),(t,h*.52),(s,h*.52)],True)
        prev=ring;h0=h
    if cap:face(ring,c)
def rod(a,b,r,c=go,n=8,r2=None):
    d=V(b)-V(a)
    lathe(a,[(r,0),(r if r2==None else r2,d.length)],c,n,d)
def wall(o,along,width,height,windows=(),door=False,th=.155):
    o=V(o);d=V(along);normal=d.cross(Z)
    def part(a,b,lo,hi,c=mud):
        if b-a<.002 or hi-lo<.002:return
        p=o+d*a+Z*lo;q=o+d*b+Z*lo;h=Z*(hi-lo);v=normal*th*.5
        ua=a/2.57;ub=b/2.57;bottom=(lo-F)/(height-F);top=(hi-F)/(height-F)
        uv=[(ua,bottom),(ub,bottom),(ub,top),(ua,top)]
        face([p+v,q+v,q+v+h,p+v+h],c,uv)
        face([q-v,p-v,p-v+h,q-v+h],c,uv)
        face([p-v,p+v,p+v+h,p-v+h],c);face([q+v,q-v,q-v+h,q+v+h],c)
        face([p+v+h,q+v+h,q-v+h,p-v+h],c);face([q+v,p+v,p-v,q-v],c)
        if lo==F:
            blocks.append([*list((o+a*d)[:2]),*list((o+b*d)[:2]),.08])
            for side in [1,-1]:
                k=normal*(.081*side)+Z*(F+.055)
                beam(o+a*d+k,o+b*d+k,.03,.11,'78543b')
    holes=[(a-l/2,a+l/2,1.08,2.1) for a,l in windows]
    if door:holes.append((door[0]-door[1]/2,door[0]+door[1]/2,F,2.39))
    end=0
    for a,b,l,h in sorted(holes):
        part(end,a,F,height);part(a,b,F,l);part(a,b,h,height);end=b
        for x in [a,b]:
            p=o+d*x
            beam(p+Z*max(l-.06,F),p+Z*(h+.065),.19,.119,go,.012)
        for z in ([h] if l==F else [l,h]):
            beam(o+d*(a-.118)+Z*z,o+d*(b+.118)+Z*z,.23,.114,go,.012)
        if l==F:continue
        for i in range(1,8):
            p=o+d*(a+i*(b-a)/8)
            rod(p+Z*l,p+Z*h,.024,'885831',8)
        beam(o+d*a+Z*(l+.37),o+d*b+Z*(l+.37),.063,.045,go)
        # Raised bamboo shutters supported by two stays.
        for s in [a+.075,b-.075]:
            p=o+d*s
            rod(p+normal*.09+Z*1.36,p+normal*.67+Z*1.80,.018,aged)
        p=o+normal*.104+Z*2.09;v=normal*.61-Z*.319
        face([p+d*a,p+d*a+v,p+d*b+v,p+d*b],weave,[(0,0),(0,.52),(.84,.52),(.84,0)])
        for k in [0,.5,1]:beam(p+v*k+d*a,p+v*k+d*b,.043,.042,aged)
        for k in [a,b]:rod(p+d*k,p+d*k+v,.023,aged)
    part(end,width,F,height)
def doors(x,half):
    for side,label in [(-1,'trai'),(1,'phai')]:
        pivot=V((x+side*half,-.133,F+.02));sg=-side
        width=half-.008
        n=5 if half>.78 else 4
        for j in range(n):
            box(pivot.x+sg*(j+.5)*width/n,pivot.y,1.26,width/n-.004,.049,2.105,go,.006)
        for z in [.42,1.24,2.09]:
            for offset in [-.039,.038]:
                box(pivot.x+sg*width/2,pivot.y+offset,z,width-.023,.037,.083,go,.006)
            box(pivot.x+sg*.107,-.199,z,.215,.015,.051,metal)
            rod((pivot.x,-.19,z-.071),(pivot.x,-.19,z+.071),.02,metal,8)
            for k in [.055,.175,half-.061]:
                rod((pivot.x+sg*k,-.205,z),(pivot.x+sg*k,-.214,z),.012,metal,7)
        p=pivot.x+sg*(half-.112)
        box(p,-.18,1.106,.068,.04,.129,metal,.005)
        rod((p,-.17,1.12),(p,-.218,1.12),.021,'b5834c')
        lathe((p,-.218,1.066),[(.045,0),(.059,-.009),(.066,0),(.059,.01),(.045,0)],'b5834c',16,Y,False)
        obj=finish('Cua_'+label,pivot)
        obj['hinge']=side

def slope(a,b,c,d,courses):
    # a and b follow the drip line. d and c meet the high edge.
    a,b,c,d=map(V,(a,b,c,d))
    normal=(b-a).cross(d-a).normalized()
    assert normal.z>0
    across=(b-a).normalized()
    def at(t,f):
        return a.lerp(b,f).lerp(d.lerp(c,f),t) - Z*(.046*sin(f*pi)*cos(t*pi/2)+.013*sin(f*14*pi)*(1-t))
    w=(a-b).length
    if (c-d).length<.02:face([a,b,c],leaf,[(0,0),(w/1.6,0),(w/3,1.4)])
    else:face([a,b,c,d],leaf,[(0,0),(w/1.6,0),(w/1.6,1.4),(0,1.4)])
    for j in range(courses):
        lo=j/courses;hi=min(.999,(j+1.24)/courses)
        span=(at(lo,1)-at(lo,0)).length
        count=max(4,round(span/.124))
        offset=U(0,1)
        for i in range(count+1):
            f=i/count
            l=lo+U(-.055,.084)/courses
            fringe=U(.083,.139)
            foot=at(l,f)+normal*fringe
            tip=at(hi,f)+normal*(.056 if j<courses-1 else .11)
            base=at(l,f)+normal*.004
            u=span*f/1.25+offset
            if i>0:
                face([p,foot,tip,q],leaf,[(prev,.02),(u,.02),(u,.99),(prev,.99)])
                face([r,base,foot,p],leaf,[(prev,.96),(u,.96),(u,.65),(prev,.65)])
            if i in [0,count]:
                face([foot,tip,base],leaf,[(0,.02),(.02,.94),(.12,.02)])
            p,q,r,prev=foot,tip,base,u
        # Fine torn ends and long blades, with deeper fringe at the eave.
        for i in range(int(span*(24 if j==0 else 4))):
            f=U(0,1);p=at(lo,f)+normal*U(.045,.118);v=across*U(.006,.023)
            e=p-(at(1,f)-at(0,f)).normalized()*U(.045,.168)-Z*U(.012,.066)
            face([p-v,e,p+v],pick(['a37a44','b49055','704929','c29a60']))
    rod(a-Z*.04,b-Z*.04,.06,go,10)
    for j in range(1,courses):
        rod(at(j/courses,0)-Z*.027,at(j/courses,1)-Z*.027,.031,aged)
    n=max(4,round(w/.47))
    for j in range(n+1):
        f=j/n
        beam(at(0,f)-Z*.085,at(1,f)-Z*.085,.066,.086,go)
def roof(W,D,H,hip=False):
    rise=(D/2+.64)*(.70 if not hip else .68)
    m=D/2
    a=V((-W-.62,-.64,H));b=V((W+.62,-.64,H))
    c=V((W+.62,D+.64,H));d=V((-W-.62,D+.64,H))
    L=W+.62-(2.13 if hip else 0)
    l=V((-L,m,H+rise));r=V((L,m,H+rise))
    slope(a,b,r,l,7 if hip else 6);slope(c,d,l,r,7 if hip else 6)
    if hip:
        slope(b,c,r,r,7);slope(d,a,l,l,7)
        for p,t in [(a,l),(d,l),(b,r),(c,r)]:
            rod(p+.118*Z,t+.126*Z,.118,leaf,10,.174)
            beam(p-Z*.108,t-Z*.108,.105,.13,go)
    else:
        for s in [-1,1]:
            x=W*s
            v=V((x,m,H+rise-.06))
            pts=[V((x,0,H-.01)),V((x,D,H-.01)),V((x,D,H+.40)),v,V((x,0,H+.40))]
            uv=[(p.y*.71,(p.z-H)*.64) for p in pts]
            face(pts[::s],weave,uv[::s])
            for y in [0,D]:
                beam((x,y,H+.4),v,.105,.10)
                beam((s*(L+.013),y+(.64 if y else -.64),H),(s*(L+.013),m,v.z),.105,.13,go)
            for j in range(1,8):
                y=j*D/8
                beam((x+s*.045,y,H),(x+s*.045,y,H+.38+min(y,D-y)*.70),.052,.059,go)
            beam((x,0,H),(x,D,H),.16,.17)
            beam((x+.06*s,0,H+.39),(x+.06*s,D,H+.39),.07,.068)
    # Bundled ridge secured with narrow hoops and side clamping battens.
    rod(l-.085*X+.108*Z,r+.085*X+.108*Z,.176,leaf,12)
    for s in [-1,1]:
        beam(l+s*.143*Y+.194*Z,r+s*.143*Y+.194*Z,.045,.05,aged)
    for i in range(ceil(L*4)+1):
        p=l.lerp(r,i/ceil(L*4))+.108*Z
        rod(p-.015*X,p+.015*X,.183,dark,10)
    rod(l-.14*Z,r-.14*Z,.082,go,10)
    for x in ([-1.475,1.475] if hip else [-W,0,W]):
        beam((x,-.18,H-.12),(x,D+.18,H-.12),.128,.162,go)
        rod((x,m,H-.1),(x,m,H+rise-.08),.072,go)
        for side in [-1,1]:
            beam((x,m,H+.77),(x,m+side*1.06,H-.085),.083,.082,go)
    for y in [0,D]:beam((-W-.24,y,H-.07),(W+.24,y,H-.07),.139,.15)
def porch(W,depth,columns,H):
    slope((-W-.23,-depth-.27,2.38),(W+.23,-depth-.27,2.38),(W+.23,-.023,H+.178),(-W-.23,-.023,H+.178),4)
    beam((-W-.19,-depth,2.317),(W+.19,-depth,2.317),.114,.138)
    for x in columns:
        beam((x,-depth,2.3),(x,0,H+.061),.098,.117)
    for j in range(round(W*2)):
        x=-W+.27+j*.99
        for i in range(2):
            rod((x+i*.046,-depth-.283,2.357),(x+i*.046,-.49,H+.158),.014,'906337',6)
def column(x,y,z,brace=False):
    block_at(x,y,.105,.13)
    box(x,y,F+.11,.269,.268,.22,stone,.024)
    box(x,y,F+.235,.225,.226,.06,'b6a180',.01)
    rod((x,y,F+.243),(x,y,z+.014),.097,go,12,.078)
    for h in [F+.295,z-.156]:
        rod((x,y,h),(x,y,h+.04),.10,dark,10)
    if brace:
        beam((x,y,1.878),(x,y+.55,2.454),.067,.081)
        for i in range(3):rod((x,y,2.06+i*.03),(x,y,2.08+i*.03),.094,rope,10)
def block_at(x,y,a,b):
    blocks.append([x-a,y-b,x+a,y+b,0])
def jar(x,y,z,s=1):
    profile=[(.143,0),(.154,.035),(.21,.108),(.249,.23),(.266,.34),(.255,.426),(.24,.46,jade),(.219,.50,jade),(.18,.532,gold),(.137,.55),(.137,.584),(.155,.59,jade),(.155,.62,jade),(.132,.62),(.127,.586),(.126,.553),(.168,.512),(.199,.47),(.231,.422),(.238,.34),(.21,.19),(.12,.046)]
    lathe((x,y,z),[(r*s,h*s,*c) for r,h,*c in profile],'ae5e37',20)
    rod((x,y,z+.49*s),(x,y,z+.495*s),.186*s,'314f46',20)
    if z<=F+.02:block_at(x,y,.23*s,.23*s)
def crock(x,y,z,s=.8,c='eee3c7'):
    lathe((x,y,z),[(s*r,s*h) for r,h in [(.048,0),(.05,.013),(.095,.073),(.1,.104),(.088,.103),(.08,.073),(.037,.022)]],c,12)
def platform(x,y,w,d,h,bed=False):
    for s in (-1,1):
        for t in (-1,1):
            box(x+s*(w/2-.087),y+t*(d/2-.082),F+h/2-.021,.086,.086,h-.042,go,.007)
        box(x+s*(w/2-.089),y,F+h-.095,.062,d-.097,.115,aged)
        box(x,y+s*(d/2-.084),F+h-.095,w-.099,.062,.115,go)
    n=ceil(w/.2)
    for j in range(n):box(x-w/2+(j+.5)*w/n,y,F+h-.025,w/n-.005,d,.05,go,.008)
    block_at(x,y,w/2,d/2)
    if bed:
        box(x,y,F+h+.016,w-.1,d-.1,.032,weave)
        for s in [-1,1]:
            for j in range(3):box(x,y+s*(d/2-.118-.035*j),F+h+.033,w-.1,.017,.005,red if j!=1 else jade)
        box(x,y+d/2-.37,F+h+.121,w*.61,.34,.17,'e3bc83',.052)
        for s in [-1,1]:
            box(x+s*(w*.305-.067),y+d/2-.37,F+h+.122,.045,.345,.174,red,.042)
        for j in range(3):
            box(x,y-d/2+.367,F+h+.07+j*.074,w*.79,.443,.084,[jade,'467970',jade][j],.027)
        for i in [-1,1]:box(x+i*w*.31,y-d/2+.367,F+h+.261,.034,.416,.006,gold)
def altar(y):
    platform(0,y,1.91,.616,1.054)
    z=F+1.054
    for i in [-1,0,1]:
        box(i*.553,y-.211,z-.38,.545,.087,.50,dark,.01)
        box(i*.553,y-.268,z-.38,.431,.03,.389,go,.01)
        box(i*.553,y-.298,z-.38,.308,.026,.287,'63291e',.008)
        rod((i*.553,y-.315,z-.378),(i*.553,y-.335,z-.378),.03,gold)
    for s in [-1,1]:
        x=s*.667
        lathe((x,y,z),[(.095,0),(.092,.02),(.045,.071),(.027,.21),(.063,.245),(.077,.256)],gold,12)
        rod((x,y,z+.25),(x,y,z+.455),.024,'b23420')
        crock(s*.322,y-.121,z,.66)
    lathe((0,y,z),[(.132,0),(.106,.051),(.126,.117),(.153,.14),(.15,.17)],jade,18)
    for i in range(-2,3):rod((.012*i,y,z+.14),(.053*i,y,z+.433),.004,red,5)
    for i in range(-1,2):
        box(.255*i,y+.212,z+.419,.231,.051,.79,dark,.012)
        box(.255*i,y+.18,z+.419,.19,.019,.722,'9a3823',.006)
        for j in range(3):
            a=V((.255*i,y+.167,z+.216+.189*j))
            for u in [-1,1]:
                for t in [-1,1]:rod(a+X*u*.056,a+Z*t*.072,.008,gold,5)
def table(x,y):
    platform(x,y,1.32,.715,.72)
    for s in (-1,1):platform(x,y+s*.626,1.02,.287,.403)
    z=F+.72
    lathe((x,y,z),[(.105,0),(.127,.08),(.108,.149),(.078,.175),(.067,.185),(.096,.19),(.069,.213),(.025,.226),(.025,.251)],jade,16)
    rod((x+.09,y,z+.085),(x+.185,y,z+.19),.043,jade,9,.022)
    for j in range(4):
        crock(x+(.31 if j<2 else -.31),y+.11*(-1)**j,z,.55)
def shelf(x,y,w):
    for s in (-1,1):
        for t in (-1,1):box(x+s*(w/2-.05),y+t*.186,F+.78,.068,.068,1.56)
    block_at(x,y,w/2,.24)
    for j in range(4):
        z=F+.24+.42*j
        box(x,y,z,w,.466,.045,go,.009)
        for i in range(4):
            if j==0 and i==0:jar(x-w*.36,y,z+.022,.52 if w>.99 else .31)
            elif i or j:
                crock(x+w*(i-1.5)/4,y,z+.022,U(.7,1.18),pick([jade,'eee3c7','ae5e37']))
def kitchen(x,y):
    block_at(x,y,.71,.39)
    box(x,y,F+.283,1.43,.763,.566,'9c5639',.04)
    box(x,y,F+.576,1.5,.81,.081,'716252',.012)
    for s in [-1,1]:
        u=x+s*.356
        box(u,y-.389,F+.314,.30,.02,.214,'352518')
        for j in range(3):
            rod((u-.079+j*.073,y-.61,F+.23),(u-.07+j*.07,y-.292,F+.255),.038,aged,7)
        lathe((u,y,F+.61),[(.257,0),(.216,.165),(.154,.173),(.144,.133)],'b06a40',16)
        lathe((u,y,F+.748),[(.139,0),(.195,.081),(.183,.16),(.145,.187),(.164,.212),(.121,.244),(.037,.256),(.032,.297)],metal if s==1 else '803f28',16)
def basket(x,y,z=F,r=.29):
    lathe((x,y,z),[(r*.58,0),(r*.93,.22),(r,.35),(r-.021,.35),(r-.047,.22),(r*.53,.026)],weave,20)
    for h,rad in [(.06,.68),(.212,.943),(.33,1)]:
        lathe((x,y,z+h),[(r*rad,0),(r*rad,.018)],aged,20,Z,False)
    if z<=F+.01:block_at(x,y,r,r)
def flowers(x,y):
    block_at(x,y,.184,.184)
    lathe((x,y,F),[(.12,0),(.186,.253),(.212,.264),(.21,.323),(.171,.325),(.16,.27)],red,16)
    rod((x,y,F+.267),(x,y,F+.28),.19,dark)
    for i in range(35):
        a=U(0,tau);length=U(.23,.52);height=U(.12,.51)
        d=V((cos(a),sin(a),0));v=d.cross(Z)*U(.024,.065)
        p=V((x,y,F+.267))+d*U(0,.12)
        mid=p+d*length*.36+Z*height;tip=p+d*length+Z*(height-U(.02,.35))
        c=pick(['456025','49622d','7e8c30','31532d'])
        face([p,mid-v,mid+.023*Z],c);face([p,mid+.023*Z,mid+v],c)
        face([mid-v,tip,mid+.023*Z],c);face([mid+.023*Z,tip,mid+v],c)

plans=[
 ('nha-dat-hien-tre',2.69,3.77,1.36,.43,.721),
 ('nha-dat-ba-gian',4.37,4.91,1.63,0,.922),
 ('nha-dat-chai-bep',3.27,4.30,1.42,-.37,.772)]
def lamp(x,y,h):
    # Hanging hurricane lantern below the cross beam
    rod((x,y,h+.29),(x,y,2.315),.008,metal,6)
    lathe((x,y,h),[(.084,0),(.093,.028),(.081,.063),(.051,.081),(.081,.136,'d48136'),(.061,.219,'efc076'),(.084,.226),(.052,.257),(.046,.296)],metal,12)
    for s in [-1,1]:
        rod((x+.081*s,y,h+.03),(x+.086*s,y,h+.235),.009,metal,7)
        rod((x+.086*s,y,h+.235),(x,y,h+.33),.008,metal,7)
def broom(x,y):
    for i in range(33):
        rod((x+U(-.132,.132),y+U(-.092,.077),F+.006),(x+.065+U(-.016,.016),y,F+.437),.013,pick(['b58c49','845324','deac55']),5,.008)
    rod((x+.068,y,F+.398),(x+.155,y+.114,1.49),.022,go)
    for i in range(4):rod((x+.055+i*.003,y,.532+i*.019),(x+.057+i*.003,y,.548+i*.019),.042-i*.002,rope,8)
def tray(x,z,r):
    y=-.204
    for j in range(24):
        a=tau*j/24;b=tau*(j+1)/24
        face([(x,y,z),(x+r*cos(a),y,z+r*sin(a)),(x+r*cos(b),y,z+r*sin(b))],weave,[(.5,.5),(.5+.28*cos(a),.5+.28*sin(a)),(.5+.28*cos(b),.5+.28*sin(b))])
    lathe((x,y,z),[(r*.95,-.006),(r,-.022),(r,.023),(r*.95,.016)],aged,24,Y,False)
    for i in range(12):
        a=i*pi/6
        rod((x+r*.91*cos(a),y-.025,z+r*.91*sin(a)),(x+r*cos(a),y-.025,z+r*sin(a)),.007,rope,5)
def floor_finish(k):
    # Ground shading based on the actual walls and furniture footprints.
    import numpy as np
    n=768
    xmax=W+(2.48 if k==2 else 0)
    xmin=-W
    ymin=0 if k==1 else -P-.309
    y,x=np.mgrid[0:n,0:n]/(n-1)
    x=x*(xmax-xmin)+xmin;y=y*(D-ymin)+ymin
    tone=np.ones_like(x)
    for a,b,c,d,r in blocks:
        dx=np.maximum(np.maximum(np.minimum(a,c)-x,x-np.maximum(a,c)),0)
        dy=np.maximum(np.maximum(np.minimum(b,d)-y,y-np.maximum(b,d)),0)
        dist=np.sqrt(dx*dx+dy*dy)
        tone*=1-(.23 if r else .39)*np.exp(-dist*dist/.055)
    rng2=np.random.default_rng(206+k)
    for count,strength in [(10,.049),(28,.065),(87,.049),(256,.045),(768,.068)]:
        grid=rng2.normal(size=(count,count))
        t=np.linspace(0,count-1.001,n)
        idx=t.astype(int);fac=t-idx
        arr=grid[:,idx]*(1-fac)+grid[:,idx+1]*fac
        tone+=strength*(arr[idx,:]*(1-fac[:,None])+arr[idx+1,:]*fac[:,None])
    if k==1:
        joint=np.minimum(np.abs((x+.205)%.41-.205),np.abs((y+.205)%.41-.205))
        tone*=np.where(joint<.007,.63,1.)
        tone*=1+.055*np.sin(np.floor(x/.41)*174+np.floor(y/.41)*117)
    else:
        tone*=1+.07*np.cos(x*.87)*np.cos(y)
    data=np.ones((n,n,4),dtype=np.float32)
    base=[164,100,65] if k==1 else [179,137,91] if k==0 else [171,121,78]
    data[:,:,:3]=np.clip(tone[:,:,None]*np.array(base)/255,0,1)
    img=bpy.data.images.new('Nen dat',width=n,height=n)
    img.pixels.foreach_set(data.ravel())
    img.filepath_raw=str(renders/(name+'-nen.jpg'));img.file_format='JPEG';img.save()
    m=bpy.data.materials.new('Nen nha');m.use_nodes=True
    nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(img.filepath_raw);tex.image.pack();tex.location=(-600,220)
    nt.links.new(tex.outputs[0],bs.inputs[0])
    bs.inputs['Roughness'].default_value=.89
    mats['floor']=m
    def panel(a,b,c,d):
        xy=[(a,b),(c,b),(c,d),(a,d)]
        face([(x,y,F+.005) for x,y in xy],'floor',[((x-xmin)/(xmax-xmin),(y-ymin)/(D-ymin)) for x,y in xy])
    panel(-W,ymin,W,D)
    if k==2:panel(W,.055,xmax,3.64)
    finish('Mat nen')

def build(k):
    global name,W,D,P,entry,half,H,center
    init(k)
    name,W,D,P,entry,half=plans[k];H=2.78
    center=(1.075 if k==2 else 0,D*.5-.57,2.074)
    # Continuous raised foundation with tile edging, shallow entry step.
    box(0,(D-P-.12)/2,F/2-.002,W*2+.4,D+P+.51,F-.004,'836247',.025)
    box(0,D/2,F-.015,W*2+.12,D+.22,.03,'b89164')
    box(entry,-P-.573,.046,2*half+.613,.484,.092,'907051',.017)
    for j in range(8):
        size=(2*half+.613)/8
        box(entry+(j-3.5)*size,-P-.579,.095,size-.006,.47,.024,pick(['ae6847','a06345','b87c56']),.006)
    for i in range(ceil(W*6)):
        count=ceil(W*6);size=(W*2+.397)/count
        box((i-(count-1)/2)*size,-P-.317,.089,size-.007,.054,.16,pick(['894428','ae6744','ad7251','a45333']),.009)
    if k==1:
        # Tile paving with a darker border.
        for j in range(5):
            for i in range(24):
                box((i-11.5)*.378,-.18-.381*j,F-.005,.372,.375,.02,pick(['ad6746','ac5e3d','a25639','9c553a']),.004)
    else:
        box(0,-(P+.4)*.5,F-.014,W*2+.34,P+.25,.029,'bd9062')
    if k==2:
        box(W+1.28,1.81,F/2,2.62,3.87,F,'956e4c',.015)
        box(W+1.293,1.811,F-.009,2.519,3.832,.022,'ac794d')
    box(entry,-.03,F+.009,2*half+.048,.216,.034,go,.01)
    finish('Nen va bac them')
    cols=[-W+.093,W-.093] if k==0 else [-W+.11,-1.475 if k==1 else -1.55,1.475 if k==1 else .878,W-.11]
    for x in cols:column(x,-P,2.37,True)
    for x in [-W,W]:
        for y in [0,D]:column(x,y,H)
    front={0:[(-1.57,.977)],1:[(-2.799,1.397),(2.799,1.397)],2:[(-2.257,1.121),(1.937,1.257)]}[k]
    wall((-W,0,0),X,2*W,H,[(x+W,l) for x,l in front],(entry+W,2*half+.12))
    wall((W,D,0),-X,2*W,H,[(W+(.5 if k!=1 else 2.38),1.16)])
    wall((-W,D,0),-Y,D,H,[(D*.54,1.03)])
    if k==2:
        wall((W,0,0),Y,D,H,[],(1.37,1.24))
        wall((W,.12,0),X,2.42,2.375,[(1.31,1.22)])
        wall((W+2.42,3.57,0),-X,2.42,2.375)
        wall((W+2.42,.12,0),Y,3.45,2.375,[(1.72,1.16)])
        for y in [.12,3.57]:
            column(W+2.42,y,2.39)
            face([(W,y,2.375),(W+2.42,y,2.375),(W+2.42,y,2.46),(W,y,3.12)],weave)
    else:wall((W,0,0),Y,D,H,[(D*.58,1.094)])
    for x in cols[1:-1]:column(x,0,H)
    for y in [0,D]:
        box(0,y,H-.19,W*2,.196,.068,go)
        face([(-W,y,H-.03),(W,y,H-.03),(W,y,H+.413),(-W,y,H+.413)],weave,[(0,0),(W*1.5,0),(W*1.5,.32),(0,.32)])
    if k==1:
        for x in [-W,W]:
            face([(x,0,H-.06),(x,D,H-.06),(x,D,H+.43),(x,0,H+.43)],weave)
        for x in [-1.475,1.475]:
            for y in [D*.53,D-.19]:column(x,y,H)
    # Bamboo trellis above door, ventilated panels at the eaves.
    box(entry,-.102,2.528,2*half+.15,.062,.166,dark)
    for i in range(11):
        x=entry+(i-5)*half*.179
        beam((x-.047,-.14,2.457),(x+.047,-.14,2.594),.017,.022,gold)
        beam((x+.047,-.14,2.457),(x-.047,-.14,2.594),.017,.022,gold)
    finish('Cot va vach dat')
    doors(entry,half)
    roof(W,D,H,k==1);porch(W,P,cols,H)
    if k==2:
        slope((W+2.976,-.411,2.365),(W+2.976,4.008,2.365),(W-.04,4.008,3.263),(W-.04,-.411,3.263),6)
        beam((W+2.42,-.19,2.397),(W+2.42,3.79,2.397),.106,.121)
    finish('Mai_thao_roi')
    # Furniture, daytime living and cooking.
    platform(-W+.984,D-1.29,1.398,2.146,.456,True)
    if k==0:
        shelf(.071,D-.42,1.25)
        kitchen(W-.918,D-.63)
        platform(1.91,1.23,.87,.87,.61)
        crock(1.91,1.23,F+.61,1.1)
        basket(.659,D-1.049,F)
    elif k==1:
        table(0,2.198)
        altar(D-.466)
        platform(W-.973,D-1.207,1.38,2.07,.45,True)
        basket(W-.46,1.12,F);basket(W-1.067,1.08,F)
        platform(-W+.971,1.04,1.387,.58,.65)
        jar(-W+.642,1.05,F+.65,.74)
        for x in [-1.475,1.475]:
            for z in [1.27,2.237]:
                beam((x,D*.53,z),(x,D-.19,z),.075,.089)
            face([(x,D*.53,F+.148),(x,D-.19,F+.148),(x,D-.19,2.235),(x,D*.53,2.235)],weave,[(0,0),(1.7,0),(1.7,1.6),(0,1.6)])
            block_at(x,D*.765-.095,.046,D*.235-.095)
    else:
        shelf(W+1.944,2.931,.702)
        kitchen(W+.854,3.046)
        jar(W+1.965,.606,F,1.38)
        basket(W+.447,2.207,F)
        table(.112,2.418)
        shelf(W-1.063,D-.502,1.43)
    finish('Noi that')
    if k==0:
        platform(-1.613,-.703,1.537,.715,.456)
        basket(-1.924,-.78,F+.456)
        jar(1.981,-.537,F,1.54);flowers(1.897,-1.134)
    if k==1:
        for s in [-1,1]:
            for z in [.426,.938]:rod((s*1.53,-P,z),(s*(W-.12),-P,z),.043,go)
            for j in range(11):
                x=s*(1.67+j*.24)
                rod((x,-P,.417),(x,-P,.933),.023,aged)
            block_at(s*2.91,-P,1.35,.05)
            flowers(s*1.994,-1.197)
        platform(-3.225,-.779,1.54,.65,.471)
        jar(3.42,-.792,F,1.31)
    if k==2:
        platform(1.99,-.712,1.604,.68,.453)
        basket(1.661,-.729,F+.453)
        flowers(-2.818,-.906)
        jar(-2.143,-.799,F,1.45)
        for j in range(3):
            for i in range(5-j):
                rod((W+.45,.376+j*.088,F+.058+i*.108),(W+1.176,.376+j*.088,F+.063+i*.108),.055,pick([dark,aged,go]),7)
        block_at(W+.8,.414,.43,.2)
    # Flat coiled straw trays hanging on the front wall.
    for x,z,r in ([(1.981,1.638,.367),(2.238,1.133,.202)] if k==0 else [(-1.908,1.482,.297)] if k==1 else [(.918,1.618,.263)]):
        tray(x,z,r)
    if k==0:
        lamp(-1.164,-P,1.85)
        broom(-2.518,-.36)
    if k==1:
        for x in [-1.894,1.894]:lamp(x,-P,1.823)
        broom(3.996,-.435)
    if k==2:
        lamp(1.19,-P,1.831)
        broom(2.948,-.45)
    finish('Do dung ngoai hien')
    floor_finish(k)
    parts=list(bpy.context.scene.objects)
    root=bpy.data.objects.new(name,None);root.empty_display_size=.15
    bpy.context.collection.objects.link(root)
    for obj in parts:obj.parent=root
    root['entry']=entry
    root['width']=W*2
    bpy.context.view_layer.update()
    filename=lib/'tep'/name
    view=V((.52,-1,.405))
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.shading.color_type='TEXTURE'
            space.region_3d.view_location=center;space.region_3d.view_distance=2.4*W
            space.region_3d.view_rotation=(-view).to_track_quat('-Z','Y')
    bpy.ops.wm.save_as_mainfile(filepath=str(filename)+'.blend',compress=True)
    bpy.ops.export_scene.gltf(filepath=str(filename)+'.glb',export_format='GLB',export_animations=False,export_extras=True,export_image_format='AUTO')
    with (renders/(name+'.json')).open('w') as f:
        json.dump(dict(half=half,door=entry,w=W,d=D,porch=P,center=center,blocks=blocks),f)

def preview(k,inside=False):
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.samples=int(os.getenv('SAMPLES','12'))
    scene.cycles.use_denoising=False
    scene.render.resolution_x=1224;scene.render.resolution_y=768;scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new('Day')
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.89,.937,1,1);bg.inputs[1].default_value=.79
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    for o in bpy.context.scene.objects:
        if o.name.startswith('Cua_'):o.rotation_euler.z=o['hinge']*1.49
        if inside and o.name=='Mai_thao_roi':o.hide_render=True
    bpy.ops.object.light_add(type='SUN',location=(5,-6,8))
    sun=bpy.context.object;sun.data.energy=2.43;sun.data.angle=.225;sun.data.color=(1,.866,.68)
    sun.rotation_euler=V((.56,.69,-.95)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.light_add(type='AREA',location=(4,-6,6))
    lamp=bpy.context.object;lamp.data.energy=525;lamp.data.shape='DISK';lamp.data.size=7
    lamp.rotation_euler=V((-4,6,-4)).to_track_quat('-Z','Y').to_euler()
    v=V((.49,-1,.331)) if not inside else V((.09,-.44,1))
    for x,y,z,power in [(0,D*.5,2.44,125),(0,-P-.48,1.66,65)]:
        bpy.ops.object.light_add(type='POINT',location=(x,y,z))
        fill=bpy.context.object.data;fill.energy=power;fill.shadow_soft_size=1.32;fill.color=(1,.789,.546)
    bpy.ops.object.camera_add(location=V(center)+v*16)
    cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=[11.55,14.18,14.391][k]
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();scene.camera=cam
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001))
    bpy.context.object.data.materials.append(mat('e5ddcb'))
    scene.render.filepath=str(renders/(name+('-trong' if inside else '')+'.png'))
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    for k in map(int,os.getenv('MODELS','012')):
        build(k)
        if os.getenv('PREVIEW','1')!='0':preview(k,bool(int(os.getenv('INSIDE','0'))))

