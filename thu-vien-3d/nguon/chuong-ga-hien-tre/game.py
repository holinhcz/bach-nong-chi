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
        if detail.random()<.84:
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
    n=8 if r>.032 else 5
    length=(q-p).length; v=(q-p).normalized()
    post=p.z==0 and q.z>1
    tread=in_group('Thang_ga') and abs(v.x)>.9
    slat=in_group('Vach_nan') and v.z>.99 and r<.02
    if post:
        ts=[0,.043,.125,.23,1]
    elif tread:
        ts=[0,.22,.5,.78,1]
    elif slat:
        ts=[0,.5,1]
    else:ts=[0,1]
    bow=X*detail.uniform(-.005,.005) if slat else V((0,0,0))
    path=[p.lerp(q,t)+bow*sin(t*pi) for t in ts]
    radii=[r*(1-.09*t)*(.88 if tread and t==.5 else 1) for t in ts]
    pts,tris,ns,colors,tex=cur['split']
    start=len(pts)
    full_tube(path,radii,col,n,detail.uniform(.85,1.075),cap=r>.032)
    # Damp, mottled lower post and sun-bleached, worn ladder centres.
    for j,t in enumerate(ts):
        for i in range(n+1):
            k=start+j*(n+1)+i
            if post and j<3:
                stain=[(.21,.28,.16),(.35,.47,.27),(.69,.76,.54)][j]
                shade=detail.uniform(.67,1.2)
                colors[k]=tuple(c*m*shade for c,m in zip(colors[k],stain))
            if tread:
                colors[k]=tuple(c*[.66,.92,1.37,.92,.66][j] for c in colors[k])
    if r<=.032:
        end=start+(len(ts)-1)*(n+1)
        for i in range(1,n-1):
            tris.extend([(start,start+i+1,start+i),(end,end+i,end+i+1)])
    # Match the dimension and colour changes in the texture with raised ridges.
    if r>.032:
        for node in np.arange(.125/.72,length,.25/.72):
            a=p+float(node)*v
            full_lathe(a,[(r*.94,-.011),(r*1.055,0),(r*.98,.009)],'99825c',8,v,cap=False)
    # Retain V3 random stream for placement of all following pieces.
    s=u(.082,.237)
    while s<length-.015:
        u(0,1)
        s+=u(.22,.34)

def ring(p,r,t,c,n=16,ax=Z,light=1):
    if r<.02:return
    full_lathe(p,[(r+t,-t),(r+t,t)],c,9 if r>.15 else 6,ax,light,False)

def bind(p,axis,r,num=4,tail=-.039):
    if r>=.025 and not in_group('Mai_thao_roi'):
        a,b,d=basis(axis)
        def loop(t,h,extra=0):
            return V(p)+float(r+.005+extra)*(a*cos(t)+b*sin(t))+float(h)*d
        full_tube([loop(t,.011*t/tau) for t in np.linspace(0,tau*num,num*8+1)],.0057,rope,4,.84)
        full_tube([loop(t,num*.011*(1-t/tau),.009) for t in np.linspace(0,tau,11)],.005,'956b40',4)
        full_tube([loop(-.62,.012,.004),loop(-.31,.023,.016),loop(.09,.018,.011),loop(.36,tail,.008)],.005,'a68153',4)
        return
    full_lathe(p,[(r+.008,0),(r+.008,num*.011)],'b58650',6,axis,.85,False)
    if r>=.018:
        a,b,axis=basis(axis)
        pts=[V(p)+(a*cos(t)+b*sin(t))*(r+.011)+axis*((1-t/tau)*num*.011) for t in np.linspace(0,tau,9)]
        full_surface([[q-axis*.004,q+axis*.004] for q in pts],'7a502b')
    for _ in range(3):u(0,1)

def beam(start,end,w,h,c=wood,l=1,bevel=0,across=None):
    full_beam(start,end,w,h,c,l,0,across)

def lathe(o,prof,c,n=20,axis=Z,light=1,cap=True):
    if in_group('Trung_ga'):
        o=V(o)-Z*detail.uniform(.002,.007)
        prof=prof[::2]+[prof[-1]];n=10
    if in_group('Bat_sanh'):n=min(n,24)
    full_lathe(o,prof,c,min(n,24),axis,light,cap)

def basket(x,y,z,r,h):
    lathe((x,y,z),[(r*.58,0),(r*.92,h*.57),(r,h),(r*.9,h),(r*.76,h*.4)],weave,20,light=.85)
    for level in (.78,.97):ring((x,y,z+h*level),r*level**.1,.009,aged)
    for i in range(13):
        a=radial(tau*i/13);p=V((x,y,z))
        full_tube([p+a*r*.64,p+a*r*.94+Z*.058,p+a*r*1.01+Z*h],.004,rope,4)

def surface(rows,c,uv=None,lights=1,rev=False):
    if in_group('Mai_thao_roi') and len(rows[0])==153:
        # Keep all 19 overlapping courses. Resample the same bent profile, UV and shading.
        cols=list(range(0,153,2))
        indices=[i*153+j for i in (0,1,2,3) for j in cols]
        rows=[[rows[i][j] for j in cols] for i in (0,1,2,3)]
        uv=[uv[k] for k in indices];lights=[lights[k] for k in indices]
    if in_group('O_rom') and len(rows)==3 and len(rows[0])==2:
        rows[1]=[p+Z*detail.uniform(-.003,.005) for p in rows[1]]
    full_surface(rows,c,uv,lights,rev)

def emit(pts,tri,c,uv=None,norm=None,lights=1):
    if in_group('Mai_thao_roi') and len(pts)==8 and isinstance(lights,list) and uv is None:
        # One tapered triangle per preserved loose blade. Favor the silhouette.
        if min(p.z for p in pts)<2.99:
            pts[6]=pts[6]-Z*detail.uniform(0,.057)
            pts[7]=pts[7]-Z*detail.uniform(0,.057)
            return full_emit(pts,tri,c,uv,norm,lights)
        if detail.random()>.85:return
        ids=[2,3,6]
        pts[2],pts[3]=pts[2]*1.32-pts[3]*.32,pts[3]*1.32-pts[2]*.32
        full_emit([pts[k] for k in ids],[(0,1,2) if tri[0][0]==0 else (2,1,0)],c,
                  norm=[norm[k] for k in ids],lights=[lights[k] for k in ids])
        return
    full_emit(pts,tri,c,uv,norm,lights)

def details():
    # Latch plate and wooden rotating toggle. Axis is perpendicular to the door.
    group('Khoa_cua')
    box(.352,-1.075,.817,.126,.101,.103,'wood:caab81',.96,.004)
    full_tube([(.334,-1.115,.817),(.334,-1.159,.817)],.031,'805634',10)
    full_tube([(.334,-1.12,.817),(.334,-1.209,.817)],.012,'584932',9)
    full_tube([(.334,-1.20,.817),(.334,-1.21,.817)],.018,'806447',9)
    for z in [.555,1.002]:
        bind((.247,-1,z),Z,.026,3)
    group('Chot',(.334,-1.179,.817))
    box(.256,-1.179,.817,.241,.032,.042,'wood:e8c693',1.15,.005)
    for x in [.152,.163]:ring((x,-1.179,.817),.026,.004,'946331',12,X)
    group('Vet_mon')
    # A broken trail of chaff by the entrance, below the nests and beside the bowl.
    for i in range(355):
        if i<120:
            p=V((detail.uniform(-.34,.34),detail.uniform(-.96,-.28),.463))
        elif i<256:
            p=V((detail.uniform(.68,1.48),detail.uniform(-.67,.89),.463))
        else:
            p=V((.657,-1.445,.001))+radial(detail.random()*tau)*detail.uniform(.14,.33)
        a=radial(detail.random()*tau); b=Z.cross(a)*detail.uniform(.001,.003)
        p.x=round(p.x/.051)*.051+detail.uniform(-.016,.016) if i<256 else p.x
        surface([[p-b,p+b],[p+a*.016+Z*.003-b,p+a*.016+Z*.003+b],
                 [p+a*.04-b,p+a*.04+b]],detail.choice(['bd9554','997945','d9ae68','876235']))
    # Irregular wattle ties on the step rails and the door corners.
    group('Cua_phen',anchors['Cua_phen'])
    for x in [-.224,.224]:
        for z in [.554,1.002]:
            for sign in [-1,1]:
                full_tube([(x-.022,-1.141,z-.02*sign),(x,-1.147,z),(x+.022,-1.141,z+.02*sign)],.0035,rope,4)
    group('Vet_mon')
    for x in [-.146,.146]:
        for i in range(9):
            p=V((x,-2.13,.023))+V((0,1.134,.417))*(.035+.111*i)
            full_tube([p+V((-.016,-.018,.031)),p+Z*.047,p+V((.016,.018,.034))],.003,rope,4)
    # Vary the fired-clay surface at the waterline and leave a darker foot.
    pts,_,_,colors,_=groups['Bat_sanh']['wood']
    for i,p in enumerate(pts):
        f=.58+.42*min(1,p.z/.07)+.09*sin(52*p.x+23*p.y)+detail.uniform(-.075,.075)
        colors[i]=tuple(c*f for c in colors[i])

level=int(os.environ.get('COOP_LOD',0))
if level not in (0,1,2):raise ValueError('COOP_LOD must be 0, 1 or 2')
if level:
    profile=here/'lod.py'
    exec(compile(profile.read_text(),str(profile),'exec'))
frame();bedding();feed();house_roof();details()
if level:finish_lod()
# Batch rigid pieces by material. Preserve hinge and removable roof as separate nodes.
group('Khung_chuong')
for name in list(groups):
    if name in ('Khung_chuong','Cua_phen','Mai_la','Chot'):continue
    for m,(pts,tri,ns,cs,uv) in groups.pop(name).items():
        vs,faces,norms,colors,tex=cur[m]
        offset=len(vs)
        faces.extend((a+offset,b+offset,c+offset) for a,b,c in tri)
        vs.extend(pts);norms.extend(ns);colors.extend(cs);tex.extend(uv)
for name,obj in groups.items():
    print(name,[(k,len(v[0]),len(v[1])) for k,v in obj.items()])
export()
size=(out/(slug+'.glb')).stat().st_size
if size>=3_000_000:
    raise ValueError(f'Game GLB exceeds the 3 MB budget ({size:,} bytes)')
