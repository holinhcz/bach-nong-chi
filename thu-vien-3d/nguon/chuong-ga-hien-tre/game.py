"""Low-poly profile. Run in Blender with the small texture directory from maps.py."""
from pathlib import Path
here=Path(__file__).parent
exec(compile((here/'build.py').read_text(),str(here/'build.py'),'exec'))
slug+='-game'
out=here.parents[2]/'chuong-ga-hien-tre-360'
out.mkdir(exist_ok=True)
full_tube,full_lathe,full_surface,full_emit,full_beam=tube,lathe,surface,emit,beam
from random import Random
detail=Random(75) # independent stream preserves V3's scattering and roof profile

def in_group(name):
    return cur is groups.get(name)

def tube(path,r,c,n=8,light=1,cap=True):
    radius=r if isinstance(r,(float,int)) else r[0]
    if radius<.005 and in_group('Bat_sanh'):
        u(0,1)
        if detail.random()<.36:
            q=V(path[0]);d=V(path[-1])-q;w=Z.cross(d)*.35
            face([q-w,q+w,q+d*1.5],c)
        return
    if len(path)>4:
        count=9 if len(path)>30 else (5 if len(path)>10 else 4)
        path=[path[round(t*(len(path)-1)/(count-1))] for t in range(count)]
    full_tube(path,r,c,6 if radius>.06 else 4,light,cap and radius>.095)

def cane(p,q,r=.023):
    p,q=V(p),V(q)
    col=pick(['split:c9d6e7','split:bcc8c7','split:bfcbc1','split:d6e1e8'])
    n=6 if r>.032 else 4
    full_tube([p,q],[r,.91*r],col,n,.975,cap=r>.032)
    if n==4:
        # Close cut ends without extra UV seams.
        pts,tris,*_=cur['split']
        j=len(pts)-10
        tris.extend([(j,j+2,j+1),(j,j+3,j+2),(j+5,j+6,j+7),(j+5,j+7,j+8)])
    # Keep joints on large canes. Keep narrow slats inexpensive.
    length=(q-p).length; v=(q-p).normalized()
    s=u(.082,.237)
    while s<length-.015:
        if r>.032:
            a=p+s*v
            full_lathe(a,[(r*1.035,-.008),(r*1.035,.008)],'95805a',6,v,cap=False)
        u(0,1)
        s+=u(.22,.34)

def ring(p,r,t,c,n=16,ax=Z,light=1):
    if r<.02:return
    full_lathe(p,[(r+t,-t),(r+t,t)],c,9 if r>.15 else 6,ax,light,False)

def bind(p,axis,r,num=4,tail=-.039):
    full_lathe(p,[(r+.008,0),(r+.008,num*.011)],'b58650',6,axis,.85,False)
    if r>=.018:
        a,b,axis=basis(axis)
        pts=[V(p)+(a*cos(t)+b*sin(t))*(r+.011)+axis*((1-t/tau)*num*.011) for t in np.linspace(0,tau,9)]
        full_surface([[q-axis*.004,q+axis*.004] for q in pts],'7a502b')
    for _ in range(3):u(0,1)

def beam(start,end,w,h,c=wood,l=1,bevel=0,across=None):
    full_beam(start,end,w,h,c,l,0,across)

def lathe(o,prof,c,n=20,axis=Z,light=1,cap=True):
    if in_group('Trung_ga'):prof=prof[::3]+[prof[-1]];n=7
    full_lathe(o,prof,c,min(n,15),axis,light,cap)

def basket(x,y,z,r,h):
    lathe((x,y,z),[(r*.58,0),(r*.92,h*.57),(r,h),(r*.9,h),(r*.76,h*.4)],weave,15,light=.85)
    for level in (.78,.97):ring((x,y,z+h*level),r*level**.1,.009,aged)
    for _ in range(13):u(0,1)

def surface(rows,c,uv=None,lights=1,rev=False):
    if in_group('Mai_thao_roi') and len(rows[0])==153:
        # Keep all 19 overlapping courses. Resample the same bent profile, UV and shading.
        cols=list(range(0,152,3))+[152]
        indices=[i*153+j for i in (0,1,2,3) for j in cols]
        rows=[[rows[i][j] for j in cols] for i in (0,1,2,3)]
        uv=[uv[k] for k in indices];lights=[lights[k] for k in indices]
    if in_group('O_rom') and len(rows)==3 and len(rows[0])==2:
        if detail.random()>.625:return
        rows=rows[::2]
    full_surface(rows,c,uv,lights,rev)

def emit(pts,tri,c,uv=None,norm=None,lights=1):
    if in_group('Mai_thao_roi') and len(pts)==8 and isinstance(lights,list) and uv is None:
        # One tapered triangle per preserved loose blade. Favor the silhouette.
        if detail.random()>(.98 if min(p.z for p in pts)<2.99 else .52):return
        ids=[2,3,6]
        pts[2],pts[3]=pts[2]*1.32-pts[3]*.32,pts[3]*1.32-pts[2]*.32
        full_emit([pts[k] for k in ids],[(0,1,2) if tri[0][0]==0 else (2,1,0)],c,
                  norm=[norm[k] for k in ids],lights=[lights[k] for k in ids])
        return
    full_emit(pts,tri,c,uv,norm,lights)

frame();bedding();feed();house_roof()
# Batch rigid pieces by material. Preserve hinge and removable roof as separate nodes.
group('Khung_chuong')
for name in list(groups):
    if name in ('Khung_chuong','Cua_phen','Mai_la'):continue
    for m,(pts,tri,ns,cs,uv) in groups.pop(name).items():
        vs,faces,norms,colors,tex=cur[m]
        offset=len(vs)
        faces.extend((a+offset,b+offset,c+offset) for a,b,c in tri)
        vs.extend(pts);norms.extend(ns);colors.extend(cs);tex.extend(uv)
for name,obj in groups.items():
    print(name,[(k,len(v[0]),len(v[1])) for k,v in obj.items()])
export()
size=(out/(slug+'.glb')).stat().st_size
if size>=1_500_000:
    raise ValueError(f'Game GLB exceeds the 1.5 MB budget ({size:,} bytes)')
