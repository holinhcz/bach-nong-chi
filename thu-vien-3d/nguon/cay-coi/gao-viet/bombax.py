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
 if name in ('Trunk','Boughs','Roots') and lod==0:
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
from scipy.interpolate import PchipInterpolator
H=[4.26,11.8,11.15,11.4,10.35][var]
r=[.113,.377,.415,.735,.845][var]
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
profile=PchipInterpolator([0,.16,.31,.51,.67,.84,1],spines[var])
def axis(t):return pt(*profile(max(0,t)),H*t)
def rad(t):
 return r*np.interp(t,[0,.13,.37,.52,.74,.94,1],[1.34,1,.832,.69,.45,.19,.063])*(1+.065*sin(17*t+var))
# Buttresses are pleats of the trunk surface. The hollows are recessed into the surface.
fans=[5,6,7,8,9][var]
fins=[(tau*(k+R(-.24,.24))/fans,R(.91,1.42),R(.86,1.2),R(-.27,.23)) for k in range(fans)]
def shape(a,z):
 t=z/H;age=1 if aged else .7 if var else .18
 twist=(.19 if not aged else .56)*sin(t*8+.5)+(.99 if var==4 else .32)*t
 f=1+.055*np.sin(5*(a-twist)+2*t)+.042*np.sin(9*a-twist*7)+.021*np.sin(17*a+5*z)
 if aged:f+=.125*np.sin(3*a-2*twist+1.3)
 ridges=0
 for b,reach,h,slope in fins:
  relief=np.maximum(0,1-max(z,0)/(r*5.25*h))**2.45
  delta=a-b-slope*min(1,z/(r*4))-.06*sin(z*2+b)
  ridges+=reach*np.exp((np.cos(delta)-1)*(58 if aged else 48))*relief
 f=f+age*1.69*ridges
 groove=.45+.28*np.sin(a*13-10*twist)+.27*np.cos(a*7+2.34*twist)
 f+=.058*groove*(.3+age)
 hollow=np.zeros_like(a);rim=np.zeros_like(a)
 if var==4:
  dist=np.sqrt((2*np.sin(.5*(a+1.36-.29*(z-1.8)))/.47)**2+((z-1.93)/1.17)**2)
  dist+=.041*np.sin(6*z+3*a)+.03*np.cos(16*a-z)
  hollow=np.clip((1.014-dist)*4.5,0,1)
  rim=np.exp(-((dist-1.08)/.16)**2)
  f=f*(1-.78*hollow)+.194*rim
 return f,groove,hollow,rim
def trunk():
 n=([48,25,10] if var==0 else [108,50,21] if aged else [74,36,14])[lod]
 a=np.linspace(0,tau,n+1);D=np.stack([np.cos(a),np.sin(a),0*a],1)
 T=np.unique(np.r_[np.linspace(-.062,min(r*4,H*.42),[17,9,4][lod]),np.linspace(0,H,[41,23,12][lod]),np.linspace(.46,3.36,[24,14,6][lod]) if var==4 else []])
 V=[];C=[];uv=[]
 for z in T:
  t=max(z/H,0);f,g,h,k=shape(a,z)
  P=axis(z/H)+D*f[:,None]*rad(t)
  V.append(P)
  base=bark*(.9+.23*g+.053*np.cos(8*a+14*t)+.057*sin(2*z))[:,None]
  moss=np.clip(.31+.26*np.cos(a*4-3*t)+.31*np.sin(a*3+3*z)+.21*np.cos(17*a+4*z),0,1)
  base=mix(base,rgb(0x657139),moss[:,None]*(.16+.76*exp(-t*6))*float(aged or var==1))
  base=mix(base,rgb(0xb9986b),k[:,None]*.61)
  base*=np.clip(.64+z*.44,.42,1.02)
  base=mix(base,rgb(0x1e120c),h[:,None]**.68)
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
def wood(P,W,name='Boughs',n=9):
 # Follow the tangent with a transported cross section.
 K=len(P);m=max(3,[n,round(n*.64),round(n*.39)][lod])
 P=np.array(P);U=[];E=norm(np.gradient(P,axis=0));side=unit(np.cross(E[0],Y if abs(E[0,1])<.89 else X))
 for d in E:
  side=unit(side-(side@d)*d);U.append(side)
 U=np.array(U);T=np.cross(E,U)
 a=np.linspace(0,tau,m+1)
 D=U[:,None,:]*np.cos(a)[None,:,None]+T[:,None,:]*np.sin(a)[None,:,None]
 t=np.arange(K)[:,None]/K
 wave=np.sin(a*4+4*t+P[0,0])*.051+np.sin(a*7-3*t)*.037
 V=P[:,None,:]+D*np.asarray(W)[:,None,None]*(1+wave[:,:,None])
 C=bark*(.92+wave[:,:,None]*1.26+D[:,:,2:]*.12)
 C*=np.clip(.75+.41*V[:,:,2:],.4,1)
 if aged:C=mix(C,rgb(0x63703e),np.maximum(D[:,:,2:],0)**2*.45)
 dist=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()]
 uv=np.stack([np.broadcast_to(a/tau,(K,m+1)),np.broadcast_to(dist[:,None]/max(.54,6*W[0]),(K,m+1))],-1)
 emit(name,V,quilt(K,m+1),C.reshape(-1,3),D,uv)
if lod<2:
 for i,(a,reach,h,curl) in enumerate(fins):
  strength=(1 if aged else .7 if var else .18)
  span=r*(1.15+reach*strength*2.64)
  D=vec(a);V=vec(a+pi/2)
  pts=[D*(span*t)+V*r*(curl*sin(4*t)+.061*cos(t*11))+Z*z*r for t,z in [(.24,.76),(.48,.54),(.68,.34),(.8,.25),(1,.124),(1.24,-.24)]]
  wood(pts,r*np.array([.48,.41,.31,.226,.126,.029]),'Roots',10)
  if not lod:
   for side in [-1,1]:
    q=pts[3];d=vec(a+side*R(.37,.93))
    wood([q,q+d*r*.56-Z*r*.1,q+d*r*1.09+V*r*.13-Z*r*.183,q+d*r*1.35-Z*r*.42],np.array([.17,.13,.08,.014])*r,'Roots',6)

# Branch whorls with broad horizontal tiers on a young tree, broken crowns in old age.
tiers=[
 [(.33,3,1.19),(.53,4,1.43),(.71,4,1.26),(.88,3,.86)],
 [(.364,4,4.64),(.528,5,5.11),(.671,4,4.64),(.809,4,3.57),(.935,3,2.03)],
 [(.331,4,4.83),(.495,5,5.24),(.628,4,4.69),(.791,4,3.97),(.92,3,2.64)],
 [(.287,4,5.32),(.47,4,6.12),(.627,4,5.84),(.789,3,4.75),(.91,3,3.02)],
 [(.305,3,5.08),(.457,3,5.32),(.56,3,5.07),(.77,3,4.53),(.923,2,2.9)]
][var]
tips=[]
# Save real branch endpoints as the attachment points of leaves and flower stalks.
def terminal(p,d,scale,key):
 tips.append((p,unit(d),scale,key))
def limb(t,a,L,key,rank):
 seed(key)
 d=vec(a);v=vec(a+pi*.5);o=axis(t)
 up=[.23,.205,.2,.34,.35][var]+R(-.14,.18)+.28*t*t
 sway=R(-.28,.28)
 if aged:sway+=.22*sin(key)
 if var==4:up+=.24*cos(3*a);sway*=1.39
 R0=min(rad(t)*.91,r*R(.335,.494)) if aged else r*R(.315,.426)*(1.24-t*.55)
 flip=pick([-1,1])
 P=[o]
 for u in [.14,.25,.42,.585,.72,.856,1]:
  drift=sway*(u**1.43)+flip*(.058 if aged else .037)*sin(9*u)
  h=up*u+.052*sin(u*7)+.173*u**4
  if aged:h+=.084*sin(u*11+key)*sin(pi*u)
  P.append(o+L*(d*u+v*(drift+R(-.022,.022))+Z*(h+R(-.036,.032))))
 W=R0*np.array([1.23,1.06,.93,.85,.66,.46,.316,.137])
 wood(P,W,n=12 if aged else 9)
 nodes=[2,3,4,5,6,7] if var else [3,4,6,7]
 if var==4 and rank in (0,1) and key%4==1:nodes=[3,5,7]
 for j,slot in enumerate(nodes):
  seed(key*101+j)
  side=flip*(-1)**j
  q=P[slot]
  angle=a+side*R(.46,1.28)*(1 if slot<7 else .45)
  front=vec(angle);lat=vec(angle+pi/2)
  size=L*R(.225,.462)*(1.12-.26*slot/7)
  if aged:size*=1.11
  lift=R(.34,1.07)+(t-.54)*.49
  w=min(W[slot]*.86,R0*R(.22,.42))
  twist=R(-.21,.22)
  Q=[q,q+size*(front*.29+Z*(lift*.27+.06)),q+size*(front*.61+lat*twist+Z*lift*.43),q+size*(front*.84+lat*(twist+.084*side)+Z*lift*.695),q+size*(front+lat*twist*.76+Z*lift)]
  if lod<2:wood(Q,np.array([1.26,1,.71,.404,.18])*w,n=6)
  else:rod('Boughs',[q,Q[2],Q[3],Q[-1]],[w,w*.69,w*.43,w*.2],bark,3)
  for k in range(3 if var else 2):
   seed(key*10000+j*81+k*303)
   direction=angle+[-1.21,1.03,.09][k]*side+R(-.41,.41)
   b=Q[[2,3,4][k] if var else [2,4][k]]
   reach=S*R(.49,1.02)*(.78 if var==0 else 1)
   guide=vec(direction)
   toward=unit(guide+Z*R(.25,1.65))
   end=b+toward*reach+Z*.12*S
   fork=b+.49*reach*toward+vec(direction+1.57)*R(-.13,.13)*S
   wr=max(.017*S,min(w*.53,.038*S))
   if lod==2:rod('Twigs',[b,end],[wr*1.14,.009*S],bark*.91,3)
   else:rod('Twigs',[b,fork,end],[wr*1.21,wr*.72,.013*S],bark*.92,4 if lod==0 else 3)
   terminal(end,toward,S,key*1000+j*7+k)
   if var!=0 and k!=1 and R(0,1)<.67 and lod!=2:
    s=unit(toward*.32+vec(direction+side*1.21)+Z*R(.42,.88))
    secondary=fork+s*reach*.64
    rod('Twigs',[fork,secondary],[.016*S,.009*S],bark,3)
    terminal(secondary,s,S*.81,key*1000+j*7+k+100)
for m,(z,qty,l) in enumerate(tiers):
 for j in range(qty):
  key=3089+var*781+m*97+j*5
  seed(key*8)
  a=.27+var*.571+m*2.395+j*tau/qty+R(-.22,.22)
  if var==4 and m==0:a=[.13,2.99,1.75][j]
  limb(z+R(-.031,.031),a,l*R(.89,1.104),key,m)
for j in range(7):
 seed(1817+j*5)
 b=axis(1)
 u=vec(j*2.4)+Z*R(.6,1.62)
 p=b+u*S*R(.47,1.07)
 rod('Twigs',[b,p],[.049*S,.011*S],bark,4)
 terminal(p,u,S,88011+j)

# Umbels of palmately compound leaves. Connect each stalk to a terminal twig.
def spray(o,d,scale,key):
 seed(key)
 count=7 if var else 5
 base=rgb(pick([0x61912c,0x77a538,0x588635,0x86a933,0x537727,0x678f28]))
 if var==3:base*=np.array([.86,.94,1.19])
 if var==4:base*=np.array([1.1,.86,.92])
 if var==0:base=mix(base,rgb(0x92b444),.29)
 for j in range(count):
  seed(key*53+j)
  phase=key*.7+j*2.4
  if lod==1 and j in (1,5):continue
  if lod==2 and j not in ((0,2,4) if var in (1,3) else (0,4)):continue
  v=vec(phase);a=vec(phase+pi/2)
  p=o+scale*(d*R(.073,.285)+v*R(.084,.302)+Z*R(-.15,.33))
  radius=R(.28,.472)*scale*(1.44 if var==0 else 1)*[1,1.14,1.88][lod]
  shade=base*R(.87,1.14)
  if p[2]>H*.93:shade=mix(shade,rgb(0xb2c845),.24)
  if lod==2:p=o
  elif not lod and j%3==0:rod('Twigs',[o,p],[.0065*scale,.004*scale],rgb(0x758137),3)
  else:
   w=unit(np.cross(p-o,Z))*.009*scale
   emit('Twigs',[o-w,o+w,p],[(0,1,2)],rgb(0x758137))
  n=5 if lod!=2 else 4
  for i in range(n):
   angle=phase+((i/(n-1))-.5)*R(3.74,4.34)
   u=vec(angle);ac=vec(angle+pi/2)
   l=radius*(.71+.31*sin(pi*i/(n-1)))*R(.78,1.14)
   width=R(.155,.235)*l*[1,1.25,1.41][lod]
   tilt=R(-.48,.39)+.33*d[2];bend=R(.31,.77)
   green=shade*R(.91,1.09)
   def point(t,k):return p+u*l*t+Z*l*(tilt*t-bend*t**2+.034*abs(k))+ac*width*k
   normal=unit(Z+u*(bend-tilt))
   if not lod and j%2==0:
    V=[p,point(.33,-.92),point(.75,-.73),point(1,0),point(.67,.83),point(.29,.86),point(.49,0)+Z*l*.052]
    C=np.array([.57,.91,.97,1.061,1.07,.896,1.142])[:,None]*green
    F=[(i,(i+1)%6,6) for i in range(6)]
   elif lod<2:
    V=[p,point(.38,-1),point(1,0),point(.49,1)]
    C=np.array([.71,.92,1.08,1])[:,None]*green
    F=[(0,1,2),(2,3,0)]
   else:
    V=[p,point(.43,1.23),point(1,-.47)]
    C=np.array([.71,.88,1.12])[:,None]*green;F=[(0,2,1)]
   emit('Leaves',V,F,C,[normal]*len(V))
def bloom(p,d,size,key,fallen=False):
 seed(key)
 name='Litter' if fallen else 'Flowers'
 axis=unit(d)
 a=unit(np.cross(axis,X if abs(axis[0])<.81 else Y));b=np.cross(axis,a)
 rot=R(0,tau)
 shade=rgb(pick([0xf83519,0xff4922,0xd71f0d,0xed2712,0xee3617,0xfd5020,0xe72815]))
 if var==4:shade*=np.array([.94,.82,1.11])
 if fallen:shade*=R(.67,.98)
 # Five cupped petals with a crimson throat and a warm raised margin.
 for j in range(5):
  angle=rot+tau*j/5+R(-.061,.061)
  u=a*cos(angle)+b*sin(angle);v=np.cross(axis,u)
  l=size*R(.846,1.05)
  up=R(.27,.79)
  def petal(t,w):
   return p+l*(u*t+v*(w+.073*t*t)+axis*(.31*t+up*t**2+.245*abs(w)))
  if not lod and not fallen and (size>.14 or var==4):
   V=[p,petal(.42,-.245),petal(.8,-.32),petal(1,-.12),petal(.984,.193),petal(.67,.33),petal(.32,.19),petal(.517,0)]
   F=[(i,(i+1)%7,7) for i in range(7)]
   C=shade*np.array([.43,.79,1.02,1.13,1.14,.99,.77,.81])[:,None]
   C[3:5]+=np.array([7,21,3])
  else:
   V=[p,petal(.59,-.36),petal(1,0),petal(.59,.33)]
   F=[(0,1,2),(2,3,0)]
   C=shade*np.array([.56,1,1.13,1.05])[:,None]
  emit(name,V,F,C,[unit(axis-u*.52)]*len(V))
 if lod<2 and not fallen:
  rod('Flowers',[p-axis*size*.13,p+axis*size*.18,p+axis*size*.49],[size*.094,size*.265,size*.145],np.repeat([rgb(0x665229),rgb(0x9e190c),rgb(0xf39a24)],4 if not lod else 3,0),4 if not lod else 3)
  if not lod:
   for j in range(5):
    u=a*cos(j*tau/5)+b*sin(j*tau/5)
    v=np.cross(axis,u)
    q=p+size*(axis*R(.61,.83)+u*.246)
    start=p+size*(u*.083+axis*.2)
    V=[start,q-v*size*.023,q+v*size*.023,q+u*size*.077,q+axis*size*.097,q-u*size*.077]
    emit('Flowers',V,[(0,1,2),(3,4,5),(3,5,1)],[rgb(0x8d200c),rgb(0xe47716),rgb(0xffbf43),rgb(0xffce53),rgb(0xffdf78),rgb(0xffaf32)])
def flower_cluster(o,d,size,key):
 seed(key)
 count=pick([2,2,3,3,4]) if var==2 else pick([1,1,2,3])
 for i in range(count):
  seed(12019+key*53+i)
  angle=key*.161+i*2.4
  u=vec(angle)
  show=unit(u*R(.48,.97)+Z*R(.52,1.17)+d*.41)
  span=size*R(.128,.198)
  p=o+(u*.18+Z*R(.04,.17)+d*.096)*size
  if lod==2:
   if i:continue
   p=o
  else:rod('Twigs',[o,p],[.017*size,.011*size],rgb(0x77502e),3)
  if i==2 and key%3==0 and not lod:
   rod('Flowers',[p,p+show*span*.43,p+show*span*.89,p+show*span*1.16],[span*.14,span*.44,span*.36,span*.071],np.repeat([rgb(0x687531),rgb(0x984127),rgb(0xda3116),rgb(0x96321c)],6,0),6)
  else:bloom(p,show,span*[1,1.16,2.01][lod],key*47+i)
for o,d,scale,key in tips:
 seed(key)
 if var==2:flower_cluster(o,d,scale,key)
 elif var==4:
  if R(0,1)<.51:flower_cluster(o,d,scale,key)
  elif key%5 in (0,1):spray(o,d,scale*.82,key)
 else:spray(o,d,scale,key)

if lod<2:
 seed(901+var)
 for j in range(33 if aged else 19):
  a=R(0,tau);d=vec(a)
  origin=d*r*R(1.54,4.23)-Z*.008
  for i in range(8 if not lod else 4):
   u=vec(R(0,tau));v=np.cross(Z,u);h=R(.09,.4)*S
   V=[origin,origin+h*(u*.31+v*.095+Z*.59),origin+h*(u*.77+Z*.86),origin+h*(u*.31-v*.095+Z*.57)]
   emit('Grass',V,[(0,1,2),(0,2,3)],[rgb(0x393616),rgb(0x657229),rgb(0x9eaf4a),rgb(0x748133)])
 if var in [2,4]:
  for i in range(52 if not lod else 16):
   p=vec(R(0,tau))*r*R(1.71,5.3)+Z*.008
   bloom(p,Z,R(.056,.136),i+123,True)

g=dict(asset=dict(version='2.0',generator='Lac Viet / Gao Viet V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 cracks=abs(noise(24,6,drift)+.22*noise(44,8,drift))
 height=np.clip(cracks*2.3,0,1)
 pore=noise(115,33,drift)
 lichen=np.clip(noise(7,6)+.56*noise(28,25)+.22*pore-1.19,0,1)
 light=.79+.18*height+.06*noise(16,6,drift)+.039*pore+.03*noise(256,201)+.19*(np.roll(height,2,1)-np.roll(height,-2,1))
 light-=.19*np.exp(-cracks*9)
 if var==0:light=.49+.51*light
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if not lod:
 packed=bark_tile()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo cay gao')]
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
 if name=='Flowers':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.64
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
