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
 faces=rings(len(P),n)
 if name in ('Twigs','Candles','Cones','Boughs'):
  # Closed tips keep the fork attached even where two tapering axes align.
  cap=np.array([[0,i,i+1] for i in range(1,n-1)])
  faces=np.vstack((faces,cap[:,::-1],cap+(len(P)-1)*n))
 emit(name,v,faces,c,normal)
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
 if lod==0 and (main or roots) and len(P)>4:
  amount=2
  steps=np.interp(np.arange((len(P)-1)*amount+1)/amount,np.arange(len(P)),d)
  P=CubicSpline(d,P,bc_type='natural')(steps)
  W=PchipInterpolator(d,W)(steps)
  d=steps
 if main and lod<2 and len(P)>5:
  # Add rings near the bark. Preserve branch centreline interpolation at the join.
  Rb=rad(P[0,2]/H)
  k=min(d[-1]*.39,Rb/max(.45,np.linalg.norm(unit(P[1]-P[0])[:2])))
  samp=np.unique(np.r_[d[d>k*1.48],0,k*.776,k*.96,k*1.16,k*1.47])
  W=PchipInterpolator(d,W)(samp)
  P=CubicSpline(d,P,bc_type='natural')(samp)
  lip=np.exp(-((samp-k*.84)/(.41*k))**2)
  W*=1+.26*lip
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
  # Fluted shoulders merge into a travelling, flattened toe.
  flare=np.exp(-((t-.32)/.255)**2)
  D[:,:,0:2]*=(1+.34*flare)[:,:,None]
  D[:,:,2]*=1.06+.31*flare-.18*t
  wave+=flare*(.085*np.cos(2*a)-.063*np.sin(5*a+t*4))
  wave+=.086*np.cos(a*3+6*t)
 if main:
  # Broaden the lower lip of the collar, then let it flow into the limb.
  ramp=np.exp(-(t/.168)**2)
  D[:,:,2]*=1+ramp*(.41-.29*D[:,:,2])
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
  blend=np.clip((1.49-distance/radius0)/.556,0,.954)
  radial=norm(radial-E[0]*.04)
  N=norm(mix(N,radial,blend**1.24))
 if roots:
  outward=norm(V*np.array([1,1,0]))
  contact=np.clip(1.31-t*2.16,0,.967)
  N=norm(mix(N,outward,contact[:,:,None]))
 C=bark*(.96+wave[:,:,None]*1.19+N[:,:,2:]*.115)
 if aged or roots:
  patch=np.clip(.54+.42*np.sin(V[:,:,0]*4.2+V[:,:,1]*2.6+V[:,:,2]*1.9)+.22*np.cos(6*a+14*t),0,1)
  C=mix(C,rgb(0x5a6931),patch[:,:,None]*np.maximum(N[:,:,2:],0)**1.7*(.79 if roots else .59))
 C*=np.clip(.68+1.17*V[:,:,2:],.41,1)
 uv=np.stack([np.broadcast_to(a/tau,(K,m+1)),np.broadcast_to(d[:,None]/max(.74,3.92*W[0]),(K,m+1))],-1)
 faces=quilt(K,m+1)
 if main:
  cap=np.array([[0,i,i+1] for i in range(1,m-1)])+(K-1)*(m+1)
  faces=np.vstack([faces,cap])
 emit(name,V,faces,C.reshape(-1,3),N,uv)
# Healed branch scars. The dark centre is set into a raised irregular lip.
def scar(a,t,sz):
 radial=vec(a);ac=vec(a+pi/2)
 m=[16,10,6][lod]
 angles=np.arange(m)*tau/m
 points=[];colors=[];ns=[]
 for frac,rise,col in [(1.17,-.39,.58),(1.,.128,1.07),(.84,.181,1.34),(.7,.137,.72),(.56,.092,.5),(.37,.108,.73),(.003,.066,.45)]:
  h=1.38+.44*sin(12*a+4*t)
  z=t*H+sz*frac*h*np.sin(angles)*(1+.149*np.sin(3*angles+a))
  delta=a+sz*frac*(np.cos(angles)+.31*np.sin(angles)+.108*np.sin(4*angles+t)) / rad(t)
  for zz,aa in zip(z,delta):
   dist=shape(np.array([aa]),zz)[0][0]*rad(zz/H)
   points.append(axis(zz/H)+vec(aa)*(dist+sz*(rise+.027*sin(zz*12+3*aa))))
   colors.append(bark*col)
   ns.append(unit(radial+Z*((zz-t*H)/sz)*.38+ac*(aa-a)))
 emit('Trunk',points,rings(7,m),colors,ns)
from scipy.interpolate import PchipInterpolator,CubicSpline
height=[3.59,14.31,9.63,10.23,12.67][var]
radius=[.081,.322,.403,.739,.349][var]
aged=var in (2,3)
bark=rgb([0x917353,0x945d3d,0x805036,0x72503a,0x945e40][var])
S=[.339,.957,.909,1.026,.831][var]
profiles=[
 [(0,0),(.018,.025),(-.034,.016),(-.068,.061),(.019,.046),(.008,.023)],
 [(0,0),(.104,-.061),(.078,.036),(.268,.165),(.104,.047),(.41,.272)],
 [(0,0),(.36,-.31),(1.52,-.89),(2.16,-1.16),(3.45,-2.21),(4.62,-2.58)],
 [(0,0),(-.67,.248),(-1.047,.807),(-.17,.285),(-.294,.073),(.75,.198)],
 [(0,0),(.572,.259),(.926,.578),(1.405,.36),(1.486,.694),(1.854,.81)],
 [(0,0),(-.732,-.361),(-1.61,-.736),(-2.171,-1.092),(-2.48,-1.017),(-2.966,-1.68)]]
def axis(t):return pt(*curve(max(t,0)),t*H)
def rad(t):
 return r*np.interp(t,[0,.041,.159,.37,.64,.81,.94,1],[1.283,1.107,.982,.866,.624,.419,.184,.043])*(1+.028*sin(t*22+idx))
def shape(a,z):
 t=z/H
 u=a-.135*sin(6*t)-.067*z
 furrow=(.5+.5*np.sin(u*13+.49*np.sin(u*6+z*1.64)))**4
 f=1+.054*np.sin(6*u)+.029*np.cos(11*u+z)+.016*np.sin(19*a+1.25*z)-.046*furrow
 for angle,length,twist in roots:
  delta=a-angle-.099*sin(z*2+angle)*twist
  f=f+.697*length*np.maximum(0,1-max(0,z)/(r*3.96))**2.21*np.exp((np.cos(delta)-1)*29)
 return f,furrow

def trunk_grid(V,C,uv,ends=None):
 V=np.asarray(V);B=V[:,:-1]
 N=norm(np.cross(np.roll(B,-1,axis=1)-np.roll(B,1,axis=1),np.gradient(B,axis=0)))
 if ends is not None:N[0]=ends
 N=np.concatenate([N,N[:,:1]],1)
 faces=quilt(len(V),V.shape[1])
 if np.isclose(V[-1,0,2],H):
  # Seal the leader at its highest ring.
  m=V.shape[1]-1
  faces=np.vstack([faces,np.array([[0,k,k+1] for k in range(1,m-1)])+(len(V)-1)*(m+1)])
 emit('Trunk',V,faces,np.vstack(C),N,uv)
 return N

def rootwood(R0):
 for j,(a,length,twist) in enumerate(roots):
  seed(746+var*305+j*23)
  span=length*R0*(4.69 if aged else 3.808)
  D=vec(a);V=vec(a+pi/2)
  curl=twist*R(.678,1.19)
  swing=R(-.488,.467)
  points=[]
  for u,z in [(.07,1.21),(.216,.804),(.345,.51),(.46,.322),(.603,.187),(.71,.126),(.813,.014),(.937,-.185),(1.07,-.36)]:
   w=u*(.39*sin(6.7*u)+.153*sin(13.6*u+j))*curl+swing*u*u
   points.append(D*span*u+V*R0*w+Z*R0*(z+.054*sin(u*12+a)*u))
  W=R0*np.array([.568,.434,.36,.31,.218,.181,.123,.081,.025])*R(.823,1.139)
  keep=[0,2,4,6,8] if lod==2 else [0,2,3,4,6,7,8] if lod else range(9)
  wood(np.array(points)[keep],W[list(keep)],'Roots',9)
  for k in ([4,6] if not lod and j%3 else [4]):
   q=points[k];side=1 if (k==4)^(j%2==0) else -1
   d=vec(a+side*R(.477,1.13))
   reach=R(.861,1.488)*R0
   p=q+d*reach*.45-Z*R0*(.093 if k==4 else .043)
   f=q+d*reach*.881+V*R0*.173*side
   f[2]=R0*R(-.055,.011)
   wood([q,p,f,f+d*reach*.43-Z*R0*.23],R0*np.array([.163,.112,.071,.014])*(1 if k==4 else .675),'Roots',6)
   if lod<2 and k==4:
    rod('Roots',[p,p+V*R0*side*.323-Z*.095*R0,p+V*side*R0*.806-Z*.24*R0],[.074*R0,.038*R0,.008*R0],bark*.73,5)

def woodcolor(a,z,F,t):
 v=bark*(1-.194*F+.049*np.sin(a*7+.71*z)+.063*np.cos(5*a+z))[:,None]
 v=mix(v,rgb(0xbf7f53),.438*t**.91)
 moss=np.clip(.224+.233*np.cos(a*3-.9*z)+.14*np.cos(14*a+4*z)+.373*np.sin(5*z+2*a),0,1)
 v=mix(v,rgb(0x586834),moss[:,None]*(.954 if aged else .654)*exp(-z*.81))
 return v*np.clip(.729+.53*z,.57,1.013)

def common_base(m):
 # A continuous Y. Each daughter uses half the rim and the same saddle in reverse.
 global fork
 cut=.847
 theta=.446
 U=vec(theta);T=vec(theta+pi/2)
 h=m//2
 a=np.linspace(-pi/2,pi*1.5,m+1)
 V=[];C=[];uv=[]
 for z in np.linspace(-.061,cut,[16,9,5][lod]):
  u=max(z/cut,0)
  f,F=shape(a+theta,z)
  width=.531+.193*(1-u)**1.65+.104*u**2
  depth=.386+.259*(1-u)**1.7
  v=(np.outer(np.cos(a)*width,U)+np.outer(np.sin(a)*depth,T))*f[:,None]+Z*z
  V.append(v);C.append(woodcolor(a+theta,z,F,0))
  uv.append(np.stack([a*3/tau,z*.559+.041*np.sin(3*a)],1))
 norms=trunk_grid(V,C,uv)[-1]
 q=np.linspace(0,1,h+1)[1:-1,None]
 bridge=mix(V[-1][h],V[-1][0],q)+Z*.194*np.sin(pi*q)**.91
 midN=norm(T*np.cos(pi*q)+Z*1.218*np.sin(pi*q))
 midC=mix(C[-1][h],C[-1][0],q)*(1-.347*np.sin(pi*q))
 fork=[]
 for side in range(2):
  sl=slice(side*h,(side+1)*h+1)
  travel=slice(None,None,1 if not side else -1)
  fork.append(tuple(np.vstack((arr[sl],gap[travel])) for arr,gap in [(V[-1],bridge),(norms,midN),(C[-1],midC)]))

def trunk():
 m=([28,18,10] if not var else [60,32,16] if aged else [40,24,14] if var!=4 else [40,24,14])[lod]
 twin=var==4
 if twin and idx==4:common_base(m)
 a=np.linspace(0,tau,m+1)
 if twin:a+=.446-pi/2+(idx-4)*pi
 D=np.stack([np.cos(a),np.sin(a),a*0],1)
 if twin:
  heights=np.r_[np.linspace(.847,2.32,[11,7,4][lod]),np.linspace(2.53,H,[33,16,7][lod])]
  start,N0,colors=fork[idx-4]
  start=np.vstack((start,start[0]))
  colors=np.vstack((colors,colors[0]))
 else:
  heights=np.unique(np.r_[np.linspace(-.063,r*2.748,[12,6,3][lod]),np.linspace(0,H,[43,21,10][lod])])
 V=[];C=[];uv=[]
 for z in heights:
  t=max(0,z/H)
  f,F=shape(a,z)
  P=axis(z/H)+D*f[:,None]*rad(t)
  v=woodcolor(a,z,F,t)
  if twin and z<2.32:
   w=(z-.847)/(2.32-.847)
   ease=1-(1-w)**2.048
   P=mix(start,P,ease);P[:,2]=z+(start[:,2]-.847)*(1-ease)
   v=mix(colors,v,ease)
  V.append(P);C.append(v)
  uv.append(np.stack([a/tau*(1 if var==0 else 3 if var==3 else 2)-.055*sin(7*t),z*.519+.027*np.sin(6*a+z)],1))
 trunk_grid(V,C,uv,N0 if twin else None)
 if var:
  for j in range(2 if twin else 4 if var!=3 else 6):
   seed(idx*41+j+781)
   scar(-1.74+j*2.41+R(-.34,.26),R(.237 if twin else .097,.391),r*R(.093,.203))
 if idx!=5:rootwood(.49 if twin else r)
# Whorls are unevenly spaced, with shorter leeward or broken limbs.
tiers=[
 [(.186,4,.906),(.314,5,1.003),(.462,4,.835),(.603,4,.647),(.761,4,.443),(.874,3,.215)],
 [(.399,3,2.373),(.511,4,3.278),(.603,5,3.05),(.673,4,3.338),(.761,5,2.833),(.827,4,2.39),(.891,5,1.984),(.955,3,1.12)],
 [(.327,2,2.161),(.442,4,2.89),(.586,5,3.137),(.714,4,3.234),(.791,5,2.739),(.883,4,2.49),(.947,4,1.98)],
 [(.369,2,5.142),(.476,3,5.913),(.614,5,6.121),(.712,4,5.71),(.811,5,4.92),(.886,4,4.094),(.959,4,2.459)],
 [(.417,3,1.93),(.549,4,2.733),(.688,3,2.841),(.799,4,1.964),(.877,4,1.816),(.951,3,1.112)],
 [(.371,3,1.833),(.538,4,2.194),(.674,3,2.298),(.763,4,1.883),(.867,3,1.43),(.945,3,.862)]]
tips=[];cone_sites=[]
def limb(t,a,length,key,dead=False):
 seed(key)
 o=axis(t)
 wind=var==2
 u=vec(a);side=vec(a+pi/2)
 q=R(-.27,.27)
 if wind:
  length*=(1.03+.39*cos(a))
  u=unit(u+X*.52-Y*.34);side=np.cross(Z,u)
 elif var==4:
  length*=1+.25*(1 if idx==4 else -1)*cos(a)
 bend=R(-.12,.11)
 slope=([.046,-.22,-.1,.045,-.16][var]+t**2*.51+bend) if not dead else R(-.49,.08)
 span=length*(R(.187,.411) if dead else 1.)
 base=min(.75*rad(t),r*R(.235,.376)*(1.25-.66*t))
 if var==3:base*=1.225
 if dead:base*=.85 if var==3 else .714
 P=[o]
 for s in [.175,.351,.549,.72,.859,1.]:
  drift=q*s**1.46+(.069 if aged else .031)*sin(6.3*s+key)*s
  rise=slope*s+(.31 if aged else .21)*s**3+.044*sin(5.34*s)+.027*sin(11*s+key)*s
  if var==2:rise-=.288*s**2
  if var==3:rise+=.127*s+.089*sin(6*s+key*.1)*s-(.065+.459*t**2)*s*s
  P.append(o+span*(s*u+side*drift+Z*rise+((X*.208-Y*.146)*s*s if wind else 0)))
 W=base*np.array([1.61,1.081,.836,.626,.467,.314,.169])
 if dead:W[3:]*=np.array([1.2,1.47,1.85,2.93])

 # The very last whorl has a narrow central leader. Seat its collar below the tip.
 if t>.91:
  P[0]=axis(t-.012)
  P.insert(1,o)
  W=np.r_[W[0]*.31,W]
 if lod==2:
  rod('Boughs',P,W,bark,4)
 else:wood(P,W,n=9 if aged else 7,main=True)
 if t>.91:
  P.pop(0);W=W[1:]
 if dead:
  # Weathered break with a jagged pale face.
  tangent=unit(P[-1]-P[-2]);lat=unit(np.cross(tangent,Z));up=np.cross(lat,tangent)
  angles=np.arange(8)*tau/8
  rim=P[-1]+W[-1]*(np.cos(angles)[:,None]*lat+np.sin(angles)[:,None]*up)
  cap=rim+tangent*W[-1]*np.array([R(.05,.82) for _ in angles])[:,None]
  emit('Boughs',np.vstack([rim-tangent*W[-1]*.99,cap,P[-1]+tangent*W[-1]*.18]),np.vstack([rings(2,8),[(8+i,8+(i+1)%8,16) for i in range(8)]]),np.array([bark*.87]*8+[rgb(0xbd9566)]*8+[rgb(0x684230)]))
  if var==3:
   rod('Twigs',[P[3],P[3]+side*span*.21+Z*span*.16,P[3]+side*span*.287+Z*span*.369],[base*.43,base*.21,base*.077],bark*.863,5)
  return
 for j,k in enumerate(([2,3,4,5,6] if var and key%3 and (idx!=5 or key%2) else [3,4,5,6])):
  seed(100*key+j)
  sign=(-1)**(j+key)
  out=unit(u+side*R(.762,1.97)*sign+Z*R(.091,.363)) if k!=6 else unit(u+Z*R(.32,.674))
  L=span*R(.243,.443)*(1.188-.58*k/6)+S*.254
  if var==3:L*=.819
  if wind:out=unit(out+X*.274-Y*.393)
  Q=[P[k],P[k]+out*L*.4,P[k]+out*L*.723+Z*L*.062,P[k]+out*L+Z*L*.195]
  w=max(.012*S,min(W[k]*.82,base*.378))
  # Seat the twig just inside its supporting bough. Keep the original distal sites.
  direction=unit(Q[1]-Q[0])
  Q[0]=P[k]-unit(P[k]-P[k-1])*min(W[k]*1.37,np.linalg.norm(P[k]-P[k-1])*.32)
  Q[0]-=direction*min(w*.18,W[k]*.14)
  if not lod:rod('Twigs',Q,[w*1.12,w*.927,w*.612,.011*S],bark*.948,4)
  else:rod('Twigs',[Q[0],Q[2],Q[3]],[w*1.11,w*.69,.011*S],bark,3)
  if k in (4,5):cone_sites.append((Q[2],unit(out+Z*.194),S))
  for b in range(3 if k>3 and (key+k)%4 else 2):
   seed(1012*key+21*j+b)
   start=mix(Q[3],Q[2],.043) if not b else Q[2]
   direction=unit(out+side*([0,1.553,-1.34][b])+Z*R(.142,1.08))
   size=S*R(.839,1.238)*(1.325 if var==3 else 1.052 if var in [2,4] else 1.076 if var else 1.012)
   if wind:direction=unit(direction+X*.748-Y*.584)
   end=start+direction*size*R(.446,.837)
   tips.append((start,end,size,1000*key+j*10+b))
def grow():
 for i,(t,n,length) in enumerate(tiers[idx]):
  for j in range(n):
   key=7281+991*idx+71*i+j*7
   seed(991*key)
   a=.481+idx*.497+i*2.399+j*tau/n+R(-.457,.446)
   if idx==3 and i==0:a=[.34,2.67][j]
   if idx==2 and i==0:a=[-.83,2.63][j]
   limb(t+R(-.033,.033),a,length*R(.797,1.16),key)
 for j in range(6):
  o=axis(1-j*.014)
  tips.append((axis(.99) if j==0 else o,o+S*(vec(j*2.39)*j*.076+Z*((1.23 if not var else .874)-.125*j)),S,731141+idx*80+j))
 if var:
  for j in range(4 if var==1 else 3 if var!=3 else 4):
   seed(799+j*3+idx)
   limb(R(.247 if var==4 else .19,.387),j*2.4+.121*idx,R(2.76,4.38) if var==3 else R(1.61,2.887),56027+j*13+idx,True)
for idx in ([4,5] if var==4 else [var]):
 H=height*(.743 if idx==5 else 1.)
 r=radius*(.82 if idx==5 else 1.)
 curve=CubicSpline([0,.19,.376,.612,.81,1],profiles[idx],bc_type='natural')
 seed(12526+idx)
 root_count=[5,6,7,8,7][var]
 roots=[(tau*(j+R(-.346,.325))/root_count,R(.667,1.297)*(1.18 if var==2 and j in (3,4) else 1),pick([-1,1])*R(.634,1.199)) for j in range(root_count)]
 trunk()
 grow()
# The needles share a short sheath. Older needles bend down while soft tips stand erect.
buds=[]
def shoot(start,end,size,key):
 Rng=np.random.default_rng(key)
 rn=Rng.uniform
 d=unit(end-start)
 u=unit(np.cross(d,X if abs(d[0])<.88 else Y));v=np.cross(d,u)
 hand=rn(-.12,.12)
 bow=(u*hand-Z*rn(.018,.074))*size
 middle=(start+end)*.5+bow
 fresh=key%6==0 or key>=731141 and key%4==1
 # Same bowed spine for each LOD. All three needles in a fascicle meet on this spine.
 rod('Twigs',[start,middle,end],[size*.014,size*.013,size*.006],rgb(0x8b552d),3)
 if fresh:
  # Continuous branch connector into the shared spring bud. All coordinates use metres.
  e=unit(d*.67+Z*.81)
  shootlen=rn(.224,.38)*size
  a=unit(np.cross(e,X if abs(e[0])<.88 else Y))
  b=np.cross(e,a)
  phase=key*2.399963
  u=a*cos(phase)+b*sin(phase)
  # A glTF node is a rotation and a uniform scale, mapped from Z-up into Y-up.
  Q=np.array([[1.,0.,0.],[0.,0.,1.],[0.,-1.,0.]])
  mat=np.eye(4)
  mat[:3,:3]=Q@np.column_stack([u,np.cross(e,u),e])@Q.T*(shootlen/3.62)
  mat[:3,3]=Q@end
  buds.append(mat.T.ravel().tolist())
 tone=rgb([0x5f8031,0x345f35,0x386755,0x3d5931,0x326139][var])
 high=np.clip((end[2]/height-.338)*1.32,0,1)
 tone=mix(tone,rgb(0x91aa3e),.146*high)
 tone*=rn(.823,1.191)
 if fresh:tone=mix(tone,rgb(0xa8b345),.169)
 # Several variations in needle length on adjacent shoots create a broken crown edge.
 scale=rn(.925,1.225)*(1.039 if var!=0 else .912)
 phase=rn(0,tau)
 count=int(rn(15,22) if var!=4 else rn(14,20))
 n=3
 t=np.repeat(np.sort(rn(.037,.958,count)),n)[:,None]
 phi=np.repeat(np.arange(count)*2.399963+phase,n)[:,None]+np.tile(np.linspace(-.154,.154,n),count)[:,None]+rn(-.056,.056,t.shape)
 side=u*np.cos(phi)+v*np.sin(phi)
 across=v*np.cos(phi)-u*np.sin(phi)
 origin=start*(1-t)+end*t+bow*(1-abs(t*2-1))
 slope=rn(.246,.856,t.shape)+t*1.31
 direction=norm(d*slope+side+Z*.137)
 length=rn(.458,.79,t.shape)*size*scale*(1.178-.46*t**1.48)
 curl=Z*length*(.158+.389*(1-t)**1.427)*rn(.67,1.24,t.shape)
 if var==2:curl-=(X*.15-Y*.108)*length
 width=across*size*rn(.0116,.0181,t.shape)
 tip=origin+length*direction-curl
 mid=origin+.533*length*direction-.276*curl
 base=tone*rn(.848,1.186,t.shape)
 base=mix(base,rgb(0x9fb947),.132*t*t+.077*np.maximum(0,direction[:,2:]))
 ageing=(t<.258)&(rn(0,1,t.shape)<(.23 if var==3 else .113))
 base=mix(base,rgb(0xa58141),ageing*rn(.549,.928,t.shape))
 normals=norm(side*.457+direction*.39+d*.116+Z*.442)
 # Soft bend near the sheath and a second bend where the needle twists towards light.
 roll=rn(-.41,.41,t.shape)
 roll_axis=norm(np.cross(direction,across))
 def pose(f,sign):
  chord=direction*length*f-curl*f**2
  w=norm(across*np.cos(f*roll)+roll_axis*np.sin(f*roll))
  return origin+chord+w*sign*np.linalg.norm(width,axis=1,keepdims=True)
 if lod==0:
  V=np.stack([origin,pose(.23,-.932),pose(.23,.932),pose(.651,-.735),pose(.651,.735),tip],1)
  F=[[0,1,2],[2,1,3],[2,3,4],[4,3,5]]
  values=[.58,.834,.887,1.01,1.08,1.236]
  uv=[(.5,.015),(.02,.229),(.98,.229),(.02,.664),(.98,.664),(.5,.99)]
 elif lod==1:
  V=np.stack([origin,pose(.469,-1.115),pose(.469,1.115),tip],1)
  F=[[0,1,2],[2,1,3]]
  values=[.61,.945,1.,1.226]
  uv=[(.5,.015),(.02,.48),(.98,.48),(.5,.99)]
 else:
  # Two narrow tapered blades per original triple. The base straddles the shoot.
  V=np.stack([origin-width*2.19,origin+width*2.19,tip],1)
  F=[[0,1,2]]
  values=[.843,.912,1.249]
  uv=[(.02,.02),(.98,.02),(.5,.99)]
  keep=np.arange(len(V))%3!=1
  V=V[keep];base=base[keep];normals=normals[keep];across=across[keep];roll=roll[keep];t=t[keep]
 chart=np.tile(uv,(len(V),1,1))
 C=base[:,None,:]*np.array(values)[None,:,None]
 C[:,-1,:]=mix(C[:,-1,:],rgb(0xc9ae59),(.02+.19*(1-t)**3))
 N=norm(normals[:,None,:]+across[:,None,:]*((chart[:,:,0:1]-.5)*.34+chart[:,:,1:2]*roll[:,None,:]*.47))
 F=(np.array(F)[None,:,:]+np.arange(len(V))[:,None,None]*V.shape[1]).reshape(-1,3)
 emit('Leaves',V,F,C.reshape(-1,3),N,chart)
for item in tips:shoot(*item)

def cone(q,d,size,key,stage,fallen=False):
 seed(key)
 a=unit(np.cross(d,Z if abs(d[2])<.91 else X));b=np.cross(d,a)
 tone=rgb([0x839044,0x99552d,0xa56834][stage])*R(.868,1.12)
 name='Litter' if fallen else 'Cones'
 if not fallen:
  p=q+size*(d*R(.482,.613)-Z*.247)
  rod(name,[q,mix(q,p,.51)+Z*size*.078,p],[size*.109,size*.071,size*.129],bark*.81,4 if not lod else 3)
 else:p=q
 n=[9,7,5][lod]
 axial=np.array([-.09,.088,.293,.524,.73,.926,1.05])
 widths=np.array([.077,.218,.298,.327,.269,.143,.009])*(.76 if not stage else .96)
 body=p+d*size*axial[:,None]
 if fallen:
  # Contact the ground along the lowest scales and embed a small portion of the body.
  p[2]=size*.251;body[:,2]=p[2]
 rod(name,body,widths*size,np.repeat([tone*g for g in [.43,.537,.617,.723,.81,.917,1.217]],n,0),n)
 count=([32,22,13] if stage else [26,18,10])[lod]
 for i in range(count):
  angle=i*2.39996+key
  u=a*cos(angle)+b*sin(angle);v=b*cos(angle)-a*sin(angle)
  z=.019+.835*i/count
  rc=np.interp(z,axial,widths)
  w=R(.091,.158)*(.771+.564*rc)*(.828 if not stage else 1)
  lift=[.061,.12,.219][stage]*R(.754,1.211)*(.897+.18*sin(z*pi))
  def point(y,x,l):return p+size*(u*(rc+l)+v*x+d*(z+y))
  V=[point(-.022,0,-rc*.89),point(.026,-w,.02),point(.129,-.799*w,lift*.734),point(.166,-.062*w,lift),point(.136,.714*w,lift*.814),point(.025,w,.022),point(.063,0,lift*1.06)]
  C=tone*np.array([.334,.737,1.234,1.45,1.262,.666,1.084])[:,None]*R(.883,1.14)
  if lod==0:emit(name,V,[(j,(j+1)%6,6) for j in range(6)],C)
  else:
   part=[0,1,3,5] if lod==1 else [0,2,4]
   emit(name,[V[j] for j in part],[[0,1,2],[0,2,3]] if lod==1 else [[0,1,2]],[C[j] for j in part])
if var:
 seed(66861+var)
 for i,(p,d,scale) in enumerate(rng.sample(cone_sites,[0,15,14,16,16][var])):
  for j in range(2 if i%3==0 else 1):
   D=unit(-Z*.914+d*.25+vec(i*2.41+j*3.12)*.733)
   stage=(i+j)%3
   cone(p,D,scale*(.28+.052*sin(12*i+j))*(.753 if not stage else 1),412*i+j,stage)
def floor_details():
 R0=radius if var!=4 else .49
 for j in range([14,19,22,32,24][var]):
  seed(1991+var+j*95)
  a=R(0,tau)
  origin=vec(a)*R0*R(2.061,4.27)-Z*.009
  for i in range(min(int(R(4,10)),[10,5,3][lod])):
   u=vec(R(0,tau));v=np.cross(Z,u);h=R(.107,.314)*S
   foot=origin+u*R(.012,.128)*S
   w=h*R(.038,.088)
   tip=foot+h*(u*R(.458,.952)+Z*R(.42,1.14))
   mid=mix(foot,tip,.44)+Z*h*.29
   tone=rgb(pick([0x757f31,0x596715,0x526236,0xa2843c,0x8c8234]))
   emit('Grass',[foot-v*w*.53,foot+v*w*.53,mid-v*w,mid+v*w,tip],[(0,1,3),(3,2,0),(2,3,4)],[tone*.35,tone*.35,tone*.78,tone,tone*1.34])
 for j in range(min(15 if not var else 44,[44,22,12][lod])):
  seed(12242+var*71+j)
  origin=vec(R(0,tau))*R0*R(1.669,5.263)
  for i in range(min(int(R(5,22)),[22,8,4][lod])):
   p=origin+vec(R(0,tau))*S*R(.02,.462)+Z*R(-.001,0.)
   angle=R(0,tau);d=vec(angle);u=vec(angle+pi/2)
   h=R(.087,.328)*S
   emit('Litter',[p,p+u*h*.042+d*h*.323+Z*.009,p+d*h],[(0,2,1)],rgb(pick([0x83522e,0xa66c35,0x7d4b27,0xc38442])))
 if var:
  for i in range(4 if var==3 else 3 if var==1 else 2):
   angle=[-1.133,-2.27,-.721,2.98][i]+.38*sin(var*11+i*12.2)
   p=vec(angle)*R0*(3.39+.712*cos(4*i))
   size=S*(.229+.043*sin(i*8))
   cone(p+Z*.196*size,vec(angle+1.425),size,782+i,2,True)
floor_details()
def build_bud():
 # The original close-up candle, resampled for three viewing distances.
 # A single shared mesh is attached at every live shoot tip in the glTF scene.
 r=random.Random(781).uniform
 def axis(t):return pt(.59*t*t,.103*sin(t*2.37),3.62*t)
 def R(t):return .36*(.66+.54*sin(pi*t))*(1-.83*t**6)
 rows=[18,10,6][lod];sides=[12,7,5][lod]
 ts=np.linspace(0,1,rows)
 rod('Candles',[axis(t) for t in ts],[R(t) for t in ts],np.repeat([mix(rgb(0x703117),rgb(0xa4ba45),t) for t in ts],sides,0),sides)
 def grid(m,n):
  t,q=np.mgrid[0:1:complex(m),-1:1:complex(n)]
  return t[...,None],q[...,None]
 def sheet(p,col):
  m,n=p.shape[:2]
  emit('Candles',p,quilt(m,n),col.reshape(-1,3))
 scales=[60,40,18][lod]
 sample=set(np.rint(np.linspace(0,59,scales)).astype(int))
 for j in range(60):
  a=j*2.399963+r(-.045,.045);d=vec(a);w=vec(a+pi*.5);t0=j/60*.93
  span=r(.159,.246)*(1-.29*t0)*[1,1.16,1.53][lod]
  flare=r(.09,.64);curl=r(-.085,.084)
  early=mix(rgb(0x74361d),rgb(0xb64d22),r(0,1))
  col=mix(early,rgb(0xb39c42),t0**1.92)
  rim=mix(rgb(0xd8904d),rgb(0xe0db8a),t0)
  # Keep the source random sequence when micro-hairs are below pixel size.
  for _ in range(10):r(.028,.097);r(-.023,.023)
  if j not in sample:continue
  t,q=grid([8,5,3][lod],[5,3,3][lod])
  b=t0+t*span
  center=np.concatenate([.59*b*b,.103*np.sin(2.37*b),3.62*b],-1)
  width=R(t0)*(.053+.756*np.sin(pi*t**.83)**.73)*[1,1.18,1.45][lod]
  rad=R(t0)*(.55+.606*np.sin(t*pi*.72)+t**3*flare)
  fine=np.cos(q*21+2*t)+.37*np.cos(q*44+t*4)
  p=center+d*(rad+width*(.09*np.exp(-q*q*90)-.29*q*q+.024*fine))+w*(q*width+t**2*curl)
  c=mix(col,rim,np.clip(.33*t+.71*t**5+.63*q**8,0,1))*(.51+.54*t+.055*fine+.088*np.exp(-q*q*66))
  sheet(p,c)
 shoots=set(np.rint(np.linspace(0,40,[41,21,9][lod])).astype(int))
 for j in range(41):
  a=j*2.399963;u=j/40;d=vec(a);w=vec(a+pi/2);o=axis(.75+u*.18)
  g=unit(Z+d*(.12+.24*(1-u))+X*.3)
  length=r(.91,1.69)*(1-.28*u);width=r(.044,.081)*[1,1.35,1.92][lod]
  if j not in shoots:continue
  t,q=grid([6,4,3][lod],[3,3,2][lod]);h=unit(np.cross(g,w))
  p=o+g*t*length+w*q*width*(.005+np.sin(t**.91*pi)**.81)+h*(length*np.sin(t*pi)*.14+width*(.16*q*q+.09*np.exp(-q*q*87))*np.sin(t*pi))
  c=mix(rgb(0x5f7929),rgb(0xc6ce5c),t)*(.94+.123*np.exp(-q*q*98)+.045*np.cos(q*28-t*5))
  sheet(p[:,::-1],c[:,::-1])

build_bud()
g=dict(asset=dict(version='2.0',generator='Lac Viet / Thong Viet V3.2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 n=[768,384,192][lod]
 v,u=np.mgrid[:n,:n]/n
 rg=np.random.default_rng(28173+var)
 def noise(x,y,uv=u):
  return map_coordinates(rg.normal(size=(y,x)),[v*y,uv*x],order=3,mode='grid-wrap')
 drift=u+.021*noise(4,3)+.009*noise(9,7)+.002*noise(29,15)
 cracks=abs(noise(25,8,drift)+.22*noise(41,15,drift))
 # Tiled bark plates and broken transverse seams.
 seams=abs(noise(10,27,drift)+.23*noise(17,31,drift))
 # Periodic, warped Voronoi plates. Shade ridges and lifting edges at two scales.
 def plates(xn,yn):
  from scipy.spatial import cKDTree
  origins=np.mgrid[0:yn,0:xn].reshape(2,-1).T+rg.uniform(.11,.91,(xn*yn,2))
  query=np.stack([(v+.012*noise(9,5))%1*yn,(drift+.009*noise(17,14))%1*xn],2)
  dist,index=cKDTree(origins,boxsize=(yn,xn)).query(query,k=2)
  return dist[:,:,1]-dist[:,:,0],rg.uniform(-.094,.053,xn*yn)[index[:,:,0]]
 gap,plate=plates(18,8)
 tiny,grain=plates(38,19)
 cracks=np.minimum(gap*1.317,.84*cracks+.12*tiny)
 height=np.clip(cracks*2.68,0,1)
 pore=noise(143,26,drift)+.38*noise(66,8,drift)
 lichen=np.clip(noise(7,6)+.56*noise(28,25)+.22*pore-1.19,0,1)
 light=.79+.18*height+.06*noise(16,6,drift)+.039*pore+.03*noise(256,201)+.19*(np.roll(height,2,1)-np.roll(height,-2,1))
 light+=plate+grain*.41-.155*np.exp(-cracks*13)-.111*np.exp(-tiny*18)+.09*np.exp(-abs(gap-.106)*21)
 light-=.06*np.exp(-seams*8)
 light=np.clip(light,.242,1.18)
 if var==0:light=.61+.39*light
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
# Directional wax lines, a central rib and irregular pale stomatal bands.
def pine_tile():
 import io
 from PIL import Image
 h,w=[(256,64),(128,32),(64,16)][lod]
 t,u=np.mgrid[:h,:w]/np.array([h-1,w-1])[:,None,None]
 x=2*u-1
 rib=np.exp(-(x/.108)**2)
 band=np.exp(-((abs(x)-.39)/.107)**2)*(.76+.22*np.cos(109*pi*t+x*4))
 fiber=np.cos(x*29+.43*np.sin(13*t))*.024
 wax=.917+.072*rib+.05*band+fiber-.13*abs(x)**3
 col=np.stack((wax+rib*.051,wax+.024,wax-.037+.095*band),-1)
 im=Image.fromarray(np.uint8(np.clip(col*255,0,255)))
 b=io.BytesIO();im.save(b,'PNG');return b.getvalue()
g['images']=[];g['textures']=[]
for title,packed in [('Vo thong',bark_tile()),('La kim',pine_tile())]:
 while len(data)%4:data.append(0)
 g['textures'].append(dict(source=len(g['images'])))
 g['images'].append(dict(bufferView=len(g['bufferViews']),mimeType='image/png',name=title))
 g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(packed)))
 data.extend(packed)
triangles=0
for name,pieces in groups.items():
 if not pieces:continue
 P,F,C,N=zip(*pieces)
 i=len(g['meshes'])
 if name=='Candles':
  for k,mat in enumerate(buds):
   g['scenes'][0]['nodes'].append(len(g['nodes']))
   g['nodes'].append(dict(mesh=i,name='Candles',matrix=mat))
  g['extras']=dict(buds=len(buds),scalesPerBud=[60,40,18][lod],shootsPerBud=[41,21,9][lod],revision='3.2')
 else:
  g['scenes'][0]['nodes'].append(len(g['nodes']))
  g['nodes'].append(dict(mesh=i,name=name))
 offsets=np.cumsum([0]+list(map(len,P)))
 f=np.concatenate([x+o for x,o in zip(F,offsets)]).ravel()
 pos=np.vstack(P)[:,[0,2,1]];pos[:,2]*=-1
 col=np.vstack(C)
 nor=np.vstack(N)[:,[0,2,1]];nor[:,2]*=-1
 nor[np.linalg.norm(nor,axis=1)<.01]=[0,1,0]
 if name=='Leaves':
  col*=1.042
  col*=np.clip(1+nor[:,1:2]*.045,.92,1.08)

 colors=np.clip(np.rint((np.clip(col/255,0,1)**2.2)*255),0,255)
 attrs=dict(POSITION=acc(pos,'<f4','VEC3',5126,bounds=True),NORMAL=acc(norm(nor),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((colors,np.full(len(colors),255))),'u1','VEC4',5121,True))
 index=acc(f,'<u4','SCALAR',5125) if len(pos)>65535 else acc(f,'<u2','SCALAR',5123)
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if name=='Cones':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.64
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .93
 if name in uvs:
  texcoords=np.vstack(uvs[name])
  attrs['TEXCOORD_0']=acc(np.rint(texcoords*65535),'<u2','VEC2',5123,True) if name=='Leaves' else acc(texcoords,'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':int(name=='Leaves')}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=i)]))
 triangles+=len(f)//3*(len(buds) if name=='Candles' else 1)
 print(name,len(f)//3,np.round(pos.min(0),1),np.round(pos.max(0),1))
while len(data)%4:data.append(0)
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
pathlib.Path('patch/thu-vien-3d/tep/'+stem+('' if lod==0 else '-lod'+str(lod))+'.glb').write_bytes(glb)
print('triangles',triangles,'size',len(glb))
