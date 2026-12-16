"""Dipterocarpus alatus. Metres, z up. python3 dau_rai.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(5) or lod not in range(3):raise SystemExit('python dau_rai.py [0..4] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['dau-non','dau-truong-thanh','dau-co-thu','dau-moc-lech','dau-rung-gia']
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
 if name=="Leaves" or (name in ("Trunk","Boughs","Roots","AirRoots") and lod==0):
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
 if lod==0 and (main or (roots and var!=2) or (not roots and W[0]>.051)) and len(P)>4:
  amount=2 if main or roots or W[0]>.051 else 1
  steps=np.interp(np.arange((len(P)-1)*amount+1)/amount,np.arange(len(P)),d)
  P=CubicSpline(d,P,bc_type='natural')(steps)
  W=PchipInterpolator(d,W)(steps)
  d=steps
 if not main and not roots and lod==0:
  W[:2]*=[.93,1.04]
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
  C=mix(C,rgb(0x5a6931),patch[:,:,None]*np.maximum(N[:,:,2:],0)**1.7*(.79 if roots else .59))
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
aged=var in (2,4)
H=[4.36,15.8,17.84,13.68,19.45][var]
r=[.103,.422,.862,.499,.728][var]
S=size=[.467,1.23,1.51,1.204,1.382][var]
bark=rgb([0xa38b69,0x9e9181,0x8d7a67,0x978369,0x796e5d][var])
# Each centreline is a series of offsets, at eighths of the height.
guide=[
 [(0,0),(.023,0),(.061,.05),(.02,.02),(-.021,.04),(.12,.09),(.19,.03),(.192,.05),(.117,.025)],
 [(0,0),(.04,.021),(.083,.101),(.016,.136),(.096,.047),(.151,.05),(-.098,.061),(.181,-.16),(.369,.16)],
 [(0,0),(-.116,.085),(-.197,.134),(-.116,.197),(-.289,.274),(-.525,.35),(-.37,.231),(-.83,.02),(-.47,.45)],
 [(0,0),(-.272,.186),(-.913,.283),(-1.867,.41),(-2.985,.436),(-3.802,.27),(-4.011,.124),(-4.408,0),(-4.319,-.245)],
 [(0,0),(.164,.267),(.36,.418),(.48,.349),(.321,.215),(.474,.451),(.86,.59),(.891,.231),(.629,.34)]
][var]
curve=CubicSpline(np.linspace(0,1,9),guide,bc_type='natural')
rad=PchipInterpolator([0,.05,.155,.4,.54,.62,.76,.88,1],r*np.array([1.316,1.12,1.,.881,.8,.684,.483,.265,.094]))
def axis(t):return pt(*curve(t),t*H)
step=quality(.031,.053,.077)*size
origin=pt((-5.78 if var==3 else -3.5)*size,-3.44*size,-.84*size)
dims=np.ceil((pt(3.55*size,3.48*size,H+size)-origin)/step).astype(int)
field=np.full(tuple(dims),.8,'f')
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
def build_trunk():
 seed(479+var*103)
 ts=np.linspace(0,1,42)
 graft([axis(-.025)]+[axis(t) for t in ts],[r*1.391,*np.maximum(rad(ts),.938*step)],.042*size)
 # Each buttress is a fan-shaped plank of wood, widening gradually toward the ground.
 for i in range([5,6,7,5,7][var]):
  a=i*2.393+.17*var+R(-.193,.17)
  D=vec(a);B=vec(a+pi/2)
  height=r*R(2.42,4.92)*(1.21 if aged else .87)
  reach=r*R(2.82,4.09)
  if var==3 and D[0]>0:reach*=1.44
  wave=R(-.24,.226)
  def foot(x,z):
   return axis(z/H)+D*x+B*(wave*x*sin(4*x/reach)+.126*r*sin(z*1.85/r+.64*a))
  g=R(.128,.213)*r
  for j in range(6):
   t=j/5
   zz=height*(.28+.72*t)
   ps=[foot(.57*r,zz),foot(.948*r,zz*.744),foot(reach*.42,zz*.344),foot(reach*.711,zz*.095),foot(reach,-.034*size)]
   graft(ps,[g*.8,g*1.25,g*1.04,g*1.15,g*.76],.114*r)
  graft([foot(r,.063),foot(reach*.58,.026),foot(reach*.89,.015),foot(reach*1.18,-g*.595)],[g*1.81,g*1.91,g*1.2,g*.48],.16*r)
  for k in [-1,1]:
   q=foot(reach*.803,.082*r)
   wood([q,q+D*r*.626+B*r*k*.14,q+D*r*1.28+B*r*k*.459-Z*r*.047,q+D*r*1.85+B*r*k*.953-Z*r*.164],[.159*r,.127*r,.068*r,.014*r],'Roots',7)
 # Low fluting and a long healed lightning scar on the oldest specimen.
 for j in range(9):
  a=j*2.401
  t=R(.152,.436)
  q=np.linspace(.007,t,10)
  graft([axis(z)+vec(a+.128*sin(17*z+a))*rad(z)*(.978-.141*(z/t)**3) for z in q],np.linspace(r*.142,r*.061,10),.089*r)
 if var==2:
  graft([pt(.15,-1.37,.507),pt(-.074,-.721,.964),pt(-.233,-.567,1.716),pt(-.089,-.781,2.29)],[.329,.234,.157,.089],.094,(.89,1,1.48),True)
 for j in range(3 if var else 1):
  t=[.372,.267,.456][j]+.018*var
  d=vec(-1.667+j*1.73+.1*var)
  w=rad(t)
  p=axis(t)
  graft([p+d*w*.69,p+d*w*.963+Z*w*.17,p+d*w*1.16+Z*w*.31],[w*.293,w*.198,w*.139],.065*size)
  graft([p+d*w*1.437+Z*w*.37,p+d*w*1.06+Z*w*.31],[w*.204,w*.081],.023*size,carve=True)
build_trunk()
# Position on bole, direction in plan, spread and height at the outer fork.
forms=[
 [(.264,-152,.99,.347),(.342,12,1.124,.414),(.421,84,.922,.49),(.483,-59,1.038,.572),(.545,173,1.196,.623),(.605,17,.952,.711),(.675,119,.893,.783),(.756,-120,.716,.846),(.803,-16,.642,.90),(.91,145,.475,.987)],
 [(.46,-164,3.73,.588),(.508,32,3.97,.642),(.537,-55,3.41,.671),(.61,111,3.88,.717),(.64,172,3.659,.768),(.7,-9,3.62,.824),(.73,-107,3.1,.87),(.755,60,3.41,.917),(.823,149,2.64,.933),(.868,-42,2.61,.966),(.893,-166,2.094,1.003),(.962,28,1.417,1.026)],
 [(.384,171,6.156,.551),(.431,-18,6.573,.589),(.473,73,5.723,.673),(.523,-116,4.956,.712),(.576,130,6.051,.733),(.64,19,5.46,.792),(.665,-60,4.963,.821),(.704,-176,5.41,.851),(.737,91,4.287,.889),(.815,-17,4.46,.936),(.84,-114,3.496,.957),(.884,137,3.385,.984),(.914,57,2.913,1.0),(.951,-58,2.169,1.028)],
 [(.396,-154,4.967,.486),(.435,152,5.31,.58),(.493,36,3.094,.625),(.535,-79,3.257,.67),(.57,187,4.853,.693),(.632,99,3.731,.791),(.714,-31,3.596,.838),(.743,-151,3.724,.875),(.789,152,3.516,.943),(.844,29,2.754,.971),(.897,-95,2.04,.986),(.96,177,1.849,1.018)],
 [(.451,19,4.927,.566),(.51,153,4.123,.672),(.557,-58,3.85,.709),(.603,71,4.268,.767),(.641,-163,4.96,.796),(.687,-18,4.653,.853),(.719,126,3.68,.89),(.756,-97,4.196,.908),(.823,35,3.705,.954),(.87,154,3.11,.983),(.898,-43,2.421,1.009),(.965,95,2.063,1.019)]
]
form=forms[var]
limbs=[]
for j,(t,angle,span,h) in enumerate(form):
 seed(3205+127*j+var*956)
 a=radians(angle);D=vec(a);B=vec(a+pi/2)
 o=axis(t)
 sway=R(-.258,.212)*span
 limb=[]
 for f in np.linspace(0,1,11):
  run=span*(.711*f+.289*f**1.65)
  z=(h*H-o[2])*(.75*f+.25*f**2)+span*.087*sin(pi*f)+size*(.091*sin(11*f)+.041*sin(18*f))
  limb.append(o+D*run+Z*z+B*(sway*sin(pi*f)+size*.111*sin(8.24*f)))
 w=min(rad(t)*.64,span*.063)
 W=w*np.array([1,.91,.841,.742,.665,.594,.476,.398,.26,.153,.077])
 graft(limb[:5],np.maximum(W[:5],step*.979),min(.153*size,w*.67))
 wood(limb[3:] if lod<2 else limb[3::2]+[limb[-1]],W[3:] if lod<2 else np.r_[W[3::2],W[-1]],n=8)
 limbs.append(limb)
def vine():
 # Climbing liana, its runners, and pendant strands between two primary limbs.
 p=limbs[1][4];q=limbs[0][3]
 for i in range(quality(3,2,1)):
  target=limbs[[1,0,3][i]][[4,4,3][i]]
  phase=[.18,-2.76,1.66][i]
  P=[]
  for f in np.linspace(.014,.446,quality(53,24,10)):
   a=phase+f*7.45+.16*sin(31*f)
   P.append(axis(f)+vec(a)*(rad(f)+.04+.088*exp(-22*f)))
  c=P[-1]
  P+=[mix(c,target,t)-Z*(sin(pi*t)*[2.48,2.111,2.68][i])+X*.112*sin(9*t) for t in np.linspace(.045,1,quality(23,13,7))]
  rod('Ivy',P,np.linspace(.084,.027,len(P)),rgb(0x685739),quality(6,4,3))
  if lod==2:continue
  for k,p in enumerate(P[2:-1],2):
   if k%4==0:continue
   for sign in [-1,1]:
    d=unit(vec(phase+.52*k)*sign+Z*.23)
    u=np.cross(Z,d)
    L=.161+.111*sin(k+sign)**2
    v=p+L*.19*d
    rod('Ivy',[p,v],[.011,.005],rgb(0x52622b),3)
    Q=[v,v+L*(u*.377-d*.14),v+L*(u*.441+d*.28),v+L*(u*.218+d*.68),v+L*d,v+L*(-u*.218+d*.68),v+L*(-u*.441+d*.28),v+L*(-u*.377-d*.14),v+L*(d*.387+Z*.194)]
    col=mix(rgb(0x337137),rgb(0x92b348),.55+.36*sin(k*.74))
    emit('Ivy',Q,[[8,j,(j+1)%8] for j in range(8)],np.vstack([np.tile(col,(8,1)),col*1.23]))
def snag():
 for j,ang in enumerate([-.342,3.35]):
  D=vec(ang)
  p=axis(.328+.09*j)
  P=[p,p+D*.945+Z*.378,p+D*1.631+Z*1.138,p+D*2.416+Z*1.324,p+D*2.85+Z*1.955,p+D*3.476+Z*2.26]
  graft(P[:3],[.228,.185,.141],.109)
  rod('Deadwood',P[1:],[.17,.131,.103,.085,.046],rgb(0x84725e),quality(9,6,4))
  for i in [2,3,4]:
   b=vec(ang+(-1)**i*.917)
   Q=[P[i],P[i]+b*.23+Z*.26,P[i]+b*.52+Z*.318,P[i]+b*.62+Z*.618]
   rod('Deadwood',Q,[.083,.063,.042,.017],rgb(0x937e67),quality(6,4,3))
if var==4:
 snag();vine()
def extract():
 from scipy.ndimage import gaussian_filter
 np.maximum(field,(-.061-origin[2]-step*np.arange(dims[2]))[None,None,:],out=field)
 # Flying edges expects x to vary fastest in memory.
 im=vtkImageData();im.SetDimensions(*dims);im.SetOrigin(*origin);im.SetSpacing(step,step,step)
 scalars=numpy_to_vtk((-field).ravel(order='F'),deep=True)
 im.GetPointData().SetScalars(scalars)
 mc=vtkFlyingEdges3D();mc.SetInputData(im);mc.SetValue(0,0);mc.ComputeNormalsOff();mc.Update()
 target=quality([5800,12700,18600,14100,17400][var],3450,780)
 q=vtkQuadricDecimation();q.SetInputConnection(mc.GetOutputPort())
 q.SetTargetReduction(max(.05,1-target/mc.GetOutput().GetNumberOfCells()));q.VolumePreservationOn()
 filt=vtkWindowedSincPolyDataFilter();filt.SetInputConnection(q.GetOutputPort());filt.SetNumberOfIterations(12);filt.SetPassBand(.12);filt.NormalizeCoordinatesOn();filt.Update()
 surface=filt.GetOutput()
 V=vtk_to_numpy(surface.GetPoints().GetData()).astype(float)
 F=vtk_to_numpy(surface.GetPolys().GetData()).reshape(-1,4)[:,1:].copy()
 # Clean VTK surface
 # Remove isolated scraps of decimated surface before generating normals or UVs.
 from scipy.sparse import coo_matrix
 from scipy.sparse.csgraph import connected_components
 a=F.ravel();b=np.roll(F,1,axis=1).ravel()
 count,label=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(len(V),)*2),directed=False)
 if count!=1:
  keep=label==np.argmax(np.bincount(label))
  assert np.sum(~keep)<12
  F=(np.cumsum(keep)-1)[F[keep[F[:,0]]]]
  V=V[keep]
 x,y,z=V.T
 def sample(vol,P):return map_coordinates(vol,((P-origin)/step).T,order=1,mode='nearest')
 N=norm(np.stack([sample(field,V+e*step)-sample(field,V-e*step) for e in [X,Y,Z]],1))
 # Occlusion from sampled free space along the normal and at the base of folds.
 ao=np.clip(sample(field,V+.31*N)/.312,0,1)
 cavity=np.clip(1.14+z*1.4,.49,1)*(.48+.52*ao**.61)
 stain=.48+.23*np.sin(x*4.4+z*3.1+np.sin(6*y))+.18*np.cos(7*y+z*4.41)+.18*np.cos(z*11+x*7)
 channel=np.sin(4*x+3*y+np.sin(3*z+1.3*x))*.65+np.cos(x*2.8-2.39*y+z*.73)*.35
 wet=np.clip((size*.73-z)*.62+N[:,2]*.43+.8*stain-.362,0,.88)
 tint=mix(bark,rgb(0x617236),wet[:,None])

 if var==2:
  cavity*=1-.871*np.exp(-((x+.13)/.31)**2-((z-1.19)/.92)**2)*np.clip((y+1.)*3,0,1)
 # Patches of dark bark run up the shaft; on older specimens the feet bear moss.
 stripe=2.72*x-3.16*y+.253*np.sin(2.037*z+x*2.3)+.071*np.cos(z*3.7+y)
 channel=.53*channel+.47*np.sin(5*stripe)
 C=tint*(cavity*(.97+.103*channel+.103*N[:,2]))[:,None]
 V+=N*(channel*.014+stain*.007)[:,None]*size
 uv=np.stack([.5+.476*np.sin(stripe*.576),.248*z+.043*x-.052*y],1)
 emit('Trunk',V,F,C,N,uv)
extract()
buds=[]
def shoot(P,w):
 if lod==0:rod('Twigs',P,np.linspace(w,.214*w,len(P)),bark*1.094,3)
 else:
  d=unit(P[-1]-P[0]);v=unit(np.cross(d,Y if abs(d[1])<.88 else Z))
  W=v*np.linspace(w*1.33,w*.29,len(P))[:,None]
  emit('Twigs',np.stack([P-W,P+W],1),quilt(len(P),2),bark)
def fan(base,a,scale,key):
 seed(key)
 # An irregular spray of secondary twigs shares the end of a single scaffold.
 for i in range(5):
  ang=a+R(-.346,.367)+i*2.4
  d=vec(ang);b=vec(ang+pi/2)
  spread=R(.65,1.13)*scale
  height=R(.067,.37)*scale
  if i in (1,2):height+=.33*scale
  if i==4:spread*=.45;height+=.62*scale
  if i==3:height-=.23*scale
  if var==0:spread*=.73
  bend=R(-.215,.217)*spread
  P=[base+d*spread*t+b*bend*sin(pi*t)+Z*(t*height+.129*scale*sin(pi*t)) for t in (0,.37,.71,1.)]
  buds.append((P,ang,scale,key*13+i))
  if lod==2:
   if i==0:shoot([P[0],P[2]],.023*size)
  else:shoot(P,.016*size)

for j,((t,angle,span,h),limb) in enumerate(zip(form,limbs)):
 a=radians(angle);D=vec(a)
 W=min(.79*rad(t),span*.084)*np.array([1,.96,.884,.828,.701,.557,.466,.35,.237,.136,.066])
 for k in range(5,11):
  seed(501+43*j+k*247)
  if k<6 and j%3==1 or (k==4 and j>8):continue
  start=limb[k]
  turn=(-1 if k%2==0 else 1)*R(.643,1.59) if k<10 else R(-.33,.346)
  ang=a+turn;e=vec(ang)
  reach=R(.76,1.49)*size*(1 if k<9 else .62)
  gain=(R(.26,1.04) if k<9 else R(.064,.421))*size
  points=[start+(e*f+.261*(D-e)*f*(1-f))*reach+Z*(gain*f+.134*size*sin(f*5.9)) for f in [0,.25,.51,.77,1]]
  w=min(W[k]*.746,.082*size)
  if lod==2:shoot([start,points[4]],w)
  elif lod or w<.03:shoot(points,w)
  else:wood(points,w*np.array([1,.753,.613,.38,.155]),n=6)
  fan(points[-1],ang,size*R(.795,1.173),731+103*j+k*1010)
  if k==7 and j%3!=0:fan(points[2],ang+.89,size*.77,5472+j*17+k*103)
for j in range(4):
 a=1.011+j*2.33
 p=axis(1);q=p+size*(vec(a)*.631+Z*.362)
 shoot([p,mix(p,q,.512)+Z*.107*size,q],.031*size)
 fan(q,a,size*.93,13303+j)
leafCount=0
rg=np.random.default_rng(8483+var)
def wings(p,a):
 # Pendant fruits. Each nut bears two long, twisted calyx wings.
 d=vec(a);b=vec(a+pi/2)
 o=p+d*.06*size-Z*.228*size
 rod('Fruit',[p,mix(p,o,.55)+d*.031,o],[.012*size,.009*size,.008*size],rgb(0x88602d),4)
 for j in range(2 if not lod else 1):
  h=o+b*(.133*size*j)-Z*.068*j
  if j:rod('Fruit',[o,h],[.008,.005],rgb(0xa47236),3)
  L=R(.227,.331)*size
  rod('Fruit',[h+Z*L*.12,h,h-Z*.18*L,h-Z*L*.24],L*np.array([.067,.141,.112,.031]),rgb(0x905034),quality(7,4,3))
  for sign in [-1,1]:
   u=vec(a+j*1.371)*sign
   v=vec(a+j*1.371+pi/2)
   tone=rgb(pick([0xb45d36,0xb7763e,0xbe5939,0xa15327]))
   V=[];C=[]
   for f,w in [(0,.04),(.33,.081),(.71,.166),(.93,.118),(1,.014)]:
    center=h+L*(u*(.822*f+.112*sin(pi*f))+Z*(.94*f-.217*f*f))
    across=v*cos(f*1.677)+unit(Z-u)*sin(f*1.677)
    for k in [-1,0,1]:
     V.append(center+L*w*(k*across+.186*Z*(1-abs(k))))
     C.append(mix(tone,rgb(0xe1b669),f*.78)*(.937 if k else 1.119))
   emit('Fruit',V,quilt(5,3),C)
def flush(P,a,scale,key):
 global leafCount
 seed(key)
 fac=R(.77,1.12)
 m=(max(6,round([7,8,9,8,8][var]*fac)) if not lod else max(4,round(4.38*fac)))
 d=vec(a);tangent=unit(P[-1]-P[0])
 hue=mix(rgb([0x366e27,0x175739,0x1b5332,0x24582e,0x18432e][var]),rgb([0x96bb49,0x649a40,0x719641,0x79a142,0x518a3f][var]),R(.067,.931))
 bright=np.clip(.833+.226*P[-1][2]/H+.056*sin(P[-1][0]*2.7+P[-1][1]),.76,1.189)
 hue*=bright
 if lod==2:
  # Curved intersecting fans with cutouts at the silhouette.
  axis0=vec(a+pi/2)
  mid=mix(P[1],P[3],.56)
  L=unit(tangent+.096*Z)
  for alpha in (.053,1.614):
   across=axis0*cos(alpha)+unit(np.cross(axis0,L))*sin(alpha)
   width=(.49*size)*R(.892,1.19)
   span=np.linalg.norm(P[3]-P[1])*.52+(.452*size)
   up=unit(np.cross(L,across))
   V=[mid+L*span*f+across*width*u for f,u in [(-1,-1),(-1,1),(1,-1),(1,1)]]
   emit('Leaves',V,[[0,2,1],[1,2,3]],hue*np.array([[.8],[.94],[1.06],[1.2]]),np.tile(unit(.74*Z+.54*d+.25*up),(4,1)),[[.02,.01],[.48,.01],[.02,.99],[.48,.99]])
  return
 # Each blade is carried by a separate petiole, with an alternating left/right
 # pattern around a slightly rotating shoot. The youngest leaves are folded.
 order=np.arange(m)[:,None]
 t=np.clip(np.linspace(.124,.995,m)[:,None]+rg.uniform(-.14,.14,(m,1))/m,.09,1)
 start=np.column_stack([np.interp(t.ravel(),[0,.37,.71,1],np.array(P)[:,j]) for j in range(3)])
 forward=norm(np.diff(P,axis=0))[np.searchsorted([.37,.71],t.ravel())]
 lateral=norm(np.cross(Z,forward))
 vertical=norm(np.cross(forward,lateral))
 angle=R(-.72,.72)+order*pi+(t-.5)*R(-1.45,1.45)+rg.uniform(-.21,.21,(m,1))
 out=lateral*np.cos(angle)+vertical*np.sin(angle)
 tip=(order==m-1)
 flushTip=(key%5==1 or key%11==9)
 folded=tip*float(flushTip)

 if var and key%23==3:wings(start[1],a)
 ext=rg.uniform(.348,.486,(m,1))*size*(1.17 if var==0 else 1.099)*(1.27 if lod else 1.)*(1-.31*t**7)
 width=ext*rg.uniform(.241,.289,(m,1))*(1-.35*folded)*(1.09 if lod else 1.)
 D=norm(out+forward*(rg.uniform(.28,.87,(m,1))+.63*t+1.07*tip)+Z*(rg.uniform(-.61,.156,(m,1))+.31*t+.81*folded))
 B=norm(np.cross(Z,D));U=norm(np.cross(D,B))
 # Give petioles a slightly steeper angle than the mature blades.
 stalk=norm(D+.23*Z+.16*out)
 base=start+stalk*ext*rg.uniform(.138,.237,(m,1))
 radius=ext*rg.uniform(.010,.016,(m,1))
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
 stalkC=mix(rgb(0x62652e),rgb(0xb7b94d),t**1.63)
 emit('Petioles',stalkV,faces[None,:,:]+k*2*np.arange(m)[:,None,None],np.repeat(stalkC,2*k,0),stalkN)
 # Keep the raised centre line continuous from the stalk to the acuminate tip.
 tilt=rg.uniform(-.84,.84,(m,1))
 twist=rg.uniform(-.44,.44,(m,1))
 arch=rg.uniform(.077,.159,(m,1))*(1-.72*folded)
 bend=rg.uniform(-.058,.058,(m,1))
 fold=rg.uniform(-.247,-.088,(m,1))+.916*folded
 young=t**8
 warm=(key%8==3)
 pigment=mix(hue*rg.uniform(.91,1.13,(m,1)),rgb(0xd47440 if warm else 0xb3c958),young*(.93 if flushTip else .53))
 if key%17==1:pigment[0]=mix(pigment[0],rgb(0xa18d36),.77)
 V=[];C=[];N=[];uv=[]
 rows=[(0,.51),(.232,.966),(.52,1.11),(.796,1.002),(1,.357)] if not lod else [(0,.719),(.53,1.34),(1,.73)]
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
   rib=fold*abs(x)*sl
   V.append(center+width*(across*x+normal*rib))
   N.append(norm(normal-across*fold*side*1.74+.24*Z+.108*D+.08*d))
   C.append(pigment*(.861+.149*f+.069*sl+.058*(1-abs(side))))
   uv.append([.25+x*.171,.03+.94*f])
 count=len(rows)*len(cols)
 F=quilt(len(rows),len(cols))[:,::-1][None,:,:]+count*np.arange(m)[:,None,None]
 emit('Leaves',np.stack(V,1),F,np.stack(C,1).reshape(-1,3),np.stack(N,1),np.tile(uv,(m,1)))
 leafCount+=m
for x in buds:flush(*x)
if lod<2:
 R0=max(.23,r)
 for j in range([9,21,36,19,33][var]):
  seed(2993+var+j*95)
  a=R(0,tau)
  origin=vec(a)*R0*R(1.72,3.97)-Z*.009
  for i in range(int(R(4,10)) if not lod else 3):
   u=vec(R(0,tau));v=np.cross(Z,u);h=R(.071,.205)*S
   foot=origin+u*R(.012,.128)*S
   w=h*R(.024,.057)
   tip=foot+h*(u*R(.458,.952)+Z*R(.42,1.14))
   mid=mix(foot,tip,.44)+Z*h*.29
   tone=rgb(pick([0x757f31,0x596715,0x526236,0xa2843c,0x8c8234]))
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
  col=rgb(pick([0x9a7a28,0xa79a46,0x9f8836,0x7c913a]))
  emit('Litter',[o,o+d*.54-b,o+d*.91-b*.723+Z*.008,o+d+Z*.014,o+d*.94+b*.71+Z*.011,o+d*.53+b,o+d*.58+Z*.003],[[6,i,(i+1)%6] for i in range(6)],col)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Dau rai V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
g['extras']={'sprays':len(buds),'individualLeaves':leafCount,'lod':lod}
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
 drift=u+.009*noise(6,2)+.0032*noise(16,4)+.0012*noise(35,14)
 ridges=noise(58,4,drift)+.37*noise(96,12,drift)+.19*noise(101,23,drift)
 groove=np.clip((ridges-.73)*1.5,0,1)*np.clip(.66+.38*noise(9,7),.12,1)
 fine=noise(122,9,drift)
 pore=noise(151,36,drift)
 lichen=np.clip(noise(7,6)+.56*noise(28,25)+.22*pore-1.49,0,1)
 # Tapering fissures and raised weathered edges in the old bark.
 fracture=abs(np.sin(tau*(19*drift+.19*noise(14,3)+.05*noise(64,9))))
 fissure=np.clip((.28-fracture)*5,0,1)*np.clip(.72+.54*noise(25,6),0,1)
 light=.952-(.23 if aged else .143)*fissure-.226*groove+.065*noise(27,3,drift)+.037*pore+.063*fine+.018*noise(256,201)
 light+=.136*(np.roll(groove,1,1)-np.roll(groove,-1,1))
 light=np.clip(light,.31,1.18)
 light=.87*light+.13
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 # Smooth oval margins with a short point, asymmetric secondary veins
 # and finer branches. UV follows the three-dimensional centre rib.
 x=(u-.25)/.171
 y=(v-.03)/.94
 if lod!=2:
  t=np.clip(y,0.,1.)
  profile=(4*t*(1-t))**.478*(.94+.046*t)*(1-.86*t**9)
  profile+=.035*(1-t)**18
  xp=x-.018*np.sin(t*pi*2)
  ax=abs(xp)
  edge=profile-ax+.0045*np.sin(44*t+xp)*np.sin(pi*t)
  alpha=np.clip(.51+edge*75,0,1)*((y>=-.003)&(y<=1.001))
  primary=np.exp(-(xp/(.045-.027*t))**2)
  secondary=0.;fine=0.
  for i,at in enumerate([.046,.129,.219,.318,.412,.509,.596,.676,.751,.828,.903]):
   start=at+.017*np.sign(xp)*(-1)**i
   k=(.093+.046*(1-at))
   path=start+k*ax+.063*ax**3+.007*np.sin(7*ax+i)*ax
   taper=np.clip((profile-ax)*4,0.,1.)*(1-.39*ax)
   secondary=np.maximum(secondary,np.exp(-((y-path)/(.0073-.0033*np.minimum(ax,1)))**2)*taper)
   for j in range(1,4):
    z=ax-j*.192
    line=path+.062*np.sin(z*5)
    fine=np.maximum(fine,np.exp(-((y-line)/.0028)**2)*np.clip(6*z,0,1)*taper)
  light=.875+.036*np.tanh(xp*17)+.011*noise(33,45)+.009*noise(146,194)
  light+=.192*primary+.155*secondary+.071*fine+.057*np.exp(-(edge/.024)**2)
  light+=.035*np.sin(69*y-8*ax-4*ax**3)+.028*np.exp(-(xp/.156)**2)
 else:
  # The distant version keeps separate leaf tips and a continuous twig.
  alpha=np.zeros_like(x)
  light=.89+0*x
  xx=(u-.25)/.23
  yy=(v-.01)/.98
  alpha[(abs(xx)<.037)&(yy>.03)&(yy<.83)]=1
  for i in range(11):
   k=i%2*2-1
   a=.29+.08*sin(3*i)
   b=.153+.021*cos(i)
   ox=xx-k*(.31+.065*sin(i*1.51))
   oy=(yy-(.21+.061*i))*1.62
   tilt=k*(.48+.35*sin(i*1.3))
   X=ox*cos(tilt)+oy*sin(tilt)
   Y=oy*cos(tilt)-ox*sin(tilt)
   mask=np.clip((1-(X/(a*1.71))**2-(Y/b)**2)*24,0,1)
   alpha=np.maximum(alpha,mask)
   light=np.where(mask>0,.886+.061*sin(6.91*i)+.052*k*X+.054*np.tanh(55*Y),light)
 img=np.where((u<.5)[:,:,None],light[:,:,None]*[.99,1.,.965],img)
 if lod:img=np.where((u>=.5)[:,:,None],.92,img)
 img=np.concatenate([img,np.where(u<.5,alpha,1.)[:,:,None]],axis=2)
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if len(buds):
 packed=atlas()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo va la dau rai V1')]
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
 if name=='Leaves':g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.32)
 if name=='Leaves':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.397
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
