"""Bombax ceiba. Metres, z up. python3 bombax.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(5) or lod not in range(3):raise SystemExit('python bombax.py [0..4] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['gao-non','gao-truong-thanh','gao-thang-ba','gao-co-thu','gao-linh-thieng']
stem=ids[var];dry=var==3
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
 if name=='Petals':uvs[name].append(np.asarray(UV).reshape(len(V),2))
 if name in ('Trunk','Boughs','Roots','Leaves'):
  if UV is None:UV=np.stack([V[:,0]*.47-V[:,1]*.37,V[:,2]*.36+V[:,1]*.11],1)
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
def mix(a,b,t):return a*(1-t)+b*t
def quilt(r,n):
 off=np.arange((r-1)*n)
 off=off[off%n<n-1]
 return np.stack([off,off+1,off+n,off+1,off+n+1,off+n],1).reshape(-1,3)
# Height to terminal fork and radius at breast height, in metres.
from scipy.interpolate import PchipInterpolator, CubicSpline
H=[4.26,11.8,11.15,11.4,10.35][var]
r=[.113,.377,.415,.815,.845][var]
S=[.49,1.,1.,1.18,1.12][var]
aged=var>=3
bark=rgb([0x89845c,0x94836d,0x8e7359,0x89735c,0x735843][var])
seed(6685+var*202)
spines=[
 [(0,0),(.07,.01),(-.03,.05),(.12,.02),(.19,-.04),(.15,.05),(.27,.01)],
 [(0,0),(-.07,.05),(-.18,.03),(.12,.13),(.34,.04),(.11,.19),(.36,.31)],
 [(0,0),(.1,-.06),(.26,.05),(.19,.18),(-.12,.29),(-.48,.2),(-.31,.46)],
 [(0,0),(.27,.08),(.06,.21),(-.42,.08),(-.23,-.13),(.37,.3),(.94,.65)],
 [(0,0),(-.45,.21),(-.13,.08),(.88,-.05),(.21,.22),(-.52,.62),(-1.2,.64)]]
profile=CubicSpline([0,.16,.31,.51,.67,.84,1],spines[var])
def axis(t):return pt(*profile(max(0,t)),H*t)
def rad(t):
 return r*np.interp(t,[0,.13,.37,.52,.74,.94,1],[1.34,1,.832,.69,.45,.19,.063])*(1+.065*sin(17*t+var))
# Buttresses are pleats of the trunk surface. The hollows are recessed into the surface.
fans=[5,6,6,7,7][var]
fins=[(tau*(k+R(-.24,.24))/fans,R(.72,1.439),R(.86,1.2),R(-.27,.23)) for k in range(fans)]
def shape(a,z):
 t=z/H;age=1 if aged else .7 if var else .18
 twist=(.19 if not aged else .56)*sin(t*8+.5)+(.83 if var==4 else .32)*t
 f=1+.055*np.sin(5*(a-twist)+2*t)+.042*np.sin(9*a-twist*7)+.021*np.sin(17*a+5*z)
 if aged:f+=.125*np.sin(3*a-2*twist+1.3)
 ridges=0
 for b,reach,h,slope in fins:
  relief=np.maximum(0,1-max(z,0)/(r*5.85*h))**2.45
  delta=a-b-slope*min(1,z/(r*4))-.06*sin(z*2+b)
  ridges+=reach*np.exp((np.cos(delta)-1)*(43 if aged else 39))*relief
 f=f+age*1.43*ridges
 groove=.45+.28*np.sin(a*13-10*twist)+.27*np.cos(a*7+2.34*twist)
 furrow=(.5+.5*np.cos(19*(a-.31*twist)+.49*np.sin(7*a+z)+.25*np.sin(z*3)))**6
 f+=.058*groove*(.3+age)-furrow*(.063 if aged else .025)
 groove-=furrow*.72
 hollow=np.zeros_like(a);rim=np.zeros_like(a)
 if var==4:
  dist=np.sqrt((2*np.sin(.5*(a+1.36-.29*(z-1.8)))/.47)**2+((z-2.05)/1.114)**2)
  dist+=.041*np.sin(6*z+3*a)+.03*np.cos(16*a-z)
  hollow=np.clip((1.014-dist)*2.98,0,1)
  rim=np.exp(-((dist-1.08)/.16)**2)
  hollow=hollow**2*(3-2*hollow)
  f=f*(1-.87*hollow)+.178*rim
 return f,groove,hollow,rim
def trunk():
 n=([48,25,10] if var==0 else [124,57,25] if aged else [74,36,14])[lod]
 a=np.linspace(0,tau,n+1);D=np.stack([np.cos(a),np.sin(a),0*a],1)
 T=np.unique(np.r_[np.linspace(-.062,min(r*4,H*.42),[17,9,4][lod]),np.linspace(0,H,[41,23,12][lod]),np.linspace(.46,3.36,[31,15,7][lod]) if var==4 else []])
 V=[];C=[];uv=[]
 for z in T:
  t=max(z/H,0);f,g,h,k=shape(a,z)
  P=axis(z/H)+D*f[:,None]*rad(t)
  V.append(P)
  base=bark*(.9+.23*g+.053*np.cos(8*a+14*t)+.057*sin(2*z))[:,None]
  moss=np.clip(.31+.26*np.cos(a*4-3*t)+.31*np.sin(a*3+3*z)+.21*np.cos(17*a+4*z),0,1)
  base=mix(base,rgb(0x526733),moss[:,None]*(.19+.77*exp(-t*4))*float(aged or var==1))
  base=mix(base,rgb(0xb9986b),k[:,None]*.61)
  base*=np.clip(.64+z*.44,.42,1.02)
  base=mix(base,rgb(0x120a07),h[:,None]**.68)
  C.append(base)
  uv.append(np.stack([(a/tau)*([1,2,2,3,4][var])-.13*sin(8*t),z*.36+.061*np.cos(4*a+z)],1))
 V=np.array(V);D=V[:,:-1]
 N=norm(np.cross(np.roll(D,-1,axis=1)-np.roll(D,1,axis=1),np.gradient(D,axis=0)))
 emit('Trunk',V,quilt(len(T),n+1),np.vstack(C),np.concatenate((N,N[:,:1]),1),uv)
 # Conical prickles emerge from broad scabby shoulders.
 if var in (0,1,2) and lod<2:
  for j in range([108,98,57][var]):
   a=j*2.4+R(-.23,.23);t=R(.085,.826 if var==0 else .53)
   if lod and j%3:continue
   width=R(.018,.039) if not var else R(.032,.066)
   p=axis(t)+vec(a)*(rad(t)*shape(np.array([a]),t*H)[0][0]-width*.49)
   d=vec(a)+Z*R(-.21,.55)
   col=rgb(pick([0xa38660,0x8f724c,0x68573a]))
   rod('Prickles',[p,p+d*width*.58,p+d*width*1.7],[width*1.13,width*.69,.0007],np.repeat([bark*.51,col*1.17,rgb(0x493526)],5 if not lod else 3,0),5 if not lod else 3)
trunk()

def wood(P,W,name='Boughs',n=9,main=False):
 # Keep original attachment points while inserting smooth sections between them.
 P=np.array(P);W=np.array(W)
 m=max(3,[n,round(n*.64),round(n*.37)][lod])
 roots=name=='Roots'
 d=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()]
 if lod==0 or lod==1 and (main or roots):
  amount=3 if not lod and (main or roots) else 2
  steps=np.interp(np.arange((len(P)-1)*amount+1)/amount,np.arange(len(P)),d)
  P=CubicSpline(d,P,bc_type='natural')(steps)
  W=PchipInterpolator(d,W)(steps)
  d=steps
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
  D[:,:,2]*=1.27
  wave+=.099*np.cos(a*3+6*t)
  D[:,:,2]*=1+.14*np.exp(-t*5)
 if main:
  # Broaden the lower lip of the collar, then let it flow into the limb.
  ramp=np.exp(-(t/.17)**2)
  D[:,:,2]*=1+ramp*(.41-.29*D[:,:,2])
  wave+=.065*ramp*np.sin(5*a+t*3)
 V=P[:,None,:]+D*W[:,None,None]*(1+wave[:,:,None])
 B=V[:,:-1]
 N=norm(np.cross(np.roll(B,-1,axis=1)-np.roll(B,1,axis=1),np.gradient(B,axis=0)))
 N=np.concatenate((N,N[:,:1]),1)
 if roots:
  basal=norm(V-np.array([axis(max(0,p[2]/H)) for p in P])[:,None,:])
  N=norm(mix(N,basal,.49*np.exp(-8*t[:,:,None])))
 if main:
  radial=norm(V-np.array([axis(max(0,p[2]/H)) for p in P])[:,None,:])
  N=norm(mix(N,radial,(.75*np.exp(-((d[:,None,None]/max(.04,W[0]*1.44))**2)))))
 C=bark*(.96+wave[:,:,None]*1.19+N[:,:,2:]*.115)
 if aged or roots:
  patch=np.clip(.54+.42*np.sin(V[:,:,0]*4.2+V[:,:,1]*2.6+V[:,:,2]*1.9)+.22*np.cos(6*a+14*t),0,1)
  C=mix(C,rgb(0x63723a),patch[:,:,None]*np.maximum(N[:,:,2:],0)**1.7*(.79 if roots else .59))
 C*=np.clip(.68+1.17*V[:,:,2:],.41,1)
 uv=np.stack([np.broadcast_to(a/tau,(K,m+1)),np.broadcast_to(d[:,None]/max(.74,3.92*W[0]),(K,m+1))],-1)
 emit(name,V,quilt(K,m+1),C.reshape(-1,3),N,uv)
# Healed branch scars. The dark centre is set into a raised irregular lip.
def scar(a,t,sz):
 radial=vec(a);ac=vec(a+pi/2)
 m=22 if not lod else 10
 angles=np.arange(m)*tau/m
 points=[];colors=[];ns=[]
 for frac,rise,col in [(1.17,-.081,.68),(1.,.128,1.07),(.84,.181,1.34),(.7,.137,.72),(.56,.092,.5),(.37,.108,.73),(.029,.066,.45)]:
  z=t*H+sz*frac*1.36*np.sin(angles)
  delta=a+sz*frac*(np.cos(angles)+.16*np.sin(angles)) / rad(t)
  for zz,aa in zip(z,delta):
   dist=shape(np.array([aa]),zz)[0][0]*rad(zz/H)
   points.append(axis(zz/H)+vec(aa)*(dist+sz*(rise+.027*sin(zz*12+3*aa))))
   colors.append(bark*col)
   ns.append(unit(radial+Z*((zz-t*H)/sz)*.38+ac*(aa-a)))
 emit('Trunk',points,rings(7,m),colors,ns)
if lod<2 and var:
 for a,t,w in [(-2.18,.239,.276),(-.37,.172,.24),(1.24,.275,.328)]:
  if var==4 and a<-.4:continue
  scar(a,t,w*r)
def root_fan():
 for i,(a,reach,h,curl) in enumerate(fins):
  seed(34512+i*31+var)
  strength=1 if aged else .75 if var else .32
  span=r*(1.64+reach*strength*R(2.42,3.64))
  D=vec(a);V=vec(a+pi/2)
  def line(u,z):
   return D*(span*u)+V*r*(curl*1.43*sin(5*u)+.124*sin(9*u+i*.88)*u)+Z*z*r
  pts=[line(u,z) for u,z in [(.13,1.21),(.38,.614),(.53,.362),(.66,.235),(.8,.122),(.9,.015),(1,-.093),(1.12,-.209)]]
  if var==4 and sin(a)<-.52:
   pts=[p*np.array([1,1,.58]) for p in pts]
  if lod==2:
   wood([pts[k] for k in [0,2,4,6,7]],r*np.array([.608,.39,.207,.062,.018]),'Roots',10)
   continue
  wood(pts,r*np.array([.599,.486,.377,.291,.198,.109,.064,.018]),'Roots',11)
  if not lod and i%3!=0 and not (var==4 and sin(a)<-.52):
   side=1 if i%2 else -1
   q=pts[3];d=vec(a+side*R(.47,.96))
   wood([q,q+d*r*.51-Z*r*.156,q+d*r*.92+V*r*.077-Z*r*.23,q+d*r*1.44-Z*r*.356],np.array([.188,.139,.075,.017])*r,'Roots',7)
root_fan()

# Branch whorls with broad horizontal tiers on a young tree, broken crowns in old age.
tiers=[
 [(.365,2,1.09),(.54,3,1.25),(.745,3,1.11),(.91,2,.64)],
 [(.372,3,4.16),(.518,5,5.24),(.681,4,4.51),(.811,4,3.87),(.945,3,2.56)],
 [(.34,3,4.48),(.49,4,5.11),(.652,5,4.71),(.79,4,3.96),(.93,3,2.81)],
 [(.26,3,6.78),(.395,4,6.92),(.589,4,6.05),(.729,4,5.51),(.878,3,4.28),(.956,2,2.71)],
 [(.305,3,5.08),(.457,3,5.32),(.56,3,5.07),(.77,3,4.53),(.923,2,2.9)]
][var]
tips=[]
# Save real branch endpoints as the attachment points of leaves and flower stalks.
def terminal(p,d,scale,key):
 tips.append((p,unit(d),scale,key))
def limb(t,a,L,key,rank):
 seed(key)
 d=vec(a);v=vec(a+pi*.5);o=axis(t)
 up=[.24,.166,.19,.236,.346][var]+R(-.14,.18)+.28*t*t
 sway=R(-.28,.28)
 if aged:sway+=.22*sin(key)
 if var==4:up+=.24*cos(3*a);sway*=1.23
 R0=min(rad(t)*.91,r*R(.335,.494)) if aged else r*R(.315,.426)*(1.24-t*.55)
 flip=pick([-1,1])
 P=[o]
 for u in [.14,.25,.42,.585,.72,.856,1]:
  drift=sway*(u**1.43)+flip*(.051 if aged else .023)*sin(9*u)
  h=up*u+.049*sin(u*6.4)+.155*u**3
  if aged:h+=.053*sin(u*9+key)*sin(pi*u)
  P.append(o+L*(d*u+v*(drift+R(-.009,.011))+Z*(h+R(-.012,.014))))
 W=R0*np.array([1.61,1.13,.96,.79,.632,.491,.307,.144])
 wood(P,W,n=12 if aged else 10,main=True)
 nodes=[3,4,5,6,7] if var else [3,5,7]
 if var==2:nodes=[3,5,6,7] if key%4 else [4,5,7]
 if var==4:nodes=[3,5,6,7]
 if var==4 and rank in (0,1) and key%4==1:nodes=[3,5,7]
 for j,slot in enumerate(nodes):
  seed(key*101+j)
  side=flip*(-1)**j
  q=P[slot]
  angle=a+side*R(.46,1.28)*(1 if slot<7 else .45)
  front=vec(angle);lat=vec(angle+pi/2)
  size=L*R(.24,.421)*(1.12-.26*slot/7)
  if aged:size*=1.11
  lift=R(.34,1.07)+(t-.54)*.49
  w=min(W[slot]*.86,R0*R(.22,.42))
  twist=R(-.16,.155)
  Q=[q,q+size*(front*.29+lat*twist*.34+Z*(lift*.24+.024)),q+size*(front*.61+lat*twist+Z*lift*.43),q+size*(front*.84+lat*(twist+.04*side)+Z*lift*.695),q+size*(front+lat*twist*.76+Z*lift)]
  if lod<2:wood(Q,np.array([1.51,1.085,.71,.421,.21])*w,n=6)
  else:rod('Boughs',[q,Q[2],Q[3],Q[-1]],[w,w*.69,w*.43,w*.2],bark,3)
  # Each terminal cluster follows one lateral branch. Clear occasional windows through the crown.
  total=3 if var else 2
  if (var==4 and (key+j)%3!=0) or (var==2 and (key+j)%2):total=2
  if var==1 and slot in [3,4] and key%3==2:total=2
  for k in range(total):
   seed(key*10000+j*81+k*303)
   direction=angle+[-1.21,1.03,.09][k]*side+R(-.41,.41)
   b=Q[[2,3,4][k] if total==3 else [2,4][k]]
   reach=S*R(.41,.894)*(.78 if var==0 else 1)
   guide=vec(direction)
   toward=unit(guide+Z*R(.25,1.65))
   end=b+toward*reach+Z*.12*S
   fork=b+.49*reach*toward+vec(direction+1.57)*R(-.075,.075)*S
   wr=max(.014*S,min(w*.54,.033*S))
   if lod==2:
    sideaxis=unit(np.cross(toward,Z))
    V=[p+sideaxis*n0*width for p,width in [(b,wr*1.23),(fork,wr*.86),(end,.011*S)] for n0 in [-1,1]]
    emit('Twigs',V,quilt(3,2),bark*.94)
   elif lod==0:
    curve=CubicSpline([0,.5,1],[b,fork,end],bc_type='natural')
    rod('Twigs',curve(np.linspace(0,1,5)),[wr*1.26,wr*.94,wr*.79,wr*.67,.012*S],bark*.92,4)
   else:rod('Twigs',[b,fork,end],[wr*1.21,wr*.72,.013*S],bark*.92,3)
   terminal(end,toward,S,key*1000+j*7+k)
   if var in (1,3,4) and k!=1 and R(0,1)<(.26 if var!=3 else .39):
    s=unit(toward*.32+vec(direction+side*1.21)+Z*R(.42,.88))
    secondary=fork+s*reach*.64
    rod('Twigs',[fork,secondary],[.016*S,.009*S],bark,3)
    terminal(secondary,s,S*.81,key*1000+j*7+k+100)
for m,(z,qty,l) in enumerate(tiers):
 for j in range(qty):
  key=3089+var*781+m*97+j*5
  seed(key*8)
  a=.27+var*.571+m*2.395+j*tau/qty+R(-.31,.32)
  if var==4 and m==0:a=[.13,2.99,1.75][j]
  if var==3 and m==0:a=[.18,2.93,1.44][j]
  if var==2 and m==0:a=[-.19,3.24,1.56][j]
  if var==3 and m==4 and j==0:a=.19
  limb(z+R(-.037,.037),a,l*R(.83,1.14),key,m)
for j in range(7):
 seed(1817+j*5)
 b=axis(1)
 u=vec(j*2.4)+Z*R(.6,1.62)
 p=b+u*S*R(.47,1.07)
 rod('Twigs',[b,p],[.049*S,.011*S],bark,4)
 terminal(p,u,S,88011+j)

# Compound leaves originate at a common stalk. Young flushes catch light near tips.
# The hub and five blades share the exact terminal of the curved petiole.
# Poses are normalized to the branch scale so all three LODs use the same crown.
posepath=pathlib.Path('poses.json')
poses=json.loads(posepath.read_text()).get(stem,{}) if posepath.exists() else {}
stats=dict(compound=0,flowers=0,buds=0,fallen=0)
# Sparse length and pitch adjustments for the simplified middle blades.
fitfile=pathlib.Path('lod1.json')
fits=json.loads(fitfile.read_text()).get(stem,{}) if lod==1 and fitfile.is_file() else {}
def game_leaf(o,q,mid,scale,data,pose,shade,key):
 # The same terminal, petiole and whorl centres as the close mesh.
 a,L,width,slope,curl,twist,tint,curve=np.asarray(data).T
 a=a+pose[3];L=L*pose[4];slope=slope+pose[5]
 width=width*(.91 if var==4 else .958)
 w=unit(np.cross(q-o,Z))*.0095*scale
 if lod==1:
  # Ribbon with two edges. Both midpoints are exact attachment points.
  emit('Petioles',[o-w,o+w,q-w*.7,q+w*.7],[(0,2,1),(1,2,3)],
       [bark*.84,bark*.8,shade*.91,shade])
  for blade in range(5):
   adjust=fits.get(str((stats['compound']-1)*5+blade))
   if adjust:
    factor,angle=adjust
    L[blade]*=factor
    slope[blade]+=angle
  t=np.array([0.,0.,.52,.52,1.,1.])[None,:]
  side=np.array([-1.,1.]*3)[None,:]
  x=side*np.array([.27,.27,1.31,1.31,.48,.48])[None,:]
  u=np.cos(a)[:,None];v=np.sin(a)[:,None]
  bow=np.sin(t*pi)
  lateral=width[:,None]*x+.49*curve[:,None]*bow
  z=slope[:,None]*t-curl[:,None]*t*t+twist[:,None]*width[:,None]*x-.014*bow
  V=q+L[:,None,None]*np.stack((t*u-lateral*v,t*v+lateral*u,z),2)
  roll=twist[:,None]-.27*side*bow
  pitch=slope[:,None]-2*curl[:,None]*t
  N=norm(np.stack((-pitch*u+roll*v,-pitch*v-roll*u,1.19+0*pitch),2))
  c=(.787+.259*np.sin(t*2.21)-.034*side)[...,None]*tint[:,None,None]*shade
  # Separate UV islands for intact blades and occasional weathered tips.
  worn=((key+np.arange(5)*7)%15==1).astype(float)
  uv=np.stack(np.broadcast_arrays(.125+.088*x+.25*worn[:,None],.031+.938*t),axis=2)
  f=quilt(3,2)[:,::-1][None,:,:]+6*np.arange(5)[:,None,None]
  emit('Leaves',V,f,c.reshape(-1,3),N,uv)
 else:
  # Each twig carries several non-coplanar fans. Keep all whorl centres,
  # varying orientation, colour, droop and the shape of five leaflets.
  emit('Petioles',[o-w,o+w,q],[(0,1,2)],shade*.846)
  A=vec(a[2]);B=vec(a[2]+pi*.5)
  reach=np.mean(L/np.array([.704,.922,1.012,.922,.704]))
  if var==4:reach*=.957
  roll=(slope[3]-slope[1])*.49+.12*sin(key*2.4)
  tilt=.62*(slope[2]-.36)+.16*cos(key*.64)
  slot=key%4
  V=[];N=[];C=[];UV=[]
  # Diagonal through the petiole carries a shallow fold.
  for i,j in [(-1,-1),(-1,1),(1,-1),(1,1)]:
   bend=.135*abs(i+j)
   V.append(q+reach*(A*i+B*j+Z*(tilt*i+roll*j-bend)))
   N.append(unit(1.2*Z+A*(.37*i-tilt)+B*(.37*j-roll)))
   C.append(shade*(.96+.061*i+.037*j))
   UV.append([.125+.25*(slot%2)+i*.121,.25+.5*(slot//2)+j*.242])
  emit('Leaves',V,[(0,2,1),(1,2,3)],C,N,UV)

def spray(o,d,scale,key):
 seed(key)
 count=pick([5,6,7,8]) if var else pick([3,4,5])
 base=rgb(pick([0x508239,0x62883d,0x39754a,0x64873f,0x416f3d,0x4c7b41]))
 if var==3:base*=np.array([.95,.99,1.04])
 if var==4:base*=np.array([1.16,.97,.86])
 if var==0:base=mix(base,rgb(0x83a84b),.28)
 for j in range(count):
  seed(key*53+j)
  tag=str(key)+'-'+str(j)
  phase=key*.7+j*2.4
  v=vec(phase)
  p=o+scale*(d*R(.068,.245)+v*R(.17,.42)+Z*R(-.14,.32))
  radius=R(.36,.54)*scale*(1.03 if not var else 1.12)
  shade=base*R(.87,1.12)
  if p[2]>H*.93:shade=mix(shade,rgb(0xaec059),.17)
  if (key*11+j)%22==0:shade=mix(shade,rgb(0xc49343),.44)
  slant=R(-.29,.46)+.34*d[2]
  data=[]
  for i in range(5):
   angle=phase+(i-2)*1.074+R(-.065,.065)
   l=radius*(.704+.308*sin(pi*i/4))*R(.9,1.08)
   data.append([angle,l,R(.161,.214),slant+R(-.19,.151),R(.272,.59),R(-.275,.275),R(.92,1.08),R(-.09,.09)])
  pose=poses.get(tag,[0,0,0,0,1,0])
  if not pose:continue
  stats['compound']+=1
  q=p+np.array(pose[:3])*scale
  mid=mix(o,q,.52)+Z*.041*scale
  if lod:
   game_leaf(o,q,mid,scale,data,pose,shade,key*53+j)
   continue
  rod('Twigs',[o,mid,q],[scale*.0095,scale*.006,scale*.0082],np.repeat([bark*.83,shade*.84,rgb(0x9e9e4a)],3,0),3)
  V,F,C,T=leaf_mesh(q,data,pose,lod,shade)
  emit('Leaves',V,F,C,UV=T)

def leaf_mesh(q,data,pose,level,shade):
 # Narrow bases and non-overlapping angular sectors keep five leaflets distinct.
 arr=np.asarray(data)
 ang,L,width,slant,curl,twist,tint,curve=arr.T
 ang=ang+pose[3]
 L=L*pose[4]
 if level==0:
  ts=[.071,.211,.393,.583,.748,.902];ks=[-1.,0.,1.]
 elif level==1:ts=[.24,.63];ks=[-1.,1.]
 else:ts=[.49];ks=[-1.,1.]
 n=len(ks)
 t=np.array([0]+[x for x in ts for _ in ks]+[1])[None,:]
 k=np.array([0]+ks*len(ts)+[0])[None,:]
 wave=np.sin(np.pi*t).clip(0,1)
 broad=np.minimum(width[:,None]*wave**.872*(.92+.22*t),.349*t)
 broad*=1+.049*np.sin(14*t+ang[:,None])+.04*k*np.cos(17*t+ang[:,None])
 bite=(np.cos(ang[:,None]*39)>.86)*(k<0)*np.exp(-((t-.583)/.057)**2)
 broad*=1-.215*bite
 lateral=broad*k+curve[:,None]*wave*.49
 z=(slant+pose[5])[:,None]*t-curl[:,None]*t*t+twist[:,None]*broad*k-.026*wave*np.abs(k)+.011*wave
 u=np.cos(ang)[:,None];w=np.sin(ang)[:,None]
 coords=q+L[:,None,None]*np.stack([t*u-lateral*w,t*w+lateral*u,z],2)
 stride=coords.shape[1]
 F=[(0,1+a,2+a) for a in range(n-1)]
 for section in range(len(ts)-1):
  for x in range(n-1):
   a=1+section*n+x;b=a+n
   F.extend([(a,b,b+1),(a,b+1,a+1)])
 for a in range(stride-1-n,stride-2):F.append((a,stride-1,a+1))
 faces=(np.array(F)[None,:,:]+np.arange(5)[:,None,None]*stride).reshape(-1,3)
 color=(.739+.29*np.sin(t*2.21)+.048*(1-np.abs(k))-.032*k)[...,None]*tint[:,None,None]*shade
 uv=np.tile(np.stack([.5+.485*k,.015+.97*t],2).reshape(-1,2),(5,1))
 return coords.reshape(-1,3),faces,color.reshape(-1,3),uv

# Place each bloom with an exclusion volume around the corolla. Keep its
# pedicel rooted on the original branch tip. All dimensions below in metres.
from scipy.spatial import cKDTree
from itertools import product
floral=var in (2,4)
if floral and pathlib.Path('blossoms.json').exists():
 placements=json.loads(pathlib.Path('blossoms.json').read_text())[stem]
else:placements={}
if floral and not placements:
 woodPoints=cKDTree(np.vstack([a[0] for k in ['Trunk','Boughs','Twigs'] for a in groups[k]]))
 spheres=defaultdict(list)
 stems=defaultdict(list)
 offsets=list(product(range(-1,2),repeat=3))
def slot(o,d,size,key,i,isbud):
 if placements:
  p,d,l=placements[str(key)+'-'+str(i)]
  return np.array(p),np.array(d),l
 seed(12019+key*53+i)
 angle=key*.161+i*2.4
 span=size*R(.162,.222)
 for attempt in range(481):
  a=angle+(R(-pi,pi) if attempt else 0)
  reach=(.236+.026*i) if not attempt else R(.182,.492)+min(.56,attempt*.003)
  u=vec(a)
  orient=unit(u*R(.46,1.09)+Z*R(.34,1.09)+d*.34)
  l=span*max(.63,1-attempt*.008)
  p=o+size*(u*reach+Z*R(.033,.289)+d*.117)
  c=p+orient*l*(.49 if isbud else .334)
  radius=l*(.724 if isbud else 1.195)
  if woodPoints.query(c)[0]<radius+.055:continue
  key0=tuple(np.floor(c).astype(int))
  nearby=[(key0[0]+x,key0[1]+y,key0[2]+z) for x,y,z in offsets]
  if any(np.dot(c-b,c-b)<(radius+r)**2 for k in nearby for b,r in spheres.get(k,())):continue
  if any(np.dot(c-b,c-b)<(radius+.044)**2 for k in nearby for b in stems.get(k,())):continue
  line=np.linspace(o,p,16)
  if any(((line-b)**2).sum(1).min()<(r+.018)**2 for k in nearby for b,r in spheres.get(k,())):continue
  spheres[key0].append((c,radius))
  for b in line:stems[tuple(np.floor(b).astype(int))].append(b)
  return p,orient,l
 raise ValueError((key,i))
def frame(axis):
 a=unit(np.cross(axis,X if abs(axis[0])<.81 else Y))
 return a,np.cross(axis,a)
def cup(name,o,d,radii,heights,colors,n,flute=0):
 a,b=frame(d)
 q=np.arange(n)*tau/n
 radial=np.outer(np.cos(q),a)+np.outer(np.sin(q),b)
 lobes=(.5+.5*np.cos(q*5))[:,None]
 radial*=1+flute*lobes
 C=np.array([rgb(c) for c in colors])[:,None,:]*(.72+.329*lobes if name=="Buds" else .89+.128*lobes)
 V=o+np.outer(heights,d)[:,None,:]+np.asarray(radii)[:,None,None]*radial
 V[-1]+=flute*lobes*d*max(radii)*1.42
 emit(name,V,rings(len(radii),n),C.reshape(-1,3))
def bud(p,d,l):
 if lod:
  cup('Buds',p,d,l*np.array([.067,.346,.27,.024]),l*np.array([-.082,.41,.845,1.128]),[0x4c5821,0x933717,0xe54b1d,0xc53616],5 if lod==1 else 3)
  return
 n=15 if not lod else 6
 cup('Buds',p,d,l*np.array([.066,.228,.331,.354,.284,.169,.041,.007]),l*np.array([-.051,.091,.354,.594,.823,.998,1.122,1.147]),[0x45431a,0x515426,0x932d16,0xb82c1b,0xd43f1b,0xee6831,0xc63718,0x871a0e],n,.143)
 if not lod:
  cup('Buds',p,d,l*np.array([.066,.235,.34,.347]),l*np.array([-.099,.019,.215,.371]),[0x514323,0x696334,0x6a793a,0x8d7d36],15,.147)
def petal(o,d,u,v,l,elevation,color,stage,fallen=False):
 # Width follows the rounded distal edge. A rolled lip links the front to the underside.
 if not lod and not fallen:
  ts=[.034,.196,.399,.637,.808,.935,1.];ks=[-1.,-.52,0,.52,1.]
 elif fallen:ts=[.042,.54,.884,1.];ks=[-1.,0,1.]
 elif lod==1:ts=[.038,.557,1.];ks=[-1.,1.]
 else:ts=[.048,.704,.975];ks=[-1.,1.]
 n=len(ks);m=len(ts);t=np.array(ts)[:,None];k=np.array(ks)[None,:]
 width=(.026+.383*np.sin(t*pi*.816)**1.43)*(.695+.377*t)
 width[-1]=.101
 if lod==1 and not fallen:width=np.array([.071,.411,.359])[:,None]
 roll=R(.116,.206)
 shift=R(-.038,.038)
 wide=width*k*(1+shift*k)
 lean=R(-.059,.059)
 arc=roll*np.sin(t*pi)+.105*k*k*t+.021*np.cos(2*pi*k)*t-.099*t**7+wide*lean
 if lod==1 and not fallen:arc-=.075*t
 if stage==2:arc-=.127*t**3
 if fallen:arc=arc*.39+.027
 radial=.136+.864*t-(.002 if lod and not fallen else .071)*(k*k)*t**3
 wide=np.clip(wide,-.598*radial,.598*radial)
 height=elevation*t+arc
 V=o+l*(radial[:,:,None]*u+(wide+shift*t**1.8)[:,:,None]*v+height[:,:,None]*d)
 # The normal of the inner face points towards the flower axis.
 F=quilt(m,n)[:,::-1]
 tone=.647+.428*np.sin(t*1.97)+.046*k*k+.058*np.cos(k*pi*2)
 C=color*tone[:,:,None]+np.array([2,24,9])*t[:,:,None]**3
 C[0]*=[.68,.47,.44]
 if stage==2:C[-1]*=[.79,.66,.56]
 uv=np.stack(np.broadcast_arrays(.5+k*.486,t),axis=2)
 if lod==1 and not fallen:
  uv=np.stack(np.broadcast_arrays(.75+k*width*.55,.035+.93*(t-.038)/.962),axis=2)
 if not lod and not fallen:
  # Curled edge, with a continuous closed sidewall on all four sides.
  side=np.r_[np.arange(n),np.arange(2*n-1,n*m,n),np.arange(n*m-2,n*m-n-1,-1),np.arange((m-2)*n,0,-n)]
  size=m*n
  V=np.stack([V,V-l*(d*.039-u*.009)*(1.0+.22*np.cos(3*k))[:,:,None]])
  C=np.stack([C,C*np.array([.79,.713,.76])])
  uv=np.stack([uv,uv])
  x=side;y=np.roll(side,-1)
  F=np.vstack([F,F[:,::-1]+size,np.stack([x,y,x+size],1),np.stack([x+size,y,y+size],1)])
 emit('Litter' if fallen else 'Petals',V,F,C.reshape(-1,3),UV=uv)
def stamens(p,d,l,stage):
 a,b=frame(d)
 if lod==2:return
 # Each filament has a curved, tapering stem and an amber pollen sac.
 V=[];C=[];F=[]
 for j in range(20 if not lod else 8):
  inner=j>=15
  theta=(j%15)*tau/15+.085*sin(j*1.47) if not inner else j*tau/5+.22
  if lod:theta=j*tau/8+.07*sin(j*3)
  e=cos(theta)*a+sin(theta)*b;w=np.cross(d,e)
  h=R(.581,.723) if not inner else R(.688,.797)
  if stage==2:h*=.824
  reach=(.159 if inner else .288)*R(.79,1.098)
  if stage==0:reach*=.746
  end=p+l*(d*h+e*reach)
  start=p+l*(d*.092+e*(.036 if inner else .094))
  mid=mix(start,end,.56)-e*.049*l
  off=len(V)
  if not lod:
   V.extend([start-w*.022*l,start+w*.022*l,mid-w*.017*l,mid+w*.017*l,end-w*.012*l,end+w*.012*l])
   C.extend([rgb(c) for c in [0x902317,0xa73319,0xe06725,0xf89a40,0xeeb357,0xe89737]])
   F.extend([(off+i,off+i+1,off+i+2) for i in (0,2)]+[(off+i+1,off+i+3,off+i+2) for i in (0,2)])
   off=len(V)
   V.extend([end+l*x for x in (w*.048,e*.031,-w*.048,-e*.031,d*.039,-d*.031)])
   C.extend([rgb(c) for c in (0xef9a27,0xf2b039,0xe2821e,0xf8a932,0xf2c269,0xbf4e14)])
   for k in range(4):
    F.extend([(off+k,off+(k+1)%4,off+4),(off+(k+1)%4,off+k,off+5)])
  else:
   V.extend([start,end-w*.048*l,end+w*.048*l,end+d*.064*l])
   C.extend([rgb(c) for c in [0xb93412,0xfd9629,0xffbf43,0xffdc69]])
   F.extend([(off,off+1,off+2),(off+1,off+3,off+2)])
 emit('Stamens',V,F,C)
 if not lod:
  cup('Stamens',p,d,l*np.array([.034,.016,.043,.004]),l*np.array([.033,.707,.773,.806]),[0x8c1912,0xd03316,0xfa8928,0xd33811],5)
def bloom(p,d,l,key,fallen=False):
 seed(key);a,b=frame(d)
 stage=2 if fallen else pick([0,1,1,1,1,1,2])
 opening=[.895,.407,.242][stage]+R(-.109,.084)
 rot=R(0,tau)
 color=rgb(pick([0xc32518,0xd42a16,0xda2f16,0xc62917,0xe53916,0xb6211a]))
 if var==4:color*=np.array([.97,.88,1.14])
 if stage==2:color*=np.array([.82,.84,.79])
 if fallen:color*=R(.68,1.084)
 if lod==2 and not fallen:
  # Five tapered sectors cup around a gently raised centre.
  V=[p];C=[rgb(0x961617)];T=[[.75,.5]]
  for j in range(5):
   theta=rot+tau*j/5
   edge=a*cos(theta)+b*sin(theta)
   V.append(p+l*(edge*1.034+d*(opening+.016+R(-.054,.051))))
   C.append(color*R(1.044,1.144)+np.array([1,16,6]))
   T.append([.75+.223*cos(tau*j/5),.5+.446*sin(tau*j/5)])
  emit('Petals',V,[(0,j+1,(j+1)%5+1) for j in range(5)],C,UV=T)
  top=p+d*l*.49
  emit('Flowers',[p-d*l*.19,top+a*l*.155,top+b*l*.155,top-(a+b)*l*.131,top+d*l*.047],
       [(0,1,2),(0,2,3),(0,3,1),(1,4,2),(2,4,3),(3,4,1)],list(map(rgb,[0x9c2411,0xfb831c,0xf8b624,0xe36c15,0xffe881])))
  return
 for j in range(5):
  theta=rot+tau*j/5+R(-.026,.026)
  e=a*cos(theta)+b*sin(theta)
  petal(p,d,e,np.cross(d,e),l*R(.918,1.026),opening+R(-.063,.066) if not fallen else .021,color*R(.956,1.039),stage,fallen)
 if fallen:return
 if lod==1:
  cup('Flowers',p,d,l*np.array([.062,.263,.175,.034]),l*np.array([-.212,.042,.18,.236]),[0x4d4c27,0x782811,0xab330e,0xcb640f],4)
  stamens(p,d,l,stage)
  return
 cup('Flowers',p,d,l*np.array([.064,.201,.287,.291,.232]),l*np.array([-.247,-.141,.002,.078,.102]),[0x435429,0x625224,0x783018,0x8c2713,0xa82a14],15 if not lod else 5,.134)
 cup('Flowers',p,d,l*np.array([.196,.178,.125,.015]),l*np.array([.034,.114,.215,.22]),[0x721212,0x911a0e,0xbe3614,0xf17c24],8 if not lod else 4)
 stamens(p,d,l,stage)
def flower_cluster(o,d,size,key):
 seed(key)
 count=pick([1,2,2,3,3,4,5,5]) if var==2 else pick([1,2,2,3,4])
 for i in range(count):
  closed=i==count-1 and count>1 and key%3==0
  p,show,span=slot(o,d,size,key,i,closed)
  seed(781*key+i)
  if lod==2:
   w=unit(np.cross(p-o,Z))*.018*size
   base=p-show*span*(.047 if closed else .115)
   emit('Twigs',[o-w,o+w,base-.58*w,base+.58*w],[(0,2,1),(1,2,3)],rgb(0x765035))
  else:rod('Twigs',[o,p-show*span*(.048 if closed else .152)],[.018*size,.013*size],rgb(0x765035),3)
  if closed:
   stats['buds']+=1;bud(p,show,span)
  else:
   stats['flowers']+=1
   bloom(p,show,span,key*47+i)
def litter(p,i):
 stats['fallen']+=1
 if i%3==0:bloom(p,Z,R(.092,.136),i+123,True)
 else:
  for j in range(2+i%3):
   u=vec(R(0,tau))
   petal(p+u*R(0,.181),Z,u,np.cross(Z,u),R(.078,.143),.052,rgb(pick([0x913225,0xc03418,0xcf3917,0x962416])),2,True)
for o,d,scale,key in tips:
 seed(key)
 if var==2:flower_cluster(o,d,scale,key)
 elif var==4:
  if R(0,1)<.56:flower_cluster(o,d,scale,key)
  elif key%5 in (0,1):spray(o,d,scale*.872,key)
 else:spray(o,d,scale,key)

if lod<2:
 for j in range(48 if aged else 26):
  seed(901+var+j*95)
  a=R(0,tau);d=vec(a)
  origin=d*r*R(2.27,4.86)-Z*.008
  for i in range(7 if not lod else 4):
   u=vec(R(0,tau));v=np.cross(Z,u);h=R(.107,.353)*S
   foot=origin+u*R(.012,.128)*S
   w=h*R(.036,.099)
   mid=foot+h*(u*.233+Z*.63)
   tip=foot+h*(u*R(.41,.952)+Z*R(.47,1.14))
   V=[foot-v*w*.53,foot+v*w*.53,mid-v*w,mid+v*w,tip]
   tone=rgb(pick([0x6a802f,0x495a23,0x597034,0x9b8d3e,0x748139]))
   emit('Grass',V,[(0,1,3),(3,2,0),(2,3,4)],[tone*.35,tone*.35,tone*.78,tone,tone*1.34])
 if var in [2,4]:
  for i in range((43 if var==2 else 22) if not lod else 12):
   seed(i+194)
   p=vec(R(0,tau))*r*R(2.48,5.46)+Z*.002
   litter(p,i)

g=dict(asset=dict(version='2.0',generator='Lac Viet / Gao Viet V4'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
g['extras']=dict(stats,lod=lod)
if lod:g['asset']['generator']='Lac Viet / Gao Viet V5'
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
def bark_tile():
 from scipy.ndimage import map_coordinates
 import zlib
 n=[512,256,128][lod]
 v,u=np.mgrid[:n,:n]/n
 rg=np.random.default_rng(7731+var)
 def noise(x,y,uv=u):
  return map_coordinates(rg.normal(size=(y,x)),[v*y,uv*x],order=3,mode='grid-wrap')
 drift=u+.021*noise(4,3)+.009*noise(9,7)+.002*noise(29,15)
 cracks=abs(noise(31,5,drift)+.22*noise(52,11,drift))
 height=np.clip(cracks*2.05,0,1)
 pore=noise(143,26,drift)+.38*noise(66,8,drift)
 lichen=np.clip(noise(7,6)+.56*noise(28,25)+.22*pore-1.19,0,1)
 light=.79+.18*height+.06*noise(16,6,drift)+.039*pore+.03*noise(256,201)+.19*(np.roll(height,2,1)-np.roll(height,-2,1))
 light-=.24*np.exp(-cracks*8)
 if var==0:light=.61+.39*light
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
def leaf_detail_tile():
 import zlib
 n=512
 v,w=np.mgrid[:n,:n]/(n-1)
 t=(v-.015)/.97
 k=(w-.5)/.485
 drift=.015*np.sin(10*t)+.008*np.sin(27*t)
 x=np.abs(k-drift)
 rng_local=np.random.default_rng(7917)
 grain=gaussian_filter(rng_local.standard_normal((n,n)),.6)
 slow=np.sin(t*24.1+k*5.2)*np.cos(t*16.4-k*8.6)
 img=.923+.020*slow+.011*grain-.024*x*x
 # Distinct fine midrib, with a slim darker side and tapered end.
 mid=np.clip((1.02-t)*.065+.006,.008,.071)
 fade=np.clip((1.04-t)*4.0,0,1)*np.clip(t*26,0,1)
 img+=.142*fade*np.exp(-(x/mid)**2)
 img-=.145*fade*np.exp(-((x-mid*1.34)/(.014+mid*.13))**2)
 # Gently arched, spaced flank veins and a faint branch leaving each larger vein.
 for side in (-1,1):
  q=np.clip(side*(k-drift),0,1)
  for j in range(1,12):
   v0=.036+j*.076+(0.011 if side>0 else 0.)
   vv=v0+(1-v0)*(.318*q+.155*q*q)
   dist=t-vv
   strength=(1.-.58*q)*np.clip(q*17,0,1)*np.clip((1.0-q)*18,0,1)
   img+=.108*strength*np.exp(-(dist/.0035)**2)
   img-=.131*strength*np.exp(-((dist+.0042)/.0034)**2)
   secondary=vv+.017+.014*q-.017*q*q
   img+=.044*strength*np.exp(-((t-secondary)/.0023)**2)
 # Cellular texture stays subtle; never let it resemble mottled plastic.
 img=np.rint(np.clip(img,0,1)*255).astype('uint8')
 img=np.stack([img,np.minimum(img.astype(np.int16)+2,255).astype('u1'),img],-1)
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(bytes(1)+line.tobytes() for line in img)
 return bytes([137,80,78,71,13,10,26,10])+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
def game_atlas():
 # Left half holds Bombax leaflets or full compound leaves, right half silk petals.
 import zlib
 n=320 if lod==1 else 512
 v,u=(np.mgrid[:n,:2*n]+.5)/n
 lum=np.full_like(u,.9);alpha=np.zeros_like(u)
 def blade(x,y,worn,far=False):
  t=y.clip(0,1);x=x-.019*np.sin(2*pi*t)
  ax=abs(x)
  shape=np.minimum(1.04*np.sin(pi*t).clip(0,1)**.856*(.95+.15*t),1.87*t)+.021*(1-t)
  edge=shape-ax+.014*np.sin(t*23+3*x)*np.sin(t*pi)
  for px,py,r0 in [(-.976,.542,.187),(-.93,.51,.11),(.817,.747,.143)]:
   edge=np.where(worn,np.minimum(edge,np.hypot(x-px,(y-py)*4.95)-r0),edge)
  A=np.clip(.5+edge*46,0,1)*((y>=0)&(y<=1))
  rib=np.exp(-(x/(.027+.05*(1-t)))**2)
  L=.907+.033*np.tanh(x*17)+.128*rib-.061*np.exp(-((ax-.074)/.026)**2)
  if far:
   dist=(t-.121*ax-.041*ax**3+.05)%.1-.05
   L+=.109*np.exp(-(dist/.009)**2)*np.clip(edge*4,0,1)
  else:
   for j in range(1,12):
    path=.077*j+.012*np.sign(x)*(-1)**j+.124*ax+.043*ax**3+.008*np.sin(8*ax+j)*ax
    taper=np.clip(edge*5,0,1)*(1-.42*ax)
    L+=taper*(.13*np.exp(-((y-path)/.0055)**2)-.105*np.exp(-((y-path-.006)/.0042)**2))
    for k in (1,2,3):
     dx=ax-k*.192
     L+=.062*taper*np.exp(-((y-path-.046*np.sin(dx*5.3))/.0033)**2)*np.clip(dx*7,0,1)
   L+=.014*np.sin(66*t-ax*7)+.04*np.exp(-(edge/.036)**2)
  return A,L
 if lod==1:
  x=(u%.5-.25)/.176;y=(v-.031)/.938
  A,L=blade(x,y,u>.5)
  alpha=np.where(u<1,A,0);lum=np.where(u<1,L,lum)
  # Near-rounded distal edge, a small notch and fine radial fibres.
  x=(u-1.5)/.445;t=(v-.035)/.93
  width=.109+.779*np.sin(np.clip(t,0,1)*pi*.857)**1.32
  tip=.998-.237*abs(x)**2.7-.035*np.exp(-(x/.14)**2)
  mask=np.minimum(width-abs(x+.023*np.sin(6*t)),tip-t)
  alpha=np.where(u>=1,np.clip(.5+mask*96,0,1)*(t>0),alpha)
  lum=np.where(u>=1,.944+.034*np.sin(31*x/(.54+t)+np.sin(6*t))+.064*np.exp(-9*abs(x)),lum)
 else:
  for slot in range(4):
   sub=np.s_[(slot//2)*n//2:(slot//2+1)*n//2,(slot%2)*n//2:(slot%2+1)*n//2]
   X=(u[sub]-.25-(slot%2)*.5)/.242
   Y=(v[sub]-.25-(slot//2)*.5)/.242
   A=alpha[sub];L=lum[sub]
   for j in range(5):
    a=(j-2)*1.074+.042*sin(j*7+slot*1.77)
    span=(.72+.258*sin(pi*j/4))*(.986+.032*cos(slot*5+j*9))
    t=(X*cos(a)+Y*sin(a))/span
    x=((-X*sin(a)+Y*cos(a))/span-.026*np.sin(t*pi+slot)*np.sin(t*pi))/(.198+.012*sin(j+slot))
    aa,ll=blade(x,t,False,True)
    L[aa>0]=(ll*(.945+.074*np.sin(j*5+slot*7)+.078*t))[aa>0]
    A[:]=np.maximum(A,aa)
   A[X*X+Y*Y<.0026]=1.
  X=(u-1.5)/.446;Y=(v-.5)/.446
  angle=(np.arctan2(Y,X)+pi/5)%(tau/5)-pi/5
  radius=np.hypot(X,Y);x=radius*np.sin(angle);y=radius*np.cos(angle)
  shape=.069+.296*np.sin(np.clip(y,0,1)*pi*.856)**1.4
  mask=np.minimum(shape-abs(x),.959-y-1.53*x*x)
  alpha=np.where(u>=1,np.clip(.5+mask*80,0,1),alpha)
  lum=np.where(u>=1,.94+.032*np.sin(x*38)+.019*np.cos(angle*8),lum)
 lum=np.where(alpha==0,.9,lum)
 img=np.stack([lum*.995,lum,lum*.981,alpha],axis=2)
 img=np.round(img.clip(0,1)*255).astype('u1')
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(bytes(1)+line.tobytes() for line in img)
 return bytes([137,80,78,71,13,10,26,10])+chunk(b'IHDR',struct.pack('>IIBBBBB',2*n,n,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')

def embed():
 packed=bark_tile()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo cay gao')]
 g['textures']=[dict(source=0)]
 g['bufferViews'].append(dict(buffer=0,byteOffset=0,byteLength=len(packed)))
 data.extend(packed)
 if groups.get('Leaves') or lod:
  while len(data)%4:data.append(0)
  leaf_png=game_atlas() if lod else leaf_detail_tile()
  g['images'].append(dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Gan va be mat la chet gao'))
  g['textures'].append(dict(source=1))
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(leaf_png)))
  data.extend(leaf_png)

embed()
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
 if name in ('Flowers','Petals','Buds'):g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.64
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .93
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  if lod and name in ('Leaves','Petals'):
   g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.32)
   g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':1}
  elif name!='Petals':g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':1 if name=='Leaves' else 0}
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
