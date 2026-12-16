"""Original bamboo groves. Metres, z up. python3 bamboo.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
assert var in range(5) and lod in range(3)
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['tre-lang','tre-gai','tre-rung','tre-ven-song','tre-gia-kho']
stem=ids[var];dry=var==4
groups=defaultdict(list)
uvs=defaultdict(list)
rng=random.Random(63)
R=rng.uniform;pick=rng.choice;seed=rng.seed
def rgb(x):return np.array([x>>16,(x>>8)&255,x&255],float)
def pt(x,y,z):return np.array([x,y,z],float)
def unit(a):return a/max(np.linalg.norm(a),1e-10)
def norm(a):return a/np.maximum(1e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def vec(t):return pt(cos(t),sin(t),0)
Z=pt(0,0,1);X=pt(1,0,0);Y=pt(0,1,0)
def emit(name,V,F,C,N=None,UV=None):
 V=np.array(V).reshape(-1,3);F=np.array(F,int).reshape(-1,3)
 if (name in ('Shoots','Culms') and lod==0) or name=='Leaves':
  if UV is None:UV=V[:,[0,2]]*.68
  uvs[name].append(np.asarray(UV).reshape(len(V),2))
 if N is None:
  a,b,c=V[F].transpose(1,0,2)
  n=np.cross(b-a,c-a)
  N=np.zeros_like(V,dtype=float)
  for j in range(3):np.add.at(N,F[:,j],n)
  N=norm(N)
 groups[name].append((V,F,np.broadcast_to(C,V.shape),np.asarray(N).reshape(-1,3)))
def rings(r,n):
 k=np.arange((r-1)*n);l=k-k%n+(k+1)%n
 return np.stack((k,l,l+n,k,l+n,k+n),1).reshape(-1,3)
def rod(name,P,r,c,n=5):
 P=np.array(P);W=norm(np.gradient(P,axis=0));a=Y if abs(W[0,1])<.84 else X
 U=[]
 for tangent in W:
  a=unit(a-tangent*tangent.dot(a));U.append(a)
 U=np.array(U);V=np.cross(W,U)
 angle=np.arange(n)*tau/n
 normal=U[:,None,:]*np.cos(angle)[None,:,None]+V[:,None,:]*np.sin(angle)[None,:,None]
 v=P[:,None,:]+normal*np.asarray(r)[:,None,None]
 emit(name,v,rings(len(P),n),c,normal)
def shoot(name,o,d,r,col):
 # Hollow split chamber and ragged fibres at a snapped culm.
 u=unit(np.cross(d,Y));v=np.cross(d,u)
 n=[18,8,5][lod]
 q=np.arange(n)*tau/n
 D=u*np.cos(q[:,None])+v*np.sin(q[:,None])
 split=np.clip(np.sin(2*q+.3)*.67+np.cos(5*q)*.36+.39,0,1)**2
 H=(R(.7,1.8)*split+np.array([R(.02,.45) for _ in q]))*r
 V=[];C=[]
 for radius,height,clr in [(1.01,0,col),(.97,H,rgb(0xd8be76)),(.71,H-.009,rgb(0xe6ca85)),(.72,-r*1.25,rgb(0x422b19)),(.003,-r*1.28,rgb(0x221710))]:
  V.extend(o+D*r*radius+np.array(height).reshape(-1,1)*d)
  C.extend([clr]*n)
 emit(name,V,rings(5,n),C)
def husk(p,d,length,w,col):
 # A thin, split sheath curling out from a node.
 v=pt(-d[1],d[0],0)
 Q=[];C=[];F=[]
 for i,(t,a,b) in enumerate([(0,.73,0),(.33,1,.08),(.7,.47,.29),(1,.028,.56)]):
  for k in [-1,0,1]:
   Q.append(p+Z*length*t+d*(b*length+(.21 if not k else -.21)*w)+v*w*a*k)
   C.append(col*(.66+t*.39+.09*k))
  if i:
   for j in range(2):
    m=(i-1)*3+j;F.extend([(m,m+1,m+3),(m+1,m+4,m+3)])
 emit('Sheaths',Q,F,C)
def culm(path,nodes,radius,col,broken):
 sides=[12,7,5][lod];samples=[]
 for i,(a,b) in enumerate(zip(nodes,nodes[1:])):
  for f,bulge,lum in [[(0,1.055,1.106),(.038,1,1.04),(.49,.934,1.0),(.89,1,.97),(.935,1.028,.654),(.966,1.112,1.154)],[(0,1.06,1.18),(.88,.99,.73),(.946,1.08,.77)],[(0,1,1)]][lod]:
   if lod==2 and len(nodes)>4 and i%2 and b<.21 and var!=1:continue
   samples.append((a+(b-a)*f,bulge,lum))
 samples.append((1.,1,1))
 T,B,L=np.array(samples).T
 P=np.array([path(t) for t in T]);W=norm(np.array([path(t+.001)-path(t-.001) for t in T]))
 U=norm(np.cross(W,Y if abs(W[-1,1])<.9 else X));V=np.cross(W,U)
 theta=np.arange(sides)*tau/sides
 N=np.cos(theta)[None,:,None]*U[:,None,:]+np.sin(theta)[None,:,None]*V[:,None,:]
 r=np.array([radius(t) for t in T])
 Q=P[:,None,:]+N*(r*B)[:,None,None]
 light=(.63+.37*np.clip((P[:,2]+.17)*.75,0,1))*(1-.18*T+.11*T**2)
 streak=1+.07*np.sin(theta*4+T[:,None]*1.73)+.06*np.cos(theta*7-T[:,None]*.72)
 C=col[None,None,:]*(light*L)[:,None,None]*streak[:,:,None]
 if lod<2:C[L>1.1]=C[L>1.1]*.674+rgb(0xd4ce98)*.329
 # Diffuse wax under each node, dark root stain and a faded side facing the sun.
 wave=theta[None,:]+P[0,0]*7+P[0,1]*4
 dust=(.5+.5*np.sin(wave*3+T[:,None]*17))*(L[:,None]>1.02)
 C=C*(1-.16*dust[:,:,None])+rgb(0xe4d6a9)*(.14*dust[:,:,None])
 wear=np.clip(.5+.35*np.cos(wave+T[:,None]*5)+.21*np.sin(wave*2+14*T[:,None]),0,1)[:,:,None]
 if dry:C=C*(1-.56*wear)+rgb(0xc1b098)*wear*.55*L[:,None,None]
 else:C=C*(.90+.15*wear)+rgb(0x90722c)*.05*wear
 base=np.clip(1-P[:,2]/.86,0,1)[:,None,None]
 C=C*(1-.5*base)+rgb(0x47321d)*base*.43
 if not lod:
  # Duplicate the wrap seam so grain follows the length of bent culms.
  face=rings(len(P),sides)
  face+=face//sides
  face[np.any(face%(sides+1)==sides-1,axis=1)[:,None] & (face%(sides+1)==0)]+=sides
  join=lambda x:np.concatenate((x,x[:,0:1,:]),axis=1)
  length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
  uv=np.stack(np.meshgrid(np.linspace(0,1,sides+1)+P[0,0],length*.74+P[0,1]),axis=-1)
  emit('Culms',join(Q),face,join(C*1.1).reshape(-1,3),join(N),uv)
 else:emit('Culms',Q,rings(len(P),sides),C.reshape(-1,3),N)
 if broken:shoot('Culms',P[-1],W[-1],r[-1],col)
shoots=[]
centres={}
def make_shoot(p,scale,angle):
 shoots.append(p.copy())
 # Spear of imbricate sheaths. Each whorl wraps around the previous one,
 # with a pointed crest and a dark inner seam near the raised margin.
 young=scale<.97
 h=min(1.17,.312+.471*scale) if not young else .19+.418*scale
 width=min(.224,.113+.076*scale)
 tilt=vec(atan2(p[1],p[0])+R(-.31,.31))
 phase=R(-1.6,-.7)
 o=p+.017*Z
 def axis(t):
  return o+Z*(h*t if t>0 else t*.15)+tilt*h*(.155*t-.068*t*t+.013*sin(t*4.8))
 def rho(t):
  return width*max(.008,(1+.032*sin(4.5*t)-.97*max(0,t)**1.36)*(1-.21*t))
 n=18 if not lod else 8
 tones=[[0x633523,0x995526,0x82823a,0xa6b549],[0x653c30,0x955332,0x8c9934,0xa3c446],[0x573d35,0x805043,0x658932,0x9dc54c],[0x754635,0x976035,0x86a137,0xb8d356]][var]
 def shade(t):
  f=min(2.999,max(0.,t*3.36));k=int(f)
  return rgb(tones[k])*(1-(f-k))+rgb(tones[k+1])*(f-k)
 # Closed inner cone stays beneath the overlapping husks.
 ts=np.linspace(0,1.028,14 if not lod else 8)
 V=[];C=[]
 for t in ts:
  for j in range(n):
   V.append(axis(t)+vec(j*tau/n)*rho(t)*.938)
   C.append(shade(t)*(.61+.25*t))
 emit('Shoots',V,rings(len(ts),n),C)
 count=6 if young else 8
 for i in range(count):
  f=i/count
  low=-.082+f*1.008+.019*sin(i*4.35+angle)
  crest=min(1.012,low+.32+.038*sin(i*1.85+angle))
  angle0=phase+pi*i+.37*sin(i*1.55+angle)+.16*i
  cols=33 if not lod else 11
  accent=sin(i*43.4+angle)
  UV=[]
  rows=[0,.16,.4,.66,.82,.91,.948,.98,1] if not lod else [0,.43,.8,.95,1]
  V=[];F=[];C=[]
  for k,v in enumerate(rows):
   for j,u in enumerate(np.linspace(-1,1,cols)):
    a=angle0+u*2.48+(.115+.28*accent)*v+.047*sin(u*2.76)
    ridge=abs(u-.09*accent)
    split=exp(-((u-.375*accent)*24)**2)
    tip=crest-(crest-low)*(.59*ridge**1.14+.135*u*accent+.042*sin(6*u+i)+.064*split)
    tip+=.006*sin(28*u+i*4.2)
    UV.append([u*.49+i*.47,v*.31+i*.26])
    t=low+(tip-low)*v
    margin=exp(-((1-v)*23)**2)
    # Preserve the wider sheath edge used by the published mid-distance model.
    lip=((.09 if lod else .084)+(.038 if lod else .033)*sin(u*10+i)+.031*split)*exp(-((v-.953)/.096)**2)
    radius=rho(t)*(.945+.114*v+lip-(.095 if lod else .203)*abs(u)**4+.011*cos(u*32)+.014*sin(16*u+i+v))
    flick=width*(.145-.075*f)*exp(-ridge*8)*v**6
    V.append(axis(t)+vec(a)*(radius+flick))
    bright=(.72+.36*v+.043*cos(25*u+i)+.035*sin(11*u))*(1-.3*abs(u)**3)
    color=shade(t)*bright*(1.06+.084*accent+.05*sin(39*u+3*i))
    color=color*(1-.67*margin)+rgb(0xe8cf83)*(.67*margin)
    if k==len(rows)-2:color=color*.67+rgb(0xd3ab64)*.32
    if k==len(rows)-1:color=shade(t)*(.57+.13*accent)
    C.append(color)
    if j and k:
     e=k*cols+j;F.extend([(e-cols-1,e-cols,e),(e-cols-1,e,e-1)])
  emit('Shoots',V,F,C,UV=UV)
 # A short tightly furled green tip, not a rosette.
 for j in range(3):
  a=phase+j*2.4
  lean=vec(a);tangent=vec(a+pi/2)
  V=[];C=[];F=[]
  for k,(z,r,w) in enumerate([(.8,.18,.101),(.91,.095,.095),(.983,.076,.067),(.997+.015*j,.058,.011)]):
   for col in [-1,0,1]:
    V.append(axis(z)+width*(lean*(r+.032*(1-abs(col)))+tangent*w*col))
    C.append(rgb([0x637524,0x91a232,0xb9c34b,0xe8dc87][k])*(.92+.08*col))
   if k:
    for t in [0,1]:
     m=3*(k-1)+t;F.extend([(m,m+1,m+4),(m,m+4,m+3)])
  emit('Shoots',V,F,C)
# Botanical habit: base, tip, sag of the terminal arch, base radius. X is screen right.
designs=[
 [(-.16,.08,-1.2,.3,11.45,1.14,.126),(.38,.23,3.7,.3,10.17,1.67,.129),(-.51,.34,-4.36,1.3,8.1,1.9,.119),(.06,-.24,.58,-1.2,10.21,1.18,.143),(.81,.15,4.68,.92,6.44,1.22,.102),(-.86,-.15,-3.26,-1,7.3,1.51,.095),(-.28,.7,.84,3.5,9.32,1.38,.107),(.5,-.55,2.17,-2.42,7.09,.9,.086),(-.37,-.57,-.61,-3,6.66,1.22,.096),(.19,.8,2.3,2.4,8.4,1.33,.096),(-.95,.65,-2.94,2.42,5.42,1.1,.081)],
 [],
 [(-.31,.05,-1.2,1.6,14.75,.62,.177),(.37,.7,1.67,1.85,13.8,.74,.154),(.7,-.48,3.3,-1.8,11.76,.96,.141),(-.86,.7,-2.94,1.12,12.22,1.04,.167),(-1.44,-.16,-4.13,-1.4,10.26,.89,.113),(.14,-.31,.6,-1.74,12.85,.72,.152),(-.59,-.86,-1.19,-3.27,9.76,.65,.121),(1.46,.38,3.68,2.05,9.13,.61,.095),(1.21,1.64,2.8,3.38,10.85,.9,.122),(-1.27,1.24,-2.4,3.85,8.9,.82,.113)],
 [(-.5,-.16,-7.89,-.61,4.87,2.78,.114),(-.19,.05,-6.68,1.1,7.5,2.85,.147),(.13,.48,-3.9,1.54,9.13,2.24,.108),(.26,-.51,-4.72,-2.65,6.41,2.25,.109),(.61,.21,1.83,.61,7.86,.83,.094),(-.21,-.55,-3.57,-2.89,4.34,1.86,.087),(.6,-.22,-1.42,-.4,8.72,1.61,.126),(.91,-.36,2.26,-1.71,5.32,.74,.069),(.88,.79,.2,2.95,6.78,.83,.078)],
 [(-.38,.05,-2.7,.21,5.35,0,.165),(.19,.19,.7,.54,8.96,.4,.136),(.52,-.46,2.87,-1.12,4.86,0,.109),(-.69,.61,-2.03,1.84,7.68,.74,.125),(.45,.68,3.72,1.3,6.28,.84,.084),(.85,.19,1.23,-.13,3.67,0,.157),(-.08,-.41,-.58,-1.36,2.27,0,.138),(-.98,-.35,-3.5,-.79,2.87,0,.088),(-.24,.98,-.71,2.37,5.39,.56,.104)]]
seed(151)
for i in range(15):
 a=i*2.4;u=vec(a);r=(i/14)**.58
 designs[1].append((u[0]*r,u[1]*r,u[0]*r*5.17-.4,u[1]*r*4,8.36-4.11*r+R(-.44,.64),1.01+.41*r,R(.077,.115)))
pal=[[0x7f9e38,0x69953e,0xa9ac42,0x90a848,0x517731],[0x5f8236,0x777e34,0x878c3e,0x456932],[0x438563,0x48875f,0x68a474,0x488357,0x679049],[0x769749,0x839c3b,0x50914c,0x87ac5c],[0x865534,0xd3ab70,0xaa7947,0x765939,0x9b8668]]
blades=defaultdict(list)
def blade(name,p,a,b,l,w,c,n):
 blades[name].append((*p,a,b,l,w,*c,*n))
def foliage(name,data):
 a=np.array(data);p=a[:,:3];t=a[:,3:4];s=a[:,4:5];l=a[:,5:6];w=a[:,6:7];c=a[:,7:10]
 D=np.hstack([np.cos(t)*np.cos(s),np.sin(t)*np.cos(s),np.sin(s)])
 U=norm(np.hstack([-np.sin(t),np.cos(t),.38*np.cos(6*t)]))
 N=norm(np.cross(D,U));avg=norm(N*.47+a[:,10:13]*.53)
 # Small ground cover, fallen blades and climbing understory.
 profile=[[(0,0,0,.68),(.34,-1,.085,.82),(.73,-.6,.028,.93),(1,0,-.166,1.17),(.68,.61,.046,.92),(.28,.91,.072,.89),(.42,0,.126,1.12)],[(0,0,0,.67),(.45,-1,.065,.97),(1,0,-.12,1.14),(.34,.93,.069,1.02)],[(0,-.36,0,.72),(.48,1.1,.075,.99),(1,0,-.12,1.14)]][lod]
 fs=[[(i,(i+1)%6,6) for i in range(6)],[(0,1,3),(1,2,3)],[(0,2,1)]][lod]
 V=[];Ns=[];C=[];UV=[]
 variants=(np.arange(len(p))*13 + (a[:,3]*1781).astype(int))%4 + (4 if dry else 0)
 for q,u,v,b in profile:
  x=p+D*l*q+U*w*u+N*l*v
  if name=='Grass':
   fallen=(s[:,0]==.089)
   x[fallen,2]=.002+(x[fallen,2]-.014)*.19
  V.append(x)
  Ns.append(norm(avg+U*u*.27+D*(q-.3)*.56))
  C.append(c*b)
  if name=='Leaves':
   # 4 × 2 atlas cells, with four pixels of padding inside each cell.
   UV.append(np.stack(((variants%4*128+4+np.clip((u+1)/2,0,1)*119)/512,
                       (variants//4*256+4+q*247)/512),axis=1))
 F=np.arange(len(p))[:,None,None]*len(profile)+np.asarray(fs)[None,:,:]
 emit(name,np.stack(V,1),F,np.stack(C,1).reshape(-1,3),np.stack(Ns,1),np.stack(UV,1) if UV else None)
leafcolors=[[0x508236,0x629236,0x7fa936,0x94ae39,0x568232],[0x396f36,0x54752a,0x728534,0x798e31,0x466d30],[0x246644,0x418f52,0x3d8356,0x457e38,0x579454],[0x70a042,0x7eae49,0x5b904a,0x569341],[0xbb8a42,0x75412c,0xb49258,0x815638,0xe4c181]]
# Same growth points and parent axes in all three levels.
def strip(rows,cols):
 k=np.arange((rows-1)*cols)
 k=k[k%cols!=cols-1]
 return np.stack([k,k+1,k+cols,k+cols,k+1,k+cols+1],1).reshape(-1,3)
def twig(P,W,C):
 if not lod:rod('Branches',P,W,C,4)
 else:
  p=np.asarray(P)
  d=norm(np.gradient(p,axis=0))
  q=norm(np.cross(d,Z+.07*X))
  # Parallel rails preserve the centreline exactly along each segment.
  q=unit(q[0]+.33*np.cross(d[0],q[0]))[None,:]
  q=np.broadcast_to(q,d.shape)
  side=q*np.array(W)[:,None]*1.17
  emit('Branches',np.stack([p-side,p+side],1),strip(len(p),2),C,np.repeat(norm(np.cross(d,q)),2,axis=0))
def along(P,q):
 f=q*(len(P)-1)
 k=min(len(P)-2,int(f))
 return P[k]+(P[k+1]-P[k])*(f-k)
def paint_leaves(data):
 a=np.array(data)
 count=len(a)
 p=a[:,:3];t=a[:,3:4];s=a[:,4:5];l=a[:,5:6];w=a[:,6:7];c=a[:,7:10]
 rng=np.random.default_rng(8701+var)
 def rand(low,high):return rng.uniform(low,high,(count,1))
 D=np.hstack([np.cos(t)*np.cos(s),np.sin(t)*np.cos(s),np.sin(s)])
 B=norm(np.cross(Z,D));U=np.cross(D,B)
 roll=rand(-.72,.72)
 twist=rand(-.98,.98)*(1.32 if dry else .74)
 sweep=rand(-.105,.105)
 sag=rand(.106,.221)*[1,.85,.94,1.43,1.31][var]
 curl=rand(-.083,.064) if not dry else rand(-.15,.164)
 flute=rand(-.29,-.107) if not dry else rand(-.65,.36)
 age=rand(0,1)
 slot=rng.integers(0,4,count)
 slot+=4*((age[:,0]<.054)|dry)
 if not dry:
  bronze=age<.042
  c=np.where(bronze,c*.39+rgb(0xb17f37)*.61,c)
  c=np.where(age>.923,c*.74+rgb(0x99af59)*.26,c)
 c=c*np.array([.94,.984,1.017])
 # The first row sits on the parent. The narrow textured heel is the petiole.
 rows=[0,.156,.377,.61,.833,1] if lod==0 else [0,.477,1]
 cols=[-1,0,1] if not lod else [-1,1]
 V=[];N=[];C=[];UV=[]
 for f in rows:
  arch=sag*(.66*sin(pi*f)-.74*f*f)+curl*f**4
  centre=p+l*(D*f+U*arch+B*sweep*sin(pi*f))
  tangent=norm(D+U*(sag*(.66*pi*cos(pi*f)-1.48*f)+4*curl*f**3)+B*sweep*pi*cos(pi*f))
  side=norm(np.cross(U,tangent))
  angle=roll+twist*(f-.37)
  side=norm(side*np.cos(angle)+np.cross(tangent,side)*np.sin(angle))
  n=norm(np.cross(tangent,side))
  for sign in cols:
   ridge=flute*abs(sign)*sin(pi*f)
   V.append(centre+w*(side*sign+n*ridge))
   N.append(norm(n*.63+a[:,10:13]*.37-side*sign*flute*1.2+D*.17*f))
   color=c*(.802+.202*sin(f*2.31)+.072*(1-abs(sign)))
   C.append(np.where((age<.139)&(f>.73),color*.58+rgb(0xb28b4d)*.42,color))
   UV.append(np.stack([(.5+.476*sign+slot%4)/4,(.016+.968*f+slot//4)/2],axis=1))
 F=strip(len(rows),len(cols))[:,::-1][None,:,:]+np.arange(count)[:,None,None]*len(rows)*len(cols)
 emit('Leaves',np.stack(V,1),F,np.stack(C,1).reshape(-1,3),np.stack(N,1),np.stack(UV,1))
def far_spray(anchor,end,dir,flavor,tint):
 rr=random.Random(flavor*3371).uniform
 slot=flavor%8
 D=unit(end-anchor);B=vec(dir+pi/2)
 angle=rr(-.89,.89)
 B=unit(B*cos(angle)+np.cross(D,B)*sin(angle))
 U=unit(np.cross(D,B))
 k=[1,.927,1.13,1.05,.866][var]
 spread=rr(.391,.51)*k*[.843,.811,.798,.698,.641][var]
 extension=rr(.371,.557)*k*[.91,.847,.844,.737,.661][var]
 sag=[.24,.193,.221,.428,.395][var]*k
 V=[];N=[];C=[];UV=[]
 for j,t in enumerate([0,.5,1.]):
  p=anchor+(end-anchor+D*extension)*t+Z*(.119*sin(t*pi)-sag*t*t)
  for sign in [-1,1]:
   s=B+U*(.356*(t-.5))
   V.append(p+s*sign*spread)
   N.append(unit(.352*U+.663*Z+.285*D+.194*sign*B+D*.134*t))
   C.append(tint*(.86+.249*t+.055*sign)*[1.04,1.03,1.078])
   UV.append([(.5+.476*sign+slot%4)/4,(.016+.968*t+slot//4)/2])
 emit('Leaves',V,strip(3,2)[:,::-1],C,N,UV)
def spray(anchor,direction,rise,length,color,num,flavor,leaf_color):
 u=vec(direction);v=vec(direction+pi*.5)
 end=anchor+u*length+Z*rise
 elbow=anchor+u*(length*.48)+v*(length*.095)+Z*(rise*.5+length*.15)
 if lod==2:
  far_spray(anchor,end,direction,flavor,leaf_color)
  return
 P=[anchor,elbow,end]
 twig(P,[.013,.009,.0038],color*.762)
 for j in range(num):
  seed(flavor*6301+j*37)
  q=.073+.927*j/max(1,num-1)
  center=along(P,q)
  a=direction+(-1 if j%2 else 1)*R(.48,1.38)*(1.16-q*.53)
  pitch=atan2(rise,length)*.38+.205-.476*q+R(-.28,.323)
  l=R(.33,.691)*[1.064,.98,1.13,1.044,.839][var]
  if var==3:pitch-=.208
  if dry:pitch-=.361
  tint=leaf_color*R(.83,1.14)
  width=l*R(.081,.123)*[1,.965,1,.99,.9][var]
  blade('Leaves',center,a,pitch,l,width,tint,unit(Z*.8+u*.35+vec(a)*.34))
def fan(origin,t,span,up,branchid,full=True):
 seed(branchid)
 u=vec(t);v=vec(t+pi/2)
 a=origin+u*span*.29+Z*(up*.32+.14)
 b=origin+u*span*.63+Z*(up*.9+.12)+v*R(-.11,.11)
 end=origin+u*span+Z*up
 thick=R(.018,.034)*[1,1.28,1,1,1.12][var]
 color=rgb(pick(leafcolors[var]))*R(.92,1.15)
 leaf_color=color.copy()
 if not dry:
  mix=min(.58,max(0,(origin[2]/[11,8,15,10,9][var]-.65)*1.53))
  leaf_color=leaf_color*(1-mix)+rgb([0x88a85a,0x839e53,0x74a75e,0x82a762,0xe2bd75][var])*mix
  color=color*(1-mix)+rgb([0xb1c947,0xadc449,0x8ecb52,0xabc65a,0xe2bd75][var])*mix
  lum=min(1,.63+origin[2]*.076)
  color*=lum;leaf_color*=lum
 wood=rgb(0x896333) if dry else rgb(0x7c8738)
 P=[origin,a,b,end]
 if not lod:rod('Branches',P,[thick*1.21,thick*.84,thick*.59,.007],wood,5)
 else:twig(P,[thick*1.21,thick*.92,thick*.73,.009],wood)
 if not full:return
 for j in range([5,4,5,6,3][var]):
  seed(branchid*11+j*307)
  q=(j+.75)/([5,4,5,6,3][var])
  start=along(P,(1+2*q)/3)
  direction=t+(.14 if j==4 else (-1 if j%2 else 1)*R(.48,1.29))
  rise=R(-.33,.47)+up*.16
  if var==3:rise-=.28
  if dry:rise-=.19
  reach=R(.5,.97)*[1,1,1.15,1.22,.8][var]
  variation=R(.87,1.12)
  spray(start,direction,rise,reach,color*variation,[9,8,9,10,6][var],branchid*8+j,leaf_color*variation)
def thorn(p,t,reach):
 # Elbowed lower side branches characteristic of thorny bamboo.
 u=vec(t);v=vec(t+pi/2)
 mid=p+u*.41*reach+Z*.14
 tip=p+u*reach+v*R(-.29,.29)-Z*R(-.26,.38)
 hook=tip-u*R(.036,.113)+Z*R(.13,.29)
 rod('Thorns',[p,mid,tip,tip+u*.034+Z*.086,hook],[.039,.026,.017,.009,.00091],rgb(0x826438),[5,3,3][lod])
 if lod!=2:
  for i in [-1,1]:
   rod('Thorns',[mid,mid+v*.34*i+u*.17,mid+v*.45*i+u*.19+Z*.23],[.025,.015,.001],rgb(0xbaa459),[4,3][lod])
if var==0:
 designs[0].extend([(-1.22,.81,-3.86,1.66,4.41,1.02,.06),(1.1,.44,3.24,-.39,3.8,.79,.066)])
if var==1:
 designs[1].extend([(-1.21,.5,-4.74,-.43,2.8,.88,.075),(1.01,-.19,4.6,-1.4,2.69,.92,.067)])
if var==2:
 designs[2].extend([(.39,1.22,-.21,3.5,14.25,1.3,.14),(-.66,1.5,-4.67,3.04,11.02,1.3,.131),(1.7,.04,3.89,-.39,7.79,.75,.108),(-1.8,.23,-4,-.83,6.2,.79,.094)])
if var==2:
 # Preserve the tall central canes, leave gaps between the outer fans.
 for j,dx,dy,dh in [(0,.9,0,-.62),(3,-1.26,.52,.71),(4,.65,-.34,-1.24),(5,1.1,.6,-1.08),(6,-.9,.8,.71),(9,-1.3,0,-1.26),(12,.9,-.33,.43)]:
  x,y,tx,ty,h,sag,r=designs[var][j]
  designs[var][j]=(x,y,tx+dx,ty+dy,h+dh,sag,r)
def grow(i,row):
 x,y,tx,ty,H,sag,r=row
 seed(i*751+873*var)
 foot=pt(x,y,-.092)
 lateral=pt(tx-x,ty-y,0)
 broken=not sag
 drift=vec(R(0,tau))*R(.06,.23)
 phase=R(-.2,.25)
 def path(t):
  return foot+lateral*(.31*t+.69*t*t)+Z*(H*t+sag*4*t*(1-t))+drift*sin(t*4.2)*t
 def radius(t):
  return r*(1+.1*exp(-t*12)-(.24 if broken else .91)*t**1.44)
 segments=int(max(6,H/R(.51,.69)))
 intervals=np.array([R(.91,1.09)*(.76+.36*sin(pi*(k+.4)/segments)) for k in range(segments)])
 nodes=np.r_[0,np.cumsum(intervals)/sum(intervals)]
 centres[i]=path
 baseColor=rgb(pick(pal[var]))
 culm(path,nodes,radius,baseColor,broken)
 start=[.4,.24,.49,.41,.25][var]
 direction=atan2(ty-y,tx-x)
 for j,t in enumerate(nodes[1:-1]):
  code=40000+var*1700+i*71+j
  seed(code)
  p=path(t)
  a=direction+pi*(j%2)+phase*t*3+R(-.41,.4)
  if var==1 and t<.53 and (i+j*3)%5!=0 and (lod!=2 or j%3==0):
   thorn(p,a,random.Random(code+10294).uniform(.51,1.32))
  if t<start and lod<2 and R(0,1)<.54 and (not lod or j%3==1):
   u=vec(a)
   husk(p+u*radius(t)*.94,u,R(.085,.31),r*.54,rgb(pick([0xbe9957,0xb37d37,0x887132])))
  seed(code+1486)
  if var==1 and t<.62 and (i*5+j)%4==0:continue
  if t<start and not dry:continue
  if t<.11:continue
  if dry and rng.random()<.33:continue
  if var==2 and j%4==1:continue
  if t>.68 and not dry:a=direction+R(-1.23,1.23)
  if var==3:a=pi+R(-1.6,1.6)
  span=R(.72,1.74)*[1,.86,1.12,1.09,.83][var]*(1-.42*t**4)
  rise=R(.11,1.03)+sin(pi*t)*.12
  if var==3:rise-=.71*t
  if dry:rise-=.15
  fan(p,a,span,rise,code,not dry or (not broken and R(0,1)<.49) or (broken and t>.58 and R(0,1)<.13))
 if not broken:
  for j in range(3 if not dry else 1):
   fan(path(1),direction+(j-1)*1.31,.76-.11*j,.6-.41*j-(.66 if var==3 else 0),90000+i*17+j)
for i,row in enumerate(designs[var]):grow(i,row)
# Stubs, roots, young shoots and low plants.
if lod<2:
 for i,(x,y,h) in enumerate([(-1.17,-.58,.57),(.97,-.82,.84),(.26,-1.,.43),(-.46,-1.09,.32)]):
  seed(142+i+var*751)
  K=pt(x,y,-.053);U=Z+vec(i)*.19
  if var==0:K+=pt(.18 if i==1 else -.06,-.11,0)
  if var==1:K+=pt(-.28,-.27,0)
  if var==2:K+=pt((1 if x>0 else -1)*.39,-.35,0)
  if var==3:K+=pt(.39,-.26,0)
  if i in [[0,1],[0,3],[0,1,3],[1],[]][var]: make_shoot(K,h*[1.63,1.24,2.19,1.51,1][var],i-.34)
  else:
   rr=R(.087,.142)
   culm(lambda t:K+U*t*h,[0,.55,1],lambda t:rr,rgb(0xa57a37 if dry else 0x7d9738),True)
 # Small spreading roots are attached to individual live or broken stems.
 for i,(x,y,*_,r) in enumerate(designs[var]):
  seed(3912+var*451+i)
  for j in range(4 if not lod else 2):
   a=atan2(y,x)+R(-1.58,1.58)
   u=vec(a);v=vec(a+pi/2)
   p=centres[i](.092/max(.35,designs[var][i][4]+4*designs[var][i][5]));L=R(.358,.896)
   bend=R(-.21,.21)
   root=[p+Z*r*1.53,p+u*r*.93+Z*r*1.04,p+u*r*1.38+Z*r*.474,p+u*L*.64+v*bend+Z*r*.24,p+u*L*.876+v*bend*.75-Z*.006,p+u*L+v*bend*.6-Z*.068]
   bark=rgb(pick([0x6d512d,0x745a37,0x847342,0x51472b]))
   rod('Roots',root,r*np.array([.36,.546,.486,.301,.17,.041]),bark,[6,3][lod])
   if not lod:
    rod('Roots',[root[3],root[3]+u*.083+v*.085,root[3]+u*.181+v*.131-Z*.057],r*np.array([.206,.146,.027]),bark*.827,4)
 if var==3:
  for i in range(21):
   seed(4483+i)
   c=pt(R(-2.01,-.79),R(-1.42,1.35),-.066)
   size=R(.16,.55)
   P=[];C=[]
   for j in range(5):
    for k in range(9):
     p=c+vec(tau*k/9)*(size*R(.85,1.21)*[.05,.83,1,.68,.03][j])+Z*size*(.63*(j-2)*.5+R(-.1,.09));P.append(p)
     C.append(rgb(0x78814c if j>=3 and i%2 else 0x63737a)*(.61+.12*j))
   emit('Rocks',P,rings(5,9),C)
 # Grass gathers in little fans. Keep the shaded space under the shoots open.
 seed(398+var*31)
 clumps=[]
 for j in range([9,12,13,8,5][var]):
  a=R(0,tau)
  clumps.append((vec(a)*R(.48,2.01),R(.53,1.24),a))
 for i in range(88 if not dry else 48):
  seed(998+i+var*539)
  c,height,t=pick(clumps)
  p=c+vec(R(0,tau))*R(.05,.48)-Z*.017
  if lod==1 and i%2:continue
  if any(np.linalg.norm(p[:2]-o[:2])<.35 for o in shoots):continue
  for j in range(6):
   a=t+j*2.4
   col=rgb(pick([0x557329,0x819442,0x42622c,0x7f8b36] if not dry else [0x986232,0x857133,0xad895b]))
   l=R(.13,.46)*height*[.83,1.02,1.11,.96,.75][var]
   if any(np.linalg.norm((p+vec(a)*l*.6-o)[:2])<.29 for o in shoots):continue
   blade('Grass',p,a,R(.38,1.49),l,l*R(.038,.074),col*[1,.83,.69,.91,.9][var],unit(Z+vec(a)))
 if not lod:
  for i in range(192 if dry else 97):
   seed(1767+var*154+i)
   a=R(0,tau)
   p=vec(a)*R(.32,2.07+.46*sin(a*3+var))+Z*.014
   blade('Grass',p,a+R(-1.9,2.1),.089,R(.15,.42),R(.014,.038),rgb(pick([0x774a2e,0xad803d,0x886035,0xcc9d4a])),Z)
if lod<2:
 # Climbing understory and pinnate fern fronds.
 if var==2:
  for i in [1,2,4,5,6]:
   x,y,tx,ty,H,sag,r=designs[var][i]
   seed(i*751+873*var)
   drift=vec(R(0,tau))*R(.06,.23)
   steps=[47,17][lod];path=[]
   for j in range(steps):
    t=(j/(steps-1))*[.24,.31,.18,.17,.28][i%5]
    p=pt(x,y,-.092)+pt(tx-x,ty-y,0)*(.31*t+.69*t*t)+Z*(H*t+sag*4*t*(1-t))+drift*sin(t*4.2)*t
    a=t*73+i
    q=p+vec(a)*(r+.019)
    path.append(q)
    if j%2 and j<steps-2:
     blade('Grass',q,a+.6*sin(j),R(-.65,.45),R(.21,.38),R(.074,.119),rgb(pick([0x53782c,0x809933,0x608636])),unit(Z+vec(a)))
   rod('Grass',path,np.linspace(.024,.008,steps),rgb(0x54732b),[4,3][lod])
  if not lod:
   for i in range(11):
    seed(511+i);a=R(0,tau);o=vec(a)*R(1.34,2.29)
    if any(np.linalg.norm(o-p)<.78 for p in shoots):continue
    for j in range(4):
     t=a+j*1.53;l=R(.64,1.27);path=[]
     for k in range(10):
      f=k/9;q=o+(vec(t)*f+Z*(1.76*f-1.27*f*f))*l;path.append(q)
      if k>1:
       for side in [-1,1]:
        blade('Grass',q,t+side*1.23,.38-.48*f,l*(1-f*.81)*.29,l*(1-f*.76)*.055,rgb(0x6b9338)*(.57+.57*f),Z)
     rod('Grass',path,np.linspace(.013,.003,10),rgb(0x577235),3)
 if var==3:
  for i in range(18):
   seed(99+i);o=pt(R(-1.9,-1.04),R(-1.51,.43),.03)
   for j in range(6):
    blade('Grass',o,R(0,tau),R(.91,1.52),R(.52,1.22),R(.023,.044),rgb(pick([0x8ea84a,0x658636,0x9f963b])),Z)
 if var==4:
  for i in range(3):
   o=pt(-1.44+.33*i,-.94-.22*i,.059)
   d=unit(pt(1.,.28-.22*i,.018))
   l=2.3-.32*i
   culm(lambda t:o+t*d*l,[0,.22,.47,.76,1],lambda t:.079,rgb(0xbe914c),True)
   shoot('Culms',o,-d,.079,rgb(0xbd8f52))
if lod==2:
 for i,(x,y,*rest) in enumerate(designs[var]):
  p=pt(x,y,0);rad=rest[-1]
  d=vec(atan2(y,x))
  rod('Roots',[p+Z*rad,p+d*.208+Z*.045,p+d*.51-Z*.049],[rad*.58,rad*.39,.012],rgb(0x59492b),3)
 for j in range(14):
  seed(var*300+j)
  p=vec(j*2.399)*R(.98,1.91)-Z*.011
  for a in range(4):blade('Grass',p,a*2.39+j,R(.47,1.32),R(.18,.39),.051,rgb(0x817341 if dry else 0x627733),Z)
if not lod:
 for i,o in enumerate(shoots):
  # Curl dry sheath fragments down to the soil, close to the basal scales.
  seed(1890+i)
  for j in range(18):
   a=R(0,tau)
   d=vec(a)
   lateral=vec(a+pi/2)
   origin=o+d*R(.155,.212)+Z*.052
   clr=rgb(pick([0x906239,0x644122,0x714830,0x4d3927]))
   span=R(.07,.26)
   w=R(.022,.066)
   verts=[];faces=[];cols=[]
   for k,(t,y,wide) in enumerate([(0,.004,.63),(.27,.037,1),(.76,.018,.63),(1,.003,.02)]):
    for m in [-1,0,1]:
     verts.append(origin+d*(t*span)+lateral*w*(m*wide+.54*t)+Z*(y+abs(m)*.009))
     cols.append(clr*(.56+.31*t+.15*abs(m)))
    if k:
     for l in range(2):
      w0=3*k-3+l
      faces.extend([(w0,w0+3,w0+1),(w0+3,w0+4,w0+1)])
   emit('Grass',verts,faces,cols)
  seed(8490+i)
  for j in range(14):
   a=R(0,tau)
   p=o+vec(a)*R(.223,.36)+Z*.045
   blade('Grass',p,a,R(.07,.98),R(.088,.174),.013,rgb(pick([0x719133,0x94a33b,0x4c7032])),Z)
for key,items in blades.items():
 if key=='Leaves':paint_leaves(items)
 else:foliage(key,items)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Tre Viet V5'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
data=bytearray()
def acc(vals,dtype,typ,ct,normal=False,bounds=False):
 while len(data)%4:data.append(0)
 vs=np.ascontiguousarray(vals,dtype=dtype)
 a=dict(bufferView=len(g['bufferViews']),componentType=ct,count=len(vs),type=typ)
 if normal:a['normalized']=True
 if bounds:a.update(min=vs.min(0).tolist(),max=vs.max(0).tolist())
 g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=vs.nbytes))
 data.extend(vs.tobytes());g['accessors'].append(a)
 return len(g['accessors'])-1
from scipy.ndimage import gaussian_filter, map_coordinates
def canopy(pos,col):
 # Integrate density above each leaf along a cone of sky directions.
 h=[12.,8.8,15.,9.4,9.][var]
 X,Y,Z=pos.T
 F=np.stack([X+12,Z+12,Y+2],axis=0)*3
 H=np.zeros((78,78,64))
 np.add.at(H,tuple(F.astype(int)),[1/18,1/6,[9,8,9,10,6][var]/6][lod])
 above=gaussian_filter(H,(1.52,1.52,1.15))
 above=above[:,:,::-1].cumsum(axis=2)[:,:,::-1]
 occ=map_coordinates(above,F,order=1)
 exposure=np.exp(-occ*.22)
 top=np.clip(Y/h,0,1)
 sun=(exposure*.57+.43*top)
 if dry:return col*(.73+.36*sun[:,None])
 tint=np.array([.61,.76,.96])+(np.array([1.044,1.065,1.005])-[.61,.76,.96])*sun[:,None]
 return col*tint+np.array([5.,6.,2.])*sun[:,None]**2
if not lod:
 # Tileable luminance texture. Fine lengthwise fibres, mottled bloom, flecks and weather checks.
 import io
 from PIL import Image
 Rand=np.random.default_rng(473 if dry else 552)
 def field(y,x):
  f=gaussian_filter(Rand.standard_normal((512,512)),(y,x),mode='wrap')
  return f/f.std()
 def ramp(a):return np.clip(a,0,1)
 patch=field(17,10)*.63+field(7,5)*.45+field(2,2)*.32+field(.3,.3)*.23
 band=field(23,1)*.63+field(7,.45)*.32+field(41,3)*.64
 crack=ramp((field(24,.42)-2.03)*2.84)*ramp(field(25,10)+.44)
 stain=ramp((patch-1.05)*1.97)
 speckle=ramp((field(.78,.75)+patch*.52-1.54)*1.84)
 luminance=232+band*10+field(.4,.4)*4+patch*7-stain*26-speckle*46-crack*(116 if dry else 54)
 if dry:luminance+=band*6-stain*20
 buf=io.BytesIO()
 Image.fromarray(np.clip(luminance,60,255).astype('uint8')).save(buf,'PNG')
 packed=buf.getvalue()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Van tre')]
 g['textures']=[dict(source=0)]
 g['bufferViews'].append(dict(buffer=0,byteOffset=0,byteLength=len(packed)))
 data.extend(packed)

# Procedural bamboo leaf PBR: long parallel veins, a thinner central midrib,
# sparse cross-hatching and a rougher dry blade. Not used by any other surface.
import io
from PIL import Image
# Eight cells. The near textures contain real petioles and longitudinal veins.
# Far cells carry the silhouette of a complete lateral spray including the branchlet.
def maps():
 H,W=(512,256) if lod!=1 else (256,128)
 yy,xx=np.mgrid[:H,:W]
 u=((xx+.5)/W-.5)/.476
 v=((yy+.5)/H-.016)/.968
 coat=np.empty((2*H,4*W,4),np.uint8)
 rough=np.empty((2*H,4*W),np.uint8)
 for tile in range(8):
  rr=np.random.default_rng(250+tile*73)
  dead=dry or (lod<2 and tile>=4)
  if lod!=2:
   f=np.clip((v-.069)/.931,0,1)
   x=u-.061*np.sin(f*pi*1.24+tile)*np.sin(f*pi)
   profile=(4*f*(1-f))**.64*(1.23-.56*f)*(1-.782*f**3.88)*(.831+.035*(tile%4))
   edge=np.maximum(profile,.066*(v<.154))-abs(x)
   edge+=.014*np.sin(48*v+tile)*np.sin(pi*f)
   if tile%4>1 or dead:
    for j in range(2+3*int(dead)):
     at=rr.uniform(.34,.875)
     cut=(.21 if dead else .096)*np.exp(-((v-at)/rr.uniform(.007,.021))**2)
     edge-=cut*(x*(-1)**j>0)
   alpha=np.clip(.5+edge*92,0,1)*((v>=-.008)&(v<=1))
   warp=x/(1.02-.31*f)+.009*np.sin(f*15+tile)
   phase=warp*(9+tile%3)+.173*np.sin(v*7+abs(x)*4+tile)
   grain=gaussian_filter(rr.normal(size=v.shape),(4,.75));grain/=grain.std()
   mottled=gaussian_filter(rr.normal(size=v.shape),(15,5));mottled/=mottled.std()
   trace=np.exp(-(np.sin(pi*phase)/.292)**2)
   rib=np.exp(-(x/(.041-.026*f))**2)
   side=np.exp(-((abs(x)-.052)/.029)**2)
   transverse=np.exp(-(np.sin(pi*(v*45+abs(x)*.71))/.161)**2)
   lum=231+5*grain+(9 if dead else 4.7)*mottled-24*trace+32*rib-24*side-9*transverse
   lum+=np.clip(1-edge*32,0,1)*9
   lum-=np.maximum(0,mottled-1.24)*19*f
   mat=187+trace*21-rib*12+mottled*7+int(dead)*34
   gold=np.clip((v-.7)*3.3,0,1)*(.48 if dead else .053)
   gold+=.245*(v<.106)
  else:
   X=u;Y=v*2.76
   lum=np.full_like(X,221.);gold=np.zeros_like(X);mat=np.full_like(X,206.)
   alpha=np.zeros_like(X)
   n=[9,8,9,10,6][var]
   bend=.115*sin(tile*4)
   stem=bend*np.sin(pi*np.clip(Y/1.81,0,1))
   stalk=(abs(X-stem)<(.033-.009*Y))&(Y>=-.015)&(Y<=1.84)
   alpha[stalk]=1;lum[stalk]=164;gold[stalk]=.32
   for j in range(n):
    f=j/(n-1)
    y=.144+1.655*f
    x=bend*sin(pi*y/1.81)
    side=(-1)**(j+tile)
    a=rr.uniform(.63,1.21)*(1-.4*f)
    L=rr.uniform(.917,1.44)
    vx=side*min(.963-side*x,L*sin(a));vy=min(2.715-y,L*cos(a))
    if j==n-1:vx*=.42;vy=.907
    t=((X-x)*vx+(Y-y)*vy)/(vx*vx+vy*vy)
    b=((X-x)*vy-(Y-y)*vx)/hypot(vx,vy)+rr.uniform(-.089,.086)*np.sin(np.clip(t,0,1)*pi)
    shape=rr.uniform(.101,.158)*(np.maximum(0,4*t*(1-t))**.716)*(1.23-.64*t)
    idx=(abs(b)<np.maximum(shape,.017))&(t>0)&(t<1)&(abs(X)<.993)&(Y<2.75)
    alpha[idx]=1
    lum[idx]=(rr.uniform(182,227)+18*t+19*np.tanh(31*b)+26*np.exp(-(b/.014)**2))[idx]
    gold[idx]=rr.uniform(0,.124)
  c=np.stack([lum*(1+.13*gold),lum*(1-.064*gold),lum*(1-.515*gold),alpha*255],2)
  sl=np.s_[tile//4*H:(tile//4+1)*H,tile%4*W:(tile%4+1)*W]
  coat[sl]=np.clip(c,0,255).astype('uint8')
  rough[sl]=np.clip(mat,115,251).astype('uint8')
 return coat,rough
coat,rough=maps()
def embedded_texture(pixels,name):
 while len(data)%4:data.append(0)
 out=io.BytesIO()
 Image.fromarray(pixels).save(out,format='PNG',optimize=True)
 payload=out.getvalue()
 view=len(g['bufferViews'])
 g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(payload)))
 data.extend(payload)
 image_id=len(g.setdefault('images',[]))
 g['images'].append(dict(bufferView=view,mimeType='image/png',name=name))
 tex_id=len(g.setdefault('textures',[]))
 g['textures'].append(dict(source=image_id))
 return tex_id
leaf_tex=embedded_texture(coat,'Gân và thớ lá tre V5')
rough_tex=embedded_texture(rough,'Độ nhám lá tre V5')

triangles=0
for name,pieces in groups.items():
 if not pieces:continue
 P,F,C,N=zip(*pieces)
 i=len(g['nodes']);g['scenes'][0]['nodes'].append(i)
 g['nodes'].append(dict(mesh=i,name=name))
 offsets=np.cumsum([0]+list(map(len,P)))
 f=np.concatenate([x+o for x,o in zip(F,offsets)]).ravel()
 pos=np.vstack(P)[:,[0,2,1]];pos[:,2]*=-1
 col=np.vstack(C)
 nor=np.vstack(N)[:,[0,2,1]];nor[:,2]*=-1
 nor[np.linalg.norm(nor,axis=1)<.01]=[0,1,0]
 if name=='Leaves':
  col=canopy(pos,col)
 if name=='Grass':col*=np.clip(.47+pos[:,1:2]*2.27,.37,1.03)
 colors=np.clip(np.rint((np.clip(col/255,0,1)**2.2)*255),0,255)
 attrs=dict(POSITION=acc(pos,'<f4','VEC3',5126,bounds=True),NORMAL=acc(norm(nor),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((colors,np.full(len(colors),255))),'u1','VEC4',5121,True))
 index=acc(f,'<u4','SCALAR',5125) if len(pos)>65535 else acc(f,'<u2','SCALAR',5123)
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if name=='Rocks':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.29
 if name=='Culms':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .51
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':leaf_tex if name=='Leaves' else 0}
 if name=='Leaves':
  g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.37 if lod!=2 else .394)
  pbr=g['materials'][-1]['pbrMetallicRoughness'];pbr['roughnessFactor']=1; pbr['metallicRoughnessTexture']={'index':rough_tex}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=i)]))
 triangles+=len(f)//3
 print(name,len(f)//3,np.round(pos.min(0),1),np.round(pos.max(0),1))
while len(data)%4:data.append(0)
g['extras']=dict(lod=lod,revision=5,individualLeaves=len(blades['Leaves']),sprays=len(groups['Leaves']) if lod==2 else 0)
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
pathlib.Path('patch/thu-vien-3d/tep/'+stem+('' if lod==0 else '-lod'+str(lod))+'.glb').write_bytes(glb)
print('triangles',triangles,'size',len(glb))
