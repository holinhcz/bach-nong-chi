"""Blender 4.3.2. Run surfaces.py once before rendering. All authored dimensions are metres."""
import bpy, os, json, random, struct, time
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
from math import *
from functools import lru_cache
from collections import defaultdict
studio=Path(os.getenv('STUDIO',Path(__file__).parent/'studio'))
out=Path(__file__).resolve().parents[2]/'tep';out.mkdir(exist_ok=True)
(studio/'stills').mkdir(exist_ok=True)
slug='nha-dat-hien-tre'
rng=random.Random(4661)
u=rng.uniform;pick=rng.choice
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
zero=V((0,0,0))
W,D,F=3.1,4.41,.205
E,H,P=.32,.812,1.604
dark='55331c';teak='9b6231';rope='c89756';iron='423934';gold='ba8342';bronze='79693e';cream='e9d8ad';jade='336457';indigo='274851';rust='ac5431';ash='aba497'
mats={'cut','bark','steel','celadon','muslin','su','palm','rings','iron','rattan','reedmat','wood','earth','grit','khan','split','straw','weave','daub','cloth'}
mapped=mats | {'fired','nia','clay','metal','glaze','fruit','skin','leaf','petal','leather','coir'}
wood='wood';reed='straw';weave='weave'
groups={};anchors={};bounds=[]
def group(n,o=(0,0,0)):
    global cur
    cur=groups.setdefault(n,defaultdict(lambda:[[],[],[],[],[]]))
    anchors[n]=V(o)
def block(x,y,w,d,r=0):bounds.append([x-w*.5,y-d*.5,x+w*.5,y+d*.5,r])
def basis(z):
    d=V(z).normalized()
    a=(Z if abs(d.z)<.974 else X).cross(d).normalized()
    return a,d.cross(a),d
@lru_cache(None)
def rgb(key):
    return tuple((int(key[i:i+2],16)/255)**2.2 for i in (0,2,4))
def color(c,light=1):
    if isinstance(c,tuple):return tuple(x*light for x in c)
    if c in mats:return (light,light,light)
    return tuple(x*light for x in rgb(c.split(':')[-1]))
def emit(pts,tri,c,uv=None,norm=None,lights=1):
    if c in mats:m=c
    elif ':' in c:m=c.split(':')[0]
    else:m='plain'
    vs,faces,ns,cs,tex=cur[m];offset=len(vs)
    vs.extend(pts)
    faces.extend((i+offset,j+offset,k+offset) for i,j,k in tri)
    if norm is None:
        n=(pts[1]-pts[0]).cross(pts[2]-pts[0]).normalized()
        ns.extend([n]*len(pts))
    elif isinstance(norm,V):ns.extend([norm]*len(pts))
    else:ns.extend(norm)
    if isinstance(lights,list):cs.extend(color(c,v) for v in lights)
    else:cs.extend([color(c,lights)]*len(pts))
    if uv is not None:tex.extend(uv)
    else:tex.extend([(0,0)]*len(pts))
def face(pts,c,uv=None,light=1,n=None):
    p=list(map(V,pts))
    if c=='daub' and uv is None:
        axis=max(range(3),key=lambda i:abs((p[1]-p[0]).cross(p[2]-p[0])[i]))
        i,j=[k for k in range(3) if k!=axis]
        uv=[(v[i]/1.96,v[j]/1.96) for v in p]
    if uv is None and c in ('iron','steel','grit','wood','cut','rings'):
        # Project onto the broadest plane, including non-quad faces and caps.
        normal=(p[1]-p[0]).cross(p[2]-p[0])
        drop=max(range(3),key=lambda i:abs(normal[i]))
        a,b=[i for i in range(3) if i!=drop]
        period={'iron':.351,'steel':.193,'wood':.67,'grit':.44}.get(c,.305)
        uv=[(v[a]/period,v[b]/period) for v in p]
    if uv is None and len(p)==4:uv=[(0,0),(1,0),(1,1),(0,1)]
    if c=='iron' and uv is not None:
        uv=[(x*2.65,y*2.65) for x,y in uv]
    emit(p,[(0,i-1,i) for i in range(2,len(p))],c,uv,n,light)
def surface(rows,c,uv=None,lights=1,rev=False):
    pts=[p for row in rows for p in row];n=len(rows[0]);m=len(rows)
    tris=[];norm=[V((0,0,0)) for p in pts]
    for j in range(m-1):
        for i in range(n-1):
            a=j*n+i
            for t in [(a,a+1,a+n+1),(a,a+n+1,a+n)]:
                if rev:t=t[::-1]
                k,l,b=t;no=(pts[l]-pts[k]).cross(pts[b]-pts[k])
                if no.length_squared<1e-15:continue
                no.normalize()
                for v in t:norm[v]+=no
                tris.append(t)
    if uv is None:
        tx,ty=1,1
        if c.split(':')[0] in ('muslin','cloth','khan'):
            span=max(sum((q-p).length for p,q in zip(row,row[1:])) for row in rows)
            height=max(sum((q-p).length for p,q in zip(col,col[1:])) for col in zip(*rows))
            tile={'muslin':.19,'cloth':.373,'khan':.692}[c.split(':')[0]]
            tx=span/tile;ty=height/tile
        uv=[(tx*i/(n-1),ty*j/(m-1)) for j in range(m) for i in range(n)]
    if all((row[-1]-row[0]).length<1e-6 for row in rows):
        for k in range(0,m*n,n):
            norm[k]=norm[k+n-1]=norm[k]+norm[k+n-1]
    emit(pts,tris,c,uv,[v.normalized() if v.length_squared else Z for v in norm],lights)
def tube(path,r,c,n=8,light=1,cap=True):
    path=list(map(V,path))
    if isinstance(r,(int,float)):r=[r]*len(path)
    off=u(0,1);pts=[];norm=[];tex=[];tri=[];dist=0
    for j,p in enumerate(path):
        d=(path[min(len(path)-1,j+1)]-path[max(0,j-1)]).normalized()
        if j==0:a,b,_=basis(d)
        else:
            b=d.cross(a).normalized();a=b.cross(d)
            dist+=(p-path[j-1]).length
        for i in range(n+1):
            v=a*cos(tau*i/n)+b*sin(tau*i/n)
            pts.append(p+r[j]*v);norm.append(v)
            if c.startswith('fruit:'):tex.append((i/n,j/(len(path)-1)))
            elif c=='culm':tex.append((off+i/n,dist*.88+off+.004*sin(6*dist+off*22)))
            elif c=='bark':tex.append((off+i/n,dist*1.1))
            elif c==wood:tex.append((off+i/n*max(.12,r[0]*tau*1.5),dist*1.08))
            elif c.startswith(('glaze:','clay:')):
                uvscale=10 if c.startswith('clay:') else 19
                tex.append((i/n*max(1,round(r[0]*tau*uvscale)),dist*uvscale))
            elif c.startswith('coir:'):tex.append((off+i/n,dist*2.45))
            elif c.startswith('metal:') or c=='iron':tex.append((off+i/n,dist*3.58))
            else:tex.append((off+i/n*max(.06,r[0]*4.2),dist*.72))
            if j and i:
                ix=len(pts)-1
                tri.extend([(ix-n-2,ix-n-1,ix),(ix-n-2,ix,ix-1)])
    if c=='culm':
        # Warm nodes, bleached internodes and a shaded side on each cane.
        light=[light*(.91+.088*cos(i*tau/n+off*17)+.078*sin(j*1.8+off*21)
                      -(.17 if j%4==2 else 0)) for j in range(len(path)) for i in range(n+1)]
    emit(pts,tri,c,tex,norm,light)
    if cap:
        m='rings' if c in ('wood','bark') else c
        enduv=[(.5+.48*cos(tau*i/n),.5+.48*sin(tau*i/n)) for i in range(n)]
        face(pts[:n][::-1],m,enduv[::-1],light)
        face(pts[-n-1:-1],m,enduv,light)
def rod(a,b,r,c=wood,n=8,l=1):tube([a,b],r,c,n,l)
def lathe(o,prof,c,n=20,axis=Z,light=1,cap=True):
    if axis==Z and any(cur is groups.get(key) for key in (
            'Vo_1','Vo_2','Vo_3','Hu_1','Hu_2','Hu_3','Hu_4','Gia_vi',
            'Lu_nuoc','Chum_nho','Lop_1','Lop_2','Khap_gao','Lu_tam')):
        radius=max(p[0] for p in prof)
        if radius>.026:
            n=max(n,96 if radius>.12 else 64)
            if len(prof)>6 and prof[0]!=prof[-1]:
                prof=rounded_profile(prof,2 if radius>.18 else 1)
    o=V(o);a,b,d=basis(axis)
    rows=[];uv=[];lights=[]
    meridian=0.
    for idx,(r,z,*l) in enumerate(prof):
        if idx:meridian+=hypot(r-prof[idx-1][0],z-prof[idx-1][1])
        rows.append([o+z*d+r*(cos(tau*i/n)*a+sin(tau*i/n)*b) for i in range(n+1)])
        mat=c.split(':')[0]
        if mat=='skin':
            uv.extend([(i/n,(z-prof[0][1])/.079) for i in range(n+1)])
        elif mat=='cut' and cur is groups.get('Thot'):
            uv.extend([(i/n,z*1.84) for i in range(n+1)])
        elif mat in ('cut','rings'):
            uv.extend([(.5+(p-o).dot(a)*2.93,.5+(p-o).dot(b)*2.93) for p in rows[-1]])
        elif mat=='metal' and prof[0][0]>.2:
            uv.extend([(.5+(p-o).dot(a)*2.68,.5+(p-o).dot(b)*2.68) for p in rows[-1]])
        elif cur is groups.get('Noi_dat') and mat in ('glaze','clay','fired'):
            if mat in ('clay','fired'):
                uv.extend([(i/n*10,meridian*8.1) for i in range(n+1)])
            elif prof[0][0]>.1:
                # Unroll the lip, crown and knob in one continuous strip.
                uv.extend([(i/n*6,meridian*7.8) for i in range(n+1)])
            else:
                uv.extend([(i/n*6,meridian*8) for i in range(n+1)])
        elif mat=='glaze' and c=='glaze:639482' and prof[0][1]==.087:
            # Project across the domed teapot lid, avoiding streaks at the finial.
            uv.extend([(.5+(p-o).dot(a)*3.9,.5+(p-o).dot(b)*3.9) for p in rows[-1]])
        elif mat=='coir':
            uv.extend([(i/n,(z+.069)/.101) for i in range(n+1)])
        elif mat in ('glaze','iron','clay','metal',weave):
            turns=max(1,round(max(r0[0] for r0 in prof)*tau*1.46))
            scale={'iron':2.74,weave:2.68}.get(mat,1.95)
            if mat=='iron':scale=9.0
            uv.extend([(i/n*turns,z*scale) for i in range(n+1)])
        elif c==wood and axis==X:
            uv.extend([(i/n*.17,z*1.55) for i in range(n+1)])
        elif c==wood:
            uv.extend([(.5+(p-o).dot(a)*1.6,.5+(p-o).dot(b)*1.6+z*.72) for p in rows[-1]])
        else:
            uv.extend([(i/n*prof[0][0]*7,z*1.9) for i in range(n+1)])
        lights.extend([light*(l[0] if l else 1)]*(n+1))
    surface(rows,c,uv,lights)
    if cap:
        for row,s in [(rows[0],-1),(rows[-1],1)]:
            rr=row[:-1]
            # Match the radial grain on the face and edge of the chopping block.
            if mat in ('cut','rings'):uv=[(.5+(p-o).dot(a)*2.93,.5+(p-o).dot(b)*2.93) for p in rr]
            elif c==wood:uv=[(.5+(p-o).dot(a)*2.2,.5+(p-o).dot(b)*2.2) for p in rr]
            elif mat=='metal' and prof[0][0]>.2:uv=[(.5+(p-o).dot(a)*2.68,.5+(p-o).dot(b)*2.68) for p in rr]
            else:uv=[(.5+.47*cos(tau*i/n),.5+.47*sin(tau*i/n)) for i in range(n)]
            face(rr[::s],c,uv[::s],light)
def ring(p,r,t,c,n=16,ax=Z,light=1):
    lathe(p,[(r+t*cos(i*tau/5),t*sin(i*tau/5))for i in range(6)],c,n,ax,light,False)
aged='73472a'
def beam(start,end,w,h,c=wood,l=1,bevel=0,across=None):
    start,end=V(start),V(end);a,b,t=basis(end-start)
    if across is not None:a=V(across).normalized();b=t.cross(a)
    x=w/2;y=h/2;v=min(bevel,x*.47,y*.47)
    profile=[(x,-y),(x,y),(-x,y),(-x,-y)] if not v else [(x,-y+v),(x,y-v),(x-v,y),(-x+v,y),(-x,y-v),(-x,-y+v),(-x+v,-y),(x-v,-y)]
    if v and any(cur is groups.get(k) for k in ('Ban_tra','Ghe_ngoai','Ghe_trong','Ke_bep')):
        # Round the arrises but keep the board and tenon dimensions.
        profile=[(sx*(x-v)+v*cos(t),sy*(y-v)+v*sin(t))
                 for corner,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                 for t in [(corner+j/4)*pi/2 for j in range(5)]]
    rows=[[o+a*i+b*j for i,j in profile] for o in [start,end]]
    cap='rings' if c==wood else c
    for row,s in zip(rows,[-1,1]):
        face(row[::s],cap,[(.5+i/w,.5+j/h) for i,j in profile][::s],l*.87)
    f=u(0,1);y0=u(0,1);length=(start-end).length
    for i,p in enumerate(rows[0]):
        j=(i+1)%len(profile);q=rows[0][j];width=(p-q).length
        closeWood=c==wood and any(cur is groups.get(k) for k in ('Ban_tra','Ghe_ngoai','Ghe_trong','Ke_bep'))
        scale=2.65 if closeWood else 1.38 if c==wood else 1.54
        if c==weave:scale=1.9
        k=f+width*scale;g=y0+length*(1.76 if closeWood else .928 if c==wood else scale)
        face([p,q,rows[1][j],rows[1][i]],c,[(f,y0),(k,y0),(k,g),(f,g)],l*((1.14+.084*sin(f*29+y0*13)) if c==wood and v and i%2 else 1));f=k
def box(x,y,z,w,d,h,c=wood,l=1,bev=0):
    p=V((x,y,z))
    if w>=max(d,h):beam(p-X*w/2,p+X*w/2,d,h,c,l,bev)
    elif d>=h:beam(p-Y*d/2,p+Y*d/2,w,h,c,l,bev)
    else:beam(p-Z*h/2,p+Z*h/2,d,w,c,l,bev)
def bamboo(p,q,r=.038,l=1):
    if cur is groups.get('Vach_dat_va_khung') and 'culm' in mats:
        # Each node swells toward its collar and tapers on the upper side.
        p,q=V(p),V(q);d=q-p;axis=d.normalized()
        count=max(1,round(d.length/.36))
        path=[p];rs=[r*1.04];joints=[]
        for j in range(count):
            t=(j+.48+.102*sin(8*p.x+12*p.y+3*j))/count
            mid=p+t*d;rr=r*(1.04-.125*t)
            joints.append((mid,rr))
            for dz,f in [(-.035,1),(-.007,1.095),(.003,1.12),(.015,.99)]:
                path.append(mid+axis*dz);rs.append(rr*f)
        tube(path+[q],rs+[r*.915],'culm',12,l)
        for mid,rr in joints:
            rod(mid-axis*.004,mid+axis*.001,rr*1.134,'79502a',12,.81*l)
        return
    d=V(q)-V(p);a=d.normalized()
    tube([p,V(p)+d*.52,q],[r*1.04,r,r*.915],'wood',9,l)
    for j in range(round(d.length/.36)):
        t=(j+.52)/round(d.length/.36)
        pt=V(p)+t*d
        rod(pt-.007*a,pt+.006*a,r*(1.159-.099*t),gold,9,l*.84)
def bind(p,axis,r,num=4,tail=-.039):
    a,b,d=basis(axis);p=V(p)
    # One continuous lash with two crossing turns and a tucked end.
    def point(t,h,dr=0):return p+(r+dr)*(a*cos(t)+b*sin(t))+h*d
    path=[point(j*tau/11,j*.011/11,.004+.001*sin(j*1.73)) for j in range(num*11+1)]
    tube(path,.0058,rope,5,.81)
    tube([point(i*tau/15,num*.011*(1-i/15),.012) for i in range(16)],.0054,'ae8651',5)
    tube([point(-.46,.014,.009),point(-.15,.022,.02),point(.08,.012,.021),point(.15,tail,.008)],.0064,'947043',5)
def vessel(x,y,z,sz,c):
    lathe((x,y,z),[(a*sz,b*sz,l) for a,b,l in [(.139,.006,.53),(.147,0,.67),(.164,0,.71),(.167,.003,.63),(.171,.016,.42),(.201,.055,.67),(.245,.15,.84),(.285,.319,1),(.283,.445,1),(.266,.512,.98),(.235,.56,.85),(.162,.597,.72),(.148,.619,.55),(.147,.639,.94),(.167,.644,1.05),(.169,.667,.92),(.131,.668,.89),(.128,.61,.31),(.174,.58,.16),(.238,.466,.11),(.249,.321,.11),(.13,.034,.12)]],c,48)
    for h,r in [(.499,.269),(.517,.262),(.574,.208)]:ring((x,y,z+h*sz),r*sz,.005*sz,'glaze:6f4224',24)
    if cur is groups.get('Lu_nuoc'):
        lathe((x,y,z+.577*sz),[(.174*sz,0),(.172*sz,.003)],'glass:789492',40)
def bowl(x,y,z,s=1):
    # Thrown porcelain with a recessed foot, turned lip and a painted exterior.
    o=V((x,y,z))
    outline=[(.023,.005,.016),(.026,0,.03),(.032,0,.06),(.033,.009,.12),(.033,.014,.158),
             (.044,.018,.19),(.056,.026,.249),(.067,.041,.32),
             (.075,.062,.387),(.079,.081,.447),(.078,.085,.475),
             (.075,.086,.49),(.073,.082,.523),(.07,.064,.57),(.062,.043,.639),
             (.052,.032,.713),(.038,.024,.803),(.024,.021,.9),(.006,.02,.994)]
    rows=[];uv=[]
    n=80 if s<1 else 56
    for r,h,t in outline:
        rows.append([o+s*V((r*cos(tau*i/n),r*sin(tau*i/n),h)) for i in range(n+1)])
        uv.extend([(i/n,t) for i in range(n+1)])
    surface(rows,'su',uv)
    for row in [rows[0][:-1][::-1],rows[-1][:-1]]:
        face(row,'glaze:e2dcbf')
def knot(p,d):
    d=V(d);rod(p,V(p)+d*.012,.012,iron,7)

def sheet(p,a,b,n,m,c,scale,l=1,rough=0,shade=None):
    p,a,b=V(p),V(a),V(b);normal=a.cross(b).normalized()
    rows=[];uv=[];lights=[]
    ox=u(.02,.98);oy=u(.03,.96)
    for j in range(m+1):
        row=[]
        for i in range(n+1):
            t=i/n;s=j/m
            v=p+a*t+b*s
            if rough and 0<i<n and 0<j<m:v+=normal*rough*(u(-.75,.75)+.34*sin(19*t+16*s))
            row.append(v);uv.append((ox+t*a.length/scale,oy+s*b.length/scale))
            strength=l*(shade(v,t,s) if shade else 1)
            if c=='daub':
                # Same projection on adjacent runs and on the lintel.
                uv[-1]=((v.x if abs(a.x)>.01 else v.y)/1.96,v.z/1.96)
                run=v.x if abs(a.x)>.01 else v.y
                damp=.19+.052*sin(5*run+.8)+.037*sin(12.7*run+1.6)
                band=exp(-max(0,v.z-F-.05)/damp)
                strength*=(1-.4*band)*(.99+.042*sin(run*3.8+v.z*1.7))
            elif c=='earth':
                lane=exp(-((v.x-E-.17*sin(v.y*1.7))/.66)**2)
                if slug=='nha-dat-chai-bep':
                    edge=W+2.569 if -.10<=v.y<=3.74 else W+.155
                    rim=min(v.x+W+.155,edge-v.x,D+.186-v.y,v.y+P+.415)
                    t=(v.x+W+.155)/(2*W+2.724)
                    s=(v.y+P+.415)/(D+P+.607)
                else:rim=min(W+.155-abs(v.x),D+.19-v.y,v.y+P+.415)
                v.z=F-.0015*lane*exp(-.39*v.y*v.y)-.001*abs(sin(7*v.x+v.y*2))
                # Unique UVs across the whole house, inset for filtered edges.
                uv[-1]=(.01+.98*t,.01+.98*s)
                strength*=1-.19*exp(-max(0,rim)*5)
            lights.append(strength)
        rows.append(row)
    surface(rows,c,uv,lights)
    if c in ('rattan','reedmat'):
        for edge in (rows[0],rows[-1],[r[0]for r in rows],[r[-1]for r in rows]):
            tube(edge,.003,'8c592c',6)
def base():
    group('Nen_dap')
    box(0,(D-P-.22)/2,.098,W*2+.336,D+P+.63,.193,'earth',.69,.033)
    def floor_tone(v,i,j):
        u(0,1)  # Preserve the seeded stream for the rest of the structure.
        return .84+.038*sin(1.54*v.x+.58*v.y)+.052*exp(-1.5*(v.x-E)**2)
    sheet((-W-.155,-P-.415,.198),X*(W*2+.31),Y*(D+P+.607),56,54,'earth',2.03,.86,.006,floor_tone)
    for j in range(2):
        for i in range(25):
            w=(W*2+.373)/25;x=-W-.186+w*(i+.5)
            if j==1 and abs(x-E)<1.19:continue
            box(x,-P-.413+u(-.005,.005),.047+j*.094,w-.006,.126,.09,'grit',u(.51,.875),.012)
    for i in range(8):
        x=E+(i-3.5)*.283
        box(x,-P-.602,.055,.278,.492,.107,'grit',u(.81,1.11),.016)
    for i in range(21):
        x=E+(i-10)*.108
        box(x,-P-.367,.145,.104,.212,.092,pick(['874732','a25835','955338']),u(.64,1.04),.011)
    for k in [-1,1]:
        for j in range(21):
            box(k*(W+.163),-P-.247+j*.316,.091,.135,.307,.174,'grit',u(.49,.76),.019)
def stone_foot(x,y,phase,detailed):
    rows=[];uv=[]
    for k,(z,r0) in enumerate([(-.014,.164),(.044,.159),(.178,.149),(.206,.137)]):
        row=[]
        for i in range(13):
            a=tau*i/12;v=cos(a);w=sin(a)
            r=r0/max(.81,abs(v),abs(w))+.004*sin(7*a+z*14+phase)
            row.append(V((x+r*v,y+r*w,F+z+.006*sin(3*a+phase))))
            uv.append((i/9,k*.16))
        rows.append(row)
    surface(rows,'grit',uv,.69);face(rows[-1][:-1],'grit')
    for i in range(9 if detailed else 0):
        a=tau*i/9
        pt=V((x+.16*cos(a),y+.16*sin(a),F-.002))
        lathe(pt,[(.031,0),(.026,.014),(.017,.023)],pick(['54503a','686340','57563a','706a4b']),6)
    box(x,y,F+.22,.247,.243,.066,'grit',.64,.012)

foot_instances={}
def porch_foot(x,y):
    global cur
    anchor=V((x,y,F))
    name=f'Chan_cot_{len(foot_instances)+1:02d}'
    foot_instances[name]=anchor
    seat=anchor+Z*.252
    if len(foot_instances)>1:return seat
    parent=cur
    group(name,anchor)
    # Identical local geometry and material variation at each exposed foot.
    state=rng.getstate()
    rng.seed(4661)
    stone_foot(x,y,-1.475,False)
    rng.setstate(state)
    cur=parent
    return seat

def post(x,y,height,radius=.08,exposed=False,*,embedded=False,wall_role=None,porch_base=False):
    if embedded:
        # Within the 208 mm daub wall, including its uneven plaster faces.
        # Collisions are already covered by the wall itself.
        assert radius <= .08 and not exposed
        box(x,y,F+.11,.162,.162,.22,'grit',.64,.006)
        rod((x,y,F+.218),(x,y,height),radius,wood,16,.67)
        return
    block(x,y,.22,.22)
    if porch_base:
        shoulder=porch_foot(x,y)
        if wall_role=='corner':
            beam(shoulder,V((x,y,height)),.216,.216,wood,.69,.005)
            return
        assert exposed and radius==.08
        # Keep the random stream of the pre-existing porch and its furnishings.
        for _ in range(9):pick(['54503a','686340','57563a','706a4b'])
        u(0,1);u(0,1)
    else:
        stone_foot(x,y,x,exposed)
    z=height;r=radius
    p=V((x,y,F+.245));q=V((x,y,z))
    if wall_role:
        # Retain the projecting stone footing, with no exposed lashings in daub.
        if wall_role=='corner':
            beam(p,q,.216,.216,wood,.69,.005)
        else:
            assert wall_role=='stud'
            rod(p,q,.075,wood,16,.67)
        return
    if porch_base:
        tube([shoulder,shoulder.lerp(q,.185),shoulder.lerp(q,.61),q],[r*1.14,r*1.07,r,r*.93],wood,19,u(.54,.79))
    else:
        tube([p,p.lerp(q,.185)+.008*X,p.lerp(q,.61)-.01*Y,q],[r*1.14,r*1.07,r,r*.93],wood,19,u(.54,.79))
        bind(p+.043*Z,Z,r*1.15,3)
    if exposed:
        for j in range(0 if porch_base else 8):
            a=.718*j+.8;v=V((cos(a),sin(a),0))
            start=p+Z*(.16+.179*j)+v*r*(1.12-.025*j)
            face([start,start+.004*v.cross(Z),start+Z*.134-v*.002],dark,light=.622)
        for side in [-1,1]:
            box(x,y+side*.117,z-.058,.091,.054,.051,wood,.47,.007)
            rod((x,y+side*.158,z-.068),(x,y+side*.103,z-.068),.011,dark,9)
        bind(q-.182*Z,Z,r+.004)
        for s in [-1,1]:
            if abs(x+s*.49)<W:
                beam(q-Z*.474,q+X*.43*s-Z*.071,.071,.093,wood,.56,.008)
                if not (porch_base and abs(x)<1.3 and s>0):
                    knot(q-Y*r-Z*.36,-Y)
        # Leave the main door's full swing clear below the inner braces.
        if porch_base and abs(x)<1.3:
            beam(q-Z*.398,q+Y*.361+.015*Z,.065,.08,wood,.582,.009)
        else:
            beam(q-Z*.546,q+Y*.49+.028*Z,.065,.08,wood,.582,.009)
        box(x,y-.014,z-.075,.228,.229,.112,wood,.71,.011)
        box(x,y-.119,z-.105,.095,.072,.069,wood,.4,.008)
# Store spans of fixed frame triangles alongside the moving door nodes.
# Coordinates identify the aperture regardless of the order walls are built.
opening_spans={}
def aperture(origin):
    return tuple(round(float(c),3) for c in origin)

def start_frame():
    return {(g,m):len(mesh[1]) for g,parts in groups.items() if g.startswith('Vach_')
            for m,mesh in parts.items()}

def finish_frame(before,key):
    for g,parts in groups.items():
        if not g.startswith('Vach_'):continue
        for i,(m,mesh) in enumerate(parts.items()):
            start=before.get((g,m),0)
            end=len(mesh[1])
            if end>start:
                opening_spans.setdefault(key,[]).append([g,i,3*start,3*end])

def plaster(o,A,w,h,holes,hearth=None,*,framed=False):
    smoke_y=D if hearth is None else o[1]
    if hearth is None:hearth=(1.56,2.479)
    o=V(o);normal=A.cross(Z)
    def wall(a,b,l,t):
        if b-a<.01 or t-l<.005:return
        p=o+A*a+Z*l;L=A*(b-a);B=Z*(t-l)
        def paint(v,i,j):
            dirt=.163+.59*(1-exp(-3.56*(v.z-F)))+.064*sin(v.x*5+v.y*4)+u(-.061,.063)
            if side<0 and hearth and v.x>min(hearth)-.84 and v.y>smoke_y-1.06:
                stain=sum(exp(-((v.x-k-.049*sin(v.z*8))**2*5+(v.y-smoke_y)**2*2)) for k in hearth)
                dirt*=max(.187,1-(.69*stain+.127*sin(8*v.x+v.z)*stain)*min(1,v.z)*exp(-.4*(v.z-1.306)**2))
            if side>0 and 'bay_windows' in globals():
                # Short rain streaks below the sill, and damp at the plinth.
                dirt*=1-.13*exp(-max(0,v.z-F)*5)*(1+.36*sin(v.x*9+v.y*8))
                if l==F and 1<t<1.4:
                    along=(v-p).dot(A)
                    dirt*=1-.17*exp(-6*(t-v.z))*(.6+exp(-40*min(along,b-a-along)**2))
            return dirt
        for side in [1,-1]:
            sheet(p+normal*side*.104+(L if side<0 else zero),side*L,B,max(2,round(L.length*6)),max(2,round(B.length*6)),'daub',2.38,1,.016,paint)
        v=normal*.104
        face([p-v,p+v,p+v+B,p-v+B],'daub')
        face([p+L+v,p+L-v,p+L-v+B,p+L+v+B],'daub')
        face([p+v+B,p+L+v+B,p+L-v+B,p-v+B],'daub')
        face([p-v,p+L-v,p+L+v,p+v],'daub')
        if l==F:
            bounds.append([*(p[:2]),*((p+L)[:2]),.098])
            for side in [-1,1]:
                off=v*side+Z*.088
                beam(p+off,p+L+off,.058,.145,wood,.39,.01)
        # A branching hairline fracture lies slightly proud of the uneven mud.
        if t-l>.73 and b-a>.52:
            for _ in range(round((b-a)*1.35)):
                o1=p+L*u(.15,.85)+normal*.115+Z*u(.3,t-l)
                for j in range(8):
                    o2=o1-Z*u(.021,.07)+A*u(-.048,.046)
                    if o2.z<l:break
                    face([o1,o2,o2+A*.003,o1+A*.005],'704526',light=.65)
                    if j==2:face([o1,o1+A*.089-Z*.07,o1+.004*A],dark)
                    o1=o2
    # Terminate the plaster in the rebate of the square corner post.
    end=.101 if framed else 0
    for a,b,l,t in sorted(holes):
        wall(end,a,F,h);wall(a,b,F,l);wall(a,b,t,h);end=b
        before=start_frame()
        for x in [a,b]:
            p=o+A*x
            beam(p+Z*max(F,l-.07),p+Z*(t+(.008 if F<l<=1.9 else .086)),.259,.128,wood,.54,.012,normal)
            for z in [l+.105,t-.074]:
                knot(p+normal*.133+Z*z,normal)
        for z in [l,t]:
            if F<l<=1.9 and z==t:
                # Seat the head inside the opening, without an overhanging board.
                beam(o+A*(a+.058)+Z*z,o+A*(b-.058)+Z*z,.182,.108,wood,.65,.004)
                continue
            beam(o+A*(a-.137)+Z*z,o+A*(b+.137)+Z*z,.291,.108 if z>F else .065,wood,.65,.009)
        if l==F:
            if A==X and o.y==0:finish_frame(before,"entry")
            continue
        if l>1.9:
            for j in range(4):
                z=l+.098+j*.141
                beam(o+A*a+Z*z,o+A*b+Z*z,.163,.019,wood,.41,.004,normal*.866-Z*.5)
            continue
        divisions=7 if b-a<.65 else 9
        for i in range(1,divisions):
            p=o+A*(a+(b-a)*i/divisions)
            bamboo(p+l*Z,p+t*Z,u(.016,.024),.89)
        for z in [l+.21,t-.203]:
            beam(o+A*a+Z*z,o+A*b+Z*z,.063,.043,wood,.66,.004)
        finish_frame(before,aperture(o+A*a+Z*l))
        # Preserve V6 material variation downstream after removing the blind.
        for _ in range(25):u(0,1)
    wall(end,w-.101 if framed else w,F,h)
def scar(x,y,z,l,h,A):
    # Small lost areas of daub reveal woven lath and wood battens.
    origin=V((x,y,z));n=A.cross(Z);pts=[]
    for i in range(24):
        a=tau*i/24
        pts.append(origin+A*cos(a)*l*u(.56,1.14)+Z*(sin(a)*h*u(.64,1.17)+.043*cos(a)))
    for i in range(24):
        a,b=pts[i-1],pts[i]
        face([origin,a,b],dark,light=.47)
        face([a,b,b+(b-origin)*.19-n*.006,a+(a-origin)*.19-n*.006],'daub',light=.59)
    for s in [-.53,-.26,.03,.32,.6]:
        d=l*sqrt(1-s*s)*u(.62,.81)
        beam(origin-A*d+s*Z*h+n*.003,origin+A*d+s*Z*h+n*.003,.012,h*.156,wood,.38)
    for s in [-.54,-.08,.41]:
        beam(origin+s*A*l-Z*h*.654+n*.009,origin+s*A*l+Z*h*.69+n*.009,l*.112,.012,wood,.45,across=A)
# One aperture definition drives the plaster opening, frame and hinge axis.
def centered_window(span,width,sill,head):
    return ((span-width)/2,(span+width)/2,sill,head)

def window_at(origin,axis,hole):
    lo,hi,sill,head=hole
    return (V(origin)+axis*lo+Z*sill,axis,hi-lo,head)

# Between the corner and the first wall post. Leave the entry swing clear.
porch_left=centered_window(W-.911,.65,1.171,2.061)
west_window=centered_window(D,1.284,1.105,2.045)
east_window=centered_window(D,1.408,1.137,2.147)

def house(passage=None):
    group('Vach_dat_va_khung')
    saved=rng.getstate()
    plaster((-W,0,0),X,2*W,2.822,[(W+E-H-.057,W+E+H+.057,F,2.424),porch_left])
    plaster((W,D,0),-X,2*W,2.822,[(W-2.834,W-1.202,1.985,2.595)])
    # Preserve the original V6 random sequence for roof and furnishings.
    rng.setstate(saved)
    for _ in range(4263):u(0,1)
    plaster((-W,D,0),-Y,D,2.822,[west_window])
    # Isolate the side panel so replacing it never reseeds posts, roof or doors.
    if passage:
        group('_side_panel')
        mark=len(bounds)
    plaster((W,0,0),Y,D,2.822,[east_window])
    if passage:
        del groups['_side_panel'],anchors['_side_panel'],bounds[mark:]
        group('Vach_dat_va_khung')
        resume=rng.getstate()
        plaster((W,0,0),Y,D,2.822,[(*passage,F,2.399)],hearth=())
        rng.setstate(resume)
    for k in [-1,1]:
        for y in [0,D]:
            post(W*k,y,2.865,.109)
        if k<0:
            # Keep the original grain and thatch sequence after removing the intermediate post.
            for _ in range(7):rng.random()
        beam((k*W,-.102,2.749),(k*W,D+.133,2.749),.27,.157,wood,.44,.01)
        # Woven gable, secured all round with split bamboo.
        half=D/2
        for j in range(2):
            a,b=[(0,half),(half,D)][j];x=W*k
            points=[(x,a,2.752),(x,b,2.752),(x,half,4.593)]
            face(points,'split',[(a*.518,0),(b*.518,0),(half*.518,.894)],.63)
        for y in [0,D]:beam((W*k,y,2.79),(W*k,half,4.531),.157,.135,wood,.6)
        for i in range(1,9):
            y=D*i/9
            bamboo((k*(W+.056),y,2.763),(k*(W+.056),y,2.776+min(y,D-y)*.815),.033,.85)
        bamboo((k*(W+.089),.697,3.338),(k*(W+.089),D-.697,3.338),.043,.71)
    for y in [0,D]:
        beam((-W-.162,y,2.721),(W+.162,y,2.721),.265,.157,wood,.48,.009)
    for x in [-W+.061,-.911,1.571,W-.061]:
        post(x,-P,2.377,.077,True)
    for x in [-.911,1.571]:post(x,0,2.854,.086)
    beam((-W-.287,-P,2.327),(W+.287,-P,2.327),.15,.133,wood,.578,.012)
    for x in [-W+.061,-.911,1.571,W-.061]:
        for t in [-1,1]:
            for j in range(3):
                a=V((x+t*(.096+j*.012),-P-.081,2.265));b=a+Z*.144
                tube([a,b,b+Y*.158,a+Y*.158,a],.008,rope,5,.72,False)
    # Preserve the seeded detail sequence of the three original static panels.
    for _ in range(3*26):u(0,1)
    # Pegged sunshade over the long timber stack. Its two supports terminate on the wall.
    if passage:group('Che_cui')
    for yy in (2.506,3.513):
        beam((3.148,yy,.861),(4.269,yy,.741),.045,.071,wood,.565,.005)
        beam((3.19,yy,.345),(3.966,yy,.794),.047,.045,wood,.61,.003)
        box(3.22,yy,.645,.074,.077,.644,wood,.56,.006)
    for j in range(11):
        yy=2.45+j*.113
        beam((3.209,yy,.923),(4.308,yy,.804),.11,.037,wood,.554+.086*cos(j*2),.006)
        for x1 in [3.32,4.045]:
            z1=.945-.108*(x1-3.209)
            rod((x1,yy,z1-.01),(x1,yy,z1),.008,iron,7)
    if passage:group('Vach_dat_va_khung')
    scar(-2.765,-.111,.678,.103,.129,X)
    scar(W+.115,3.185,.628,.137,.119,Y)

    scar(-W-.116,1.292,.552,.207,.118,-Y)
    # Diamond ventilation lattice over the entrance
    box(E,-.137,2.56,1.76,.037,.14,dark,.412)
    for j in range(14):
        a=V((E-.78+j*.12,-.167,2.56))
        for side in [-1,1]:
            beam(a-X*.054-Z*.065*side,a+X*.054+Z*.065*side,.02,.019,teak,.903)
DOOR_PIN=.229
def doors():
    for s,name in [(-1,'Cua_trai'),(1,'Cua_phai')]:
        x=E+s*H
        group(name,(x,-DOOR_PIN,F+.032))
        edge=x-s*.016
        for j in range(6):
            w=(H-.022)/6
            xc=edge-s*(j+.5)*w
            box(xc,-.151+u(-.002,.002),1.299,w-u(.003,.006),.055,2.105-u(0,.007),wood,u(.47,.86),.005)
        # Recessed boards seal the plank joints. Right leaf carries the inner rebate.
        box(x-s*(H/2+.004),-.119,1.299,H-.024,.013,2.095,wood,.46,.001)
        if s>0:box(E,-.103,1.299,.053,.018,2.095,wood,.55,.002)
        for z in [.453,1.258,2.157]:
            for y in [-.197,-.105]:box(x-s*H*.5,y,z,H-(.082 if y>-.15 else .064),.052,.102,wood,.487,.009)
            moving_strap(x,s,z)
        beam((x-s*.067,-.105,.535),(x-s*(H-.062),-.105,1.176),.044,.073,wood,.59,.004)
        door_pull(E+s*.125)
        # Rough-cut plank cap above the hinge strap.
        box(x-s*.137,-.198,2.258,.18,.046,.035,wood,.491,.003)
        # Forged staples. The bar is pulled left before the two leaves move.
        for offset in ([.168,.318] if s<0 else [.074]):
            cx=E+s*offset
            staple(cx)
    inside_bolt()

def slope(sign,porch=False):
    # Irregular shell plus individually bent and torn blades, grouped into sheaves.
    w=3.595 if porch else 3.66
    y0,z0=(-2.075,2.421) if porch else ((-.296 if sign==1 else D+.645),2.862 if sign==1 else 2.55)
    y1,z1=(-.065,2.898) if porch else (D/2,4.644)
    def profile(x,t):
        belly=1-(x/w)**2
        sag=belly*(.058 if not porch else .024)+.012*sin(x*3.775+t)+.009*cos(x*2.115)
        droop=max(0,.081-t)**1.4*(1.16 if porch else .68)
        return V((x,y0+(y1-y0)*t,z0+(z1-z0)*t-sag-.074*sin(pi*t)-droop))
    side=(profile(0,.8)-profile(0,.44)).normalized()
    normal=X.cross(side).normalized()*sign
    # Exposed underside, with actual cords, rafters and purlins.
    surface([[profile(i*w/14,j/8)-normal*.063 for i in range(-14,15)] for j in range(9)],reed,[(i/8,j*.23)for j in range(9)for i in range(29)],.469,sign<0)
    steps=4 if porch else 7
    for j in range(steps):
        t=(j+.41)/steps
        tube([profile(w*i/8,t)-normal*.092 for i in range(-8,9)],.034,wood,7,.913)
    for i in range(-8,9):
        x=i*w/8*.977+u(-.017,.017)
        tube([profile(x,.034+j*.161)-normal*.143 for j in range(7)],u(.038,.057),wood,8,.672)
        bind(profile(x,.074)-normal*.143,side,.052,3)
    # Dense courses of compressed palm thatch. Each strip arcs down
    # over the lip beneath it, with short flat frays and sun-bleached ends.
    courses=6 if porch else (9 if sign==1 else 10)
    span=(profile(0,1)-profile(0,0)).length
    nseg=152
    for j in range(courses):
        tint=u(.818,1.04);off=u(0,1)
        def toe(x):
            # Overlapping, hand-tied bundles. Vary the lip without uncovering the decking.
            sweep=.14*sin(2.4*x+j*1.4)+.093*sin(5.1*x+j*3.6)
            clump=.069*cos(13*x+1.3*j)+.052*sin(37*x+j*1.8)+.045*sin(26*x+j)
            return (j+sweep+clump)/courses
        def tuft(x):
            return .018*cos(6*x+2*j)+.009*sin(18*x+j)+.007*sin(42*x+j)
        def sample(x,m):
            t=toe(x)+m/courses
            height=.019+.094*exp(-.78*max(0,m)) + tuft(x)
            if m<0:height+=m*.119
            return profile(x,t)+normal*height
        rows=[];uv=[];ls=[]
        for m,shade in [(-.051,.42),(.075,.89),(.438,1),(1.38,.76)]:
            row=[]
            for i in range(nseg+1):
                x=w*(2*i/nseg-1);q=sample(x,m)
                if m<0:q-=normal*(.166 if j==0 else .055)
                row.append(q)
                uv.append((off+x*.624+.008*sin(x*6+j)*m,.11+off*.56+m*.418))
                ls.append(shade*tint*(.924+.11*sin(3*x+j*.739)+u(-.093,.083)-.275*exp(-((x+1.71)**2+(j-1.47)**2*.27))-.22*exp(-((x-2.781)**2+(j-4)**2*.156))))
            rows.append(row)
        surface(rows,reed,uv,ls,sign<0)
        for idx in [0,-1]:face([row[idx] for row in rows],dark)
        for i in range(118 if j else 252):
            x=u(-w+.012,w-.012);delta=u(.002,.010)
            bend=u(.04,.218 if not j else .167)*(.88+.24*cos(8*x+j))
            drift=u(-.024,.024)+.014*sin(x*13+j)
            a=sample(x,.56)-normal*.009
            b=sample(x,.077)+normal*u(.001,.012)
            c=sample(x,0)-side*bend*.51+normal*.001+X*drift*.43
            d=sample(x,0)-side*bend-Z*(bend*.19+.019)+X*drift
            edge=X*delta
            tone=pick(['987648','91704c','a48255','75573a','b59467','ad8e5c','c29d69'])
            verts=[a-edge,a+edge,b-edge,b+edge,c-edge,c+edge,d-edge*.66,d+edge*.68+side*.006]
            face1=[(0,1,3),(0,3,2),(2,3,5),(2,5,4),(4,5,7),(4,7,6)]
            emit(verts,face1 if sign<0 else [t[::-1] for t in face1],tone,norm=[normal]*4+[normal*.977-side*.213]*4,lights=[tint*k for k in [.85,.88,1,.94,.81,.97,.68,.75]])
    for s in [-1,1]:
        x=s*w
        tube([profile(x,t)+normal*.039 for t in [0,.085,.31,.65,.94,1]],.096,reed,10,.946)
        tube([profile(x+s*.09,t)+normal*.055 for t in [.006,.08,.315,.65,.96,1]],.045,wood,9,.756)
        for j in range(8):
            p=profile(x+s*.09,.058+j*.127)+normal*.054
            bind(p,side,.045,2)
    for x in [-3.4,-1.884,1.305,3.386]:
        if porch and abs(x)<3:continue
        path=[profile(x+.023*sin(j*.85+x),.04+j*.076)+normal*(.119+.009*sin(2.38*j)) for j in range(13)]
        tube(path,.022,wood,10,.688)
        for j in (1,5,9,11):bind(path[j],side,.023,2)
    if not porch:
        for t in [.115,.779]:
            tube([profile(x*w/12,t)+normal*.126 for x in range(-12,13)],.017,wood,8,.654)
def roof(with_porch=True):
    group('Mai_thao_roi')
    for sign in [-1,1]:slope(sign)
    if with_porch: slope(1,True)
    def ridge(x):
        return V((x,D*.5,4.653+.071*(x/3.7)**2+.018*sin(3.92*x)))
    tube([ridge(j*.152)for j in range(-25,26)],.215,reed,16,.864)
    for side in [-1,1]:
        tube([ridge(j*.152)+Y*.187*side+Z*.104 for j in range(-25,26)],.037,wood,9,.74)
    for i in range(-8,9):
        x=i*.45+u(-.057,.055);p=ridge(x)
        ring(p,.217,.014,dark,12,X)
        ring(p+.029*X,.22,.008,rope,12,X)
    # Tapered pegs through the scarf joints hold the central crossbeam.
    for x in [-W,-.911,1.571,W]:
        for y in [.04,D/2,D-.04]:
            box(x,y,2.584,.173,.205,.202,wood,.56,.008)
            rod((x-.113,y,2.59),(x+.113,y,2.59),.022,dark,10)
            bind((x,y-.126,2.587),Y,.108,3)
    beam((-W-.46,D/2,4.314),(W+.46,D/2,4.314),.181,.181,wood,.58,.013)
    for x in [-W,-.911,1.571,W]:
        beam((x,-.19,2.588),(x,D+.18,2.588),.138,.18,wood,.62,.009)
        rod((x,D/2,2.586),(x,D/2,4.311),.083,wood,10,.68)
        for s in [1,-1]:
            beam((x,D/2+s*2.19,2.575),(x,D/2,4.318),.135,.139,wood,.62,.009)
            beam((x,D/2+s*1.181,2.584),(x,D/2,3.502),.098,.099,wood,.62,.009)
            beam((x,D/2+s*1.022,2.61),(x,D/2+s*1.022,3.515),.071,.072,wood,.73,.006)
        bind((x,D/2,3.507),Z,.089)
        if with_porch:
            if 'culm' in mats:
                # Fixed porch ties now belong to the frame even with the roof off.
                u(0,1);u(0,1)
            else:beam((x,-P,2.305),(x,.058,2.724),.123,.116,wood,.53,.01)
    # Retain the V6 random sequence for the furnishings after removing loose gable scraps.
    for _ in range(44):
        u(0,1);u(0,1);pick([aged,dark,teak])

def bench(x,y,w,d,h,style=False,mat=wood):
    top=F+h
    for i in [-1,1]:
        for j in [-1,1]:
            a=V((x+i*(w/2-.079),y+j*(d/2-.068),F))
            beam(a,a+Z*(h-.031),.083,.089,mat,.92,.009)
            if style:
                box(a.x,a.y,F+.062,.111,.114,.117,mat,.81,.012)
                box(a.x,a.y,top-.178,.113,.114,.041,mat,.648,.008)
        box(x,y+i*(d/2-.072),top-.092,w-.099,.053,.118,mat,.79,.006)
        box(x+i*(w/2-.085),y,top-.09,.069,d-.061,.111,mat,.68,.006)
        box(x+i*(w/2-.079),y,F+(.315 if cur is groups.get('Ke_bep') else .155),.048,d-.092,.066,mat,.61,.005)
        if style:
            for j in [-1,1]:
                beam((x+i*(w/2-.079),y+j*(d/2-.081),top-.271),(x+i*(w/2-.291),y+j*(d/2-.081),top-.062),.05,.059,mat,.73)
    n=ceil(d/.17)
    for i in range(n):
        py=y+d*((i+.5)/n-.5)
        box(x,py,top-.024,w+u(-.009,.005),d/n-u(.002,.005),.048,mat,u(.648,.792),u(.002,.004))
        for sign in [-1,1]:
            px=x+sign*(w*.5-.085)
            rod((px,py,top-.009),(px,py,top+.001),.0065,iron,8)
            if i%2:
                a=V((x+sign*(w*.5-.009),py+.028,top+.0006))
                face([a,a-sign*X*u(.05,.163)+Y*.009,a+Y*.0025],aged,light=.4)
    if cur is not groups.get('Ke_bep'):
        for sy in [-1,1]:
            for sx in [-1,1]:
                k=V((x+sx*(w/2-.078),y+sy*(d/2-.024),top-.091))
                rod(k-Y*sy*.04,k+Y*sy*.001,.008,'rings',10,.56)
                if style:
                    a=V((x+sx*(w/2-.113),y+sy*(d/2-.067),top-.142))
                    b=a-X*sx*.173
                    profile=[a-Z*.114,a+.009*Z,b+.009*Z,b+X*sx*.041-Z*.033,a-X*sx*.061-Z*.053]
                    for sign in (-1,1):
                        edge=[p+Y*.019*sign for p in profile]
                        face(edge,wood,[(p.x,p.z) for p in edge],.63)
                    for t,q in enumerate(profile):
                        p=profile[t-1]
                        face([p+Y*.019,q+Y*.019,q-Y*.019,p-Y*.019],wood,light=.64)
    # Exposed tenons and two pegged long rails on each low stool.
    state=rng.getstate()
    if not style and any(cur is groups.get(k) for k in ('Ghe_ngoai','Ghe_trong')):
        for side in (-1,1):
            y0=y+side*(d/2-.068)
            box(x,y0,F+.115,w-.158,.029,.04,wood,.54,.004)
            for end in (-1,1):
                p=V((x+end*(w/2-.079),y0,F+.115))
                rod(p+X*end*.037,p+X*end*.044,.008,'rings',10,.65)
    if style:
        for sx in (-1,1):
            for sy in (-1,1):
                p=V((x+sx*(w/2-.079),y+sy*(d/2-.068),top-.158))
                rod(p+Y*sy*.054,p+Y*sy*.059,.007,'rings',10,.49)
    rng.setstate(state)
    for i in range(2 if cur is groups.get('Ban_tra') else 0):
        a=V((x-w*.29,y-.15*d,top+.0007))+Z*i*.0002
        for j in range(26):
            def point(k,r):return a+V((cos(k*.241+i)*r,sin(k*.241+i)*r,0))
            if (j+3*i)%5:face([point(j,.051+i*.004),point(j+1,.051+i*.004),point(j+1,.053+i*.004),point(j,.053+i*.004)],'765438',light=.87)
    block(x,y,w,d)
def bed():
    group('Giuong_chieu')
    x=-2.044;y=2.766;z=F+.478
    bench(x,y,1.608,2.245,.478,True)
    for i in [-1,1]:
        for j in [-1,1]:
            p=V((x+i*.739,y+j*1.032,z-.064))
            lathe(p,[(.064,0),(.059,.232),(.069,.248),(.046,.27),(.066,.294),(.063,.329),(.037,.359)],wood,10,light=.679)
    box(x,y+1.049,z+.124,1.48,.071,.225,wood,.529,.011)
    box(x,y-1.049,z+.031,1.48,.056,.079,wood,.587,.006)
    group('Chieu_coi')
    sheet((x-.701,y-.998,z+.003),X*1.402,Y*1.996,12,18,'rattan',1.427,.94,.001)
    for i in [-1,1]:
        box(x+i*.684,y,z+.01,.031,2,.013,rust)
        for j in range(3):
            box(x,y+i*(.968-.036*j),z+.009,1.405,.024,.01,[rust,indigo,rust][j])
    # Cotton pillow, with a pinched seam instead of a beveled block.
    for i in [-1,1]:
        group('Goi_trai' if i<0 else 'Goi_phai')
        # A lightly compressed cotton shell with a narrow sewn welt.
        center=V((x+i*.333,y+.674+i*.049,z+.06584))
        for sign in (-1,1):
            rows=[]
            for j in range(37):
                v=-cos(pi*j/36)
                row=[]
                for k in range(53):
                    a=-cos(pi*k/52)
                    fullness=max(0,(1-v*v)*(1-a*a))**.42
                    fold=(sin(36*a+3*v)+.7*cos(53*a-6*v))*v**8+sin(41*v-4*a)*a**8
                    height=.0035*cos(5*a-3*v)+.004*fold
                    if sign>0:
                        height+=fullness*(.116-.038*exp(-6*((a+.16*i)**2+(v-.18)**2))+.012*fold)
                    else:height=max(-.062,height-.098*fullness)
                    row.append(center+V((.314*a*(1-.046*v**8),.198*v*(1-.066*a**8)+.009*i*a,height)))
                rows.append(row)
            surface(rows,'cloth',[((.5-.5*cos(pi*k/52))*1.7,.5-.5*cos(pi*j/36)) for j in range(37) for k in range(53)],.94,rev=sign<0)
            colors=cur['cloth'][3]
            for k in range(53):
                if min(k,52-k) in (9,10,11):
                    for j in range(37):
                        colors[-37*53+j*53+k]=rgb('506d70' if k in (10,42) else 'b4aa89')
        tube(rows[0]+[r[-1]for r in rows[1:]]+rows[-1][-2::-1]+[r[0]for r in rows[-2::-1]],.0017,'cloth:bbab88',7)
    group('Chan_vai')
    # A rumpled checked quilt falls over the open long edge of the bed.
    rows=[];uv=[]
    for j in range(27):
        row=[]
        for i in range(37):
            t=i/36;f=j/26
            a=min(t,.825);hang=max(0,t-.825)
            xx=x-.616+1.792*a+.021*sin(3.77*f+1.01)+.038*sin(hang*16)
            yy=y-.945+1.15*f+.048*sin(13*t+f*8)+.122*t*f
            fold=exp(-((t-.644+.127*f)**2/.003))*exp(-((f-.66)**2/.096))
            fold+=.54*exp(-((f-.287+.193*t)**2/.006))*t**1.3
            fold+=.278*exp(-((f-.355-.13*sin(t*7))**2/.005))*(1-t)**1.9
            zz=z+.023+.012*sin(17*t+5*cos(6*f))+.006*cos(51*t+7*f)+.085*fold
            zz+=(.036+.078*t)*exp(-87*(f-.883+.073*cos(6*t))**2)
            zz-=hang*2.25*(.88+.151*sin(9*f)+.08*cos(17*f))
            if t<.825:zz=max(zz,z+.018)
            row.append(V((xx,yy,zz)));uv.append((t*2.29,f*1.88))
        rows.append(row)
    surface(rows,'khan',uv,[.83+.09*sin(i*.82+j*.18)+.035*cos(i*.4-j*.3)
                             for j in range(len(rows)) for i in range(len(rows[0]))])
    underside=[[p-Z*.007-X*.004*max(0,(i-29)/7) for i,p in enumerate(row)] for row in rows]
    surface(underside,'cloth',uv,.68,rev=True)
    for a,b in [(rows[0],underside[0]),(rows[-1],underside[-1])]+[
            ([row[i] for row in rows],[row[i] for row in underside]) for i in (0,-1)]:
        surface([a,b],'cloth:526167')
    for seam in (rows[0],rows[-1],[r[-1] for r in rows],[r[0]for r in rows]):
        tube([p-Z*.003 for p in seam],.0057,indigo,6)
    edge=[r[-1] for r in rows]
    for j in range(51):
        a=edge[j//2].lerp(edge[j//2+1],(j%2)/2)
        tube([a,a+X*.003-Z*.01,a+Y*(.006*sin(2*j))-Z*(.024+.006*cos(4*j))],[.0027,.0021,.001],cream,4)
    group('Khan_treo')
    # Isolate the fringe detail from the seeded placement of the other props.
    towel_seed=rng.getstate()
    # The two end brackets leave a clear span for both tails of the scarf.
    rod((-2.955,.418,1.913),(-2.955,1.347,1.913),.032,wood,26,.76)
    for y0 in (.554,1.23):
        rod((-3.016,y0,1.91),(-2.825,y0,1.945),.016,wood,14,.72)
        rod((-2.851,y0,1.938),(-2.851,y0,1.978),.005,'metal:775539',12)
    rod((-2.851,.499,1.961),(-2.851,1.286,1.961),.015,wood,30,.76)
    cloth=hanging_towel(-2.851,.663,1.961,.015,.455,.509,.641,55)
    for hem in [cloth[0],cloth[-1]]:
        tube(hem,.0017,'cloth:c7b791',6)
        for n,q in enumerate(hem):
            tube([q,q-Z*.011+Y*.002,q-Z*(.022+.005*sin(n))],[.0017,.0012,.0006],cream,4)
    rng.setstate(towel_seed)
    for _ in range(51):rng.random()
    group('Man_tuyn')
    # Bed posts support a gathered mosquito net. The tied cloth is pleated around its rail.
    for x0 in [x-.739,x+.739]:
        for y0 in [y-1.032,y+1.032]:
            bamboo((x0,y0,z+.265),(x0,y0,2.302),.021,.78)
            bind((x0,y0,2.21),Z,.022,3)
        rod((x0,y-1.082,2.246),(x0,y+1.082,2.246),.019,wood,9)
    for sy in [-1,1]:
        rod((x-.78,y+sy*1.032,2.266),(x+.78,y+sy*1.032,2.266),.018,wood,9)
    for side in [-1,1]:
        rows=[]
        for j in range(21):
            t=j/20;row=[]
            for k in range(30):
                f=k/29;v=f*2-1
                gather=.045+.13*max(0,1-t*1.44)**1.37+.139*max(0,t-.684)*2
                row.append(V((x+side*(.726+gather*v),y+.978+(.008+.035*abs(.683-t))*sin(42*f+t*3),2.266-1.428*t+.061*cos(v*4)*t**3)))
            rows.append(row)
        surface(rows,'muslin',lights=.852)
        bind((x+side*.726,y+.978,1.264),Z,.059,4)
    for side in [-1,1]:
        rows=[]
        for j in range(9):
            row=[]
            for i in range(41):
                t=i/40;f=j/8
                row.append(V((x+side*(.739+.023*sin(t*63+f*2)),y+2.064*(t-.5),2.29-.129*sin(pi*t)-f*(.059+.148*sin(pi*t))+.013*cos(t*38+f))))
            rows.append(row)
        surface(rows,'muslin',lights=.829)
        tube(rows[-1],.006,'c3b497',6)
    surface([[V((x+(i-10)*.0739,y+(j-10)*.1032,2.275-.129*sin(pi*j/20)-.03*sin(i*.314))) for i in range(21)]for j in range(21)],'muslin',lights=.81)
    for j in range(2):
        sy=y-.984+j*1.987
        cover=[]
        for f in range(5):
            row=[]
            for i in range(47):
                t=i/46
                row.append(V((x+1.468*(t-.5),sy+.022*cos(i*1.23),2.281-.023*f-.16*(f*.25)*sin(t*pi)**2)))
            cover.append(row)
        surface(cover,'muslin')
        tube(cover[-1],.005,'b6ac94',5)
    group('Phen_ngan')
    for v in [2.934,4.219]:
        for h in (.355,1.221,2.147):
            bind((-1.062,v,h-.021),Z,.044,4)
        bamboo((-1.062,v,F),(-1.062,v,2.298),.04,.77)
    for h in [.353,1.232,2.156]:
        bamboo((-1.032,2.901,h),(-1.032,4.246,h),.029,.69)
    sheet((-1.063,2.937,.35),Y*1.284,Z*1.815,14,12,'reedmat',.934,.775,.009)
    block(-1.07,3.574,.077,1.332)
    group('Ruong_ao')
    bx=-1.99;by=1.253
    block(bx,by,1.302,.476)
    for a in [-1,1]:
        for b in [-1,1]:box(bx+a*.561,by+b*.169,F+.052,.09,.09,.104,wood,.514,.009)
    box(bx,by,F+.257,1.277,.461,.377,wood,.707,.01)
    box(bx,by,F+.481,1.293,.476,.067,wood,.528,.008)
    for a in [-1,1]:
        for k in [.095,.417,.48]:
            box(bx+a*.563,by-.236,F+k,.146,.018,.034,'iron',.54,.004)
        box(bx+a*.499,by,F+.519,.047,.462,.008,'iron',.425)
    box(bx,by-.237,F+.427,.092,.017,.121,'metal:875730',1,.011)
    ring((bx,by-.262,F+.376),.028,.006,'metal:996533',24,Y)
    rod((bx,by-.238,F+.404),(bx,by-.268,F+.404),.009,'metal:795028',16)
    for s in [-1,1]:
        box(bx+s*.50,by-.237,F+.466,.048,.014,.104,'iron',.481,.002)
        box(bx+s*.49,by+.238,F+.44,.073,.019,.139,'iron',.483,.003)
        rod((bx+s*.49-.044,by+.251,F+.447),(bx+s*.49+.044,by+.251,F+.447),.012,'metal:564b38',16)
        for z0 in [.095,.417,.48]:
            for off in [-.048,.048]:
                x0=bx+s*.563+off
                rod((x0,by-.239,F+z0),(x0,by-.248,F+z0),.006,'metal:c48f54',12)
        for j in range(2):
            yy=by-.075+j*.15
            rod((bx+s*.626,yy,F+.337),(bx+s*.659,yy,F+.337),.014,'metal:715032',10)
        tube([V((bx+s*.656,by+.075*cos(pi*j/16),F+.337-.096*sin(pi*j/16))) for j in range(17)],.009,'metal:976435',10)
    for z0 in [.143,.249,.353]:
        box(bx,by-.231,F+z0,1.252,.0018,.0025,'422b1d')
    # A handwoven sleeping mat at the foot of the bed.
    group('Dem_ngoi')
    sheet((-2.709,.268,F+.001),1.272*X,.582*Y,16,9,'rattan',1.263,.881,.002)
    for j in [0,1]:
        for i in range(3):
            box(-2.668+1.19*j+.014*i,.559,F+.004,.009,.58,.003,[rust,indigo,rust][i])

def brew():
    x=1.847;y=1.16;z=F+.645
    group('Chieu_tra')
    sheet((.969,.276,F+.003),X*1.809,Y*1.757,15,19,'rattan',1.671,.761,.002)
    for j in [0,1]:
        for k in range(4):
            box(1.873,.316+1.644*j+.012*k,F+.005,1.799,.009,.003,[rust,indigo,indigo,rust][k])
    group('Ban_tra')
    bench(x,y,1.229,.686,.645,True)
    for j in [-1,1]:
        group('Ghe_ngoai' if j<0 else 'Ghe_trong')
        bench(x+j*.092,y+.621*j,.995,.247,.336)
    group('Khay_dong')
    lathe((x,y,z),[(.228,0),(.257,.004),(.27,.009),(.279,.024),(.278,.029),(.273,.03),(.268,.021),(.254,.011),(.24,.009)],'metal:987449',64)
    for r in [.231,.24,.104,.113]:
        ring((x,y,z+.009),r,.0017,'metal:c29457',48)
    ring((x,y,z+.028),.278,.0028,'metal:ad8b55',60)
    # Chased scallops on the brass tray. Leave the centre and the cup seats flat.
    for j in range(40):
        pts=[]
        for n in range(9):
            t=(j+n/8)*tau/40
            pts.append(V((x,y,z+.0091))+radial(t)*(.226-.012*sin(n*pi/8)))
        tube(pts,.00086,'metal:755031',4,cap=False)
    ring((x,y,z+.0011),.218,.0011,'metal:845433',48)
    group('Am_tra')
    teapot(V((x,y,z+.0087)))
    for i,a in enumerate([.69,1.414,2.327,3.946,5.116]):
        group('Chen_'+str(i+1))
        center=V((x+(.176+.009*sin(i))*cos(a),y+(.176+.009*sin(i))*sin(a),z+.009))
        bowl(*center,.47)
        if i in (1,2,4):
            # Dark infusion with a raised amber meniscus at the inner glaze.
            profile=[(.03153,.0263,'b16a22'),(.03105,.02545,'a55a19'),
                     (.0305,.02515,'814115'),(.023,.0251,'6c3112'),(.009,.0251,'56240d')]
            surface([[center+radial(tau*j/80)*r+Z*h for j in range(81)]
                     for r,h,_ in profile],'glass:ffffff',
                     lights=[1]*(81*len(profile)))
            colors=cur['glass'][3]
            colors[:]=[rgb(col) for _,_,col in profile for j in range(81)]
            face([center+.009*radial(tau*j/80)+Z*.0251 for j in range(80)],'glass:56240d')
    group('Dia_oi')
    fx=x+.424;fy=y-.016
    lathe((fx,fy,z),[(.078,0),(.087,.007),(.113,.016),(.143,.035),(.149,.043),(.148,.048),(.143,.046),(.117,.027),(.086,.016),(.05,.014)],'glaze:ebe0c7',88)
    ring((fx,fy,z+.045),.146,.0023,'glaze:245566',96)
    ring((fx,fy,z+.036),.13,.0011,'glaze:446986',96)
    saved=rng.getstate()
    for i,a in enumerate([.26,2.344,4.465]):
        cx=fx+.065*cos(a);cy=fy+.065*sin(a)
        scale=[1,.938,.881][i]
        rows=[];colors=[]
        for j in range(25):
            t=pi*j/24;row=[]
            for k in range(41):
                theta=tau*k/40
                r=.055*(1+.117*cos(t)+.027*sin(6*theta+t+i)+.03*cos(3*theta+i))*sin(t)**.82
                row.append(V((cx+scale*(r*cos(theta)+.006*cos(t)),cy+scale*r*sin(theta),z+.017+scale*(.053-.052*cos(t)-.006*max(0,-cos(t))**9))))
                colors.append((.87+.14*sin(t)+.077*sin(theta*3+t*4+i))*(1-.45*abs(cos(t))**12))
            rows.append(row)
        surface(rows,'fruit:'+['b4bb57','89a344','c8b955'][i],lights=colors)
        for k in range(85):
            j=rng.randrange(4,21);v=rng.randrange(40)
            dot=rows[j][v];side=radial(tau*v/40+pi/2)*u(.00027,.00083)
            along=(rows[j+1][v]-rows[j-1][v]).normalized()*.00089
            dot+=side.cross(along).normalized()*.00015
            face([dot-side,dot+side,dot+along],pick(['90753c','756533','c3ae69']))
        stem=rows[-1][0]
        rod(stem,stem+Z*.023+X*.005,.003,dark,7)
        v=V((cos(a),sin(a),0));w=v.cross(Z)
        if i!=2:
            # Elliptical curved guava leaf and midrib attached to the stem.
            stem+=X*.004
            surface([[stem+.018*Z+.071*t*v+sin(pi*t)*(.018*w*j+.019*Z) for j in [-1,0,1]] for t in [0,.13,.3,.5,.7,.86,1]],'leaf:'+['618338','507333'][i])
            tube([stem+.018*Z+.071*t*v+sin(pi*t)*.019*Z for t in [0,.13,.3,.5,.7,.86,1]],.0009,'80904a',4)

            for k in range(1,6):
                t=k*.13
                q=stem+.018*Z+.071*t*v+sin(pi*t)*.019*Z
                for side in (-1,1):
                    tube([q,q+v*.006+side*w*.014*sin(t*pi)+Z*(.005*cos(pi*t))],.00037,'9eaf69',4)
    rng.setstate(saved)
    for _ in range(3*13*21+5):rng.random()

def rack():
    group('Chan_bat')
    x=.078;y=3.961
    block(x,y,1.697,.573)
    for i in [-1,1]:
        for j in [-1,1]:
            a=V((x+i*.79,y+j*.233,F))
            beam(a,a+Z*1.748,.069,.079,wood,.62,.007)
    for z in [F+.12,F+.521,F+1.542]:
        box(x,y+.211,z,1.68,.074,.087,wood,.65)
    for j in range(9):
        box(x-.693+j*.171,y+.222,F+.973,.162,.033,1.331,wood,u(.417,.682))
    for i,z in enumerate([.385,.888,1.344,1.844]):
        group('Chan_bat')
        box(x,y,z,1.742,.567,.041,wood,.55,.007)
        box(x,y-.26,z+.034,1.742,.037,.061,wood,.624)
        for sign in [-1,1]:
            rod((x+sign*.79,y-.291,z+.026),(x+sign*.79,y-.264,z+.026),.008,'metal:4a4033',9)
        if i==3:
            for k in range(8):
                dx=(k-3.5)*.183
                for s in [-1,1]:
                    beam((x+dx,y-.238,z-.065),(x+dx+s*.088,y-.238,z-.024),.033,.023,wood,.528,.002)
        if i==0:
            for j in range(3):
                group('Vo_'+str(j+1))
                scale=[.546,.588,.526][j];xx=x-.471+.456*j
                vessel(xx,y,z+.021,scale,['glaze:793c22','glaze:545c43','glaze:934632'][j])
                lathe((xx,y,z+.021+.668*scale),[(.114,0),(.116,.005),(.112,.022),(.061,.031),(.021,.04),(.016,.055),(.023,.062),(.016,.074)],wood,32,light=.61)
        if i==1:
            for j in range(5):
                group('Bat_'+str(j+1))
                for k in range([3,2,4,2,3][j]):
                    bowl(x+(j-2)*.278+u(-.001,.001),y-.05+.015*sin(j*2),z+.021+k*.0304,1.08)
        if i==2:
            for j in range(4):
                group('Hu_'+str(j+1))
                lathe((x-.563+j*.348,y,z+.022),[(.087,0),(.116,.022),(.123,.047),(.124,.102),(.117,.174),(.108,.191),(.084,.217),(.076,.252),(.075,.277),(.085,.286),(.086,.3),(.08,.304)],pick(['glaze:596744','glaze:365c53','glaze:a77749']),36)
                lathe((x-.563+j*.348,y,z+.326),[(.085,0),(.092,.006),(.092,.02),(.08,.03),(.039,.033),(.027,.042),(.024,.055),(.019,.059)],wood,32,light=.7)
                for zz,rr in [(.101,.125),(.118,.125),(.264,.077)]:
                    ring((x-.563+j*.348,y,z+zz),rr,.0035,'glaze:c2a070',20)
    group('Ro_tre')
    basket(x-.235,y,1.8691,.263,.184)
    for i in range(2):
        group('Lop_'+str(i+1))
        vessel(x+.287+i*.279,y,1.865,.454,'glaze:734128')
    group('Day_ot')
    o=V((x+.804,y-.263,1.767))
    # Peg and tied loop on the front upright. One continuous load-bearing cord.
    state=rng.getstate()
    rod(o+Y*.04,o-Y*.074,.008,wood,10,.54)
    ring(o-Y*.05,.012,.003,'coir:a27846',14,Y)
    tube([o-Y*.05+Z*.012,o-Y*.064,o-Y*.122-Z*.445],.0045,'coir:966839',7)
    rng.setstate(state)
    o_start=o
    for i in range(2):
        base=o_start-Z*.22*i-Y*.026*i
        tube([base-Y*.054,base-Y*.068,base-Y*.105-Z*.229],.004,'coir:a27d42',6)
        for j in range(11):
            a=j*2.39+i*.89+.13*sin(j*8)
            o=base-Y*(.068+.0031*j)-Z*(j*.019)
            tip=o+V((.072*cos(a+.09*j),-.032+.041*sin(a),-.089-.019*cos(2.14*j)))
            v=radial(a)
            tip+=Z*.012*sin(3*j+i)+Y*.009*cos(2*j+i)
            path=[];radii=[]
            for k in range(15):
                t=k/14
                path.append(o.lerp(tip,t)+v*(.017*sin(pi*t))+.006*sin(2*pi*t+a)*X*t)
                radii.append((.0005+.0148*(1-t**1.7)*(.32+.68*(1-exp(-18*t))))*(1+.09*sin(a*4)))
            tube(path,radii,'fruit:'+pick(['812213','b83112','a8160a','c23b11']),18)
            tube([o+Z*.012,o,path[1],path[2]],[.0025,.004,.009,.012],'506027',12)
            state=rng.getstate()
            end=path[2]
            for k in range(5):
                d=radial(k*tau/5+a)
                face([end+d*.012,end+radial(k*tau/5+a+.6)*.012,path[3]+d*.014],'485323')
            rng.setstate(state)
def rounded_profile(points,steps=2):
    for _ in range(steps):
        points=[points[0]]+[tuple(x*t+y*(1-t) for x,y in zip(a,b))
                           for a,b in zip(points,points[1:]) for t in (.75,.25)]+[points[-1]]
    return points

def ca_rang(x,y):
    # One continuous fired clay shell. The low front apron carries the fuel.
    outline=[]
    for j in range(181):
        t=-pi/4+j*pi*1.5/180
        outline.append((.286*cos(t),.286*sin(t),cos(t),sin(t),.266+.005*sin(3*t)))
    for side in (-1,1):
        flank=[]
        for j in range(1,17):
            t=j/16
            width=.20223-.085*t*(1-t)+.008*t
            flank.append((side*width,-.20223-.259*t,side,0,.064+.198*(1-t)**2.5))
        if side<0:
            outline.extend(flank)
            for j in range(1,36):
                t=pi+j*pi/36
                outline.append((.21023*cos(t),-.46123+.15*sin(t),cos(t),sin(t),.064+.016*sin(t)))
        else:outline.extend(flank[::-1])
    outline.append(outline[0])
    base=V((x,y,F+.083))
    rows=[];uv=[];lights=[]
    # Roll the lip over into the soot-darkened fire chamber.
    # Form the three supports from the same courses as the wall. The section
    # curves up, over the pot seat and returns to the inside of the chamber.
    seat=[(.274,0),(.282,.005),(.286,.044),(.285,.108),(.278,.194),
          (.258,.251),(.237,.288),(.211,.316),(.184,.332),(.163,.335),
          (.154,.333),(.151,.322),(.169,.269),(.211,.088),(.208,.027),(.196,.024)]
    for inset,level,offset,light in [(.012,0,0,.56),(.004,0,.005,.83),(0,.16,0,.95),
            (.001,.39,0,.88),(.003,.69,0,.96),(.006,.89,0,.78),(.009,1,-.015,.86),(.012,1,-.005,.95),(.018,1,0,1),
            (.041,1,0,.84),(.055,1,-.006,.67),(.061,1,-.014,.54),(.065,.59,.008,.35),
            (.07,.18,.019,.31),(.078,0,.027,.26),(.09,0,.024,.21)]:
        row=[]
        for j,(a,b,nx,ny,height) in enumerate(outline):
            z=height*level+offset+level**2*(.0024*sin(21*a+11*b)+.0016*cos(52*b-7*a))
            delta=(atan2(b,a)-pi/2+pi/3)%(tau/3)-pi/3
            weight=cos(pi*.5*min(1,abs(delta)/.46))**2 if j<=180 or j==len(outline)-1 else 0
            sr,sz=seat[len(rows)]
            dr=inset+weight*(.286-sr-inset)
            z+=(sz-z)*weight
            row.append(base+V((a-dr*nx,b-dr*ny,z)))
            uv.append((j*19/(len(outline)-1),7.8*(z if inset<.018 else 2*height-z)+inset*7.8))
            plume=.56+.17*sin(14*a+9*b)+.12*cos(19*b-30*a)+.06*sin(56*a+33*b)
            soot=min(.93,(.4+plume)*level**3*min(1,height/.23)**2)
            weather=.86+.08*sin(17*a+11*b+z*9)+.04*cos(43*a-18*b+z*39)
            lights.append(light*((1-soot)*(1-weight)+weight*(.65-.39*level))*weather)
        rows.append(row)
    surface(rows,'clay:9b654a',uv,lights)
    for rim,rev,tone in [(rows[0],True,'clay:98492b'),(rows[-1],False,'clay:654233')]:
        center=base+V((0,-.116,rim[0].z-base.z))
        for a,b in zip(rim,rim[1:]):
            pts=[center,b,a] if rev else [center,a,b]
            face(pts,tone,[(p.x*7.8,p.y*7.8) for p in pts])

def dishes(x,y,h):
    # Burnished earthenware, blackened below the shoulder, with a fitted cover.
    profile=rounded_profile([(.067,0),(.09,0),(.122,.013),(.166,.041),(.195,.078),
        (.207,.119),(.205,.161),(.191,.192),(.162,.221),(.159,.24),
        (.178,.248),(.179,.26),(.172,.266),(.157,.266),(.153,.256),(.154,.248)])
    lathe((x,y,h),[(r,z,.23+.8/(1+exp((.076-z)*38))) for r,z in profile],'fired:894e32',112)
    # Smoke gathers unevenly around the foot, below the fired shoulder.
    pts,_,_,colors,_=cur['fired']
    for j,p in enumerate(pts):
        a=atan2(p.y-y,p.x-x)
        soot=1/(1+exp(65*(p.z-h-.068-.011*cos(3*a)-.008*sin(5*a))))
        height=p.z-h
        thrown=.94+.037*sin(height*425+.6*sin(a*3))+.025*cos(height*161+a*.0)
        firing=.965+.082*sin(3*a+height*26)+.058*sin(7*a-height*31)
        colors[j]=tuple(v*thrown*firing*(1-soot*k) for v,k in zip(colors[j],(.82,.44,.08)))
    lid=rounded_profile([(.15,0),(.166,.001),(.168,.008),(.163,.013),(.143,.018),
        (.116,.033),(.078,.045),(.04,.051),(.024,.052),(.018,.061),(.024,.072),
        (.035,.079),(.035,.088),(.026,.093),(.012,.095),(.001,.095)])
    lathe((x,y,h+.266),lid,'glaze:65341f',112)
    for z,r in [(.256,.179),(.275,.166),(.316,.044)]:
        ring((x,y,h+z),r-.0015,.0018,'glaze:70331d',112)
    for s in [-1,1]:
        path=[V((x+s*(.162+.092*sin(i*pi/32)),y+.059*cos(i*pi/32),h+.182+.022*sin(i*pi/32))) for i in range(33)]
        tube(path,[.012+.009*cos(i*pi/32)**6 for i in range(33)],'clay:84462b',24,.84)

def shallow_wok(x,y,h):
    # Spun section with a continuous return at the rolled iron rim.
    profile=rounded_profile([(.061,0),(.092,.002),(.141,.013),(.192,.033),(.236,.059),
        (.274,.089),(.301,.12),(.308,.13),(.313,.131),(.314,.136),(.309,.139),
        (.304,.137),(.298,.127),(.269,.095),(.232,.065),(.19,.04),(.14,.02),(.09,.009),(.061,.007)])
    lathe((x,y,h),[(r,z,.46+.62*z/.14) for r,z in profile],'iron',112)
    # Single planar mapping across both faces and the centre caps. Keep the
    # cold patina continuous across the flat of the pan and its sloped sides.
    pts,_,_,col,uv=cur['iron']
    for j,p in enumerate(pts):
        uv[j]=(.5+(p.x-x)*7.8,.5+(p.y-y)*7.8)
        luminance=(.43+.29*exp(-((p.z-h)/.04)**2)+.42*exp(-((p.z-h-.136)/.009)**2))
        col[j]=(luminance,)*3
    ring((x,y,h+.136),.311,.0022,'metal:91877b',112)
    axis=V((1,0,.36)).normalized()
    base=V((x+.292,y,h+.104))
    tube([base+axis*t for t in (0,.026,.057,.109)],[.011,.021,.016,.013],'iron',20)
    lathe(base+axis*.068,[(.019,0),(.022,.006),(.021,.026),(.018,.096),(.022,.144),(.021,.156),(.017,.16)],wood,36,axis,.69)
    for t,r in [(.077,.022),(.089,.021),(.216,.022)]:
        ring(base+axis*t,r,.0019,'metal:98683d',28,axis)
    path=[V((x-.281-.077*sin(pi*k/28),y+.069*cos(pi*k/28),h+.101+.051*sin(pi*k/28))) for k in range(29)]
    tube(path,.009,'iron',22,.91)
    rng.random();rng.random()  # Preserve the seed of the two former rod fasteners.
    for side in (-1,1):
        for offset in (-1,1):
            v=radial((pi if side<0 else 0)+offset*(.242 if side<0 else .029))
            head=V((x,y,h+.105))+v*.278
            lathe(head,[(.005,-.022),(.005,-.001),(.007,0),(.006,.0016),(.004,.0024)],
                  'iron',24,(-v+.9*Z).normalized(),1.12)

def stove():
    group('Bep_cui')
    block(2.019,3.658,1.823,1.222)
    for i in range(6):
        for j in range(4):
            box(1.222+i*.30,3.234+j*.278,F+.042,.298,.273,.082,'grit',u(.48,.75),.008)
    for i in range(2):
        group('Lo_'+str(i+1))
        x=1.514+.909*i;y=3.797+.058*i
        ca_rang(x,y)
        group('Than_'+str(i+1))
        # Fragments of charcoal, ash crust and small seams of glowing embers.
        for n in range(46):
            a=n*2.4;d=.197*sqrt(n/46)
            q=V((x+d*cos(a),y+d*sin(a),.313))
            r=u(.017,.043)
            lathe(q,[(r,0),(r*.84,u(.012,.025)),(r*.43,.035)],pick(['3a312a','343332','241d18','66594f']),6)
            if i==0 and n%3:
                face([q+X*r*.51+Z*.029,q-X*r*.59+Z*.032,q+Y*.007+Z*.039],'ember:ae3112')
        for j in range(3):
            r=[.034,.046,.036][j]
            p=V((x+(j-1)*.108,y-u(.438,.535),F+.107+r))
            q=V((x+(j-1)*.099,y+.07,.348+r))
            logwood(p,p.lerp(q,.526),r)
            tube([p.lerp(q,.512),p.lerp(q,.824),q],[r,r*.936,r*.729], 'iron',22,.281)
            if i==0:
                for n in range(4):
                    o=p.lerp(q,u(.56,.83))+Z*r*.89
                    face([o-X*.007,o+X*.004,o+Y*.054+Z*.004],'ember:ad230a')
        for j in range(76):
            a=x+u(-.145,.145);b=y-u(.184,.497)
            r=u(.004,.028)
            lathe((a,b,F+.107),[(r,0),(.7*r,u(.004,.016))],pick([ash,iron,'362d24','948d7c','aea28d','574230']),5)
        if i==0:
            group('Noi_dat')
            dishes(x,y,.58939)
        else:
            group('Chao')
            shallow_wok(x,y,.60373)
    group('Gia_treo')
    beam((1.124,4.198,1.978),(2.863,4.198,1.978),.067,.091,wood,.447)
    for px in (1.206,2.775):
        box(px,4.244,1.942,.058,.173,.106,wood,.463,.004)
    for j in range(5):
        group('Gia_treo')
        x=[1.235,1.585,1.976,2.237,2.636][j]
        y=4.049
        tube([(x,4.18,1.962),(x,4.118,1.951),(x,y+.04,1.945),(x,y-.008,1.945),(x,y-.023,1.975)],.006,'metal:554839',9)
        group('Dung_cu_'+str(j+1))
        pan=j in (1,4)
        metal='metal:463e37'
        ring((x,y+.014,1.9322),.024,.005,metal,24,Y)
        if pan:
            c=V((x,y+.013,1.471 if j==1 else 1.536))
            r=.148 if j==1 else .129
            lathe(c,rounded_profile([(r*.72,.067),(r*.789,.058),(r*.956,.012),(r,.004),(r-.002,-.004),(r*.911,.002),(r*.67,.054),(r*.49,.058)],1),'iron',80,Y,.74)
            ring(c,r-.001,.003,'metal:74634a',80,Y)
            beam((x,y+.014,c.z+r-.011),(x,y+.014,1.909),.032,.022,metal,1,.005)
            tube([(x,y+.014,1.738),(x,y+.014,1.776),(x,y+.014,1.89)],[.021,.017,.022],wood,12,.46)
            for h in [1.752,1.876]:
                rod((x,y+.014,h),(x,y-.009,h),.0055,'metal:c09458',9)
        else:
            h=[1.41,0,1.547,1.483,0][j]
            c=V((x,y+.014,h))
            tube([c+Z*.068,c+Z*.123,V((x,y+.014,1.865)),V((x,y+.014,1.91))],[.019,.015,.012,.017],wood,12,.64)
            # Carved bowl, rounded lip and a deep hollow facing out from the rack.
            rows=[];uv=[];values=[]
            for a,y0,shade in [(.04,.041,.62),(.39,.035,.72),(.74,.017,.8),
                    (.98,-.007,.96),(1,-.012,1),(.985,-.016,1.1),(.91,-.016,.96),
                    (.75,.001,.84),(.51,.016,.72),(.29,.023,.65),(.03,.026,.58)]:
                row=[]
                for k in range(33):
                    b=k*tau/32
                    dx=.069*a*cos(b)*(1-.134*sin(b));dz=.099*a*sin(b)
                    row.append(c+V((dx,y0,dz)))
                    uv.append((.63+dx*2.35,.14+dz*1.27))
                    values.append(shade)
                rows.append(row)
            surface(rows,wood,uv,values)
            face(rows[0][:-1][::-1],wood,light=.64)
            face(rows[-1][:-1],wood,light=.58)
            for q in [.081,.092,1.862-h]:
                ring(c+Z*q,.017 if q<.1 else .013,.0021,rope,22)
    # A narrow preparation bench, with the fuel off the circulation route.
    group('Ke_bep')
    bench(2.678,2.695,.582,.554,.552)
    group('Cui_bep')
    # Trunks are perpendicular to the front edge. The first layer lies on the floor.
    r=.038
    for k in range(3):
        for j in range(4-k):
            y=2.695+(j-1.5+k/2)*2*r
            z=F+r+k*sqrt(3)*r
            logwood((2.416+u(-.02,.027),y,z),(2.907,y,z),r)
    group('Thot')
    lathe((2.632,2.628,F+.552),[(.157,0),(.166,.012),(.167,.053),(.158,.06)],'cut',104,light=.815)
    # Knife cuts are in the end-grain map. Preserve the seed for adjacent pieces.
    for _ in range(31*4+57):rng.random()
    group('Dao_bep')
    # Forged kitchen knife. Spine and edge converge at a common tapered point.
    origin=V((2.566,2.629,F+.612))
    stations=[(-.018,.012,-.012),(-.004,.014,-.013),(0,.016,-.042),
              (.003,.016,-.045),(.048,.017,-.045),(.091,.017,-.043),
              (.105,.0166,-.0415),(.119,.016,-.039),(.131,.0151,-.0361),(.141,.014,-.033),(.15,.0126,-.0288),(.158,.011,-.024),(.165,.0092,-.0194),
              (.172,.007,-.014),(.181,.003,-.005),(.186,.0002,0)]
    strips=[]
    for t,back,edge in stations:
        thick=.00195*min(1,(.186-t)/.055)**.65
        grind=min(.010,(back-edge)*.37)
        strips.append([origin+V((t,b,z)) for b,z in [
            (back,thick*.86),(back-.0006,thick),(edge+grind,thick*.77),
            (edge+grind*.17,thick*.21),(edge,thick*.04),
            (edge+grind*.17,-thick*.21),(edge+grind,-thick*.77),
            (back-.0006,-thick),(back,-thick*.86)]])
    for j,shade in enumerate([.43,.235,.47,.95,.84,.41,.22,.43,.19]):
        rows=[[r[q] for r in strips] for q in (j,(j+1)%9)]
        surface(rows,'steel',[(p.x*5.4,p.y*7.6) for row in rows for p in row],shade,rev=True)
    face(strips[0],'steel',light=.28)
    # Turned hardwood grip with flush pins and brass ferrule.
    def section(t,w,h):
        return [origin+V((t,w*cos(i*pi/24),h*sin(i*pi/24))) for i in range(49)]
    profile=rounded_profile([(.012,-.128),(.0158,-.124),(.0165,-.114),(.014,-.099),
                              (.013,-.064),(.014,-.042),(.015,-.025),(.014,-.017)])
    handle=[section(t,w,w*.83) for w,t in profile]
    surface(handle,wood,[(i/48*.32,t*3.2) for _,t in profile for i in range(49)],.43)
    face(handle[0][:-1][::-1],'rings',light=.54)
    lathe(origin,[(.012,-.02),(.014,-.019),(.014,-.015),(.013,-.006),(.011,-.004)],'metal:9c7344',48,X)
    for t,h in [(-.113,.0135),(-.052,.01123)]:
        q=origin+t*X
        rod(q-h*Z,q+h*Z,.00255,'metal:cfaa72',32)
    # Rotate the whole knife as a rigid body onto two contacts on the board.
    verts=[p for data in cur.values() for p in data[0]]
    left=[p for p in verts if p.x<origin.x]
    right=[p for p in verts if p.x>=origin.x]
    def gap(points,slope):
        return min(p.z-origin.z-slope*(p.x-origin.x) for p in points)
    low,high=0,.12
    for _ in range(20):
        slope=(low+high)/2
        if gap(left,slope)<gap(right,slope):low=slope
        else:high=slope
    d=sqrt(1+slope*slope)
    lift=-gap(verts,slope)/d
    def rotate(v):
        return V(((v.x+slope*v.z)/d,v.y,(v.z-slope*v.x)/d))
    for data in cur.values():
        data[0]=[origin+rotate(p-origin)+lift*Z for p in data[0]]
        data[2]=[rotate(n) for n in data[2]]
    group('Gia_vi')
    for i in range(3):
        x=2.481+i*.173
        lathe((x,2.883,F+.552),[(.053,0),(.071,.021),(.073,.028),(.071,.082),(.07,.096),(.062,.119),(.051,.125),(.05,.13),(.056,.132),(.056,.137)],['glaze:5b472d','glaze:a36934','glaze:395851'][i],32)
        lathe((x,2.883,F+.689),[(.058,0),(.062,.004),(.061,.017),(.057,.021),(.021,.024),(.014,.031),(.014,.04),(.009,.043)],wood,28,light=.72)
        ring((x,2.883,F+.696),.061,.0016,'wood',64)
        ring((x,2.883,F+.576),.071,.0016,'glaze:503621',64)
        # Slip-painted leaves inside a pair of thin bands on the shoulder.
        for k in range(16):
            a=k*tau/16
            leaf=[]
            for j in range(7):
                t=j/6
                leaf.append([V((x,2.883,F+.612+.026*t))+radial(a+.14*t+side*.073*sin(t*pi))*(.07185-.00095*t) for side in (-1,1)])
            surface(leaf,'glaze:d6b878')
        for h,r in [(.096,.069),(.101,.068)]:
            ring((x,2.883,F+.552+h),r,.0017,'glaze:d3a568',32)
def hanging_towel(x,y,z,r,width,back,front,count=33):
    # Offset the same curved mid-surface in both directions and close all four hems.
    path=[(-1,j/17) for j in range(17,0,-1)]+[(0,j*pi/16) for j in range(17)]+[(1,j/21) for j in range(1,22)]
    cloth=[];uv=[];dist=0
    for side,t in path:
        row=[]
        for i in range(count):
            f=i/(count-1)
            wave=sin(7*pi*f+.47*t)+.43*cos(11*pi*f-1.8*t)
            if side:
                dx=side*(r+.0024+.007*t+.004*t*sin(8*f))+.012*wave*t**.8
                dz=-t*((front if side>0 else back)+.014*sin(8*f)+.008*wave)
            else:
                dx=-(r+.0024)*cos(t);dz=(r+.0024)*sin(t)
            row.append(V((x+dx,y+width*f,z+dz)))
        if cloth:dist+=(row[count//2]-cloth[-1][count//2]).length
        cloth.append(row)
        uv.extend([(width*i/(count-1)/.692,dist/.692) for i in range(count)])
    sides=[]
    for sign in (1,-1):
        layer=[]
        for j,row in enumerate(cloth):
            line=[]
            for i,p in enumerate(row):
                du=row[min(i+1,count-1)]-row[max(0,i-1)]
                dv=cloth[min(j+1,len(path)-1)][i]-cloth[max(0,j-1)][i]
                line.append(p+du.cross(dv).normalized()*(.0021*sign))
            layer.append(line)
        surface(layer,'khan',uv,rev=sign<0)
        sides.append(layer[0]+[row[-1] for row in layer[1:]]+layer[-1][-2::-1]+[row[0] for row in layer[-2::-1]])
    surface(sides,'cloth:e9d5ae',rev=True)
    return cloth

def basket(x,y,z,r,h):
    # Alternating split bamboo. Each warp passes over and under successive courses.
    o=V((x,y,z))
    def point(t,f,shift=0):
        return o+radial(t)*(r*(.59+.41*(1-(1-f)**2.35))+shift)+Z*h*f
    lathe(o,[(.58*r,0),(.61*r,.005),(.6*r,.011)],weave,80,light=.83)
    for i in range(64):
        rows=[]
        for j in range(31):
            f=j/30
            rows.append([point((i+a)*tau/64,f,.0023*sin(j*pi/2)*(-1)**i) for a in (-.438,.438)])
        surface(rows,'rattan:c49252',[(u,j/20) for j in range(31) for u in (0,.1)],.83+.062*cos(i*3))
    for j in range(15):
        rows=[[point(i*tau/128,(j+a)/15,-.0023*cos(i*pi/2)*(-1)**j) for i in range(129)] for a in (.072,.928)]
        surface(rows,'rattan:d4a361',[(i/14,v) for v in (0,.09) for i in range(129)],.87)
    for f,k in [(.038,.63),(.95,1),(1,1)]:
        ring(o+Z*h*f,r*k,.0075,aged,112)
    for i in range(48):
        v=radial(i*tau/48)
        ring(o+v*r+Z*h*.975,.012,.0021,'d0a76d',16,v.cross(Z))
    for _ in range(13):rng.random()

def inside():
    bed();rack();brew();stove()

def hat():
    # Hang the hat by its cloth chin strap. The woven rings sit inside the cone.
    state=rng.getstate()
    p=V((-3.039,-1.754,1.539))
    a,b,d=basis((0,-1,-.23))
    def cone(t,f):
        v=a*cos(t)+b*sin(t)
        return p+d*(.211*f)+v*(.264-.261*f)
    rows=[];uv=[];lights=[]
    for j in range(18):
        f=j/17
        rows.append([cone(i*tau/144,f) for i in range(145)])
        uv.extend([(i/24,f) for i in range(145)])
        lights.extend([.84+.038*sin(11*i*tau/144)+.04*cos(36*i*tau/144) for i in range(145)])
    surface(rows,'palm',uv,lights)
    for j in range(16):
        f=j/16
        ring(p+d*(.211*f-.003),.264-.261*f,.0038 if not j else .0018,'coir:c49a5b',96,d)
    for i in range(24):
        t=i*tau/24
        tube([cone(t,f)+d*.00021 for f in (.01,.31,.66,.97)],.00045,'e3c591',4)
        for j in range(1,15,2):
            f=j/16
            tube([cone(t,f-.008),cone(t,f)+d*.0006,cone(t,f+.008)],.00047,'c8ab79',4)
    lathe(p,[(.009,.203),(.007,.211),(.003,.214)],'coir:b48243',28,d)
    peg=V((-3.039,-1.737,1.941))
    tube([peg+.093*Y,peg-.035*Y,peg-.047*Y+.017*Z],.008,wood,16)
    for s in (-1,1):
        eye=cone(0 if s>0 else pi,.25)-d*.009
        ring(eye,.008,.002,'coir:a48148',18,b)
        rows=[]
        for j in range(25):
            t=j/24
            center=eye.lerp(peg+Z*.009,t)+Y*.019*sin(t*pi)+X*s*.014*sin(t*pi)
            across=(Y*(.64+.36*t)+s*X*.65*(1-t)).normalized()
            rows.append([center+across*q*.014+Z*.0015*q*q for q in (-1,-.5,0,.5,1)])
        surface(rows,'cloth:a33442')
        for end in (0,-1):tube([row[end] for row in rows],.00065,'e5a562',4)
        tube([eye-a*.009,eye+b*.005,eye+a*.01],.005,'cloth:8f3542',8)
    rng.setstate(state)

def lantern(x,y,z,hook=None):
    # Hurricane lamp with a separate chimney and visible flame.
    c=V((x,y,z))
    metal='metal:384941';edge='metal:886737'
    lathe(c,[(.078,0),(.092,.006),(.092,.018),(.083,.02),(.089,.039),(.081,.081),(.053,.096),(.044,.116)],metal,80)
    for h,r in [(.018,.09),(.091,.064),(.108,.046),(.294,.074),(.339,.043)]:
        ring(c+Z*h,r,.003,edge,72)
    lathe(c+Z*.101,[(.042,0),(.038,.015),(.018,.02),(.016,.032)],'metal:895834',24)
    tube([c+Z*.126,c+Z*.161,c+Z*.203+X*.005,c+Z*.227-X*.007],[.008,.023,.011,.001],'flame:f2a343',15)
    lathe(c,rounded_profile([(.053,.099),(.072,.13),(.076,.154),(.068,.184),(.044,.245),(.043,.287)]),'chimney:ffe7c2',80,cap=False)
    lathe(c,[(.052,.281),(.079,.286),(.082,.298),(.074,.306),(.052,.32),(.041,.339),(.038,.37),(.05,.375),(.05,.387),(.014,.396)],metal,80)
    for j in range(14):
        a=j*tau/14;v=V((cos(a),sin(a),0))
        rod(c+v*.038+Z*.357,c+v*.042+Z*.357,.006,'261d13',8)
    state=rng.getstate()
    for s in [-1,1]:
        tube([(x+s*.074,y,z+.036),(x+s*.11,y,z+.064),(x+s*.111,y,z+.28),(x+s*.088,y,z+.323),(x+s*.04,y,z+.342)],.012,metal,10)
        for side in (-1,1):
            # The guard wraps outside the glass and terminates at each air tube.
            guard=[]
            for j in range(33):
                t=j/32
                guard.append(c+V((side*.109*cos(pi*t),s*.087*sin(pi*t),.116+.156*t)))
            tube(guard,.0024,'metal:716044',8)
        rod(c+X*s*.111+Z*.282-Y*.017,c+X*s*.111+Z*.282+Y*.017,.008,edge,16)
    tube([c+V((.11*cos(j*pi/52),0,.283+.211*sin(j*pi/52)))for j in range(53)],.0043,'metal:584835',12)
    rng.setstate(state)
    for _ in range(7):rng.random()
    if hook:group(hook)
    tube([(x,y,2.261),(x,y,2.21),(x,y-.014,z+.493),(x,y,z+.484),(x,y+.019,z+.487),(x,y+.022,z+.511)],.006,iron,8)
    if hook:group(hook.removesuffix('_moc'))
    rod(c-Y*.077+Z*.068,c-Y*.105+Z*.068,.011,edge,10)
    lathe(c-Y*.107+Z*.068,[(.015,0),(.017,.008),(.012,.011)],edge,40,-Y)
    for j in range(20):
        v=V((cos(j*tau/20),0,sin(j*tau/20)))
        rod(c-Y*.109+Z*.068+v*.015,c-Y*.115+Z*.068+v*.016,.00115,edge,6)
    lathe(c+X*.051-Y*.047+Z*.078,[(.019,0),(.018,.01),(.02,.012),(.02,.019),(.016,.022)],edge,36,(.4,-.4,1))
def taro(x,y,z,sz):
    # Curved sagittate leaves with the veins following the leaf surface.
    for i in range(12):
        # The wall bounds the patch. Fan the petioles towards open ground.
        a=((i*2.414)%tau) * .593 - 1.86 + (pi if x<0 else 0)
        v=V((cos(a),sin(a),0));w=v.cross(Z)
        reach=u(.119,.49)*sz;h=u(.56,1.27)*sz-reach*.52
        p=V((x,y,z))+v*u(.015,.087)
        mid=p+v*reach*.292+Z*h*.675
        end=p+v*reach+Z*h
        tube([p,mid,end],[.022*sz,.015*sz,.009*sz],'647631',6)
        length=sz*u(.277,.596);droop=u(.39,1.01);color=pick(['507331','567829','86963b','3f6124','486729'])
        def leaf(t,s):
            width=(1-t)**.66*(.21+.17*sin(t*4.21)+.092*sin(pi*t))
            return end+length*(v*(t-.297*sin(abs(s)*pi*.8)*(1-t)**6)+w*s*width+Z*(sin(t*pi)*.16-droop*t*t+.172*abs(s)*sin(t*pi+.5)+.032*sin(12*t+s)*s))
        rows=[[leaf(j/17,i/7) for i in range(-7,8)] for j in range(18)]
        # Keep the previous random stream for all objects following this plant.
        brightness=[u(.746,1.19) for j in range(70)]
        surface(rows,'leaf:'+color,lights=[(.83+.17*brightness[(t*15+s)%70])*(.956+.066*cos(t*.67)+.058*sin(s*.71)) for t in range(18) for s in range(15)])
        tube([leaf(j/16,0)+Z*.001 for j in range(17)],[.005*sz*(1-j/17)for j in range(17)],'8d9d42',6,cap=False)
def pumpkin(p,r,col):
    p=V(p)
    rows=[];shade=[]
    for j in range(13):
        row=[]
        t=-pi*.5+j*pi/12
        for i in range(41):
            a=tau*i/40
            a0=(1+.098*cos(a*8))*r*cos(t)
            row.append(p+V((a0*cos(a),a0*sin(a),r*(.703*sin(t)+.075*sin(t*4)))))
            shade.append(.81+.184*cos(a*8))
        rows.append(row)
    surface(rows,'fruit:'+col,lights=shade)
    tube([p+Z*.556*r,p+Z*.78*r,p+Z*.996*r+X*.164*r,p+Z*1.06*r+X*.263*r],[.019,.012,.009,.008],'696538',9)
    for k in range(6):
        v=radial(k*tau/6)
        tube([p+Z*.77*r,p+Z*.697*r+v*.16*r,p+Z*.69*r+v*.29*r],[.002,.004,.001],'677138',4)
def logwood(p,q,r):
    p,q=V(p),V(q)
    a,b,d=basis(q-p);tube([p,q],r,'bark',22,u(.622,1.024))
    # End grain follows the cut, rather than wrapping bark over the log caps.
    pts,_,_,_,uv=cur['rings']
    for idx in range(len(pts)-44,len(pts)):
        diff=pts[idx]-p
        uv[idx]=(.49+diff.dot(a)*3.4,.49+diff.dot(b)*3.4)
    # A few tapered checks on the sawn ends. Longitudinal grain lives in the bark map.
    for j in range(3):
        t=u(0,tau)
        for pos,normal,angle in [(p,-d,t),(q,d,t*1.51)]:
            v=a*cos(angle)+b*sin(angle);e=v.cross(normal)
            pos=pos+normal*.00012
            start=pos+v*r*(.23+.16*j)
            tip=pos+v*r*.946
            mid=pos+v*r*.75+e*r*.061
            face([start,mid-e*r*.014,tip,mid+e*r*.014],'402915',light=.63)
def bamboo_platform(x,y,width):
    # Split bamboo slats on three transverse bearers. The mat sits at F+.489.
    top=F+.487
    dx=width/2-.099
    def cane(a,b,r):
        a,b=V(a),V(b)
        axis=(b-a).normalized()
        tube([a,b],r,'culm',14,.88,False)
        for p,s in ((a,-1),(b,1)):
            lathe(p,[(r*.65,-.017),(r*.71,0),(r,0)],'coir:ba894e',14,s*axis,.81,False)
            u1,u2,d=basis(s*axis)
            face([p-.017*d+r*.65*(u1*cos(j*tau/14)+u2*sin(j*tau/14)) for j in range(14)],'coir:65422a')
        for j in range(round((a-b).length/.36)):
            mid=a.lerp(b,(j+.51)/round((a-b).length/.36))
            lathe(mid,[(r,-.01),(r*1.09,-.004),(r*1.06,.004),(r,.011)],
                  'coir:8f622f',14,axis,.95,False)
    for s in (-1,1):
        for t in (-1,1):
            p=V((x+s*dx,y+t*.317,F))
            cane(p,p+Z*.397,.049)
            bind(p+Z*.293,Z,.05,3)
        cane((x-dx-.067,y+s*.317,top-.109),(x+dx+.067,y+s*.317,top-.109),.041)
        cane((x+dx*s,y-.36,F+.155),(x+dx*s,y+.36,F+.155),.023)
    for u0 in [-dx,0,dx]:
        cane((x+u0,y-.407,top-.049),(x+u0,y+.407,top-.049),.034)
        for s in [-1,1]:
            q=V((x+u0,y+.317*s,top-.078))
            for t in [-1,1]:
                ring(q,.058,.004,'coir:9c7438',16,(X+t*Y).normalized())
    for j in range(20):
        c=y+(j-9.5)*.0406
        # Slight crown, with pale exposed split faces and staggered nodes.
        l=.81+.115*cos(j*9.87)
        beam((x-width/2,c,top-.008),(x+width/2,c,top-.008),
             .0385,.016,'culm',l,.003,Y)
        for k in range(4):
            a=x+(.366*(k-1.5)+.12*cos(j*4.42))
            box(a,c,top-.0005,.006,.034,.002,'coir:a7793c',l,.0005)
        for s in (-1,1):
            a=x+dx*s
            tube([(a,c-.0203,top-.011),(a,c-.016,top+.001),
                  (a,c+.016,top+.001),(a,c+.0203,top-.011)],.0019,'coir:986739',5)

def yard(bench_width=1.59):
    group('Sap_tre')
    state=rng.getstate()
    bamboo_platform(-2.16,-.828,bench_width)
    rng.setstate(state)
    mat_width=bench_width-.205
    sheet((-2.16-mat_width*.5,-1.177,.694),X*mat_width,Y*.695,8,5,'rattan',.64,.894)
    group('Thung_bi')
    basket(-2.255,-.774,.6991,.274,.168)
    for j in range(3):
        a=j*tau/3
        pumpkin((-2.255+.106*cos(a),-.774+.109*sin(a),.784),.088,['a7631c','bd902d','798336'][j])
    # A sun hat hanging on the outermost post.
    group('Non_la')
    hat()
    group('Den_dau')
    lantern(2.192,-1.604,1.699,'Den_dau_moc' if 'bay_windows' in globals() else None)
    group('Lu_nuoc')
    vessel(2.49,-.715,F,1.376,'glaze:894525')
    # A wet ring and two concentric waves catch light inside the neck.
    for ri in [.075,.128,.143]:
        ring((2.49,-.715,F+.577*1.376+.003),ri,.0013,'glass:5b836c',38)
    group('Chum_nho')
    vessel(2.656,-1.388,F,.812,'glaze:48614b')
    lathe((2.656,-1.388,F+.668*.812),[(.147,0),(.148,.014),(.13,.027),(.041,.049),(.021,.071),(.029,.087),(.024,.095)],'glaze:4b644d',30)
    block(2.49,-.715,.793,.793);block(2.656,-1.388,.46,.46)
    group('Gao_dua')
    # Rest the straight bamboo shaft on both lips. Bowl faces up, clear of the ceramic.
    h=F+.668*1.376+.01704
    p=V((2.075,-.715,h))
    # Smooth oval coconut shell with an unbroken cut lip and a pale inner wall.
    seed=rng.getstate()
    outer=[(.105*sin(t),.021-.094*cos(t)) for t in [j*pi/48 for j in range(1,25)]]
    inner=[(.097*sin(t),.021-.086*cos(t)) for t in [j*pi/48 for j in range(24,0,-1)]]
    lathe(p,outer+[(.104,.024),(.101,.025),(.098,.024)]+inner,'coir:67331b',96)
    pts,_,_,colors,uv=cur['coir']
    for i,q in enumerate(pts):
        v=q-p
        angle=atan2(v.y,v.x)
        pale=i>=25*97
        stripe=.91+.066*sin(41*angle+7*v.z)+.045*cos(17*angle-5*v.z)
        uv[i]=(uv[i][0]*4,uv[i][1])
        colors[i]=color('c28c5d' if pale else '703818',stripe)
    lathe(p,[(.011,.089),(.016,.102),(.017,.122),(.016,.824),(.017,.86),(.015,.867)],'coir:cea160',32,X)
    for n in [.282,.496,.74]:
        lathe(p+X*n,[(.016,-.007),(.0178,-.003),(.018,0),(.0168,.003),(.016,.009)],'coir:af7c36',32,X,cap=False)
    for t in (.113,.119,.125,.131,.843,.848):
        ring(p+X*t,.017,.0025,'coir:835326',32,X)
    rng.setstate(seed)
    u(0,1)
    for _ in range(3):rng.random()
    group('Choi')
    broom()
    group('Bui_mon_va_co')
    for x,y,s in [(-3.453,-1.128,.95),(3.604,.464,1.02),(3.566,1.368,.632),(-3.452,-.172,.64)]:
        group('Mon_phai' if x>0 else 'Mon_trai')
        taro(x,y,.001,s)
    group('Bui_mon_va_co')
    for x,y in [(-3.537,-.994),(3.543,.731),(-2.86,-2.086),(2.99,-2.087),(-3.501,1.115),(3.406,3.899)]:
        for i in range(26):
            p=V((x+u(-.26,.26),y+u(-.201,.201),.001))
            for j in range(5):
                a=u(0,tau);v=V((cos(a),sin(a),0));s=v.cross(Z)*.009
                tip=p+v*u(.079,.211)+Z*u(.041,.225)
                if tip.y>-.12 and abs(tip.x)<3.245:tip.x=copysign(3.245,tip.x)
                mid=p.lerp(tip,.492)+.061*Z
                face([p,mid-s,tip,mid+s],pick(['657532','7b8c38','b39b52','60792c']),light=.8)
    group('Cui_ngoai')
    # A chock at each side keeps the six lower logs from rolling.
    for yy in (2.523,3.366):
        for xx in (3.528,3.84):
            rod((xx,yy,0),(xx,yy,.159),.039,wood,9,.481)
    for k in range(4):
        for j in range(6-k):
            # Equal-radius logs rest on the two neighbours of the course below.
            y=2.627+j*.127+k*.0635
            z=.0635+k*.127*sqrt(.75)
            logwood((3.403,y,z),(u(3.981,4.21),y,z),.0635)
    for x,y,name in [(-2.675,-1.599,'Chau_trai'),(2.302,-1.677,'Chau_phai')]:
        group(name)
        flowering_pot(V((x,y,F)),x>0)
        block(x,y,.34,.34)
    veranda()

def footing():
    group('Nen_dap')
    # Hand-set facing with uneven joints and flecks of lichen around the footing.
    for s in [-1,1]:
        for i in range(21):
            yy=-1.822+i*.316
            x=s*(W+.229)
            box(x,yy,.116,.021,.304,.095,pick(['764533','89553d','916147','694939']),.8,.005)
            if i%4!=0:
                for j in range(3):
                    a=V((x+s*.012,yy+u(-.119,.119),.042))
                    h=u(.012,.064)
                    face([a-Y*.034,a+Z*h,a+Y*.034],pick(['57583f','697038','737651']))
    # Chipped, weathered brick infill along the outer plinth.
    for j in range(30):
        x=-3.21+j*.218
        if abs(x-E)<1.182:continue
        h=u(.052,.089)
        box(x,-P-.479,.049,.206,.02,h,pick(['684332','8f5742','875541','a96543']),.84,.007)
    # Small brick and stone transition around the foundation
    for k in range(97):
        x=pick([-1,1])*u(3.331,3.583);y=u(-1.986,D+.138)
        if k<35:x=pick([-1,1])*u(1.543,3.204);y=u(-2.038,-2.161)
        r=u(.019,.086)
        if x>0 and 2.43<y<3.478:continue
        lathe((x,y,0),[(r,0),(r*.781,r*.56),(r*.332,r*.86)],'grit',6,light=u(.51,.947))

def dried_corn():
    """Three cured ears tied by the husks to a peg under the porch beam."""
    state=rng.getstate()
    group('Bap_kho')
    peg=V((-1.92,-1.604,2.161))
    rod(peg-Z*.015,peg+Z*.137,.008,'metal:654632',16)
    ring(peg,.014,.004,'metal:826343',24,Y)
    knot=peg-Z*.135
    tube([knot-X*.009,peg-X*.01,peg+Z*.009,peg+X*.01,knot+X*.009],.0038,'coir:b29961',8)
    for i,(dx,dy,dz) in enumerate([(-.065,.015,.129),(.064,.013,.148),(-.006,-.053,.188)]):
        root=knot+V((dx,dy,-dz))
        axis=(V((dx,dy,-.31))).normalized()
        right,up,_=basis(axis)
        length=[.194,.211,.187][i]
        def outward(t):return right*cos(t)+up*sin(t)
        # One corrugated skin per cob. Rounded crowns share their valley edges.
        rows=[];lights=[];uv=[]
        for j in range(97):
            f=j/96
            row=[]
            for k in range(57):
                a=tau*k/56
                phase=3*f+1.4*i
                groove=.5+.5*cos(tau*k/4)
                rowgap=.5+.5*cos(j*tau/4+.38*sin(a*3+phase))
                crown=((1-groove)*(1-rowgap))**.45
                radius=(.0275+.0046*crown)*(1-.18*f-.36*f**7-.1*exp(-35*f))
                row.append(root+axis*length*f+outward(a+.22*f)*radius)
                lights.append((.44+.62*crown+.09*sin(7*a+j*.35)+.05*cos(j*2.13))*(1-.24*f**8))
                uv.append((k/56,f))
            rows.append(row)
        surface(rows,'fruit:'+['edaa35','d58a23','f4bd4d'][i],uv,lights)
        face(rows[0][:-1][::-1],'b08b53')
        lathe(root+axis*length,[(.013,-.003),(.014,.001),(.01,.006),(.005,.009)],'coir:ceb179',24,axis)
        tube([knot,root-axis*.046,root+axis*.009],[.007,.012,.018],'coir:c29657',10)
        for k in range(6):
            a=k*tau/6+i
            v=outward(a);side=outward(a+pi/2)
            leaf=[];shades=[]
            for j in range(13):
                t=j/12
                center=root.lerp(knot,t)+v*(.022*(1-t)+.019*sin(pi*t)) if j<12 else knot
                row=[]
                for q in (-1,-.5,0,.5,1):
                    row.append(center+side*q*(.014-.01*t)+v*(.003*q*q+.0015*sin(t*12+q*5)))
                    shades.append(.87+.12*cos(9*q)+.068*sin(10*t+a))
                leaf.append(row)
            surface(leaf,'coir:'+['ecd39b','c7a061','e2bd7e'][k%3],lights=shades)
            tube([r[2] for r in leaf],.0007,'e7cd8e',4)
            tip=knot+v*(.024+.009*sin(a))+Z*(.048+.028*cos(k))
            face([knot-side*.005,knot+side*.006,tip],'coir:d6b476')
    for h in (-.009,0,.009):ring(knot+Z*h,.018,.004,'coir:865834',22)
    rng.setstate(state)

def veranda():
    dried_corn()
    # A rattan creel with a narrow funnel and shoulder strap under the eaves.
    group('Gio_ca')
    c=V((-1.324,-1.547,F))
    block(c.x,c.y,.413,.413)
    # A turned creel profile supports interlaced splints, bound at neck and base.
    state=rng.getstate()
    profile=rounded_profile([(.112,0),(.137,.025),(.166,.089),(.181,.176),
        (.178,.231),(.156,.287),(.121,.328),(.089,.356),(.078,.39),(.086,.419)],3)
    def radius(t):
        return float(np.interp(t*.419,heights,widths))
    widths,heights=zip(*profile)
    radii=[radius(i/72) for i in range(73)]
    for i in range(64):
        rows=[]
        for j,r in enumerate(radii):
            rows.append([c+radial(tau*(i+s)/64)*(r+.0017*sin(j*pi/2)*(-1)**i)+Z*(.419*j/72) for s in (-.47,.47)])
        surface(rows,'rattan:d7ac70',[(u,j/34) for j in range(73) for u in (0,.07)],.81+.12*sin(i*4))
    for j in range(36):
        rows=[]
        for edge in (.045,.955):
            t=(j+edge)/36
            r=radius(t)
            rows.append([c+radial(i*tau/128)*(r-.0017*cos(i*pi/2)*(-1)**j)+Z*t*.419 for i in range(129)])
        surface(rows,'rattan:e9c38a',[(i/21,v) for v in (0,.045) for i in range(129)],.84+.08*cos(j*2))
    for h in (.022,.222,.362,.416):
        for z in (h-.003,h+.003):
            ring(c+Z*z,radius(z/.419)+.002,.0043,'coir:8d5d34',100)
    lathe(c,[(.112,0),(.117,.006)],weave,80,light=.7)
    for j in range(16):
        v=radial(tau*j/16)
        tube([c+v*(r+.003)+Z*(.419*i/72) for i,r in enumerate(radii) if i%4==0],.0031,'coir:996631',7)
    for j in range(32):
        v=radial(j*tau/32)
        tube([c+v*.085+Z*.417,c+v*.071+Z*.387,c+v*.042+Z*.328,c+v*.018+Z*.289],
             [.005,.004,.0028,.0008],'coir:bc884c',6)
    rr=radius(.222/.419)+.008
    for s in (-1,1):
        ring(c+X*(s*rr)+Z*.222,.014,.0038,'coir:775331',24,Y)
    strap=[c+X*rr*cos(t*pi/56)-Y*.206*sin(t*pi/56)+Z*(.222-.18*sin(t*pi/56)) for t in range(57)]
    tube(strap,.0065,'coir:a87d4a',10)
    tube([q-Y*.005+Z*.004 for q in strap],.0021,'coir:e1bb77',6)
    group('Nia_tre')
    d=V((0,1,.307)).normalized()
    p=V((-.619,4.621,.41655))
    lathe(p,rounded_profile([(.355,.002),(.39,.008),(.41,.017),(.434,.044),(.44,.064),(.437,.072),(.427,.068),(.422,.051),(.399,.027),(.36,.014),(.013,.013)],1),'nia:efcd96',128,d,.86)
    a,b,_=basis(d)
    points,_,_,_,uv=cur['nia']
    for i,q in enumerate(points):
        uv[i]=(.5+(q-p).dot(a)*4.15,.5+(q-p).dot(b)*4.15)
    for h,r in [(.053,.439),(.068,.438)]:
        ring(p+d*h,r,.0085,'coir:996530',144,d)
    for j in range(56):
        for offset in (0,.002):
            t=tau*j/56+offset*3
            v=a*cos(t)+b*sin(t)
            ring(p+v*.438+d*.06,.0155,.0019,'coir:e0b770',18,v.cross(d))
    rng.setstate(state)
    # Two wooden clogs with a curved instep and straps set into the soles.
    group('Guoc_moc')
    for j,s in enumerate((-1,1)):
        c=V((.937+j*.124,-1.709+s*.024,F))
        t=-.18+j*.34;v=V((sin(t),cos(t),0));w=V((cos(t),-sin(t),0))
        outline=[(-.037,-.117),(-.016,-.13),(.016,-.128),(.036,-.118),(.041,-.046),(.049,.047),(.051,.097),(.036,.124),(.009,.136),(-.019,.134),(-.042,.12),(-.05,.083),(-.044,.022),(-.038,-.063)]
        rows=[]
        for factor,h in [(.865,0),(.966,.008),(1,.03),(.953,.035)]:
            rows.append([c+factor*(w*xx+v*yy)+Z*(h+max(0,yy-.077)**2*4) for xx,yy in outline+outline[:1]])
        surface(rows,wood,lights=.8)
        for k in [0,3]:
            row=rows[k][:-1]
            uv=[(xx*1.8,yy*1.7) for xx,yy in outline]
            face(row if k else row[::-1],wood,uv if k else uv[::-1],.76)
        strap=[]
        for i in range(17):
            a=i*pi/16
            p=c+w*.049*cos(a)+v*.057+Z*(.021+.067*sin(a))
            strap.append([p+v*e for e in [-.022,.022]])
        surface(strap,'leather:894832')
        for idx in (0,1):
            for k in range(1,16):
                q=strap[k][idx]
                v1=(strap[k+1][idx]-strap[k-1][idx]).normalized()
                q=q+v*(.004 if idx==0 else -.004)
                tube([q-.0024*v1,q+.0024*v1],.00077,'c9a366',4,cap=False)
        for row in [strap[0],strap[-1]]:
            for q in row:
                rod(q-w*.003,q+w*.003,.004,'metal:a77d3f',8)
        for i in [0,1]:tube([q[i] for q in strap],.0017,'ca9250',4)
    # Bundled shallots tied to a peg out of the way of the left door.
    group('Hanh_tim')
    p=V((-.91,-1.822,1.795))
    rod(p-Y*.062,p+Y*.192,.011,wood,9,.43)
    tube([p-Z*.137,p-X*.023-Z*.096,p-X*.019+Z*.013,p+Z*.022,p+X*.019+Z*.013,p+X*.023-Z*.096,p-Z*.137,p-Z*.635],.006,rope,7)
    for i in range(17):
        a=i*2.399;c=p-Z*(.173+i*.03)+V((.05*cos(a),.05*sin(a),0))
        tip=p+Z*(-.076-i*.029)
        tube([c+Z*.022,c.lerp(tip,.7)+.013*X,tip],[.012,.007,.004],pick(['b59158','94754c','cca970']),6)
        lathe(c,[(.005,-.033),(.014,-.031),(.021,-.028),(.028,-.022),(.032,-.014),(.0334,-.007),(.033,.001),(.032,.012),(.029,.022),(.022,.031),(.011,.038),(.007,.043),(.006,.046)],'skin:'+pick(['a55265','ad5456','c06c65','9d4541']),36)
        for j in range(7):
            v=radial(j*tau/7+a)
            tube([c+v*r+Z*h for h,r in [(-.031,.014),(-.022,.028),(-.014,.032),(-.007,.0335),(.001,.0331),(.012,.032),(.022,.029),(.031,.022),(.038,.011)]],
                 .00022,'ca8675' if j%2 else '81353e',4,cap=False)
        for j in range(6):
            v=radial(a+j*2.4)
            q=c-Z*.032+.004*v
            tube([q,q-Z*.006+.003*v,q-Z*(.014+.004*cos(a+j))+.009*v], [.0012,.00084,.00024],'c29966',4)
    bind(p-Z*.139,Z,.017,4)

def radial(t):
    return X*cos(t)+Y*sin(t)

def flowering_pot(o,right):
    # Pointed leaf lobes, ray florets and a raised disc on each flower head.
    state=rng.getstate()
    rng.seed(723 if right else 453)
    pot='Chau_phai' if right else 'Chau_trai'
    if 'bay_windows' in globals():group(pot+'_gom')
    clay='clay:b75e36' if right else 'clay:9c4928'
    lathe(o,[(.079,.011),(.084,0),(.111,0),(.117,.008),(.119,.02),
        (.115,.031),(.126,.05),(.146,.12),(.162,.222),(.166,.242),
        (.177,.248),(.181,.253),(.18,.285),(.174,.291),(.16,.291),
        (.155,.284),(.151,.251),(.139,.165)],clay,88)
    for h,r,t,col in [(.022,.117,.003,'80422a'),(.051,.127,.002,'ca7940'),
                       (.213,.161,.003,'6b3625'),(.224,.163,.002,'de9856'),
                       (.253,.18,.003,'9f4a25'),(.283,.18,.002,'cf844d')]:
        ring(o+h*Z,r,t,col,88)
    lathe(o,[(.14,.232),(.15,.258),(.133,.262),(.06,.266),(.01,.265)],'earth',72,light=.174)
    pts,_,_,_,uv=cur['earth']
    for j,q in enumerate(pts):uv[j]=((q.x-o.x)*4,(q.y-o.y)*4)
    if 'bay_windows' in globals():group(pot)
    for j in range(49):
        v=radial(j*2.4);d=.139*sqrt(j/49);p=o+v*d+Z*(.265-.006*(d/.14)**2)
        r=u(.003,.013)
        lathe(p,[(r,-.003),(r*.77,r*.45),(r*.33,r*.57)],pick(['64472f','573727','34251f','7b6446']),5)
    def leaf(p,d,l,col):
        w=Z.cross(d).normalized()
        rows=[];lighting=[]
        for j,k in enumerate([.05,.43,.68,.38,.94,.71,.54,1,.57,.42,.68,.31,.03]):
            t=j/12
            center=p+l*(d*t+Z*(.224*sin(t*pi)-.143*t*t)+w*.04*sin(5*t))
            width=k*l*.262
            rows.append([center+width*f*w+Z*width*(.28*f*f+.14*f*sin(8*t)) for f in [-1,0,1]])
            lighting.extend([.71+t*.33,1.16,.85+t*.13])
        surface(rows,'leaf:'+col,lights=lighting,rev=True)
        # Lateral veins join the centre rib at each leaf lobe.
        for j in (2,4,7,10):
            for edge in (0,2):
                q=rows[j-1][1]+Z*.0006
                end=rows[j][1].lerp(rows[j][edge],.86)+Z*.00055
                face([q,end,q+Z.cross(end-q).normalized()*.00092],'8caa52',light=.77)
        tube([row[1]+.00045*Z for row in rows[::2]],[.00145-j*.000197 for j in range(7)],'859641',4,cap=False)
    def bloom_head(p,d,r,bud):
        a,b,d=basis(d)
        lathe(p,[(.05*r,-.27*r),(.23*r,-.19*r),(.36*r,-.08*r),(.31*r,.024*r)],'586923',10,d)
        if bud:
            lathe(p,[(.25*r,-.117*r),(.34*r,.04*r),(.31*r,.21*r),(.24*r,.32*r),(.11*r,.411*r)],'dd8c15',16,d)
            for i in range(7):
                f=tau*i/7
                v=cos(f)*a+sin(f)*b
                w=d.cross(v)
                surface([[p+r*(v*R+d*h+w*s*width) for s in (-1,0,1)]
                         for R,h,width in [(.22,-.17,.07),(.35,.04,.144),(.32,.22,.048),(.305,.281,.004)]],
                        'leaf:788a37')
        else:
            # A spiral of three staggered whorls, curled up at the sides.
            phase=u(0,pi)
            for layer,count in enumerate((16,13,10)):
                for k in range(count):
                    t=k*tau/count+phase+layer*.513+u(-.06,.06)
                    v=cos(t)*a+sin(t)*b;w=d.cross(v)
                    length=r*u(.88,1.04)*(1-.215*layer)
                    curve=u(-.17,.08)+.217*layer
                    rows=[]
                    lateral=(-1,-.38,.28,1)
                    twist=.042*sin(7*t)
                    for f,width in [(0,.23),(.24,.67),(.55,.94),(.79,1),(.91,.94),(.98,.75),(1,.42)]:
                        center=p+v*(.106*r+length*f)+d*r*(.048*layer+.14*sin(pi*f)+curve*f*f)+w*r*.049*f*f
                        rows.append([center+w*(q*width*r*(.159-.008*layer))+d*r*width*(.041*q*q+twist*f*q-.012*f**6)
                                     +v*r*(.038*q*q*f**9) for q in lateral])
                    color=pick(['ffc436','ffe46a','ffd435','ffb41a'] if right else ['ffe188','fff0b3','ffd957','ffcb42'])
                    surface(rows,'petal:'+color,rev=True,lights=[h*v0 for h in [.71,.98,1.24,1.34,1.31,1.26,1.16] for v0 in [.95,1.09,1.045,.94]])
            for k in range(9):
                v=a*cos(tau*k/9)+b*sin(tau*k/9)
                w=d.cross(v)
                face([p-d*r*.19,p+v*r*.26+w*r*.102-d*r*.09,
                      p+v*r*.48-d*r*.044,p+v*r*.26-w*r*.102-d*r*.09],'65752d')
            lathe(p,[(r*.181,0),(r*.223,.107*r),(r*.139,.174*r)],'ae5408',14,d)
            # Short tubular florets follow the curved central disc.
            disc_colors=[pick(['d9820a','f3a718','ffbd21']) for _ in range(21)]
            for j in range(37):
                v=a*cos(2.4*j)+b*sin(2.4*j)
                base=p+v*r*.193*sqrt(j/37)+d*r*(.152-.066*j/37)
                lathe(base,[(.0014,0),(.00183,.0029),(.00132,.0035),(.00079,.0031)],
                      disc_colors[j%len(disc_colors)],6,d+v*.34)
    # Each branch grows from a node, and the weight of the flower bends its stem.
    for i in range(11):
        theta=i*2.399+(0 if right else .55)
        v=radial(theta);w=Z.cross(v)
        r=[.024,.085,.096,.11,.14,.164,.178,.194,.19,.19,.21][i]
        h=[.414,.412,.358,.35,.305,.317,.259,.292,.228,.255,.219][i]+u(-.012,.012)
        p=o+v*r*.31+Z*.257
        end=o+r*v+Z*(.263+h)
        path=[p,p.lerp(end,.35)+w*.019,p.lerp(end,.69)-w*.011,end-v*.006-Z*.037,end]
        tube(path,[.0056,.0048,.004,.0036,.0033],'678438',10)
        for j in range(6):
            t=.105+.135*j
            s=.35 if t<.35 else .69
            base=path[0].lerp(path[1],t/.35) if t<.35 else (path[1].lerp(path[2],(t-.35)/.34) if t<=.69 else path[2].lerp(path[3],(t-.69)/.19))
            vec=radial(theta+(1 if j%2 else -1)*u(.48,1.89))+.16*Z
            leaf(base,vec,u(.086,.129)*(1-.34*t),pick(['80ae44','639337','94b945','659d32','78aa42']))
        if i%2:
            q=path[2]+w*.053+v*.029+Z*.068
            tube([path[2],q-.025*Z,q],[.003,.0028,.0026],'496024',6)
            bloom_head(q,Z+.52*w,.037,True)
        bloom_head(end,(v*(.11+r*3.57)+Z).normalized(),u(.045,.058),False)
    rng.setstate(state)


def teapot(o):
    # Body diameter 142 mm. The lip sits just above the rim of the pot.
    state=rng.getstate()
    enamel='glaze:639482';brass='metal:b1833f'
    profile=[(.034,.004),(.036,.0003),(.042,.0003),(.043,.002),(.043,.006),
             (.049,.009),(.057,.015),(.064,.023),(.069,.033),(.071,.044),
             (.0707,.054),(.068,.064),(.063,.072),(.056,.079),(.046,.085),
             (.042,.088),(.042,.092),(.044,.093),(.044,.096),(.04,.096),
             (.039,.09),(.04,.085)]
    profile.extend((r-.006,h) for r,h in profile[6:14][::-1])
    profile.append((.037,.009))
    n=96
    rows=[[o+r*radial(tau*(i%n)/n)+Z*h for i in range(n+1)] for r,h in profile]
    def patch(lo,hi,start=0,end=n):
        uv=[(i/n,.028+.942*h/.096) for _,h in profile[lo:hi+1] for i in range(start,end+1)]
        surface([row[start:end+1] for row in rows[lo:hi+1]],'celadon' if hi<=19 else enamel,uv)
    # Matched windows through both walls of the porcelain, with a continuous bore.
    patch(0,6);patch(13,19);patch(19,22);patch(29,30)
    for a,b in [(6,13),(22,29)]:
        patch(a,b,0,41);patch(a,b,55,n)
    face(rows[0][:-1][::-1],'glaze:a28663')
    face(rows[-1][:-1],enamel)
    loop=([(55,j) for j in range(8)]+[(i,7) for i in range(54,40,-1)]+
          [(41,j) for j in range(6,-1,-1)]+[(i,0) for i in range(42,55)])
    angles=[atan2((profile[6+j][1]-.044)/.032,(i-48)/7) for i,j in loop]
    angles.append(angles[0])
    def collar(t,r,depth,inner):
        y=-r*cos(t);z=.044+r*sin(t)
        for (a,b),(c,d) in zip(profile[6:13],profile[7:14]):
            if b<=z<=d:
                width=a+(c-a)*(z-b)/(d-b)-inner*.006
                return o+V((-sqrt(width**2-y**2)-depth,y,z))
    def curve(t):
        u=1-t
        return o+V((-(.073*u**3+.30*t*u*u+.273*u*t*t+.127*t**3),0,
                      .044*u**3+.132*t*u*u+.291*u*t*t+.103*t**3))
    sweep=[]
    for j in range(33):
        t=j/32
        d=(curve(t+.001)-curve(t-.001)).normalized()
        sweep.append((curve(t),.009+.0075*(1-t)**3+.002*t**8,d.cross(Y)*-1))
    wall=[]
    for inner in (0,1):
        grid=rows[22:30][::-1] if inner else rows[6:14]
        boundary=[grid[j][i] for i,j in loop]
        fillet=[boundary+boundary[:1]]
        for radius,depth in [(.024,0),(.020,.0005),(.018,.0017)]:
            fillet.append([collar(t,radius-.00265*inner,depth,inner) for t in angles])
        pipe=[[p+(up*sin(t)-Y*cos(t))*(r-.00265*inner) for t in angles] for p,r,up in sweep]
        if inner:
            wall.extend(pipe[::-1]+fillet[::-1])
        else:
            uv=[(atan2((p-o).y,(p-o).x)/tau%1,.028+.942*(p-o).z/.096) for row in fillet for p in row]
            surface(fillet,'celadon',uv)
            wall.extend(fillet[-1:]+pipe)
            for a in (pi/4,pi/2,3*pi/4):
                wall.append([curve(1)+d*.001325*sin(a)+(sweep[-1][2]*sin(t)-Y*cos(t))*(.009675+.001325*cos(a)) for t in angles])
    surface(wall,enamel)
    # Smooth across UV and glaze splits without averaging their colours.
    joins=defaultdict(list)
    for material in ('celadon','glaze'):
        pts,tri,ns,_,_=cur[material]
        for i,p in enumerate(pts):joins[tuple(p)].append((ns,i))
    for refs in joins.values():
        if len(refs)>1:
            normal=sum((ns[i] for ns,i in refs),V((0,0,0))).normalized()
            for ns,i in refs:ns[i]=normal
    for r,h,t in [(.043,.005,.0009),(.043,.091,.0011),(.044,.095,.0008),(.0457,.100,.0009),(.013,.113,.0008)]:
        ring(o+Z*h,r,t,brass,80)
    lathe(o,[(.036,.087),(.038,.088),(.038,.095),(.045,.096),(.046,.098),(.045,.101),
             (.036,.102),(.032,.105),(.023,.11),(.013,.113),(.008,.114),(.007,.118),
             (.01,.121),(.012,.126),(.0116,.128),(.0104,.1296),(.008,.1312),(.006,.132),(.003,.1328),(.001,.133)],enamel,80)
    ring(o+.119*Z,.008,.001,brass,48)
    # Hand-painted cobalt bands under the shoulder and above the foot.
    for h,r in ((.015,.057),(.079,.056)):
        ring(o+h*Z,r,.00067,'glaze:426075',96)
    def brush(t,edge):
        h=.082+.0015*sin(16*t)+edge*.00038
        return o+Z*h+radial(t)*(.0562-(h-.079)*.010/.006)
    surface([[brush(tau*j/384,edge) for j in range(385)] for edge in (-1,1)],'glaze:56758e')
    ring(o+.103*Z,.035,.0007,'glaze:305569',80)
    # Recessed steam vent on the upper slope of the cover.
    p=o+V((.017,-.017,.1096));axis=V((.31,-.31,1)).normalized()
    rod(p-.001*axis,p+.00024*axis,.002,'1e2824',12)
    ring(p,.0024,.00059,enamel,24,axis)
    def bez(a,b,c,d,t):
        return a*(1-t)**3+3*b*t*(1-t)**2+3*c*(1-t)*t*t+d*t**3
    def handle(t):
        return o+X*bez(.047,.136,.116,.054,t)+Z*bez(.079,.113,.009,.022,t)
    path=[handle(i/44) for i in range(45)]
    tube(path,[.0076+.005*abs(1-i/22)**5 for i in range(45)],enamel,24)
    # A single helical binding follows the centreline of the ceramic handle.
    turns=26
    binding=[]
    for j in range(turns*10+1):
        t=.21+.574*j/(turns*10)
        tangent=(handle(t+.001)-handle(t-.001)).normalized()
        axis=Y.cross(tangent)
        binding.append(handle(t)+.0081*(Y*cos(j*tau/10)+axis*sin(j*tau/10)))
    tube(binding,.00165,'coir:c99a59',7)
    for t in (.199,.795):
        ring(handle(t),.0085,.0019,'714125',18,handle(t+.005)-handle(t-.005))
    rng.setstate(state)


def broom():
    state=rng.getstate()
    rng.seed(76)
    p=V((2.902,-.251,F+.383))
    d=V((.145,.146,.966)).normalized()
    bamboo(p-d*.023,p+d*.853,.018,.83)
    # A fan of fine grass blades with staggered, split ends and stitched ribs.
    def blade(t,x,y):
        return p+V((.032*x+.168*x*t**1.64-.047*t*t,
                    .008*x+.026*y*(.55+.45*t)-.064*t*t,
                    -.38*t+.027*x*x*t*t))
    for i in range(560):
        x=u(-1,1);y=u(-1,1);w=u(.00064,.00155)
        tip=u(.946,1.003);curl=u(-.011,.011)
        rows=[]
        for t in (0,.19,.39,.56,.74,.88,tip):
            q=blade(t,x,y)+X*curl*t**3+Y*.003*sin(7*t+i)*t
            span=(X+Y*(.6*sin(i*1.3)))*w*(1.24-.82*t**6)
            rows.append([q-span,q+span])
        surface(rows,'coir:'+pick(['bd8b48','daba75','d5a85e','b78952','a77132','ecc984']),
                [(i*.17+s*.035,t/6) for t in range(7) for s in (0,1)],.92+.14*y)
    for j in range(5):
        ring(p+d*.008*j,.036-.003*j,.004,'coir:91562e',32,d)
    for t in (.365,.385,.405):
        path=[blade(t,cos(i*tau/60),sin(i*tau/60)*1.55) for i in range(61)]
        tube(path,.0026,'coir:894829',7)
    for j in range(15):
        x=(j-7)/7
        for y in (-1.13,1.13):
            tube([blade(.35,x,y),blade(.42,x+.045,y)],.0013,'c78743',5)
    bind(p+d*.044,d,.019,5)
    q=p+d*.847
    tube([q+X*.017*sin(tau*j/20)+Z*.03*(1-cos(tau*j/20)) for j in range(21)],.0032,'coir:b38849',7)
    rng.setstate(state)
