"""Pinus kesiya. Metres, z up. python3 pine.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(5) or lod not in range(3):raise SystemExit('python pine.py [0..4] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['thong-non','thong-truong-thanh','thong-don-gio','thong-co-thu','thong-song-doi']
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
def wood(P,W,name='Boughs',n=9,main=False):
 # Keep original attachment points while inserting smooth sections between them.
 P=np.array(P);W=np.array(W)
 m=max(3,[n,round(n*.64),round(n*.37)][lod])
 roots=name=='Roots'
 d=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()]
 if lod==0 and (main or roots):
  amount=2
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
from scipy.interpolate import PchipInterpolator,CubicSpline
# Dimensions refer to the main stem, excluding terminal growth.
height=[3.38,13.78,9.4,10.2,12.04][var]
radius=[.092,.334,.349,.674,.32][var]
aged=var in (2,3)
bark=rgb([0x947055,0x966142,0x805337,0x795039,0x925e43][var])
S=[.42,.98,.886,1.114,.814][var]
profiles=[
 [(0,0),(.016,.01),(-.036,-.012),(-.042,.053),(.04,.02),(.067,0)],
 [(0,0),(.09,-.03),(-.038,.043),(.02,.074),(.188,.03),(.218,.142)],
 [(0,0),(.62,.07),(1.73,-.07),(2.16,.29),(3.6,.41),(4.51,.205)],
 [(0,0),(-.56,.15),(-1.183,.18),(-.082,.49),(.296,.31),(1.29,.47)],
 [(0,0),(.36,.22),(.764,.44),(1.16,.32),(1.14,.56),(1.41,.63)],
 [(0,0),(-.67,-.22),(-1.47,-.44),(-1.99,-.39),(-2.25,-.57),(-2.71,-.4)]]
def axis(t):return pt(*curve(max(t,0)),t*H)
def rad(t):
 return r*np.interp(t,[0,.052,.16,.37,.64,.81,.94,1],[1.395,1.079,.982,.866,.637,.412,.192,.048])*(1+.024*sin(t*24+idx))
def shape(a,z):
 t=z/H
 u=a-.168*sin(5*t)-.057*z
 furrow=(.5+.5*np.sin(u*15+.46*np.sin(u*5+z*1.36)))**4
 f=1+.047*np.sin(6*u)+.025*np.cos(11*u+z)+.012*np.sin(23*a+1.34*z)-.039*furrow
 for angle,length,twist in roots:
  delta=a-angle-.116*sin(z*2+angle)*twist
  f=f+.683*length*np.maximum(0,1-max(0,z)/(r*3.4))**2.25*np.exp((np.cos(delta)-1)*35)
 return f,furrow
def trunk():
 m=([40,20,10] if not var else [86,36,15] if aged else [64,31,12])[lod]
 a=np.linspace(0,tau,m+1);D=np.stack([np.cos(a),np.sin(a),a*0],1)
 heights=np.unique(np.r_[np.linspace(-.063,r*2.61,[14,7,4][lod]),np.linspace(0,H,[52,26,14][lod])])
 V=[];C=[];uv=[]
 for z in heights:
  t=max(z/H,0)
  f,F=shape(a,z)
  V.append(axis(z/H)+D*f[:,None]*rad(t))
  v=bark*(1-.161*F+.041*np.sin(a*7+.7*z)+.05*np.cos(5*a+z))[:,None]
  v=mix(v,rgb(0xbc7951),.48*t**.91)
  moss=np.clip(.21+.3*np.cos(a*3-.9*z)+.14*np.cos(14*a+4*z)+.37*np.sin(5*z+2*a),0,1)
  v=mix(v,rgb(0x637036),moss[:,None]*(.91 if aged else .57)*exp(-z*.625))
  v*=np.clip(.67+.48*z,.57,1.013)
  C.append(v)
  uv.append(np.stack([a/tau*(1 if var==0 else 3 if var==3 else 2)-.049*sin(7*t),z*.49+.023*np.sin(6*a+z)],1))
 V=np.asarray(V);B=V[:,:-1]
 N=norm(np.cross(np.roll(B,-1,axis=1)-np.roll(B,1,axis=1),np.gradient(B,axis=0)))
 emit('Trunk',V,quilt(len(heights),m+1),np.vstack(C),np.concatenate([N,N[:,:1]],1),uv)
 if lod<2 and var:
  for j in range(6 if not lod else 3):
   seed(idx*41+j+781)
   scar(-1.74+j*2.39,R(.111,.37),r*R(.146,.253))
 for j,(a,length,twist) in enumerate(roots):
  if var==4 and (cos(a)<0)==(idx==4):continue
  span=length*r*(4.7 if aged else 3.84)
  D=vec(a);V=vec(a+pi/2)
  pts=[D*span*u+V*r*twist*(.257*sin(u*5)+.165*sin(u*8.8))*u+Z*r*z for u,z in [(.11,.946),(.304,.513),(.517,.263),(.65,.139),(.813,.044),(.932,-.049),(1.09,-.24)]]
  W=r*np.array([.48,.392,.271,.22,.139,.09,.028])
  keep=[0,2,4,6] if lod==2 else range(7)
  wood(np.array(pts)[keep],W[list(keep)],'Roots',10)
  if not lod and j%2:
   q=pts[3];d=vec(a+twist*.595)
   wood([q,q+d*r*.57-Z*r*.09,q+d*r*1.05+V*r*.15-Z*r*.16,q+d*r*1.5-Z*r*.34],r*np.array([.145,.103,.064,.023]),'Roots',6)
# Whorls are unevenly spaced, with shorter leeward or broken limbs.
tiers=[
 [(.21,5,1.05),(.37,5,1.09),(.54,5,.88),(.69,4,.74),(.816,4,.47),(.92,3,.28)],
 [(.378,4,2.51),(.477,5,3.019),(.562,5,3.42),(.651,5,3.36),(.732,5,3.),(.824,5,2.59),(.89,4,1.88),(.954,4,1.221)],
 [(.29,3,2.42),(.45,4,2.75),(.56,5,3.36),(.66,4,3.15),(.78,5,2.936),(.866,4,2.61),(.94,4,1.73)],
 [(.325,2,5.46),(.493,4,6.162),(.573,4,5.856),(.695,5,5.81),(.789,5,4.67),(.879,4,3.67),(.96,4,2.279)],
 [(.391,3,2.11),(.553,4,2.61),(.67,4,2.53),(.782,4,2.096),(.87,4,1.62),(.952,3,1.06)],
 [(.35,3,1.92),(.495,3,2.04),(.64,4,2.22),(.78,4,1.742),(.891,3,1.28),(.953,3,.852)]]
tips=[];cone_sites=[]
def limb(t,a,length,key,dead=False):
 seed(key)
 o=axis(t)
 wind=var==2
 u=vec(a);side=vec(a+pi/2)
 q=R(-.27,.27)
 if wind:
  length*=(1.03+.39*cos(a))
  u=unit(u+X*.417);side=np.cross(Z,u)
 elif var==4:
  length*=1+.25*(1 if idx==4 else -1)*cos(a)
 bend=R(-.12,.11)
 slope=([.046,-.22,-.1,.045,-.16][var]+t**2*.51+bend) if not dead else R(-.49,.08)
 span=length*(.211 if dead else 1.)
 base=min(.75*rad(t),r*R(.235,.376)*(1.25-.66*t))
 if var==3:base*=1.225
 if dead:base*=.584
 P=[o]
 for s in [.175,.351,.549,.72,.859,1.]:
  drift=q*s**1.46+(.069 if aged else .031)*sin(6.3*s+key)*s
  rise=slope*s+(.31 if aged else .21)*s**3+.044*sin(5.34*s)+.027*sin(11*s+key)*s
  if var==2:rise-=.214*s**2
  if var==3:rise+=.149*s+.08*sin(6*s+key*.1)*s-(.029+.53*t**2)*s*s
  P.append(o+span*(s*u+side*drift+Z*rise+(X*.119*s*s if wind else 0)))
 W=base*np.array([1.61,1.081,.836,.626,.467,.314,.169])
 if dead:W[3:]*=np.array([1.09,1.31,1.59,2.26])
 if lod==2 and dead:return
 wood(P,W,n=10 if aged else 8,main=True)
 if dead:
  rod('Twigs',[P[-1],P[-1]+unit(P[-1]-P[-2])*base*.19],[W[-1]*1.08,.0001],rgb(0xba8954),5)
  return
 for j,k in enumerate(([2,3,4,5,6] if var and (idx!=5 or key%2) else [3,4,5,6])):
  seed(100*key+j)
  sign=(-1)**j
  out=unit(u+side*R(.762,1.97)*sign+Z*R(.091,.363)) if k!=6 else unit(u+Z*R(.32,.674))
  L=span*R(.243,.443)*(1.188-.58*k/6)+S*.254
  if var==3:L*=.82
  Q=[P[k],P[k]+out*L*.4,P[k]+out*L*.723+Z*L*.062,P[k]+out*L+Z*L*.195]
  w=max(.012*S,min(W[k]*.82,base*.378))
  if lod<2:rod('Twigs',Q,[w*1.33,w*.927,w*.612,.011*S],bark*.948,5 if lod==0 else 3)
  else:rod('Twigs',[Q[0],Q[2],Q[3]],[w*1.32,w*.74,.014*S],bark,3)
  if k in (4,5):cone_sites.append((Q[2],unit(out+Z*.194),S))
  for b in range(3 if k>3 or var in [1,3] else 2):
   seed(1012*key+21*j+b)
   start=Q[3] if not b else Q[2]
   direction=unit(out+side*([0,1.43,-1.287][b])+Z*R(.398,1.32))
   size=S*R(.828,1.162)*(1.302 if var==3 else 1.078 if var in [2,4] else 1)
   if wind:direction=unit(direction+X*.713)
   end=start+direction*size*R(.352,.713)
   tips.append((start,end,size,1000*key+j*10+b))
def grow():
 for i,(t,n,length) in enumerate(tiers[idx]):
  for j in range(n):
   key=7281+991*idx+71*i+j*7
   seed(991*key)
   a=.481+idx*.497+i*2.399+j*tau/n+R(-.331,.330)
   if idx==3 and i==0:a=[.07,2.871][j]
   limb(t+R(-.024,.025),a,length*R(.868,1.135),key)
 for j in range(6):
  o=axis(1-j*.014)
  tips.append((o,o+S*(vec(j*2.39)*j*.076+Z*(.78-.096*j)),S,731141+idx*80+j))
 if var:
  for j in range(9 if var==1 else 5):
   seed(799+j*3+idx)
   limb(R(.153,.37),j*2.4,R(1.03,3.),56027+j*13+idx,True)
for idx in ([4,5] if var==4 else [var]):
 H=height*(.766 if idx==5 else 1.)
 r=radius*(.82 if idx==5 else 1.)
 curve=CubicSpline([0,.19,.376,.612,.81,1],profiles[idx],bc_type='natural')
 seed(12526+idx)
 roots=[(tau*(j+R(-.212,.26))/7,R(.751,1.348),pick([-1,1])*R(.7,1.264)) for j in range(7)]
 trunk()
 grow()
# Bundles of three tapered needles are rooted on a shoot. Fewer, wider blades at distance.
def needles(start,end,size,key):
 rng=np.random.default_rng(key)
 d=unit(end-start)
 a=unit(np.cross(d,X if abs(d[0])<.88 else Y));b=np.cross(d,a)
 woodtone=rgb(0x98653a)
 if lod<2:
  rod('Twigs',[start,end],[.023*size,.012*size],woodtone,4 if lod==0 else 3)
  if key%3==0:
   c=rgb(0xdeb558)
   rod('Candles',[end-d*.061*size,end+d*.119*size,end+d*.214*size],[.025*size,.027*size,.003*size],np.repeat([woodtone,c,rgb(0xbab757)],4 if not lod else 3,0),4 if not lod else 3)
 else:
  emit('Twigs',[start+a*.028*size,start-a*.028*size,end],[(0,1,2)],woodtone*.71)
 shade=rgb([0x547637,0x345a36,0x365f3b,0x335b3c,0x396638][var])
 shade*=rng.uniform(.816,1.225)
 high=np.clip((end[2]/height-.43)*1.6,0,1)
 shade=mix(shade,rgb(0x83a13a),.19*high)
 if key%15==0:shade=mix(shade,rgb(0x98a541),.354)
 count=[33,20,10][lod]
 rep=[3,2,1][lod]
 t=np.repeat(np.linspace(.016,1.,count),rep)[:,None]
 rot=rng.random()*tau
 ph=np.repeat(np.arange(count)*2.399963+rot,rep)[:,None]
 ph+=np.tile(np.linspace(-.181,.181,rep),count)[:,None]+rng.uniform(-.063,.063,t.shape)
 lateral=a*np.cos(ph)+b*np.sin(ph)
 cross=b*np.cos(ph)-a*np.sin(ph)
 o=start*(1-t)+end*t
 inclination=rng.uniform(-.181,.687,t.shape)+t**1.83*1.12
 unitdir=norm(d*inclination+lateral+Z*.137)
 L=rng.uniform(.326,.61,t.shape)*size*[1,1.063,1.14][lod]*(1.172-.396*t**1.26)
 w=L*rng.uniform(.017,.032,t.shape)*[1,4.55,11.9][lod]
 mid=o+L*(unitdir*.514+Z*.02)
 tip=o+L*(unitdir-Z*(.098+.169*(1-t)**1.67))
 widening=cross*w
 base=shade*rng.uniform(.887,1.159,t.shape)
 lime=(.106*t**2+.126*np.clip(unitdir[:,2:],0,1))
 base=mix(base,rgb(0xa0b958),lime)
 normal=norm(lateral*.51+unitdir*.35+d*.274+Z*.463)
 def blades(mask,V,F,factors):
  C=np.clip(base[mask,None,:]*np.array(factors)[None,:,None],0,255)
  F=(np.array(F)[None,:,:]+np.arange(len(V))[:,None,None]*V.shape[1]).reshape(-1,3)
  emit('Leaves',V,F,C.reshape(-1,3),np.repeat(normal[mask],V.shape[1],0))
 if not lod:
  main=np.arange(len(t))%3==1
  # Broader centre blade and a pair of narrow, tapering needles.
  V=np.stack([o,mid-widening*1.684,tip,mid+widening*1.684],1)[main]
  blades(main,V,[[0,1,2],[2,3,0]],[.37,.79,1.292,.933])
  m=~main
  V=np.stack([o,o+L*unitdir*.178+widening*2.21,tip],1)[m]
  blades(m,V,[[0,1,2]],[.45,.698,1.231])
 else:
  m=np.ones(len(t),bool)
  V=np.stack([o,o+L*unitdir*.266-widening*1.64,tip+widening*.33],1)
  blades(m,V,[[0,1,2]],[.392,.823,1.198])
for tip in tips:needles(*tip)
# Overlapping woody scales on a tapered core.
def cone(q,d,size,key):
 seed(key)
 a=unit(np.cross(d,Z if abs(d[2])<.91 else X));b=np.cross(d,a)
 tone=rgb(pick([0xa65d2c,0x935127,0xa96431,0x865028]))
 p=q+d*size*.834
 rod('Cones',[q,p],[size*.073,size*.057],bark*.87,4 if not lod else 3)
 n=8 if not lod else 5
 axial=np.array([-.21,.015,.22,.481,.692,.86,1.])
 widths=np.array([.045,.13,.255,.32,.297,.201,.013])
 rod('Cones',p+d*size*axial[:,None],widths*size,np.repeat([tone*g for g in [.42,.51,.63,.76,.84,.89,.98]],n,0),n)
 if lod:return
 for i in range(39):
  angle=i*2.4
  u=a*cos(angle)+b*sin(angle);v=b*cos(angle)-a*sin(angle)
  z=.063+.829*i/39
  radius=np.interp(z,axial,widths)
  w=R(.085,.142)*(.78+.68*radius)
  def point(y,x,l):return p+size*(u*(radius+l)+v*x+d*(z+y))
  V=[point(-.132,0,-.105),point(.027,-w,.024),point(.14,-.61*w,.088),point(.178,.0,.109),point(.134,.66*w,.087),point(.022,w,.024),point(.056,0,.128)]
  C=tone*np.array([.339,.824,1.26,1.57,1.185,.657,1.063])[:,None]*R(.85,1.12)
  emit('Cones',V,[(j,(j+1)%6,6) for j in range(6)],C)
if lod<2 and var:
 seed(66861+var)
 for i,(p,d,scale) in enumerate(rng.sample(cone_sites,[0,16,13,17,17][var])):
  for j in range(2 if i%3==0 else 1):
   D=unit(-Z*.836+d*.32+vec(i*2.41+j*3.1)*.741)
   cone(p,D,scale*(.284+.065*sin(12*i+j)),412*i+j)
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
 for j in range(168 if not lod else 38):
  seed(12242+var*71+j)
  p=vec(R(0,tau))*radius*R(1.441,5.89)+Z*R(.002,.013)
  angle=R(0,tau);d=vec(angle);u=vec(angle+pi/2)
  h=R(.128,.37)*S
  emit('Litter',[p,p+u*h*.065+d*h*.23+Z*.008,p+d*h],[(0,2,1)],rgb(pick([0x965328,0xa06632,0x704128,0xb1773d])))
g=dict(asset=dict(version='2.0',generator='Lac Viet / Thong Viet V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 rg=np.random.default_rng(28173+var)
 def noise(x,y,uv=u):
  return map_coordinates(rg.normal(size=(y,x)),[v*y,uv*x],order=3,mode='grid-wrap')
 drift=u+.021*noise(4,3)+.009*noise(9,7)+.002*noise(29,15)
 cracks=abs(noise(25,8,drift)+.22*noise(41,15,drift))
 # Tiled bark plates and broken transverse seams.
 seams=abs(noise(10,27,drift)+.23*noise(17,31,drift))
 cracks=np.minimum(cracks,1.62*seams+.14*np.maximum(0,noise(17,11)))
 height=np.clip(cracks*2.68,0,1)
 pore=noise(143,26,drift)+.38*noise(66,8,drift)
 lichen=np.clip(noise(7,6)+.56*noise(28,25)+.22*pore-1.19,0,1)
 light=.79+.18*height+.06*noise(16,6,drift)+.039*pore+.03*noise(256,201)+.19*(np.roll(height,2,1)-np.roll(height,-2,1))
 light-=.29*np.exp(-cracks*9)
 if var==0:light=.61+.39*light
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if not lod:
 packed=bark_tile()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo thong')]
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
 if name=='Cones':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.64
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
