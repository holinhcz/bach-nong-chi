"""Salix babylonica. Metres, z up. python3 lieu.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(3) or lod not in range(3):raise SystemExit('python lieu.py [0..2] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['lieu-non', 'lieu-ru', 'lieu-ben-nuoc']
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
 if name=="Leaves" or (name in ("Trunk","Boughs","Roots") and lod==0):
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
 if lod==0 and (main or roots or W[0]>.051) and len(P)>4:
  amount=2 if main or roots or W[0]>.051 else 1
  steps=np.interp(np.arange((len(P)-1)*amount+1)/amount,np.arange(len(P)),d)
  P=CubicSpline(d,P,bc_type='natural')(steps)
  W=PchipInterpolator(d,W)(steps)
  d=steps
 if not main and not roots and lod==0:
  W[:2]*=[1.34,1.06]
 if main and lod<2 and len(P)>5:
  # Add rings near the bark. Preserve branch centreline interpolation at the join.
  Rb=rad(P[0,2]/H)
  k=min(d[-1]*.39,Rb/max(.45,np.linalg.norm(unit(P[1]-P[0])[:2])))
  samp=np.unique(np.r_[d,0,k*.776,k*.96,k*1.16,k*1.47])
  W=PchipInterpolator(d,W)(samp)
  P=CubicSpline(d,P,bc_type='natural')(samp)
  lip=np.exp(-((samp-k*.84)/(.61*k))**2)
  W*=1+.33*lip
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
  D[:,:,2]*=1+ramp*(.52-.38*D[:,:,2])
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
  blend=np.clip((1.77-distance/radius0)/.798,0,.954)
  radial=norm(radial-E[0]*.04)
  N=norm(mix(N,radial,blend**1.24))
 if roots:
  outward=norm(V*np.array([1,1,0]))
  contact=np.clip(1.26-t*2.31,0,.914)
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
H=[3.25,7.72,6.17][var]
r=[.082,.335,.526][var]
idx=var
aged=var==2
S=[.49,1,1.065][var]
bark=rgb([0x89754C,0x735D45,0x615141][var])
profile=[
 [(0,0),(-.046,.016),(-.047,-.03),(.097,.031),(.12,.048),(.203,.13)],
 [(0,0),(-.143,.111),(-.239,.182),(.257,.443),(.437,.372),(.252,.271)],
 [(0,0),(.28,-.12),(1.27,-.09),(2.18,.14),(2.62,.41),(3.17,.45)]][var]
curve=CubicSpline(np.linspace(0,1,len(profile)),profile,bc_type='natural')
seed(8242+var)
nr=[5,7,9][var]
roots=[(j*tau/nr+R(-.282,.282),R(.638,1.283),R(-1,1)) for j in range(nr)]
def axis(t):return pt(*curve(max(t,0)),t*H)
def rad(t):
 return r*np.interp(t,[0,.041,.159,.37,.64,.81,.94,1],[1.33,1.112,.985,.829,.51,.333,.18,.052])*(1+.028*sin(t*22+idx))
def shape(a,z):
 t=z/H
 u=a-.135*sin(6*t)-.067*z
 furrow=(.5+.5*np.sin(u*13+.49*np.sin(u*6+z*1.64)))**4
 f=1+.054*np.sin(6*u)+.029*np.cos(11*u+z)+.016*np.sin(19*a+1.25*z)-.046*furrow
 for angle,length,twist in roots:
  delta=a-angle-.099*sin(z*2+angle)*twist
  f=f+.697*length*np.maximum(0,1-max(0,z)/(r*3.96))**2.21*np.exp((np.cos(delta)-1)*29)
 # Eased swelling below the main forks.
 for fork in [[.47,.68,.83],[.336,.476,.66],[.29,.415,.6]][var]:
  f+=np.exp(-((t-fork+.008)/.034)**2)*(.106+.046*np.sin(a*4+17*t))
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
  span=length*R0*(5.02 if aged else 4.38 if var else 3.19)
  D=vec(a);V=vec(a+pi/2)
  curl=twist*R(.678,1.19)
  swing=R(-.488,.467)
  points=[]
  for u,z in [(.03,1.54),(.203,.936),(.35,.586),(.46,.309),(.603,.125),(.71,.024),(.813,-.062),(.937,-.292),(1.07,-.49)]:
   w=u*(.39*sin(6.7*u)+.153*sin(13.6*u+j))*curl+swing*u*u
   points.append(D*span*u+V*R0*w+Z*R0*(z+.114*sin(u*10+a)*u))
  W=R0*np.array([.623,.512,.419,.328,.267,.204,.161,.11,.045])*(.81+.2*length)
  keep=[0,3,5,8] if lod==2 else [0,2,3,4,6,7,8] if lod else range(9)
  wood(np.array(points)[keep],W[list(keep)],'Roots',9)
  if lod==2 or not var or length<.82:continue
  for k in ([4,6] if not lod and j%3 else [4]):
   q=points[k];side=1 if (k==4)^(j%2==0) else -1
   d=vec(a+side*R(.477,1.13))
   reach=R(.861,1.488)*R0
   p=q+d*reach*.45-Z*R0*(.152 if k==4 else .061)
   f=q+d*reach*.881+V*R0*.173*side
   f[2]=R0*R(-.16,-.096)
   wood([q,p,f,f+d*reach*.43-Z*R0*.23],R0*np.array([.163,.112,.071,.014])*(1 if k==4 else .675),'Roots',6)
   if not lod and k==4 and aged and j%3==0:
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
  if not var:
   for j in range(8):scar(-1.5+2.41*j,.144+.092*j,.009+.003*sin(j))
  if aged:scar(-1.34,.223,.177)
  for j in range([2,5,7][var]):
   seed(idx*43+j+768)
   scar(-1.74+j*2.41+R(-.34,.26),R(.086,.368),r*R(.166,.267))
 rootwood(r)
trunk()
def quality(a,b,c):return (a,b,c)[lod]
# Scaffold: attachment height, azimuth, reach, height of elbow, droop.
limbs=[
 [(.35,186,1.01,2.08,.24),(.44,23,1.25,2.54,.22),(.48,-69,.95,2.26,.32),(.53,115,1.04,2.71,.24),(.61,-138,1.09,2.98,.26),(.69,-14,1.13,3.03,.18),(.76,159,.81,3.22,.14),(.81,66,.73,3.49,.11),(.9,-84,.57,3.45,.09)],
 [(.273,173,3.84,4.94,.68),(.31,14,4.51,5.52,.92),(.389,91,3.91,5.4,.76),(.426,-62,3.72,5.27,.45),(.451,-136,3.81,6.01,.66),(.528,127,3.85,6.59,.63),(.571,-3,3.56,6.45,.44),(.61,-98,2.59,6.82,.41),(.664,56,3.18,6.92,.49),(.69,177,3.66,7.14,.56),(.772,-37,2.5,7.62,.52),(.797,113,2.23,7.96,.49),(.84,-126,2.17,7.94,.38),(.919,24,1.61,8.14,.44)],
 [(.237,155,3.95,4.71,.93),(.324,-7,4.91,3.73,.92),(.382,72,3.75,4.75,.58),(.4,-124,3.91,4.96,.63),(.453,-44,3.89,4.65,.75),(.529,17,5.09,5.61,.78),(.563,119,3.98,6.19,.69),(.613,-88,2.81,5.97,.61),(.658,178,4.62,6.74,.56),(.723,50,3.62,6.36,.66),(.755,-27,3.78,6.44,.6),(.793,-131,2.69,6.52,.46),(.866,120,2.32,7.19,.48),(.907,11,2.43,7.17,.59)]
][var]
size=[.355,1.,1.04][var]
buds=[]
def scaffold():
 for j,(t,az,reach,peak,drop) in enumerate(limbs):
  seed(731+var*456+j*47)
  p=axis(t);a=radians(az);d=vec(a);b=vec(a+pi/2)
  sway=R(-.16,.16)*reach
  w=min(rad(t)*.72,r*reach/(1.38 if var==0 else 5.6)*.71)
  limb=[]
  for f in np.linspace(0,1,11):
   bend=sin(pi*f)*sway+sin(7*f)*reach*.034
   run=reach*(f**1.26+.027*sin(8*f))
   lift=(peak-p[2])*(1-(1-f)**1.71)-drop*f**5
   limb.append(p+d*run+Z*(lift+sin(12*f)*size*.084)+b*bend)
  widths=w*np.array([1.07,1.,.94,.89,.755,.625,.51,.4,.26,.146,.06])
  wood(limb,widths,n=14 if j<6 else 10,main=True)
  for k in range(4 if not var else 3,11):
   start=limb[k]
   turn=R(.58,1.5)*(1 if (k+j)%2 else -1) if k<10 else R(-.41,.41)
   heading=a+turn
   e=vec(heading)
   span=size*R(.83,1.62)*(1.07 if k<8 else .74)
   lift=size*R(.31,1.09)*(1 if k<8 else .7)
   if k==10:lift*=.27
   branch=[]
   for f in np.linspace(0,1,5):
    branch.append(start+span*(e*f+.3*(d-e)*f*(1-f))+Z*(lift*(1-(1-f)**2)-size*.15*f**4))
   ww=min(widths[k]*.76,.053*size)
   if lod==2:
    face=unit(np.cross(branch[-1]-start,Z))*ww
    emit('Twigs',[start-face,start+face,branch[2]-face*.57,branch[2]+face*.57,branch[3]-face*.3,branch[3]+face*.3,branch[4]],[(0,1,2),(2,1,3),(2,3,4),(4,3,5),(4,5,6)],bark)
   elif ww>.013:wood(branch,ww*np.array([1,.79,.49,.27,.127]),n=6)
   else:rod('Twigs',branch,np.linspace(ww,.003*size,5),bark*1.21,quality(5,3,3))
   descent=min(branch[-1][2]-.24,(.41+R(.11,.33))*branch[-1][2]+(1 if k>=8 else .0)*size*.71)
   if var==2 and j in [1,4,5] and k>6:descent=branch[-1][2]-.17
   if j in ([2] if var==0 else [3,7] if var==1 else [3,7,11]):descent*=.48
   if not var:
    if j in (2,6) or (k==5 and j%2):descent*=.56
    if k==7 and j in (0,1,5):descent*=.72
   if var==2 and j==3:descent*=.56
   buds.append((branch,heading,descent))
 # Small leaders at the apex.
 for a in np.arange(5)*tau/5:
  p=axis(1)
  reach=size*(.63+.19*sin(4*a))
  branch=[p+vec(a)*reach*f+Z*size*(.28*sin(f*2.5)+.13*f) for f in np.linspace(0,1,5)]
  rod('Twigs',branch,np.linspace(r*.047,.003*size,5),bark*1.25,4)
  buds.append((branch,a,H*.37))
scaffold()
leafCount=0
def leaves(P,light,hue,theta):
 global leafCount
 # Place individual petioles on the same polyline that generates the twig.
 D=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()]
 count=max(7,int(D[-1]/(.081 if var else .061)*quality(1,.51,1)))
 leafCount+=count
 t=np.linspace(.014,.984,count)
 t+=rng2.uniform(-.38,.38,count)/count
 t=t[:,None]
 # Ease spacing on the arch to keep a soft green outline along the top.
 t=np.clip(t,.005,.995)**1.21
 at=np.column_stack([np.interp(D[-1]*t.ravel(),D,P[:,j]) for j in range(3)])
 tan=norm(np.gradient(at,axis=0))
 turn=np.arange(count)[:,None]*2.65+theta+.41*np.sin(12*t)+rng2.uniform(-.24,.24,(count,1))
 edge=np.hstack([np.cos(turn),np.sin(turn),turn*0])
 side=np.cross(Z,edge)
 scale=(.63 if not var else 1)*quality(1,1.26,1)
 length=scale*rng2.uniform(.29,.51,(count,1))*(1-.43*t**5)
 width=length*rng2.uniform(.073,.113,(count,1))*quality(1,1.38,1)
 # Blades roll around the midrib, open higher on a spray and narrow near its tip.
 cant=rng2.uniform(-.69,.94,(count,1))
 across=side*np.cos(cant)+np.sin(cant)*(edge*.71+Z*.64)
 tip=norm(.51*tan+edge*(1.11-.69*t)-Z*(.73+.49*t)+X*.088)
 rim=norm(.48*edge+.46*Z+vec(theta)*.315+side*cant*.38)
 base=hue[None,:]*rng2.uniform(.84,1.12,(count,1))*light
 grad=mix(base,rgb(0xc1ca5d),.27*t**3)
 if not lod:
  params=[(0,0),(.29,-1),(.29,0),(.29,1),(.672,-.72),(.672,0),(.672,.72),(1,0)]
  faces=[[0,1,2],[0,2,3],[1,4,2],[2,4,5],[2,5,6],[2,6,3],[4,7,5],[5,7,6]]
 else:
  params=[(0,0),(.37,-1),(.37,1),(1,0)]
  faces=[[0,1,2],[1,3,2]]
 V=[];C=[];N=[]
 for f,e in params:
  sweep=np.sin(f*pi)*length
  V.append(at+tip*length*f+sweep*(.115*edge+.109*Z+.067*side*cant)+width*(across*e-Z*(.215*abs(e))))
  C.append(grad*(.83+.263*f+.086*e+.136*(1-abs(e))*sin(pi*f)))
  N.append(norm(rim+.39*e*across+Z*(.166-.194*f)))
 faces=(np.array(faces)[None,:,:]+len(V)*np.arange(count)[:,None,None]).reshape(-1,3)
 emit('Leaves',np.stack(V,1),faces,np.stack(C,1).reshape(-1,3),np.stack(N,1),np.tile([.25,.50],(count*len(V),1)))
def spray(P,light,hue,theta):
 t=np.linspace(0,1,len(P))[:,None]
 for a in [theta,theta+1.57]:
  right=vec(a)*(.273 if var else .121)*(1-.51*t**4)
  V=np.stack([P-right,P+right],1)
  uv=np.column_stack([np.tile([.018,.482],len(P)),np.repeat(.007+.985*t,2)])
  C=np.repeat(mix(hue*light,rgb(0xbaca61),.187*t**3),2,axis=0)
  emit('Leaves',V,quilt(len(P),2),C,np.tile(unit(Z*.76+vec(theta)),(len(V)*2,1)),uv)
rng2=np.random.default_rng(721+var)
for idx,(branch,a,descent) in enumerate(buds):
 seed(7931+idx*39+var)
 hue=mix(rgb([0x669946,0x4e8746,0x468358][var]),rgb([0xaac851,0x96b548,0x92ae50][var]),R(.01,.87))
 light=.864+.14*(branch[-1][2]/H)+.1*cos(a+2.37)
 for i in range(4 if var else (2 if idx%4 else 3)):
  seed(801+idx*351+i*71)
  root=branch[[4,3,2,4][i]]
  theta=a+[.21,1.24,-1.23,-.67][i]+R(-.52,.52)
  d=vec(theta);b=vec(theta+pi/2)
  L=descent*R(.66,1.12)*[1.03,.9,.74,.57][i]
  L=min(L,root[2]-(R(.27,.55) if var else R(.17,.26)))
  spread=size*R(.33,.915)
  rise=size*R(.103,.46)
  swing=R(-.155,.155)*size
  phase=R(0,tau)
  # Keep a soft arch at the shoulder and converge towards gravity below it.
  if not var and idx%7 in (0,3) and i>0:continue
  if (lod==1 and i==3) or (lod==2 and i>=2):continue
  t=np.linspace(0,1,quality(12,7,5))[:,None]
  P=root+d*(spread*(1-np.exp(-6.42*t))+swing*t*t)+Z*(rise*np.sin(pi*t**.67)*(1-t)**3-L*t**1.39)
  P+=b*(size*(.081*np.sin(9.1*t+phase)+.028*np.cos(18*t+phase))*t+swing*np.sin(4.7*t))
  P+=X*(.074*L*t**2+.068*size*np.sin(8*t)*t)
  if lod<2:
   rod('Twigs',P,np.linspace(.0108,.00235,len(P))*size,rgb(0x938339)*R(.77,1.08),quality(3,3,3))
   leaves(P,light*R(.9,1.05),hue,theta)
  else:spray(P,light,hue,theta)
if lod<2:
 R0=r
 for j in range([14,19,22,32,24][var]):
  seed(2993+var+j*95)
  a=R(0,tau)
  origin=vec(a)*R0*R(1.625,3.734)-Z*.009
  for i in range(int(R(4,10)) if not lod else 3):
   u=vec(R(0,tau));v=np.cross(Z,u);h=R(.082,.226)*S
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
  b=np.cross(Z,d)*(.096)
  col=rgb(pick([0x9a7a28,0xa79a46,0x9f8836,0x7c913a]))
  emit('Litter',[o,o+d*.54-b,o+d*.91-b*.723+Z*.008,o+d+Z*.014,o+d*.94+b*.71+Z*.011,o+d*.53+b,o+d*.58+Z*.003],[[6,i,(i+1)%6] for i in range(6)],col)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Lieu Viet V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 drift=u+.012*noise(6,2)+.0046*noise(16,4)+.0018*noise(35,14)
 ridges=noise(58,4,drift)+.37*noise(96,12,drift)+.19*noise(101,23,drift)
 groove=np.clip((ridges-.73)*1.5,0,1)*np.clip(.66+.38*noise(9,7),.12,1)
 fine=noise(122,9,drift)
 pore=noise(151,36,drift)
 lichen=np.clip(noise(7,6)+.56*noise(28,25)+.22*pore-1.49,0,1)
 light=.916-.365*groove+.065*noise(27,3,drift)+.037*pore+.063*fine+.018*noise(256,201)
 light+=.119*(np.roll(groove,1,1)-np.roll(groove,-1,1))
 light=np.clip(light,.31,1.18)
 if var==0:light=.17+.83*light
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 # Distant LOD only. Continuous stem and alternating lanceolate leaves.
 x=(u-.25)/.233
 y=(v-.007)/.986
 alpha=np.clip((.048-.019*y-abs(x))*98,0,1)
 light=.956+0*x
 for k in range(26):
  base=.016+k*.0325
  dx=x*(-1 if k%2 else 1)
  span=(.71+.22*sin(1.42*k))*min(1,(27-k)*.21)
  z=dx/span
  sh=np.sin(np.clip(z,0,1)**.79*pi)
  dist=y-base-z*(.075+.022*sin(3.15*k))-.049*z*z
  leaf=np.clip(((.021 if lod==2 else .034)*sh**.88-abs(dist))*430,0,1)*(z>=0)*(z<1)
  light=np.where(leaf>0,.912+.052*np.sign(dist)+.037*np.cos(9*k)+.052*z,light)
  alpha=np.maximum(alpha,leaf)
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
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo va la lieu')]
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
 if name=='Leaves' and lod==2:g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.32)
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
