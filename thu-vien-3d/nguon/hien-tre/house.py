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
mats={'wood','earth','grit','khan','split','straw','weave','daub','cloth'}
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
    if uv is None and len(p)==4:uv=[(0,0),(1,0),(1,1),(0,1)]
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
    if uv is None:uv=[(i/(n-1),j/(m-1)) for j in range(m) for i in range(n)]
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
            tex.append((off+i/n*max(.06,r[0]*4.2),dist*.6))
            if j and i:
                ix=len(pts)-1
                tri.extend([(ix-n-2,ix-n-1,ix),(ix-n-2,ix,ix-1)])
    emit(pts,tri,c,tex,norm,light)
    if cap:
        m=c if c not in mats else aged
        face(pts[:n][::-1],m,light=light)
        face(pts[-n-1:-1],m,light=light)
def rod(a,b,r,c=wood,n=8,l=1):tube([a,b],r,c,n,l)
def lathe(o,prof,c,n=20,axis=Z,light=1,cap=True):
    o=V(o);a,b,d=basis(axis)
    rows=[];uv=[];lights=[]
    for r,z,*l in prof:
        rows.append([o+z*d+r*(cos(tau*i/n)*a+sin(tau*i/n)*b) for i in range(n+1)])
        uv.extend([(i/n*prof[0][0]*7,z*1.9) for i in range(n+1)])
        lights.extend([light*(l[0] if l else 1)]*(n+1))
    surface(rows,c,uv,lights)
    if cap:
        for row,s in [(rows[0],-1),(rows[-1],1)]:
            ring=row[:-1:];face(ring[::s],c,[(.5+.43*cos(tau*i/n),.5+.43*sin(tau*i/n)) for i in range(n)][::s],light)
def ring(p,r,t,c,n=16,ax=Z,light=1):
    lathe(p,[(r+t*cos(i*tau/5),t*sin(i*tau/5))for i in range(6)],c,n,ax,light,False)
aged='73472a'
def beam(start,end,w,h,c=wood,l=1,bevel=0,across=None):
    start,end=V(start),V(end);a,b,t=basis(end-start)
    if across is not None:a=V(across).normalized();b=t.cross(a)
    x=w/2;y=h/2;v=min(bevel,x*.47,y*.47)
    profile=[(x,-y),(x,y),(-x,y),(-x,-y)] if not v else [(x,-y+v),(x,y-v),(x-v,y),(-x+v,y),(-x,y-v),(-x,-y+v),(-x+v,-y),(x-v,-y)]
    rows=[[o+a*i+b*j for i,j in profile] for o in [start,end]]
    cap=aged if c==wood else c
    for row,s in zip(rows,[-1,1]):face(row[::s],cap,light=l)
    f=u(0,1);y0=u(0,1);length=(start-end).length
    for i,p in enumerate(rows[0]):
        j=(i+1)%len(profile);q=rows[0][j];width=(p-q).length
        scale=1.2 if c==wood else .86
        if c==weave:scale=1.9
        k=f+width*scale;g=y0+length*(.61 if c==wood else scale)
        face([p,q,rows[1][j],rows[1][i]],c,[(f,y0),(k,y0),(k,g),(f,g)],l*(1.1 if v and i%2 else 1));f=k
def box(x,y,z,w,d,h,c=wood,l=1,bev=0):
    p=V((x,y,z))
    if w>=max(d,h):beam(p-X*w/2,p+X*w/2,d,h,c,l,bev)
    elif d>=h:beam(p-Y*d/2,p+Y*d/2,w,h,c,l,bev)
    else:beam(p-Z*h/2,p+Z*h/2,d,w,c,l,bev)
def bamboo(p,q,r=.038,l=1):
    d=V(q)-V(p);a=d.normalized()
    tube([p,V(p)+d*.52,q],[r*1.04,r,r*.915],'wood',9,l)
    for j in range(round(d.length/.36)):
        t=(j+.52)/round(d.length/.36)
        pt=V(p)+t*d
        rod(pt-.007*a,pt+.006*a,r*(1.159-.099*t),gold,9,l*.84)
def bind(p,axis,r,num=4):
    d=V(axis).normalized()
    for j in range(num):rod(V(p)+j*.012*d,V(p)+(j+.876)*.012*d,r+u(.003,.007),rope,10,u(.61,1))
def vessel(x,y,z,sz,c):
    lathe((x,y,z),[(a*sz,b*sz,l) for a,b,l in [(.167,0,.33),(.171,.016,.42),(.201,.055,.67),(.245,.15,.84),(.285,.319,1),(.283,.445,1),(.266,.512,.98),(.235,.56,.85),(.162,.597,.72),(.148,.619,.55),(.147,.639,.94),(.167,.644,1.05),(.169,.667,.92),(.131,.668,.89),(.128,.61,.31),(.174,.58,.16),(.238,.466,.11),(.249,.321,.11),(.13,.034,.12)]],c,28)
    for h,r in [(.499,.275),(.517,.267),(.574,.213)]:ring((x,y,z+h*sz),r*sz,.005*sz,'glaze:6f4224',24)
    rod((x,y,z+.507*sz),(x,y,z+.511*sz),.209*sz,'glass:243b34',22)
def bowl(x,y,z,s=1):
    o=V((x,y,z))
    lathe(o,[(r*s,h*s) for r,h in [(.032,0),(.032,.013),(.043,.017),(.062,.034),(.076,.066),(.079,.083),(.075,.086),(.071,.077),(.065,.052),(.042,.021),(.016,.018)]],'glaze:e7dbbe',18)
    for h,r in [(.075,.077),(.064,.075),(.018,.043)]:ring(o+Z*h*s,r*s,.0024*s,'glaze:1c4360',16)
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
            lights.append(l*(shade(v,t,s) if shade else 1))
        rows.append(row)
    surface(rows,c,uv,lights)
def base():
    group('Nen_dap')
    box(0,(D-P-.22)/2,.098,W*2+.336,D+P+.63,.193,'earth',.69,.033)
    sheet((-W-.155,-P-.415,.198),X*(W*2+.31),Y*(D+P+.607),56,54,'earth',2.03,.86,.006,lambda v,i,j:.77+.14*sin(v.x*1.66)+u(-.08,.08)+.26*exp(-1.8*(v.x-E)**2))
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
def post(x,y,z,r=.08,exposed=False):
    block(x,y,.22,.22)
    box(x,y,F+.103,.29,.289,.206,'grit',.72,.019)
    box(x,y,F+.22,.247,.243,.066,'grit',.64,.012)
    p=V((x,y,F+.245));q=V((x,y,z))
    tube([p,p.lerp(q,.185)+.008*X,p.lerp(q,.61)-.01*Y,q],[r*1.14,r*1.07,r,r*.93],wood,12,u(.54,.79))
    bind(p+.043*Z,Z,r*1.15,3)
    if exposed:
        bind(q-.182*Z,Z,r+.004)
        for s in [-1,1]:
            if abs(x+s*.49)<W:
                beam(q-Z*.474,q+X*.43*s-Z*.071,.071,.093,wood,.56,.008)
                knot(q-Y*r-Z*.36,-Y)
        beam(q-Z*.546,q+Y*.49+.028*Z,.065,.08,wood,.582,.009)
        box(x,y-.014,z-.075,.228,.229,.112,wood,.71,.011)
        box(x,y-.119,z-.105,.095,.072,.069,wood,.4,.008)
def plaster(o,A,w,h,holes):
    o=V(o);normal=A.cross(Z)
    def wall(a,b,l,t):
        if b-a<.01 or t-l<.005:return
        p=o+A*a+Z*l;L=A*(b-a);B=Z*(t-l)
        def paint(v,i,j):
            dirt=.21+.59*(1-exp(-3.56*(v.z-F)))+.064*sin(v.x*5+v.y*4)+u(-.061,.063)
            if v.x>1.45 and v.y>D-1.06:
                dirt*=1-.79*exp(-((v.x-2.42)**2+(v.y-D)**2)*1.25)*min(1,v.z)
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
    end=0
    for a,b,l,t in sorted(holes):
        wall(end,a,F,h);wall(a,b,F,l);wall(a,b,t,h);end=b
        for x in [a,b]:
            p=o+A*x
            beam(p+Z*max(F,l-.07),p+Z*(t+.086),.259,.128,wood,.54,.012,normal)
            for z in [l+.105,t-.074]:
                knot(p+normal*.133+Z*z,normal)
        for z in [l,t]:
            beam(o+A*(a-.137)+Z*z,o+A*(b+.137)+Z*z,.291,.108 if z>F else .065,wood,.65,.009)
        if l==F:continue
        for i in range(1,9):
            p=o+A*(a+(b-a)*i/9)
            bamboo(p+l*Z,p+t*Z,u(.016,.024),.89)
        for z in [l+.21,t-.203]:
            beam(o+A*a+Z*z,o+A*b+Z*z,.063,.043,wood,.66,.004)
        # A rolled reed blind with transverse cords.
        start=o+A*(a-.05)+Z*(t+.049)+normal*.17
        for i in range(9):
            p=start-Z*(.022*i)
            rod(p,p+A*(b-a+.1),.011,wood,6,u(.61,.96))
        p=start-Z*.228
        rod(p,p+A*(b-a+.105),.063,'split',12)
        for t0 in [.095,.5,.906]:
            p1=start+(b-a+.093)*t0*A
            rod(p1,p1-Z*.428,.006,rope,5)
            rod(p1-Z*.222,p1+.026*A-Z*.222,.072,dark,10)
    wall(end,w,F,h)
def scar(x,y,z,l,h,A):
    # Small lost areas of daub reveal woven lath and wood battens.
    origin=V((x,y,z));n=A.cross(Z);pts=[]
    for i in range(24):
        a=tau*i/24
        pts.append(origin+A*cos(a)*l*u(.61,1.12)+Z*sin(a)*h*u(.61,1.12))
    for i in range(24):
        a,b=pts[i-1],pts[i]
        face([origin,a,b],dark,light=.47)
        face([a,b,b+(b-origin)*.19-n*.006,a+(a-origin)*.19-n*.006],'daub',light=.59)
    for s in [-.53,-.26,.03,.32,.6]:
        d=l*sqrt(1-s*s)*u(.62,.81)
        beam(origin-A*d+s*Z*h+n*.003,origin+A*d+s*Z*h+n*.003,.012,h*.156,wood,.38)
    for s in [-.54,-.08,.41]:
        beam(origin+s*A*l-Z*h*.654+n*.009,origin+s*A*l+Z*h*.69+n*.009,l*.112,.012,wood,.45,across=A)
def house():
    group('Vach_dat_va_khung')
    plaster((-W,0,0),X,2*W,2.822,[(W+E-H-.057,W+E+H+.057,F,2.424),(W-2.522,W-1.143,1.121,2.128),(W+1.635,W+2.635,1.218,2.152)])
    plaster((W,D,0),-X,2*W,2.822,[(W+1.438,W+2.536,1.243,2.179)])
    plaster((-W,D,0),-Y,D,2.822,[(.956,2.24,1.105,2.045)])
    plaster((W,0,0),Y,D,2.822,[(1.182,2.59,1.137,2.147)])
    for k in [-1,1]:
        for y in [0,D]:
            post(W*k,y,2.865,.109)
        post(W*k,1.81,2.87,.088) if k<0 else None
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
    scar(-2.765,-.12,.805,.186,.305,X)
    scar(W+.124,3.185,.781,.272,.219,Y)
    scar(W+.123,.658,1.668,.151,.128,Y)
    scar(-W-.123,1.292,1.64,.285,.188,-Y)
    # Diamond ventilation lattice over the entrance
    box(E,-.137,2.56,1.76,.037,.14,dark,.412)
    for j in range(14):
        a=V((E-.78+j*.12,-.167,2.56))
        for side in [-1,1]:
            beam(a-X*.054-Z*.065*side,a+X*.054+Z*.065*side,.02,.019,teak,.903)
def doors():
    for s,name in [(-1,'Cua_trai'),(1,'Cua_phai')]:
        x=E+s*H
        group(name,(x,-.154,F+.032))
        edge=x-s*.006
        for j in range(6):
            w=(H-.012)/6
            xc=edge-s*(j+.5)*w
            box(xc,-.151+u(-.002,.002),1.299,w-u(.003,.006),.055,2.105-u(0,.007),wood,u(.47,.86),.005)
        for z in [.453,1.258,2.157]:
            for y in [-.197,-.105]:box(x-s*H*.5,y,z,H-.014,.052,.102,wood,.487,.009)
            box(x-s*.135,-.228,z,.306,.012,.06,iron)
            for j in range(3):knot((x-s*(.059+.079*j),-.235,z),-Y)
            rod((x,-.193,z-.101),(x,-.193,z+.101),.021,iron,9)
            for k in [-.075,0,.075]:rod((x,-.193,z+k-.012),(x,-.193,z+k+.012),.025,bronze,9)
            knot((x-s*(H-.065),-.224,z),-Y)
        beam((x-s*.067,-.105,.535),(x-s*(H-.062),-.105,1.176),.044,.073,wood,.59,.004)
        at=V((E+s*.125,-.194,1.155))
        box(*at,.082,.021,.173,iron,1,.008)
        rod(at,at-.059*Y,.018,bronze)
        ring(at-.048*Y-.055*Z,.055,.008,bronze,20,Y)
        box(E+s*.164,-.226,1.401,.127,.056,.044,iron)
        box(E+s*.139,-.257,1.409,.202,.024,.023,bronze)

def slope(sign,porch=False):
    # Irregular shell plus individually bent and torn blades, grouped into sheaves.
    w=3.415 if porch else 3.741
    y0,z0=(-2.023,2.343) if porch else ((-.684 if sign==1 else D+.684),2.49)
    y1,z1=(-.112,2.894) if porch else (D/2,4.644)
    def profile(x,t):
        belly=1-(x/w)**2
        sag=belly*(.108 if not porch else .069)+.018*sin(x*3.775+t)+.021*cos(x*2.115)
        droop=max(0,.08-t)**1.2*(1.74 if porch else 2.13)
        return V((x,y0+(y1-y0)*t,z0+(z1-z0)*t-sag-.091*sin(pi*t)-droop))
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
    # Long bundles, interrupted eave and randomized overlaps instead of straight courses.
    courses=3 if porch else 5
    nseg=107
    for j in range(courses):
        pts=[[] for _ in range(5)];uv=[[]for _ in pts];shade=[[]for _ in pts]
        off=u(0,1)
        def foot(x):
            return (j+.096*sin(5.335*x+j)+.066*sin(17*x)+.092*cos(8.37*x+j)+u(-.06,.065))/courses
        for i in range(nseg+1):
            x=w*(2*i/nseg-1);a=foot(x);b=min(1.026,(j+1.55)/courses)
            thick=u(.091,.159)+(0 if j else .032)
            yshade=u(.79,1.155)
            for m,(t,z,k) in enumerate([(a+.017,-.064,.39),(a-.011,.044,.71),(a,thick,1.05),(a+(b-a)*.412,.089,.979),(b,.014,.637)]):
                p=profile(x+.021*sin(i*.5+t*6),t)+normal*z
                pts[m].append(p)
                uv[m].append((off+x*.57,[.065,.123,.147,.462,.966][m]))
                shade[m].append(yshade*k*(.84 if not j else .90))
        surface(pts,reed,sum(uv,[]),sum(shade,[]),sign<0)
        for edge in [0,-1]:
            face([pts[i][edge] for i in [0,1,2,3,4]],dark,light=.784)
        # Feathered broken tips and hand-laid split leaf pieces.
        palette=['e2bc7c','ac8448','8d683e','ad9266','82542e','d7ab66','b38048']
        for i in range(539 if j==0 else 239):
            x=u(-w,w);a=foot(x);thick=u(.019,.148)
            base=profile(x,a)+normal*thick
            lean=u(-.066,.066);width=u(.004,.021)
            point=base-side*u(.086,.316 if j==0 else .204)+X*lean-Z*u(.008,.115 if not j else .063)
            v=base+side*u(.098,.279)+Z*.011-X*lean*.51
            col=pick(palette)
            face([point,base+X*width,v,base-X*width],col,light=u(.61,1.074))
        for i in range(78):
            x=u(-w,w);t=foot(x)+.023
            root=profile(x,t)+normal*u(.134,.182)
            tip=root-side*u(.146,.416 if not j else .286)-Z*u(.018,.106)+X*u(-.034,.034)
            up=profile(x+u(-.112,.112),min(1.002,t+.28))+normal*.049
            delta=X*u(.012,.045)
            face([tip-.41*delta,tip+.49*delta,root+delta,up,root-delta],reed,[(x,.04),(x+.015,.04),(x+.025,.2),(x+.026,.55),(x-.007,.2)],u(.548,.998))
    for s in [-1,1]:
        x=s*w
        tube([profile(x,t)+normal*.039 for t in [0,.085,.31,.65,.94,1]],.096,reed,10,.946)
        tube([profile(x+s*.09,t)+normal*.055 for t in [.006,.08,.315,.65,.96,1]],.045,wood,9,.756)
        for j in range(8):
            p=profile(x+s*.09,.058+j*.127)+normal*.054
            bind(p,side,.045,2)
    for i in range(-2,3):
        x=i*1.51+.064
        tube([profile(x+.025*sin(j),.073+j*.113)+normal*(.142+.023*sin(3.38*j))for j in range(9)],.023,wood,8,.82)
def roof():
    group('Mai_thao_roi')
    for sign in [-1,1]:slope(sign)
    slope(1,True)
    def ridge(x):
        return V((x,D*.5,4.63+.144*(x/3.7)**2+.018*sin(3.92*x)))
    tube([ridge(j*.152)for j in range(-25,26)],.215,reed,16,.864)
    for side in [-1,1]:
        tube([ridge(j*.152)+Y*.187*side+Z*.104 for j in range(-25,26)],.037,wood,9,.74)
    for i in range(-8,9):
        x=i*.45+u(-.057,.055);p=ridge(x)
        ring(p,.217,.014,dark,12,X)
        ring(p+.029*X,.22,.008,rope,12,X)
    beam((-W-.46,D/2,4.314),(W+.46,D/2,4.314),.181,.181,wood,.58,.013)
    for x in [-W,-.911,1.571,W]:
        beam((x,-.19,2.588),(x,D+.18,2.588),.138,.18,wood,.62,.009)
        rod((x,D/2,2.586),(x,D/2,4.311),.083,wood,10,.68)
        for s in [1,-1]:
            beam((x,D/2+s*2.19,2.575),(x,D/2,4.318),.135,.139,wood,.62,.009)
            beam((x,D/2+s*1.181,2.584),(x,D/2,3.502),.098,.099,wood,.62,.009)
            beam((x,D/2+s*1.022,2.61),(x,D/2+s*1.022,3.515),.071,.072,wood,.73,.006)
        bind((x,D/2,3.507),Z,.089)
        beam((x,-P,2.305),(x,.058,2.724),.123,.116,wood,.53,.01)
    for s in [-1,1]:
        for j in range(22):
            y=u(.23,D-.23);z=2.91+min(y,D-y)*.61
            a=V((s*(W+.08),y,z));b=a+s*X*.08-Z*u(.092,.241)
            face([a-.029*Y,a+.024*Y,b],pick([aged,dark,teak]),light=.714)

def bench(x,y,w,d,h,style=False,mat=wood):
    top=F+h
    for i in [-1,1]:
        for j in [-1,1]:
            a=V((x+i*(w/2-.079),y+j*(d/2-.068),F))
            beam(a,a+Z*(h-.031),.083,.089,mat,.583,.009)
            if style:
                box(a.x,a.y,F+.062,.111,.114,.117,mat,.62,.012)
                box(a.x,a.y,top-.178,.113,.114,.041,mat,.648,.008)
        box(x,y+i*(d/2-.072),top-.092,w-.099,.053,.118,mat,.53,.006)
        box(x+i*(w/2-.085),y,top-.09,.069,d-.061,.111,mat,.68,.006)
        box(x+i*(w/2-.079),y,F+.155,.048,d-.092,.066,mat,.61,.005)
        if style:
            for j in [-1,1]:
                beam((x+i*(w/2-.079),y+j*(d/2-.081),top-.271),(x+i*(w/2-.291),y+j*(d/2-.081),top-.062),.05,.059,mat,.73)
    n=ceil(d/.17)
    for i in range(n):
        box(x,y+d*((i+.5)/n-.5),top-.024,w,d/n-.005,.048,mat,u(.72,.99),.006)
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
    sheet((x-.701,y-.998,z+.003),X*1.402,Y*1.996,12,18,weave,.584,.948,.002)
    for i in [-1,1]:
        box(x+i*.684,y,z+.01,.031,2,.013,rust)
        for j in range(3):
            box(x,y+i*(.968-.036*j),z+.009,1.405,.024,.01,[rust,indigo,rust][j])
    # Cotton pillow, with a pinched seam instead of a beveled block.
    for i in [-1,1]:
        center=V((x+i*.333,y+.642,z+.117))
        for sign in [-1,1]:
            rows=[]
            for j in range(11):
                v=j/5-1;row=[]
                for n in range(15):
                    a=n/7-1
                    h=.106*max(0,(1-v*v)*(1-a*a))**.38
                    h*=1-.13*exp(-6*(v*v+a*a))+.047*cos(v*25+a*21)
                    row.append(center+V((a*(.302+.021*v*v),v*(.183+.017*a*a)+.025*a*i,h*sign+.014*sin(5*a+7*v)*(1-h*8))))
                rows.append(row)
            surface(rows,'cloth',lights=.899,rev=sign<0)
        tube(rows[0]+[r[-1]for r in rows[1:]]+rows[-1][-2::-1]+[r[0]for r in rows[-2::-1]],.006,'8d4d32',5)
    # A rumpled checked quilt falls over the open long edge of the bed.
    rows=[];uv=[]
    for j in range(27):
        row=[]
        for i in range(37):
            t=i/36;f=j/26
            a=min(t,.825);hang=max(0,t-.825)
            xx=x-.616+1.792*a+.021*sin(3.77*f+1.01)+.038*sin(hang*16)
            yy=y-.945+1.15*f+.048*sin(13*t+f*8)+.122*t*f
            zz=z+.059+.018*sin(23*t+2*cos(7*f))+.017*cos(53*t+7*f)+.011*cos(f*21+t*16)
            zz+=.093*exp(-85*(f-.864+.06*cos(11*t))**2)+.019*sin(t*16)*f*f
            zz-=hang*2.19*(.864+.224*sin(9*f))
            row.append(V((xx,yy,zz)));uv.append((t*2.29,f*1.88))
        rows.append(row)
    surface(rows,'khan',uv,1)
    for seam in (rows[0],rows[-1],[r[-1] for r in rows]):tube(seam,.008,indigo,5)
    # Hooks and a folded working scarf on the side wall
    rod((-2.943,.418,1.913),(-2.943,1.347,1.913),.033,wood)
    for j in range(3):
        rod((-3.013,.54+.348*j,1.913),(-2.828,.54+.348*j,1.974),.017,aged)
    cloth=[[V((-2.781+.054*cos(i*1.545+j*.094)-.008*j,.711+i*.035,1.997-j*.069+.034*cos(i*.66))) for i in range(12)] for j in range(14)]
    surface(cloth,'khan')
def brew():
    group('Ban_tra')
    x=1.987;y=1.287;z=F+.645
    bench(x,y,1.229,.686,.645,True)
    for j in [-1,1]:bench(x,y+.618*j,.995,.247,.336)
    lathe((x,y,z),[(.238,0),(.269,.006),(.28,.031),(.265,.029),(.258,.012)],'metal:a58746',28)
    lathe((x,y,z+.011),[(.069,0),(.094,.016),(.103,.07),(.094,.111),(.073,.131),(.089,.14),(.065,.154)],'glaze:3c6451',24)
    lathe((x,y,z+.164),[(.074,0),(.071,.01),(.032,.025),(.014,.031),(.022,.042),(.01,.056)],'glaze:485332',20)
    tube([(x-.095,y,z+.052),(x-.128,y,z+.072),(x-.14,y,z+.128),(x-.164,y,z+.158),(x-.194,y,z+.163)],[.034,.023,.018,.013,.016],'glaze:51694d',10)
    tube([(x+.078+.082*sin(i*pi/12),y,z+.094+.058*cos(i*pi/12)) for i in range(13)],.012,'glaze:334837',8)
    for level,radius in [(.043,.101),(.05,.102),(.14,.089)]:
        ring((x,y,z+level),radius,.0019,'glaze:aaa66e',28)
    ring((x,y,z+.029),.274,.003,'metal:6f4524',36)
    for i in range(5):
        a=pi*2*i/5+.39
        center=V((x+.207*cos(a),y+.207*sin(a),z+.012))
        bowl(*center,.592)
        if i in (1,2,4):rod(center+Z*.031,center+Z*.033,.038,'glass:91541b',20)
    lathe((x+.413,y+.026,z),[(.083,0),(.127,.024),(.148,.052),(.144,.067),(.128,.051),(.111,.028)],'glaze:deb780',24)
    for i in range(4):
        a=i*pi/2
        lathe((x+.413+.061*cos(a),y+.026+.061*sin(a),z+.027),[(.025,0),(.048,.022),(.052,.061),(.034,.086),(.016,.089)],pick(['919138','8b9b45','abc052']),16)
        stem=V((x+.413+.061*cos(a),y+.026+.061*sin(a),z+.115))
        rod(stem,stem+Z*.021+X*.005,.004,dark,6)
        face([stem+.012*Z,stem+.012*Y+.041*X+.025*Z,stem+.081*X+.012*Z,stem-.014*Y+.041*X+.022*Z],'566a2e')
def rack():
    group('Chan_bat')
    x=.039;y=3.984
    block(x,y,1.697,.573)
    for i in [-1,1]:
        for j in [-1,1]:
            a=V((x+i*.79,y+j*.233,F))
            beam(a,a+Z*1.748,.069,.079,wood,.62,.007)
        for z in [F+.12,F+.521,F+1.652]:
            box(x,y+.211,z,1.68,.074,.087,wood,.65)
    for j in range(9):
        box(x-.693+j*.171,y+.222,F+.973,.162,.033,1.331,wood,u(.417,.682))
    for i,z in enumerate([.385,.888,1.344,1.844]):
        box(x,y,z,1.742,.567,.041,wood,.55,.007)
        box(x,y-.26,z+.034,1.742,.037,.061,wood,.624)
        if i==0:
            for j in range(3):vessel(x-.42+j*.42,y,z+.023,.61,'glaze:8f472b')
        if i==1:
            for j in range(5):
                for k in range(pick([2,3,4])):bowl(x+(j-2)*.274,y-.05,z+.021+k*.039,1.27)
        if i==2:
            for j in range(4):
                lathe((x-.563+j*.348,y,z+.022),[(.087,0),(.122,.042),(.117,.185),(.085,.21),(.075,.267),(.084,.304),(.069,.304)],pick(['glaze:596744','glaze:365c53','glaze:a77749']),16)
                rod((x-.563+j*.348,y,z+.317),(x-.563+j*.348,y,z+.341),.073,wood)
    basket(x-.235,y,1.866,.321,.222)
    for i in range(2):vessel(x+.287+i*.279,y,1.866,.454,'glaze:734128')
def dishes(x,y,h,sz):
    lathe((x,y,h),[(sz*r,sz*z) for r,z in [(.11,0),(.175,.042),(.206,.091),(.212,.17),(.177,.214),(.171,.236),(.184,.251),(.187,.269),(.173,.271)]],'metal:493f33',24)
    lathe((x,y,h+.269*sz),[(r*sz,l*sz) for r,l in [(.18,0),(.172,.018),(.088,.057),(.036,.061),(.026,.079),(.041,.097)]],'metal:6e6354',24)
    for s in [-1,1]:
        tube([(x+s*(.184+.071*sin(i*pi/8))*sz,y+.054*cos(i*pi/8)*sz,h+.195*sz) for i in range(9)],.015,iron,7)
def stove():
    group('Bep_cui')
    block(2.019,3.658,1.823,1.222)
    for i in range(6):
        for j in range(4):
            box(1.222+i*.30,3.234+j*.278,F+.042,.298,.273,.082,'grit',u(.48,.75),.008)
    for i in range(2):
        x=1.514+.909*i;y=3.797+.058*i
        # Clay horseshoe firebox with arched open mouth, flared rim and three pot rests.
        rows=[];uv=[];lights=[]
        for r,z,a,l in [(.35,0,.6,.65),(.344,.064,.58,.76),(.319,.259,.561,.9),(.296,.348,.41,.81),(.262,.397,.048,.57),(.229,.392,.043,.25),(.224,.336,.351,.219),(.232,.237,.535,.094),(.237,.029,.65,.13)]:
            row=[]
            for j in range(25):
                v=-pi/2+a+(tau-2*a)*j/24
                row.append(V((x+r*cos(v),y+r*sin(v),F+.08+z+u(-.006,.006))))
                uv.append((j/24,z));lights.append(l)
            rows.append(row)
        surface(rows,'earth',uv,lights)
        for side in [0,-1]:face([r[side] for r in rows],'663825')
        for j in range(3):
            a=j*tau/3+pi/2
            lathe((x+.216*cos(a),y+.216*sin(a),.639),[(.074,0),(.057,.071),(.042,.089)],'grit',9,light=.21)
        rod((x,y,.29),(x,y,.313),.238,'grit',16,.146)
        for n in range(17):
            q=V((x+.136*cos(n*2.4),y-.144+.145*sin(n*2.4),.344+(n%4)*.024))
            rod(q,q+.031*Z,.025,'ember:b43f1a' if i==0 and n%2 else iron,6)
        for j in range(4):
            p=V((x-.12+j*.076,3.139+u(.01,.193),.328+u(-.002,.012)))
            q=V((x+(j-1.5)*.063,3.83,.361))
            rod(p,p.lerp(q,.595),.041,wood,8,.37)
            rod(p.lerp(q,.58),q,.042,'251f1b',7)
        for j in range(31):
            a=x+u(-.159,.159);b=y-u(.184,.628)
            rod((a,b,.284),(a+.01,b,.299),u(.008,.036),pick([ash,iron,'362d24','77462a']),5)
        if i==0:dishes(x,y,.687,1.046)
        else:
            lathe((x,y,.678),[(.142,0),(.217,.063),(.279,.158),(.313,.226),(.308,.239),(.29,.225),(.235,.141),(.176,.084),(.115,.025)],'metal:2a2623',24)
            rod((x+.255,y,.894),(x+.484,y,.979),.023,iron,8)
    beam((1.124,4.198,1.978),(2.863,4.198,1.978),.067,.091,wood,.447)
    for j in range(5):
        x=1.238+j*.37
        rod((x,4.26,1.965),(x,4.073,1.942),.014,iron)
        if j in (1,4):
            rod((x,4.074,1.976),(x,4.074,1.63),.02,iron,9)
            lathe((x,4.092,1.508),[(.071,-.048),(.14,0),(.181,.073),(.176,.083),(.112,.011),(.069,-.02)],'metal:453f35',20,Y)
        else:
            rod((x,4.089,1.947),(x,4.056,1.493+u(-.08,0)),.021,wood,8,.71)
            lathe((x,4.079,1.446),[(.023,-.07),(.066,-.029),(.087,.031),(.078,.039),(.059,-.009),(.026,-.044)],aged,13,Y)
    for j in range(8):
        y=2.472+u(.047,.436);z=F+.06+.038*j
        rod((2.241,y,z),(2.907,y+.062,z+.015),u(.036,.054),wood,7,u(.397,.90))
    block(2.624,2.735,.54,.484)
def basket(x,y,z,r,h):
    lathe((x,y,z),[(r*.588,0),(r*.831,h*.248),(r*.947,h*.626),(r,h*.99),(r*.933,h),(r*.859,h*.555),(r*.756,h*.248),(r*.526,.023)],weave,26,light=.851)
    for f,k in [(.032,.637),(.786,.985),(.961,1)]:
        ring((x,y,z+h*f),r*k,.011,aged,24)
    for i in range(13):
        a=i*tau/13;v=V((cos(a),sin(a),0));o=V((x,y,z))
        tube([o+v*r*.635+.019*Z,o+v*r*.846+h*.268*Z,o+v*r*.973+h*.672*Z,o+v*r+h*Z],.005,rope,5)
def inside():
    bed();rack();brew();stove()

def hat(center,axis):
    # Conical leaf hat with brass-coloured bamboo ribs and two cloth ties.
    p=V(center);a,b,d=basis(axis)
    lathe(p,[(.284,0),(.282,.006),(.023,.204),(.009,.214),(.006,.214),(.014,.204),(.27,.003)],weave,33,d,.944,False)
    for j in range(8):
        f=j/8
        ring(p+(.008+.205*f)*d,.283-.264*f,.005 if j==0 else .0025,rope,28,d,.826)
    for j in range(15):
        v=cos(j*tau/15)*a+sin(j*tau/15)*b
        face([p+.274*v+d*.014,p+.281*v+.004*v.cross(d)+d*.009,p+d*.207],rope)
    tube([p-a*.183,p-a*.124-Z*.349,p+Z*-.479,p+a*.13-Z*.329,p+a*.167],.012,'863a34',7)
def lantern(x,y,z):
    rod((x,y,z+.423),(x,y,2.297),.006,iron,5)
    lathe((x,y,z),[(.064,0),(.085,.005),(.094,.031),(.088,.088),(.073,.104),(.043,.121)],'metal:3c5148',16)
    lathe((x,y,z+.105),[(.052,0,.3),(.076,.054,.98),(.074,.115,1),(.049,.189,.731)],'glaze:f4af55',16)
    lathe((x,y,z+.289),[(.084,0),(.086,.01),(.056,.026),(.048,.066),(.043,.072),(.044,.091)],'metal:364437',16)
    for s in [-1,1]:
        tube([(x+s*.079,y,z+.051),(x+s*.11,y,z+.132),(x+s*.11,y,z+.288),(x+s*.045,y,z+.352)],.012,'metal:364437',7)
        tube([(x-.07,y,z+.118),(x,y+s*.083,z+.197),(x+.076,y,z+.292)],.004,iron,5)
        tube([(x+s*.074,y,z+.118),(x,y-.083,z+.197),(x-s*.077,y,z+.292)],.003,iron,5)
    tube([(x+.108*cos(j*pi/12),y,z+.286+.166*sin(j*pi/12)) for j in range(13)],.005,iron,5)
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
        rows=[[leaf(j/9,i/3)for i in range(-3,4)]for j in range(10)]
        surface(rows,color,lights=[u(.746,1.19) for j in range(70)])
        tube([leaf(j/8,0)+Z*.004 for j in range(9)],[.006*sz*(1-j/9)for j in range(9)],'889448',4,cap=False)
        for j in [1,2,3,4]:
            for s in [-1,1]:
                a1=leaf(j/7,0)+Z*.004;a2=leaf(j/7+.107,.815*s)+Z*.005
                face([a1-.003*v,a2,a1+.003*v],'93a24a')
def pumpkin(p,r,col):
    p=V(p)
    rows=[];shade=[]
    for j in range(9):
        row=[]
        t=-pi*.5+j*pi/8
        for i in range(25):
            a=tau*i/24
            a0=(1+.098*cos(a*8))*r*cos(t)
            row.append(p+V((a0*cos(a),a0*sin(a),r*(.703*sin(t)+.075*sin(t*4)))))
            shade.append(.81+.184*cos(a*8))
        rows.append(row)
    surface(rows,col,lights=shade)
    tube([p+Z*.52*r,p+Z*.8*r,p+Z*.997*r+X*.164*r],[.021,.014,.011],'696538',6)
def yard():
    group('Hang_hien')
    bench(-1.937,-.828,1.727,.816,.487,True)
    sheet((-2.652,-1.177,.694),X*1.385,Y*.695,8,5,weave,.543,.894)
    basket(-2.255,-.774,.698,.266,.168)
    for j in range(3):
        a=j*tau/3
        pumpkin((-2.255+.106*cos(a),-.774+.106*sin(a),.814),.101,['a7631c','bd902d','798336'][j])
    # A sun hat hanging on the outermost post.
    hat((-3.027,-1.807,1.619),(-.427,-1,.392))
    lantern(1.934,-1.546,1.819)
    vessel(2.283,-.715,F,1.376,'glaze:79401f')
    vessel(2.817,-1.147,F,.812,'glaze:4a6144')
    block(2.263,-.715,.744,.744);block(2.817,-1.147,.397,.397)
    tube([(2.14,-.683,1.052),(2.54,-.744,1.109),(2.797,-.766,1.157)],.017,rope,7)
    lathe((2.109,-.672,1.039),[(.039,-.064),(.103,-.032),(.133,.041),(.124,.049),(.098,.013),(.036,-.037)],dark,17)
    # A handheld fan broom and bundled dry firewood.
    rod((1.387,-.355,.481),(1.521,-.239,1.43),.015,teak)
    for i in range(55):
        p=V((1.351+u(-.129,.131),-.371+u(-.08,.08),F))
        tube([p,p.lerp(V((1.388,-.361,.597)),.57),V((1.406,-.346,.624))],[.008,.007,.004],pick(['a58042','b59a63','886634']),4,cap=False)
    bind((1.384,-.356,.496),(.07,.09,1),.044,6)
    group('Bui_mon_va_co')
    for x,y,s in [(-3.453,-1.128,.95),(3.604,.464,1.02),(3.566,1.368,.632),(-3.452,-.172,.64)]:
        taro(x,y,.011,s)
    for x,y in [(-3.537,-.994),(3.543,.731),(-2.86,-2.086),(2.99,-2.087),(-3.501,1.115),(3.406,3.899)]:
        for i in range(26):
            p=V((x+u(-.26,.26),y+u(-.201,.201),.001))
            for j in range(5):
                a=u(0,tau);v=V((cos(a),sin(a),0));s=v.cross(Z)*.009
                tip=p+v*u(.079,.211)+Z*u(.041,.225)
                if tip.y>-.12 and abs(tip.x)<3.245:tip.x=copysign(3.245,tip.x)
                mid=p.lerp(tip,.492)+.061*Z
                face([p,mid-s,tip,mid+s],pick(['657532','7b8c38','b39b52','60792c']),light=.8)
    group('Chum_rai_va_cui')
    for k in range(4):
        for j in range(6-k):
            y=2.627+j*.126+k*.058
            a=V((3.304,y,.083+k*.114));b=V((u(3.861,4.103),y+u(-.036,.036),a.z+.019))
            tube([a,a.lerp(b,.62)+Z*.008,b],[.067,.06,.055],wood,7,u(.454,.828))
    # Small brick and stone transition around the foundation
    for k in range(97):
        x=pick([-1,1])*u(3.331,3.583);y=u(-1.986,D+.138)
        if k<35:x=pick([-1,1])*u(1.543,3.204);y=u(-2.038,-2.161)
        r=u(.019,.086)
        lathe((x,y,0),[(r,0),(r*.781,r*.56),(r*.332,r*.86)],'grit',6,light=u(.51,.947))
    for x,y in [(-2.996,-1.278),(2.302,-1.677)]:
        lathe((x,y,F),[(.107,0),(.128,.047),(.164,.24),(.185,.258),(.181,.309),(.154,.307),(.148,.275)],'glaze:894021',16)
        rod((x,y,F+.271),(x,y,F+.282),.149,dark,16)
        block(x,y,.31,.31)
        for _ in range(58):
            p=V((x+u(-.084,.084),y+u(-.08,.08),F+.275))
            a=u(0,tau);v=V((cos(a),sin(a),0));s=v.cross(Z)*u(.007,.023)
            tip=p+v*u(.147,.294)+Z*u(.063,.344)
            mid=p.lerp(tip,.41)+Z*u(.155,.362)
            col=pick(['42572b','557338','787b2b','8b9a39'])
            surface([[p.lerp(tip,t)+Z*(4*t*(1-t)*(mid.z-.5*(tip.z+p.z)))+s*w*(1.02-t) for w in [-1,1]]for t in (0,.24,.49,.71,.94)],col)

