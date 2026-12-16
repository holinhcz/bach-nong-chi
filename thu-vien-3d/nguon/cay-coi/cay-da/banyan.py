"""Ficus benghalensis. Metres, z up. python3 banyan.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(3) or lod not in range(3):raise SystemExit('python banyan.py [0..2] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['da-lang', 'da-ben', 'da-rung']
stem=ids[var];dry=var==1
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
aged=True
r=[1.18,.99,1.11][var]
H=[8.52,7.16,11.18][var]
S=size=[1.26,1.19,1.25][var]
bark=rgb([0x8c7761,0x85735d,0x7d6d5e][var])
# Centrelines of the three old trees, from buried bole to leading shoot.
guides=[
 [(0,0,1.45),(-.13,.05,1.17),(.06,.05,.985),(.41,.14,.875),(.37,.17,.71),(-.35,.28,.454),(-.7,.35,.255),(-.24,.46,.117),(-.49,.55,.035)],
 [(0,0,1.16),(.04,.12,.99),(-.32,.17,.871),(-.94,.21,.764),(-1.37,.39,.57),(-1.21,.57,.49),(-1.59,.65,.286),(-2.1,.72,.149),(-2.24,.89,.036)],
 [(.51,0,1.15),(.58,.05,.984),(.81,.21,.786),(.88,.31,.704),(.45,.45,.611),(.25,.49,.505),(.57,.69,.365),(.995,.5,.187),(.86,.36,.032)]
][var]
curve=CubicSpline(np.linspace(0,1,len(guides)),np.array(guides)[:,:2],bc_type='natural')
rad=PchipInterpolator(np.linspace(0,1,len(guides)),np.array(guides)[:,2])
def axis(t):return pt(*curve(t),t*H)
# A union of tapered, bent volumes makes the flares and forks part of one surface.
step=quality(.049,.078,.105)
origin=pt(-8.3,-6.6,-1.42)
dims=np.ceil((pt(7.8,6.6,H+1.7)-origin)/step).astype(int)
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
def oldwood():
 t=np.linspace(0,1,33)
 graft([axis(x) for x in [-.029,*t]],[r*1.15,*np.maximum(.112,rad(t))],.11)
 # Intertwined buttress flutes, with spreading toes that sink below grade.
 seed(394+var)
 for i in range([11,9,9][var]):
  a=i*2.399+.31*var
  h=R(.373,.719)
  grip=R(.174,.296)
  twist=R(-.87,.69)
  path=[];width=[]
  for f in np.linspace(0,1,10):
   t=h*(1-.943*f)
   b=a+twist*(1-f)+.127*sin(i*4+6*f)
   path.append(axis(t)+vec(b)*rad(t)*(.59+.48*f**.54+.11*sin(9*f+i)))
   width.append(grip*(.44+.87*f+.318*sin(f*9+i)**2))
  b=a+.083*sin(i*4+6);D=vec(b);B=vec(b+pi/2);q=path[-1]
  reach=R(.91,1.73)
  path.extend([q+D*.37-Z*(q[2]-.205),q+D*reach*.77+B*.12-Z*(q[2]-.067),q+D*reach+B*.32-Z*(q[2]+.16)])
  width.extend([grip*1.19,grip*.65,.059])
  graft(path,width,.111,(1,1,1.17))
  for j in [-1,1]:
   p=path[-3]
   graft([p,p+D*.49+j*B*.28-Z*.134,p+D*R(.87,1.54)+j*B*.55-Z*.32],[grip*.69,.101,.038],.065)
 # Eroded hollows, with a smaller eye at the fork.
 if var==0:
  graft([pt(-.14,-1.54,.82),pt(-.17,-.78,1.04),pt(.09,-.515,1.37)],[.4,.375,.195],.124,(1,1,1.48),True)
  graft([pt(.49,-1.09,3.18),pt(.65,-.61,3.33),pt(.77,-.26,3.46)],[.24,.232,.118],.082,(.74,1,1.39),True)
 if var==1:
  graft([pt(-.13,-1.26,1.11),pt(-.17,-.566,1.37),pt(-.289,-.4,1.53)],[.376,.212,.147],.091,(.92,1,1.44),True)
 if var==2:
  graft([pt(.57,-1.4,.8),pt(.65,-.556,1.18),pt(.99,-.32,1.99)],[.51,.418,.167],.125,(.78,1,1.62),True)
  # A second trunk grown from an old prop. An open arch separates the boles.
  twin=[pt(-1.82,-.38,-.29),pt(-1.87,-.32,.45),pt(-1.94,-.28,1.58),pt(-1.69,-.035,2.86),pt(-1.96,.045,4.32),pt(-1.47,.226,5.74),pt(-1.09,.48,6.93),pt(-1.33,.41,8.24)]
  graft(twin,[.966,.776,.564,.437,.488,.375,.286,.17],.16)
  for i in range(6):
   a=i*tau/6
   D=vec(a)
   graft([twin[4],twin[3]+vec(a+.72)*.393,twin[2]+D*.54,twin[1]+D*.67,pt(-1.82,-.38,.115)+D*1.34,pt(-1.94,-.27,-.14)+D*2.136],[.128,.151,.164,.251,.21,.082],.089)
  graft([twin[3],pt(-1.064,.3,3.84),axis(.405)],[.33,.274,.37],.14)
  graft([axis(.54),pt(-.67,.4,6.12),twin[6]],[.312,.223,.19],.093)
def extract():
 from scipy.ndimage import gaussian_filter
 np.maximum(field,(-.061-origin[2]-step*np.arange(dims[2]))[None,None,:],out=field)
 # Flying edges expects x to vary fastest in memory.
 im=vtkImageData();im.SetDimensions(*dims);im.SetOrigin(*origin);im.SetSpacing(step,step,step)
 scalars=numpy_to_vtk((-field).ravel(order='F'),deep=True)
 im.GetPointData().SetScalars(scalars)
 mc=vtkFlyingEdges3D();mc.SetInputData(im);mc.SetValue(0,0);mc.ComputeNormalsOff();mc.Update()
 target=quality(38400,7700,2260)
 q=vtkQuadricDecimation();q.SetInputConnection(mc.GetOutputPort())
 q.SetTargetReduction(max(.05,1-target/mc.GetOutput().GetNumberOfCells()));q.VolumePreservationOn()
 filt=vtkWindowedSincPolyDataFilter();filt.SetInputConnection(q.GetOutputPort());filt.SetNumberOfIterations(12);filt.SetPassBand(.12);filt.NormalizeCoordinatesOn();filt.Update()
 surface=filt.GetOutput()
 V=vtk_to_numpy(surface.GetPoints().GetData()).astype(float)
 F=vtk_to_numpy(surface.GetPolys().GetData()).reshape(-1,4)[:,1:].copy()
 x,y,z=V.T
 def sample(vol,P):return map_coordinates(vol,((P-origin)/step).T,order=1,mode='nearest')
 N=norm(np.stack([sample(field,V+e*step)-sample(field,V-e*step) for e in [X,Y,Z]],1))
 # Occlusion from sampled free space along the normal and at the base of folds.
 ao=np.clip(sample(field,V+.31*N)/.312,0,1)
 cavity=np.clip(1.14+z*1.4,.49,1)*(.48+.52*ao**.61)
 stain=.48+.23*np.sin(x*4.4+z*3.1+np.sin(6*y))+.18*np.cos(7*y+z*4.41)+.18*np.cos(z*11+x*7)
 channel=np.sin(4*x+3*y+np.sin(3*z+1.3*x))*.65+np.cos(x*2.8-2.39*y+z*.73)*.35
 wet=np.clip((1.13-z)*.62+N[:,2]*.43+.8*stain-.362,0,.88)
 tint=mix(bark,rgb(0x617236),wet[:,None])
 # Darken cavities below the brow, leaving the lip in sunlight.
 xx,yy,zz=[(-.16,-1.09,1.03),(-.183,-.873,1.315),(.633,-.884,1.05)][var]
 hole=np.exp(-((x-xx-.218*(z-zz))/.51)**2-((z-zz)/.91)**2)
 cavity*=1-.85*hole*np.clip((y-yy+.03)*2.66,0,1)
 if var==0:cavity*=1-.68*np.exp(-((x-.62)/.243)**2-((z-3.32)/.36)**2)*np.clip(3*(y+.81),0,1)
 C=tint*(cavity*(.977+.108*channel+.14*N[:,2]))[:,None]
 V+=N*(channel*.022+stain*.012)[:,None]
 uv=np.stack([.5+.478*np.sin(1.47*x+1.05*y+.25*np.sin(3*z+.34*y)+.36*channel),.37*z+.075*x-.08*y],1)
 emit('Trunk',V,F,C,N,uv)
oldwood()
def column(p,j):
 seed(1511+j)
 u=vec(j*2.149);v=vec(j*2.149+pi/2)
 width=R(.147,.236)
 foot=p-Z*p[2]+u*R(.31,.69)
 path=[];W=[]
 for t in np.linspace(0,1,10):
  q=mix(p,foot,t)+v*(.19*sin(pi*t*1.78)+.036*sin(t*14.3))+u*.111*sin(t*6.)
  path.append(q)
  W.append(width*(.763+.211*cos(t*6.48)+.56*(1-t)**8+1.471*t**8))
 graft(path,W,.079)
 for i in range(3):
  a=j+i*2.095
  ps=[q+vec(a+1.72*sin(k*.57)+k*.45)*w*.89 for k,(q,w) in enumerate(zip(path[:-1],W))]
  ps.extend([foot+vec(a)*.429+Z*.16,foot+vec(a)*.832-Z*.098])
  graft(ps,[w*.458 for w in W[:-1]]+[.109,.046],.061)
  if not lod and i in (0,2):
   # Younger roots winding around an established prop.
   skin=[path[0]]
   for k in range(1,9):
    skin.append(path[k]+vec(a+.69+.75*sin(k*.47)+k*.53)*W[k]*1.09)
   skin.extend([foot+vec(a+.7)*.47+Z*.126,foot+vec(a+.7)*.72-Z*.111])
   wood(skin,[.061,.053,.046,.049,.054,.067,.058,.047,.071,.057,.019],'AirRoots',6)
def curtain(p,j):
 seed(9817+j)
 for i in range(quality(7,4,2)):
  h=p[2]*R(.204,.839)
  a=R(0,tau)
  d=vec(a);b=vec(a+pi/2)
  radius=R(.011,.036) if i else .046
  P=[];W=[]
  drift=R(.053,.29)
  for t in np.linspace(0,1,quality(12,7,5)):
   P.append(p-Z*t*h+d*(drift*(1-exp(-7*t))+.022*sin(12*t))+b*(.056*sin(5*t)+.018*t*sin(18*t+a)))
   W.append(radius*(1.16-.966*t+.67*exp(-14*t)))
  rod('AirRoots',P,W,bark*R(.78,1.16),quality(5,3,3))
  if not lod and i%2==0:
   w=P[4]
   rod('AirRoots',[w,w+d*.086-Z*.126,w+d*.139-Z*h*.21,w+d*.16-Z*h*.42],[radius*.52,radius*.46,radius*.32,.0035],bark*.961,3)
# Height along trunk, compass angle, reach, height at tip, bow.
form=[
 [(.335,173,6.83,4.03,.82),(.353,-8,7.14,4.41,.55),(.373,65,6.28,4.732,.66),(.42,-118,5.93,4.997,.83),(.486,-48,5.446,5.441,.48),(.533,119,6.13,5.68,.53),(.587,-168,5.363,6.41,.34),(.626,21,5.442,6.24,.36),(.68,-86,4.288,6.666,.08),(.724,82,4.39,7.42,.39),(.768,143,3.595,7.87,.315),(.796,-21,4.509,7.82,.29),(.86,-142,2.57,8.462,.41),(.913,38,2.499,8.718,.24),(.966,-69,1.66,9.111,.113)],
 [(.284,193,7.532,2.14,1.063),(.344,139,6.564,3.364,.79),(.367,5,5.73,3.412,.59),(.398,-68,5.271,3.641,.81),(.466,64,5.12,4.42,.514),(.515,-148,5.48,4.52,.51),(.573,18,4.856,4.963,.415),(.63,109,4.646,5.4,.53),(.703,-32,3.805,5.923,.315),(.721,174,4.365,6.11,.14),(.796,-85,3.814,6.34,.309),(.829,51,3.094,6.633,.19),(.92,-169,2.352,7.246,.212),(.957,-8,1.793,7.396,.18)],
 [(.34,11,5.967,5.11,.637),(.4,-93,4.68,5.656,.82),(.418,124,5.321,6.176,.37),(.47,183,4.4,6.077,.631),(.536,-49,5.163,7.122,.523),(.567,62,4.946,7.87,.382),(.598,-131,3.76,7.995,.53),(.653,155,3.47,8.51,.39),(.703,8,4.28,8.967,.485),(.733,88,3.852,9.657,.325),(.786,-84,3.149,9.79,.11),(.813,172,3.889,10.526,.445),(.868,-13,2.865,10.86,.093),(.928,135,2.48,11.067,.149),(.969,-51,1.86,11.591,.265)]
][var]
props=[{(0,5),(0,7),(1,6),(2,6),(3,5),(4,6)}, {(0,4),(1,6),(2,5),(2,7),(4,6)}, {(0,6),(1,5),(2,6),(3,6),(4,5)}][var]
limbs=[]
for j,(t,angle,span,h,lift) in enumerate(form):
 seed(3802+j*215+var*941)
 a=radians(angle);D=vec(a);B=vec(a+pi/2)
 o=axis(t)
 if var==2 and j in (3,6,7):
  o=[pt(-1.96,.045,4.32),pt(-1.09,.48,6.93),pt(-1.33,.41,8.24)][[3,6,7].index(j)]
 limb=[]
 sway=R(-.18,.156)*span
 for f in np.linspace(0,1,11):
  z=(h-o[2])*(f*.893+.107*f**4)+lift*sin(pi*f)+size*(.14*sin(f*7.41)+.09*sin(f*14.8))
  limb.append(o+D*(span*(.79*f+.21*f*f))+Z*z+B*(sway*sin(pi*f)+size*.14*sin(11.63*f)))
 width=min(max(.126,rad(t)*.814),span*(.087 if j<5 else .069))
 W=width*np.array([1,.998,.851,.768,.673,.534,.402,.296,.191,.107,.058])
 end=8 if (j,7) in props else 7
 graft(limb[:end],W[:end],min(.201,width*.47))
 limbs.append(limb)
 wood(limb[4:],W[4:]*[.864,.995,1.046,1,1,1,1],n=10)
 for k in (4,5,6,7):
  if (j,k) in props:column(limb[k],j*10+k)
  if (j,k) in props or (j<7 and (k*3+j)%4==2) or (k==7 and j<5):curtain(limb[k],j*10+k)
# Additional fine terrestrial rootlets taper into the soil.
seed(6101+var)
for i in range(quality(18,10,5)):
 a=i*2.4+.27;u=vec(a);v=vec(a+pi/2)
 reach=R(1.87,3.214)
 if -2.27<atan2(u[1],u[0])<-.89:continue
 x=axis(.038)
 P=[x,x+u*.94-Z*.064,u*1.49+v*.119+Z*.113,u*1.786+v*.207+Z*.056,u*reach+v*.441-Z*.068]
 wood(P,[.12,.151,.079,.051,.022],'Roots',6)
def stonebank():
 # Roots follow the sloping surface of a fractured sandstone ledge.
 from scipy.spatial import ConvexHull
 seed(165)
 def block(o,ext,count):
  V=[];C=[]
  for z,mag in [(-.56,.78),(-.21,1.),(.43,.96),(.81,.74),(.957,.418)]:
   for j in range(count):
    a=j*tau/count+.14*z
    d=vec(a)
    d=np.sign(d)*abs(d)**.79
    V.append(o+(d*mag*(1+.041*sin(5*a)+.057*sin(a*3+z))+Z*(z+.09*sin(4*a)+d[0]*.086))*ext)
  V=np.array(V);h=ConvexHull(V)
  F=h.simplices.copy();N=h.equations[:,:3]
  A,B,C=V[F].transpose(1,0,2)
  neg=(np.cross(B-A,C-A)*N).sum(1)<0;F[neg]=F[neg,::-1]
  q=V[F].mean(1)
  moss=np.clip(.15+.42*N[:,2]+.37*np.cos(q[:,0]*5+q[:,1]*1.8+q[:,2]*2.631),0,.89)
  col=mix(rgb(0x898982),rgb(0x748049),moss[:,None]**1.68)
  col*=np.clip(.815+.33*q[:,2:],.52,1.078)
  sm=np.zeros_like(V)
  for i in range(3):np.add.at(sm,F[:,i],N)
  emit('Stone',V[F],np.arange(F.size),np.repeat(col,3,0),norm(.49*N[:,None,:]+.51*norm(sm)[F]))
  return h.equations
 ledge=block(pt(-2.35,-.934,.082),pt(1.38,1.067,.866),quality(17,12,8))
 for i,(x,y,w) in enumerate([(-3.61,-.374,.896),(-2.99,-1.81,.518),(-1.55,-1.79,.51),(-2.94,.436,.67),(-4.06,-1.377,.319),(-2.15,-1.99,.26),(-3.54,-1.694,.283)]):
  block(pt(x,y,.024),pt(w,w*.814,w*.66),quality(10,8,6))
 for i in range(quality(21,9,0)):
  x=R(-4.16,-.94)
  w=R(.04,.156)
  block(pt(x,-2.19+.21*sin(6*x),.007),pt(w,w*.76,w*.52),6)
 for i,a in enumerate([-2.64,-1.971,-1.452,-.81,2.92]):
  P=[axis(.226),pt(-.78,-.458,1.139),pt(-1.415,-.689+.24*sin(a),.86)]
  W=[.28,.291,.224];R0=[.186,.138,.207,.11,.148][i]
  center=pt(-2.35,-.934,.082)
  for t in np.linspace(0,1,quality(24,14,9)):
   d=unit(vec(a+.17*sin(7*t+i))*t**1.6+X*(1-t)*.458+Z*(.87-t))
   den=ledge[:,:3]@d
   vv=den>0
   hit=np.min((-(ledge[:,:3]@center+ledge[:,3]))[vv]/den[vv])
   w=R0*(1-.52*t)
   P.append(center+d*(hit+w*.271));W.append(w)
  P.extend([P[-1]+vec(a)*.18-Z*.088,P[-1]+vec(a)*.43-Z*.18]);W.extend([.056,.013])
  wood(P,W,'Roots',9)
def silk():
 # The sash is draped over a convex section of the actual bark, including folds.
 from scipy.spatial import ConvexHull
 n=quality(135,80,46)
 a=np.linspace(-1.223,tau-1.223,n)
 heights=np.linspace(1.34,2.51,28)
 bounds=[]
 for z in heights:
  center=axis(z/H)
  rays=np.stack([np.cos(a),np.sin(a),a*0],1)
  steps=np.linspace(.48,1.92,120)
  pts=center+rays[:,None,:]*steps[None,:,None]
  v=map_coordinates(field,((pts-origin)/step).transpose(2,0,1),order=1)
  shell=(steps*(v<0)).max(1)
  poly=ConvexHull((rays*shell[:,None])[:,:2])
  eq=poly.equations
  bounds.append(np.min(-eq[:,2]/np.maximum(1.e-8,rays[:,:2]@eq[:,:2].T),1))
 def wrap(x):
  z=1.916+.11*np.cos(a+1.2)+.142*np.sin(2*a+.51)+.026*np.cos(5*a)+x*(.196+.046*np.sin(3*a))
  y=np.array([np.interp(t,heights,rr) for t,rr in zip(z,np.array(bounds).T)])
  y+=.093+.021*np.cos(9*x+2*np.sin(a*3))+.013*np.cos(18*x+a*3)
  return np.column_stack([curve(z/H),z])+rays*y[:,None]
 cols=[(-1,.69),(-.942,1),(-.897,2),(-.833,2),(-.791,1),(-.513,.74),(-.224,1.11),(.053,.83),(.351,.99),(.684,.719),(.798,.985),(.823,2),(.895,2),(.932,1),(1,.71)]
 red=rgb(0xae2522);gold=rgb(0xd7943b)
 V=np.stack([wrap(x) for x,c in cols])
 C=np.vstack([np.tile(red*c if c<2 else gold,(n,1)) for x,c in cols])
 emit('Silk',V,quilt(len(cols),n)[:,::-1],C)
 anchor=wrap(0)[0];d=vec(a[0]);B=vec(a[0]+pi/2)
 for i in [-1,1]:
  # A tied knot with two unrolled ends of unequal length.
  ctr=anchor+d*.173
  P=[anchor,ctr+B*.12*i,ctr+B*.236*i+Z*.095,ctr+B*.39*i+Z*.088,ctr+B*.28*i-Z*.033,ctr]
  rod('Silk',P,[.08,.084,.069,.058,.054,.067],red*1.134,8)
  parts=[];colors=[]
  for t in np.linspace(0,1,quality(27,16,9)):
   p=ctr-Z*(t*(.988+.173*i))+B*i*(.45*t+.081*sin(4*t))+d*(.26*t+.127*sin(6*t)+.203*t**4)
   for b in [-1,-.84,0,.84,1]:
    parts.append(p+B*b*.123+d*.032*(cos(4*b+10*t)+b*2*sin(8*t))+Z*b*.044*t**4)
    colors.append((gold if .87<t<.933 else red)*(.885+.131*cos(b*4+t*11)))
  emit('Silk',parts,quilt(len(parts)//5,5),colors)
 rod('Silk',[anchor+B*.108,anchor+d*.211,anchor-B*.125],[.123,.156,.139],red*.943,10)
def climbers():
 # Overhanging lianas attached to real points along the forest limbs.
 seed(76891)
 for j,(m,i,k) in enumerate([(3,3,6),(0,4,7),(6,2,5),(2,4,7),(1,4,7)]):
  p,q=limbs[m][i],limbs[m][k];depth=[1.62,1.214,2.36,1.07,1.375][j]
  ts=np.linspace(0,1,quality(30,18,9))
  P=[mix(p,q,t)-Z*(sin(t*pi)*depth)+X*.066*sin(t*13) for t in ts]
  rod('Ivy',P,np.linspace(.032,.013,len(ts)),rgb(0x635934),quality(5,3,3))
  for k,t in enumerate(ts[1:-1]):
   if k%3==2:continue
   base=P[k+1];D=unit(vec(k*2.51+j)*.81-Z*.93)
   b=unit(np.cross(D,Z));side=unit(np.cross(b,D))
   h=R(.138,.273)
   stem=base+D*.047
   rod('Ivy',[base,stem],[.008,.005],rgb(0x668538),3)
   A=[stem,stem+b*h*.367-D*h*.07,stem+b*h*.42+D*h*.271,stem+b*h*.217+D*h*.673,stem+D*h,stem-b*h*.217+D*h*.673,stem-b*h*.42+D*h*.271,stem-b*h*.367-D*h*.07,stem+D*h*.41+side*h*.124]
   tone=mix(rgb(0x408035),rgb(0x9fb944),R(.04,.92))
   emit('Ivy',A,[[8,h,(h+1)%8] for h in range(8)],np.vstack([tone*np.ones((8,3)),tone*1.21]))
if var==0:silk()
if var==1:stonebank()
if var==2:climbers()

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
 for i in range(6):
  ang=a+R(-.346,.367)+i*2.4
  d=vec(ang);b=vec(ang+pi/2)
  spread=R(.65,1.13)*scale
  height=R(.067,.37)*scale
  if i in (1,4):height+=.33*scale
  if i==5:spread*=.45;height+=.62*scale
  if i==3:height-=.23*scale
  if var==1 and base[0]<-6:height-=.49*scale
  bend=R(-.215,.217)*spread
  P=[base+d*spread*t+b*bend*sin(pi*t)+Z*(t*height+.129*scale*sin(pi*t)) for t in (0,.37,.71,1.)]
  buds.append((P,ang,scale,key*13+i))
  if lod==2:
   if i<5:shoot([P[0],P[2]],.023*size)
  else:shoot(P,.016*size)

for j,((t,angle,span,h,lift),limb) in enumerate(zip(form,limbs)):
 a=radians(angle);D=vec(a)
 W=min(.79*rad(t),span*.084)*np.array([1,.96,.884,.828,.701,.557,.466,.35,.237,.136,.066])
 for k in range(4,11):
  seed(501+43*j+k*247)
  if k<6 and j%3==1 or (k==4 and j>8):continue
  start=limb[k]
  turn=(-1 if k%2==0 else 1)*R(.643,1.59) if k<10 else R(-.33,.346)
  ang=a+turn;e=vec(ang)
  reach=R(.793,1.58)*size*(1 if k<9 else .62)
  gain=(R(.26,1.04) if k<9 else R(.064,.421))*size
  points=[start+(e*f+.261*(D-e)*f*(1-f))*reach+Z*(gain*f+.134*size*sin(f*5.9)) for f in [0,.25,.51,.77,1]]
  w=min(W[k]*.746,.082*size)
  if lod==2:shoot([start,points[2],points[4]],w)
  elif w<.03:shoot(points,w)
  else:wood(points,w*np.array([1,.753,.613,.38,.155]),n=6)
  fan(points[-1],ang,size*R(.762,1.137),731+103*j+k*1010)
  if k in (6,8) and j%2==0:fan(points[2],ang+.89,size*.77,5472+j*17+k*103)
for j in range(4):
 a=1.011+j*2.33
 p=axis(1);q=p+size*(vec(a)*.631+Z*.362)
 shoot([p,mix(p,q,.512)+Z*.107*size,q],.031*size)
 fan(q,a,size*.93,13303+j)
leafCount=0
rg=np.random.default_rng(8483+var)
def fig(origin,out,base):
 # Short fruit stalk, swollen neck, speckled skin and a recessed ostiole.
 rad=R(.036,.051)*base
 axis=unit(.56*out-Z)
 side=unit(np.cross(axis,X));up=np.cross(axis,side)
 col=rgb(pick([0x9d4328,0xc46827,0xa32019,0xa69132,0x98a33c]))
 top=origin+axis*rad*.82
 lower=top+axis*rad*.30
 rod('Fruit',[origin,lower],[rad*.111,rad*.15],rgb(0x77783a),3)
 n=8 if not lod else 5
 a=tau*np.arange(n)/n
 ring=np.cos(a)[:,None]*side+np.sin(a)[:,None]*up
 profile=[(.03,.05),(.24,.59),(.73,.955),(1.29,.93),(1.77,.607),(1.91,.206),(1.79,.074)] if not lod else [(0,.06),(.59,.92),(1.47,.86),(1.89,.17)]
 V=[];N=[];C=[]
 for i,(z,w) in enumerate(profile):
  V.extend(top+rad*(ring*w+axis*z))
  N.extend(norm(ring*w+axis*(z-.98)))
  C.extend((col if i<len(profile)-1 else rgb(0x552c1c))*rg.uniform(.862,1.14,(n,1))*(1.14-.127*z))
 k=len(profile);j=(k-1)*n
 V.append(top+axis*1.82*rad);N.append(axis);C.append(rgb(0x3e1e11))
 faces=np.vstack([rings(k,n),[[j+h,j+(h+1)%n,k*n] for h in range(n)]])
 emit('Fruit',V,faces,C,N)
def flush(P,a,scale,key):
 global leafCount
 seed(key)
 fac=R(.77,1.12)
 m=(max(6,round([9,9,9][var]*fac)) if not lod else max(4,round(5.7*fac)))
 d=vec(a);tangent=unit(P[-1]-P[0])
 hue=mix(rgb([0x1b5132,0x285c36,0x194e36][var]),rgb([0x72a44c,0x83a045,0x589246][var]),R(.067,.931))
 bright=np.clip(.833+.226*P[-1][2]/H+.056*sin(P[-1][0]*2.7+P[-1][1]),.76,1.189)
 hue*=bright
 if lod==2:
  # Curved intersecting fans with cutouts at the silhouette.
  axis0=vec(a+pi/2)
  mid=mix(P[1],P[3],.56)
  L=unit(tangent+.096*Z)
  for alpha in (.053,1.614):
   across=axis0*cos(alpha)+unit(np.cross(axis0,L))*sin(alpha)
   width=(.474 if var!=1 else .459)*R(.892,1.19)
   span=np.linalg.norm(P[3]-P[1])*.52+(.435 if var!=1 else .427)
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
 if key%19==1:
  fig(start[1],out[1],size)
  if key%3:fig(start[1],-out[1],size*.92)
 ext=rg.uniform(.335,.444,(m,1))*[1.306,1.241,1.288][var]*(1.23 if lod else 1.)*(1-.39*t**7)
 width=ext*rg.uniform(.232,.284,(m,1))*(1-.35*folded)*(1.09 if lod else 1.)
 D=norm(out+forward*(rg.uniform(.28,.87,(m,1))+.63*t+1.07*tip)+Z*(rg.uniform(-.47,.17,(m,1))+.31*t+.81*folded))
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
 arch=rg.uniform(.053,.138,(m,1))*(1-.72*folded)
 bend=rg.uniform(-.058,.058,(m,1))
 fold=rg.uniform(-.247,-.088,(m,1))+.916*folded
 young=t**8
 warm=(key%11==9)
 pigment=mix(hue*rg.uniform(.91,1.13,(m,1)),rgb(0xcf743d if warm else 0xb3c958),young*(.93 if flushTip else .53))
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
 R0=1.055
 for j in range([42,36,39][var]):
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
 piles=[vec(R(0,tau))*R(1.96*r,[4.21,4.71,4.06][var]) for i in range(9)]
 for j in range(quality(112,42,0)):
  o=piles[j%9]+vec(R(0,tau))*R(.06,.639)*S+Z*.002
  d=vec(R(0,tau))*R(.109,.259)*S
  b=np.cross(Z,d)*(.23)
  col=rgb(pick([0x9a7a28,0xa79a46,0x9f8836,0x7c913a]))
  emit('Litter',[o,o+d*.54-b,o+d*.91-b*.723+Z*.008,o+d+Z*.014,o+d*.94+b*.71+Z*.011,o+d*.53+b,o+d*.58+Z*.003],[[6,i,(i+1)%6] for i in range(6)],col)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Cay da V10'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 light=.952-.236*fissure-.226*groove+.065*noise(27,3,drift)+.037*pore+.063*fine+.018*noise(256,201)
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
  profile=(4*t*(1-t))**.538*(1.015-.161*t)*(1-.74*t**7)
  profile+=.035*(1-t)**18
  xp=x-.018*np.sin(t*pi*2)
  ax=abs(xp)
  edge=profile-ax+.0045*np.sin(44*t+xp)*np.sin(pi*t)
  alpha=np.clip(.51+edge*75,0,1)*((y>=-.003)&(y<=1.001))
  primary=np.exp(-(xp/(.045-.027*t))**2)
  secondary=0.;fine=0.
  for i,at in enumerate([.068,.167,.284,.411,.541,.675,.798,.888]):
   start=at+.017*np.sign(xp)*(-1)**i
   k=(.127+.044*(1-at))
   path=start+k*ax+.108*ax**3+.007*np.sin(7*ax+i)*ax
   taper=np.clip((profile-ax)*4,0.,1.)*(1-.39*ax)
   secondary=np.maximum(secondary,np.exp(-((y-path)/(.0073-.0033*np.minimum(ax,1)))**2)*taper)
   for j in range(1,4):
    z=ax-j*.192
    line=path+.062*np.sin(z*5)
    fine=np.maximum(fine,np.exp(-((y-line)/.0028)**2)*np.clip(6*z,0,1)*taper)
  light=.875+.036*np.tanh(xp*17)+.011*noise(33,45)+.009*noise(146,194)
  light+=.192*primary+.136*secondary+.071*fine+.057*np.exp(-(edge/.024)**2)
  light+=.024*np.sin(57*y-9*ax-6*ax**3)+.028*np.exp(-(xp/.156)**2)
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
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo va la da V10')]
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
