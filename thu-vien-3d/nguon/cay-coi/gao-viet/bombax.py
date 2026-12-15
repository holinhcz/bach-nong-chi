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
 if name in ('Trunk','Boughs','Roots','Leaves') and lod==0:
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
  wave+=.086*np.cos(a*3+6*t)
 if main:
  # Broaden the lower lip of the collar, then let it flow into the limb.
  ramp=np.exp(-(t/.17)**2)
  D[:,:,2]*=1+ramp*(.41-.29*D[:,:,2])
  wave+=.065*ramp*np.sin(5*a+t*3)
 V=P[:,None,:]+D*W[:,None,None]*(1+wave[:,:,None])
 B=V[:,:-1]
 N=norm(np.cross(np.roll(B,-1,axis=1)-np.roll(B,1,axis=1),np.gradient(B,axis=0)))
 N=np.concatenate((N,N[:,:1]),1)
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
 W=R0*np.array([1.7,1.09,.96,.79,.632,.491,.307,.144])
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
  if lod<2:wood(Q,np.array([1.56,1,.71,.421,.21])*w,n=6)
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
   if lod==2:rod('Twigs',[b,end],[wr*1.14,.009*S],bark*.91,3)
   elif lod==0:
    curve=CubicSpline([0,.5,1],[b,fork,end],bc_type='natural')
    rod('Twigs',curve(np.linspace(0,1,5)),[wr*1.26,wr*.94,wr*.79,wr*.67,.012*S],bark*.92,4)
   else:rod('Twigs',[b,fork,end],[wr*1.21,wr*.72,.013*S],bark*.92,3)
   terminal(end,toward,S,key*1000+j*7+k)
   if var in (1,3,4) and k!=1 and R(0,1)<(.26 if var!=3 else .39) and lod!=2:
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
def spray(o,d,scale,key):
 seed(key)
 count=pick([5,6,7,8]) if var else pick([3,4,5])
 base=rgb(pick([0x52782f,0x6b8c3b,0x437041,0x748c36,0x476b2e,0x557b32]))
 if var==3:base*=np.array([.93,1.,1.09])
 if var==4:base*=np.array([1.1,.86,.92])
 if var==0:base=mix(base,rgb(0x83a84b),.35)
 for j in range(count):
  seed(key*53+j)
  phase=key*.7+j*2.4
  if lod==1 and j in (1,5):continue
  if lod==2 and j not in ((0,2,4) if var else (0,2)):continue
  v=vec(phase);a=vec(phase+pi/2)
  p=o+scale*(d*R(.068,.245)+v*R(.12,.38)+Z*R(-.17,.33))
  radius=R(.337,.531)*scale*(1.04 if var==0 else 1.16)*[1,1.11,1.66][lod]
  shade=base*R(.87,1.11)
  if p[2]>H*.93:shade=mix(shade,rgb(0xb6c653),.19)
  if (key*11+j)%18==0:shade=mix(shade,rgb(0xc9a24d),.61)
  if lod==2:p=o
  elif not lod and j%3==0:rod('Twigs',[o,p],[.008*scale,.005*scale],rgb(0x738337),3)
  else:
   w=unit(np.cross(p-o,Z))*.011*scale
   emit('Twigs',[o-w,o+w,p],[(0,1,2)],rgb(0x758137))
  n=5 if lod!=2 else 4
  slant=R(-.28,.37)+.354*d[2]
  for i in range(n):
   angle=phase+((i/(n-1))-.5)*R(3.65,4.45)
   u=vec(angle);ac=vec(angle+pi/2)
   l=radius*(.71+.31*sin(pi*i/(n-1)))*R(.83,1.11)
   width=R(.173,.241)*l*[1,1.25,1.56][lod]
   tilt=slant+R(-.154,.114);bend=R(.294,.67)
   green=shade*R(.91,1.09)
   twist=R(-.16,.16)
   def point(t,k):return p+u*l*t+Z*l*(tilt*t-bend*t**2-.059*abs(k)+twist*k*t)+ac*width*(k+.27*sin(t*3))
   normal=unit(Z+u*(bend-tilt)-ac*twist*3)
   if not lod:
    # Same base, direction and apex as V2; smooth the lamina without moving the palm tips.
    # k is lateral position on the lamina, t runs from stalk to apex.
    nick=(key+j+i)%13==0
    phase2=(key*3+i*7+j)%17*.727
    def lamina(t,k):
     shell=max(0,sin(pi*t))**.81*(1.062-.145*t)
     ruffle=sin(t*18+phase2+2*k)*.029+sin(t*33-phase2)*.011
     bite=(.22*exp(-((t-.59)/.072)**2)) if nick and k<0 else 0.
     w=width*shell*(1.+ruffle*k-bite)
     fold=(.033-.015*t)*abs(k)**1.34*shell
     arch=.011*shell*cos(pi*k*.82)
     return point(t,0)+ac*(k*w)+Z*l*(arch-fold+twist*k*t*shell*.49)
    # 8 interior cross-sections, only 32 triangles per leaflet; the image carries the fine veins.
    nodes=[.07,.163,.275,.395,.53,.663,.773,.882]
    V=[p]+[lamina(t,k) for t in nodes for k in [-1.,0.,1.]]+[point(1,0)]
    uv=[(.5,.015)]+[(.5+.485*k,.015+.97*t) for t in nodes for k in [-1.,0.,1.]]+[(.5,.985)]
    F=[(0,1+a,2+a) for a in range(2)]
    for i0 in range(len(nodes)-1):
     for k0 in range(2):
      a=1+3*i0+k0;b=a+3
      F.extend([(a,b,b+1),(a,b+1,a+1)])
    last=len(V)-1
    for a in [last-3,last-2]:F.append((a,last,a+1))
    N=[]
    params=[(0.,0.)]+[(t,k) for t in nodes for k in [-1.,0.,1.]]+[(1.,0.)]
    C=[]
    for t,k in params:
     t0=max(.021,min(.979,t));delta=.006
     dt=lamina(t0+delta,k)-lamina(t0-delta,k)
     dk=lamina(t0,k+delta)-lamina(t0,k-delta)
     N.append(unit(np.cross(dt,dk)))
     C.append(green*(.87+.142*sin(t*pi*.81)+.024*k))
    emit('Leaves',V,F,C,N,UV=uv)
    continue
   elif lod<2:
    V=[p,point(.48,-1.13),point(1,0),point(.49,1)]
    C=np.array([.64,.92,1.08,1])[:,None]*green
    F=[(0,1,2),(2,3,0)]
    N=[normal]*4
   else:
    V=[p,point(.49,1.25),point(1,-.57)]
    C=np.array([.69,.91,1.09])[:,None]*green;F=[(0,2,1)]
    N=[normal]*3
   emit('Leaves',V,F,C,N)

def bloom(p,d,size,key,fallen=False):
 seed(key)
 name='Litter' if fallen else 'Flowers'
 axis=unit(d)
 a=unit(np.cross(axis,X if abs(axis[0])<.81 else Y));b=np.cross(axis,a)
 rot=R(0,tau)
 shade=rgb(pick([0xee381b,0xf44923,0xc31d11,0xd72617,0xd93416,0xf35125,0xbe1711]))
 if var==4:shade*=np.array([.92,.87,1.1])
 if fallen:shade*=R(.67,.98)
 opening=R(.235,.824) if not fallen else .14
 for j in range(5):
  angle=rot+tau*j/5+R(-.09,.09)
  u=a*cos(angle)+b*sin(angle);v=np.cross(axis,u)
  l=size*R(.85,1.095)
  up=opening+R(-.14,.12)
  def petal(t,w):
   return p+l*(u*t+v*(w+.1*t*t)+axis*(up*t+.196*sin(pi*t)+.437*w*w))
  if not lod and not fallen and (size>.168 or var==4):
   # Curled rim and central fold. Return the outer edge towards the underside.
   profile=[(0,0),(.32,-.21),(.56,-.362),(.81,-.356),(.968,-.21),(1.015,-.016),(.947,.21),(.772,.356),(.514,.364),(.267,.171)]
   V=[petal(t,w) for t,w in profile]+[petal(.58,0)-axis*l*.064]
   F=[(i,(i+1)%10,10) for i in range(10)]
   C=list(shade*np.array([.41,.66,.89,1.,1.12,1.154,1.129,1.025,.907,.72,.861])[:,None])
   N=[unit(axis-u*(up+.51*cos(pi*t))-v*w*.92) for t,w in profile]+[unit(axis-u*up)]
   for i in range(3,8):
    V.append(V[i]-axis*l*.056-u*l*.024)
    C[i]=C[i]+np.array([6,18,4])
    C.append(shade*.77)
    N.append(unit(u*.79+axis*.07+v*(i-5)*.38))
    if i>3:F.extend([(i-1,i+7,i+8),(i-1,i+8,i)])
  elif lod<2:
   V=[p,petal(.56,-.398),petal(.94,-.24),petal(.94,.22),petal(.56,.397)]
   F=[(0,1,4),(1,2,3),(3,4,1)]
   C=shade*np.array([.51,.89,1.14,1.14,1.])[:,None];N=[unit(axis-u*up)]*5
  else:
   V=[p,petal(.72,-.471),petal(.935,.32)]
   F=[(0,1,2)]
   C=shade*np.array([.59,1.,1.14])[:,None];N=[unit(axis-u*up)]*3
  emit(name,V,F,C,N)
 if lod<2 and not fallen:
  n=6 if not lod else 3
  rod('Flowers',[p-axis*size*.27,p-axis*size*.066,p+axis*size*.18,p+axis*size*.447],[size*.087,size*.301,size*.229,size*.126],np.repeat([rgb(0x566128),rgb(0x7a5323),rgb(0x92130c),rgb(0xf89321)],n,0),n)
  if not lod and (size>.168 or var==4):
   for j in range(7):
    u=a*cos(j*tau/7)+b*sin(j*tau/7);v=np.cross(axis,u)
    q=p+size*(axis*R(.539,.834)+u*R(.223,.321))
    start=p+size*(u*.074+axis*.174)
    mid=(start+q)*.5-u*.05*size
    V=[start,mid-v*size*.024,mid+v*size*.024,q-v*size*.021,q+v*size*.021,q+u*size*.067,q+axis*size*.081,q-u*size*.067]
    emit('Flowers',V,[(0,1,2),(1,3,4),(1,4,2),(5,6,7),(5,7,3)],[rgb(x) for x in [0x8c200c,0xe47716,0xee9a21,0xfbca53,0xfdce65,0xffda4a,0xffdb72,0xffaf32]])
def flower_cluster(o,d,size,key):
 seed(key)
 count=pick([1,2,2,3,3,4,5,5]) if var==2 else pick([1,2,2,3,4])
 big=R(1.,1.304) if var==2 else R(.94,1.21)
 for i in range(count):
  seed(12019+key*53+i)
  angle=key*.161+i*2.4
  u=vec(angle)
  show=unit(u*R(.48,.97)+Z*R(.52,1.17)+d*.41)
  span=size*R(.141,.214)*big
  p=o+(u*(.203+.021*i)+Z*R(.036,.22)+d*.117)*size
  if lod==2:
   if i==0:p=o
   elif i==1 and count>2:
    p=o+u*size*.273
    emit('Twigs',[o,p+Z*.019,p-Z*.019],[(0,1,2)],bark)
   else:continue
  else:rod('Twigs',[o,p],[.02*size,.014*size],rgb(0x70482c),3)
  if i==count-1 and count>1 and key%3==0 and lod<2:
   n=7 if not lod else 4
   rod('Flowers',[p,p+show*span*.36,p+show*span*.73,p+show*span*1.07,p+show*span*1.184],[span*.137,span*.416,span*.429,span*.267,span*.021],np.repeat([rgb(0x51632c),rgb(0x7f5226),rgb(0xc13321),rgb(0xe94221),rgb(0x86201a)],n,0),n)
  else:bloom(p,show,span*[1,1.06,1.72][lod],key*47+i)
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
   p=vec(R(0,tau))*r*R(2.48,5.46)+Z*.008
   bloom(p,Z,R(.062,.137),i+123,True)

g=dict(asset=dict(version='2.0',generator='Lac Viet / Gao Viet V3 leaf-detail' if not lod else 'Lac Viet / Gao Viet V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 n=512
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
 img+=.111*fade*np.exp(-(x/mid)**2)
 img-=.145*fade*np.exp(-((x-mid*1.34)/(.014+mid*.13))**2)
 # Gently arched, spaced flank veins and a faint branch leaving each larger vein.
 for side in (-1,1):
  q=np.clip(side*(k-drift),0,1)
  for j in range(1,12):
   v0=.036+j*.076+(0.011 if side>0 else 0.)
   vv=v0+(1-v0)*(.318*q+.155*q*q)
   dist=t-vv
   strength=(1.-.58*q)*np.clip(q*17,0,1)*np.clip((1.0-q)*18,0,1)
   img+=.067*strength*np.exp(-(dist/.0035)**2)
   img-=.091*strength*np.exp(-((dist+.0042)/.0034)**2)
   secondary=vv+.017+.014*q-.017*q*q
   img+=.026*strength*np.exp(-((t-secondary)/.0023)**2)
 # Cellular texture stays subtle; never let it resemble mottled plastic.
 img=np.rint(np.clip(img,0,1)*255).astype('uint8')
 img=np.stack([img,np.minimum(img.astype(np.int16)+2,255).astype('u1'),img],-1)
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(bytes(1)+line.tobytes() for line in img)
 return bytes([137,80,78,71,13,10,26,10])+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if not lod:
 packed=bark_tile()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo cay gao')]
 g['textures']=[dict(source=0)]
 g['bufferViews'].append(dict(buffer=0,byteOffset=0,byteLength=len(packed)))
 data.extend(packed)
 if groups.get('Leaves'):
  while len(data)%4:data.append(0)
  leaf_png=leaf_detail_tile()
  g['images'].append(dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Gan va be mat la chet gao'))
  g['textures'].append(dict(source=1))
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(leaf_png)))
  data.extend(leaf_png)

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
 if name=='Flowers':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.64
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .93
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':1 if name=='Leaves' else 0}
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
