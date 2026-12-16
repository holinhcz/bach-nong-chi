"""Hopea odorata. Metres, z up. python3 sao_den.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(3) or lod not in range(3):raise SystemExit('python sao_den.py [0..2] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['sao-non','sao-truong-thanh','sao-co-thu']
stem=ids[var];dry=var<2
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
 if name=="Leaves" or (name in ("Trunk","Boughs","Roots","AirRoots","Deadwood") and lod<2):
  if UV is None:UV=np.stack([.5+.46*np.sin(1.5*V[:,0]-V[:,1]*1.37),V[:,2]*.36+V[:,1]*.11],1)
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
 if name in ('Twigs','Fruit','Deadwood'):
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
 if lod==0 and (main or roots or (not roots and W[0]>.051)) and len(P)>4:
  amount=2 if main or roots or W[0]>.051 else 1
  steps=np.interp(np.arange((len(P)-1)*amount+1)/amount,np.arange(len(P)),d)
  P=CubicSpline(d,P,bc_type='natural')(steps)
  W=PchipInterpolator(d,W)(steps)
  d=steps
 if not main and not roots and lod<2:
  W[:2]*=[1.24,1.05]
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
  D[:,:,2]*=1.06-.34*t
  wave+=.086*np.cos(a*3+6*t)
 if main:
  # Seat the first ring fully inside the trunk. Follow the tangent out of the fork.
  k0=rad(P[0,2]/H)
  W*=.48+.52*np.clip(d/(1.12*k0),0,1)**.78
  # Broaden the lower lip of the collar, then let it flow into the limb.
  ramp=np.exp(-(t/.168)**2)
  D[:,:,2]*=1+ramp*(.218-.167*D[:,:,2])
  wave+=.065*ramp*np.sin(5*a+t*3)
 V=P[:,None,:]+D*W[:,None,None]*(1+wave[:,:,None])
 B=V[:,:-1]
 N=norm(np.cross(np.roll(B,-1,axis=1)-np.roll(B,1,axis=1),np.gradient(B,axis=0)))
 N=np.concatenate((N,N[:,:1]),1)
 if roots:
  outward=norm(V*np.array([1,1,0]))
  contact=np.clip(1.2-t*2.43,0,.954)
  N=norm(mix(N,outward,contact[:,:,None]))
 C=bark*(.96+wave[:,:,None]*1.19+N[:,:,2:]*.115)
 if aged or roots:
  patch=np.clip(.54+.42*np.sin(V[:,:,0]*4.2+V[:,:,1]*2.6+V[:,:,2]*1.9)+.22*np.cos(6*a+14*t),0,1)
  C=mix(C,rgb(0x5a6931),patch[:,:,None]*np.maximum(N[:,:,2:],0)**1.7*(.49 if roots else .31))
 C*=np.clip(.68+1.17*V[:,:,2:],.41,1)
 uv=np.stack([np.broadcast_to(a/tau,(K,m+1)),np.broadcast_to(d[:,None]/max(.74,3.92*W[0]),(K,m+1))],-1)
 emit(name,V,quilt(K,m+1),C.reshape(-1,3),N,uv)
 if name=='Boughs':
  emit(name,np.vstack([V[-1,:m],P[-1]]),[[k,(k+1)%m,m] for k in range(m)],bark*.94,np.tile(E[-1],(m+1,1)))
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.ndimage import map_coordinates,gaussian_filter
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D,vtkQuadricDecimation,vtkWindowedSincPolyDataFilter
from vtkmodules.util.numpy_support import numpy_to_vtk,vtk_to_numpy
def quality(a,b,c):return (a,b,c)[lod]
aged=var>0
H=[10.85,21.68,26.9][var]
r=[.233,.503,.949][var]
S=size=[.848,1.368,1.67][var]
bark=rgb([0x897661,0x7a6957,0x6b5a4a][var])
guide=[
 [(0,0),(.055,-.037),(.161,-.041),(.14,-.02),(.056,.025),(-.07,.1),(-.143,.05),(-.055,.033),(.084,-.105)],
 [(0,0),(-.073,.03),(-.118,.1),(-.12,.07),(-.07,-.03),(.11,-.046),(.23,-.035),(.26,.091),(.428,.19)],
 [(0,0),(-.15,.09),(-.32,.12),(-.397,.04),(-.18,.14),(.299,.207),(1.128,.347),(1.754,.072),(2.085,-.061)]
][var]
curve=CubicSpline(np.linspace(0,1,9),guide,bc_type='natural')
rad=PchipInterpolator([0,.05,.155,.4,.54,.62,.76,.88,1],r*np.array([1.57,1.14,1.025,.921,.854,.773,.547,.35,.095]))
def axis(t):return pt(*curve(t),t*H)
step=quality(.029,.044,.054)*size
extent=[3.32,5.23,7.24][var]
origin=pt(-extent,-extent,-.53*size)
dims=np.ceil((pt(extent,extent,H+.74*size)-origin)/step).astype(int)
field=np.full(tuple(dims),.83,'f')
def graft(path,width,blend=.08,stretch=(1,1,1),carve=False):
 path=np.array(path);width=np.array(width)
 dist=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
 if len(path)>2:
  u=np.unique(np.r_[dist,np.linspace(0,dist[-1],max(3,ceil(dist[-1]/.235)))])
  path=CubicSpline(dist,path,bc_type='natural')(u)
  width=PchipInterpolator(dist,width)(u)
 stretch=np.asarray(stretch)
 pad=(max(width)+blend+.12)*stretch
 lo=np.maximum(0,np.floor((path.min(0)-pad-origin)/step).astype(int))
 hi=np.minimum(dims,np.ceil((path.max(0)+pad-origin)/step).astype(int))
 sl=tuple(slice(a,b) for a,b in zip(lo,hi))
 Q=field[sl];A=np.full_like(Q,.75)
 for p,q,s,t in zip(path,path[1:],width,width[1:]):
  margin=(max(s,t)+blend+.09)*stretch
  a=np.maximum(np.floor((np.minimum(p,q)-margin-origin)/step).astype(int),lo)
  b=np.minimum(np.ceil((np.maximum(p,q)+margin-origin)/step).astype(int),hi)
  if (b<=a).any():continue
  region=A[tuple(slice(i,j) for i,j in zip(a-lo,b-lo))]
  x,y,z=[((np.arange(a[i],b[i],dtype='f')*step+float(origin[i]-p[i]))/float(stretch[i])).reshape([(-1 if i==j else 1) for j in range(3)]) for i in range(3)]
  D=(q-p)/stretch
  dx,dy,dz=map(float,D)
  rr=x*x+y*y+z*z;dot=dx*x+dy*y+dz*z
  L2=float(D@D);dr=float(t-s)
  off=np.sqrt(np.maximum(0,rr-dot*dot/L2))
  u=np.clip((dot+dr*off/sqrt(max(.03,1-dr*dr/L2)))/L2,0,1)
  f=np.sqrt(np.maximum(0,rr+u*(u*L2-2*dot)))-(float(s)+dr*u)
  np.minimum(region,f,out=region)
 if carve:A=-A
 edge=np.maximum(0,blend-abs(A-Q))**2/(4*blend)
 Q[:]=np.maximum(Q,A)+edge if carve else np.minimum(Q,A)-edge
# Irregular load-bearing buttresses: wet grooves, high shoulders and buried ends.
def flare(a,reach,h,idx):
 rn=random.Random(1511+11*idx+var*79).uniform
 u=vec(a);v=vec(a+pi/2)
 amp=rn(-.223,.219)
 w=rn(.79,1.17)*(.79 if idx%3==1 else 1.05)
 reach*=.74 if idx%3==1 else 1.09 if idx%3==0 else .966
 def loc(t,z):
  bend=amp*t*sin(t*5.2)+.036*t*sin(t*12+idx)
  return u*reach*t+v*reach*bend+Z*r*z
 spine=[loc(t,z) for t,z in [(.085,3.99*h),(.172,2.57*h),(.25,1.59*h),(.315,.931*h),(.42,.533*h),(.52,.298),(.655,.181),(.76,.102),(.87,.016),(.959,-.123),(1.022,-.31)]]
 graft(spine,r*w*np.array([.47,.445,.458,.508,.529,.454,.376,.295,.226,.158,.081]),.247*r,stretch=(1,1,1.25))
 # Flared high ridge and an off-axis fork merge with the collar in the distance field.
 sign=1 if idx%2 else -1
 if idx%3!=1:
  ledge=[loc(.13,4.12*h),loc(.224,2.11*h),loc(.276,1.49*h),loc(.36,1.03*h),loc(.448,.61),loc(.53,.461),loc(.648,.265)]
  graft([p+v*sign*r*.144 for p in ledge],r*w*np.array([.23,.227,.267,.296,.276,.23,.174]),.219*r)
 a1=spine[5]
 toe=unit(spine[7]-a1+Z*.191*r+v*r*sign*rn(.62,1.13))
 toe[2]=0
 q=a1+toe*r*.683
 graft([a1,q,q+toe*.58*r-Z*.149*r,q+toe*1.02*r-Z*.31*r,q+toe*r*1.26-Z*.55*r],r*w*np.array([.294,.299,.232,.164,.102]),.174*r)
 # The fine roots leave the parent below its surface and duck back into the soil.
 for j in range(1 if lod==2 else 2):
  start=spine[5 if lod==2 else 6+j]
  side=sign*(1-2*j)
  heading=unit(u+side*rn(.36,1.18)*v)
  length=r*rn(1.68,2.83)
  path=[]
  for t in [0,.14,.28,.41,.56,.73,.88,1]:
   z=r*(.078*sin(7.14*t+.18*idx)+.062*sin(12*t+j)-.147*t**3-.061*t)
   path.append(start+length*(t*heading+v*side*.074*sin(pi*t*2.83))+Z*(z-start[2])*min(t*2.1,1))
  path[-1][2]=-.211*r
  girth=r*w*(.156 if not j else .118)
  girths=girth*np.array([.44,.89,1,.917,.726,.556,.334,.069])
  if lod==2:
   keep=[0,2,4,6,7]
   path=[path[i] for i in keep]
   girths=girths[keep]
  wood(path,girths,'Roots',7)
  if not lod:
   p=path[3]
   d=heading+v*side*1.27
   wood([p,p+d*r*.202-Z*r*.024,p+d*r*.35+Z*r*.029,p+(d*.44+v*side*.211)*r-Z*r*.072,p+d*r*.621-Z*r*.226],girth*np.array([.36,.461,.29,.18,.035]),'Roots',5)
def build_trunk():
 ts=np.linspace(0,1,53)
 graft([axis(-.016)]+[axis(t) for t in ts],[r*1.53,*np.maximum(rad(ts),step*1.34)],.053*size)
 seed(963+var)
 for j,a in enumerate([[-158,-82,-27,33,134],[-170,-129,-62,2,69,102,140],[-165,-124,-78,-51,16,61,133,154]][var]):
  flare(radians(a),r*R(3.69,5.42),R(.66,1.42),j)
 # Long, shallow ridges rise from the tapered collar and fade into the bole.
 for j in range([7,11,17][var]):
  a=j*2.399+var*.43
  t=R(.19,.56)
  graft([axis(f)+vec(a+.076*sin(f*18+a))*rad(f)*(.971-.109*(f/t)**3) for f in np.linspace(.007,t,14)],np.linspace(r*.144,r*.052,14),r*.102)
 for j in range(2+var if var or lod<2 else 0):
  t=[.248,.351,.39,.192][j]+.017*var
  w=rad(t);p=axis(t);d=vec([-1.203,2.89,-.39,-2.25][j])
  graft([p+d*w*.664,p+d*w*.949+Z*w*.257,p+d*w*1.106+Z*w*.405],[w*.314,w*.253,w*.184],.098*size)
  if lod!=2:graft([p+d*w*1.44+Z*w*.48,p+d*w*1.103+Z*w*.392],[w*.235,w*.132],.034*size,carve=True)
build_trunk()
# Exposed sapling, tall avenue tree and a spreading old forest specimen.
form=[
 [(.268,-168,2.31,.465),(.308,-21,2.55,.52),(.384,93,2.07,.58),(.426,-88,2.55,.647),(.488,152,2.71,.684),(.516,28,2.16,.733),(.581,-142,2.42,.813),(.637,104,1.88,.887),(.684,-24,1.881,.844),(.736,-178,1.756,.939),(.796,54,1.31,.967),(.871,-64,1.1,1.013)],
 [(.445,163,4.631,.693),(.47,-6,4.971,.725),(.501,-98,4.632,.67),(.557,74,4.72,.737),(.574,-147,5.158,.775),(.603,-44,4.185,.798),(.645,119,4.291,.846),(.681,16,4.73,.88),(.703,-173,4.161,.862),(.743,-76,4.04,.924),(.768,67,3.95,.955),(.815,-19,3.214,.966),(.83,141,3.681,.973),(.891,-124,2.811,.997),(.914,31,1.865,1.014)],
 [(.321,178,8.26,.69),(.39,-35,7.283,.656),(.43,90,7.387,.732),(.488,-127,8.14,.764),(.509,31,8.17,.781),(.562,-84,7.181,.786),(.598,143,8.27,.855),(.64,-11,7.28,.845),(.696,-163,7.65,.883),(.714,83,6.58,.932),(.732,-51,5.781,.956),(.785,21,5.496,.923),(.801,134,6.77,.969),(.868,-115,4.932,.98),(.918,49,3.813,1.009),(.947,-175,3.417,1.014)]
][var]
if var==0:
 form[0:4]=[(.315,-153,1.69,.46),(.36,-37,2.63,.557),(.393,113,1.93,.615),(.509,-97,2.49,.646)]
 form[4]=(.538,163,2.59,.732)
if var==1:
 form[3]=(.532,69,5.641,.769)
 form[7]=(.653,21,5.18,.914)
if var==2:
 form.extend([(.476,121,6.98,.692),(.533,-13,8.91,.726),(.687,-114,7.35,.935),(.797,196,6.164,.945)])
 # A torn lateral stump, weathered lip and a second older callus.
 for t,a,scale in [(.293,-.897,.89),(.411,-2.26,.64)]:
  d=vec(a);q=axis(t);w=rad(t)
  graft([q,q+d*w*.977+Z*.237,q+d*w*1.33+Z*.454,q+d*w*1.486+Z*.712],w*scale*np.array([.471,.411,.318,.217]),.133)
  graft([q+d*w*1.66+Z*.87,q+d*w*1.395+Z*.602],[.21*scale,.113*scale],.045,carve=True)
limbs=[]
for j,(t,angle,span,h) in enumerate(form):
 seed(7579+187*j+var*712)
 a=radians(angle);D=vec(a);B=vec(a+pi/2)
 o=axis(t)
 sway=R(-.257,.26)*span
 loft=R(-.082,.08)+[.039,.154,.184][var]
 twist=R(-.098,.098)
 drift=R(.008,.053)*(-1 if j%3 else 1)
 limb=[]
 for f in np.linspace(0,1,11):
  run=span*(.523*f+.477*f**1.72)
  z=(h*H-o[2])*(.75*f+.25*f**2)+span*(loft*sin(pi*f)+drift*sin(2*pi*f))+size*.066*sin(12*f)+size*(.04+.037*var)*sin(8.71*f+j)*sin(f*pi)
  limb.append(o+D*run+Z*z+B*(sway*sin(pi*f)+span*twist*sin(2*pi*f)+size*.063*sin(11*f)))
 w=min(rad(t)*R(.54,.78),span*R(.054,.074))
 W=w*np.array([1,.925,.817,.746,.604,.565,.42,.363,.224,.113,.046])
 graft(limb[:5],np.maximum(W[:5],step*1.616),min(.181*size,w*.819))
 if w>.193:
  saddle=[o-Z*w*2.71+D*rad(t)*.8,o-Z*w*.86+D*rad(t)*.91,limb[1]-.5*w*Z,limb[2]-.46*w*Z,limb[3]]
  graft(saddle,w*np.array([.372,.589,.748,.582,.417]),.36*w)
 # Recess the first ring inside the fused fork. The second ring flares into the collar.
 socket=W[3:].copy()
 socket[0]*=.27
 wood(limb[3:],socket,n=8)
 limbs.append(limb)
# Short growth at the crown tip remains seated in all levels.
graft([axis(t) for t in [.82,.917,.97,1]],[max(rad(t),1.73*step) for t in [.82,.917,.97,1]],1.21*step)
def anchor(z,a):
 d=vec(a);p=axis(z/H)
 P=p+np.linspace(.008,extent*.94,199)[:,None]*d
 vals=map_coordinates(field,((P-origin)/step).T,order=1,mode='nearest')
 i=0
 while i<197 and vals[i+1]<0:i+=1
 return mix(P[i],P[i+1],np.clip(-vals[i]/max(1e-6,vals[i+1]-vals[i]),0,1))
def fern(z,a,scale,ix):
 R0=random.Random(4987+ix).uniform
 p=anchor(z,a)-vec(a)*(.012*scale+.004)
 # Small fibrous root mat, wet humus and hanging root hairs.
 M=random.Random(1879+ix).uniform
 d=vec(a);e=vec(a+pi/2)
 for j in range(11 if not lod else 4):
  q=p+e*scale*M(-.162,.162)+d*.081*scale
  mid=q+e*M(-.084,.084)*scale+d*.04-Z*.102*scale
  end=mid-Z*M(.071,.241)*scale+e*.044-d*.061
  rod('Fern',[p-d*.031,q,mid,end],np.array([.061,.049,.023,.002])*scale,rgb(pick([0x43351c,0x5a4a2a,0x565425,0x485526])),quality(5,3,3))
 for j in range(17 if not lod else 6):
  angle=M(0,tau)
  q=p+(e*cos(angle)+Z*sin(angle))*scale*M(.034,.164)
  rod('Fern',[p-d*.072*scale,q+d*.044*scale,q+d*.082*scale],scale*np.array([.064,.056,.008]),rgb(pick([0x53452b,0x535922,0x6a7029,0x4d5125])),4)
 for j in range(8 if not lod else 4):
  A=a+R0(-1.41,1.41)
  D=vec(A);B=vec(A+pi/2)
  spread=R0(.659,1.103)*scale
  rise=R0(.37,1.36)*scale
  curve=R0(.536,1.08)*scale
  col=mix(rgb(0x235c33),rgb(0x94bc3b),R0(.083,.89))
  def mid(t):return p+D*spread*t+B*.079*scale*sin(pi*t)+Z*(rise*t-curve*t*t)
  blade=[mid(u) for u in np.linspace(0,1,quality(12,6,4))]
  rod('Fern',blade,np.linspace(.014*scale,.0028*scale,len(blade)),col*1.19,3)
  for k in range(quality(13,6,0)):
   for sign in [-1,1]:
    t=.081+(.84*(k+(1+sign)*.132)/quality(13,7,1))
    x=np.array([np.interp(t,np.linspace(0,1,len(blade)),P) for P in np.array(blade).T]);h=sin(t*pi)**.568
    W=(.044 if not lod else .071)*scale*h
    T=unit(mid(t+.01)-x)
    E=x+scale*(B*sign*.151*h+T*(.058+.114*t)+Z*.032*h)
    V=[x,mix(x,E,.45)-W*T,mix(x,E,.59)+W*T,E,mix(x,E,.58)+Z*W*.446]
    emit('Fern',V,[(0,1,4),(0,4,2),(4,1,3),(2,4,3)],col*np.array([.64,.92,.78,1.26,1.14])[:,None])
if lod<2:
 places=[[(.183,-1.823,.262),(.253,.537,.251)],[(.345,-.53,.501),(.544,2.83,.51),(1.96,-2.037,.393)],[(.27,-1.905,.681),(.327,-.418,.559),(1.214,2.172,.774),(3.156,-1.756,.616),(5.37,.238,.77),(.639,.79,.491)]][var]
 for ix,(z,a,m) in enumerate(places):fern(z,a,m,ix)
def extract():
 from scipy.ndimage import gaussian_filter
 np.maximum(field,(-.136-origin[2]-step*np.arange(dims[2]))[None,None,:],out=field)
 gaussian_filter(field,quality(.81,.77,.67),output=field)
 # Seal thin cavities under the ground plane in the foot of the tree.
 for k in range(int((.1-origin[2])/step)+1):
  height=origin[2]+step*k
  if height<-.138:continue
  xy=np.arange(dims[0])*step+origin[0]
  d=np.hypot(xy[:,None],xy[None,:])
  cap=np.maximum(height+.052,.0+d-1.21*r)
  field[:,:,k]=np.minimum(field[:,:,k],cap)
 field[:]=np.maximum(field,(-.086-origin[2]-step*np.arange(dims[2]))[None,None,:])
 # Give each buttress a solid underside down to the soil line.
 cut=int((.75*r-origin[2])/step)
 low=field[:,:,:cut]
 extentMask=np.minimum.accumulate(low[:,:,::-1],axis=2)[:,:,::-1]
 low[:]=np.maximum(extentMask,(-.086-origin[2]-step*np.arange(cut))[None,None,:])
 from scipy.ndimage import binary_fill_holes
 for layer in low.transpose(2,0,1):
  inside=layer<0
  layer[binary_fill_holes(inside)&~inside]=-step*.36
 # Flying edges expects x to vary fastest in memory.
 im=vtkImageData();im.SetDimensions(*dims);im.SetOrigin(*origin);im.SetSpacing(step,step,step)
 scalars=numpy_to_vtk((-field).ravel(order='F'),deep=True)
 im.GetPointData().SetScalars(scalars)
 mc=vtkFlyingEdges3D();mc.SetInputData(im);mc.SetValue(0,0);mc.ComputeNormalsOff();mc.Update()
 target=quality([11800,16500,24100][var],[3630,4880,6810][var],[845,1100,1480][var])
 q=vtkQuadricDecimation();q.SetInputConnection(mc.GetOutputPort())
 q.SetTargetReduction(max(.05,1-target/mc.GetOutput().GetNumberOfCells()));q.VolumePreservationOn()
 filt=vtkWindowedSincPolyDataFilter();filt.SetInputConnection(q.GetOutputPort());filt.SetNumberOfIterations(12);filt.SetPassBand(.24);filt.NormalizeCoordinatesOn();filt.Update()
 surface=filt.GetOutput()
 V=vtk_to_numpy(surface.GetPoints().GetData()).astype(float)
 F=vtk_to_numpy(surface.GetPolys().GetData()).reshape(-1,4)[:,1:].copy()
 # Collapse of a paper-thin seam can leave two oppositely wound copies of a face.
 _,idx,multiplicity=np.unique(np.sort(F,axis=1),axis=0,return_inverse=True,return_counts=True)
 F=F[multiplicity[idx]==1]
 # Clean VTK surface
 # Remove isolated scraps of decimated surface before generating normals or UVs.
 from scipy.sparse import coo_matrix
 from scipy.sparse.csgraph import connected_components
 a=F.ravel();b=np.roll(F,1,axis=1).ravel()
 count,label=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(len(V),)*2),directed=False)
 if count!=1:
  keep=label==np.argmax(np.bincount(label))
  assert np.sum(~keep)<32
  F=(np.cumsum(keep)-1)[F[keep[F[:,0]]]]
  V=V[keep]
 # Relax the most distorted edges after reduction while retaining the silhouette.
 from scipy.sparse import csr_matrix
 A=np.concatenate((F.ravel(),np.roll(F,1,axis=1).ravel()))
 B=np.concatenate((np.roll(F,1,axis=1).ravel(),F.ravel()))
 links=csr_matrix((np.ones(len(A)),(A,B)),shape=(len(V),len(V)))
 degree=np.asarray(links.sum(axis=1))
 for _ in range(2):
  for amount in (.33,-.322):
   V+=amount*(links@V/degree-V)
 x,y,z=V.T
 ee,cc=np.unique(np.sort(np.stack((F.ravel(),np.roll(F,1,axis=1).ravel()),1),axis=1),axis=0,return_counts=True)
 assert len(V)-len(ee)+len(F)==2 and (cc==2).all(), 'Open or pinched trunk'
 def sample(vol,P):return map_coordinates(vol,((P-origin)/step).T,order=1,mode='nearest')
 N=norm(np.stack([sample(field,V+e*step)-sample(field,V-e*step) for e in [X,Y,Z]],1))
 # Occlusion from sampled free space along the normal and at the base of folds.
 ao=np.clip(sample(field,V+.31*N)/.312,0,1)
 cavity=np.clip(1.14+z*1.4,.49,1)*(.48+.52*ao**.61)
 stain=.48+.23*np.sin(x*4.4+z*3.1+np.sin(6*y))+.18*np.cos(7*y+z*4.41)+.18*np.cos(z*11+x*7)
 channel=np.sin(4*x+3*y+np.sin(3*z+1.3*x))*.65+np.cos(x*2.8-2.39*y+z*.73)*.35
 wet=np.clip((size*.47-z)*.57+N[:,2]*.41+.84*stain-.341+.27*channel+.129*np.sin(2.14*z+y*4.56),0,.89)
 wet=wet*wet*(3-2*wet)*np.clip(.47+.47*channel+.43*stain,.04,.81)
 tint=mix(bark,mix(rgb(0x434d20),rgb(0x889046),stain[:,None]),wet[:,None])
 # Pale grey lichen colonies, concentrated on the weathered side.
 lichen=np.clip((np.sin(x*5+z*.91)+np.cos(y*3-z*2)+.4*channel+.54*stain-1.952)*2,0,1)
 tint=mix(tint,rgb(0xa89e82),.49*lichen[:,None])

 # Patches of dark bark run up the shaft; on older specimens the feet bear moss.
 # Follow the prevailing grain, projecting around the actual curved centreline.
 centre=curve(np.clip(z/H,0,1))
 Xc=x-centre[:,0];Yc=y-centre[:,1]
 theta=np.arctan2(Yc,Xc)
 ripple=.158*np.sin(5*theta+.41*z)+.074*np.cos(z*1.57+theta*8)
 stripe=theta+ripple*.22
 weather=np.clip(.339+var*.238+.217*np.cos(4*theta+z*.9),0,1)
 tint*=1-(.186*weather*np.maximum(0,np.sin(28*stripe+.66*np.sin(z*2.1)))**7)[:,None]
 channel=.53*channel+.47*np.sin(5*stripe)
 C=tint*(cavity*(.97+.103*channel+.103*N[:,2]))[:,None]

 # A folded angular coordinate is continuous around the entire bole.
 rise=np.hypot(Xc,Yc)
 ground=np.clip(1.-z/(2.15*r),0,1)**2
 along=z*.495-.481*rise*ground
 u=.5+.94*np.arcsin(np.sin(stripe*([1,2,3][var])))/pi
 uv=np.stack([u,along+.028*np.sin(theta*4+.66*z)],1)
 emit('Trunk',V,F,C,N,uv)
extract()
buds=[]
def shoot(P,w):
 if lod==0:rod('Twigs',P,np.linspace(w,.214*w,len(P)),bark*.9,3)
 else:
  d=unit(P[-1]-P[0]);v=unit(np.cross(d,Y if abs(d[1])<.88 else Z))
  W=v*np.linspace(w*1.33,w*.29,len(P))[:,None]
  emit('Twigs',np.stack([P-W,P+W],1),quilt(len(P),2),bark)
def fan(base,a,scale,key):
 seed(key)
 # An irregular spray of secondary twigs shares the end of a single scaffold.
 drift=R(-.62,.6)
 for i in range(5 if key%5==2 else 7 if key%5==4 else 6):
  ang=a+R(-.497,.493)+i*2.4+drift
  d=vec(ang);b=vec(ang+pi/2)
  spread=R(.51,1.056)*scale
  height=R(-.171,.335)*scale
  if i in (1,2):height+=.33*scale
  if i==4:spread*=.55;height+=.46*scale
  if i==3:height-=.23*scale
  if var==0:spread*=.884;height*=.91
  bend=R(-.161,.164)*spread
  P=[base+d*spread*t+b*bend*sin(pi*t)+Z*(t*height+.105*scale*sin(pi*t)) for t in (0,.37,.71,1.)]
  if lod!=2 or i!=3 or key%3==2:
   buds.append((P,ang,scale,key*13+i))
  if lod!=2 and (key+3*i)%10<7:
   # A lateral shoot grows from a real vertex on its parent.
   rn=random.Random(key*31+i).uniform
   g0=ang+(-1 if i%2 else 1)*rn(.66,1.46)
   q0=P[1 if i%3 else 2]
   u0=vec(g0)*rn(.34,.74)+Z*rn(-.28,.375)
   q=[q0+scale*(u0*t+Z*.096*sin(t*pi)+d*.061*sin(t*2*pi)) for t in (0,.37,.71,1.)]
   shoot(q,size*.006)
   buds.append((q,g0,scale*.68,100000000+key*13+i))
  if lod==2:
   if i==0 and key%7==2:shoot([P[0],P[2]],.018*size)
  else:shoot(P,.0097*size)

for j,((t,angle,span,h),limb) in enumerate(zip(form,limbs)):
 a=radians(angle);D=vec(a)
 W=min(.79*rad(t),span*.084)*np.array([1,.96,.884,.828,.701,.557,.466,.35,.237,.136,.066])
 for k in range(5,11):
  seed(501+43*j+k*247)
  if (k==5 and j%3==1) or (k==6 and j%6==3):continue
  start=limb[k]
  if k==10:start=mix(start,limb[9],.163)
  turn=(-1 if k%2==0 else 1)*R(.72,1.62) if k<10 else R(-.33,.346)
  ang=a+turn;e=vec(ang)
  reach=R(.589,1.427)*size*(1 if k<9 else .65)*(.9 if not var else 1)
  gain=(R(.236,1.076) if k<9 else R(-.17,.491))*size
  points=[start+(e*f+.261*(D-e)*f*(1-f))*reach+Z*(gain*f+.134*size*sin(f*5.9)) for f in [0,.25,.51,.77,1]]
  w=min(W[k]*.66,.062*size)
  if k==10:w*=.51
  if lod==2:
   carries=k==7 or k==5 and j%3==0 or k==9 and j%2==0
   shoot([start,points[2],points[4]] if carries else [start,points[4]],w)
  elif lod or w<.03:shoot(points,w)
  else:wood(points,w*np.array([1,.753,.613,.38,.155]),n=6)
  fan(points[-1],ang,size*R(.748,1.194),731+103*j+k*1010)
  if (k==7 or k==5 and j%3==0 or k==9 and j%2==0):fan(points[2],ang+.89,size*.77,85472+j*17+k*103)
for j in range(4):
 a=1.011+j*2.33
 p=axis(1);q=p+size*(vec(a)*.631+Z*.362)
 shoot([p,mix(p,q,.512)+Z*.107*size,q],.031*size)
 fan(q,a,size*([.74,1.01,.89,1.07][j]),13303+j)
# Each panicle starts on a branch. The nut, three small sepals and two enlarged
# curved calyx lobes share the same olive to ochre colour transition.
fruitCount=0
def panicle(start,ang,key):
 global fruitCount
 rr=random.Random(17383+key).uniform
 d=vec(ang+rr(-.36,.36));b=vec(ang+pi/2)
 length=rr(.377,.66)*size
 path=[start+length*(d*(.45*t+.136*sin(pi*t))+b*.099*sin(4*t)-Z*t**1.14) for t in [0,.23,.48,.781,1]]
 if lod==2:
  rod('Fruit',[path[0],path[2],path[4]],[.025,.016,.007],rgb(0x967344),3)
 else:rod('Fruit',path,[.016,.013,.011,.008,.004],rgb(0x826537),quality(5,3,3))
 tone=rr(0.,1.)
 for h in range(1,5):
  side=(-1)**h
  tangent=unit(-Z+b*side*rr(.21,.643)+d*rr(-.26,.247))
  q=path[h]+tangent*size*rr(.115,.204)
  radius=rr(.019,.026)*size
  fruitAxis=unit(tangent-Z)
  angle=ang+rr(-1.3,1.3)
  span=unit(np.cross(fruitAxis,vec(angle)))
  normal=unit(np.cross(fruitAxis,span))
  hue=mix(rgb(0xb69455),rgb(0x88462a),tone)
  if key%7 in (1,3):hue=mix(rgb(0x708844),rgb(0xb9a65a),tone)
  mature=rr(.77,1.18)
  L=radius*rr(5.13,6.4)
  if lod==2 and h%2:continue
  fruitCount+=1
  if lod<2:
   rod('Fruit',[path[h],q],[.007,.005],rgb(0x947438),3)
   rod('Fruit',[q+fruitAxis*radius*f for f in [-.21,.027,.331,.648,.923,1.231,1.463]],radius*np.array([.183,.531,.749,.788,.702,.439,.058]),hue*.729,quality(13,4,3))
   if not lod:
    for angle0 in [0,2.1,4.2]:
     E=cos(angle0)*span+sin(angle0)*normal
     F=np.cross(E,fruitAxis)
     tip=q+radius*(1.17*fruitAxis+.603*E)
     middle=q+radius*(.55*fruitAxis+.881*E)
     emit('Fruit',[q,middle-F*radius*.336,middle+F*radius*.336,tip],[(0,1,2),(2,1,3)],hue*.726)
  else:q=path[h]
  opening=rr(.531,1.06)
  for sign in [-1,1]:
   roll=rr(.26,1.04)*sign
   D=unit(-fruitAxis*.948+sign*opening*rr(.77,1.22)*span+rr(-.19,.31)*normal)
   W=unit(np.cross(D,span*.482+normal*.854))
   N=np.cross(D,W)
   l=L*(1.171 if sign==1 else 1.013)
   ts=([0,.18,.412,.68,.861,.97,1] if not lod else [0,.54,.89,1] if lod==1 else [0,.63,1])
   cols=[-1,-.52,0,.52,1] if not lod else [-1,1]
   V=[];C=[]
   for t in ts:
    center=q+l*(D*t+N*.085*sin(pi*t)+W*sign*.074*sin(t*pi*1.5))
    across=W*cos(t*roll)+N*sin(t*roll)
    width=l*(.013+.119*sin(pi*t**1.47)**.54)*(1.18 if lod==2 else 1)
    for c in cols:
     V.append(center+across*width*c+N*width*(.074*(1-abs(c))+.016*(abs(c) in (0,.52))))
     color=mix(hue*.694,hue*.65+rgb(0xe6c783)*.47,.12+.85*t)
     C.append(color*mature*(1.155 if c==0 else .917 if abs(c)==.52 else 1.056))
   emit('Fruit',V,quilt(len(ts),len(cols)),C)
if var:
 for i,(P,ang,scale,key) in enumerate(buds):
  if key>=100000000 or key%13!=0:continue
  if key%[1,3,5][var]!=0:continue
  if lod==2 and key%4!=0:continue
  panicle(P[0],ang,key)
leafCount=0
rg=np.random.default_rng(8483+var)
# Soft ambient occlusion from neighbouring sprays above each shoot.
from scipy.spatial import cKDTree
cloud=np.array([P[2] for P,*_ in buds])
distance=cKDTree(cloud).query(cloud+size*Z*.87,k=14)[0]
cover=np.sum(np.exp(-1.24*(distance/size)**2),axis=1)/14
shade={b[-1]:v for b,v in zip(buds,cover)}
def flush(P,a,scale,key):
 global leafCount
 seed(key)
 fac=R(.77,1.12)
 m=max(6,round(([8.89,10.29,9.87][var] if key<100000000 else [6.75,8.25,7.61][var])*fac))
 d=vec(a);tangent=unit(P[-1]-P[0])
 hue=mix(rgb([0x214e33,0x17462e,0x1c422f][var]),rgb([0x88a644,0x6b9543,0x738d45][var]),R(.067,.931))
 bright=np.clip(.833+.226*P[-1][2]/H+.056*sin(P[-1][0]*2.7+P[-1][1]),.76,1.189)
 hue*=bright*(1.096-.46*shade[key])
 if key%19==2:hue=mix(hue,rgb(0x979238),.34)
 if lod==2:
  # A bent spray follows this shoot. Eight silhouettes share one atlas.
  lateral=vec(a+pi/2)
  side=unit(np.cross(tangent,lateral))
  angle=R(-.72,.72)
  B=unit(lateral*cos(angle)+side*sin(angle))
  U=unit(np.cross(tangent,B))
  factor=[.881,.843,.711][var]
  slot=key%8
  width=size*R(.352,.521)*factor
  end=P[3]+tangent*size*.378*factor
  V=[];N=[];C=[];uv=[]
  for j,centre in enumerate([P[0],mix(P[1],P[2],.56)+Z*size*.082,end-Z*.079*size]):
   for sign in [-1,1]:
    edge=sign*B+U*(sign*.295*(j-1))
    V.append(centre+width*edge*(.78 if j==0 else 1))
    N.append(unit(.73*Z+.274*d+.309*U+sign*.268*B+(1-j)*.17*Z))
    C.append((mix(hue,rgb(0x668844),.204)*[1.102,1.036,1.03])*([.79,.983,1.031][j])*(1+sign*.07))
    uv.append([.25*(slot%4)+.125+sign*.12,.5*(slot//4)+.012+.238*j])
  emit('Leaves',V,quilt(3,2)[:,::-1],C,N,uv)
  return
 # Each blade is carried by a separate petiole, with an alternating left/right
 # pattern around a slightly rotating shoot. The youngest leaves are folded.
 order=np.arange(m)[:,None]
 t=np.clip(np.linspace(.124,.995,m)[:,None]+rg.uniform(-.205,.205,(m,1))/m,.09,1)
 start=np.column_stack([np.interp(t.ravel(),[0,.37,.71,1],np.array(P)[:,j]) for j in range(3)])
 forward=norm(np.diff(P,axis=0))[np.searchsorted([.37,.71],t.ravel())]
 lateral=norm(np.cross(Z,forward))
 vertical=norm(np.cross(forward,lateral))
 angle=R(-.72,.72)+order*pi+(t-.5)*R(-1.45,1.45)+rg.uniform(-.21,.21,(m,1))
 out=lateral*np.cos(angle)+vertical*np.sin(angle)
 tip=(order==m-1)
 flushTip=(key%5==1 or key%11==9)
 folded=tip*float(flushTip)


 ext=rg.uniform(.244,.389,(m,1))*[.661,.937,1.063][var]*(.92 if key>=100000000 else 1.)*(1-.31*t**7)
 width=ext*rg.uniform(.196,.263,(m,1))*(1-.35*folded)*(1.016 if lod else 1.)
 D=norm(out+forward*(rg.uniform(.28,.87,(m,1))+.63*t+1.07*tip)+Z*(rg.uniform(-.967,.085,(m,1))+.31*t+.81*folded))
 B=norm(np.cross(Z,D));U=norm(np.cross(D,B))
 # Give petioles a slightly steeper angle than the mature blades.
 stalk=norm(D+.23*Z+.16*out)
 base=start+stalk*ext*rg.uniform(.114,.195,(m,1))
 radius=ext*rg.uniform(.008,.011,(m,1))
 b=norm(np.cross(Z,stalk));w=np.cross(stalk,b)
 if not lod:
  k=3
  theta=(tau*np.arange(3)/3)[None,:,None]
  ns=b[:,None,:]*np.cos(theta)+w[:,None,:]*np.sin(theta)
  faces=rings(2,k)
 else:
  k=2
  ns=np.stack([-b,b],1)
  faces=quilt(2,k)
 stalkV=np.concatenate([start[:,None,:]+ns*radius[:,None,:],base[:,None,:]+ns*radius[:,None,:]*.73],1)
 stalkN=np.concatenate([ns,ns],1) if not lod else np.repeat(w[:,None,:],4,1)
 stalkC=mix(rgb(0x535430),rgb(0x899844),t**1.63)
 if lod:
  emit('Petioles',np.concatenate([stalkV[:,:2],base[:,None,:]],1),np.arange(3*m).reshape(m,3),np.repeat(stalkC,3,0),stalkN[:,:3])
 else:
  emit('Petioles',stalkV,faces[None,:,:]+k*2*np.arange(m)[:,None,None],np.repeat(stalkC,2*k,0),stalkN)
 # Keep the raised centre line continuous from the stalk to the acuminate tip.
 tilt=rg.uniform(-.776,.776,(m,1))
 twist=rg.uniform(-.6,.6,(m,1))
 arch=rg.uniform(.043,.141,(m,1))*(1-.72*folded)
 bend=rg.uniform(-.125,.125,(m,1))
 fold=rg.uniform(-.2,-.057,(m,1))+.717*folded
 young=t**(6.48 if not var else 8.36)
 warm=(key%5 in (1,4) if not var else key%11==3)
 pigment=mix(hue*rg.uniform(.91,1.13,(m,1)),rgb(0xb67743 if warm else 0x9ba94b),young*(.91 if flushTip else (.451 if not var else .317)))
 if key%9==1 or key%37==4:pigment[0]=mix(pigment[0],rgb(0xb3943c if key%2 else 0x9e5b2a),.86)
 worn=((np.arange(m)+key)%13==0)&(t.ravel()<.69)
 pigment[worn]=mix(pigment[worn],rgb(0xa29940),.36)
 V=[];C=[];N=[];uv=[]
 rows=[(0,.67),(.333,1.114),(.661,1.13),(1,.437)] if not lod else [(0,.719),(.53,1.34),(1,.73)]
 cols=[-1,0,1] if not lod else [-1,1]
 for f,s in rows:
  sl=sin(pi*f);cl=cos(pi*f)
  center=base+ext*(D*f+U*arch*sl+B*bend*sl)
  tangent=norm(D+pi*cl*(U*arch+B*bend))
  cross=norm(np.cross(U,tangent))
  theta=tilt+twist*(f-.5)
  across=norm(cross*np.cos(theta)+np.cross(tangent,cross)*np.sin(theta))
  normal=norm(np.cross(tangent,across))
  for side in cols:
   x=side*s
   rib=fold*abs(x)*sl+.066*side*np.sin(order*2.1+f*8)*sl
   V.append(center+width*(across*x+normal*rib))
   N.append(norm(normal-across*fold*side*1.74+.24*Z+.108*D+.08*d))
   C.append(pigment*(.861+.149*f+.069*sl+.058*(1-abs(side))))
   uv.append([.25+x*.171,.03+.94*f])
 count=len(rows)*len(cols)
 F=quilt(len(rows),len(cols))[:,::-1][None,:,:]+count*np.arange(m)[:,None,None]
 tex=np.tile(uv,(m,1))
 tex[:,0]=tex[:,0]*.5+.25*np.repeat(worn,count)
 emit('Leaves',np.stack(V,1),F,np.stack(C,1).reshape(-1,3),np.stack(N,1),tex)
 leafCount+=m
for x in buds:flush(*x)
if lod<2:
 R0=max(.23,r)
 for j in range([44,62,76][var]):
  seed(29732+var+j*79)
  a=R(0,tau)
  clump=j%[8,13,16][var]
  a=clump*2.399+R(-.144,.163)
  origin=vec(a)*R0*(3.73+.994*sin(clump*7.4)+R(-.673,.873))-Z*.012
  for i in range(int(R(4,10)) if not lod else 3):
   u=vec(R(0,tau));v=np.cross(Z,u);h=R(.081,.273)*S
   foot=origin+u*R(.012,.128)*S
   w=h*R(.048,.116)
   tip=foot+h*(u*R(.431,1.125)+Z*R(.42,1.14))
   mid=mix(foot,tip,.44)+Z*h*.29
   tone=rgb(pick([0x738634,0x667d36,0x466338,0x956c38,0x868a48]))
   if not lod:
    curve=np.linspace(0,1,5)[:,None]
    center=foot+(tip-foot)*curve**1.52+Z*h*.32*np.sin(pi*curve)
    blade=(v*np.cos(curve)+u*np.sin(curve))*w*(.48+.38*np.sin(pi*curve))
    V=np.stack([center-blade,center+blade],1).reshape(-1,3)
    emit('Grass',np.vstack([V[:8],tip]),np.vstack([quilt(4,2),[6,7,8]]),tone*np.repeat([.36,.56,.88,1.16,1.32],[2,2,2,2,1])[:,None])
   else:emit('Grass',[foot-v*w*.53,foot+v*w*.53,mid-v*w,mid+v*w,tip],[(0,1,3),(3,2,0),(2,3,4)],[tone*.35,tone*.35,tone*.78,tone,tone*1.34])
 seed(330+var)
 piles=[vec(R(0,tau))*R(1.96*r,R0*4.21) for i in range(9)]
 for j in range(quality(19 if not var else 66,18,0)):
  o=piles[j%9]+vec(R(0,tau))*R(.06,.639)*S+Z*.002
  d=vec(R(0,tau))*R(.109,.259)*S
  b=np.cross(Z,d)*(.23)
  col=rgb(pick([0x85552b,0xa37a46,0x926832,0x75733c]))
  curl=Z*R(.018,.079)*S
  mid=o+d*.51+Z*.006
  emit('Litter',[o,mid-b+curl*.28,o+d*.79-b*.68+curl*.38,o+d+curl,mid+d*.23+b*.674+curl*.78,mid+b+curl*.46,mid],[[6,i,(i+1)%6] for i in range(6)],col*np.array([.61,1.11,1.,.88,.98,.84,.76])[:,None])
else:
 # A few folded blades break up the ground contact even at the map distance.
 for cluster in range(12):
  seed(29732+var+cluster*79)
  a=cluster*2.399+R(-.11,.11)
  o=vec(a)*r*(3.46+.923*sin(cluster*7.4)+R(-.46,.31))-Z*.009
  for k in range(5):
   u=vec(k*2.4+a+R(-.42,.42));b=np.cross(Z,u)
   h=R(.142,.296)*S
   p=o+u*h*.176
   w=b*h*.121
   m=p+u*h*.28+Z*h*.584
   t=p+u*h*R(.57,1.01)+Z*h*R(.58,1.12)
   col=rgb(pick([0x566631,0x788e3c,0x626a32,0x898346]))
   emit('Grass',[p-w*.31,p+w*.31,m-w,m+w,t],[(0,1,2),(2,1,3),(2,3,4)],col*np.array([.4,.48,.86,.95,1.26])[:,None])
g=dict(asset=dict(version='2.0',generator='Lac Viet / Sao den V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
g['extras']={'wingedFruits':fruitCount,'sprays':len(buds),'individualLeaves':leafCount,'lod':lod}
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
 n=512 if lod==1 else 1024
 v,u=np.mgrid[:n,:n]/n
 rg=np.random.default_rng(28173+var)
 def noise(x,y,uv=u):
  return map_coordinates(rg.normal(size=(y,x)),[v*y,uv*x],order=3,mode='grid-wrap')
 drift=u+.009*noise(6,2)+.0032*noise(16,4)+.0012*noise(35,14)
 ridges=noise(58,4,drift)+.37*noise(96,12,drift)+.19*noise(101,23,drift)
 groove=np.clip((ridges-.73)*1.5,0,1)*np.clip(.66+.38*noise(9,7),.12,1)
 fine=noise(122,9,drift)
 pore=noise(151,36,drift)
 lichen=np.clip(noise(7,6)+.56*noise(28,25)+.22*pore-1.49,0,1)
 # Tapering fissures and raised weathered edges in the old bark.
 fracture=abs(np.sin(tau*(19*drift+.19*noise(14,3)+.05*noise(64,9))))
 fissure=np.clip((.28-fracture)*5,0,1)*np.clip(.72+.54*noise(25,6),0,1)
 light=.952-(.292 if aged else .205)*fissure-.28*groove+.065*noise(27,3,drift)+.037*pore+.063*fine+.018*noise(256,201)
 light+=.136*(np.roll(groove,1,1)-np.roll(groove,-1,1))
 light=np.clip(light,.31,1.18)
 # Bark scales, with a dark lip and sunlit raised edge.
 scale=noise(28,10,drift)+.32*noise(56,17,drift)
 lip=np.clip(1.-abs(scale-.41)*3.09,0,1)*np.clip(noise(11,4)+.31,0,1)
 light=light*.91+.09+(.8 if not var else 1.1)*(.094*np.roll(lip,2,1)-.316*lip-.096*fissure)
 plates=noise(35,19,drift)+.217*noise(79,55,drift)+.118*noise(158,72)
 crack=np.clip(1-abs(plates+.16)*3.61,0,1)*np.clip(.75*noise(18,12)+.61,0,1)
 light+=.187*np.roll(crack,-2,axis=0)-.334*crack-.086*np.clip(plates,0,1)
 # Long broken black furrows, highlighted edges, and fine pores in the cork.
 long=noise(45,5,drift)+.156*noise(88,19,drift)+.074*noise(192,37,drift)
 split=np.clip((.24-abs(long-.47))*5,0,1)*np.clip(.859+noise(29,4)*.476,0,1)
 light+=(.54 if not aged else .83)*(.241*np.roll(split,2,1)-.482*split)
 # Shallow overlapping scales instead of continuous parallel scratches.
 broken=noise(32,13,drift)+.244*noise(88,37,drift)
 grooves=np.clip(1.-abs(broken)*3.1,0,1)*np.clip(.54+noise(15,7),0,1)
 light+=.053*noise(241,153)+.143*np.roll(grooves,1,1)-.238*grooves
 light=.32+.68*light
 lichen=np.clip(.53*lichen+.68*np.clip(noise(16,20)+.38*noise(96,88)-1.172,0,1),0,1)
 light=np.clip(light,.23,1.22)
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.36,.062,.27]))
 # Smooth oval margins with a short point, asymmetric secondary veins
 # and finer branches. UV follows the three-dimensional centre rib.
 x=(np.mod(u,.25)-.125)/.0855
 y=(v-.03)/.94
 if lod!=2:
  t=np.clip(y,0.,1.)
  profile=(4*t*(1-t))**.574*(1.08-.184*t)*(1-.979*t**5.31)
  profile+=.035*(1-t)**18
  xp=x-.056*np.sin(t*pi*1.71)+.024*np.sin(t*pi*3.14)
  ax=abs(xp)
  edge=profile*(1+.045*np.sin(t*pi*3.1+np.sign(xp)))-ax+.013*np.sin(43*t+xp*3)*np.sin(pi*t)+.006*np.cos(117*t+xp*1.3)*np.sin(pi*t)
  for cx,cy,radius in [(-.97,.539,.19),(-.94,.486,.118),(.828,.24,.216),(.601,.807,.116),(.497,.29,.052)]:
   edge=np.where(u<.25,edge,np.minimum(edge,np.hypot(xp-cx,(y-cy)*3.88)-radius))
  alpha=np.clip(.51+edge*75,0,1)*((y>=-.003)&(y<=1.001))
  primary=np.exp(-(xp/(.034-.021*t))**2)
  secondary=0.;fine=0.
  for i,at in enumerate([.071,.175,.297,.429,.542,.657,.762,.862]):
   start=at+(.018+.013*cos(1.69*i))*np.sign(xp)*(-1)**i
   k=(.128+.103*(1-at)+.033*cos(i*2.303))
   path=start+k*ax+.063*ax**3+.007*np.sin(7*ax+i)*ax
   taper=np.clip((profile-ax)*4,0.,1.)*(1-.39*ax)
   secondary=np.maximum(secondary,np.exp(-((y-path)/(.0062-.0029*np.minimum(ax,1)))**2)*taper)
   for j in range(1,4):
    z=ax-j*.196-.04*sin(i*1.83+j)
    line=path+(.059+.013*sin(i*2+j))*np.sin(z*(5+.84*cos(j)))
    fine=np.maximum(fine,np.exp(-((y-line)/.0028)**2)*np.clip(6*z,0,1)*taper)
  light=.889+.036*np.tanh(xp*17)+.025*noise(33,45)+.017*noise(146,194)
  light+=.172*primary+.132*secondary+.138*fine+.057*np.exp(-(edge/.024)**2)
  light+=.021*np.sin(69*y-8*ax-4*ax**3)+.028*np.exp(-(xp/.156)**2)
  cells=np.sin(ax*83+6*np.sin(y*52+xp*6))+np.sin(y*219-17*ax+2*np.cos(ax*26))
  light+=.066*np.clip(cells-1.14,0,1)*np.clip(2.6*edge,0,1)
  light-=.091*np.clip(noise(114,227)+.49*noise(33,67)-1.72,0,1)
 else:
  # Eight true-to-scale terminal sprays. Discrete, pointed blades on petioles.
  # The eight tiles are shared by every LOD 2 instance in the forest.
  alpha=np.zeros_like(x)
  light=np.full_like(x,.833)
  for slot in range(8):
   a=slot%4*n//4;b=slot//4*n//2
   sl=np.s_[b:b+n//2,a:a+n//4]
   xx=(u[sl]-.125-.25*(slot%4))/.12
   yy=(v[sl]-.012-.5*(slot//4))/.476*1.87
   A=alpha[sl];L=light[sl]
   rr=random.Random(1242+slot*57).uniform
   def twig(X,Y,X1,Y1,R0):
    vx=X1-X;vy=Y1-Y
    p=np.clip(((xx-X)*vx+(yy-Y)*vy)/(vx*vx+vy*vy),0.,1.)
    cut=(xx-X-p*vx)**2+(yy-Y-p*vy)**2<(R0*(1-.45*p))**2
    A[cut]=1;L[cut]=.576
   def blade(bx,by,az,length,width):
    dx=cos(az);dy=sin(az)
    ox=bx+.057*dx;oy=by+.057*dy
    twig(bx,by,ox+.016*dx,oy+.016*dy,.009)
    X=xx-ox;Y=yy-oy
    f=(X*dx+Y*dy)/length
    w=X*dy-Y*dx+rr(-.044,.044)*np.sin(np.clip(f,0.,1.)*pi)
    profile=np.maximum(0,4*f*(1-f))**.62*width*(1.1-.18*f)*(1-.83*np.clip(f,0,1)**5.1)
    edge=profile-abs(w)
    mask=(edge>0)&(abs(xx)<.994)&(yy<1.866)&(yy>=0.)
    A[mask]=np.maximum(.5,np.clip(edge[mask]*108+.5,0,1))
    tone=rr(.69,.912)+.105*f+.049*np.tanh(w*57)+.133*np.exp(-(w/.009)**2)
    tone+=.038*np.maximum(0,np.cos(49*(f-abs(w)*1.74)))**6
    L[mask]=tone[mask]
   skew=rr(-.136,.136)
   def span(t):return skew*t+.087*sin(t*3.78+slot)*t
   for t in np.linspace(0,1.41,9)[:-1]:
    twig(span(t),t,span(t+.177),t+.177,.022-.008*t)
   for side in (-1,1):
    y0=rr(.204,.52)
    x0=span(y0)
    end=side*rr(.448,.664)
    lift=rr(.52,.81)
    twig(x0,y0,end,y0+lift,.016)
    for i in range(6):
     f=.22+.153*i
     az=rr(.19,.76) if i%2 else rr(1.47,2.07)
     blade(x0+(end-x0)*f,y0+lift*f,az if side>0 else pi-az,rr(.237,.364),rr(.06,.096))
   for i in range(13):
    t=.155+i*.098+rr(-.025,.025)
    az=rr(.32,.85) if i<10 else rr(.64,1.27)
    blade(span(t),t,az if i%2 else pi-az,rr(.364,.526)*(1-.17*(i>9)),rr(.08,.112))
   blade(span(1.41),1.41,pi/2+skew,.376,.093)
 img=np.where((u<.5)[:,:,None],light[:,:,None]*[.99,1.,.965],img)
 if lod==2:img=light[:,:,None]*[.99,1.,.965]
 img=np.concatenate([img,np.where((u<.5)|(lod==2),alpha,1.)[:,:,None]],axis=2)
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if len(buds):
 packed=atlas()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo va la sao den V2')]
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
 if lod==2 and name in ('Roots','Trunk'):
  # Sink the broad tips of distant buttresses where simplification loses fine roots.
  theta=np.arctan2(pos[:,2],pos[:,0])
  radius=np.hypot(pos[:,0],pos[:,2])/r
  fall=np.clip((radius-1.34)/2.06,0,1)
  cover=fall**1.36*(.103+.065*np.cos(3*theta+.68)+.077*np.sin(5*theta)**2)
  pos[:,1]-=r*cover*np.clip(1.-pos[:,1]/(2*r),0.,1.)
 col=np.vstack(C)
 nor=np.vstack(N)[:,[0,2,1]];nor[:,2]*=-1
 nor[np.linalg.norm(nor,axis=1)<.01]=[0,1,0]
 if name=='Leaves':
  col*=np.clip(1+nor[:,1:2]*.045,.92,1.08)

 colors=np.clip(np.rint((np.clip(col/255,0,1)**2.2)*255),0,255)
 attrs=dict(POSITION=acc(pos,'<f4','VEC3',5126,bounds=True),NORMAL=acc(norm(nor),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((colors,np.full(len(colors),255))),'u1','VEC4',5121,True))
 index=acc(f,'<u4','SCALAR',5125) if len(pos)>65535 else acc(f,'<u2','SCALAR',5123)
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if name=='Leaves':g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.32)
 if name=='Leaves':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.584
 if name=='Fruit':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.778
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
