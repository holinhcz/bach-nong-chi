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
mats={'muslin','su','palm','rings','iron','rattan','reedmat','wood','earth','grit','khan','split','straw','weave','daub','cloth'}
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
            tex.append((off+i/n*max(.06,r[0]*4.2),dist*.6))
            if j and i:
                ix=len(pts)-1
                tri.extend([(ix-n-2,ix-n-1,ix),(ix-n-2,ix,ix-1)])
    emit(pts,tri,c,tex,norm,light)
    if cap:
        m='rings' if c==wood else c
        enduv=[(.5+.48*cos(tau*i/n),.5+.48*sin(tau*i/n)) for i in range(n)]
        face(pts[:n][::-1],m,enduv[::-1],light)
        face(pts[-n-1:-1],m,enduv,light)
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
    cap='rings' if c==wood else c
    for row,s in zip(rows,[-1,1]):
        face(row[::s],cap,[(.5+i/w,.5+j/h) for i,j in profile][::s],l*.87)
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
    a,b,d=basis(axis);p=V(p)
    # One continuous lash with two crossing turns and a tucked end.
    def point(t,h,dr=0):return p+(r+dr)*(a*cos(t)+b*sin(t))+h*d
    path=[point(j*tau/11,j*.011/11,.004+.001*sin(j*1.73)) for j in range(num*11+1)]
    tube(path,.0058,rope,5,.81)
    tube([point(i*tau/15,num*.011*(1-i/15),.012) for i in range(16)],.0054,'ae8651',5)
    tube([point(-.46,.014,.009),point(-.15,.022,.02),point(.08,.012,.021),point(.15,-.039,.008)],.0064,'947043',5)
def vessel(x,y,z,sz,c):
    lathe((x,y,z),[(a*sz,b*sz,l) for a,b,l in [(.167,0,.33),(.171,.016,.42),(.201,.055,.67),(.245,.15,.84),(.285,.319,1),(.283,.445,1),(.266,.512,.98),(.235,.56,.85),(.162,.597,.72),(.148,.619,.55),(.147,.639,.94),(.167,.644,1.05),(.169,.667,.92),(.131,.668,.89),(.128,.61,.31),(.174,.58,.16),(.238,.466,.11),(.249,.321,.11),(.13,.034,.12)]],c,48)
    for h,r in [(.499,.275),(.517,.267),(.574,.213)]:ring((x,y,z+h*sz),r*sz,.005*sz,'glaze:6f4224',24)
    if cur is groups.get('Lu_nuoc'):
        lathe((x,y,z+.577*sz),[(.164*sz,0),(.164*sz,.003)],'glass:789492',40)
def bowl(x,y,z,s=1):
    # Thrown porcelain with a recessed foot, turned lip and a painted exterior.
    o=V((x,y,z))
    outline=[(.027,0,.03),(.032,.001,.06),(.033,.009,.12),(.033,.014,.158),
             (.044,.018,.19),(.056,.026,.249),(.067,.041,.32),
             (.075,.062,.387),(.079,.081,.447),(.078,.085,.475),
             (.075,.086,.49),(.073,.082,.523),(.07,.064,.57),(.062,.043,.639),
             (.052,.032,.713),(.038,.024,.803),(.024,.021,.9),(.006,.02,.994)]
    rows=[];uv=[]
    n=36 if s<1 else 28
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
def post(x,y,height,radius=.08,exposed=False):
    block(x,y,.22,.22)
    rows=[];uv=[]
    for k,(z,r0) in enumerate([(-.014,.164),(.044,.159),(.178,.149),(.206,.137)]):
        row=[]
        for i in range(13):
            a=tau*i/12;v=cos(a);w=sin(a)
            r=r0/max(.81,abs(v),abs(w))+.004*sin(7*a+z*14+x)
            row.append(V((x+r*v,y+r*w,F+z+.006*sin(3*a+x))))
            uv.append((i/9,k*.16))
        rows.append(row)
    surface(rows,'grit',uv,.69);face(rows[-1][:-1],'grit')
    for i in range(9 if exposed else 0):
        a=tau*i/9
        pt=V((x+.16*cos(a),y+.16*sin(a),F-.002))
        lathe(pt,[(.031,0),(.026,.014),(.017,.023)],pick(['54503a','686340','57563a','706a4b']),6)
    z=height;r=radius
    box(x,y,F+.22,.247,.243,.066,'grit',.64,.012)
    p=V((x,y,F+.245));q=V((x,y,z))
    tube([p,p.lerp(q,.185)+.008*X,p.lerp(q,.61)-.01*Y,q],[r*1.14,r*1.07,r,r*.93],wood,19,u(.54,.79))
    bind(p+.043*Z,Z,r*1.15,3)
    if exposed:
        for j in range(8):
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
            dirt=.163+.59*(1-exp(-3.56*(v.z-F)))+.064*sin(v.x*5+v.y*4)+u(-.061,.063)
            if v.x>.72 and v.y>D-1.06:
                stain=sum(exp(-((v.x-k-.049*sin(v.z*8))**2*5+(v.y-D)**2*2)) for k in [1.56,2.479])
                dirt*=max(.187,1-(.69*stain+.127*sin(8*v.x+v.z)*stain)*min(1,v.z)*exp(-.4*(v.z-1.306)**2))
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
        if l>1.9:
            for j in range(4):
                z=l+.098+j*.141
                beam(o+A*a+Z*z,o+A*b+Z*z,.163,.019,wood,.41,.004,normal*.866-Z*.5)
            continue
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
def house():
    group('Vach_dat_va_khung')
    plaster((-W,0,0),X,2*W,2.822,[(W+E-H-.057,W+E+H+.057,F,2.424),(W-2.522,W-1.143,1.121,2.128),(W+1.635,W+2.635,1.218,2.152)])
    plaster((W,D,0),-X,2*W,2.822,[(W+1.438,W+2.536,1.243,2.179),(W-2.834,W-1.202,1.985,2.595)])
    plaster((-W,D,0),-Y,D,2.822,[(.956,2.24,1.105,2.045)])
    plaster((W,0,0),Y,D,2.822,[(1.182,2.59,1.137,2.147)])
    for k in [-1,1]:
        for y in [0,D]:
            post(W*k,y,2.865,.109)
        if k<0:post(W*k,1.81,2.87,.088)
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
    # Half-open outward-folding shutters on the gable walls. Leave the sleeping
    # and kitchen window bars exposed on the inside.
    for sign,ya,yb,za,zb in [(-1,2.17,3.454,1.105,2.045),(1,1.182,2.59,1.137,2.147)]:
        for s0,yy in [(-1,ya),(1,yb)]:
            if sign==-1 and s0==-1:continue
            A=Y*s0;B=X*sign
            width=(yb-ya)*.48
            a=V((sign*(W+.202),yy,za))
            for j in range(5):
                p=a+A*((j+.5)*width/5)
                beam(p,p+Z*(zb-za),width/5-.005,.032,wood,.535+.09*sin(j*3+yy),.004,A)
            for lev in (.134,zb-za-.126):
                q=a+B*.033+Z*lev
                beam(q,q+A*width,.041,.078,wood,.527,.003)
                rod(q-A*.039-Z*.067,q-A*.039+Z*.067,.018,iron,9)
                beam(q-A*.039,q-A*.039-B*.141,.027,.063,'iron',1)
                for d0 in [.08,width-.076]:
                    rod(q+A*d0,q+A*d0+B*.03,.009,'metal:745139',8)
            beam(a+B*.026+Z*.162,a+A*width+B*.026+Z*(zb-za-.16),.035,.05,wood,.51,.003)
    # Pegged sunshade over the long timber stack. Its two supports terminate on the wall.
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
    scar(-2.765,-.111,.678,.103,.129,X)
    scar(W+.115,3.185,.628,.137,.119,Y)

    scar(-W-.116,1.292,.552,.207,.118,-Y)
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
        edge=x-s*.016
        for j in range(6):
            w=(H-.022)/6
            xc=edge-s*(j+.5)*w
            box(xc,-.151+u(-.002,.002),1.299,w-u(.003,.006),.055,2.105-u(0,.007),wood,u(.47,.86),.005)
        for z in [.453,1.258,2.157]:
            for y in [-.197,-.105]:box(x-s*H*.5,y,z,H-.035,.052,.102,wood,.487,.009)
            box(x-s*.135,-.228,z,.306,.012,.06,iron)
            for j in range(3):knot((x-s*(.059+.079*j),-.235,z),-Y)
            rod((x,-.193,z-.101),(x,-.193,z+.101),.021,iron,9)
            for k in [-.075,0,.075]:rod((x,-.193,z+k-.012),(x,-.193,z+k+.012),.025,bronze,9)
            knot((x-s*(H-.065),-.224,z),-Y)
        beam((x-s*.067,-.105,.535),(x-s*(H-.062),-.105,1.176),.044,.073,wood,.59,.004)
        at=V((E+s*.125,-.184,1.155))
        box(*at,.082,.021,.173,iron,1,.008)
        rod(at,at-.059*Y,.018,bronze)
        ring(at-.046*Y-.055*Z,.055,.008,'metal:ae8050',32,Y)
        for i in [-1,1]:
            for j in [-1,1]:
                rod(at+V((.029*i,-.022,.072*j)),at+V((.029*i,-.01,.072*j)),.006,'metal:b49466',8)
        # Rough-cut plank cap above the hinge strap.
        box(x-s*.137,-.198,2.258,.18,.046,.035,wood,.491,.003)
        # Forged staples. The bar is pulled left before the two leaves move.
        for offset in ([.074,.318] if s<0 else [.074]):
            cx=E+s*offset
            tube([(cx,-.17,1.353),(cx,-.252,1.353),(cx,-.252,1.447),(cx,-.17,1.447)],.012,'metal:393632',8)
            for z in [1.349,1.451]:
                box(cx,-.188,z,.054,.031,.046,'iron',.69,.006)
                rod((cx,-.199,z),(cx,-.209,z),.007,bronze,8)
    group('Then_truot',(E,-.222,1.4))
    box(E-.15,-.222,1.4,.61,.033,.053,wood,.62,.005)
    for dx in [-.411,-.383]:
        box(E+dx,-.222,1.4,.025,.044,.065,'metal:674327',1,.005)
    rod((E-.383,-.228,1.399),(E-.383,-.313,1.399),.014,bronze,12)
    lathe((E-.383,-.304,1.399),[(.017,0),(.023,.01),(.009,.026)],'metal:a87438',14,-Y)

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
            return (j+.097*sin(4.8*x+j*5.5)+.064*cos(11*x+1.3*j)+.041*sin(37*x)+.042*sin(26*x+j)+.083*cos(1.62*x+j*.6))/courses
        def tuft(x):
            return .014*cos(6*x+2*j)+.007*sin(18*x)+.004*sin(42*x+j)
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
                uv.append((off+x*.613,.11+m*.418))
                ls.append(shade*tint*(.924+.11*sin(3*x+j*.739)+u(-.093,.083)-.275*exp(-((x+1.71)**2+(j-1.47)**2*.27))-.22*exp(-((x-2.781)**2+(j-4)**2*.156))))
            rows.append(row)
        surface(rows,reed,uv,ls,sign<0)
        for idx in [0,-1]:face([row[idx] for row in rows],dark)
        for i in range(118 if j else 252):
            x=u(-w+.012,w-.012);delta=u(.002,.010)
            bend=u(.033,.227 if not j else .142)
            drift=u(-.019,.019)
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
def roof():
    group('Mai_thao_roi')
    for sign in [-1,1]:slope(sign)
    slope(1,True)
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
        beam((x,-P,2.305),(x,.058,2.724),.123,.116,wood,.53,.01)
    for s in [-1,1]:
        for j in range(22):
            y=u(.23,D-.23);z=2.807+min(y,D-y)*.531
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
        box(x+i*(w/2-.079),y,F+(.315 if cur is groups.get('Ke_bep') else .155),.048,d-.092,.066,mat,.61,.005)
        if style:
            for j in [-1,1]:
                beam((x+i*(w/2-.079),y+j*(d/2-.081),top-.271),(x+i*(w/2-.291),y+j*(d/2-.081),top-.062),.05,.059,mat,.73)
    n=ceil(d/.17)
    for i in range(n):
        py=y+d*((i+.5)/n-.5)
        box(x,py,top-.024,w+u(-.009,.005),d/n-u(.002,.005),.048,mat,u(.66,.928),u(.002,.004))
        for sign in [-1,1]:
            px=x+sign*(w*.5-.085)
            rod((px,py,top-.009),(px,py,top+.001),.0065,iron,8)
            if i%2:
                a=V((x+sign*(w*.5-.009),py+.028,top+.0006))
                face([a,a-sign*X*u(.05,.163)+Y*.009,a+Y*.0025],aged,light=.4)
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
        center=V((x+i*.333,y+.674+i*.049,z+.091+.006*i))
        for sign in [-1,1]:
            rows=[]
            for j in range(11):
                v=j/5-1;row=[]
                for n in range(15):
                    a=n/7-1
                    h=(.096+.007*i)*max(0,(1-v*v)*(1-a*a))**.38
                    h*=1-(.373+.12*i)*exp(-6*((v-i*.16)**2+(a+i*.21)**2))+.047*cos(v*25+a*21)
                    q=center+V((a*(.302+.021*v*v),v*(.183+.017*a*a)+.025*a*i,h*sign+.016*sin(5*a+7*v)*(1-h*8)))
                    q.z=max(q.z,z+.006)
                    row.append(q)
                rows.append(row)
            surface(rows,'cloth',lights=.92,rev=sign<0)
            if sign==1:
                for a,b in [(1,2),(12,13)]:
                    band=[[row[a].lerp(row[b],t)+Z*.0014 for t in [0,.14,.34,.46,.9,1]] for row in rows]
                    surface(band,'1d4f62',lights=[k for _ in rows for k in (.5,.76,1,.8,.56,.84)])
                    tube([r[2]+Z*.0007 for r in band],.0018,'bc7741',5)
        tube(rows[0]+[r[-1]for r in rows[1:]]+rows[-1][-2::-1]+[r[0]for r in rows[-2::-1]],.006,'8d4d32',5)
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
    surface(rows,'khan',uv,1)
    for seam in (rows[0],rows[-1],[r[-1] for r in rows]):tube(seam,.006,indigo,6)
    edge=[r[-1] for r in rows]
    for j in range(51):
        a=edge[j//2].lerp(edge[j//2+1],(j%2)/2)
        tube([a,a+X*.003-Z*.01,a+Y*(.006*sin(2*j))-Z*(.024+.006*cos(4*j))],[.0027,.0021,.001],cream,4)
    group('Khan_treo')
    # Hooks and a folded working scarf on the side wall
    rod((-2.943,.418,1.913),(-2.943,1.347,1.913),.033,wood)
    for j in range(3):
        rod((-3.013,.54+.348*j,1.913),(-2.828,.54+.348*j,1.974),.017,aged)
    # A scarf folded across a rail and hanging on both sides.
    rod((-2.851,.548,1.959),(-2.851,1.247,1.959),.015,wood,11)
    cloth=[]
    for j in range(33):
        t=j/32
        row=[]
        for i in range(22):
            f=i/21
            x0=-2.851-.033*cos(pi*t)+.023*sin(9*pi*f+.1*j)*abs(2*t-1)**.62
            z0=1.979-abs(2*t-1)**1.16*(.541+.197*t+.026*cos(f*13))
            row.append(V((x0,.68+.432*f,z0)))
        cloth.append(row)
    surface(cloth,'khan')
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
    ring((bx,by-.262,F+.376),.028,.008,'metal:996533',14,Y)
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
    for r in [.243,.25,.11,.117]:
        ring((x,y,z+.009),r,.0017,'metal:c29457',48)
    ring((x,y,z+.028),.278,.0028,'metal:ad8b55',60)
    group('Am_tra')
    g='glaze:315953'
    h=z+.0092
    lathe((x,y,h),[(.062,0),(.069,.001),(.069,.009),(.082,.016),(.095,.031),(.103,.052),(.104,.075),(.098,.094),(.091,.105),(.074,.12),(.062,.126),(.066,.135),(.058,.136)],g,48)
    lathe((x,y,h+.136),[(.068,0),(.071,.004),(.071,.01),(.057,.014),(.042,.024),(.018,.028),(.012,.031),(.011,.039),(.019,.043),(.02,.052),(.013,.059),(.004,.061)],'glaze:40655c',36)
    for level,radius in [(.015,.081),(.024,.091),(.119,.076),(.133,.066),(.143,.071),(.185,.02)]:
        ring((x,y,h+level),radius,.0015,'metal:be9355',40)
    # A tapered spout with a rolled rim and recessed opening.
    path=[]
    for j in range(16):
        t=j/15
        path.append(V((x-.088-.087*t-.006*sin(t*tau),y,h+.046+.097*(t-.105*sin(t*tau)))))
    tube(path,[.032-.02*(1-(1-i/15)**2) for i in range(16)],g,16,1,False)
    tangent=(path[-1]-path[-2]).normalized()
    lathe(path[-1],[(.012,-.004),(.015,.001),(.015,.004),(.01,.006),(.008,.002),(.008,-.012)],g,20,tangent,cap=False)
    rod(path[-1]-.009*tangent,path[-1]-.008*tangent,.008,'1b241c',16)
    ring(path[-1]+tangent*.003,.014,.0014,'metal:bf9c62',20,tangent)
    path=[V((x+.073+.083*sin(pi*t/24),y,h+.074+.049*cos(pi*t/24))) for t in range(25)]
    tube(path,[.012+.005*abs(cos(pi*i/24))**5 for i in range(25)],g,12)
    for j in range(5,20):
        ring(path[j],.0124,.0028,'b4894e',12,path[j+1]-path[j-1])
    # Gilt plum sprays follow the curved surface.
    for a in [-1.56,1.58]:
        for j in range(3):
            ang=a-.312+j*.324;d=V((cos(ang),sin(ang),0));t=d.cross(Z)
            c=V((x,y,h+.061+.012*sin(j*2.1)))+d*.1046
            for i in range(5):
                e=t*cos(i*tau/5)+Z*sin(i*tau/5)
                side=e.cross(d)*.0038
                face([c+e*.001,c+e*.009-side,c+e*.014,c+e*.009+side],'cfaa63')
            rod(c,c+d*.0016,.003,'e6bf74',8)
    for i,a in enumerate([.69,1.414,2.327,3.946,5.116]):
        group('Chen_'+str(i+1))
        center=V((x+(.20+.01*sin(i))*cos(a),y+(.20+.01*sin(i))*sin(a),z+.0093))
        bowl(*center,.592)
        if i in (1,2,4):
            lathe(center,[(.036,.028),(.0386,.032),(.035,.0315)],'glass:9c4f19',32)
    group('Dia_oi')
    fx=x+.424;fy=y-.016
    lathe((fx,fy,z),[(.078,0),(.087,.007),(.113,.016),(.143,.035),(.149,.043),(.148,.048),(.143,.046),(.117,.027),(.086,.016),(.05,.014)],'glaze:dfc59f',40)
    ring((fx,fy,z+.045),.146,.0028,'glaze:245566',40)
    for i,a in enumerate([.26,2.344,4.465]):
        cx=fx+.065*cos(a);cy=fy+.065*sin(a)
        scale=[1,.938,.881][i]
        rows=[];colors=[]
        for j in range(13):
            t=pi*j/12;row=[]
            for k in range(21):
                theta=tau*k/20
                r=.056*(1+.091*cos(t)+.026*sin(6*theta+t)+.028*cos(3*theta))*sin(t)**.82
                row.append(V((cx+scale*(r*cos(theta)+.006*cos(t)),cy+scale*r*sin(theta),z+.018+scale*(.053-.052*cos(t)-.006*max(0,-cos(t))**9))))
                colors.append(u(.808,1.083)*(.783+.224*sin(t)))
            rows.append(row)
        surface(rows,['a1ac48','8d9b3f','bec456'][i],lights=colors)
        stem=rows[-1][0]
        rod(stem,stem+Z*.023+X*.005,.003,dark,7)
        v=V((cos(a),sin(a),0));w=v.cross(Z)
        if i!=2:
            surface([[stem+.018*Z+.071*t*v+sin(pi*t)*(.018*w*j+.019*Z) for j in [-1,0,1]] for t in [0,.24,.53,.76,1]],['496323','325323'][i])
            tube([stem+.018*Z+.071*t*v+sin(pi*t)*.019*Z for t in [0,.24,.53,.76,1]],.0009,'80904a',4)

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
                lathe((xx,y,z+.021+.668*scale),[(.116,0),(.112,.022),(.061,.031),(.021,.048),(.017,.062)],wood,20,light=.61)
        if i==1:
            for j in range(5):
                group('Bat_'+str(j+1))
                for k in range([3,2,4,2,3][j]):
                    bowl(x+(j-2)*.278+u(-.004,.004),y-.05+.015*sin(j*2),z+.021+k*.038,1.221)
        if i==2:
            for j in range(4):
                group('Hu_'+str(j+1))
                lathe((x-.563+j*.348,y,z+.022),[(.087,0),(.122,.042),(.117,.185),(.085,.21),(.075,.267),(.084,.304),(.069,.304)],pick(['glaze:596744','glaze:365c53','glaze:a77749']),16)
                rod((x-.563+j*.348,y,z+.326),(x-.563+j*.348,y,z+.353),.084,wood,20)
                for zz,rr in [(.101,.123),(.118,.122),(.264,.082)]:
                    ring((x-.563+j*.348,y,z+zz),rr,.0035,'glaze:c2a070',20)
    group('Ro_tre')
    basket(x-.235,y,1.87,.263,.184)
    for i in range(2):
        group('Lop_'+str(i+1))
        vessel(x+.287+i*.279,y,1.865,.454,'glaze:734128')
    group('Day_ot')
    for i in range(2):
        base=V((x+.804,.0+y-.263,1.767-.22*i))
        tube([base,base-Y*.068,base-Y*.113-Z*.229],.005,rope,5)
        for j in range(11):
            a=j*2.39
            o=base-Y*(.069+.004*j)-Z*(j*.019)
            tip=o+V((.062*cos(a),-.032+.027*sin(a),-.091))
            tube([o,o.lerp(tip,.34)+X*.023,o.lerp(tip,.78)+X*.009,tip],[.009,.017,.009,.001],pick(['972915','bc401f','952a1e','ad3311']),7)
            rod(o,o.lerp(tip,.18)+X*.012,.009,'524627',6)
def dishes(x,y,h,sz):
    lathe((x,y,h),[(sz*r,sz*z) for r,z in [(.11,0),(.175,.042),(.206,.091),(.212,.17),(.177,.214),(.171,.236),(.184,.251),(.187,.269),(.173,.271)]],'iron',36,light=.61)
    lathe((x,y,h+.269*sz),[(r*sz,l*sz) for r,l in [(.18,0),(.172,.018),(.088,.057),(.036,.061),(.026,.079),(.041,.097)]],'iron',32,light=.81)
    for k in range(6):
        r=.196+.004*k
        ring((x,y,h+.072+k*.009),r,.0025,pick(['2b211a','2d261f','352b21']),30)
    for s in [-1,1]:
        tube([(x+s*(.184+.071*sin(i*pi/8))*sz,y+.054*cos(i*pi/8)*sz,h+.195*sz) for i in range(9)],.015,iron,7)
def stove():
    group('Bep_cui')
    block(2.019,3.658,1.823,1.222)
    for i in range(6):
        for j in range(4):
            box(1.222+i*.30,3.234+j*.278,F+.042,.298,.273,.082,'grit',u(.48,.75),.008)
    for i in range(2):
        group('Lo_'+str(i+1))
        x=1.514+.909*i;y=3.797+.058*i
        # Clay horseshoe firebox with arched open mouth, flared rim and three pot rests.
        rows=[];uv=[];lights=[]
        for r,z,a,l in [(.35,0,.6,.65),(.344,.064,.58,.76),(.319,.259,.561,.9),(.296,.348,.41,.81),(.262,.397,.048,.57),(.229,.392,.043,.25),(.224,.336,.351,.219),(.232,.237,.535,.094),(.237,.029,.65,.13)]:
            row=[]
            for j in range(25):
                v=-pi/2+a+(tau-2*a)*j/24
                row.append(V((x+r*cos(v),y+r*sin(v),F+.08+z+u(-.006,.006))))
                uv.append((j/24,z));lights.append(l*(1-.59*exp(-((z-.37)/.071)**2))*(.853+u(-.19,.14)))
            rows.append(row)
        surface(rows,'earth',uv,lights)
        for side in [0,-1]:face([r[side] for r in rows],'663825')
        for j in range(3):
            a=j*tau/3+pi/2
            lathe((x+.216*cos(a),y+.216*sin(a),.639),[(.074,0),(.057,.071),(.042,.089)],'grit',9,light=.21)
        rod((x,y,.29),(x,y,.313),.238,'grit',16,.146)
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
            p=V((x+(j-1)*.108,3.127+u(.004,.175),F+.083+r))
            q=V((x+(j-1)*.099,y+.07,.348+r))
            logwood(p,p.lerp(q,.526),r)
            tube([p.lerp(q,.512),p.lerp(q,.824),q],[r,r*.936,r*.729], 'iron',12,.281)
            if i==0:
                for n in range(4):
                    o=p.lerp(q,u(.56,.83))+Z*r*.89
                    face([o-X*.007,o+X*.004,o+Y*.054+Z*.004],'ember:ad230a')
        for j in range(76):
            a=x+u(-.29,.29);b=y-u(.184,.652)
            r=u(.004,.028)
            lathe((a,b,.287),[(r,0),(.7*r,u(.004,.016))],pick([ash,iron,'362d24','948d7c','aea28d','574230']),5)
        if i==0:
            group('Noi_dat')
            dishes(x,y,.686,1.046)
        else:
            group('Chao')
            lathe((x,y,.684),[(.142,0),(.217,.063),(.279,.158),(.313,.226),(.308,.239),(.29,.225),(.235,.141),(.176,.084),(.115,.025)],'iron',36,light=.52)
            ring((x,y,.913),.311,.005,'metal:625447',40)
            rod((x+.268,y,.883),(x+.462,y,.974),.019,iron,12)
            tube([(x+.348,y,.923),(x+.42,y,.954),(x+.487,y,.985)],[.031,.029,.024],wood,12,.52)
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
            lathe(c,[(r*.72,.067),(r*.789,.058),(r*.956,.012),(r,.004),(r-.002,-.004),(r*.911,.002),(r*.67,.054),(r*.49,.058)],'iron',32,Y,.74)
            ring(c,r-.001,.003,'metal:74634a',32,Y)
            beam((x,y+.014,c.z+r-.011),(x,y+.014,1.909),.032,.022,metal,1,.005)
            tube([(x,y+.014,1.738),(x,y+.014,1.776),(x,y+.014,1.89)],[.021,.017,.022],wood,12,.46)
            for h in [1.752,1.876]:
                rod((x,y+.014,h),(x,y-.009,h),.0055,'metal:c09458',9)
        else:
            h=[1.41,0,1.547,1.483,0][j]
            c=V((x,y+.014,h))
            tube([c+Z*.068,c+Z*.123,V((x,y+.014,1.865)),V((x,y+.014,1.91))],[.019,.015,.012,.017],wood,12,.64)
            rows=[]
            for i in range(15):
                a=-pi/2+i*pi/14;row=[]
                for k in range(25):
                    t=tau*k/24
                    row.append(c+V((.069*cos(a)*cos(t),.029*cos(a)*sin(t)+.005,.098*sin(a))))
                rows.append(row)
            surface(rows,wood,lights=.684)
            for q in [.081,.092,1.862-h]:
                ring(c+Z*q,.018,.003,rope,12)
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
    lathe((2.632,2.628,F+.552),[(.157,0),(.166,.012),(.167,.053),(.158,.06)],'rings',30,light=.791)
    for j in range(19):
        x=2.632+u(-.083,.083);y=2.628+u(-.061,.06)
        v=V((x,y,F+.6125))
        face([v-Y*.043,v+Y*.052+X*u(-.04,.04),v+X*.002-Y*.028],dark)
    group('Dao_bep')
    # Full tang, ground bevel and sharpened edge.
    x0=2.562;y0=2.621;z0=F+.623
    top=[V((x0+a,y0+b,z0)) for a,b in [(0,.023),(.155,.022),(.186,.009),(.182,-.027),(.16,-.035),(.012,-.036),(0,-.016)]]
    bottom=[p-Z*.005 for p in top]
    face(top[::-1],'iron',light=1.95);face(bottom,'iron',light=1.47)
    for k in range(len(top)):
        face([top[k-1],top[k],bottom[k],bottom[k-1]],'metal:aaac9e')
    face([top[3],top[4],top[5],V((x0+.012,y0-.045,z0-.003)),V((x0+.161,y0-.044,z0-.003)),bottom[3]],'metal:bdc7c6')
    rod((2.555,2.628,F+.625),(2.582,2.628,F+.625),.013,'metal:87745b',16)
    tube([(2.582,2.628,F+.625),(2.471,2.628,F+.625),(2.437,2.628,F+.625)],[.011,.013,.015],wood,10,.45)
    for i in range(2):
        rod((2.453+i*.066,2.628,F+.633),(2.453+i*.066,2.628,F+.64),.004,'metal:d3bc8d',8)
    group('Gia_vi')
    for i in range(3):
        x=2.481+i*.173
        lathe((x,2.883,F+.552),[(.053,0),(.073,.028),(.062,.124),(.051,.137)],['glaze:534c2a','glaze:9c7036','glaze:446249'][i],18)
        rod((x,2.883,F+.689),(x,2.883,F+.713),.062,wood,16,.72)
def basket(x,y,z,r,h):
    lathe((x,y,z),[(r*.588,0),(r*.831,h*.248),(r*.947,h*.626),(r,h*.99),(r*.933,h),(r*.859,h*.555),(r*.756,h*.248),(r*.526,.023)],weave,26,light=.851)
    for f,k in [(.032,.637),(.786,.985),(.961,1)]:
        ring((x,y,z+h*f),r*k,.011,aged,36)
    for i in range(13):
        a=i*tau/13;v=V((cos(a),sin(a),0));o=V((x,y,z))
        tube([o+v*r*.635+.019*Z,o+v*r*.846+h*.268*Z,o+v*r*.973+h*.672*Z,o+v*r+h*Z],.005,rope,5)
def inside():
    bed();rack();brew();stove()

def hat(center,axis):
    # Conical leaf hat with brass-coloured bamboo ribs and two cloth ties.
    p=V(center);a,b,d=basis(axis)
    for k in range(38):
        row=[];uv=[]
        for t in [0,.47,.86,1]:
            edge=[]
            for j in range(4):
                v0=tau*(k+j/3)/38
                edge.append(p+d*(t*.21+.004)+(.286-.277*t)*(a*cos(v0)+b*sin(v0)))
                uv.append((k*.13+j/24,t))
            row.append(edge)
        surface(row,'palm',uv,.877+.088*sin(k*5))
    ring(p+d*.004,.285,.0056,'907044',64,d)
    lathe(p,[(.009,.208),(.012,.215),(.004,.221)],rope,19,d)
    for j in range(8):
        f=j/8
        ring(p+(.005+.21*f)*d,.286-.277*f,.003 if j==0 else .0014,'ad824d',50,d,.759)
    for k in range(14):
        v=cos(k*tau/14)*a+sin(k*tau/14)*b
        rod(p+.281*v,p+d*.211,.0026,rope,5)
    strap=[]
    for j in range(28):
        t=j/27
        strap.append(p+a*((t-.5)*.402)+d*.048-Z*.421*(sin(t*pi)**.64)+Y*.036*sin(tau*t))
    surface([[o+(a+.37*Y*sin(k*.716))*s*.016 for s in [-1,1]] for k,o in enumerate(strap)],'843629')
    for i in [0,-1]:tube([strap[i],strap[i]-d*.052],.009,'703028',7)
def lantern(x,y,z):
    # Hurricane lamp with a separate chimney and visible flame.
    c=V((x,y,z))
    metal='metal:384941';edge='metal:886737'
    lathe(c,[(.078,0),(.092,.006),(.092,.018),(.083,.02),(.089,.039),(.081,.081),(.053,.096),(.044,.116)],metal,32)
    for h,r in [(.018,.09),(.091,.064),(.108,.046),(.294,.074),(.339,.043)]:
        ring(c+Z*h,r,.003,edge,27)
    lathe(c+Z*.101,[(.042,0),(.038,.015),(.018,.02),(.016,.032)],'metal:895834',24)
    tube([c+Z*.126,c+Z*.161,c+Z*.203+X*.005,c+Z*.227-X*.007],[.008,.023,.011,.001],'flame:f2a343',15)
    lathe(c,[(.053,.099),(.072,.13),(.076,.154),(.068,.184),(.044,.245),(.043,.287)],'chimney:ffda9c',32,cap=False)
    lathe(c,[(.052,.281),(.079,.286),(.082,.298),(.074,.306),(.052,.32),(.041,.339),(.038,.37),(.05,.375),(.05,.387),(.014,.396)],metal,30)
    for j in range(14):
        a=j*tau/14;v=V((cos(a),sin(a),0))
        rod(c+v*.038+Z*.357,c+v*.042+Z*.357,.006,'261d13',8)
    for s in [-1,1]:
        tube([(x+s*.074,y,z+.036),(x+s*.11,y,z+.064),(x+s*.111,y,z+.28),(x+s*.088,y,z+.323),(x+s*.04,y,z+.342)],.012,metal,10)
        tube([(x-.072,y,z+.114),(x,y+s*.084,z+.166),(x+.083,y,z+.287)],.003,'metal:71573b',6)
        tube([(x+.072,y,z+.114),(x,y+s*.084,z+.166),(x-.083,y,z+.287)],.003,'metal:71573b',6)
    tube([c+V((.109*cos(j*pi/22),0,.283+.211*sin(j*pi/22)))for j in range(23)],.005,'metal:584835',7)
    tube([(x,y,2.261),(x,y,2.21),(x,y-.014,z+.493),(x,y,z+.484),(x,y+.019,z+.487),(x,y+.022,z+.511)],.006,iron,8)
    rod(c-Y*.077+Z*.068,c-Y*.105+Z*.068,.011,edge,10)
    lathe(c-Y*.107+Z*.068,[(.015,0),(.017,.008),(.012,.011)],edge,16,-Y)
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
def logwood(p,q,r):
    p,q=V(p),V(q)
    a,b,d=basis(q-p);tube([p,q],r,wood,12,u(.415,.856))
    for j in range(3):
        t=u(0,tau)
        v=a*cos(t)+b*sin(t);e=v.cross(d)
        face([p-.001*d+r*.12*v,p-.001*d+r*.965*v,p-.001*d+r*.965*v+.006*e],dark,light=.41)
        if j==0:
            face([p+r*v,p.lerp(q,.69)+r*v,p+r*v+.006*e],'3c2416')
def yard():
    group('Sap_tre')
    bench(-1.937,-.828,1.727,.816,.487,True)
    sheet((-2.652,-1.177,.694),X*1.385,Y*.695,8,5,'rattan',.64,.894)
    group('Thung_bi')
    basket(-2.255,-.774,.707,.274,.168)
    for j in range(3):
        a=j*tau/3
        pumpkin((-2.255+.106*cos(a),-.774+.109*sin(a),.8),.088,['a7631c','bd902d','798336'][j])
    # A sun hat hanging on the outermost post.
    group('Non_la')
    hat((-3.038,-1.793,1.619),(-.153,-1,.21))
    tube([(-3.04,-1.656,1.929),(-3.04,-1.807,1.925),(-3.04,-1.829,1.958)],.011,iron,8)
    tube([(-3.129,-1.757,1.872),(-3.036,-1.813,1.944),(-2.952,-1.801,1.88)],.008,rope,6)
    group('Den_dau')
    lantern(2.192,-1.604,1.699)
    group('Lu_nuoc')
    vessel(2.283,-.715,F,1.376,'glaze:894525')
    # A wet ring and two concentric waves catch light inside the neck.
    for ri in [.075,.128,.143]:
        ring((2.283,-.715,F+.577*1.376+.003),ri,.0013,'glass:5b836c',38)
    group('Chum_nho')
    vessel(2.817,-1.147,F,.812,'glaze:48614b')
    lathe((2.817,-1.147,F+.668*.812),[(.147,0),(.148,.014),(.13,.027),(.041,.049),(.021,.071),(.029,.087),(.024,.095)],'glaze:4b644d',30)
    block(2.283,-.715,.793,.793);block(2.817,-1.147,.46,.46)
    group('Gao_dua')
    # Rest the straight bamboo shaft on both lips. Bowl faces up, clear of the ceramic.
    h=F+.668*1.376+.01704
    p=V((1.868,-.715,h))
    lathe(p,[(.023,-.069),(.049,-.066),(.088,-.028),(.11,.021),(.11,.029),(.101,.029),(.098,.009),(.076,-.026),(.039,-.054),(.023,-.055)],'552f1c',32)
    rod(p+X*.102,p+X*.88,.017,'c99e5e',16)
    bind(p+X*.116,X,.017,3)
    ring(p+X*.853,.018,.003,dark,14,X)
    for i in range(18):
        v=V((cos(tau*i/18),sin(tau*i/18),0))
        face([p+v*.05-Z*.066,p+v*.111+Z*.024,p+v*.111+Z*.024+.003*v.cross(Z)],'402412')
    group('Choi')
    rod((1.387,-.355,.481),(1.555,-.173,1.43),.015,teak)
    for i in range(55):
        p=V((1.351+u(-.129,.131),-.371+u(-.08,.08),F))
        tube([p,p.lerp(V((1.388,-.361,.597)),.57),V((1.406,-.346,.624))],[.008,.007,.004],pick(['a58042','b59a63','886634']),4,cap=False)
    bind((1.384,-.356,.496),(.07,.09,1),.044,6)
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
    for x,y,name in [(-2.675,-1.599,'Chau_trai'),(2.302,-1.677,'Chau_phai')]:
        group(name)
        lathe((x,y,F),[(.107,0),(.128,.047),(.164,.24),(.185,.258),(.181,.309),(.154,.307),(.148,.275)],'glaze:894021',16)
        rod((x,y,F+.271),(x,y,F+.282),.149,dark,16)
        block(x,y,.31,.31)
        for _ in range(36):
            p=V((x+u(-.084,.084),y+u(-.08,.08),F+.275))
            a=u(0,tau);v=V((cos(a),sin(a),0));s=v.cross(Z)*u(.007,.023)
            tip=p+v*u(.117,.226)+Z*u(.063,.317)
            mid=p.lerp(tip,.41)+Z*u(.155,.362)
            col=pick(['42572b','557338','787b2b','8b9a39'])
            surface([[p.lerp(tip,t)+Z*(4*t*(1-t)*(mid.z-.5*(tip.z+p.z)))+s*w*(1.02-t) for w in [-1,1]]for t in (0,.24,.49,.71,.94)],col)

        # Narrow leaves and asymmetrical clusters of yellow star flowers.
        for i in range(8):
            a=i*2.391
            p=V((x+.06*cos(a),y+.06*sin(a),F+.28))
            q=p+V((.094*cos(a),.085*sin(a),u(.268,.489)))
            tube([p,p.lerp(q,.58)-X*.016,q],[.005,.004,.002],'45612c',5)
            for j in range(6):
                ang=j*2.39
                v=V((cos(ang),sin(ang),0));w=v.cross(Z);c=q+v*.033
                end=c+Z*u(.038,.055)
                rod(q,end,.0015,'53632c',4)
                for k in range(5):
                    t=k*tau/5
                    b=V((cos(t),sin(t),.51))
                    side=b.cross(Z)*.009
                    face([end,end+b*.012+side,end+b*.023,end+b*.012-side],
                         pick(['ffbd22','ffe29a','e99710','ffc134']) if x>0 else pick(['edaf35','f9df92','ffca53']))
                rod(end,end+Z*.011,.005,'a55a17',5)
    veranda()

def veranda():
    # A rattan creel with a narrow funnel and shoulder strap under the eaves.
    group('Gio_ca')
    c=V((-1.324,-1.547,F))
    block(c.x,c.y,.413,.413)
    lathe(c,[(.112,0),(.137,.029),(.171,.116),(.18,.236),(.15,.299),(.093,.355),(.081,.402),(.094,.42),(.083,.433),(.069,.414),(.064,.362),(.041,.328)],weave,36,light=.88,cap=False)
    for h,r in [(.026,.137),(.229,.18),(.299,.15),(.367,.092),(.422,.092)]:
        ring(c+Z*h,r,.008,'72512c',32)
    for j in range(17):
        v=V((cos(j*tau/17),sin(j*tau/17),0))
        tube([c+v*r+Z*h for h,r in [(.008,.114),(.026,.14),(.116,.174),(.238,.182),(.299,.154),(.353,.094),(.42,.087)]],.004,'88603b',5)
    lathe(c,[(.114,.004),(.113,.009)],'522f19',24)
    tube([c+X*(.161*cos(t*pi/22))-Y*(.109+.102*sin(t*pi/22))+Z*(.23-.192*sin(t*pi/22)) for t in range(23)],.008,'735937',6)
    # Shallow winnowing basket resting against the rear wall on the plinth.
    group('Nia_tre')
    d=V((0,1,.307)).normalized()
    p=V((-.619,4.621,.4145))
    lathe(p,[(.353,.002),(.407,.014),(.442,.05),(.437,.072),(.426,.068),(.39,.032),(.36,.016),(.013,.014)],'reedmat',52,d,.92)
    for h,r in [(.053,.443),(.067,.437),(.027,.387)]:
        ring(p+d*h,r,.009,'825c34',56,d)
    a,b,_=basis(d)
    for j in range(36):
        v=a*cos(tau*j/36)+b*sin(tau*j/36)
        ring(p+v*.437+d*.06,.014,.0027,rope,10,v.cross(d))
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
        surface(strap,'693726')
        for row in [strap[0],strap[-1]]:
            for q in row:
                rod(q-w*.003,q+w*.003,.004,'metal:a77d3f',8)
        for i in [0,1]:tube([q[i] for q in strap],.0017,'ca9250',4)
    # Bundled shallots tied to a peg out of the way of the left door.
    group('Hanh_tim')
    p=V((-.91,-1.822,1.795))
    rod(p-Y*.062,p+Y*.192,.011,wood,9,.43)
    tube([p-X*.054-Z*.142,p-Y*.038+Z*.011,p+X*.023-Z*.124,p-Z*.635],.007,rope,5)
    for i in range(17):
        a=i*2.399;c=p-Z*(.173+i*.03)+V((.05*cos(a),.05*sin(a),0))
        tip=p+Z*(-.076-i*.029)
        tube([c+Z*.022,c.lerp(tip,.7)+.013*X,tip],[.012,.007,.004],pick(['b59158','94754c','cca970']),6)
        lathe(c,[(.007,-.033),(.028,-.022),(.033,.001),(.029,.022),(.011,.038),(.006,.046)],pick(['8c3942','9b4a4a','b2585a','853b35']),13)
        for j in range(3):
            o=c-Z*.03
            face([o,o+X*.004,o-Z*.017+V((u(-.011,.011),u(-.011,.011),0))],'cca986')
    bind(p-Z*.11,Z,.025,5)
