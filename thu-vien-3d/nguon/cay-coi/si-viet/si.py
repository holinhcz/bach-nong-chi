"""Ficus microcarpa. Metres, z up. python3 si.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(3) or lod not in range(3):raise SystemExit('python si.py [0..2] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['si-non', 'si-co-thu', 'si-om-da']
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
 if main and lod<2 and len(P)>5:
  # Add rings near the bark. Preserve branch centreline interpolation at the join.
  Rb=rad(P[0,2]/H)
  k=min(d[-1]*.39,Rb/max(.45,np.linalg.norm(unit(P[1]-P[0])[:2])))
  samp=np.unique(np.r_[d,0,k*.56,k*.8,k,k*1.29,k*1.63])
  W=PchipInterpolator(d,W)(samp)
  P=CubicSpline(d,P,bc_type='natural')(samp)
  lip=np.exp(-((samp-k*.84)/(.61*k))**2)
  W*=1+.15*lip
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
 if main:
  axisP=np.array([axis(max(0,p[2]/H)) for p in P])
  # Follow the changing axis of the leaning trunk, including near-horizontal limbs.
  center=np.array([axis(max(0,v[2]/H)) for v in V.reshape(-1,3)]).reshape(V.shape)
  off=V-center
  off[:,:,2]=0
  slope=curve(np.maximum(V[:,:,2]/H,0),1)/H
  radial=off.copy()
  radial[:,:,2]=-np.sum(off[:,:,:2]*slope,axis=2)
  radial=norm(radial)
  distance=np.linalg.norm(off,axis=2,keepdims=True)
  radius0=rad(P[0,2]/H)
  blend=np.clip((1.96-distance/radius0)/1.018,0,.954)
  radial=norm(radial-E[0]*.04)
  N=norm(mix(N,radial,blend**1.24))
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
   points.append(axis(zz/H)+vec(aa)*(dist+sz*((.074 if sz>.16 and frac<.69 else 0)+rise+.027*sin(zz*12+3*aa))))
   colors.append(bark*col*(.27 if sz>.16 and frac<.69 else 1.))
   ns.append(unit(radial+Z*((zz-t*H)/sz)*.38+ac*(aa-a)))
 emit('Trunk',points,rings(7,m),colors,ns)
from scipy.interpolate import PchipInterpolator,CubicSpline
H=[2.54,6.51,5.72][var]
r=[.096,.596,.341][var]
idx=var
aged=var>0
S=[.54,1,.81][var]
bark=rgb([0x968567,0x86705b,0x947d61][var])
profile=[
 [(0,0),(.024,.033),(-.132,.03),(-.18,-.026),(.012,.003),(.259,.036),(.22,.105)],
 [(0,0),(.217,.05),(.21,.221),(-.31,.15),(-.616,.073),(-.34,.193),(.234,.27),(.34,.024)],
 [(0,0),(0,0),(-.16,.032),(-.31,.094),(-.517,.02),(-.426,.012),(.128,.039),(.425,.206),(.408,.195)]][var]
curve=CubicSpline(np.linspace(0,1,len(profile)),profile,bc_type='natural')
seed(8242+var)
nr=[5,7,7][var]
roots=[(j*tau/nr+R(-.319,.319),R(.694,1.174),R(-1,1)) for j in range(nr)]
def axis(t):return pt(*curve(max(t,0)),t*H)
def rad(t):
 return r*np.interp(t,[0,.041,.159,.37,.64,.81,.94,1],[1.36,1.171,1.046,.867,.561,.367,.215,.051])*(1+.028*sin(t*22+idx))
def shape(a,z):
 t=z/H
 u=a-.135*sin(6*t)-.067*z
 furrow=(.5+.5*np.sin(u*13+.49*np.sin(u*6+z*1.64)))**4
 f=1+(.11 if aged else .053)*np.sin(6*u+2.25*t)+.029*np.cos(11*u+z)+.016*np.sin(19*a+1.25*z)-(.028 if not var else .072)*furrow
 for angle,length,twist in roots:
  delta=a-angle-.099*sin(z*2+angle)*twist
  f=f+(.51 if aged else .634)*length*np.maximum(0,1-max(0,z)/(r*3.96))**2.21*np.exp((np.cos(delta)-1)*29)
 # Eased swelling below the main forks.
 for fork in [[.47,.68,.83],[.336,.476,.66],[.29,.415,.6]][var]:
  f+=np.exp(-((t-fork+.008)/.052)**2)*(.093+.036*np.sin(a*4+17*t))
 return f,furrow

def trunk_grid(V,C,uv,ends=None):
 V=np.asarray(V);B=V[:,:-1]
 N=norm(np.cross(np.roll(B,-1,axis=1)-np.roll(B,1,axis=1),np.gradient(B,axis=0)))
 if ends is not None:N[0]=ends
 N=np.concatenate([N,N[:,:1]],1)
 emit('Trunk',V,quilt(len(V),V.shape[1]),np.vstack(C),N,uv)
 return N

def rootwood(R0):
 # A few broad roots bear the lean. Smaller forks sink into the bank before tapering.
 for j,(a,length,twist) in enumerate(roots):
  seed(379+var*277+19*j)
  D=vec(a);side=vec(a+pi/2)
  load=.85-.16*cos(a) if aged else 1
  span=R0*length*[5.14,4.54,4.95][var]*load
  depth=R(.85,1.19)
  weight=R(.74,1.114)*load
  curve1=R(-.48,.49)
  points=[]
  heights=[(.015,1.81),(.15,1.14),(.286,.65),(.41,.321),(.55,.085),(.68,-.048),(.788,-.113),(.913,-.315),(1.04,-.59)]
  for f,h in heights:
   drift=(.57*sin(6.6*f)+.21*sin(14*f+j))*f*twist+curve1*f*f
   z=R0*(h*depth+.131*sin(12*f+a)*f)
   points.append(axis(max(0,z)/H)+D*span*f+side*R0*drift+Z*min(z,0))
  W=R0*weight*np.array([.622,.588,.489,.391,.325,.287,.247,.199,.153])
  keep=[[0,1,2,3,4,5,6,7,8],[0,2,3,4,6,7,8],[0,3,5,8]][lod]
  wood(np.array(points)[keep],W[keep],'Roots',11)
  if lod==2 or length<.76:continue
  for k in ([4,5] if not lod and j%3==2 else [4] if j%2==0 else []):
   q=points[k]
   sign=1 if (k==4)^(j%2==0) else -1
   direction=vec(a+sign*R(.45,1.18))
   reach=R(1.25,1.93)*R0
   fork=[q]
   for f,z in [(.27,.024),(.5,-.021),(.78,-.146),(1,-.38)]:
    tip=q+direction*reach*f+side*sign*R0*.188*sin(f*5.12)
    tip[2]=R0*z
    fork.append(tip)
   wood(fork,R0*np.array([.182,.157,.123,.088,.067])*(1 if k==4 else .74),'Roots',7)

def woodcolor(a,z,F,t):
 v=bark*(1-(.16 if not var else .299)*F+.049*np.sin(a*7+.71*z)+.063*np.cos(5*a+z))[:,None]
 v=mix(v,rgb(0xA48A63),.438*t**.91)
 moss=np.clip(.224+.233*np.cos(a*3-.9*z)+.14*np.cos(14*a+4*z)+.373*np.sin(5*z+2*a),0,1)
 v=mix(v,rgb(0x586834),moss[:,None]*(.954 if aged else .654)*exp(-z*.81))
 return v*np.clip(.729+.53*z,.57,1.013)

def trunk():
 m=([24,12,6] if not var else [62,24,10] if aged else [48,18,8])[lod]
 a=np.linspace(0,tau,m+1)
 D=np.stack([np.cos(a),np.sin(a),a*0],1)
 heights=np.linspace(1.66,H,[38,20,11][lod]) if var==2 else np.unique(np.r_[np.linspace(-.042,r*2.65,[10,6,3][lod]),np.linspace(0,H,[36,19,10][lod])])
 V=[];C=[];uv=[]
 for z in heights:
  t=max(0,z/H)
  f,F=shape(a,z)
  V.append(axis(z/H)+D*f[:,None]*rad(t))
  C.append(woodcolor(a,z,F,t))
  uv.append(np.stack([a/tau,z*.356+.026*np.sin(6*a+z)],1))
 trunk_grid(V,C,uv)
 emit('Trunk',np.vstack([V[-1][:m],axis(1)]),[[k,(k+1)%m,m] for k in range(m)],bark,np.tile(Z,(m+1,1)))
 if lod==0:
  if not var:
   for j in range(8):scar(-1.5+2.41*j,.144+.092*j,.009+.003*sin(j))
  if var==1:scar(-1.38,.264,.183)
  for j in range([2,5,7][var]):
   seed(idx*43+j+768)
   scar(-1.74+j*2.41+R(-.34,.26),R(.44,.61) if var==2 else R(.086,.368),r*R(.166,.267))
 if var!=2:rootwood(r)
trunk()
def quality(a,b,c):return (a,b,c)[lod]
# Fused flutes following the trunk, with offset seams and a little moss.
if aged:
 for k in range(7 if var==1 else 5):
  a=k*2.39+.22
  high=[.77,.53,.482,.671,.395,.71,.593][k]
  low=.028 if var==1 else .303
  if var==2:high=max(high,.53)
  P=[];W=[]
  for f in np.linspace(0,1,quality(16,10,6)):
   t=mix(low,high,f)
   angle=a+(.776 if k%3 else -.26)*sin(pi*f*.87)+.21*sin(f*7+k)*sin(pi*f)
   width=rad(t)*(.176+.14*sin(a)**2)*(.32+.78*sin(pi*f)**.6)
   P.append(axis(t)+vec(angle)*rad(t)*(.65+.32*sin(pi*f)**.64+.049*sin(8*f+a)))
   W.append(width)
  wood(P,W,'Trunk',8)
# Rock and clasping roots share the same triangulated surface at every LOD.
def stone():
 levels=[(-.23,1.53),(.12,1.59),(.49,1.49),(.684,1.518),(1.09,1.39),(1.44,1.23),(1.58,1.17),(1.91,.957),(2.02,.648),(2.111,.36),(2.132,.105)]
 sides=quality(36,24,14)
 body=[]
 for l,(z,rho) in enumerate(levels):
  row=[]
  for j in range(sides):
   a=tau*j/sides
   d=vec(a)
   amp=(1+.146*sin(3*a+.47*z)+.08*cos(7*a-.52*z)+.04*sin(12*a+1.4*z)+.035*sin(16*a+l*1.84))
   xy=pt(1.174,.904,0)*rho*amp*d
   lift=(.128*cos(a*2+.34)+.045*sin(5*a-l*.21))*min(1,rho)
   row.append(xy+pt(.19-z*.261,.068*z,z+lift))
  body.append(row)
 body=np.array(body)
 F=rings(len(body),sides)
 rock=body.reshape(-1,3)
 F=np.vstack((F,[[len(rock)-sides,j,j+1] for j in range(len(rock)-sides+1,len(rock)-1)]))
 A0,Y0,T=rock[F].transpose(1,0,2);N=norm(np.cross(Y0-A0,T-A0))
 Q=rock[F].mean(1);wet=np.clip(.21+.32*N[:,2]+.35*np.cos(Q[:,1]*3.9+Q[:,0]*5.12-Q[:,2]*4.15),0,.92)
 C=mix(rgb(0x777a77),rgb(0x65753b),wet[:,None]**2)
 C*=(.89+.078*np.sin(4*Q[:,2]+Q[:,0]*3.24)+.059*np.sin(13*Q[:,1]))[:,None]
 C*=np.clip(.59+Q[:,2:3],.48,1.08)
 # Blend the facets on gentle slopes but keep the ledges broken.
 Vnorm=np.zeros_like(rock)
 for i in range(3):np.add.at(Vnorm,F[:,i],N)
 emit('Stone',rock[F],np.arange(F.size),np.repeat(C,3,axis=0),norm(.65*N[:,None,:]+.35*norm(Vnorm)[F]))
 def sample(a,level):
  x=a*sides/tau;j=floor(x);u=x-j;v=level%1;i=floor(level)
  A,B=body[i,j%sides],body[i,(j+1)%sides]
  C,D=body[i+1,j%sides],body[i+1,(j+1)%sides]
  # Match the diagonal of the rock mesh for correct root contact.
  if v<=u:q=A*(1-u)+B*(u-v)+D*v
  else:q=A*(1-v)+D*u+C*(v-u)
  return q
 for j,a in enumerate([-.19,-.94,-1.69,-2.39,-2.95,.62,1.42,2.18,2.71]):
  seed(787+j)
  w0=[.191,.128,.217,.104,.168,.152,.191,.139,.084][j]
  swing=R(-.26,.34)
  def path(f):return a+swing*(1-f)+.236*sin(5.42*f+j*2.4)*(1-.21*f)+.053*cos(12*f+j)
  P=[axis(.424),axis(.397)+vec(a)*.275]
  W=[w0*1.38,w0*1.535]
  samples=quality(25,16,10)
  for level in np.linspace(9.25,.83,samples):
   f=level/9.25
   angle=path(f)
   q=sample(angle,level)
   w=w0*(.521+.742*f+.101*sin(f*11+j))
   out=unit(vec(angle)+Z*max(0,level-6)*.56)
   P.append(q+out*w*.25);W.append(w)
  P.append(P[-1]+vec(angle)*.36-Z*.112)
  P.append(P[-1]+vec(angle)*.53-Z*.282)
  W.extend([w0*.44,w0*.245])
  wood(P,W,'Roots',10)
  if lod==2:continue
  for side in ([1,-1] if not lod and j%3==0 else [(-1)**j]):
   ix=2+round(samples*(.22 if side>0 else .46))
   q=P[ix]
   top=np.linspace(9.25,.83,samples)[ix-2]
   pp=[q]
   for lev in np.linspace(top-.42,.54,quality(15,8,6)):
    f=lev/9.25
    a1=path(f)+side*(top-lev)/top*(.373+.105*sin(4*lev+j))
    pp.append(sample(a1,lev)+vec(a1)*.013)
   pp.append(pp[-1]+vec(a1)*.267-Z*.208)
   wood(pp,np.linspace(.487*w0,.019,len(pp)),'Roots',6)
 # Small detached stone chips and outcrops around the foot.
 from scipy.spatial import ConvexHull
 rg=np.random.default_rng(1715)
 for j in range(quality(23,11,5)):
  a=j*2.427
  q=vec(a)*[1.95,1.534,0]+X*.294
  sz=([.606,.387,.517,.304,.489][j] if j<5 else rg.uniform(.063,.207))
  shape0=norm(rg.normal(size=(quality(25,16,11),3)))*sz*rg.uniform(.68,1.18,(quality(25,16,11),1))
  pts=q+shape0*[1,.915,.75]-Z*sz*.24
  h=ConvexHull(pts);tris=pts[h.simplices]
  colors=(.76+.256*h.equations[:,2:3])*rgb(0x828374)
  emit('Stone',tris,np.arange(tris.size//3),np.repeat(colors,3,0),np.repeat(h.equations[:,:3],3,0))
if var==2:stone()
def air(p,j,prop=False):
 seed(7289+j)
 a=j*2.436
 if prop:
  size=R(.078,.149)
  u=vec(a);v=vec(a+pi/2)
  reach=R(.143,.39)
  def propAxis(t):
   return p*(1-t)+pt(p[0],p[1],-.128)*t+u*reach*t+v*(sin(t*5)*.115+.055*sin(t*12.1))
  for i in range(quality(3,2,1)):
   P=[];W=[]
   for t in np.linspace(0,1,quality(14,9,5)):
    angle=1.59+i*pi+t*4.086
    q=propAxis(t)+vec(angle)*size*(.828*sin(pi*t)**.54 if i else .0)
    P.append(q)
    W.append(size*(1 if not i else .421)*(.86+.615*(1-t)**5+1.3*t**6+.14*cos(t*7+i)))
   wood(P,W,'AirRoots',8)
  for i in range(quality(3,2,1)):
   g=vec(a+2.31*i);q=propAxis(.871)
   wood([q,propAxis(.944)+g*.145,propAxis(.984)+g*.394,propAxis(1)+g*.661],[size*.76,size*.68,size*.41,.017],'AirRoots',6)
 for i in range(quality(6,3,1) if prop else quality(4,2,1)):
  height=p[2]*R(.162,.791)
  if var==2:height=min(height,p[2]-2.09 if np.linalg.norm(p[:2])<1.63 else p[2]-.334)
  stage=R(0,6.28);e=vec(a+i*2.477)
  reach=R(.04,.224)
  width=R(.014,.031) if i else .046
  P=[];W=[]
  for f in np.linspace(0,1,quality(9,6,4)):
   P.append(p-Z*height*f+e*(reach*(1-exp(-6*f))+.031*sin(9*f+stage)*f)+X*(.068*sin(f*pi*1.26)+.018*sin(f*16)*f))
   W.append(width*(1.34-.996*f+.43*exp(-f*16)))
  rod('AirRoots',P,W,rgb(0x967351)*R(.77,1.14),quality(5,3,3))
# Height on trunk, direction, horizontal length, tip height, bow.
form=[
 [(.35,-147,1.11,1.46,.164),(.43,12,1.21,1.76,.146),(.488,95,1.02,1.88,.19),(.562,-62,.845,1.925,.08),(.635,159,.966,2.123,.099),(.71,-9,.923,2.28,.073),(.78,65,.742,2.47,.131),(.85,-132,.744,2.589,.113),(.96,15,.55,2.704,.106)],
 [(.292,176,4.55,3.23,.475),(.315,-12,5.25,3.61,.29),(.363,64,4.78,4.092,.68),(.414,-129,4.32,4.375,.46),(.472,-55,3.96,4.488,.51),(.52,119,4.163,4.798,.474),(.572,8,4.326,5.067,.371),(.61,-177,3.674,5.378,.435),(.652,-99,3.133,5.41,.44),(.693,72,3.494,5.826,.46),(.765,-32,2.89,6.08,.28),(.804,162,3.27,6.279,.39),(.862,-129,2.258,6.643,.19),(.941,49,1.821,6.725,.22)],
 [(.441,189,3.24,3.147,.25),(.498,40,2.776,3.882,.296),(.544,-40,2.144,3.963,.273),(.59,128,2.878,4.114,.42),(.618,-118,2.281,4.297,.21),(.674,3,3.46,4.748,.268),(.735,179,2.683,4.923,.218),(.772,89,2.184,5.24,.207),(.835,-53,1.799,5.52,.193),(.891,147,1.815,5.719,.158),(.954,28,1.76,5.925,.126)]
][var]
size=[.353,1.,.787][var]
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
  bend=R(-.215,.217)*spread
  P=[base+d*spread*t+b*bend*sin(pi*t)+Z*(t*height+.129*scale*sin(pi*t)) for t in (0,.37,.71,1.)]
  buds.append((P,ang,scale,key*13+i))
  if lod==2:
   if i<5:shoot([P[0],P[2]],.023*size)
  else:shoot(P,.016*size)
for j,(t,angle,span,h,lift) in enumerate(form):
 seed(j*79+var*113)
 a=radians(angle);D=vec(a);B=vec(a+pi/2)
 o=axis(t);sway=R(-.176,.153)*span
 limb=[]
 for f in np.linspace(0,1,11):
  run=span*(.774*f+.226*f*f)
  z=(h-o[2])*(f*.823+.177*f**4)+lift*sin(pi*f)+size*(.134*sin(f*7.31)+.065*sin(f*14.2))
  limb.append(o+D*run+Z*z+B*(sway*sin(pi*f)+size*.094*sin(10.63*f)))
 width=min(rad(t)*.783,span*[.054,.061,.061][var])
 W=width*np.array([1,.96,.884,.828,.701,.557,.466,.35,.237,.136,.066])
 wood(limb,W,n=12 if var and j<7 else 8,main=True)
 if var==1:
  for k in ([3,5,8] if j in (0,1,3) else [6,9] if j<7 else [7] if j in (7,9) else []):
   air(limb[k],j*10+k,(j,k) in [(0,5),(1,5),(2,6),(3,5)])
 if var==2 and j in (0,1,2,5,6):
  for k in ([5,7,9] if j==0 else [7]):air(limb[k],j*10+k)
 for k in range(5 if not var else 4,11):
  seed(501+43*j+k*247)
  if k<6 and j%3==1:continue
  start=limb[k]
  turn=(-1 if k%2==0 else 1)*R(.643,1.59) if k<10 else R(-.33,.346)
  ang=a+turn;e=vec(ang)
  reach=R(.644,1.44)*size*(1 if k<9 else .62)
  gain=(R(.29,.98) if k<9 else R(.064,.421))*size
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
 m=(max(6,round([8,9,9][var]*fac)) if not lod else max(4,round(5.7*fac)))
 d=vec(a);tangent=unit(P[-1]-P[0])
 hue=mix(rgb([0x2f6838,0x1b5034,0x1d5638][var]),rgb([0x85b448,0x629748,0x659747][var]),R(.067,.931))
 bright=np.clip(.833+.226*P[-1][2]/H+.056*sin(P[-1][0]*2.7+P[-1][1]),.76,1.189)
 hue*=bright
 if lod==2:
  # Curved intersecting fans with cutouts at the silhouette.
  axis0=vec(a+pi/2)
  mid=mix(P[1],P[3],.56)
  L=unit(tangent+.096*Z)
  for alpha in (.053,1.614):
   across=axis0*cos(alpha)+unit(np.cross(axis0,L))*sin(alpha)
   width=(.36 if var else .224)*R(.892,1.19)
   span=np.linalg.norm(P[3]-P[1])*.52+(.326 if var else .178)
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
 if var and key%19==1:
  fig(start[1],out[1],size)
  if key%3:fig(start[1],-out[1],size*.92)
 ext=rg.uniform(.335,.444,(m,1))*[.507,1.,.868][var]*(1.23 if lod else 1.)*(1-.39*t**7)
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
 R0=.73 if var==2 else r
 for j in range([18,28,35][var]):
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
 piles=[vec(R(0,tau))*R(1.96*r,[.498,2.41,4.38][var]) for i in range(9)]
 for j in range(quality([17,54,169][var],[7,23,81][var],0)):
  o=piles[j%9]+vec(R(0,tau))*R(.06,.639)*S+Z*.002
  d=vec(R(0,tau))*R(.109,.259)*S
  b=np.cross(Z,d)*(.23)
  col=rgb(pick([0x9a7a28,0xa79a46,0x9f8836,0x7c913a]))
  emit('Litter',[o,o+d*.54-b,o+d*.91-b*.723+Z*.008,o+d+Z*.014,o+d*.94+b*.71+Z*.011,o+d*.53+b,o+d*.58+Z*.003],[[6,i,(i+1)%6] for i in range(6)],col)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Si Viet V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 light=.952-(.094 if not var else .22)*fissure-.226*groove+.065*noise(27,3,drift)+.037*pore+.063*fine+.018*noise(256,201)
 light+=.136*(np.roll(groove,1,1)-np.roll(groove,-1,1))
 light=np.clip(light,.31,1.18)
 if var==0:light=.17+.83*light
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 # Smooth oval margins with a short point, asymmetric secondary veins
 # and finer branches. UV follows the three-dimensional centre rib.
 x=(u-.25)/.171
 y=(v-.03)/.94
 if lod!=2:
  t=np.clip(y,0.,1.)
  profile=(4*t*(1-t))**.538*(.873+.218*t)*(1-.72*t**8)
  profile+=.035*(1-t)**18
  xp=x-.018*np.sin(t*pi*2)
  ax=abs(xp)
  edge=profile-ax+.0045*np.sin(44*t+xp)*np.sin(pi*t)
  alpha=np.clip(.51+edge*75,0,1)*((y>=-.003)&(y<=1.001))
  primary=np.exp(-(xp/(.045-.027*t))**2)
  secondary=0.;fine=0.
  for i,at in enumerate([.068,.167,.284,.411,.541,.675,.798,.888]):
   start=at+.017*np.sign(xp)*(-1)**i
   k=(.119+.061*(1-at))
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
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo va la si V2')]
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
