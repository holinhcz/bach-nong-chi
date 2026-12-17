"""Orchard trees of Vietnam. Metres, z up. python3 orchard.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
model,lod=map(int,sys.argv[1:3])
habit,var=divmod(model,3)
if model not in range(9) or lod not in range(3):raise SystemExit('python orchard.py [0..8] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['xoai-cat', 'mit-dai', 'buoi-da-xanh', 'xoai-cat-con', 'mit-dai-con', 'buoi-da-xanh-con', 'xoai-cat-nghieng', 'mit-dai-nghieng', 'buoi-da-xanh-nghieng']
stem=ids[model];dry=var==2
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
 if name in ("Leaves","Trunk") or (name=="Roots" and lod<2):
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
def mix(a,b,t):return a*(1-t)+b*t
def quilt(r,n):
 off=np.arange((r-1)*n)
 off=off[off%n<n-1]
 return np.stack([off,off+1,off+n,off+1,off+n+1,off+n],1).reshape(-1,3)
def wood(P,W,name='Roots',n=9):
 # Keep original attachment points while inserting smooth sections between them.
 P=np.array(P);W=np.array(W)
 m=max(3,[n,round(n*.64),round(n*.37)][lod])
 roots=name=='Roots'
 d=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()]
 if lod==0 and len(P)>4:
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
  D[:,:,2]*=1.19-.54*t
  wave+=.112*np.cos(a*3+6*t)+.041*np.sin(5*a+t*7.3)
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
  C=mix(C,rgb(0x5a6931),patch[:,:,None]*np.maximum(N[:,:,2:],0)**1.7*(.63 if roots else .43))
 C*=np.clip(.68+1.17*V[:,:,2:],.41,1)
 uv=np.stack([np.broadcast_to(a/tau,(K,m+1)),np.broadcast_to(d[:,None]/max(.74,3.92*W[0]),(K,m+1))],-1)
 emit(name,V,quilt(K,m+1),C.reshape(-1,3),N,uv)
from scipy.interpolate import PchipInterpolator,CubicSpline
H=[4.18,5.48,2.92][var]
r=[.21,.227,.128][var]
idx=var
aged=var==0
S=[.87,.93,.69][var]
bark=rgb([0x69513d,0x776044,0x795a3a][var])
profile=[
 [(0,0),(-.133,.028),(.018,.096),(.28,.07),(.38,-.22),(.61,-.32)],
 [(0,0),(.076,.049),(-.04,.087),(-.117,.01),(.026,-.11),(.121,-.09)],
 [(0,0),(.065,-.035),(-.06,-.08),(-.17,.04),(-.25,.06),(-.179,.13)]][var]
if habit==1:
 H,r,S=[(1.074,.019,.379),(1.213,.022,.371),(.863,.017,.327)][var]
 aged=False
 bark=rgb([0x817443,0x958257,0x718044][var])
 profile=[[(0,0),(.014,.016),(.028,.006),(.011,-.012),(-.027,.017),(-.014,.008)],
          [(0,0),(-.008,.01),(-.021,.016),(-.014,.002),(.009,-.016),(.017,-.005)],
          [(0,0),(.022,.018),(.009,-.005),(-.021,-.006),(.015,.011),(.052,.019)]][var]
elif habit==2:
 H,r,S=[(3.26,.265,.925),(4.21,.267,.925),(2.5,.161,.74)][var]
 aged=True
 profile=[[(0,0),(.25,.045),(.73,.095),(1.31,-.11),(1.64,-.19),(2.01,-.23)],
          [(0,0),(-.29,.04),(-.83,-.011),(-1.17,.14),(-1.19,.25),(-1.48,.36)],
          [(0,0),(.139,.037),(.378,.114),(.75,.04),(1.07,-.046),(1.31,-.12)]][var]
curve=CubicSpline(np.linspace(0,1,len(profile)),profile,bc_type='natural')
seed(8242+var+habit*426)
nr=[7,6,5][var]+[0,-1,1][habit]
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
  rise=max(.009 if habit==1 else .082,rad(fork)*1.62)
  if abs(z-H*fork)>3.2*rise:continue
  collar=np.exp(-((z-H*fork-.58*rise)/(rise*1.18))**2)
  f+=.105*collar*np.exp((np.cos(a-radians(az))-1)*4.65)
 return f,furrow

def rootwood(R0):
 # A few broad roots bear the lean. Smaller forks sink into the bank before tapering.
 for j,(a,length,twist) in enumerate(roots):
  seed(379+var*277+19*j)
  D=vec(a);side=vec(a+pi/2)
  load=.85-.16*cos(a) if aged else (.68 if habit==1 else 1)
  if habit!=1:
   load*=1+.16*sin(j*2.34+var)-.11*cos(a+var)
   a+=.066*sin(j*4.1+var)
  span=R0*length*[5.14,4.54,4.95][var]*load
  depth=R(.85,1.19)
  weight=R(.74,1.114)*load
  curve1=R(-.48,.49)
  if habit==1:weight*=1.48;span*=.99+.12*cos(5*a)
  points=[]
  heights=[(.015,1.81),(.15,1.14),(.286,.65),(.41,.321),(.55,.085),(.68,-.048),(.788,-.113),(.913,-.315),(1.04,-.59)]
  for f,h in heights:
   drift=(.57*sin(6.6*f)+.21*sin(14*f+j))*f*twist+curve1*f*f
   z=R0*(h*depth+.079*sin(12*f+a)*f)
   if habit==1:z-=R0*(.045+.63*f)
   points.append(axis(max(0,z)/H)+D*span*f+side*R0*drift+Z*min(z,0))
  W=R0*weight*np.array([.598,.625,.524,.419,.324,.264,.191,.132,.076])
  keep=[[0,1,2,3,4,5,6,7,8],[0,2,3,4,6,7,8],[0,3,5,8]][lod]
  wood(np.array(points)[keep],W[keep],'Roots',11)
  if lod==2 or habit==1:continue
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

from fork_skin import TreeSkin,ring_uv
limb_nodes=[]

def joined():
 tree=TreeSkin(lod)
 m=([16,10,7] if habit==1 else [44 if var else 38,22,12])[lod]
 a=np.arange(m)*tau/m
 D=np.stack([np.cos(a),np.sin(a),a*0],1)
 heights=np.unique(np.r_[np.linspace(-.042,r*2.1,[8,5,3][lod]),np.linspace(0,H,[82,58,41][lod]),np.linspace(.94*H,H,8)])
 if habit==1:heights=np.unique(np.r_[-.009,.008,.021,np.linspace(.04,H,[54,36,23][lod])])
 V=[];C=[]
 for z in heights:
  t=max(0,z/H)
  f,F=shape(a,z)
  col=woodcolor(a,z,F,t)
  # Sink the old branch eyes directly into the stem skin.
  for az,b,h in [] if habit==1 else [(-1.34,.222,.34 if aged else .152),(-2.55,.412,.18),(-.97,.504,.13),(.81,.132,.231)]:
   # Wound wood spreads around an oblique, tapering stub, following the grain.
   yy=(z-H*b)/(2.5*r*h)
   xx=np.sin(a-az-.064*sin(z*7)+.11*yy*h)/(.84*h)
   dist=np.hypot(xx*(1+.23*np.tanh(yy)),yy+.18*xx)
   dist*=1+.118*np.sin(a*13+z*8)+.074*np.sin(a*21-z*17)
   rim=np.exp(-((dist-1)/.36)**2)*(np.cos(a-az)>0)
   eye=np.exp(-(dist/.63)**2)*(np.cos(a-az)>0)
   f+=.057*rim-.038*eye
   col*=1+.112*rim[:,None]-.255*eye[:,None]
  if habit==1:
   # Small raised nodes and stipule scars below each growth flush.
   for i,ht in enumerate([.096,.178,.266,.352,.509,.604,.745,.819,.861]):
    side=np.exp((np.cos(a-2.4*i)-1)*6.8)
    knot=np.exp(-((t-ht+.002*np.sin(a+3*i))/.0059)**2)
    f+=knot*(.05+.089*side)
    col*=1+knot[:,None]*(.128-.351*side[:,None])
   col=mix(col,rgb(0x81983b),.79*t**3)
  V.append(axis(z/H)+D*f[:,None]*rad(t))
  C.append(col)
 uv=ring_uv(np.array([axis(z/H) for z in heights]),m,r)
 uv[:,:,1]=heights[:,None]*.374
 tree.patch(np.array(V),np.array(C),uv,limb_nodes)
 v,f,c,n,u,meta=tree.bake()
 emit('Trunk',v,f,c,n,u)
 return meta
def quality(a,b,c):return (a,b,c)[lod]
# Low wide mango, upright jackfruit with a long leader, rounded low citrus.
rootwood(r)
limbs=[];sprays=[];branchinfo=[]
count=[[13,14,12],[4,5,6],[14,13,12]][habit][var]
for j in range(count):
 seed(9042+habit*371+var*101+j*13)
 f=j/(count-1)
 t=[.235,.293,.209][var]+f*[.698,.65,.74][var]+R(-.014,.014)
 a=2.398*j+[3.43,.16,-.59][var]+R(-.27,.26)
 reach=[2.54,1.69,1.54][var]*(1-.69*f**2.39)*R(.88,1.15)
 lift=[1.08,1.16,.93][var]*(1-.42*f)+R(-.29,.31)
 if habit==1:
  t=[[.363,.414,.667,.706],[.306,.423,.539,.662,.758],[.25,.331,.465,.565,.657,.758]][var][j]
  if var==2:t=[.218,.306,.471,.529,.698,.811][j]
  a=[[-.26,2.64,-2.07,.85],[-2.7,.17,2.07,-1.31,.53],[.47,-2.62,-1.13,2.15,-.33,-2.15]][var][j]
  reach=[.313,.243,.285][var]*(1-.43*f)*R(.85,1.075)
  lift=[.199,.179,.226][var]*R(.72,1.14)
  if var==2:
   reach*=[1.22,.91,.71,1.16,.86,.66][j]
   lift*=[.61,.86,1.16,.92,1.06,.73][j]
   a+=[-.29,.22,.31,-.49,.38,-.28][j]
   if j==3:a=2.35
  if var==1:
   t=[.234,.372,.495,.646,.742][j]
   if j==3:a=-2.09
   reach*=1+.19*sin(j*1.58+.36)
 elif habit==2:
  t=.252+.675*f+R(-.009,.009)
  a+=[-.52,.55,.73][var]
  alignment=cos(a)*(-1 if var==1 else 1)
  reach*=(1.155+.28*alignment)
  lift=lift*.76+.155-.31*alignment+.25*sin(3*j)
 limbs.append((t,degrees(a),reach,t*H+lift,.11))
for j,(t,az,reach,high,_) in enumerate(limbs):
 seed(147+habit*363+101*j+var*17)
 a=radians(az);d=vec(a);s=vec(a+pi*.5)
 start=axis(t)
 w=min(rad(t)*.65,r*reach/[2.42,1.82,1.49][var]*.61)
 if habit==1:w=rad(t)*.493
 drift=R(-.18,.18)
 P=[]
 for q in np.linspace(0,1,11):
  v=reach*(.74*q+.26*q**1.64)
  rise=(high-start[2])*(q+.29*sin(pi*q))+.082*sin(q*7.8+.7*j)*q
  if habit==1:rise=(high-start[2])*(q**1.7+.116*sin(pi*q)+.062*sin(q*2*pi+j)*sin(pi*q))
  bend=reach*(drift*sin(3.33*q)+.05*sin(q*7+j)*q)
  if habit==1:
   bend+=reach*sin(pi*q)*(.067*sin(4.3*q+j)+.065*cos(j*1.3))
   if var and j in (2,3):bend*=.49
   rise+=.021*sin(pi*q)*cos(j+1.7*q)
  if var==1 and habit!=1:
   # Broaden the arc where a low lateral leaves the jackfruit trunk.
   rise+=.047*sin(pi*q)*exp(-5*q)*cos(j*.67)
  P.append(start+d*v+Z*rise+s*bend)
 widths=w*np.array([1,.98,.93,.84,.76,.667,.55,.41,.321,.208,.124])
 if habit==1:widths=np.linspace(w,.00195,11)*(1+.071*np.sin(np.linspace(0,4*pi,11)+j))
 children=[];limb_nodes.append((P,widths,bark,children,False))
 if habit==1:
  # Last flush on each lateral starts at its actual branch tip.
  for k in ([6,10] if j in [0,1] and var!=0 else [10]):
   angle=a+(1.57 if k==6 else R(-.24,.24))
   end=P[k];up=R(.051,.115);length=R(.083,.166)
   path=[end+vec(angle)*q*length+Z*(up*q-(.016+.006*sin(j*2))*sin(pi*q))+vec(angle+pi*.5)*.024*cos(j)*sin(pi*q) for q in np.linspace(0,1,6)]
   children.append((path,np.linspace(widths[k]*(.61 if k==6 else 1),.00113,6),rgb(0x8b963a),[],k==10))
   branchinfo.append((j,k,angle))
  continue
 for k in range(4,11):
  orient=a+(-1 if (k+j)%2 else 1)*R(.72,1.38) if k<10 else a+R(-.37,.37)
  side=vec(orient)
  reach2=R(.71,1.18)*[.898,.745,.695][var]*(1-.22*t)
  if habit==1:reach2*=.64
  if habit==2:reach2*=1.083
  up=R(.22,.84)*S+(.17 if k in (4,5) else 0)
  if k==10:up*=.42
  if habit==2 and k>=8:up-=.18
  if habit==1:up+=.074
  end=P[k]
  path=[end+side*reach2*q+d*reach2*.14*sin(pi*q)+Z*(up*q+.077*sin(4.1*q)) for q in np.linspace(0,1,6)]
  w2=min(r*.184,widths[k]*.73)
  twigs=[]
  children.append((path,w2*np.array([1,.83,.68,.45,.29,.20]),bark*1.07,twigs,k==10))
  branchinfo.append((j,k,orient))
  for h in range(4):
   root=path[h+2]
   direction=orient+(.04 if h==3 else [1.34,-1.25,1.69][h]*(-1 if j%2 else 1))+R(-.44,.44)
   length=R(.34,.72)*S
   dz=R(.04,.51)*S
   if h==1 and k>7:dz-=.24
   if k==4 or j>count-4:dz+=.14
   if h==3:dz*=.73
   if var==2:
    length*=1+.16*sin(3*j+.7*k+h)+(.13*cos(a) if habit==2 else 0)
    dz+=.103*cos(1.7*j+k*.84)+(-.106 if habit==2 and k>=8 else 0)
   paths=np.array([root+vec(direction)*q*length+Z*(dz*q+.065*sin(pi*q))+side*.048*sin(q*3) for q in np.linspace(0,1,[7,4,3][lod])])
   sprays.append((paths,direction,j,k,h))
   if lod<2:
    twigs.append((paths,np.linspace(min(.013*S,w2*.39),.0029*S,len(paths)),rgb(0x7c6238),[],h==3))
woodmeta=joined()
vertices=groups['Trunk'][0][0]
def getAxis(desc):
 off,num,n=desc
 return vertices[off:off+num*n].reshape(num,n,3).mean(1)
sockets=[getAxis(a) for a in woodmeta['sockets']]
assert len(sockets)==len(branchinfo)
if lod<2:assert len(woodmeta['shoots'])==len(sprays)
# Peduncles are anchored to the final, smoothed wood. Measurements in metres.
from fork_skin import tube
fruits=[];blockers=[];serial=0
def stemwood(path,widths,tone):
 n=quality(7,5,3)
 path=np.asarray(path)
 grid=tube(path,np.array(widths),n)
 cols=np.array(tone)*(1+.11*np.cos(tau*np.arange(n)/n))[:,None]
 v=grid.reshape(-1,3)
 f=rings(len(grid),n).tolist()
 for j in range(1,n-1):
  f.extend([[0,j+1,j],[len(v)-n,len(v)-n+j,len(v)-n+j+1]])
 emit('Peduncle',v,f,np.tile(cols,(len(grid),1)))
def fruit(top,down,size,az,ripe):
 global serial
 serial+=1
 z=unit(down);x=unit(vec(az)-z*(vec(az)@z));y=np.cross(z,x)
 m=quality([21,47,32][var],[12,25,17][var],[7,12,9][var])
 n=quality([16,37,23][var],[9,19,12][var],[5,7,7][var])
 h=size*[.216,.48,.248][var]
 w=size*[.065,.158,.12][var]
 phase=serial*2.39996+.71*model
 if var==0:
  h*=.986+.041*sin(phase);w*=.982+.044*cos(phase)
 if var==1:
  w*=.954+.066*cos(phase);h*=.979+.047*sin(phase+.41)
 if var==2:
  h*=.978+.103*sin(phase+.58);w*=.955+.048*cos(phase)
 waist=top+z*h*.5
 blockers.append((waist,w,h,z))
 fruits.append([*map(float,waist[[0,2,1]]*[1,1,-1]),float(h)])
 t=np.arange(1,n)[:,None]/n
 a=np.arange(m)[None,:]*tau/m
 if var==1:
  # Stagger the pores, twist the longitudinal rows and vary pitch at the poles.
  jitter=np.random.default_rng(568+serial)
  u=t
  t=t+.032*np.sin(2*pi*t)*(-1)+(.116/n)*jitter.uniform(-1,1,(n-1,m))
  a=a+(.42*np.sin(5*u+phase)+.16*np.cos(a*4+phase+6*u)+.28*(np.arange(1,n)[:,None]%2)+jitter.uniform(-.177,.177,(n-1,m)))*tau/m
 b=.5-.5*np.cos(t*pi)
 D=x*np.cos(a)[:,:,None]+y*np.sin(a)[:,:,None]
 if var==0:
  # Mango shoulder, flattened stone, beak and blush on one cheek.
  radius=w*np.sin(pi*t)**.88*(1.16-.38*b)*(1+.036*np.cos(2*a+.3))
  curve=x*w*(-(.16+.057*cos(phase))*np.sin(pi*b)+.55*b**4)
  D=D-y*.186*np.sin(a)[:,:,None]
  lift=h*(b-.044*np.cos(a)*np.sin(pi*b*1.6)*(1-b))
  blush=np.clip(.33+.81*np.cos(a-1.3)+.81*(1-b),0,1)
  hue=mix(rgb(0x508433),rgb(0xfbb332),ripe)
  C=mix(hue,rgb(0xee7625),blush[:,:,None]*max(0,ripe-.46)*.67)
  C=mix(C,rgb(0x648737),(.67*(1-b)**4)[:,:,None])
  C=mix(C,rgb(0xd65e2e),(.35*ripe**2*np.exp(2.1*(np.cos(a+phase)-1)-((b-.31)/.30)**2))[:,:,None])
  C*=1+.034*np.sin(a*6+phase+b*13)[:,:,None]
  V=top+curve[:,None,:]+z*lift[:,:,None]+D*radius[:,:,None]
  end=top+z*h+x*w*.55
 elif var==1:
  swell=.13*sin(phase)
  radius=w*np.sin(t*pi)**(.664+.074*cos(phase))*(.902+.101*b+swell*(b-.5))
  radius*=1+.057*np.sin(3*a+3*b+phase)+.019*np.cos(7*a+8*b)+.037*np.sin(a+phase)*np.cos(6*b)
  V=top+z*h*b[:,:,None]+radius[:,:,None]*D+x*w*.15*np.sin(5*b)[:,:,None]
  end=top+z*h+x*w*.15*sin(5)
  patch=np.sin(3*a+5*b+phase)*.085+.088*np.cos(7*a-8*b)*np.sin(3*a+14*b)
  mature=np.clip(.064+.85*ripe+patch+.16*b,0,1)
  C=mix(rgb(0x42712e),rgb(0xc7a536),mature[:,:,None])
  C=mix(C,rgb(0x8e612f),(.56*np.exp(-b*10)+.21*b**10)[:,:,None])
 else:
  # Flattened blossom end, asymmetric shoulders and a short tapered neck.
  neck=.38+.15*sin(phase+.54)
  radius=w*np.sin(pi*t)**(.956+.072*cos(phase))*(1.016+.106*b-neck*(1-b)**3.4)
  radius=radius*(1+.013*np.cos(7*a+2*b)+.026*np.sin(2*a+phase)*np.sin(pi*b))
  neckHeight=.067+.032*cos(phase)
  axisDist=b+neckHeight*(1-np.exp(-12*b))*(1-b)**2-.056*b**12
  V=top+z*h*axisDist[:,:,None]+D*radius[:,:,None]+x*w*.046*np.sin(pi*b)[:,:,None]
  end=top+z*h*.944
  pigment=np.clip(ripe+.086*np.sin(a*3+phase+6*b)+.047*np.cos(9*a-18*b)+.086*b,0,1)
  C=mix(rgb(0x3b812d),rgb(0xa4b341),pigment[:,:,None])
  C=mix(C,rgb(0x5d7033),(.32*np.exp(-b*15)+.51*b**15)[:,:,None])
 rng=np.random.default_rng(4819+serial)
 C=C*(1.05-.15*b+.03*rng.normal(size=V.shape[:2]))[:,:,None]
 V=V.reshape(-1,3);C=C.reshape(-1,3)
 F=rings(n-1,m)
 if var==1 and lod<2:
  # Each spine is seated in its own irregular, shared-edge polygon.
  # Map a jittered spherical Voronoi tessellation onto the lobed fruit.
  from scipy.spatial import SphericalVoronoi
  sites=quality(1184,271,80)
  k=np.arange(sites)
  vaxis=2*k/(sites-1)-1
  theta=2.39996323*k+phase
  radial=np.sqrt(np.maximum(0,1-vaxis*vaxis))
  raw=np.column_stack([radial*np.cos(theta),radial*np.sin(theta),vaxis])
  raw[1:-1]+=rng.uniform(-.833,.833,(sites-2,3))/sqrt(sites)
  raw=norm(raw)
  net=SphericalVoronoi(raw)
  net.sort_vertices_of_regions()
  corners=net.vertices
  ix=np.concatenate(net.regions)
  tail=np.cumsum([len(q) for q in net.regions])
  iy=np.roll(ix,-1);iy[tail-1]=ix[np.r_[0,tail[:-1]]]
  owner=np.repeat(k,np.diff(np.r_[0,tail]))
  # Bias tips towards cell centroids, preventing overhangs at smaller cells.
  centres=norm(np.add.reduceat(corners[ix],np.r_[0,tail[:-1]],axis=0))
  raw[1:-1]=norm(.49*raw[1:-1]+.51*centres[1:-1])
  vectors=np.vstack([corners,raw])
  a=np.arctan2(vectors[:,1],vectors[:,0])
  b=(vectors[:,2]+1)*.5
  radius=w*np.maximum(0,1-vectors[:,2]**2)**(.332+.037*cos(phase))*(.902+.101*b+.13*sin(phase)*(b-.5))
  radius*=1+.057*np.sin(3*a+3*b+phase)+.019*np.cos(7*a+8*b)+.037*np.sin(a+phase)*np.cos(6*b)
  direction=x*np.cos(a[:,None])+y*np.sin(a[:,None])
  V=top+z*h*b[:,None]+radius[:,None]*direction+x*w*.15*np.sin(5*b[:,None])
  axisNormal=norm(direction*np.sqrt(np.maximum(0,1-vectors[:,2:]**2))+z*vectors[:,2:]*(w*2/h))
  zone=b[len(corners):]
  scale=(.34+.79*np.sin(pi*zone)**.65)*rng.uniform(.71,1.31,sites)
  scale[[0,-1]]=0
  V[len(corners):]+=axisNormal[len(corners):]*size*quality(.0078,.0052,.003)*scale[:,None]
  patch=.108*np.sin(3*a+5*b+phase)+.099*np.cos(7*a-8*b)*np.sin(3*a+14*b)
  mature=np.clip(.058+.87*ripe+patch+.146*b,0,1)
  C=mix(rgb(0x447430),rgb(0xbf9d32),mature[:,None])
  C=mix(C,rgb(0x95602a),(.54*np.exp(-b*10)+.19*b**10)[:,None])
  C[:len(corners)]*=rng.uniform(.64,.89,(len(corners),1))
  C[len(corners):]*=rng.uniform(.97,1.38,(sites,1))*[1.12,1,.81]
  F=np.stack([ix,iy,owner+len(corners)],1)
  flip=np.sum(np.cross(corners[ix],corners[iy])*raw[owner],axis=1)<0
  F[flip]=F[flip][:,[1,0,2]]
  emit('Fruit',V,F,C)
 else:
  u=len(V);last=(n-2)*m
  F=np.vstack([F,[[u,(i+1)%m,i] for i in range(m)],[[u+1,last+i,last+(i+1)%m] for i in range(m)]])
  emit('Fruit',np.vstack([V,top,end]),F,np.vstack([C,rgb(0x718234),C[last]*.64]))
 # Fleshy calyx lobes and dry stigma on the blossom end.
 if lod<2:
  rad0=[.011,.028,.019][var]*size
  stemwood([top-z*rad0*.55,top+z*rad0*.21,top+z*rad0*.58],[rad0*.52,rad0,rad0*.66],rgb(0x67812b))
  if var!=1:
   for k in range(5):
    d=x*cos(k*tau/5)+y*sin(k*tau/5);side=np.cross(z,d)
    o=top+z*rad0*.23
    emit('Calyx',[o,o+rad0*(d+.47*side),o+rad0*(d-.47*side),o+rad0*(1.54*d+.53*z),o+rad0*(d-.16*z)],[(0,1,4),(2,0,4),(1,3,4),(3,2,4)],rgb(0x597027))
  stemwood([end-z*.003,end+z*.001,end+z*.002],[.004*size,.0034*size,.001*size],rgb(0x744523))
def pendant(anchor,az,reach,drop,w):
 # Branch-specific clearance offsets in metres, shared across LODs.
 clearances=[{33:(-.064,-.039,-.019),42:(.032,-.029,-.044)},
             {4:(-.031,.055,-.016)},
             {0:(-.015,-.004,-.053),5:(-.024,-.046,-.014),12:(-.096,-.014,.011),18:(.067,-.100,.052)}]
 shift=np.array(clearances[var].get(serial,(0.,0.,0.))) if not habit and w>.005 else np.zeros(3)
 if model==2 and serial==16:shift=pt(-.0173,.0452,-.027)
 if model==6 and serial==69 and w<.005:shift=pt(-.0057,.0176,-.030)
 if var==0:
  phase=serial*2.4+az
  drop*=1+.148*sin(phase)
  az+=.091*cos(phase)
 end=anchor+vec(az)*reach-Z*drop+shift
 P=[anchor,anchor+vec(az)*reach*.49-Z*drop*.21,anchor+vec(az)*reach*.88-Z*drop*.56,end]
 P[1]+=shift*.36;P[2]+=shift*.81
 if var==0:
  sway=vec(az+pi/2)*sin(phase+.43)*min(.029,reach*.198)
  P[1]+=sway*.72;P[2]+=sway
  P[1]+=Z*drop*.053*cos(phase)
  if not lod:
   P=list(CubicSpline(np.arange(4),P)(np.linspace(0,3,7)))
 # Sink both caps into the adjoining stem and fruit, even in the coarse mesh.
 P[0]=anchor-unit(P[1]-anchor)*w*.58
 P[-1]=end-Z*min(.014,w*1.45)
 if lod==2:P=[P[0],P[2],P[-1]]
 stemwood(P,np.linspace(w,w*.67,len(P)),rgb([0x947530,0x73762c,0x637728][var]))
 return end
if habit==1:pass
elif habit==2:
 # Fruit clusters on distinct bearing shoots. Keep the same bearing sites in all LODs.
 skip={4:{2},5:{41},6:{60,67},7:{2,6,7,13},8:{46,51,60}}.get(model,set())
 if var==1:
  sites=[(.28,-1.46,.61),(.414,-.13,.52),(.531,-2.71,.47)] if habit==1 else [
    (.226,-1.47,.94),(.29,-2.8,1.01),(.371,-.32,.88),(.45,-1.82,1.06),
    (.485,.92,.85),(.578,-2.72,.95),(.642,-1.02,.834),(.761,-.31,.789)]
  for j,(t,az,size) in enumerate(sites):
   if j in skip:continue
   top=pendant(axis(t),az,rad(t)*1.29+.184*size,.109*size,.029*size)
   fruit(top,-Z+vec(az)*.21,size,az,.18+j*.071)
  if habit==2:
   for j in range(7):
    if j+8 in skip:continue
    a=radians(limbs[j][1]);anchor=limb_nodes[j][0][6]
    top=pendant(anchor,a,.134,.201,.024)
    fruit(top,-Z+vec(a)*.141,.84,a,.56)
 else:
  for ix,(j,k,a) in enumerate(branchinfo):
   if ix in skip or j>count-3 or k not in ((10,) if habit==1 else (6,8,10)):continue
   seed(8183+ix*789+model)
   root=sockets[ix][-1]
   az=a+R(-.361,.361)
   size=R(.65,.85) if habit==1 else R(.83,1.11)
   if not var:
    pivot=pendant(root,az,R(.098,.203),R(.129,.253),.0068)
    num=pick([1,1,2]) if habit==1 else pick([1,2,2,3,3])
    for k1 in range(num):
     angle=az+pi/2+tau*k1/num
     top=pendant(pivot,angle,.112 if num>1 else .035,R(.088,.24),.0043)
     fruit(top,-Z+vec(angle)*.128,size*R(.84,1.09),angle+.68,R(.068,.45) if habit==1 else R(.32,.981))
   else:
    top=pendant(root,az,R(.083,.17),R(.109,.21),.009)
    fruit(top,-Z+vec(az)*.115,size,az,R(.045,.72))
elif var==1:
 # Cauliflory along the trunk at staggered heights.
 for j,(t,az,size) in enumerate([(.241,-1.82,.99),(.31,-.29,1.09),(.39,-2.83,.87),(.49,-1.19,.95),(.575,.94,.71),(.692,-2.14,.74)]):
  top=pendant(axis(t),az,rad(t)*1.22+.139*size+[0,0,0,.067,.146,.093][j],.115*size,.028*size)
  fruit(top,-Z+vec(az)*.246,size,az,j*.164)
 for j in [0,1,3]:
  a=radians(limbs[j][1]);anchor=limb_nodes[j][0][6]
  top=pendant(anchor,a,.08,.203,.023)
  fruit(top,-Z+vec(a)*.14,.81,a,.39)
else:
 for ix,(j,k,a) in enumerate(branchinfo):
  seed(913+ix*33+var)
  if k not in (6,8,10) or j>count-3 or (k!=10 and R(0,1)<.21):continue
  root=sockets[ix][-1]
  az=atan2(root[1],root[0])+R(-.48,.48)
  size=R(.81,1.16)
  if var==0:
   pivot=pendant(root,az,R(.084,.185)+(.095 if 32<=serial<=33 or 40<=serial<=42 else 0),R(.136,.297)+(.095 if 32<=serial<=33 or 40<=serial<=42 else 0),.0068)
   num=pick([1,2,2,3])
   for k1 in range(num):
    angle=az+pi/2+tau*k1/num
    top=pendant(pivot,angle,.112 if num>1 else .035,R(.088,.24),.0043)
    fruit(top,-Z+vec(angle)*.128,size*R(.84,1.09),angle+.68,R(.068,.981))
  else:
   reach,fall=R(.048,.129),R(.065,.149)
   # Keep a window between overlapping sprays on the lower and upper scaffolds.
   delta={0:(.115,.032),5:(.024,.212),12:(.122,.07),17:(.091,.103),18:(.145,.137),19:(0.,.02)}
   out,lower=delta.get(serial,(0,0))
   top=pendant(root,az,reach+out,fall+lower,.009)
   fruit(top,-Z+vec(az)*.115,size,az,R(.046,.73))
focus=sorted(range(len(fruits)),key=lambda i:-fruits[i][2]+.18*fruits[i][1])[:4] if habit else [[8,16,1,22],[0,3,6,7,8],[11,6,1,9,14]][var]
if habit:
 # Put the most visible cluster first and avoid revisiting its neighbours.
 order=sorted(range(len(fruits)),key=lambda i:-fruits[i][2]+.18*fruits[i][1])
 focus=[]
 for i in order:
  if all(dist(fruits[i][:3],fruits[j][:3])>.385 for j in focus):focus.append(i)
  if len(focus)==4:break
leafCount=0
def foliage(path,angle,serial):
 global leafCount
 gen=np.random.default_rng(12917+habit*812+serial*117+var)
 D=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
 count=int(gen.integers(13,20)) if habit!=1 else [9,6,7][var]
 t=np.linspace(.032,.993,count)[:,None]**.78
 t=np.clip(t+gen.uniform(-.024,.024,t.shape),.01,1.)
 pivot=np.column_stack([np.interp(t.ravel()*D[-1],D,path[:,k]) for k in range(3)])
 turn=angle+np.arange(count)[:,None]*2.4+gen.uniform(-.43,.43,t.shape)
 d=np.hstack([np.cos(turn),np.sin(turn),turn*0])
 side=np.cross(Z,d)
 juvenile=(serial%8==0 and var==0) or serial%16==4
 length=gen.uniform(.86,1.25,t.shape)*[.336,.251,.211][var]*(1-.34*t**7)
 if habit==1:
  juvenile=serial in (0,3) or serial==len(sockets)
  length*=[.759,.672,.61][var]*(.76 if juvenile else 1)
 width=length*gen.uniform(.88,1.1,t.shape)*[.134,.246,.254][var]
 y=gen.uniform(-.8,.22,t.shape)+t**3*.67
 if var==0:y-=.28
 if habit==1:
  y=gen.uniform(-.57,.04,t.shape)+.66*t**2
  if var==0:y-=.52 if juvenile else .314
  if serial==len(sockets):y+=.26
  if var==1 and juvenile:y+=.48*t**4
  if var==2:y+=.19*np.sin(turn*2.11)
  if var==0:y-=.162*np.sin(t*pi+angle)
 tip=norm(d+Z*y+.37*vec(angle))
 across=norm(np.cross(Z,tip))
 perp=norm(np.cross(tip,across))
 roll=gen.uniform(-.84,.84,t.shape)
 twist=gen.uniform(-.72,.72,t.shape)
 arch=gen.uniform(.13,.261,t.shape)*[1,.69,.57][var]
 camber=gen.uniform(.09,.26,t.shape)
 hue=mix(rgb([0x254f29,0x24542e,0x275520][var]),rgb([0x78983c,0x759534,0x85ac30][var]),gen.uniform(.08,.84,t.shape))
 hue=mix(hue,rgb(0x9bb950),t**6*.72)
 if habit==1:hue=mix(hue,rgb(0xa1bd45),.128)
 if juvenile:hue=mix(hue,rgb([0xbb652e,0xa4bf50,0xc4ce48][var]),t**2*.78)
 if juvenile:
  if var==0:
   copper=mix(rgb(0x9f4d2b),rgb(0xe09d49),gen.uniform(.0,1.,t.shape))
   hue=mix(hue,copper,np.clip((t-.22)*1.14+.14*np.sin(turn),0,.85))
   hue=mix(hue,rgb(0x86943b),.28*(1-t))
   arch*=1+.21*np.cos(turn)
  if var==1:
   camber+=.51*t**3
   width*=1-.187*t**4
   hue=mix(hue,rgb(0xc1c965),.52*t**3)
   twist+=.21*t
 hue*=.806+.246*min(1,pivot[-1,2]/H)+.061*cos(angle)
 hue*=gen.uniform(.83,1.08,t.shape)
 variant=gen.integers(0,3,t.shape)
 keep=np.ones(count,bool)
 if habit!=1 and lod==1:
  keep[(np.arange(count)+serial)%5<2]=False
  width*=1.27;length*=1.18
 if lod==2 and habit!=1:
  keep[(np.arange(count)+serial)%3!=0]=False
  length*=1.38;width*=1.68
 fs=[0,.225,.483,.747,1] if not lod else [0,.48,1] if lod==1 else [0,1]
 edges=[-1,0,1] if not lod else [-1,1]
 V=[];C=[];N=[];UV=[]
 if habit==1:
  fs=[np.linspace(0,1,13),np.linspace(0,1,7),np.linspace(0,1,4)][lod]
  edges=[[-1,-.53,0,.53,1],[-1,0,1],[-1,0,1]][lod]
  roll*=.66;twist*=.52
  if var==0 and juvenile:twist+=.26*np.sin(2*turn)
 for f in fs:
  tangent=norm(tip+Z*arch*4*(1-2*f))
  b=roll+twist*(f-.51)
  base=norm(np.cross(Z,tangent))
  tangentB=base*np.cos(b)+np.cross(tangent,base)*np.sin(b)
  up=norm(np.cross(tangent,tangentB))
  pos=pivot+tip*f*length+Z*arch*length*4*f*(1-f)+across*.032*length*np.sin(pi*f)*np.sin(2*turn)
  for e in edges:
   shapeWidth=1.
   if habit==1:
    u=max(0,(f-.075)/.925)
    shapeWidth=max(.082,1.01*sin(pi*u**[.892,1.18,1.04][var])**[.87,.54,.636][var]+.052)
    if var==2 and f<.21:shapeWidth=max(.37,shapeWidth)
   V.append(pos+width*e*shapeWidth*tangentB*1.105-up*(1-e*e)*width*camber*sin(pi*f))
   C.append(hue*(.82+.17*f+.04*e+(.127 if e==0 else 0)*sin(pi*f)))
   N.append(norm(up*.72+Z*.31-.29*e*tangentB+tip*.153))
   UV.append(np.hstack([(variant+.5+e*.463*shapeWidth)/6,np.full(t.shape,.022+.956*f)]))
 surf=np.stack(V,1)
 centre=surf.reshape(count,len(fs),len(edges),3).mean(2)
 if habit==1 and lod<2:
  # Follow the three-dimensional midrib from the shoot through the blade base.
  for j in range(count):
   stem=surf[j].reshape(len(fs),len(edges),3)[:(4 if lod==0 else 2),len(edges)//2].copy()
   stem[0]-=unit(stem[1]-stem[0])*.00087
   seg=tube(stem,np.linspace(.00113,.00049,len(stem)),quality(6,4,3))
   emit('Petioles',seg,rings(len(seg),seg.shape[1]),mix(hue[j],rgb(0x9eae46),.35))
 # Conservatively trim blades near the fruit, including their bent midsections.
 for mid,radius,height,z in blockers:
  if np.linalg.norm(mid-pivot[-1])>D[-1]+.99:continue
  q=np.concatenate([centre,(centre[:,1:]+centre[:,:-1])*.5],axis=1)-mid
  along=(q*z).sum(2)
  lateral=np.linalg.norm(q-along[:,:,None]*z,axis=2)
  keep&=np.min((along/(height*.66+width*1.42))**2+(lateral/(radius*1.16+width*1.42))**2,axis=1)>1
 if not keep.any():return
 leafCount+=int(keep.sum())
 n=len(V)
 F=(quilt(len(fs),len(edges))[None]+n*np.arange(keep.sum())[:,None,None]).reshape(-1,3)
 def filtered(l):return np.stack(l,1)[keep].reshape(-1,l[0].shape[-1])
 emit('Leaves',filtered(V),F,filtered(C),filtered(N),filtered(UV))
if habit==1:
 for ix,(j,k,a) in enumerate(branchinfo):foliage(sockets[ix],a,ix)
 foliage(np.array([axis(t) for t in np.linspace(.865,1,10)]),-1.21,len(sockets))
for ix,(path,a,j,k,h) in enumerate(sprays):
 if lod<2:path=getAxis(woodmeta['shoots'][ix])
 else:
  parent=sockets[ix//4]
  start=parent[round((len(parent)-1)*(.4+.2*h))]
  path=path+(start-path[0])*np.linspace(1,0,len(path))[:,None]
  strand=tube(path,np.linspace(.007,.002,len(path)),3)
  emit('Twigs',strand,rings(len(path),3),rgb(0x756139))
 foliage(path,a,ix)
if lod<2:
 R0=r
 for j in range(6 if habit==1 else [18,28,35][var]):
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
 piles=[vec(R(0,tau))*R(1.96*r,[1.66,1.32,1.04][var]) for i in range(9)]
 for j in range(0 if habit==1 else quality([54,48,23][var],[15,12,7][var],0)):
  o=piles[j%9]+vec(R(0,tau))*R(.06,.639)*S+Z*.002
  d=vec(R(0,tau))*R(.109,.259)*S
  b=np.cross(Z,d)*(.096)
  col=rgb(pick([0x9a7a28,0xa79a46,0x9f8836,0x7c913a]))
  emit('Litter',[o,o+d*.54-b,o+d*.91-b*.723+Z*.008,o+d+Z*.014,o+d*.94+b*.71+Z*.011,o+d*.53+b,o+d*.58+Z*.003],[[6,i,(i+1)%6] for i in range(6)],col)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Cay an trai V4'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
g['extras']={'species':stem,'fruit':fruits,'focus':focus,'terminals':len(sockets)+1 if habit==1 else len(sprays),'individualLeaves':leafCount,**woodmeta,'lod':lod}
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
 n=([1024,512,256][lod] if habit==1 else (1024 if lod!=1 else 512))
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
 if habit==1:light=.74+.254*light;lichen*=.08
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 k=np.floor(u*6)
 x=((u*6)%1-.5)/.419
 y=(v-.022)/.956
 t=np.clip((y-.075)/.925,0,1)
 x=x-.045*np.sin(5*t+k)*np.sin(pi*t)
 curve=np.sin(pi*t**([.892,1.18,1.04][var]+.066*np.cos(5*k)))
 margin=curve**[.87,.54,.636][var]*(.91+.051*np.cos(7*t+k))
 if var==2:
  # Citrus petiole wings.
  margin=np.maximum(margin*(1-.84*np.exp(-((t-.104)/.05)**2)),.32*np.exp(-((t-.064)/.04)**2))
  margin+=.014*np.sin(96*t+np.sign(x))
 margin=np.maximum((.069+.013*var)*(1-t)**4,margin)
 alpha=np.clip(.5+85*(margin-abs(x)),0,1)*(y>=0)*(y<1)
 centre=np.exp(-(x/(.012+.025*(1-t)))**2)
 veins=[21,10,13][var]*t-abs(x)*(1.11+.54*t)-.29*x*x+.285*np.sin(8*t+k)+np.sign(x)*.21
 vein=np.exp(-19*np.sin(veins*pi)**2)*(1-.48*abs(x))
 light=.885+.248*centre+[.147,.159,.184][var]*vein+.037*np.tanh(x*19)-.068*abs(x)+.029*np.sin(6*t+k)
 # Tertiary veins cross between the main laterals.
 fineNet=np.exp(-11*np.sin(pi*(veins*.38+abs(x)*10+.18*np.sin(t*35+k)))**2)
 light+=.044*fineNet*(1-abs(x))*(1-vein)
 light+=.023*noise(181,255)+.042*np.exp(-((margin-abs(x))/.04)**2)
 light=np.where(y<.076,.996,light)
 light=np.where(alpha>0,light,.9)
 img=np.where((u<.5)[:,:,None],light[:,:,None]*[.99,1.,.965],img)
 if lod==2:img=np.where((u>=.5)[:,:,None],.92,img)
 img=np.concatenate([img,np.where(u<.5,alpha,1.)[:,:,None]],axis=2)
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if sprays or habit==1:
 packed=atlas()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo va la / Orchard')]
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
