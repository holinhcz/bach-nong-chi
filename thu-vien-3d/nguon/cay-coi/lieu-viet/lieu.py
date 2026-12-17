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
 if name=="Leaves" or (name in ("Trunk","Boughs","Roots") and lod<2):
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
  W[:2]*=[.93,1.04]
 if main and lod<2 and len(P)>5:
  # Add rings near the bark. Preserve branch centreline interpolation at the join.
  Rb=rad(P[0,2]/H)
  k=min(d[-1]*.39,Rb/max(.45,np.linalg.norm(unit(P[1]-P[0])[:2])))
  samp=np.unique(np.r_[d,0,k*.56,k*.8,k,k*1.29,k*1.63])
  W=PchipInterpolator(d,W)(samp)
  P=CubicSpline(d,P,bc_type='natural')(samp)
  lip=np.exp(-((samp-k*.84)/(.61*k))**2)
  W*=1+.285*lip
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
  D[:,:,2]*=1.19-.54*t
  wave+=.112*np.cos(a*3+6*t)+.041*np.sin(5*a+t*7.3)
 if main:
  # Seat the first ring fully inside the trunk. Follow the tangent out of the fork.
  k0=rad(P[0,2]/H)
  W*=.46+.54*np.clip(d/(1.12*k0),0,1)**.78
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
  blend=np.clip((2.16-distance/radius0)/1.21,0,.954)
  radial=norm(radial-E[0]*.04)
  N=norm(mix(N,radial,blend**1.24))
 if roots:
  outward=norm(V*np.array([1,1,0]))
  contact=np.clip(1.2-t*2.43,0,.954)
  N=norm(mix(N,outward,contact[:,:,None]))
 C=bark*(.96+wave[:,:,None]*1.19+N[:,:,2:]*.115)
 if aged or roots:
  patch=np.clip(.54+.42*np.sin(V[:,:,0]*4.2+V[:,:,1]*2.6+V[:,:,2]*1.9)+.22*np.cos(6*a+14*t),0,1)
  C=mix(C,rgb(0x5a6931),patch[:,:,None]*np.maximum(N[:,:,2:],0)**1.7*(.63 if roots else .43))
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
 [(0,0),(-.106,.043),(-.245,.077),(-.134,.034),(.105,-.075),(.148,-.044),(.262,.014),(.411,.132)],
 [(0,0),(-.143,.111),(-.239,.182),(.257,.443),(.437,.372),(.252,.271)],
 [(0,0),(.34,-.09),(1.32,-.14),(2.11,.12),(2.62,.41),(3.17,.45)]][var]
curve=CubicSpline(np.linspace(0,1,len(profile)),profile,bc_type='natural')
seed(8242+var)
nr=[5,7,7][var]
roots=[(j*tau/nr+R(-.319,.319),R(.694,1.174),R(-1,1)) for j in range(nr)]
def axis(t):return pt(*curve(max(t,0)),t*H)
def rad(t):
 return r*np.interp(t,[0,.041,.159,.37,.64,.81,.94,1],[1.37,1.15,.985,.829,.51,.333,.18,.052])*(1+.028*sin(t*22+idx))
def shape(a,z):
 t=z/H
 u=a-.135*sin(6*t)-.067*z
 furrow=(.5+.5*np.sin(u*13+.49*np.sin(u*6+z*1.64)))**4
 f=1+.054*np.sin(6*u)+.029*np.cos(11*u+z)+.016*np.sin(19*a+1.25*z)-(.028 if not var else .072)*furrow
 for angle,length,twist in roots:
  delta=a-angle-.099*sin(z*2+angle)*twist
  f=f+(.61 if aged else .68)*length*np.maximum(0,1-max(0,z)/(r*3.96))**2.21*np.exp((np.cos(delta)-1)*29)
 # Eased swelling below the main forks.
 for fork in [[.47,.68,.83],[.336,.476,.66],[.29,.415,.6]][var]:
  f+=np.exp(-((t-fork+.008)/.052)**2)*(.093+.036*np.sin(a*4+17*t))
 for fork,az,reach,peak,drop in limbs:
  rise=max(.082,rad(fork)*1.62)
  if abs(z-H*fork)>3.2*rise:continue
  collar=np.exp(-((z-H*fork-.58*rise)/(rise*1.18))**2)
  f+=.29*collar*np.exp((np.cos(a-radians(az))-1)*4.65)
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
   z=R0*(h*depth+.079*sin(12*f+a)*f)
   points.append(axis(max(0,z)/H)+D*span*f+side*R0*drift+Z*min(z,0))
  W=R0*weight*np.array([.598,.625,.524,.419,.324,.264,.191,.132,.076])
  keep=[[0,1,2,3,4,5,6,7,8],[0,2,3,4,6,7,8],[0,3,5,8]][lod]
  wood(np.array(points)[keep],W[keep],'Roots',11)
  if lod==2:continue
  for k in ([4,5] if not lod and j%3!=0 else [4]):
   q=points[k]
   sign=1 if (k==4)^(j%2==0) else -1
   direction=vec(a+sign*R(.45,1.18))
   reach=R(1.64,2.72)*R0
   fork=[q]
   for f,z in [(.27,.013),(.5,-.044),(.78,-.19),(1,-.35)]:
    tip=q+direction*reach*f+side*sign*R0*.188*sin(f*5.12)
    tip[2]=R0*z
    fork.append(tip)
   wood(fork,R0*np.array([.173,.115,.075,.049,.017])*(1 if k==4 else .74),'Roots',7)

   if not lod and k==4 and j%2==0:
    p=fork[1]
    small=[p,p+.49*R0*D-Z*.031*R0,p+.87*R0*D+.31*side*R0-Z*.054*R0,p+1.31*R0*D+.53*side*R0-Z*.21*R0]
    wood(small,R0*np.array([.079,.061,.042,.014]),'Roots',6)
def woodcolor(a,z,F,t):
 v=bark*(1-(.16 if not var else .299)*F+.049*np.sin(a*7+.71*z)+.063*np.cos(5*a+z))[:,None]
 v=mix(v,rgb(0xA48A63),.438*t**.91)
 moss=np.clip(.224+.233*np.cos(a*3-.9*z)+.14*np.cos(14*a+4*z)+.373*np.sin(5*z+2*a),0,1)
 v=mix(v,rgb(0x586834),moss[:,None]*(.77 if aged else .48)*exp(-z*.81))
 return v*np.clip(.729+.53*z,.57,1.013)

def trunk():
 m=([32,16,8] if not var else [70,28,12] if aged else [58,22,10])[lod]
 a=np.linspace(0,tau,m+1)
 D=np.stack([np.cos(a),np.sin(a),a*0],1)
 heights=np.unique(np.r_[np.linspace(-.042,r*2.65,[10,6,3][lod]),np.linspace(0,H,[54,22,12][lod])])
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
  if aged:scar(-1.34,.223,.177)
  for j in range([2,5,7][var]):
   seed(idx*43+j+768)
   scar(-1.74+j*2.41+R(-.34,.26),R(.086,.368),r*R(.166,.267))
 rootwood(r)
def quality(a,b,c):return (a,b,c)[lod]
# Scaffold: attachment height, azimuth, reach, height of elbow, droop.
limbs=[
 [(.35,186,1.01,2.08,.24),(.44,23,1.25,2.54,.22),(.48,-42,.82,2.46,.25),(.53,115,1.04,2.71,.24),(.61,-138,1.09,2.98,.26),(.69,-14,1.13,3.03,.18),(.76,159,.81,3.22,.14),(.81,66,.73,3.49,.11),(.9,-84,.57,3.45,.09)],
 [(.273,173,3.84,4.94,.68),(.31,14,4.51,5.52,.92),(.389,91,3.91,5.4,.76),(.414,-49,3.77,5.39,.54),(.451,-136,3.81,6.01,.66),(.528,127,3.85,6.59,.63),(.571,-3,3.56,6.45,.44),(.615,-115,2.37,6.87,.46),(.664,56,3.18,6.92,.49),(.69,177,3.66,7.14,.56),(.772,-37,2.5,7.62,.52),(.797,113,2.23,7.96,.49),(.84,-126,2.17,7.94,.38),(.919,24,1.61,8.14,.44)],
 [(.237,155,3.95,4.71,.93),(.333,-12,5.97,3.94,1.12),(.382,72,3.75,4.75,.58),(.4,-124,3.91,4.96,.63),(.46,-39,4.49,4.76,.91),(.512,24,5.63,5.51,.94),(.563,119,3.98,6.19,.69),(.613,-88,2.81,5.97,.61),(.658,178,4.62,6.74,.56),(.723,50,3.62,6.36,.66),(.755,-27,3.78,6.44,.6),(.793,-131,2.69,6.52,.46),(.866,120,2.32,7.19,.48),(.907,11,2.43,7.17,.59)]
][var]
size=[.355,1.,1.04][var]
buds=[]
trunk()
def scaffold():
 for j,(t,az,reach,peak,drop) in enumerate(limbs):
  seed(731+var*456+j*47)
  p=axis(t);a=radians(az);d=vec(a);b=vec(a+pi/2)
  sway=R(-.137,.137)*reach
  w=min(rad(t)*.72,r*reach/(1.38 if var==0 else 5.6)*.71)
  limb=[]
  for f in np.linspace(0,1,11):
   bend=sin(pi*f)*sway+sin(7*f)*reach*.034
   run=reach*(f**1.24+.029*sin(5.9*f))
   lift=(peak-p[2])*(1-(1-f)**1.71)-drop*f**5
   limb.append(p+d*run+Z*(lift+sin(8.8*f)*size*.069)+b*bend)
  widths=w*np.array([1.07,1.,.94,.89,.755,.625,.51,.4,.26,.146,.06])
  wood(limb,widths,n=12 if j<6 else 8,main=True)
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
    branch.append(start+span*(e*f+.3*(d-e)*f*(1-f))+Z*(lift*(1-(1-f)**2)-size*.19*f**3))
   ww=min(widths[k]*.76,.053*size)
   if lod==2:
    face=unit(np.cross(branch[-1]-start,Z))*ww
    emit('Twigs',[start-face,start+face,branch[2]-face*.57,branch[2]+face*.57,branch[3]-face*.3,branch[3]+face*.3,branch[4]],[(0,1,2),(2,1,3),(2,3,4),(4,3,5),(4,5,6)],bark)
   elif ww>.013:wood(branch,ww*np.array([1,.79,.49,.27,.127]),n=6)
   else:rod('Twigs',branch,np.linspace(ww,.003*size,5),bark*1.21,quality(5,3,3))
   descent=min(branch[-1][2]-.24,(.41+R(.11,.33))*branch[-1][2]+(1 if k>=8 else .0)*size*.71)
   if var==2 and j in [1,4,5] and k>6:descent=branch[-1][2]-.17
   if j in ([2] if var==0 else [3,7] if var==1 else [3,7,11]):descent*=.48
   # Outer sprays have more room to fall. Keep daylight at the front forks.
   if not var:
    descent*=.74 if k<8 else .85
    if j==2:descent*=.68
   elif var==1:
    descent*=.66 if k<6 else .87 if k<8 else 1.
    if j in (3,4,7,11) and k<8:descent*=.66
   else:
    if k<=6 or j in (3,7,11):descent*=.76
    if j in (1,4,5) and k>=8:descent=branch[-1][2]-.115
   buds.append((branch,heading,descent,j,k))
 for a in np.arange(5)*tau/5:
  p=axis(1)
  reach=size*(.63+.19*sin(4*a))
  branch=[p+vec(a)*reach*f+Z*size*(.28*sin(f*2.5)+.13*f) for f in np.linspace(0,1,5)]
  rod('Twigs',branch,np.linspace(r*.047,.003*size,5),bark*1.25,4)
  buds.append((branch,a,H*.27,-1,7))
scaffold()
leafCount=0
def leaves(P,light,hue,theta,serial):
 global leafCount
 # Keep phyllotaxis and the identity of retained leaves across levels.
 gen=np.random.default_rng(91241+serial*17+var*53)
 D=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()]
 count=max(8,round(D[-1]/(.063 if var else .048)))
 t=np.linspace(.012,.989,count)[:,None]
 t=np.clip(t+gen.uniform(-.36,.36,t.shape)/count,.003,.993)**1.08
 at=np.column_stack([np.interp(D[-1]*t.ravel(),D,P[:,j]) for j in range(3)])
 tan=norm(np.gradient(at,axis=0))
 turn=np.arange(count)[:,None]*2.4+theta+.54*np.sin(9*t+theta)+gen.uniform(-.46,.46,t.shape)
 edge=np.hstack([np.cos(turn),np.sin(turn),turn*0])
 side=np.cross(Z,edge)
 age=gen.random(t.shape)
 young=np.clip((t-.72)*3.1+age*.26,0,1)
 dry=np.clip((age-.969)*32,0,1)*(1-t)**1.5
 length=(.62 if not var else 1)*gen.uniform(.184,.326,t.shape)*(1-.37*t**4)*(1+.06*np.cos(4*turn))
 width=length*gen.uniform(.061,.09,t.shape)
 twist=gen.uniform(-.68,.68,t.shape)
 cant=gen.uniform(-.96,1.12,t.shape)
 arch=gen.uniform(.069,.14,t.shape)
 sweep=gen.uniform(-.067,.067,t.shape)
 tip=norm(.39*tan+edge*(1.18-.65*t)-Z*(.54+.54*t)+X*.10)
 sun=np.clip(.49+.29*edge[:,0:1]+.20*np.cos(9*t+theta),0,1)
 base=hue[None,:]*gen.uniform(.85,1.1,t.shape)*light
 grad=mix(base,rgb(0xa5bd57),(.22+.48*sun)*young)
 grad=mix(grad,rgb(0x94ae8a),np.clip(-cant*.26,0,.24))
 grad=mix(grad,rgb(0xc89c48),dry)
 design=gen.integers(0,3,size=t.shape)
 axes=norm(side-tip*np.sum(tip*side,axis=1,keepdims=True))
 perp=norm(np.cross(tip,axes))
 # Sections are centred on the shoot, then arch away and roll under gravity.
 frac=[0,.28,.635,1] if lod==0 else [0,1]
 keep=np.ones(count,bool)
 if lod:
  keep[(np.arange(count)+serial)%3==1]=False
  length*=1.14
  width*=1.219
 V=[];C=[];N=[];UV=[]
 for f in frac:
  roll=cant+twist*(f-.42)
  across=axes*np.cos(roll)+perp*np.sin(roll)
  bend=length*(arch*(.48*edge+.865*Z)+side*sweep)
  centre=at+tip*length*f+bend*(4*f*(1-f))
  tangent=norm(tip*length+4*(1-2*f)*bend)
  normal=norm(np.cross(tangent,across))
  for e in [-1,1]:
   hw=([.56,1.13,1.08,.48][frac.index(f)] if not lod else 1.09)
   V.append(centre+width*across*e*hw)
   C.append(grad*(.88+.09*f+.04*e+.084*sin(pi*f)))
   N.append(norm(.65*normal+.32*Z+.27*edge+.18*e*across))
   UV.append(np.hstack([(design+.5+e*hw*.419)/6.,np.full(t.shape,.022+.956*f)]))
 leafCount+=int(sum(keep))
 m=len(frac)*2
 faces=(quilt(len(frac),2)[None,:,:]+m*np.arange(sum(keep))[:,None,None]).reshape(-1,3)
 def flat(a):return np.stack(a,1)[keep].reshape(-1,a[0].shape[-1])
 emit('Leaves',flat(V),faces,flat(C),flat(N),flat(UV))
def spray(P,light,hue,theta,serial):
 # Eight different masks follow the same curved shoots. Their base stays fixed.
 t=np.linspace(0,1,len(P))[:,None]
 for j,a in enumerate([theta,theta+1.57]):
  turn=a+.34*np.sin(4.5*t+theta)
  right=np.hstack([np.cos(turn),np.sin(turn),t*0])*[.098,.26,.279][var]*(1-.34*t**3)
  V=np.stack([P-right,P+right],1)
  chart=(serial*5+j*3)%8
  uv=np.column_stack([np.tile([.017,.983],len(P))*.125+(chart%4)*.125,(np.repeat(.012+.976*t,2)+chart//4)*.5])
  C=np.repeat(mix(hue*light*.94,rgb(0xa9bf62),.22*t**3),2,axis=0)
  emit('Leaves',V,quilt(len(P),2),C,np.tile(unit(Z*.49+vec(a)),(len(V)*2,1)),uv)
for idx,(branch,a,descent,j,k) in enumerate(buds):
 seed(7931+idx*39+var)
 hue=mix(rgb([0x497c3f,0x376e3e,0x386c4b][var]),rgb([0x9cb852,0x97b451,0x92aa51][var]),R(.08,.88))
 hue=mix(hue,rgb(0x79a598),R(.01,.26)*(1 if var else .36))
 light=.842+.186*(branch[-1][2]/H)+.09*cos(a+2.37)
 total=2 if not var else 3 if k<7 or j<0 else 4
 if var==0 and (j==2 or (idx%4==1 and k<9)):total=1
 if var==1 and j in (3,7,11) and k<7:total=2
 for i in range(total):
  seed(801+idx*351+i*71)
  root=branch[[4,3,2,4][i]]
  theta=a+[.21,1.24,-1.23,-.67][i]+R(-.52,.52)
  d=vec(theta);b=vec(theta+pi/2)
  L=descent*R(.62,1.135)*[1.05,.91,.71,.59][i]
  if var==2 and j in (1,5) and k>=9 and i==0:L=root[2]-.201
  if not var:L=min(L,root[2]*.53)
  if var==1 and L>root[2]*.68:L=.68*root[2]+.35*(L-.68*root[2])
  if var==1 and j==0 and k==10:L*=.885
  L=min(L,root[2]-(R(.39,.61) if var else R(.234,.335)))
  spread=size*R(.32,.964)
  rise=size*R(.14,.58)
  swing=R(-.213,.235)*size
  phase=R(0,tau)
  if lod==2 and i>=2:continue
  n=quality(12 if L>1.75 else 9,7,6)
  t=np.linspace(0,1,n)[:,None]
  # A shared breeze, loose curls on the outside and a short upsweep at the shoulder.
  P=root+d*(spread*(1-np.exp(-5.48*t))+swing*t*t)+Z*(rise*np.sin(pi*t**.79)*(1-t)**2-L*t**1.41)
  P+=b*(size*(.109*np.sin(7.1*t+phase)+.038*np.cos(13*t+phase))*t+swing*np.sin(4.72*t))
  P+=X*((.096+.065*sin(a+theta))*L*t**2+.067*size*np.sin(7*t)*t)
  P+=b*(size*(.051*np.sin(10*t+phase)+.027*np.sin(15*t+theta))*np.sin(t*pi))
  P+=Z*(size*.071*np.sin(8.4*t+phase)*np.sin(t*pi))
  P[0]=root
  if lod==2:spray(P,light,hue,theta,idx*4+i);continue
  W=np.linspace(.0098,.00138,len(P))*size
  C=rgb(0x88783d)*R(.77,1.08)
  if not lod:rod('Twigs',P,W,C,3)
  else:
   U=norm(np.cross(np.gradient(P,axis=0),vec(theta+.91)))*W[:,None]*1.42
   emit('Twigs',np.stack([P-U,P+U],1),quilt(len(P),2),C)
  leaves(P,light*R(.91,1.069),hue,theta,idx*4+i)
if lod<2:
 R0=r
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
  b=np.cross(Z,d)*(.096)
  col=rgb(pick([0x9a7a28,0xa79a46,0x9f8836,0x7c913a]))
  emit('Litter',[o,o+d*.54-b,o+d*.91-b*.723+Z*.008,o+d+Z*.014,o+d*.94+b*.71+Z*.011,o+d*.53+b,o+d*.58+Z*.003],[[6,i,(i+1)%6] for i in range(6)],col)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Lieu Viet V3'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 n=1024 if lod!=1 else 512
 v,u=np.mgrid[:n,:n]/n
 rg=np.random.default_rng(28173+var)
 def noise(x,y,uv=u):
  return map_coordinates(rg.normal(size=(y,x)),[v*y,uv*x],order=3,mode='grid-wrap')
 drift=u+.009*noise(6,2)+.0032*noise(16,4)+.0012*noise(35,14)
 ridges=noise(75,6,drift)+.37*noise(96,12,drift)+.19*noise(101,23,drift)
 groove=np.clip((ridges-.73)*1.5,0,1)*np.clip(.66+.38*noise(9,7),.12,1)
 fine=noise(185,11,drift)
 pore=noise(151,36,drift)
 lichen=np.clip(noise(7,6)+.56*noise(28,25)+.22*pore-1.49,0,1)
 # Tapering fissures and raised weathered edges in the old bark.
 fracture=abs(np.sin(tau*(19*drift+.19*noise(14,3)+.05*noise(64,9))))
 fissure=np.clip((.28-fracture)*5,0,1)*np.clip(.72+.54*noise(25,6),0,1)
 light=.952-(.158 if not var else .56)*fissure-.399*groove+.065*noise(27,3,drift)+.037*pore+.063*fine+.018*noise(256,201)
 light+=.136*(np.roll(groove,1,1)-np.roll(groove,-1,1))
 light=np.clip(light,.31,1.18)
 if var==0:light=.28+.72*light
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 # The left atlas half holds three Salix laminae or eight distant branchlets.
 if lod!=2:
  k=np.floor(u*6)
  x=((u*6)%1-.5)/.419
  y=(v-.022)/.956
  t=np.clip((y-.071)/.929,0,1)
  x=x-(.068*np.sin(5*t+k*2.37)+.046*np.sin(9*t+k)) * np.sin(pi*t)
  # Narrow petiole, elongated tapered tip, asymmetric serrate margins.
  margin=(np.sin(pi*t**(.756+.067*k)))**.768*(.908+.036*np.cos(7*t+k))
  margin+=.019*(np.mod(t*53+np.sign(x)*.27,1)-.46)*np.sin(pi*t)**.44
  margin=np.maximum(.073*(1-t)**4,margin)
  alpha=np.clip(.5+71*(margin-abs(x)),0,1)*(y>=0)*(y<1)
  centre=np.exp(-(x/(.018+.038*(1-t)))**2)
  veins=18*t-abs(x)*(1.25+.34*t)-.32*x*x+.32*np.sin(t*13+k)+np.sign(x)*.263
  vein=np.exp(-23*np.sin(veins*pi)**2)*(1-.69*abs(x))
  light=.872+.248*centre+.096*vein+.034*np.tanh(x*19)-.067*abs(x)+.029*np.sin(6*t+k)
  light+=.027*noise(171,271)+.06*np.exp(-((margin-abs(x))/.04)**2)
  light=np.where(y<.071,.99,light)
  light=np.where(alpha>0,light,.9)
 else:
  # Independently curved leaves at irregular nodes, with a fine tapering rachis.
  from PIL import Image,ImageDraw
  canopy=Image.new('LA',(n,n),(232,0))
  for k in range(8):
   pr=random.Random(528+k*78)
   w=n//8;h=n//2
   tile=Image.new('LA',(w,h),(228,0));pen=ImageDraw.Draw(tile)
   def xy(x,y):return (int((.5+.483*x)*w),int((.012+.976*y)*h))
   pen.line([xy(0,0),xy(0,.936)],fill=(157,255),width=max(1,w//68))
   count=(20 if not var else 24)+(k*7)%10
   for b in range(count):
    t=max(.004,(b+pr.uniform(-.31,.31))*.889/count)
    sign=(-1 if sin(2.42*b+k+.63*sin(b))<0 else 1)
    reach=sign*pr.uniform(.28,.979)*(1-.51*t**5)
    fall=min(pr.uniform(.044,.135)+.026*t, .996-t)
    wave=pr.uniform(-.038,.014)*(1-t)
    width=pr.uniform(.010,.019)*(1-.35*t)
    points=[]
    for side in [1,-1]:
     for f in np.linspace(0,1,13)[::side]:
      radius=sin(pi*f**.78)**.78*width*side
      points.append(xy(reach*(f+.14*sin(f*pi))-radius*sign*fall*12,t+fall*f+wave*sin(f*pi)+radius))
    pen.polygon(points,fill=(pr.randint(189,255),255))
   canopy.paste(tile,((k%4)*w,(k//4)*h))
  light,alpha=np.moveaxis(np.array(canopy).astype(float)/255,-1,0)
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
 if name=='Leaves':g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.32)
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
