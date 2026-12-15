"""Terminalia catappa. Metres, z up. python3 bang.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(3) or lod not in range(3):raise SystemExit('python bang.py [0..2] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['bang-non', 'bang-truong-thanh', 'bang-la-do']
stem=ids[var];dry=var==2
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
 if name in ('Trunk','Boughs','Roots','Leaves') and lod==0:
  if UV is None:UV=np.stack([V[:,0]*.47-V[:,1]*.37,V[:,2]*.36+V[:,1]*.11],1)
  if name!="Leaves":UV=np.asarray(UV)*[.468,1]+[.516,0]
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
 if name in ('Twigs','Fruit'):
  K=(len(P)-1)*n
  cap=[[K+j,K+(j+1)%n,K+n] for j in range(n)]
  emit(name,np.vstack([v.reshape(-1,3),P[-1]]),np.vstack((rings(len(P),n),cap)),c,np.vstack([normal.reshape(-1,3),W[-1]]))
 else:emit(name,v,rings(len(P),n),c,normal)
def mix(a,b,t):return a*(1-t)+b*t
def quilt(r,n):
 off=np.arange((r-1)*n)
 off=off[off%n<n-1]
 return np.stack([off,off+1,off+n,off+1,off+n+1,off+n],1).reshape(-1,3)
def wood(P,W,name='Boughs',n=9,main=False):
 # Keep original attachment points while inserting smooth sections between them.
 P=np.array(P);W=np.array(W)
 m=max(3,[n,round(n*.64),round(n*.37)][lod])
 roots=name=='Roots'
 d=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()]
 if lod==0 and (main or roots) and len(P)>4:
  amount=2
  steps=np.interp(np.arange((len(P)-1)*amount+1)/amount,np.arange(len(P)),d)
  P=CubicSpline(d,P,bc_type='natural')(steps)
  W=PchipInterpolator(d,W)(steps)
  d=steps
 if main and lod<2 and len(P)>5:
  # Add rings near the bark. Preserve branch centreline interpolation at the join.
  Rb=rad(P[0,2]/H)
  k=min(d[-1]*.39,Rb/max(.45,np.linalg.norm(unit(P[1]-P[0])[:2])))
  samp=np.unique(np.r_[d,0,k*.776,k*.96,k*1.16,k*1.47])
  W=PchipInterpolator(d,W)(samp)
  P=CubicSpline(d,P,bc_type='natural')(samp)
  lip=np.exp(-((samp-k*.84)/(.41*k))**2)
  W*=1+.26*lip
  d=samp
 K=len(P)
 E=norm(np.gradient(P,axis=0))
 U=[]
 side=unit(np.cross(E[0],Z if abs(E[0,2])<.96 else Y))
 for e in E:
  side=unit(side-(side@e)*e);U.append(side)
 U=np.array(U);T=np.cross(E,U)
 a=np.linspace(0,tau,m+1)
 D=U[:,None,:]*np.cos(a)[None,:,None]+T[:,None,:]*np.sin(a)[None,:,None]
 t=(d/d[-1])[:,None]
 wave=np.sin(a*4+4*t+P[0,0])*.042+np.sin(a*7-3*t)*.032
 if roots:
  D[:,:,2]*=1.07
  wave+=.086*np.cos(a*3+6*t)
 if main:
  # Broaden the lower lip of the collar, then let it flow into the limb.
  ramp=np.exp(-(t/.168)**2)
  D[:,:,2]*=1+ramp*(.41-.29*D[:,:,2])
  wave+=.065*ramp*np.sin(5*a+t*3)
 V=P[:,None,:]+D*W[:,None,None]*(1+wave[:,:,None])
 B=V[:,:-1]
 N=norm(np.cross(np.roll(B,-1,axis=1)-np.roll(B,1,axis=1),np.gradient(B,axis=0)))
 N=np.concatenate((N,N[:,:1]),1)
 if main:
  axisP=np.array([axis(max(0,p[2]/H)) for p in P])
  off=V-axisP[:,None,:]
  delta=off[:,:,2:]
  off-=np.gradient(axisP,axis=0)[:,None,:]*delta/np.maximum(.00001,np.gradient(axisP,axis=0)[:,None,2:])
  off[:,:,2]=0
  radial=norm(off)
  distance=np.linalg.norm(off,axis=2,keepdims=True)
  radius0=rad(P[0,2]/H)
  blend=np.clip((1.49-distance/radius0)/.556,0,.954)
  radial=norm(radial-E[0]*.04)
  N=norm(mix(N,radial,blend**1.24))
 if roots:
  outward=norm(V*np.array([1,1,0]))
  contact=np.clip(1.2-t*2.51,0,.914)
  N=norm(mix(N,outward,contact[:,:,None]))
 C=bark*(.96+wave[:,:,None]*1.19+N[:,:,2:]*.115)
 if aged or roots:
  patch=np.clip(.54+.42*np.sin(V[:,:,0]*4.2+V[:,:,1]*2.6+V[:,:,2]*1.9)+.22*np.cos(6*a+14*t),0,1)
  C=mix(C,rgb(0x5a6931),patch[:,:,None]*np.maximum(N[:,:,2:],0)**1.7*(.79 if roots else .59))
 C*=np.clip(.68+1.17*V[:,:,2:],.41,1)
 uv=np.stack([np.broadcast_to(a/tau,(K,m+1)),np.broadcast_to(d[:,None]/max(.74,3.92*W[0]),(K,m+1))],-1)
 emit(name,V,quilt(K,m+1),C.reshape(-1,3),N,uv)
 if name=='Boughs':
  emit(name,np.vstack([V[-1,:m],P[-1]]),[[k,(k+1)%m,m] for k in range(m)],bark*.94,np.tile(E[-1],(m+1,1)))
# Healed branch scars. The dark centre is set into a raised irregular lip.
def scar(a,t,sz):
 radial=vec(a);ac=vec(a+pi/2)
 m=16 if not lod else 9
 angles=np.arange(m)*tau/m
 points=[];colors=[];ns=[]
 for frac,rise,col in [(1.17,-.081,.68),(1.,.128,1.07),(.84,.181,1.34),(.7,.137,.72),(.56,.092,.5),(.37,.108,.73),(.003,.066,.45)]:
  h=1.38+.44*sin(12*a+4*t)
  z=t*H+sz*frac*h*np.sin(angles)*(1+.149*np.sin(3*angles+a))
  delta=a+sz*frac*(np.cos(angles)+.31*np.sin(angles)+.108*np.sin(4*angles+t)) / rad(t)
  for zz,aa in zip(z,delta):
   dist=shape(np.array([aa]),zz)[0][0]*rad(zz/H)
   points.append(axis(zz/H)+vec(aa)*(dist+sz*(rise+.027*sin(zz*12+3*aa))))
   colors.append(bark*col)
   ns.append(unit(radial+Z*((zz-t*H)/sz)*.38+ac*(aa-a)))
 emit('Trunk',points,rings(7,m),colors,ns)
from scipy.interpolate import PchipInterpolator,CubicSpline
H=[2.78,8.16,7.22][var]
r=[.071,.297,.558][var]
idx=var
aged=var==2
S=[.61,1,1.04][var]
bark=rgb([0x83765B,0x74624E,0x665442][var])
profile=[
 [(0,0),(.018,.025),(-.055,.016),(-.062,.061),(.019,.086),(.056,.023)],
 [(0,0),(.071,-.043),(.044,.056),(.215,.125),(.138,.047),(.35,.19)],
 [(0,0),(-.184,.12),(-.65,.315),(-.43,.25),(.32,.039),(.65,-.31)]][var]
curve=CubicSpline(np.linspace(0,1,len(profile)),profile,bc_type='natural')
seed(4121+var)
nr=[5,7,9][var]
roots=[(j*tau/nr+R(-.19,.19),R(.76,1.23),R(-1,1)) for j in range(nr)]
def axis(t):return pt(*curve(max(t,0)),t*H)
def rad(t):
 return r*np.interp(t,[0,.041,.159,.37,.64,.81,.94,1],[1.283,1.107,.982,.866,.624,.419,.184,.043])*(1+.028*sin(t*22+idx))
def shape(a,z):
 t=z/H
 u=a-.135*sin(6*t)-.067*z
 furrow=(.5+.5*np.sin(u*13+.49*np.sin(u*6+z*1.64)))**4
 f=1+.054*np.sin(6*u)+.029*np.cos(11*u+z)+.016*np.sin(19*a+1.25*z)-.046*furrow
 for angle,length,twist in roots:
  delta=a-angle-.099*sin(z*2+angle)*twist
  f=f+.697*length*np.maximum(0,1-max(0,z)/(r*3.96))**2.21*np.exp((np.cos(delta)-1)*29)
 return f,furrow

def trunk_grid(V,C,uv,ends=None):
 V=np.asarray(V);B=V[:,:-1]
 N=norm(np.cross(np.roll(B,-1,axis=1)-np.roll(B,1,axis=1),np.gradient(B,axis=0)))
 if ends is not None:N[0]=ends
 N=np.concatenate([N,N[:,:1]],1)
 emit('Trunk',V,quilt(len(V),V.shape[1]),np.vstack(C),N,uv)
 return N

def rootwood(R0):
 for j,(a,length,twist) in enumerate(roots):
  seed(746+var*305+j*23)
  span=length*R0*(4.69 if aged else 4.25)
  D=vec(a);V=vec(a+pi/2)
  curl=twist*R(.678,1.19)
  swing=R(-.488,.467)
  points=[]
  for u,z in [(.07,1.21),(.216,.804),(.345,.51),(.46,.322),(.603,.187),(.71,.126),(.813,.014),(.937,-.185),(1.07,-.36)]:
   w=u*(.39*sin(6.7*u)+.153*sin(13.6*u+j))*curl+swing*u*u
   points.append(D*span*u+V*R0*w+Z*R0*(z+.054*sin(u*12+a)*u))
  W=R0*np.array([.568,.434,.36,.31,.218,.181,.123,.081,.025])*R(.823,1.139)
  keep=[0,3,5,8] if lod==2 else [0,2,3,4,6,7,8] if lod else range(9)
  wood(np.array(points)[keep],W[list(keep)],'Roots',9)
  if lod==2:continue
  for k in ([4,6] if not lod and j%3 else [4]):
   q=points[k];side=1 if (k==4)^(j%2==0) else -1
   d=vec(a+side*R(.477,1.13))
   reach=R(.861,1.488)*R0
   p=q+d*reach*.45-Z*R0*(.093 if k==4 else .043)
   f=q+d*reach*.881+V*R0*.173*side
   f[2]=R0*R(-.055,.011)
   wood([q,p,f,f+d*reach*.43-Z*R0*.23],R0*np.array([.163,.112,.071,.014])*(1 if k==4 else .675),'Roots',6)
   if not lod and k==4:
    rod('Roots',[p,p+V*R0*side*.323-Z*.095*R0,p+V*side*R0*.806-Z*.24*R0],[.074*R0,.038*R0,.008*R0],bark*.73,5)

def woodcolor(a,z,F,t):
 v=bark*(1-.194*F+.049*np.sin(a*7+.71*z)+.063*np.cos(5*a+z))[:,None]
 v=mix(v,rgb(0xA48A63),.438*t**.91)
 moss=np.clip(.224+.233*np.cos(a*3-.9*z)+.14*np.cos(14*a+4*z)+.373*np.sin(5*z+2*a),0,1)
 v=mix(v,rgb(0x586834),moss[:,None]*(.954 if aged else .654)*exp(-z*.81))
 return v*np.clip(.729+.53*z,.57,1.013)

def trunk():
 m=([24,12,6] if not var else [54,26,10] if aged else [38,18,8])[lod]
 a=np.linspace(0,tau,m+1)
 D=np.stack([np.cos(a),np.sin(a),a*0],1)
 heights=np.unique(np.r_[np.linspace(-.042,r*2.748,[10,6,3][lod]),np.linspace(0,H,[36,19,10][lod])])
 V=[];C=[];uv=[]
 for z in heights:
  t=max(0,z/H)
  f,F=shape(a,z)
  V.append(axis(z/H)+D*f[:,None]*rad(t))
  C.append(woodcolor(a,z,F,t))
  uv.append(np.stack([a/tau,z*.52+.026*np.sin(6*a+z)],1))
 trunk_grid(V,C,uv)
 emit('Trunk',np.vstack([V[-1][:m],axis(1)]),[[k,(k+1)%m,m] for k in range(m)],bark,np.tile(Z,(m+1,1)))
 if lod==0:
  for j in range([2,5,7][var]):
   seed(idx*43+j+768)
   scar(-1.74+j*2.41+R(-.34,.26),R(.086,.368),r*R(.111,.226))
 rootwood(r)
trunk()
def quality(a,b,c):return (a,b,c)[lod]
# Each tier specifies height, radial spread, number of scaffold limbs and phase.
levels=[
 [(.35,1.15,5,.43),(.64,.854,4,1.06),(.864,.462,3,.37)],
 [(.31,4.104,7,.172),(.552,3.674,6,.73),(.771,2.846,6,.272),(.942,1.625,5,.91)],
 [(.302,5.294,6,.064),(.517,4.666,6,.618),(.719,4.12,5,.922),(.913,2.992,5,.24)]
][var]
# Leaf buds are saved separately, so coarser levels keep the same branching pattern.
buds=[]
def add(p,a,key,depth,growth=1):
 buds.append((p,a,key,depth,growth))
def tip(points,size):
 n=quality(5,3,3)
 rod('Twigs',points,np.linspace(1.,.37,len(points))*size,bark*1.04,n)
def frame():
 for layer,(h,reach,count,phase) in enumerate(levels):
  for j in range(count):
   key=15342*var+861*layer+27*j+201
   seed(key)
   a=phase+tau*j/count+R(-.166,.166)
   t=min(.977,h+R(-.027,.024))
   D=vec(a);B=vec(a+pi/2)
   L=reach*R(.84,1.135)
   if aged:L*=1+.084*cos(2*a+.56)
   if aged and layer==0 and j==3:L*=.863
   p=axis(t)
   thick=rad(t)*R(.445,.613)
   if h>.82:thick*=1.24
   sweep=R(-.197,.196)
   rise=L*R(.116,.205)+(.084 if not var else .201)
   if aged:rise+=R(.01,.104)*L
   if var==1:rise*=.819
   # Outward branch with an upturned shoulder and a slightly sagging outer reach.
   def line(x):
    z=rise*(.67*(1-exp(-6*x))+.33*x**3)+L*(.041*sin(6*x)+.021*sin(14*x+a)*x)
    y=L*(sweep*x*x+.043*sin(8*x+j)*x)
    return p+D*L*x+B*y+Z*z
   samples=np.array([0,.082,.173,.276,.395,.507,.627,.743,.865,.945,1.])
   radii=thick*np.array([1.06,.949,.844,.708,.643,.543,.469,.343,.236,.142,.094])
   keep=list(range(len(samples)))
   wood([line(samples[ii]) for ii in keep],radii[keep],n=9 if var else 7,main=True)
   add(line(1),a,key*100,.84,1.07)
   # Fine side fans are rooted on a ring of the parent branch. Their leaf crowns
   # turn upwards while their endpoints alternate on either side of the limb.
   joints=[3,4,5,6,7,8,9] if L>2.2 else [4,5,7,8,9] if L>1.24 else [5,7,8]
   for ix,k in enumerate(joints):
    seed(key*100+ix+36)
    side=1 if (j+ix)%2 else -1
    start=line(samples[k])
    ang=a+side*R(.675,1.216)
    d=vec(ang);b=vec(ang+pi/2)
    span=L*(1.05-.61*samples[k])*R(.367,.585)
    if not var:span*=.83
    drag=R(-.14,.14)
    lift=R(.143,.337)*span+S*R(.041,.236)
    path=[start]+[start+d*span*x+Z*lift*(x+.135*sin(2*pi*x))+b*span*(drag*x*x+.046*sin(pi*x)) for x in [.26,.561,.806,1.]]
    base=min(radii[k]*.754,max(.009*S,.044*span))
    width=np.array([1.16,.833,.541,.313,.18])*base
    if lod==2:tip([path[0],path[1],path[2],path[4]],base*.95)
    elif base>.034:wood(path,width,'Boughs',6)
    else:rod('Twigs',path,width,bark*1.04,quality(5,4,3))
    add(path[-1],ang,key*100+1+ix,samples[k],R(.936,1.12))
    amount=2 if span>1.111 else 1 if span>.543 else 0
    if not var:amount=1 if span>.222 else 0
    for q in range(amount):
     seed(key*1000+ix*43+q+4)
     angle2=ang+(-1 if (q+j)%2 else 1)*R(.765,1.273)
     d2=vec(angle2);o=path[2 if amount==1 else 1+q]
     l=R(.44,.75)*span*(1-.18*q)
     if not var:l*=.766
     f=o+d2*l+Z*R(.18,.531)*l
     mid=mix(o,f,.52)-Z*l*.053+vec(angle2+1.57)*l*.064
     tip([o,f] if lod==2 else [o,mid,f],min(base*.49,.024*S))
     add(f,angle2,key*1000+ix*43+q+4,samples[k],R(.776,.99))
   if L>1.4:
    for k in ([4,7] if L>2.45 else [5]):
     seed(key*100+63+k)
     ang=a+R(-.8,.8)
     start=line(samples[k])
     f=start+Z*R(.32,.659)*S+vec(ang)*R(.14,.406)*S
     tip([start,mix(start,f,.65)+D*.033,f],.025*S)
     add(f,ang,key*100+63+k,samples[k],.87)
   if aged and layer<3 and j%2==0:
    point=line(samples[5])
    d=vec(a+.9)
    end=point+d*.409-Z*.191
    wood([point,point+d*.276-Z*.22,end],[.103,.069,.053],n=8)
    rod('Boughs',[end-.008*d,end+.015*d],[.054,.002],rgb(0xAC885C),7)
 for k in range([3,7,8][var]):
  seed(993+k)
  a=k*2.4
  p=axis(.947)
  f=axis(1)+vec(a)*R(.35,.823)*S+Z*R(.136,.433)*S
  tip([p,mix(p,f,.56)+vec(a)*.113*S,f],.027*S)
  add(f,a,11302+k,.885,1.1)
 add(axis(1),-.38,18931,1,1.2)
frame()
print('leaf clusters',len(buds))
# Complete obovate leaves with a narrow base, rounded shoulders and a short tip.
# Templates are shared by all leaves at one level, with individual curvature.
def template(q):
 profiles=[[(0,.018),(.162,.211),(.48,.855),(.765,1),(.918,.728),(1,.029)],
           [(0,.046),(.602,1),(1,.227)]]
 if q>0:
  if q==1:
   x=np.array([0,.37,.695,.91,1,.91,.695,.37,.55])
   w=np.array([0,-.665,-1,-.713,0,.713,1,.665,0])
   faces=[[8,(i+1)%8,i] for i in range(8)]
  else:
   x=np.array([0,.63,.949,.949,.63])
   w=np.array([0,-1,-.53,.53,1])
   faces=[[0,2,1],[0,3,2],[0,4,3]]
  return x,w,np.sign(w),np.array(faces)
 prof=profiles[q]
 xs=np.repeat([u for u,w in prof],3)
 side=np.tile([-1.,0,1],len(prof))
 w=np.repeat([w for u,w in prof],3)*side
 return xs,w,side,quilt(len(prof),3)[:,::-1]
cache=[template(i) for i in range(3)]
def leaf(p,a,L,c,tilt,roll,bend,slant,q=None,name='Leaves'):
 u,w,side,faces=cache[lod if q is None else q]
 d=vec(a);b=vec(a+pi/2)
 along=d*cos(tilt)+Z*sin(tilt)
 v=Z*cos(tilt)-d*sin(tilt)
 normal=v*cos(roll)-b*sin(roll)
 across=b*cos(roll)+v*sin(roll)
 wide=.298*(1+.092*sin(21*a))*(1 if lod<2 else 1.19)
 depth=(.067*np.sin(u*pi)-bend*u**2)-.051*abs(w)+.043*w*u
 points=p+L*(np.outer(u,along)+np.outer(wide*w+slant*u*u,across)+np.outer(depth,normal))
 if name=='Litter':points[:,2]+=.001-points[:,2].min()
 shade=(.7+.32*np.sin(u*1.998)+.056*side+.067*(side==0))[:,None]
 colors=c*shade
 if lod==0 and name=='Leaves':
  colors=mix(colors,rgb(0xCBCE75),(.123*(side==0))[:,None])
 base=normal+.278*Z
 normals=norm(base+np.outer(2*bend*u-.183*np.cos(pi*u),along)+np.outer(.256*side-.134*u,across))
 uv=np.stack([.25+.237*side,.015+.97*u],1)
 emit(name,points,faces,colors,normals,uv)
def colors(p,key,depth):
 seed(key+5661)
 if var==2:
  patch=.473*sin(p[0]*1.06+p[1]*.686)+.32*sin(p[2]*2.43+p[1])+.231*R(-1,1)
  pal=([0x5B792F,0x898027,0x4C7138] if patch<-.417 else [0xD18D29,0xD4A437,0xBC6925] if patch<-.093 else [0xBB371D,0xB8351E,0xC75524] if patch<.32 else [0xA32921,0x932325,0xBB3722])
 else:
  pal=([0x6EA13C,0x659B36,0x53913A,0x468344] if not var else [0x3A7738,0x4E8834,0x317344,0x426F2D,0x638635])
 return rgb(pick(pal))*(.77+.148*depth+.174*p[2]/H)*R(.91,1.134)
def nut(o,d,length,color):
 # Flattened, almond-shaped drupes with a raised ridge on each side.
 n=quality(8,5,4)
 broad=unit(np.cross(d,X if abs(d[0])<.8 else Y))
 narrow=np.cross(d,broad)
 theta=np.arange(n)*tau/n
 ring=np.outer(np.cos(theta),broad)*.344+np.outer(np.sin(theta),narrow)*.224
 ring*=1+.127*np.cos(theta[:,None])**10
 ts=np.array([0,.14,.36,.64,.828,.956,1] if not lod else [0,.29,.689,1])
 prof=np.array([.123,.592,.934,1,.793,.33,.021] if not lod else [.137,.877,.981,.077])
 V=o+length*(ts[:,None,None]*d+ring[None,:,:]*prof[:,None,None])
 C=color*(.68+.35*np.sin(ts*pi)+.11*ts)[:,None,None]*(.907+.124*np.cos(2*theta))[None,:,None]
 if o[2]<.18:V[:,:,2]+=.001-V[:,:,2].min()
 emit('Fruit',V,rings(len(ts),n),C.reshape(-1,3))
 for line,normal in [(0,-d),(-1,d)]:
  face=[[k,(k+1)%n,n] for k in range(n)]
  if not line:face=[x[::-1] for x in face]
  emit('Fruit',np.vstack((V[line],V[line].mean(0))),face,color*.702,np.tile(normal,(n+1,1)))
def fruits(p,a,k):
 seed(818+k)
 u=vec(a)
 base=p+u*.047-Z*.172
 rod('Fruit',[p,base],[.015,.01],rgb(0x857234),quality(6,4,3))
 for i in range(2 if k%3 else 1):
  d=vec(a+1.42+i*pi)
  q=base+d*.065-Z*.062
  rod('Fruit',[base,q],[.009,.006],rgb(0x79813B),quality(5,3,3))
  nut(q,unit(d*.343-Z),R(.16,.216),rgb(pick([0xB1B93E,0xE9AE36,0xB6BA4C,0xF2C349,0xAAD144])))
def foliage():
 for j,(p,a,key,dep,growth) in enumerate(buds):
  color=colors(p,key,dep)
  seed(key*77)
  length=[.323,.519,.563][var]*growth*R(.887,1.107)
  count=[9,9,8][var]+int(R(-1.9,2.41))
  if aged and j%8==1:count-=3
  n=[count,max(4,round(.549*count)),4 if not var else 3][lod]
  for i in range(n):
   u=i/(n-1)
   direction=a+i*2.39996+R(-.24,.24)
   pitch=-.324+.998*u**1.35+R(-.172,.194)
   if lod==2:pitch=R(-.27,.36)
   hue=mix(color,rgb(0xBD6524 if aged else 0x9ABD47),.49*u**4)*R(.858,1.129)
   if aged and R(0,1)<.13:hue=rgb(pick([0xCC5824,0xD58F28,0xA2371C,0x827227]))
   if not aged and R(0,1)<.022:hue=rgb(0xACA039)
   length_i=length*(1.046-.204*u**3)*R(.863,1.158)*quality(1.,1.135,1.26)
   leaf(p,direction,length_i,hue,pitch,R(-.635,.635),R(.051,.28),R(-.115,.115))
  if not lod and j%5==0 and not aged:
   for k in range(2):
    leaf(p,a+k*2.6,length*(.44+.111*k),rgb([0xB2C64B,0xA1B341][k]),1.31-.25*k,.23,.182,.022)
  if var and lod<2 and j%[1,14,23][var]==3:fruits(p,a,key)
foliage()
if lod<2:
 R0=r
 for j in range([14,19,22,32,24][var]):
  seed(1991+var+j*95)
  a=R(0,tau)
  origin=vec(a)*R0*R(2.061,4.27)-Z*.009
  for i in range(int(R(4,10)) if not lod else 3):
   u=vec(R(0,tau));v=np.cross(Z,u);h=R(.107,.314)*S
   foot=origin+u*R(.012,.128)*S
   w=h*R(.038,.088)
   tip=foot+h*(u*R(.458,.952)+Z*R(.42,1.14))
   mid=mix(foot,tip,.44)+Z*h*.29
   tone=rgb(pick([0x757f31,0x596715,0x526236,0xa2843c,0x8c8234]))
   emit('Grass',[foot-v*w*.53,foot+v*w*.53,mid-v*w,mid+v*w,tip],[(0,1,3),(3,2,0),(2,3,4)],[tone*.35,tone*.35,tone*.78,tone,tone*1.34])
 for k in range([8,27,97][var] if not lod else [4,13,39][var]):
  seed(851+var*111+k)
  p=vec(R(0,tau))*R(max(.153,1.65*r),[.654,2.18,4.55][var])+Z*.017
  hue=rgb(pick([0xAE5329,0xC38B34,0xBA4326,0xD89029,0x7C502C,0x906533]))
  leaf(p,R(0,tau),S*R(.196,.374),hue,.013,R(-.039,.039),R(-.062,.003),.026,1 if not lod else 2,'Litter')
 if var:
  for k in range(4):
   seed(87+var*22+k)
   p=vec(-.837-1.444*k)*r*R(3.56,5.06)+Z*.055
   nut(p,vec(R(0,tau)),R(.157,.208),rgb(pick([0xA9822F,0x926033,0xDB9D32])))
g=dict(asset=dict(version='2.0',generator='Lac Viet / Bang Viet V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
g['extras']={'clusters':len(buds),'leafTriangles':quality(20,8,3)}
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
def atlas():
 from scipy.ndimage import map_coordinates
 import zlib
 n=512
 v,u=np.mgrid[:n,:n]/n
 rg=np.random.default_rng(28173+var)
 def noise(x,y,uv=u):
  return map_coordinates(rg.normal(size=(y,x)),[v*y,uv*x],order=3,mode='grid-wrap')
 drift=u+.021*noise(4,3)+.009*noise(9,7)+.002*noise(29,15)
 cracks=abs(noise(25,8,drift)+.22*noise(41,15,drift))
 # Tiled bark plates and broken transverse seams.
 seams=abs(noise(10,27,drift)+.23*noise(17,31,drift))
 # Periodic, warped Voronoi plates. Shade ridges and lifting edges at two scales.
 def plates(xn,yn):
  from scipy.spatial import cKDTree
  origins=np.mgrid[0:yn,0:xn].reshape(2,-1).T+rg.uniform(.11,.91,(xn*yn,2))
  query=np.stack([(v+.012*noise(9,5))%1*yn,(drift+.009*noise(17,14))%1*xn],2)
  dist,index=cKDTree(origins,boxsize=(yn,xn)).query(query,k=2)
  return dist[:,:,1]-dist[:,:,0],rg.uniform(-.094,.053,xn*yn)[index[:,:,0]]
 gap,plate=plates(18,8)
 tiny,grain=plates(38,19)
 cracks=np.minimum(gap*1.317,.84*cracks+.12*tiny)
 height=np.clip(cracks*2.68,0,1)
 pore=noise(143,26,drift)+.38*noise(66,8,drift)
 lichen=np.clip(noise(7,6)+.56*noise(28,25)+.22*pore-1.19,0,1)
 light=.79+.18*height+.06*noise(16,6,drift)+.039*pore+.03*noise(256,201)+.19*(np.roll(height,2,1)-np.roll(height,-2,1))
 light+=plate+grain*.41-.155*np.exp(-cracks*13)-.111*np.exp(-tiny*18)+.09*np.exp(-abs(gap-.106)*21)
 light-=.06*np.exp(-seams*8)
 light=np.clip(light,.242,1.18)
 if var==0:light=.61+.39*light
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 # Leaf on the left half. The right half contains bark.
 x=abs(u*4-1)
 y=(v-.015)/.97
 arcs=7.35*(y-.107*x-.068*x*x+.006*noise(4,8))
 ridge=np.exp(-((arcs-np.rint(arcs))/.067)**2)
 rib=np.exp(-(x/(.017+.023*(1-y)))**2)
 spot=np.clip(noise(38,79)+.49*noise(14,11)-1.73,0,1)
 blade=.863+.029*noise(7,18)+.022*noise(65,119)+.036*np.sin(arcs*tau)+.149*ridge-.21*spot
 blade=blade*(1-rib)+1.03*rib
 img=np.where((u<.5)[:,:,None],blade[:,:,None]*[1.,1.,.987],img)
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if not lod:
 packed=atlas()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo va gan la')]
 g['textures']=[dict(source=0)]
 g['bufferViews'].append(dict(buffer=0,byteOffset=0,byteLength=len(packed)))
 data.extend(packed)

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
  col*=np.clip(1+nor[:,1:2]*.045,.92,1.08)

 colors=np.clip(np.rint((np.clip(col/255,0,1)**2.2)*255),0,255)
 attrs=dict(POSITION=acc(pos,'<f4','VEC3',5126,bounds=True),NORMAL=acc(norm(nor),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((colors,np.full(len(colors),255))),'u1','VEC4',5121,True))
 index=acc(f,'<u4','SCALAR',5125) if len(pos)>65535 else acc(f,'<u2','SCALAR',5123)
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if name=='Fruit':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.64
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .93
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=i)]))
 triangles+=len(f)//3
 print(name,len(f)//3,np.round(pos.min(0),1),np.round(pos.max(0),1))
while len(data)%4:data.append(0)
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
pathlib.Path('patch/thu-vien-3d/tep/'+stem+('' if lod==0 else '-lod'+str(lod))+'.glb').write_bytes(glb)
print('triangles',triangles,'size',len(glb))
