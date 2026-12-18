"""Cashew, cacao and Robusta coffee of Vietnam. Metres, z up. python3 garden.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
model,lod=map(int,sys.argv[1:3])
habit,var=divmod(model,3)
if model not in range(9) or lod not in range(3):raise SystemExit('python garden.py [0..8] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=[row[0] for row in json.loads(pathlib.Path(__file__).with_name('variants.json').read_text())]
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
 groups[name].append((V,F,np.broadcast_to(np.asarray(C).reshape(-1,3),V.shape),np.asarray(N).reshape(-1,3)))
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
quality=lambda a,b,c:(a,b,c)[lod]
from fork_skin import tube
sockets=[];sprays=[];branchinfo=[];woodmeta={}
H=[3.56,2.93,2.21][var]
r=[.188,.094,.047][var]
idx=var
aged=False
S=[.86,.694,.39][var]
bark=rgb([0x756252,0x74614a,0x78583d][var])
profile=[
 [(0,0),(.093,.016),(.176,.101),(.102,-.083),(-.103,-.14),(-.302,-.25)],
 [(0,0),(.029,.021),(.011,.084),(.036,.01),(.117,-.048),(.327,-.175)],
 [(0,0),(-.051,-.037),(.112,-.18),(.18,.04),(.28,.17),(.26,.11)]][var]
if habit==1:
 H,r,S=[(.838,.014,.283),(.817,.011,.257),(.61,.009,.219)][var]
 aged=False
 bark=rgb([0x817443,0x958257,0x718044][var])
 profile=[[(0,0),(.014,.016),(.028,.006),(.011,-.012),(-.027,.017),(-.014,.008)],
          [(0,0),(-.008,.01),(-.021,.016),(-.014,.002),(.009,-.016),(.017,-.005)],
          [(0,0),(.022,.018),(.009,-.005),(-.021,-.006),(.015,.011),(.052,.019)]][var]
elif habit==2:
 H,r,S=[(3.12,.177,.88),(2.62,.113,.699),(2.05,.058,.397)][var]
 aged=True
 profile=[[(0,0),(.202,.051),(.51,.061),(.894,-.06),(1.11,-.15),(1.143,-.177)],
          [(0,0),(-.173,.018),(-.597,-.062),(-.829,.164),(-1.022,.2),(-1.324,.279)],
          [(0,0),(.31,.063),(.856,.185),(1.226,.237),(1.557,.061),(1.875,-.063)]][var]
if habit!=1:
 r*=[.88,.93,.98][var]
 if var==2:
  profile=[(0,0),(.122,.012),(.302,-.036),(.456,-.018),(.538,.072),(.566,.096)] if aged else [(0,0),(.014,0),(.018,.024),(-.054,.056),(-.072,.034),(-.041,.016)]
 if var==1:profile=np.array(profile)*(.71 if aged else .52)
 if var==0:profile=np.array(profile)*[1.18,.94]
curve=CubicSpline(np.linspace(0,1,len(profile)),profile,bc_type='natural')
seed(76121+var+habit*426)
nr=[7,6,5][var]+[0,-1,1][habit]
roots=[(j*tau/nr+R(-.367,.367),R(.69,1.224),R(-1,1)) for j in range(nr)]
lean_sign=-1 if var==1 else 1
def brace(angle):
 return max(0,-lean_sign*cos(angle))**3 if aged else 0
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
  f=f+(.319+.123*length+.183*brace(angle))*length*np.maximum(0,1-max(0,z)/(r*(3.25+.65*twist+2.18*brace(angle))))**2.05*np.exp((np.cos(delta)-1)*29)
 # Eased swelling below the main forks.
 for fork in [[.47,.68,.83],[.336,.476,.66],[.29,.415,.6]][var]:
  f+=np.exp(-((t-fork+.008)/.052)**2)*(.093+.036*np.sin(a*4+17*t))
 for fork,az,reach,peak,drop in limbs:
  rise=max(.009 if habit==1 else .082,rad(fork)*1.62)
  if abs(z-H*fork)>3.2*rise:continue
  collar=np.exp(-((z-H*fork-.58*rise)/(rise*1.18))**2)
  f+= .131*collar*np.exp((np.cos(a-radians(az))-1)*4.65)
 return f,furrow

def rootwood(R0):
 # A few broad roots bear the lean. Smaller forks sink into the bank before tapering.
 for j,(a,length,twist) in enumerate(roots):
  seed(379+var*277+19*j)
  D=vec(a);side=vec(a+pi/2)
  load=.91+.27*brace(a) if aged else (.68 if habit==1 else 1)
  if habit!=1:
   load*=1+.16*sin(j*2.34+var)-.11*cos(a+var)
   a+=.066*sin(j*4.1+var)
  span=R0*length*[5.41,5.7,6.69][var]*load
  depth=R(.73,1.14)+.29*brace(a)
  weight=R(.74,1.114)*load
  curve1=R(-.48,.49)
  if habit==1:weight*=1.48;span*=.99+.12*cos(5*a)
  points=[]
  heights=[(.015,1.76),(.15,1.12),(.286,.61),(.41,.256),(.55,.091),(.68,-.021),(.788,-.072),(.913,-.235),(1.04,-.66)]
  for f,h in heights:
   drift=(.79*sin(6.6*f)+.30*sin(14*f+j))*f*twist+curve1*f*f
   z=R0*(h*depth*(.75 if var==0 else .91)+.179*sin(12*f+a)*f+.072*f*cos(3*j)-.092*f*(1+sin(2*a)))
   z-=R0*f**1.6*(.068+.26*(1+cos(2*a+.71*j)))
   if habit==1:z-=R0*(.045+.29*f)
   points.append(axis(max(0,z)/H)+D*span*f+side*R0*drift+Z*min(z,0))
  W=R0*weight*np.array([.61,.62,.492,.389,.283,.214,.176,.122,.057])
  keep=[[0,1,2,3,4,5,6,7,8],[0,2,3,4,6,7,8],[0,3,5,8]][lod]
  wood(np.array(points)[keep],W[keep],'Roots',11)
  if lod==2 or habit==1:continue
  for k in ([4,5] if not lod and j%4!=1 else [4]):
   q=points[k]
   sign=1 if (k==4)^(j%2==0) else -1
   direction=vec(a+sign*R(.45,1.18))
   reach=R(1.64,2.72)*R0
   fork=[q]
   for f,z in [(.27,.017),(.5,-.043),(.78,-.23),(1,-.42)]:
    tip=q+direction*reach*f+side*sign*R0*.188*sin(f*5.12)
    tip[2]=R0*z
    fork.append(tip)
   wood(fork,R0*np.array([.173,.115,.075,.049,.017])*(1 if k==4 else .74),'Roots',7)

   if not lod and k==4 and j%4!=3:
    p=fork[1]
    small=[p,p+.49*R0*D-Z*.031*R0,p+.87*R0*D+.31*side*R0-Z*.054*R0,p+1.31*R0*D+.53*side*R0-Z*.21*R0]
    wood(small,R0*np.array([.079,.061,.042,.014]),'Roots',6)
def woodcolor(a,z,F,t):
 v=bark*(1-(.16 if not var else .299)*F+.049*np.sin(a*7+.71*z)+.063*np.cos(5*a+z))[:,None]
 fissure=np.sin(23*a+z*3.18+1.76*np.sin(a*7-2*z)+.42*np.cos(14*z-5*a))
 scale=(.057 if habit==1 else [.232,.203,.242][var])
 v*=1-scale*(np.maximum(0.,fissure)**3*(.71+.29*np.cos(8*z+a*6)))[:,None]
 v=mix(v,rgb(0xA48A63),.41*t**.91)
 moss=np.clip(.156+.237*np.cos(a-2.2*var+.42*z)+.233*np.cos(a*3-.9*z)+.14*np.cos(14*a+4*z)+.373*np.sin(5*z+2*a),0,1)
 v=mix(v,rgb(0x586834),moss[:,None]*(.78 if aged else .46)*exp(-z*1.42))
 return v*np.clip(.729+.53*z,.57,1.013)

from fork_skin import TreeSkin,ring_uv
limb_nodes=[]

def joined():
 tree=TreeSkin(lod)
 m=([16,10,7] if habit==1 else [44 if var else 38,22,9 if var==2 else 12])[lod]
 a=np.arange(m)*tau/m
 D=np.stack([np.cos(a),np.sin(a),a*0],1)
 heights=np.unique(np.r_[np.linspace(-.042,r*2.1,[8,5,3][lod]),np.linspace(0,H,[82,58,41][lod]),np.linspace(.94*H,H,8)])
 if var==2 and habit!=1 and lod!=2:heights=np.unique(np.r_[heights,np.linspace(.15*H,.96*H,[88,39,24][lod])])
 if habit==1:heights=np.unique(np.r_[-.009,.008,.021,np.linspace(.04,H,[54,36,23][lod])])
 V=[];C=[]
 for z in heights:
  t=max(0,z/H)
  f,F=shape(a,z)
  col=woodcolor(a,z,F,t)
  # Sink the old branch eyes directly into the stem skin.
  for az,b,h in [] if habit==1 else [(-1.34,.222,.34 if aged else .152),(-2.55,.412,.18),(-.97,.504,.13),(.81,.132,.231),(1.38,.35,.112),(-2.34,.079,.165),(-.61,.303,.106)]:
   # Wound wood spreads around an oblique, tapering stub, following the grain.
   az+=.23*sin(model*2+5*b)
   b+=.016*sin(az*4+model)
   yy=(z-H*b)/(2.5*r*h)
   xx=np.sin(a-az-.064*sin(z*7)+.11*yy*h)/(.84*h)
   dist=np.hypot(xx*(1+.23*np.tanh(yy)),yy+.18*xx)
   dist*=1+.118*np.sin(a*13+z*8)+.074*np.sin(a*21-z*17)
   rim=np.exp(-((dist-1)/.36)**2)*(np.cos(a-az)>0)
   eye=np.exp(-(dist/.63)**2)*(np.cos(a-az)>0)
   f+=.082*rim-.056*eye
   col*=1+.147*rim[:,None]-.33*eye[:,None]
   col=mix(col,rgb(0x876340),.40*eye[:,None])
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
# Habit, scaffold and branch orders. Angles in radians, dimensions in metres.
rootwood(r)
limbs=[];sprays=[];branchinfo=[];parents=[];tips={};dry_shoots=set()
count=[[12,9,20],[5,4,6],[11,7,18]][habit][var]
def laden(j,k):
 if habit==1:return False
 if var==2:return k==10 and j<count-2 and j%6!=5
 return var==0 and (k==10 or k==8 or (k==7 and j%3==1) or (k==9 and j%4==2))
for j in range(count):
 seed(22782+habit*371+var*101+j*13)
 f=j/(count-1)
 if habit==1:
  t=[.228,.34,.28][var]+[.54,.49,.48][var]*f
  a=2.399*j+.41*var
  reach=[.215,.112,.144][var]*(1-.45*f)*R(.88,1.18)
  lift=[.173,.084,.056][var]*R(.72,1.16)
  if var==2:
   t=.27+.221*(j//2)+.012*(j%2);a=(j//2)*1.54+pi*(j%2)+.16
 elif var==0:
  # Broad, crooked low forks, with long outer limbs.
  t=.171+.755*f+R(-.019,.019)
  a=j*2.398+.53+R(-.39,.39)
  reach=2.20*(1-.69*f**2.4)*R(.75,1.15)*(1+.086*sin(2.7*j+habit))
  lift=1.07+.30*sin(j*2.3)-.40*f+R(-.19,.23)
 elif var==1:
  # Two fan tiers. The first jorquette consists of five spreading limbs.
  t=(.438+.031*j if j<4 else .773+.067*(j-4)) if aged else (.405+.029*j if j<5 else .784+.043*(j-5))
  lower=4 if aged else 5
  a=tau*(j/lower if j<lower else (j-lower)/(count-lower)+.12)+.34+R(-.182,.182)
  reach=R(.99,1.41)*(1 if j<lower else .66)
  lift=R(.39,.83) if j<lower else R(.35,.74)
 else:
  # Paired plagiotropic branches in successively rotated planes.
  tier=(j//2)/(count//2-1)
  t=.317+.607*tier+.011*(j%2)+.008*sin(2.84*(j//2))
  a=(j//2)*1.49+pi*(j%2)-.31+R(-.151,.151)
  reach=(.826-.459*tier**1.63)*R(.81,1.078)
  lift=.027+.168*tier-.069*(1-tier)+R(-.083,.076)
 if aged:
  a+=[-.54,.46,.28][var]
  alignment=cos(a)*lean_sign
  reach*=1+.17*alignment
  lift+=(-.21*alignment+.095*sin(j*2.3))*(.32 if var==2 else 1)
 limbs.append((t,degrees(a),reach,t*H+lift,.11))
for j,(t,az,reach,high,_) in enumerate(limbs):
 seed(4963+habit*363+101*j+var*17)
 a=radians(az);d=vec(a);s=vec(a+pi*.5)
 start=axis(t)
 w=min(rad(t)*[.69,.69,.45][var],r*reach/[2.18,1.33,1.19][var]*.69)
 if habit==1:w=rad(t)*.51
 drift=R(-.17,.17)
 P=[]
 for q in np.linspace(0,1,11):
  v=reach*(.74*q+.26*q**1.64)
  rise=(high-start[2])*(q+.27*sin(pi*q))+.062*sin(q*7.8+.7*j)*q
  bend=reach*(drift*sin(3.33*q)+.05*sin(q*7+j)*q)
  if habit==1:rise=(high-start[2])*(q**1.46+.14*sin(pi*q))
  elif var==0:
   rise+=.114*sin(2.41*j+6*q)*q+.093*sin(pi*q)-(.216+.119*cos(j*3.7+habit))*q**3
   bend+=.137*sin(q*7+j)*q
  elif var==1:rise+=.061*sin(pi*q)+.063*q**4
  else:
   rise=(high-start[2])*q+.074*sin(pi*q)+.041*q**6
   bend*=.66
   rise+=(.057*cos(1.61*j+habit)-.048)*q*q+.045*sin(5*q+j)*q
  P.append(start+d*v+Z*rise+s*bend)
 widths=w*np.array([1,.98,.93,.84,.76,.667,.55,.41,.321,.208,.145])
 if habit==1:widths=np.linspace(w,.00167,11)
 children=[];limb_nodes.append((P,widths,bark,children,False))
 if habit==1:
  for k in ([6,10] if j in [0,1] and var==0 else [10]):
   angle=a+((-1 if j%2 else 1)*R(1.03,1.65) if k==6 else R(-.22,.22))
   end=P[k];up=R(.018,.096);length=R(.058,.14)
   if var==2:up*=.54
   path=[end+vec(angle)*q*length+Z*(up*q-.018*sin(pi*q))+s*.009*sin(pi*q) for q in np.linspace(0,1,6)]
   children.append((path,np.linspace(widths[k]*(.61 if k==6 else 1),.00105,6),rgb(0x81903a),[],k==10))
   branchinfo.append((j,k,angle))
  continue
 plan=random.Random(919*model+31*j+117)
 if var==2:
  nodes=sorted(plan.sample([3,4,5,6,7,8],plan.choice([2,3,3,4]))+[10])
 else:
  nodes=[3,4,5,6,7,8,9,10]
  for node in plan.sample([n for n in nodes if not laden(j,n) and n!=10],plan.choice([0,1,1,2,3])):
   nodes.remove(node)
 for k in nodes:
  seed(5383+model*3571+j*71+k)
  orient=a+(-1 if (k+j)%2 else 1)*R(.74,1.39) if k<10 else a+R(-.29,.29)
  side=vec(orient)
  reach2=R(.77,1.18)*[.97,.641,.36][var]*(1-.22*t)
  if k<=4:reach2*=R(.58,.89)
  if aged:reach2*=1.04
  if var==0:reach2*=.90+.135*sin(j+1.74*k)
  if var==2:reach2*=.78
  up=R(.18,.93)*S
  if k<=4:up=R(-.24,.36)+.16*t
  if k==10:up*=.52
  if var==0:
   if k>=7:up-=.076+.066*cos(k*1.76+j)
   if laden(j,k):up-=.098+.09*sin(k+j)
  if var==1 and k>=6:up+=.104
  if var==2:
   up=R(-.06,.13)
   if k==10:reach2*=.56;up*=.42
  end=P[k]
  arc=.032 if var==2 else .098
  path=[end+side*reach2*q+d*reach2*.112*sin(pi*q)+Z*(up*q+arc*(sin(4.1*q)+.78*sin(pi*q)*cos(j+2*k))) for q in np.linspace(0,1,6)]
  w2=min(r*.175,widths[k]*.69)
  twigs=[]
  children.append((path,w2*np.array([1,.82,.69,.52,.33,.24]),bark*1.07,twigs,k==10))
  branchinfo.append((j,k,orient))
  stages=[0,1,2,3]
  if plan.random()<.44:stages.insert(0,-1)
  if plan.random()<.39:stages.remove(plan.choice([0,1,2]))
  if var==2:stages=([3] if k==10 else plan.choice([[1,3],[0,2,3],[0,3]]))
  for h in stages:
   seed(52771+model*473+j*98+k*7+h)
   root=path[h+2]
   direction=orient+(.03 if h==3 else [1.31,-1.35,1.57][h]*(-1 if j%2 else 1))+R(-.35,.35)
   length=R(.35,.82)*S
   dz=R(-.05,.54)*S
   if h==1 and k>7:dz-=.182
   if j>=count-3:dz+=.107
   if k<=4:length*=.84;dz-=.09
   if var==0:length*=.93+.135*sin(2*j+3*k);direction+=.23*sin(k*j+.27*h)
   if h==-1:length*=.69;dz=.023+.1*sin(2*j+k)
   if var==1:dz+=.087 if not aged else .035
   bearing=h==3 and laden(j,k)
   arc=.064+.029*cos(j+k)
   if var==2:
    length=R(.153,.306);dz=R(-.039,.134);arc=.026+.014*cos(j+k)
    if k==10:
     direction=orient+.097*sin(2*j);length=R(.115,.19);dz=R(-.084,.012) if bearing else .083
   elif bearing:
    direction=orient+.28*sin(5*j+k)
    length=length*.61+.32+.055*cos(j*4.4+k)
    dz=.041+.14*sin(3*j+.924*k)
    arc=.138
   elif h!=3 and k<8 and (j*39+k*17+h*9+model)%19==3:
    dry_shoots.add(len(sprays));length*=.49;dz*=.48
   if h==3:tips[len(branchinfo)-1]=len(sprays)
   parents.append(len(branchinfo)-1)
   paths=np.array([root+vec(direction)*q*length+Z*(dz*q+arc*sin(pi*q)+(.048*q**5 if not bearing else -.056*q**4 if var==0 else 0))+side*.027*sin(q*3) for q in np.linspace(0,1,[7,4,3][lod])])
   sprays.append((paths,direction,j,k,h))
   if not lod:
    twigs.append((paths,np.linspace(min(.017*S,w2*.55),(.0042 if bearing else .0029)*S,len(paths)),rgb(0x735c37),[],h==3))

woodmeta=joined()
woodmeta.update(branchCounts=[len(l[3]) for l in limb_nodes],
                shootCounts=[sum(p==i for p in parents) for i in range(len(branchinfo))],
                spent=len(dry_shoots))
vertices=groups['Trunk'][0][0]
def getAxis(desc):
 off,num,n=desc
 return vertices[off:off+num*n].reshape(num,n,3).mean(1)
sockets=[getAxis(a) for a in woodmeta.get('sockets',[])]
assert len(sockets)==len(branchinfo)
if not lod:assert len(woodmeta.get('shoots',[]))==len(sprays)
def fruiting_tip(ix):
 n=tips[ix]
 return sprays[n][0][-1]
# Peduncles are anchored to the final, smoothed wood. Measurements in metres.
from fork_skin import tube
fruits=[];blockers=[];serial=0
def stemwood(path,widths,tone):
 n=(quality(6,3,3) if var==2 else quality(9,4,3))
 path=np.asarray(path)
 # Retain a readable silhouette on distant stems.
 if lod==2 and var==2:
  # At long range a tapered four-face stalk retains both contact points.
  base=tube(path,np.array(widths)*1.71,3)[0]
  emit('Peduncle',np.vstack([base,path[-1]]),[(2,1,0),(0,1,3),(1,2,3),(2,0,3)],tone)
  return
 grid=tube(path,np.array(widths)*[1.,1.115,1.61][lod],n)
 cols=np.array(tone)*(1+.11*np.cos(tau*np.arange(n)/n))[:,None]
 v=grid.reshape(-1,3)
 f=rings(len(grid),n).tolist()
 for j in range(1,n-1):
  f.extend([[0,j+1,j],[len(v)-n,len(v)-n+j,len(v)-n+j+1]])
 emit('Peduncle',v,f,np.tile(cols,(len(grid),1)))
# Local axes for a pendant berry. The negative pole is the pedicel.
from functools import lru_cache
@lru_cache(None)
def globe(n,m):
 a=(np.arange(n)+.216*(np.arange(1,m)%2)[:,None])*tau/n
 p=pi*np.arange(1,m)[:,None]/m
 v=np.stack((np.sin(p)*np.cos(a),np.sin(p)*np.sin(a),-np.cos(p)+a*0),2).reshape(-1,3)
 i=np.arange(n);j=(i+1)%n;k=len(v)
 f=np.vstack((rings(m-1,n),np.stack((0*i+k,j,i),1),np.stack((0*i+k+1,i+k-n,j+k-n),1)))
 return np.vstack((v,-Z,Z)),f
# Crop placement is independent of mesh resolution. Work in the stem's local
# orthonormal frame to preserve the pedicel axis, even on sloping shoots.
tags=[];focus=[];tufts=[];flower_anchors=[]
def frame(z,angle):
 z=unit(z)
 u=vec(angle)
 if abs(z@u)>.958:u=vec(angle+pi*.5)
 x=unit(u-z*(u@z))
 return x,np.cross(z,x),z
def oval(name,o,x,y,z,c,n=9,m=6):
 q,f=globe(n,m)
 emit(name,o+q@np.array([x,y,z]),f,c*(.96+.053*q[:,2:]))
def ped(anchor,top,d,w,colour):
 h=quality(7,4,2)
 t=np.linspace(0,1,h)
 endpoint=top+d*[.009,.014,.0048][var]
 shoulder=.13*np.linalg.norm(endpoint-anchor)
 path=mix(anchor,endpoint,t[:,None])+Z*shoulder*np.sin(pi*t[:,None])
 stemwood(path,w*(1.12-.56*t+.68*t**5),rgb(colour))
def mark(mid,w,h,z,tag):
 fruits.append([float(mid[0]),float(mid[2]),-float(mid[1]),float(h)])
 tags.append(tag);blockers.append((mid,w,h,z))
wood_v,wood_f=groups['Trunk'][0][:2]
tri=wood_v[wood_f]
def skin_point(o,d,limit):
 ids=np.flatnonzero((tri[:,:,2].min(1)<=o[2])&(tri[:,:,2].max(1)>=o[2]))
 a,b,c=tri[ids].transpose(1,0,2)
 e=b-a; f=c-a; h=np.cross(d,f); dot=lambda x,y:(x*y).sum(axis=1)
 det=dot(e,h);inv=np.divide(1.,det,out=np.zeros_like(det),where=np.abs(det)>1e-13)
 q=np.cross(o-a,e);u=dot(o-a,h)*inv;v=(q@d)*inv;t=dot(q,f)*inv
 good=(u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<limit)
 return o+d*(t[good].min() if good.any() else limit*.54)
def wound(o,d,r0,scar):
 x,y,z=frame(d,.23)
 layers=[(-.69,.52,0x684129),(-.15,1.14,0x73543b),(.09,.94,0x998054),(.16,.77,0x654332),(.049,.56,0xaa8051),(.06,.32,0x986740),(.018,.12,0x5e422e)]
 a=np.arange(14)*tau/14
 pp=[]; cc=[]
 for f,width,tint in layers:
  radial=r0*width*(1+.078*np.sin(3*a+scar)+.039*np.sin(7*a))
  pp.extend(o+r0*(f+.089*np.sin(a*2+scar))[:,None]*z+np.outer(np.cos(a)*radial,x)+np.outer(np.sin(a)*radial*1.27,y))
  cc.extend([rgb(tint)]*len(a))
 pp.append(o);cc.append(rgb(0x493627))
 emit('Scars',pp,np.vstack([rings(7,14),[[84+i,84+(i+1)%14,98] for i in range(14)]]),cc)
if not lod:
 for j in range(8 if habit==1 else [19,14,15][var]):
  t=.082+.61*(j+.33*sin(j*4.2))/(8 if habit==1 else [19,14,15][var])
  a=2.399*j+.53*model+.67*sin(4.9*j)
  d=vec(a);o=skin_point(axis(t),d,rad(t)*1.93)
  radius=rad(t)*(.136+.076*cos(2.23*j))
  wound(o,d,radius,j)
def cashew(top,down,angle,size,ripe,tag):
 # A pear-shaped swollen pedicel with shallow longitudinal fluting. The
 # true fruit hangs from its distal pole on a curved, flattened kidney axis.
 x,y,z=frame(down,angle)
 rng=np.random.default_rng(33991+tag+model*127)
 h=.084*size;w=.0325*size*(1+.057*cos(tag))
 q,f=globe(*[(42,30),(9,7),(5,4)][lod])
 u,v,s=q.T;a=np.arctan2(v,u);t=(s+1)/2
 ridge=.029*np.cos(5*a+1.8*t+angle)+.013*np.sin(3*a-2.7*t)
 waist=cos(2.17*tag)
 radius=w*(.931+(.35+.104*waist)*s+(.054+.072*sin(tag))*s*s+ridge*(1-s*s))
 radius*=1+.068*np.sin(3*a+tag)*np.sin(pi*t)+.043*np.cos(2*a+t+angle)
 depth=h*(.008*u*np.sin(t*pi)+t-.023*np.exp(-50*(1-t))+.026*np.exp(-45*t))
 xyz=top+np.outer(radius*u+(.108+.095*sin(tag))*w*np.sin(t*pi),x)+np.outer(radius*v*.94,y)+np.outer(depth,z)
 lit=np.clip(.14+.56*t+.229*u+.053*np.cos(a*5)*(1-s*s)+.055*np.sin(14*t+v*6),0,1)
 if ripe<.24:lo,hi=0x6f9734,0xc7ce51
 elif ripe<.53:lo,hi=0xc7bf32,0xffa811
 else:lo,hi=0xff9a21,0xb81e14
 col=mix(rgb(lo),rgb(hi),np.clip(lit+max(0,ripe-.57)*.71,0,1)[:,None])
 col*=1+rng.normal(0,.027,(len(q),1))+.042*s[:,None]
 emit('Fruit',xyz,f,col)
 # The shell is longer across the curve than through its flattened faces.
 q,f=globe(*[(28,23),(7,5),(4,3)][lod])
 u,v,s=q.T
 # Pendulous kidney with its attachment at one shoulder, not in the waist.
 theta=1.19*s+.14
 k=size**.49
 shell=k*(.0102+.00142*s+.00123*np.cos(2*theta)-.00183*np.exp(-((s+.14)/.29)**2)*(u<0))
 Rk=.0204*k
 across=(Rk+u*shell)*np.cos(theta)-Rk*np.cos(-1.05)
 drop=(Rk+u*shell)*np.sin(theta)-Rk*np.sin(-1.05)
 tilt=-.39+.16*sin(3*tag)
 knot=top+z*(.929*h)+np.outer(across*cos(tilt)-drop*sin(tilt),x)+np.outer(v*shell*.754,y)+np.outer(drop*cos(tilt)+across*sin(tilt),z)
 woodmeta.setdefault('nutFace',[]).append([float(y[0]),float(y[2]),-float(y[1])])
 col=mix(rgb(0x47533b),rgb(0x958978),np.clip(.16+.53*ripe+.18*v+.11*s,0,1)[:,None])
 col*=1+.087*np.sin(s[:,None]*19+u[:,None]*5)+rng.normal(0,.058,(len(q),1))
 emit('Nuts',knot,f,col)
 if not lod:oval('Calyx',top+z*.003,.005*x,.005*y,.004*z,rgb(0x7a7537))
 mark(top+z*(h*.5+.016),w*1.17,h+.036,z,tag)
def cacao(top,down,angle,size,ripe,tag):
 x,y,z=frame(down,angle)
 rng=np.random.default_rng(16281+model*73+tag)
 h=.208*size;w=.048*size**.75*(1+.079*cos(tag))
 q,f=globe(*[(90,42),(20,10),(10,6)][lod])
 u,v,s=q.T;a=np.arctan2(v,u);t=(s+1)*.5
 # Ten ribs alternating in depth, a narrow neck and an elongated apical beak.
 phi=a+.085*np.sin(pi*t)+.043*np.sin(2*pi*t+angle)
 rib=np.cos(10*phi);major=np.cos(5*phi)
 shape=cos(1.77*tag+model)
 flute=(.069+.019*shape)*rib+(.049+.017*sin(tag))*major+.015*np.cos(20*phi)
 surface=.012*np.sin(49*t+5*a)+.014*np.cos(15*a+23*t)+.009*np.sin(89*t+17*a)
 rad=w*(1-(.166+.081*shape)*s-.129*s*s-(.221+.174*shape)*t**9+.034*np.cos(3*phi))*(1+flute+surface)
 if not lod:rad*=1+rng.normal(0,.014,len(q))
 xyz=top+np.outer(u*rad+.051*w*np.sin(pi*t*1.52),x)+np.outer(v*rad*.97,y)+np.outer(h*(t+(.032+.03*shape)*(t**14-t)),z)
 lo,hi=[(0x235535,0x94aa2d),(0x501f36,0xbc5042),(0xb06a0c,0xffcf3c),(0x993117,0xf18c25)][ripe]
 c=mix(rgb(lo),rgb(hi),np.clip(.53+.162*major+.124*rib+.133*s+.131*np.sin(a*3+t*7)+.07*u,.02,.99)[:,None])
 c*=1+.096*ridgeTone(rib,major)[:,None]+rng.normal(0,.032,(len(q),1))
 emit('Fruit',xyz,f,c)
 if not lod:
  oval('Calyx',top+.004*z,x*.009,y*.009,z*.007,rgb(0x847343))
  oval('Calyx',top+z*h,x*.002,y*.002,z*.0017,rgb(0x703623))
 mark(top+z*h*.5,w*1.19,h,z,tag)
def ridgeTone(rib,major):return rib+.57*major
def cherry(origin,d,angle,size,ripe,tag):
 x,y,z=frame(d,angle)
 h=.0169*size;w=.00715*size
 top=origin+z*(.0211+.00224*sin(tag*2.18)-h*.5)
 ped(origin,top,z,.00097*size,0x78913b)
 q,f=globe(*[(15,11),(5,4),(3,2)][lod])
 u,v,s=q.T;t=.5+.5*s
 rad=w*(1-.088*s+.026*np.sin(t*5))
 xyz=top+np.outer(rad*u,x)+np.outer(rad*.941*v,y)+np.outer(h*(t+.053*np.exp(-21*t)-.041*t**15),z)
 lo,hi=[(0x24571e,0x98ad35),(0x8b700f,0xfca929),(0x8f0f14,0xf13d1a),(0x580e22,0xbc1821)][ripe]
 colour=mix(rgb(lo),rgb(hi),np.clip(.57+.28*u+.18*s+.09*np.sin(6*s+angle),0,1)[:,None])
 emit('Fruit',xyz,f,colour)
 if not lod:oval('Calyx',top+.961*h*z,x*.00121,y*.00121,z*.00046,rgb(0x502318),6,3)
 mark(top+z*h*.5,w,h,z,tag)
def rack(path,thickness):
 mesh=tube(np.array(path),np.array(thickness),quality(8,4,3))
 emit('Twigs',mesh,rings(len(path),mesh.shape[1]),rgb(0x65812e))
def attach_crop():
 if var==0:
  for ix,(j,k,a) in enumerate(branchinfo):
   origin=fruiting_tip(ix)
   seed(4192+model*291+ix*39)
   if laden(j,k):
    tag=j*12+k
    if tag in omit.get(model,()):continue
    d=vec(a+R(-.31,.31));size=R(.765,1.156)
    top=origin+d*R(.055,.099)-Z*R(.047,.104)
    z=unit(-Z+d*R(.12,.48))
    ped(origin,top,z,.0042*size,0x8e7e35)
    cashew(top,z,a+pi/2+R(-.62,.62),size,R(.08,1.),tag)
   elif (ix+j)%2==0:flower_anchors.append((origin,vec(a),ix))
 elif var==1:
  # Flower cushions re-flower on woody trunks and primary fan branches.
  places=[]
  for i,t in enumerate([.222,.301,.375,.484,.551,.645,.721,.824]):
   a=-1.39+i*2.390+.17*habit
   places.append((axis(t),vec(a),rad(t),i))
  for j,(path,widths,*_) in enumerate(limb_nodes):
   for k in ([4,8] if j<4 else [5]):
    a=radians(limbs[j][1])+(-1 if (j+k)%2 else 1)*1.478
    places.append((path[k],vec(a),widths[k],10*j+k+10))
  for o,d,r0,tag in places:
   if tag in omit.get(model,()):continue
   seed(6167+model*127+tag*281)
   size=R(.65,1.23);ripe=(tag*7+tag//3+model)%4
   z=unit(-Z+d*R(.35,.68))
   top=o+d*(r0+.043)-Z*(.033 if tag<10 else .061)
   # The coarsest six-sided fan limb is offset by collar smoothing.
   if lod==2 and tag>=10:
    faces=tri.mean(axis=1)
    face=tri[np.argmin(np.linalg.norm(faces-o,axis=1))]
    normal=unit(np.cross(face[1]-face[0],face[2]-face[0]))
    o=face.mean(axis=0)-.004*normal
   ped(o,top,z,.0063*size**.5,0x826539)
   cacao(top,z,R(-pi,pi),size,ripe,tag)
  for j,(path,widths,*_) in enumerate(limb_nodes):
   for k in (3,6,8):
    d=vec(radians(limbs[j][1])+(1 if (j+k)%2 else -1)*1.56)
    flower_anchors.append((skin_point(path[k],d,widths[k]*2.1),d,100+j*10+k))
  for i,t in enumerate(np.linspace(.128,.81,18)):
   d=vec(-1.34+i*1.93)
   flower_anchors.append((skin_point(axis(t),d,rad(t)*1.96),d,i))
 else:
  # A distinct rachis continues each productive shoot. Opposite flowering
  # nodes and ripening clusters follow its axis, not the vertical trunk.
  for ix,(j,k,a) in enumerate(branchinfo):
   if k!=10:continue
   origin=fruiting_tip(ix)
   seed(28557+j*13+model*321)
   d=unit(vec(sprays[tips[ix]][1])-Z*(R(.147,.349) if laden(j,k) else -.126))
   x=unit(np.cross(d,Z));y=np.cross(d,x)
   # Carry the crop over several uneven internodes and leave a live extension.
   gaps=[R(.051,.079) for _ in range(5+j%2)]
   distances=np.cumsum(gaps)
   path=[origin]+[origin+d*t+Z*.038*sin(pi*t/distances[-1])+x*.021*sin(8*t+j)*t for t in distances]
   path.append(path[-1]+.109*d+Z*.079)
   rack(path,np.linspace(.0047,.00184,len(path)))
   tufts.append((np.array(path[-2:]),a))
   bare=1+(j*7+model)%(len(gaps)-1)
   maturity=pick([0,0,1,2,2,3])
   for b,o in enumerate(path[1:-1]):
    if b==bare:
     if lod==0:tufts.append((np.array([o,o+.017*d]),a))
     continue
    if not laden(j,k):
     flower_anchors.append((o,x,j*10+b))
     continue
    angle=.27*sin(2.1*j+b)
    n=pick([3,4,4,5,5,6,7])
    local_stage=max(0,min(3,maturity+pick([-1,0,0,1])-(b==len(gaps)-1)))
    for m in range(n):
     tag=j*100+10*b+m
     phi=angle+m*tau/n+R(-.064,.064)
     outward=unit(x*cos(phi)+y*sin(phi)+d*R(-.46,.46))
     size=R(.80,1.073)
     ripe=max(0,min(3,local_stage+pick([0,0,0,1,-1])))
     if tag not in omit.get(model,()):cherry(o,outward,phi,size,ripe,tag)
# These sockets have no room for a full pod under the neighbouring fan limb.
omit={1:{4,5,7,65},7:{3,6,55}}
if habit!=1:attach_crop()
if var==2 and blockers:
 # Broad-phase culling for the hundreds of small drupes on a Robusta plant.
 from scipy.spatial import cKDTree
 crop_tree=cKDTree([b[0] for b in blockers])

leafCount=0
def foliage(path,angle,serial):
 global leafCount
 outer=habit!=1 and (serial>=len(sprays) or (sprays[serial][4]==3 and laden(*branchinfo[parents[serial]][:2])))
 gen=np.random.default_rng(12917+habit*812+serial*117+var)
 D=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
 juvenile=(serial%7==1 or serial==len(sockets)) if habit==1 else (
  (serial<len(sprays) and (parents[serial]*17+model)%13==2) or (serial*17+5*model)%59==1)

 # Cashew has broad terminal leaves. Cacao alternates on fan shoots.
 # Robusta leaves form opposite pairs at successive nodes.
 count=(int(gen.integers(*[(6,9),(4,7),(4,7)][var])) if habit==1 else int(gen.integers(*[(16,23),(11,17),(9,16)][var])))
 if habit!=1 and D[-1]<.25:count=max(7,int(count*.72))
 if var==2:
  if serial>=len(sprays) and habit!=1:count=2 if D[-1]<.03 else 6
  count=2*(count//2)
  t=np.repeat(np.linspace(.12,.993,count//2),2)[:,None]
  turn=angle+pi*.5+np.arange(count)[:,None]%2*pi+.24*np.sin(7*t)+gen.uniform(-.16,.16,t.shape)
  if habit==1 and serial==len(sockets):turn+=np.arange(count)[:,None]//2*1.57
 else:
  t=(1-np.linspace(.973,.008,count)**[1.58,1.09][var])[:,None]
  turn=angle+np.arange(count)[:,None]*2.39996+gen.uniform(-.3,.3,t.shape)
  if var==1:turn=angle+1.29+(np.arange(count)%2)[:,None]*pi+.48*np.sin(5*t)+gen.uniform(-.24,.24,t.shape)
 pivot=np.column_stack([np.interp(t.ravel()*D[-1],D,path[:,k]) for k in range(3)])
 length=gen.uniform(.76,1.19,t.shape)*[.183,.267,.216][var]*(1-.18*t**7)
 if habit==1:length*=[.72,.76,.69][var]
 width=length*gen.uniform(.91,1.096,t.shape)*[.285,.198,.217][var]
 y=gen.uniform(-.91,.10,t.shape)+[.84,.49,.56][var]*t**3
 if var==1:y-=.88*t**2 if juvenile else .162
 if var==2:y+=.069
 if habit!=1:y-=.145*(1-t)**2

 d=np.hstack([np.cos(turn),np.sin(turn),turn*0])
 tip=norm(d+Z*y+(.07 if var==1 else .035)*vec(angle))
 across=norm(np.cross(Z,tip))
 perp=norm(np.cross(tip,across))
 roll=gen.uniform(-.81,.81,t.shape)*(.79 if var==0 else .54)
 twist=gen.uniform(-.72,.72,t.shape)
 arch=gen.uniform(.106,.269,t.shape)*[.627,.691,.702][var]
 camber=gen.uniform(.14,.325,t.shape)
 hue=mix(rgb([0x183d24,0x0b3e28,0x0c3420][var]),rgb([0x728f39,0x548336,0x5e8c38][var]),gen.uniform(.08,.84,t.shape))
 hue=mix(hue,rgb(0x99b154),t**6*.413)
 if habit==1:hue=mix(hue,rgb(0xa1bd45),.128)
 if juvenile:
  hue=mix(hue,rgb([0xbb6740,0xb34d32,0xadc459][var]),np.clip(.14+1.08*t**2,0,.91))
  if var==1:
   twist*=.62;arch*=.84
 if var==2:
  arch*=1.31
  twist+=.13*np.sin(2*turn)
 hue=mix(hue,rgb([0x89482d,0x994532,0xa0ae46][var]),(.31 if juvenile else .053)*gen.uniform(0,1,t.shape)*t**2)
 hue*=.806+.246*min(1,pivot[-1,2]/H)+.061*cos(angle)
 hue*=gen.uniform(.81,1.104,t.shape)
 ageing=.79*np.clip((.33-t)*2.2,0,1)*(1+.31*cos(serial))
 hue=mix(hue,rgb([0x727334,0x657329,0x887237][var]),ageing)
 if not juvenile and serial%17==1:hue=mix(hue,rgb(0xa98138),.37*(1-t))

 variant=gen.integers(0,3,t.shape)
 keep=np.ones(count,bool)
 if habit!=1 and lod==1:
  keep[(np.arange(count)+serial)%10>=[5,6,6][var]]=False
 if lod==2 and habit!=1:
  keep[(np.arange(count)+serial)%10>=[4,5,5][var]]=False
 fs=[0,.098,.254,.462,.673,.857,1] if not lod else [0,.48,1] if lod==1 else [0,1]
 edges=[-1,0,1] if not lod else [-1,1]
 V=[];C=[];N=[];UV=[]
 if habit==1:
  fs=[np.linspace(0,1,13),np.linspace(0,1,7),np.linspace(0,1,4)][lod]
  edges=[[-1,-.53,0,.53,1],[-1,0,1],[-1,0,1]][lod]
  roll*=.66;twist*=.52
  if var==0 and juvenile:twist+=.127*np.sin(2*turn)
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
    shapeWidth=max(.082,1.01*sin(pi*u**[1.56,.94,1.045][var])**[.466,.797,.672][var]+.052)
   V.append(pos+width*e*shapeWidth*tangentB*1.105-up*(1-e*e)*width*camber*sin(pi*f)+up*width*([.048,.089,.195][var]+.036*np.cos(8*turn))*(e**2)*np.sin([14,21,29][var]*f+turn)*sin(pi*f))
   C.append(hue*(.82+.17*f+.04*e+(.082 if e==0 else 0)*sin(pi*f)))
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
 nearby=blockers
 if var==2 and blockers:
  nearby=[blockers[p] for p in crop_tree.query_ball_point(pivot[-1],D[-1]+.36)]
 for mid,radius,height,z in nearby:
  if np.linalg.norm(mid-pivot[-1])>D[-1]+.65:continue
  q=np.concatenate([centre,(centre[:,1:]+centre[:,:-1])*.5],axis=1)-mid
  along=(q*z).sum(2)
  lateral=np.linalg.norm(q-along[:,:,None]*z,axis=2)
  gap=1.03
  keep&=np.min((along/(height*.66*gap+width*1.42))**2+(lateral/(radius*1.16*gap+width*1.42))**2,axis=1)>1
  # Leave a narrow shaft of daylight above a crop, without cutting out whole sprays.
  sky=q[:,:,2]
  window=np.linalg.norm(q[:,:,:2],axis=2)
  if not outer and var!=2:keep&=~np.any((sky>0)&(sky<.43)&(window<([.071,.089,.022][var]+width*.84)),axis=1)
 if not keep.any():return
 # Tapered petioles on mature trees, swept along the true centre rib.
 if habit!=1 and not lod:
  stalk=surf[keep].reshape(-1,len(fs),3,3)[:,:2,1].copy()
  u=norm(stalk[:,1]-stalk[:,0]); v=norm(np.cross(u,across[keep]));w=norm(np.cross(v,u))
  stalk[:,0]-=u*.00165
  ang=np.arange(5)*tau/5
  cross=(v[:,None,:]*np.cos(ang)[None,:,None]+w[:,None,:]*np.sin(ang)[None,:,None])
  points=stalk[:,:,None,:]+cross[:,None,:,:]*np.array([.00136,.00074])[None,:,None,None]
  faces=rings(2,5)[None,:,:]+10*np.arange(len(stalk))[:,None,None]
  emit('Petioles',points,faces,np.repeat(mix(hue[keep],rgb(0xafa753),.36),10,axis=0))
 leafCount+=int(keep.sum())
 n=len(V)
 F=(quilt(len(fs),len(edges))[None]+n*np.arange(keep.sum())[:,None,None]).reshape(-1,3)
 def filtered(l):return np.stack(l,1)[keep].reshape(-1,l[0].shape[-1])
 emit('Leaves',filtered(V),F,filtered(C),filtered(N),filtered(UV))
if habit==1:
 for ix,(j,k,a) in enumerate(branchinfo):foliage(sockets[ix],a,ix)
 foliage(np.array([axis(t) for t in np.linspace(.865,1,10)]),-1.21,len(sockets))
for ix,(path,a,j,k,h) in enumerate(sprays):
 if not lod:path=getAxis(woodmeta.get('shoots',[])[ix])
 else:
  parent=sockets[parents[ix]]
  start=parent[round((len(parent)-1)*(.4+.2*h))]
  path=path+(start-path[0])*np.linspace(1,0,len(path))[:,None]
  if lod==2 and not (h==3 and laden(j,k)):path=path[::2]
  strand=tube(path,np.linspace(.0098,.0049,len(path)) if h==3 and laden(j,k) else np.linspace(.007,.002,len(path)),3)
  if lod==2 and not (h==3 and laden(j,k)):
   if h in (-1,1) or (h==0 and (var==2 or parents[ix]%2)) or (var in (1,2) and h==2 and parents[ix]%3==1):continue
  emit('Twigs',strand,rings(len(path),3),rgb(0x756139))
 if ix not in dry_shoots:foliage(path,a,ix)
if var==2 and habit!=1:
 for index,(path,angle) in enumerate(tufts):
  foliage(path,angle,len(sprays)+index)
# Open flowers are modelled separately from the fruit. Host scars and
# flower buds share a short axis which stays embedded in the parent wood.
flowerSites=[]
def greenstem(path,radius):
 path=np.array(path)
 grid=tube(path,np.linspace(radius,.69*radius,len(path)),5)
 emit('Blossoms',grid,rings(len(grid),5),rgb([0x92764a,0xb88871,0x91a34c][var]))
def flower(o,d,scale,key,bud):
 rng=random.Random(243*key+57)
 x,y,z=frame(d,rng.random()*tau)
 r=scale*[.0072,.0096,.011][var]
 greenstem([o,o+z*.32*r,o+z*.74*r],r*.108)
 core=o+.71*r*z
 def bulb(at,w,h,color):
  oval('Blossoms',at,x*w*r,y*w*r,z*h*r,rgb(color),7,4)
 bulb(core-z*.18*r,.219,.34,[0x96552f,0x992d53,0xb5b670][var])
 if bud:
  bulb(core+.237*r*z,.307,.62,[0xe49880,0xe7a7a0,0xe0daba][var])
  return
 flowerSites.append([*[float(n) for n in core[[0,2,1]]*[1,1,-1]],r,*[float(n) for n in z[[0,2,1]]*[1,1,-1]]])
 n=5 if var!=2 else rng.choice([5,6])
 t,b=np.meshgrid(np.linspace(0,1,7),np.linspace(-1,1,5),indexing='ij')
 for j in range(n):
  a=j*tau/n+rng.uniform(-.081,.081)
  u=x*cos(a)+y*sin(a);v=np.cross(z,u)
  petal=r*rng.uniform(.87,1.16)
  arc=np.sin(t*pi)
  spread=.052+.95*t
  rise=.031+.21*arc-.117*t**3+.086*b*b*arc
  breadth=(.036+.178*arc**.67)
  if var==1:
   # Lanceolate pink sepals, shorter hooded petals and dark staminodes.
   breadth=.027+.184*arc**.97
   rise=.041+.142*arc-.22*t**2
  if var==2:
   breadth=.034+.184*arc**.6+.081*t*arc
   rise=.047+.29*arc-.108*t*t+.069*b*b
  sheet=core+petal*(u*spread[:,:,None]+v*(b*breadth+.167*t*t)[:,:,None]+z*rise[:,:,None])
  color=mix(rgb([0xbb1f40,0x9f3754,0xb5ae74][var]),rgb([[0xffede2,0xff9590,0xc3615c,0xe7d1b0][key%4],0xffedde,0xe3e2d4][var]),np.clip(.29+.95*t+.13*b*b-.12*(b==0),0,1)[:,:,None])
  emit('Blossoms',sheet,quilt(7,5),color)
  if var==1:
   hood=core+r*(u*(.121+.45*t)[:,:,None]+v*(b*(.031+.15*arc))[:,:,None]+z*(.07+.365*t+.115*np.sin(2*pi*t)+.097*b*b)[:,:,None])
   emit('Blossoms',hood,quilt(7,5),mix(rgb(0x981741),rgb(0xffde99),t[:,:,None]))
   finger=.81*u+.59*v
   greenstem([core,core+r*(.119*finger+.36*z),core+r*(.35*finger+.74*z)],.061*r)
   bulb(core+r*(.35*finger+.74*z),.065,.111,0x7e1235)
  else:
   end=core+r*(u*.24+z*(.58 if j==0 or var==2 else .31))
   greenstem([core,end],.037*r)
   bulb(end,.061,.093,0xffc055 if var==0 else 0xffe388)
 bulb(core,.18,.177,0xf4c447)
clusters=0
woodmeta["flowerHosts"]={"stem":0,"limb":0}
if not lod and habit!=1:
 for o,d,key in flower_anchors:
  if any(np.linalg.norm(o-m)<(max(.127,h*.81) if var==1 else max(.165,h*1.24)) for m,_,h,z in blockers):continue
  rng=random.Random(315+key*187+model*67);clusters+=1
  if var==0:
   # Open terminal panicles with staggered side axes, flowers and buds.
   leader=unit(d*.65+Z)
   greenstem([o,o+.081*leader,o+.146*leader],.00224)
   for j in range(rng.randint(5,8)):
    a=j*2.399+key+rng.uniform(-.35,.35)
    start=o+leader*(.024+.016*j)
    end=start+vec(a)*(.069-.007*j)*rng.uniform(.85,1.16)+rng.uniform(.027,.051)*Z
    greenstem([start,end],.00121)
    for k in range(rng.choice([2,3,4])):
     direction=unit(vec(a+k*2.35)+Z*rng.uniform(.16,1.53))
     flower(end,direction,rng.uniform(.83,1.16),key*37+j*4+k,rng.random()<.46)
  elif var==1:
   # A reusable cushion attached directly to bark. Individual pedicels
   # radiate from it instead of sitting on a long shared stalk.
   base=o+d*.0027
   oval('Blossoms',o,np.cross(Z,d)*.0087,Z*.011,d*.0065,rgb(0x92564a),9,5)
   woodmeta['flowerHosts']['limb' if key>=100 else 'stem']+=1
   for j in range(rng.randint(3,6)):
    ray=unit(.87*d+np.cross(Z,d)*sin(2.399*j+key)+Z*cos(2.399*j+key))
    end=base+ray*rng.uniform(.011,.026)
    greenstem([base,(base+end)*.5+.002*Z,end],.00069)
    flower(end,ray,rng.uniform(.75,.96),key*7+j,j in (1,3,4))
  else:
   m=rng.randint(7,11)
   for j in range(m):
    ray=unit(d*cos(j*tau/m)+Z*sin(j*tau/m)+rng.uniform(.1,.48)*vec(key*.4))
    end=o+ray*rng.uniform(.012,.023)
    greenstem([o,end],.0009)
    flower(end,ray,rng.uniform(.827,1.09),key*13+j,j in (2,6,7))
woodmeta['flowerClusters']=clusters
if flowerSites:woodmeta['flowerSites']=flowerSites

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
 piles=[vec(R(0,tau))*R(1.96*r,[1.63,1.17,.78][var]) for i in range(9)]
 for j in range(0 if habit==1 else quality([54,48,23][var],[15,12,7][var],0)):
  o=piles[j%9]+vec(R(0,tau))*R(.06,.639)*S+Z*.002
  d=vec(R(0,tau))*R(.098,.192)*[.92,1.29,.87][var]
  b=np.cross(Z,d)*(.096)
  col=rgb(pick([0x9a7a28,0xa79a46,0x9f8836,0x7c913a]))
  emit('Litter',[o,o+d*.54-b,o+d*.91-b*.723+Z*.008,o+d+Z*.014,o+d*.94+b*.71+Z*.011,o+d*.53+b,o+d*.58+Z*.003],[[6,i,(i+1)%6] for i in range(6)],col)
g=dict(asset=dict(version='2.0',generator='Nông Bách Chí / Vườn hạt V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
g['extras']={'tags':tags,'species':stem,'fruit':fruits,'focus':focus,'terminals':len(sockets)+1 if habit==1 else len(sprays),'individualLeaves':leafCount,**woodmeta,'lod':lod}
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
 n=[1024,512,256][lod]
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
 light=.952-([.365,.53,.38][var])*fissure-.399*groove+.065*noise(27,3,drift)+.037*pore+.063*fine+.018*noise(256,201)
 light+=.136*(np.roll(groove,1,1)-np.roll(groove,-1,1))
 light=np.clip(light,.31,1.18)
 scar=noise(124,28)
 light*=1-(.087 if var!=2 else .146)*np.clip((scar-.61)*5.,0,1)*np.clip((groove+.15)*1.6,0,1)
 # Broken plates of bark, narrow transverse checks and pale lichen.
 checks=np.clip(.13-abs(noise(18,58,drift)),0,.13)*np.clip(noise(9,17)+.12,0,1)
 plates=np.clip((noise(27,19,drift)+.42*noise(77,41)-.71)*2.7,0,1)
 light+=plates*(.103-.175*groove)+.076*np.tanh(2.6*noise(37,88))*fissure
 light-=checks*[.97,.63,.81][var]
 light+=.032*noise(19,23)*np.clip(lichen+groove,0,1)
 if var==0:light=.056+.921*light+.042*pore
 if var==1:light=.28+.691*light+.05*pore;lichen*=1.16
 if var==2:light=.42+.58*light;lichen*=.36
 if habit==1:light=.74+.254*light;lichen*=.08
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 k=np.floor(u*6)
 x=((u*6)%1-.5)/.419
 y=(v-.022)/.956
 t=np.clip((y-.075)/.925,0,1)
 x=x-.034*np.sin(5*t+k)*np.sin(pi*t)
 curve=np.sin(pi*t**([1.56,.94,1.045][var]+.066*np.cos(5*k)))
 margin=curve**[.466,.797,.672][var]*(.91+.051*np.cos(7*t+k))
 if var==2:margin*=1+.053*np.sin(57*t+2*k)*np.sin(pi*t)**.56
 if var==1:margin*=1-.49*np.exp(-((t-.93)/.063)**2)
 if var==0:margin*=1-.068*np.exp(-((x-.06)/.11)**2)*t**44
 margin=np.maximum((.069+.013*var)*(1-t)**4,margin)
 bite=.028*np.sin(41*t+k*14)*np.sin(9*t+k)*np.sin(pi*t)**2
 margin*=1+bite-.068*np.exp(-((t-.36-.109*k)/.039)**2)*(x<0)
 alpha=np.clip(.5+85*(margin-abs(x)),0,1)*(y>=0)*(y<1)
 centre=np.exp(-(x/(.012+.025*(1-t)))**2)
 veins=[12,10,11][var]*t-abs(x)*(1.11+.54*t)-.29*x*x+.285*np.sin(8*t+k)+np.sign(x)*.21
 vein=np.exp(-19*np.sin(veins*pi)**2)*(1-.48*abs(x))
 light=.897+.186*centre+[.172,.21,.171][var]*vein+.037*np.tanh(x*19)-.068*abs(x)+.029*np.sin(6*t+k)
 # Tertiary veins cross between the main laterals.
 fineNet=np.exp(-11*np.sin(pi*(veins*.38+abs(x)*10+.18*np.sin(t*35+k)))**2)
 light+=.025*np.sin(veins*6.28+3*x)*np.cos(64*x)+.036*np.cos(veins*tau)*(1-.71*abs(x))+.091*fineNet*(1-abs(x))*(1-vein)
 light+=.033*noise(181,255)+.042*np.exp(-((margin-abs(x))/.04)**2)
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
if leafCount:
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
  f=f.reshape(-1,3)[:,::-1].ravel()
  col*=np.clip(1+nor[:,1:2]*.045,.92,1.08)

 colors=np.clip(np.rint((np.clip(col/255,0,1)**2.2)*255),0,255)
 attrs=dict(POSITION=acc(pos,'<f4','VEC3',5126,bounds=True),NORMAL=acc(norm(nor),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((colors,np.full(len(colors),255))),'u1','VEC4',5121,True))
 index=acc(f,'<u4','SCALAR',5125) if len(pos)>65535 else acc(f,'<u2','SCALAR',5123)
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if name=='Leaves':g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.32)
 if name=='Leaves':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=[.61,.57,.42][var]
 if name=='Fruit':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=[.43,.76,.34][var]
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .93
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=len(g['materials'])-1)]))
 if name=='Leaves' and lod==0:
  # A second single-sided surface preserves the sage underside in GLB and Blender.
  g['materials'][-1]['doubleSided']=False
  copper=colors*.57+np.array([34.,49.,16.])*(.62+colors[:,1:2]/206.)
  under=dict(attrs)
  under['COLOR_0']=acc(np.column_stack((np.clip(copper,0,255),np.full(len(colors),255))),'u1','VEC4',5121,True)
  under['NORMAL']=acc(-norm(nor),'<f4','VEC3',5126)
  rev=f.reshape(-1,3)[:,::-1].ravel()
  back=acc(rev,'<u4','SCALAR',5125) if len(pos)>65535 else acc(rev,'<u2','SCALAR',5123)
  g['meshes'][-1]['primitives'].append(dict(attributes=under,indices=back,material=len(g['materials'])-1))
  triangles+=len(f)//3
 triangles+=len(f)//3
 print(name,len(f)//3,np.round(pos.min(0),1),np.round(pos.max(0),1))
while len(data)%4:data.append(0)
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
pathlib.Path('patch/thu-vien-3d/tep/'+stem+('' if lod==0 else '-lod'+str(lod))+'.glb').write_bytes(glb)
print('triangles',triangles,'size',len(glb))
