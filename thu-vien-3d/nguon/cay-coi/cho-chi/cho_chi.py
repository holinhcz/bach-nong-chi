"""Parashorea chinensis. Metres, z up. python3 cho_chi.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(3) or lod not in range(3):raise SystemExit('python cho_chi.py [0..2] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['cho-truong-thanh','cho-dai-thu','cho-ngan-nam']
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
 if lod==0 and (main or (roots and var!=2) or (not roots and W[0]>.051)) and len(P)>4:
  amount=2 if main or roots or W[0]>.051 else 1
  steps=np.interp(np.arange((len(P)-1)*amount+1)/amount,np.arange(len(P)),d)
  P=CubicSpline(d,P,bc_type='natural')(steps)
  W=PchipInterpolator(d,W)(steps)
  d=steps
 if not main and not roots and lod==0:
  W[:2]*=[1.16,1.025]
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
aged=var>0
H=[21.4,32.8,28.6][var]
r=[.583,1.165,1.619][var]
S=size=[1.49,2.247,2.19][var]
bark=rgb([0x988570,0x897662,0x7c6b58][var])
guide=[
 [(0,0),(.037,-.018),(.27,-.22),(.428,-.23),(.249,-.096),(-.168,.18),(-.097,.23),(.382,.135),(.58,.22)],
 [(0,0),(-.068,.032),(-.139,-.051),(.087,-.111),(.367,.103),(.344,.254),(.002,.14),(-.291,.163),(-.45,.144)],
 [(0,0),(.322,.121),(.24,.401),(-.262,.464),(-1.16,.254),(-1.483,-.043),(-.81,-.13),(-.442,-.441),(-1.73,.419)]
][var]
curve=CubicSpline(np.linspace(0,1,9),guide,bc_type='natural')
rad=PchipInterpolator([0,.05,.155,.4,.54,.62,.76,.88,1],r*np.array([1.36,1.18,1.02,.903,.819,.742,.53,.284,.082]))
def axis(t):return pt(*curve(t),t*H)
step=quality(.033,.051,.071)*size
extent=[6.3,9.65,11.24][var]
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
# Buttresses use a continuous surface swept from the trunk down to the root tips.
# A narrower top edge, a low knuckle and fluted sides distinguish them from round roots.
def plate(a,length,height,g,index):
 D=vec(a);B=vec(a+pi/2)
 wave=R(-.156,.156)
 curl=R(-.202,.202)
 def bend(u):
  return length*(wave*u*np.sin(u*4.78)+curl*u*u*.34+.016*np.sin(9*u+.84*index)*u)
 def foot(u,h):
  return D*(length*u)+B*bend(u)+Z*h
 edge=length*D
 lo=np.maximum(0,np.floor((np.minimum(edge,0)-[length*.46,length*.46,.84]-origin)/step).astype(int))
 hi=np.minimum(dims,np.ceil((np.maximum(edge,0)+[length*.46,length*.46,height+1.15]-origin)/step).astype(int))
 vol=field[tuple(slice(x,y) for x,y in zip(lo,hi))]
 x,y,z=[(np.arange(lo[i],hi[i],dtype='f')*step+origin[i]).reshape([(-1 if i==j else 1) for j in range(3)]) for i in range(3)]
 # Slice in height to keep working memory bounded.
 for k in range(0,vol.shape[2],12):
  z0=z[:,:,k:k+12]
  Q=vol[:,:,k:k+12]
  Bx=curve(np.clip(z0/H,0,1))
  x0=x-Bx[...,0];y0=y-Bx[...,1]
  u=(x0*D[0]+y0*D[1])/length
  t=np.clip((u-.134)/.866,0,1)
  crest=height*(.015+.985*(1-t)**(2.48+.654*sin(index*4))+.035*np.sin(10*t+index)*np.sin(pi*t))+.11*g
  crest+=height*(.036+.025*cos(3*index))*np.exp(-((t-.59-.105*sin(index*1.71))/.111)**2)
  crest+=height*(.029*np.sin(17*t+index*2.38)+.011*np.cos(25*t-2*index))*np.sin(pi*t)**2
  crest=np.maximum(crest,g*1.05)
  centre=bend(u)+g*.58*np.sin(z0*1.75/r+u*9)*np.sin(t*pi)
  w=g*(1.53-.77*u+.188*np.cos(16*u+1.176*index))*(.73+.49*np.exp(-np.maximum(z0,0)/r))
  w*=1+.119*np.sin(31*u+z0*2.13/r+index)*np.sin(t*pi)
  w*=1-.47*np.clip((u-.76)*3.76,0,1)
  off=abs(x0*B[0]+y0*B[1]-centre)-w
  cap=np.maximum((z0-crest)/np.sqrt(1+(height*2.03/length*(1-t)**1.4)**2),length*np.maximum(-u,u-1))
  radius=g*(.48-.24*t)
  # Smooth intersection of the shoulders and the top rail.
  v=np.maximum(off,cap)+np.maximum(0,radius-abs(off-cap))**2/(4*radius)
  fillet=r*(.264-.162*t)
  Q[:]=np.minimum(v,Q)-np.maximum(0,fillet-abs(v-Q))**2/(4*fillet)
 graft([foot(u,z*r) for u,z in [(.14,.18),(.42,.093),(.661,.131),(.79,.075),(.91,.052),(1.066,-.074)]],
       g*np.array([2.48,1.71,1.39,1.28,.78,.28]),.171*r)
 # Branching spine on one face of the root plate. Fuse its base into the wood.
 side=(-1)**index
 graft([foot(u,r*z)+B*g*offset*side for u,z,offset in [(.21,.59,.39),(.31,.45,.71),(.418,.231,1.05),(.507,.111,1.65),(.58,.048,2.75),(.68,-.078,3.67)]],g*np.array([1.22,1.18,1.13,.927,.63,.17]),.214*r)
 for k in range(1 if lod==2 else 2):
  rr=random.Random(185*var+317*index+k).uniform
  sign=(-1 if index%2 else 1)*(1-2*k)
  u=(.66 if lod==2 else .783) if not k else .492
  base=foot(u,.044*r if not k else .077*r)
  d=D*(rr(.91,1.79)*r+(.89-u)*length)+B*(bend(u+.15)-bend(u))*.83
  turn=B*rr(.54,1.33)*r*sign
  w0=g*(.83 if not k else .889)
  P=[base,base+d*.22+turn*.095+Z*.066*r,base+d*.39+turn*.347,base+d*.53+turn*.686-Z*.034*r,base+d*.78+turn*.84+Z*.002*r,base+d+turn-Z*.237*r]
  wood(P,w0*np.array([1.36,1.05,.735,.45,.209,.045]),'Roots',8)
  if not lod:
   q=P[2]
   toe=P[3]
   wood([toe,toe+.12*d+.117*turn,toe+.187*d+.368*turn-Z*.034*r,toe+.361*d+.516*turn-Z*.169*r],w0*np.array([.46,.32,.185,.038]),'Roots',5)
   wood([q,q+.21*d-turn*.13,q+.41*d-turn*.33-Z*r*.031,q+.65*d-turn*.272-Z*.154*r],w0*np.array([.691,.469,.231,.039]),'Roots',6)
def build_trunk():
 seed(7153+var*631)
 ts=np.linspace(0,1,47)
 graft([axis(-.016)]+[axis(t) for t in ts],[r*1.411,*np.maximum(rad(ts),.945*step)],.051*size)
 props=[
  [(-154,.96,.93),(-84,.73,.67),(-24,1.07,1.01),(36,.82,.715),(98,.86,.911),(151,.657,.721)],
  [(-168,1.14,.97),(-127,.87,1.18),(-63,.74,.681),(-13,1.108,1.08),(25,.755,.863),(79,1.12,.896),(127,.776,.83)],
  [(-166,1.168,1.108),(-128,.872,1.194),(-57,.851,.819),(-22,1.16,.946),(24,.868,.879),(83,1.021,.996),(131,.761,.754)]
 ][var]
 for i,(angle,l,h) in enumerate(props):
  plate(radians(angle),l*[3.56,7.21,7.8][var],h*[3.23,7.94,8.12][var],r*R(.177,.257),i)
 for j in range(9 if not var else 14):
  a=j*2.401+.42
  t=R(.25,.62)+.042*var
  q=np.linspace(.012,t,13)
  graft([axis(z)+vec(a+.107*sin(13*z+a))*rad(z)*(.974-.118*(z/t)**3) for z in q],np.linspace(r*.173,r*.063,13),.11*r)
 if var==2:
  # Open hollow faces the viewer, with a raised lip wrapping the split.
  for sign in [-1,1]:
   graft([axis(z/H)+pt(sign*w+.19*sin(z),-d,0) for z,w,d in [(0,1.43,1.481),(1,1.114,1.662),(2.6,.811,1.55),(4.14,.516,1.583),(5.2,.184,1.521),(6.9,.143,1.37)]],[.48,.396,.292,.233,.214,.119],.358)
  graft([pt(.106,-3.04,.47),pt(.27,-1.547,1.356),pt(.411,-.831,2.58),pt(.29,-1.12,3.328),pt(.22,-1.354,4.16),pt(.147,-1.46,5.39)],[.847,.911,.719,.574,.321,.082],.129,(1,1,1.43),True)
 # Uneven rolls of healed wood trace the rims of the cavity.
  for side in (-1,1):
   graft([pt(.31+side*dx,y,z) for dx,y,z in [(1.05,-1.35,.39),(.91,-1.54,1.33),(.77,-1.43,2.14),(.61,-1.49,3.03),(.402,-1.513,3.86),(.206,-1.448,4.85),(.085,-1.383,5.59)]],[.33,.29,.261,.194,.13,.099,.064],.204)
 for j in range(2+var):
  t=[.369,.282,.452,.199][j]
  if var==2 and j==3:continue
  d=vec([-1.996,-.56,2.959,.73][j])
  w=rad(t);p=axis(t)
  graft([p+d*w*.71,p+d*w*.97+Z*w*.16,p+d*w*1.123+Z*w*.33],[w*.293,w*.224,w*.154],.074*size)
  if lod!=2:graft([p+d*w*1.43+Z*w*.39,p+d*w*1.11+Z*w*.28],[w*.23,w*.118],.031*size,carve=True)
build_trunk()
# Bespoke branching scaffold for each crown.
forms=[
 [(.522,-143,3.31,.634),(.608,31,4.2,.733),(.615,83,4.73,.729),(.648,-54,4.33,.755),(.681,172,5.08,.85),(.719,-6,4.48,.836),(.734,-126,4.82,.851),(.779,53,3.66,.901),(.817,121,3.69,.929),(.849,-44,3.86,.956),(.877,-172,3.3,.975),(.906,15,2.996,1.016),(.949,-81,2.21,1.024)],
 [(.462,-162,8.92,.682),(.495,27,9.14,.726),(.545,114,8.19,.744),(.562,-51,8.38,.793),(.621,171,8.1,.768),(.663,-99,6.24,.801),(.692,37,7.57,.848),(.716,-6,7.63,.849),(.743,99,6.8,.859),(.767,-136,6.59,.895),(.799,159,6.21,.923),(.829,-42,5.32,.956),(.861,58,4.12,.961),(.886,-167,4.41,.98),(.91,-87,3.84,.997),(.941,124,3.31,1.012),(.956,13,3.12,1.025)],
 [(.357,172,10.83,.567),(.412,-31,8.23,.614),(.448,81,7.68,.643),(.493,-116,7.65,.64),(.548,142,8.41,.721),(.581,59,5.39,.806),(.622,-158,9.73,.77),(.65,-56,7.14,.801),(.68,64,7.25,.854),(.748,172,7.75,.882),(.768,-22,8.79,.943),(.845,-117,5.989,.939),(.878,113,5.46,.977),(.911,23,4.28,.964),(.958,162,4.351,1.001),(.973,-69,3.76,1.012)]
]
# Narrow ascending crown, broad spreading dome and broken windward canopy.
form=[]
for j,(t,a,l,h) in enumerate(forms[var]):
 if var==0:
  l*=.934+.073*cos(j*2.41)
  h+=.026*sin(4.8*j)
 if var==1:
  l*=1.213+.047*sin(j)
  h+=.066*sin(h*pi)+.021*sin(j*3.86)
 if var==2:
  if j==6:a=199
  if j==7:a=-106
  if j==10:a=139
  if j in (3,5,8,9):l*=.811
  if j in (9,11,13,14,15):h-=.069
  if j==12:h+=.092
  if j==13:a=51
  if j==1:h-=.036
 form.append((t,a,l,h))
limbs=[]
for j,(t,angle,span,h) in enumerate(form):
 seed(3205+127*j+var*956)
 a=radians(angle);D=vec(a);B=vec(a+pi/2)
 o=axis(t)
 sway=R(-.257,.26)*span
 loft=R(-.137,.129)+[.018,.022,-.027][var]
 twist=R(-.098,.098)
 drift=R(.014,.056)*(-1 if j%3 else 1)
 limb=[]
 for f in np.linspace(0,1,11):
  run=span*(.711*f+.289*f**1.65)
  z=(h*H-o[2])*(.75*f+.25*f**2)+span*(loft*sin(pi*f)+drift*sin(2*pi*f))+size*.072*sin(12*f)
  limb.append(o+D*run+Z*z+B*(sway*sin(pi*f)+span*twist*sin(2*pi*f)+size*.063*sin(11*f)))
 w=min(rad(t)*R(.54,.78),span*R(.054,.074))
 W=w*np.array([1,.925,.817,.746,.604,.565,.42,.363,.224,.113,.046])
 graft(limb[:5],np.maximum(W[:5],step*1.616),min(.153*size,w*.67))
 # Recess the first ring inside the fused fork. The second ring flares into the collar.
 socket=W[3:].copy()
 if not lod:socket[0]*=.45
 wood(limb[3:],socket,n=8)
 limbs.append(limb)
# Short, fused top leaders keep the narrow trunk crown solid at the coarsest level.
if var==0 and lod==2:
 graft([axis(.86),axis(.93),axis(.973),axis(1.)],[.34,.295,.237,.135],.18)
def snag():
 for j,ang in enumerate([-.412,3.63]):
  D=vec(ang)
  p=axis(.307+.157*j)
  side=vec(ang+pi/2)
  P=[p,p+D*.945+Z*.378,p+D*1.571+Z*.847+side*.17,p+D*2.244+Z*.928+side*.44,p+D*2.65+Z*1.294+side*.43,p+D*3.074+Z*1.476+side*.52]
  P=[p+(q-p)*(1.93 if j==0 else 1.56) for q in P]
  if j:P=[p+(q-p)*1.21+Z*(k*.136) for k,q in enumerate(P)]
  graft(P[:3],[.521,.306,.225],.217)
  rod('Deadwood',P[1:],[.312,.235,.194,.163,.128],rgb(0x907961),quality(9,6,4))
  for i in [2,3,4]:
   b=vec(ang+(-1)**i*(.67+.097*i))
   reach=[1.46,.48,.79][i-2]*(1-.26*j)
   Q=[P[i]+reach*(b*t+Z*(t*.812+.052*sin(7*t))+side*.163*sin(5*t)) for t in [0,.34,.57,.86,1]]
   rod('Deadwood',Q,np.array([.071,.046,.034,.016,.005])*reach,rgb(0x917d65),quality(6,4,3))
   if i==2 and lod<2:rod('Deadwood',[Q[2],Q[2]+D*.21+Z*.24,Q[2]+D*.45+Z*.37],[.032,.018,.003],rgb(0xa99271),5)
   if not lod:
    k=P[-1]+side*(i-3)*.065
    rod('Deadwood',[k-D*.046,k+D*(.083+.156*(i%2))+Z*.081],[.048,.008],rgb(0xbd9d71),4)
# Plant attachment sites are found on the actual buttressed surface.
def anchor(z,a):
 d=vec(a);p=axis(z/H)
 P=p+np.linspace(.031,extent*.98,198)[:,None]*d
 vals=map_coordinates(field,((P-origin)/step).T,order=1,mode='nearest')
 i=np.where(vals<0)[0][0]
 while i<196 and vals[i+1]<0:i+=1
 return mix(P[i],P[i+1],np.clip(-vals[i]/max(1e-6,vals[i+1]-vals[i]),0,1))
def vine():
 # Climbing stems follow the grooves, arch out, then loop over a real fork.
 for i,(a,t,goal) in enumerate([(-2.32,.401,0),(-.511,.38,1),(1.03,.408,2),(-.958,.361,3)]):
  if lod==2 and i>1:continue
  P=[];target=limbs[goal][5]
  for f in np.linspace(.117,t,quality(58,31,13)):
   gamma=a+(-1)**i*(f-.12)*2.57+.173*sin(24*f+i)+.043*sin(89*f)
   P.append(anchor(f*H,gamma)+vec(gamma)*.023)
  start=P[0]
  P=[start-[0,0,start[2]+.1],start-Z*1.55-X*.137]+P
  c=P[-1]
  P+=[mix(c,target,u)-Z*(sin(pi*u)*[3.647,4.91,3.17,3.52][i])+X*.33*sin(2*pi*u)+Y*(.156*sin(3*pi*u)+.034*sin(8*pi*u)) for u in np.linspace(0,1,quality(39,20,8))[1:]]
  rod('Ivy',P,np.linspace(.086,.037,len(P)),rgb(0x695236),quality(7,4,3))
  if lod==2:continue
  # Tightly coiled tendrils and a secondary runner around each woody liana.
  angles=np.linspace(0,8*pi,len(P))
  tendril=[p+vec(theta)*(.059+.024*sin(theta*.5))+Z*.042*cos(theta) for p,theta in zip(P,angles)]
  tendril[0]=P[0];tendril[-1]=P[-1]
  rod('Ivy',tendril,np.linspace(.022,.008,len(P)),rgb(0x877547),quality(5,3,3))
  for j in range(4):
   foot=P[-3-j*quality(6,3,1)]
   extent0=.71+2.88*sin(3.1*i+j*1.48+.8)**2
   trail=[foot+vec(1.7*j+i)*.274*sin(pi*t)+X*.053*sin(14*t)-Z*extent0*t for t in np.linspace(0,1,11)]
   rod('Ivy',trail,np.linspace(.028,.003,len(trail)),rgb(0x695133),4)
  rg0=random.Random(83+i).uniform
  for j in range(81 if lod==0 else 27):
   k=round(rg0(.055,.99)*(len(P)-1));p=P[k]
   side=(-1)**j
   D=unit(vec(a+side*rg0(.54,1.61))+Z*rg0(-.72,.47))
   lateral=unit(np.cross(D,Z));up=np.cross(lateral,D)
   w=rg0(.119,.288);base=p+D*.068
   rod('Ivy',[p,base],[.013,.006],rgb(0x697639),3)
   V=[base+D*w*x+lateral*w*y+up*z*w for x,y,z in [(-.04,-.19,-.03),(.06,-.31,-.02),(.328,-.363,-.02),(.66,-.213,-.05),(1,0,-.12),(.63,.18,-.05),(.28,.33,-.02),(.05,.298,-.016),(-.038,.166,-.022),(0,0,0),(.396,0,.079)]]
   color=mix(rgb(0x386124),rgb(0xaabd56),rg0(.05,.92))
   V[10]+=up*.069*w
   emit('Ivy',V,[[10,k,(k+1)%10] for k in range(10)],np.vstack([np.tile(color,(10,1)),color*1.21]))
   if not lod:
    rod('Ivy',[base,V[10],V[4]],[.004,.003,.0008],color*1.24,3)
    for k in (2,3,5,6):
     rod('Ivy',[V[10],mix(V[10],V[k],.83)],[.0023,.0004],color*1.19,3)
def fern(z,a,scale,ix):
 R0=random.Random(4987+ix).uniform
 p=anchor(z,a)-vec(a)*.047
 # Small fibrous root mat, wet humus and hanging root hairs.
 M=random.Random(1879+ix).uniform
 d=vec(a);e=vec(a+pi/2)
 for j in range(11 if not lod else 4):
  q=p+e*scale*M(-.104,.104)+d*.076*scale
  mid=q+e*M(-.084,.084)*scale+d*.04-Z*.102*scale
  end=mid-Z*M(.071,.241)*scale+e*.044-d*.061
  rod('Fern',[p-d*.031,q,mid,end],np.array([.061,.049,.023,.002])*scale,rgb(pick([0x43351c,0x5a4a2a,0x565425,0x485526])),quality(5,3,3))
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
if var==2:
 snag();vine()
if lod<2:
 for ix,(z,a,m) in enumerate([[(1.14,-.94,.746),(3.72,-1.71,.623)],[(1.62,-1.701,1.01),(3.237,-.32,1.49),(5.74,-2.165,1.18),(7.45,1.64,1.276)],[(1.446,-2.41,1.47),(4.77,-1.642,1.169),(2.53,-.62,1.4),(7.34,-.78,1.62),(9.83,-2.54,1.41),(1.78,.495,1.53),(4.01,2.676,1.52)]][var]):
  fern(z,a,m,ix)
 for ix,(z,a) in enumerate([(.44,-2.47),(.41,-.458),(.34,.951),(.32,2.849)]):
  fern(z,a,.479+.185*var+.079*ix,ix+50)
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
  cap=np.maximum(height+.052,.0+d-1.672*r)
  field[:,:,k]=np.minimum(field[:,:,k],cap)
 field[:]=np.maximum(field,(-.086-origin[2]-step*np.arange(dims[2]))[None,None,:])
 # Keep roots anchored on the ground as the voxel grid becomes coarser.
 if var==2 and lod>0:
  k0=int((-.073-origin[2])/step)+1
  k1=int((1.16-origin[2])/step)
  slab=field[:,:,k0:k1]
  slab[:]=np.minimum.accumulate(slab[:,:,::-1],axis=2)[:,:,::-1]
 # Fill small socket gaps between the lower ridges on the two side roots.
 if var==2 and lod>0:
  for side in [-1,1]:
   graft([pt(side*1.91,-1.42,.23),pt(side*2.82,-2.04,.152),pt(side*3.34,-2.37,.058),pt(side*3.64,-2.53,.033)],[.68,.613,.438,.22],.245)
  np.maximum(field,(-.131-origin[2]-step*np.arange(dims[2]))[None,None,:],out=field)
 # Flying edges expects x to vary fastest in memory.
 im=vtkImageData();im.SetDimensions(*dims);im.SetOrigin(*origin);im.SetSpacing(step,step,step)
 scalars=numpy_to_vtk((-field).ravel(order='F'),deep=True)
 im.GetPointData().SetScalars(scalars)
 mc=vtkFlyingEdges3D();mc.SetInputData(im);mc.SetValue(0,0);mc.ComputeNormalsOff();mc.Update()
 target=quality([19000,29750,36300][var],[4600,7250,8300][var],[950,1430,1800][var])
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
 assert len(V)-len(ee)+len(F)==2 and (cc==2).all(), 'Open or pinched trunk surface'
 def sample(vol,P):return map_coordinates(vol,((P-origin)/step).T,order=1,mode='nearest')
 N=norm(np.stack([sample(field,V+e*step)-sample(field,V-e*step) for e in [X,Y,Z]],1))
 # Occlusion from sampled free space along the normal and at the base of folds.
 ao=np.clip(sample(field,V+.31*N)/.312,0,1)
 cavity=np.clip(1.14+z*1.4,.49,1)*(.48+.52*ao**.61)
 stain=.48+.23*np.sin(x*4.4+z*3.1+np.sin(6*y))+.18*np.cos(7*y+z*4.41)+.18*np.cos(z*11+x*7)
 channel=np.sin(4*x+3*y+np.sin(3*z+1.3*x))*.65+np.cos(x*2.8-2.39*y+z*.73)*.35
 wet=np.clip((size*.47-z)*.57+N[:,2]*.41+.84*stain-.341+.27*channel+.129*np.sin(2.14*z+y*4.56),0,.89)
 wet=wet*wet*(3-2*wet)
 tint=mix(bark,mix(rgb(0x434d20),rgb(0x889046),stain[:,None]),wet[:,None])
 # Pale grey lichen colonies, concentrated on the weathered side.
 lichen=np.clip((np.sin(x*5+z*.91)+np.cos(y*3-z*2)+.4*channel+.54*stain-1.952)*2,0,1)
 tint=mix(tint,rgb(0xa89e82),.49*lichen[:,None])

 if var==2:
  cavity*=1-.871*np.exp(-((x-.25)/1.112)**2-((z-2.23)/2.422)**2)*np.clip((y+1.72)*2.3,0,1)
 # Patches of dark bark run up the shaft; on older specimens the feet bear moss.
 stripe=2.38*x-2.56*y+.139*np.sin(1.473*z+x*2.3)+.055*np.cos(z*2.7+y)
 channel=.53*channel+.47*np.sin(5*stripe)
 C=tint*(cavity*(.97+.103*channel+.103*N[:,2]))[:,None]

 uv=np.stack([.5+.476*np.sin(stripe*.576),.414*z+.047*x-.066*y],1)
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
 drift=R(-.62,.6)
 for i in range(5 if key%5==2 else 7 if key%5==4 else 6):
  ang=a+R(-.497,.493)+i*2.4+drift
  d=vec(ang);b=vec(ang+pi/2)
  spread=R(.56,1.24)*scale
  height=R(-.12,.39)*scale
  if i in (1,2):height+=.33*scale
  if i==4:spread*=.55;height+=.46*scale
  if i==3:height-=.23*scale
  if var==0:spread*=.884;height*=.91
  bend=R(-.215,.217)*spread
  P=[base+d*spread*t+b*bend*sin(pi*t)+Z*(t*height+.129*scale*sin(pi*t)) for t in (0,.37,.71,1.)]
  if lod!=2 or i!=3 or key%3==2:
   buds.append((P,ang,scale,key*13+i))
  if lod!=2 and (key+3*i)%10<7:
   # A lateral shoot grows from a real vertex on its parent.
   rn=random.Random(key*31+i).uniform
   g0=ang+(-1 if i%2 else 1)*rn(.66,1.46)
   q0=P[1 if i%3 else 2]
   u0=vec(g0)*rn(.34,.74)+Z*rn(-.28,.375)
   q=[q0+scale*(u0*t+Z*.096*sin(t*pi)+d*.061*sin(t*2*pi)) for t in (0,.37,.71,1.)]
   shoot(q,size*.008)
   buds.append((q,g0,scale*.68,100000000+key*13+i))
  if lod==2:
   if i==0 and key%2:shoot([P[0],P[2]],.018*size)
  else:shoot(P,.0128*size)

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
  reach=R(.64,1.62)*size*(1 if k<9 else .65)*(.9 if not var else 1)
  gain=(R(.11,1.13) if k<9 else R(-.17,.491))*size
  points=[start+(e*f+.261*(D-e)*f*(1-f))*reach+Z*(gain*f+.134*size*sin(f*5.9)) for f in [0,.25,.51,.77,1]]
  w=min(W[k]*.704,.068*size)
  if k==10:w*=.51
  if lod==2:shoot([start,points[2],points[4]],w)
  elif lod or w<.03:shoot(points,w)
  else:wood(points,w*np.array([1,.753,.613,.38,.155]),n=6)
  fan(points[-1],ang,size*R(.748,1.194),731+103*j+k*1010)
  if (k==7 or k==5 and j%3==0 or k==9 and j%2==0):fan(points[2],ang+.89,size*.77,85472+j*17+k*103)
for j in range(4):
 a=1.011+j*2.33
 p=axis(1);q=p+size*(vec(a)*.631+Z*.362)
 shoot([p,mix(p,q,.512)+Z*.107*size,q],.031*size)
 fan(q,a,size*([.74,1.01,.89,1.07][j]),13303+j)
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
 m=max(6,round(([10.3,11.95,11.84][var] if key<100000000 else [8.21,9.1,9.14][var])*fac))
 d=vec(a);tangent=unit(P[-1]-P[0])
 hue=mix(rgb([0x155531,0x134835,0x21422b][var]),rgb([0x90ae48,0x719f3d,0x789142][var]),R(.067,.931))
 bright=np.clip(.833+.226*P[-1][2]/H+.056*sin(P[-1][0]*2.7+P[-1][1]),.76,1.189)
 hue*=bright*(1.096-.46*shade[key])
 if key%19==2:hue=mix(hue,rgb(0x979238),.34)
 if lod==2:
  # A bent spray follows this shoot. Four silhouettes share one atlas.
  lateral=vec(a+pi/2)
  side=unit(np.cross(tangent,lateral))
  angle=R(-.93,.93)
  B=unit(lateral*cos(angle)+side*sin(angle))
  U=unit(np.cross(tangent,B))
  factor=[.827,.794,.747][var]
  slot=key%4
  width=size*R(.329,.461)*factor
  end=P[3]+tangent*size*.378*factor
  V=[];N=[];C=[];uv=[]
  for j,centre in enumerate([P[0],mix(P[1],P[2],.56)+Z*size*.082,end-Z*.079*size]):
   for sign in [-1,1]:
    edge=sign*B+U*(sign*.295*(j-1))
    V.append(centre+width*edge*(.78 if j==0 else 1))
    N.append(unit(.58*Z+.48*d+.41*U+sign*.259*B+(1-j)*.28*Z))
    C.append((hue*[1.057,.994,1.0])*([.71,.991,1.11][j])*(1+sign*.07))
    uv.append([.25*(slot%2)+.125+sign*.12,.5*(slot//2)+.012+.238*j])
  emit('Leaves',V,quilt(3,2)[:,::-1],C,N,uv)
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


 ext=rg.uniform(.269,.445,(m,1))*[1.029,1.391,1.364][var]*(.92 if key>=100000000 else 1.)*(1-.31*t**7)
 width=ext*rg.uniform(.221,.291,(m,1))*(1-.35*folded)*(1.016 if lod else 1.)
 D=norm(out+forward*(rg.uniform(.28,.87,(m,1))+.63*t+1.07*tip)+Z*(rg.uniform(-.73,.183,(m,1))+.31*t+.81*folded))
 B=norm(np.cross(Z,D));U=norm(np.cross(D,B))
 # Give petioles a slightly steeper angle than the mature blades.
 stalk=norm(D+.23*Z+.16*out)
 base=start+stalk*ext*rg.uniform(.138,.237,(m,1))
 radius=ext*rg.uniform(.009,.013,(m,1))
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
 twist=rg.uniform(-.6,.6,(m,1))
 arch=rg.uniform(.052,.186,(m,1))*(1-.72*folded)
 bend=rg.uniform(-.091,.091,(m,1))
 fold=rg.uniform(-.247,-.088,(m,1))+.916*folded
 young=t**8
 warm=(key%10==3 or key%12==1)
 pigment=mix(hue*rg.uniform(.91,1.13,(m,1)),rgb(0xbc743b if warm else 0xaebd58),young*(.85 if flushTip else .415))
 if key%9==1 or key%37==4:pigment[0]=mix(pigment[0],rgb(0xb3943c if key%2 else 0x9e5b2a),.86)
 worn=((np.arange(m)+key)%13==0)&(t.ravel()<.69)
 pigment[worn]=mix(pigment[worn],rgb(0xa29940),.36)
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
 for j in range([48,73,82][var]):
  seed(29732+var+j*79)
  a=R(0,tau)
  origin=vec(a)*R0*R(1.94,5.69)-Z*.009
  for i in range(int(R(4,10)) if not lod else 3):
   u=vec(R(0,tau));v=np.cross(Z,u);h=R(.081,.273)*S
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
g=dict(asset=dict(version='2.0',generator='Lac Viet / Cho chi V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 n=1024 if lod==0 else 512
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
 light=light*.91+.09+(.8 if not var else 1.1)*(.163*np.roll(lip,2,1)-.316*lip-.096*fissure)
 plates=noise(35,19,drift)+.217*noise(79,55,drift)+.118*noise(158,72)
 crack=np.clip(1-abs(plates+.16)*3.61,0,1)*np.clip(.75*noise(18,12)+.61,0,1)
 light+=.187*np.roll(crack,-2,axis=0)-.334*crack-.086*np.clip(plates,0,1)
 light+=.032*noise(241,153)
 lichen=np.clip(.53*lichen+.68*np.clip(noise(16,20)+.38*noise(96,88)-1.172,0,1),0,1)
 light=np.clip(light,.23,1.22)
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.36,.062,.27]))
 # Smooth oval margins with a short point, asymmetric secondary veins
 # and finer branches. UV follows the three-dimensional centre rib.
 x=(np.mod(u,.25)-.125)/.0855
 y=(v-.03)/.94
 if lod!=2:
  t=np.clip(y,0.,1.)
  profile=(4*t*(1-t))**.602*(1.029-.079*t)*(1-.936*t**6)
  profile+=.035*(1-t)**18
  xp=x-.018*np.sin(t*pi*2)
  ax=abs(xp)
  edge=profile-ax+.013*np.sin(43*t+xp*3)*np.sin(pi*t)+.006*np.cos(117*t+xp*1.3)*np.sin(pi*t)
  for cx,cy,radius in [(-.97,.539,.19),(-.94,.486,.118),(.828,.24,.216),(.601,.807,.116),(.497,.29,.052)]:
   edge=np.where(u<.25,edge,np.minimum(edge,np.hypot(xp-cx,(y-cy)*3.88)-radius))
  alpha=np.clip(.51+edge*75,0,1)*((y>=-.003)&(y<=1.001))
  primary=np.exp(-(xp/(.045-.027*t))**2)
  secondary=0.;fine=0.
  for i,at in enumerate([.046,.129,.219,.318,.412,.509,.596,.676,.751,.828,.903]):
   start=at+(.013+.009*cos(1.69*i))*np.sign(xp)*(-1)**i
   k=(.132+.088*(1-at)+.017*cos(i*2.303))
   path=start+k*ax+.063*ax**3+.007*np.sin(7*ax+i)*ax
   taper=np.clip((profile-ax)*4,0.,1.)*(1-.39*ax)
   secondary=np.maximum(secondary,np.exp(-((y-path)/(.0073-.0033*np.minimum(ax,1)))**2)*taper)
   for j in range(1,4):
    z=ax-j*.196-.04*sin(i*1.83+j)
    line=path+(.059+.013*sin(i*2+j))*np.sin(z*(5+.84*cos(j)))
    fine=np.maximum(fine,np.exp(-((y-line)/.0028)**2)*np.clip(6*z,0,1)*taper)
  light=.875+.036*np.tanh(xp*17)+.011*noise(33,45)+.009*noise(146,194)
  light+=.221*primary+.168*secondary+.134*fine+.057*np.exp(-(edge/.024)**2)
  light+=.021*np.sin(69*y-8*ax-4*ax**3)+.028*np.exp(-(xp/.156)**2)
  cells=np.sin(ax*83+6*np.sin(y*52+xp*6))+np.sin(y*219-17*ax+2*np.cos(ax*26))
  light+=.043*np.clip(cells-1.14,0,1)*np.clip(2.6*edge,0,1)
  light-=.091*np.clip(noise(114,227)+.49*noise(33,67)-1.72,0,1)
 else:
  # Four miniature foliage sprays, each with distinct alternating leaflets.
  # Work tile-by-tile to keep generation small and deterministic.
  alpha=np.zeros_like(x)
  light=np.full_like(x,.879)
  for slot in range(4):
   a=slot%2*n//4;b=slot//2*n//2
   sl=np.s_[b:b+n//2,a:a+n//4]
   xx=(u[sl]-.125-.25*(slot%2))/.12
   yy=(v[sl]-.012-.5*(slot//2))/.476
   branch=.129*np.sin(pi*yy)*(1 if slot%2 else -1)
   A=alpha[sl];L=light[sl]
   stem=(abs(xx-branch)<.034-.019*yy)&(yy<.83)&(yy>=0)
   A[stem]=1;L[stem]=.66
   rr=random.Random(142+slot*74).uniform
   for i in range(21):
    side=1 if i%2 else -1
    t=.036+.039*i
    bx=.129*sin(pi*t)*(1 if slot%2 else -1)
    # Alternate between a central shoot and secondary leaflets on a lateral rachis.
    if i%4<2 and t<.75:
     shift=side*rr(.211,.443)*(1-.44*t)
     shaft=xx-bx
     line=(abs(yy-t-.18*shaft/shift)<.006)&(shaft/shift>=0)&(shaft/shift<1.05)
     A[line]=1;L[line]=.76
     bx+=shift;t+=.18
    tx=side*rr(.48,.97)*(1-.34*t**3)-bx*.78
    ty=rr(.088,.203)
    if i in (4,9,13,15):tx*=.39;ty=.246
    ty=max(.014,min(.959-t,ty))
    x0=xx-bx;y0=(yy-t)*1.77
    l=tx*tx+(1.77*ty)**2
    f=(x0*tx+y0*1.77*ty)/l
    w=(x0*1.77*ty-y0*tx)/sqrt(l)+.031*np.sin(pi*f)
    shape=(np.maximum(0,4*f*(1-f))**.69)*(rr(.105,.162) if i%4>=2 else rr(.091,.121))
    mask=(abs(w)<shape)&(yy<.985)&(f>0)&(f<1)&(abs(xx)<.985)
    A[mask]=1.
    lum=rr(.72,.889)+.104*f+.042*np.tanh(w*44)+.116*np.exp(-(w/.012)**2)
    L[mask]=lum[mask]
 img=np.where((u<.5)[:,:,None],light[:,:,None]*[.99,1.,.965],img)
 if lod==2:img=np.where((u>=.5)[:,:,None],.92,img)
 img=np.concatenate([img,np.where(u<.5,alpha,1.)[:,:,None]],axis=2)
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if len(buds):
 packed=atlas()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo va la cho chi V2')]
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
