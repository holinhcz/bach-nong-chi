"""Orchard trees of Vietnam. Metres, z up. python3 garden.py 0 0"""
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
H=[4.27,3.62,4.12][var]
r=[.185,.123,.143][var]
idx=var
aged=False
S=[.85,.68,.763][var]
bark=rgb([0x796451,0x796d59,0x604535][var])
profile=[
 [(0,0),(.093,.016),(.176,.101),(.102,-.083),(-.103,-.14),(-.302,-.25)],
 [(0,0),(.029,.021),(.011,.084),(.036,.01),(.117,-.048),(.327,-.175)],
 [(0,0),(-.051,-.037),(.112,-.18),(.18,.04),(.28,.17),(.26,.11)]][var]
if habit==1:
 H,r,S=[(1.075,.016,.324),(.935,.014,.297),(1.215,.017,.334)][var]
 aged=False
 bark=rgb([0x817443,0x958257,0x718044][var])
 profile=[[(0,0),(.014,.016),(.028,.006),(.011,-.012),(-.027,.017),(-.014,.008)],
          [(0,0),(-.008,.01),(-.021,.016),(-.014,.002),(.009,-.016),(.017,-.005)],
          [(0,0),(.022,.018),(.009,-.005),(-.021,-.006),(.015,.011),(.052,.019)]][var]
elif habit==2:
 H,r,S=[(3.62,.202,.865),(3.155,.146,.704),(3.706,.165,.82)][var]
 aged=True
 profile=[[(0,0),(.202,.051),(.51,.061),(.894,-.06),(1.11,-.15),(1.143,-.177)],
          [(0,0),(-.173,.018),(-.597,-.062),(-.829,.164),(-1.022,.2),(-1.324,.279)],
          [(0,0),(.31,.063),(.856,.185),(1.226,.237),(1.557,.061),(1.875,-.063)]][var]
if habit!=1:r*=[.88,.92,.85][var]
curve=CubicSpline(np.linspace(0,1,len(profile)),profile,bc_type='natural')
seed(9467+var+habit*426)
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
  f=f+(.43+.12*length+.29*brace(angle))*length*np.maximum(0,1-max(0,z)/(r*(3.25+.65*twist+2.18*brace(angle))))**2.05*np.exp((np.cos(delta)-1)*29)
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
  span=R0*length*[5.14,4.97,5.78][var]*load
  depth=R(.73,1.14)+.29*brace(a)
  weight=R(.74,1.114)*load
  curve1=R(-.48,.49)
  if habit==1:weight*=1.48;span*=.99+.12*cos(5*a)
  points=[]
  heights=[(.015,1.76),(.15,1.12),(.286,.61),(.41,.256),(.55,.091),(.68,-.021),(.788,-.072),(.913,-.235),(1.04,-.66)]
  for f,h in heights:
   drift=(.79*sin(6.6*f)+.30*sin(14*f+j))*f*twist+curve1*f*f
   z=R0*(h*depth+.179*sin(12*f+a)*f+.072*f*cos(3*j)-.092*f*(1+sin(2*a)))
   z-=R0*f**1.6*(.068+.26*(1+cos(2*a+.71*j)))
   if habit==1:z-=R0*(.045+.29*f)
   points.append(axis(max(0,z)/H)+D*span*f+side*R0*drift+Z*min(z,0))
  W=R0*weight*np.array([.61,.62,.492,.389,.283,.214,.176,.122,.057])
  keep=[[0,1,2,3,4,5,6,7,8],[0,2,3,4,6,7,8],[0,3,5,8]][lod]
  wood(np.array(points)[keep],W[keep],'Roots',11)
  if lod==2 or habit==1:continue
  for k in ([4,5] if not lod and j%3!=0 else [4]):
   q=points[k]
   sign=1 if (k==4)^(j%2==0) else -1
   direction=vec(a+sign*R(.45,1.18))
   reach=R(1.64,2.72)*R0
   fork=[q]
   for f,z in [(.27,-.019),(.5,-.066),(.78,-.23),(1,-.42)]:
    tip=q+direction*reach*f+side*sign*R0*.188*sin(f*5.12)
    tip[2]=R0*z
    fork.append(tip)
   wood(fork,R0*np.array([.173,.115,.075,.049,.017])*(1 if k==4 else .74),'Roots',7)

   if not lod and k==4 and j%3!=1:
    p=fork[1]
    small=[p,p+.49*R0*D-Z*.031*R0,p+.87*R0*D+.31*side*R0-Z*.054*R0,p+1.31*R0*D+.53*side*R0-Z*.21*R0]
    wood(small,R0*np.array([.079,.061,.042,.014]),'Roots',6)
def woodcolor(a,z,F,t):
 v=bark*(1-(.16 if not var else .299)*F+.049*np.sin(a*7+.71*z)+.063*np.cos(5*a+z))[:,None]
 fissure=np.sin(23*a+z*3.18+1.76*np.sin(a*7-2*z)+.42*np.cos(14*z-5*a))
 scale=(.061 if habit==1 else [.19,.213,.293][var])
 v*=1-scale*(np.maximum(0.,fissure)**3*(.71+.29*np.cos(8*z+a*6)))[:,None]
 v=mix(v,rgb(0xA48A63),.41*t**.91)
 moss=np.clip(.156+.237*np.cos(a-2.2*var+.42*z)+.233*np.cos(a*3-.9*z)+.14*np.cos(14*a+4*z)+.373*np.sin(5*z+2*a),0,1)
 v=mix(v,rgb(0x586834),moss[:,None]*(.78 if aged else .46)*exp(-z*1.42))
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
# Single leader, low spreading scaffold, ascending canopy.
rootwood(r)
limbs=[];sprays=[];branchinfo=[]
parents=[];tips={};dry_shoots=set()
count=[[13,11,14],[4,5,6],[12,11,13]][habit][var]
for j in range(count):
 seed(22782+habit*371+var*101+j*13)
 f=j/(count-1)
 t=[.172,.209,.227][var]+f*[.754,.725,.716][var]+R(-.014,.014)
 a=2.398*j+[1.05,.77,-2.06][var]+R(-.27,.26)
 if var==1 and habit!=1:a+=.31*sin(j*.42)+.66
 reach=[2.054,1.427,1.679][var]*(1-.762*f**[2.13,1.61,1.45][var])*R(.9,1.14)
 lift=[1.24,.782,.943][var]*(1-.42*f)+R(-.29,.31)
 if habit==1:
  t=[[.296,.409,.603,.761],[.306,.423,.539,.662,.758],[.25,.331,.465,.565,.657,.758]][var][j]
  if var==2:t=[.218,.306,.471,.529,.698,.811][j]
  a=[[-.53,2.20,-1.80,1.03],[-2.7,.17,2.07,-1.31,.53],[.47,-2.62,-1.13,2.15,-.33,-2.15]][var][j]
  reach=[.26,.217,.266][var]*(1-.43*f)*R(.85,1.075)
  lift=[.199,.179,.226][var]*R(.72,1.14)
  if var==2:
   reach*=[1.37,1.18,.93,.87,.69,.51][j]
   lift*=[.61,.86,1.16,.92,1.06,.73][j]
   a+=[-.29,.22,.31,-.49,.38,-.28][j]
   if j==3:a=2.08
  if var==1:
   t=[.234,.372,.495,.646,.742][j]
   if j==3:a=-2.23
   reach*=1+.19*sin(j*1.58+.36)
 elif habit==2:
  t=.252+.675*f+R(-.009,.009)
  a+=[-.52,.55,.73][var]
  alignment=cos(a)*(-1 if var==1 else 1)
  reach*=(1.092+.238*alignment)
  lift=lift*.815+.122-.23*alignment+.25*sin(3*j)
 if habit!=1:
  t-=[.024,.074,.032][var]*(1-f)**3
  lift-=([.18,.215,.085][var]+.084*cos(j*2.5))*(1-f)**2
  lift+=.127*sin(2*j+var)*(1-f)
  if aged and alignment<-.47:lift+=.146*(1-f)
 limbs.append((t,degrees(a),reach,t*H+lift,.11))
# Crop placement is seeded before skinning so twig bends and fruit tags agree at all levels.
def laden(j,k):
 if habit==1 or j>=count-1:return False
 if var==1:return False
 return k==10 or (k==8 and j%4!=2) or (k==7 and j%3==0) or (k==9 and j%4==2)
for j,(t,az,reach,high,_) in enumerate(limbs):
 seed(4963+habit*363+101*j+var*17)
 a=radians(az);d=vec(a);s=vec(a+pi*.5)
 start=axis(t)
 w=min(rad(t)*.635,r*reach/[2.42,1.82,1.49][var]*.61)
 if habit==1:w=rad(t)*.59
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
   # Broaden the arc where a low lateral leaves the low trunk.
   rise+=.047*sin(pi*q)*exp(-5*q)*cos(j*.67)
  if var==0 and habit!=1:rise-=.194*q**3*(1.02-.31*t)
  if var==2 and habit!=1:rise-=.183*q**2
  if habit!=1:rise+=q*(.172*sin(2.41*j+.34*var)+.081*sin(6*q+j))
  P.append(start+d*v+Z*rise+s*bend)
 widths=w*np.array([1,.98,.93,.84,.76,.667,.55,.41,.321,.208,.124])
 if habit==1:widths=np.linspace(w,.00195,11)*(1+.071*np.sin(np.linspace(0,4*pi,11)+j))
 children=[];limb_nodes.append((P,widths,bark,children,False))
 if habit==1:
  # Last flush on each lateral starts at its actual branch tip.
  for k in ([6,10] if j in ([0,1,2] if var!=1 else [0,2]) else [10]):
   angle=a+((-1 if j%2 else 1)*R(1.03,1.65) if k==6 else R(-.24,.24))
   end=P[k];up=R(.026,.109);length=R(.073,.139)
   if var==2:length*=1.16-.47*f
   if var==0 and j==0:up-=.072
   path=[end+vec(angle)*q*length+Z*(up*q-(.016+.006*sin(j*2))*sin(pi*q))+vec(angle+pi*.5)*.024*cos(j)*sin(pi*q) for q in np.linspace(0,1,6)]
   children.append((path,np.linspace(widths[k]*(.61 if k==6 else 1),.00113,6),rgb(0x8b963a),[],k==10))
   branchinfo.append((j,k,angle))
  continue
 # An exposed framework carries short interior spurs and uneven forks.
 plan=random.Random(919*model+31*j+117)
 nodes=[3,4,5,6,7,8,9,10]
 prune=plan.choice([0,1,1,2,2,3])
 for node in plan.sample([n for n in nodes if not laden(j,n) and n!=10],prune):
  nodes.remove(node)
 if j<3 and 3 not in nodes:nodes.insert(0,3)
 for k in nodes:
  seed(5383+model*3571+j*71+k)
  orient=a+(-1 if (k+j)%2 else 1)*R(.72,1.38) if k<10 else a+R(-.37,.37)
  side=vec(orient)
  reach2=R(.71,1.18)*[.89,.639,.733][var]*(1-.22*t)
  if k<=4:reach2*=R(.56,.87)
  if habit==2:reach2*=1.083
  up=R(.22,.84)*S+(.17 if k in (4,5) else 0)
  if k==10:up*=.42
  if k<=4:up=R(-.26,.29)+.15*t
  if k==5:up-=.21
  if j<4 and k<7:up-=.11
  if var==1 and k>=7:up+=.105
  if habit==2 and k>=8:up-=.18
  if habit==1:up+=.074
  if var==0 and k>=7:up-=.085+.052*cos(k*1.76+j)
  if laden(j,k):
   paired=(7*j+k-4)%5==(1 if var==0 else 2)
   up-=[.122,.061,.153][var]*(1+.34*cos(k+2*j)+.44*paired)
  end=P[k]
  path=[end+side*reach2*q+d*reach2*.14*sin(pi*q)+Z*(up*q+.094*sin(4.1*q)+.092*sin(pi*q)*cos(j+2*k)) for q in np.linspace(0,1,6)]
  w2=min(r*.184,widths[k]*.73)
  twigs=[]
  children.append((path,w2*np.array([1,.83,.68,.45,.29,.20]),bark*1.07,twigs,k==10))
  branchinfo.append((j,k,orient))
  # A tip always remains. Separate lookup tables keep the light meshes aligned.
  stages=[0,1,2,3]
  if plan.random()<.46:stages.insert(0,-1)
  if plan.random()<.42:stages.remove(plan.choice([0,1,2]))
  if k<=4 and plan.random()<.28:stages=[0,3]
  for h in stages:
   seed(52771+model*473+j*98+k*7+h)
   root=path[h+2]
   direction=orient+(.04 if h==3 else [1.34,-1.25,1.69][h]*(-1 if j%2 else 1))+R(-.44,.44)
   length=R(.34,.72)*S
   dz=R(.04,.51)*S
   if h==1 and k>7:dz-=.24
   if j>count-4:dz+=.14
   if k<=4:
    length*=.78
    dz-=.135+.157*(j<4)
   if h==-1:
    length*=.65
    dz=.034+.104*sin(2*j+k)
   if aged and lean_sign*cos(direction)<-.41:dz+=.088
   if h==3:dz*=.73
   if var==2:
    length*=1+.16*sin(3*j+.7*k+h)+(.13*cos(a) if habit==2 else 0)
    dz+=.103*cos(1.7*j+k*.84)+(-.106 if habit==2 and k>=8 else 0)
   bearing=h==3 and laden(j,k)
   if bearing:
    # Reach the outer canopy first, then arc down under the weight of the crop.
    direction=orient+.22*sin(5*j+k)
    length=length*.57+[.294,.265,.221][var]+.069*cos(j*4.4+k)
    dz=.049+.103*sin(3*j+.924*k)-[.074,.03,.109][var]-.067*paired
   elif h!=3 and k<8 and (j*39+k*17+h*9+model)%19==3:
    # A few spent shoots terminate in weathered broken wood.
    dry_shoots.add(len(sprays))
    length*=.43;dz*=.56
   if h==3:tips[len(branchinfo)-1]=len(sprays)
   parents.append(len(branchinfo)-1)
   paths=np.array([root+vec(direction)*q*length+Z*(dz*q+(.110+.033*paired if bearing else .049+.029*cos(j+k))*sin(pi*q)+(.059*q**5 if not bearing else 0))+side*.048*sin(q*3) for q in np.linspace(0,1,[7,4,3][lod])])
   sprays.append((paths,direction,j,k,h))
   if not lod:
    twigs.append((paths,np.linspace(min(.018*S,w2*.61) if bearing else min(.013*S,w2*.39),(.0052 if bearing else .0029)*S,len(paths)),rgb(0x7c6238),[],h==3))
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
 n=quality(9,4,3)
 path=np.asarray(path)
 # Retain a readable silhouette on distant stems.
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
def ellipsoid(o,A,B,C,tone,n=10,m=6):
 Q,F=globe(n,m)
 V=o+Q@np.array([A,B,C])
 if np.cross(A,B)@C<0:F=F[:,::-1]
 emit('Calyx',V,F,tone*(.97+.073*Q[:,2:]))
# Scale the complete fruit, including persistent floral parts and spines.
# Bake the same V2 crop scale into all LODs before applying leaf clearance.
fruit_scale=(1.18,1.12,1.25)[var]
def fruit(top,down,size,az,ripe,tag,offset):
 first=len(groups.get('Calyx',()))
 fruit_mesh(top,down,size,az,ripe,tag)
 for v,*_ in groups['Fruit'][-1:]+groups.get('Calyx',[])[first:]:
  v[:]=top+offset+(v-top)*fruit_scale
 center,_,h,z=blockers[-1]
 center=center+offset+z*h*.5*(fruit_scale-1)
 blockers[-1]=(center,blockers[-1][1],h,z)
 fruits[-1]=[*map(float,center[[0,2,1]]*[1,1,-1]),float(h*fruit_scale)]

def fruit_mesh(top,down,size,az,ripe,tag):
 global serial
 serial+=1
 z=unit(down);x=unit(vec(az)-z*(vec(az)@z));y=np.cross(z,x)
 key=tag*101+sum(t==tag for t in tags)+31*model
 phase=key*1.931
 gen=np.random.default_rng(key+28557)
 h=size*[.092,.232,.082][var]*(1+.072*sin(phase))
 w=size*[.049,.077,.034][var]*(1+.069*cos(phase))
 waist=top+z*h*.5
 fruits.append([*map(float,waist[[0,2,1]]*[1,1,-1]),float(h)])
 tags.append(tag)
 blockers.append((waist,w*[1.14,1.34,1.12][var],h,z))
 if var==1 and not lod:
  # A continuous many-carpelled fruit. Shared edges between neighbouring areoles.
  from scipy.spatial import SphericalVoronoi
  n=int((236+27*cos(phase*2))*size+18*sin(phase))
  j=np.arange(n)
  c=1-2*(j+.5)/n
  a=j*2.399963+phase+gen.uniform(-.044,.044,n)
  d=np.sqrt(1-c*c)
  sites=norm(np.c_[d*np.cos(a),d*np.sin(a),c]+gen.normal(0,.017,(n,3)))
  cells=SphericalVoronoi(sites)
  cells.sort_vertices_of_regions()
  # The barycentric dual keeps very short Voronoi edges from collapsing to a
  # single float32 position. Three neighbouring carpels share every corner.
  bary=np.zeros_like(cells.vertices)
  for i,region in enumerate(cells.regions):bary[region]+=sites[i]
  cells.vertices=norm(bary)
  def envelope(q):
   u,v,s=q.T; t=(s+1)*.5; ang=np.arctan2(v,u)
   girth=w*(1-.319*s-.084*s*s+.048*u+.036*np.cos(ang*3+phase+3*t)*(1-s*s))
   return top+np.outer(girth*u+w*.178*np.sin(pi*t)*np.cos(phase)+w*.197*t*t,x)+np.outer(girth*v*.914,y)+np.outer(h*(t+.046*np.exp(-22*t)+.035*u*t),z)
  def green(q):
   u,v,s=q.T
   light=np.clip(.21+.414*ripe+.168*s+.106*np.sin(u*7+v*5+phase)+.078*np.sin(s*16+3*v),0,1)
   return mix(rgb(0x255d29),rgb(0x9fb749),light[:,None])
  V=[envelope(cells.vertices)];C=[green(cells.vertices)*.905];F=[]
  offset=len(cells.vertices)
  for k,region in enumerate(cells.regions):
   edge=np.array(region)
   pole=sites[k]
   if np.cross(cells.vertices[edge[0]]-pole,cells.vertices[edge[1]]-pole)@pole<0:edge=edge[::-1]
   shell=cells.vertices[edge]
   outward=unit(x*pole[0]+y*pole[1]+z*(.64*pole[2]+.18))
   lean=unit(z-outward*(outward@z)+x*.45*sin(k)+y*.25*cos(phase+k))
   bend=gen.uniform(.0023,.0064)*size*(.54 if tag==3 else 1)
   length=gen.uniform(.0037,.0112)*size*(.83+.17*cos(phase+k*.7))*(.59 if tag==3 else 1)*(.26+.74*min(1,3*(pole[2]+1)))
   tone=green(pole[None])*gen.uniform(.954,1.058)
   for frac,rise,shift,shade in [(.22,.00044,0,1.02),(.54,.00102,0,1.04),(.757,.00239,.036,1.128),(.893,.0027+.54*length,.29,1.196)]:
    ring=envelope(norm(mix(shell,pole,frac)))+outward*rise+lean*shift*bend
    V.append(ring);C.append(np.broadcast_to(tone*shade,ring.shape))
    new=np.arange(len(edge))+offset;offset+=len(edge)
    for a,b,e,f in zip(edge,np.roll(edge,-1),new,np.roll(new,-1)):F.extend([(a,b,f),(a,f,e)])
    edge=new
   V.append(envelope(pole[None])+outward*(.0024+length)+lean*bend)
   C.append(mix(tone,rgb(0x5b3915),.88))
   F.extend((a,b,offset) for a,b in zip(edge,np.roll(edge,-1)))
   offset+=1
  emit('Fruit',np.vstack(V),F,np.vstack(C))
 else:
  Q,F=globe(*[[(42,30),(10,7),(6,4)],[(44,32),(15,11),(8,6)],[(36,26),(9,7),(5,4)]][var][lod])
  u,v,s=Q.T; t=(s+1)*.5; rr=np.hypot(u,v)
  a=np.arctan2(v,u)+phase
  if var==0:
   # Pale green Lò Rèn, faint lilac blush, depressed poles and radiating stigma.
   radius=w*rr*(1-.032*s+.012*np.cos(8*a)*t**4+.013*np.sin(3*a+2*t))
   depth=h*(t+.046*np.exp(-51*t)-.044*t**36+.005*t**10*np.cos(8*a)*rr)
   milk=np.clip(.81*ripe+.23*s+.16*rr*np.sin(a+1.16)+.055*np.sin(7*a+2*t)*rr,0,1)
   C=mix(rgb(0x70a547),rgb(0xe9e4a0),milk[:,None])
   blush=np.clip((.56*s+.367*u+.16*np.sin(3*a)*rr+.46*ripe-.33)*1.6,0,.85)
   C=mix(C,rgb(0xc08285),blush[:,None])
   C*=1+gen.normal(0,.024,(len(Q),1))
   offset=.026*w*np.sin(pi*t)
  elif var==1:
   radius=w*rr*(1-.319*s-.084*s*s+.048*u+.036*np.cos(3*a+3*t)*(1-s*s))
   depth=h*(t+.046*np.exp(-22*t)+.035*u*t)
   offset=w*(.178*np.sin(pi*t)*cos(phase)+.197*t*t)
   C=mix(rgb(0x35672c),rgb(0xabb943),np.clip(.21+.414*ripe+.168*s+.11*np.sin(u*7+v*5+phase),0,1)[:,None])
   C*=1+gen.normal(0,.097,(len(Q),1))
  else:
   radius=w*rr*(1-.105*s+.077*rr**2+.016*np.sin(6*a)*rr+.014*np.cos(3*a+t))
   depth=h*(t+.037*np.exp(-27*t)-.014*t**41)
   rust=np.clip(.068+ripe*.73+.135*s+.133*np.sin(6*u+5*v+phase)+.048*np.cos(9*a+4*t),0,1)
   C=mix(rgb(0x684629),rgb(0xb88654),rust[:,None])
   C*=1+gen.normal(0,.087,(len(Q),1))
   offset=w*.076*np.sin(pi*t)*cos(phase)
  emit('Fruit',top+np.outer(radius*np.cos(a-phase)+offset,x)+np.outer(radius*np.sin(a-phase)*(.914 if var==1 else 1),y)+np.outer(depth,z),F,C)
 if lod:return
 # Persistent calyx: small green sepals in star apple, two whorls of three in sapodilla.
 if var!=1:
  for j in range([5,0,6][var]):
   a=phase+tau*j/[5,1,6][var]
   d=x*cos(a)+y*sin(a); side=np.cross(z,d)
   L=w*(.246 if not var else (.395 if j%2 else .491))
   U,E=np.meshgrid(np.linspace(0,1,9),np.linspace(-1,1,7),indexing='ij')
   rad=.0017+L*U
   lift=(.043 if var==0 else .039)*h+rad**2/(w*4)-.0021-.0016*E**2-.0028*U**5
   if var==2:lift+=.0013*(j%2)
   patch=top+d*rad[:,:,None]+side*(E*L*.36*(.28+.72*np.sin(pi*U)**.65))[:,:,None]+z*lift[:,:,None]
   tone=mix(rgb(0x594422 if var else 0x49551e),rgb(0xb68747 if var else 0x98a039),(.09+.51*U+.14*E**2+.17*(E==0))[:,:,None])
   emit('Calyx',patch,quilt(9,7),tone)
  bot=top+z*h*(.957 if var==0 else .987)
  ellipsoid(bot,x*.0026,y*.0023,z*.00153,rgb(0x573117),10,6)
  for j in range(8 if not var else 1):
   a=phase+tau*j/8; d=x*cos(a)+y*sin(a)
   ellipsoid(bot+.0022*d+.00028*z,d*.00252,np.cross(z,d)*.00049,z*.00052,rgb(0x83502c),8,4)
 else:
  ellipsoid(top+.008*z,.012*x,.012*y,z*.007,rgb(0x567328),13,7)
def stalk(pts,w,tone,tag,size,ripe):
 # A woody stem widens with the bearing load and the maturity of the fruit.
 w*=.83+.13*size+.092*ripe+.087*cos(tag*1.86+model)
 offset=clearance.get((model,tag),np.zeros(3))
 pts=np.asarray(pts)+np.array([0.,.22,.84,1.])[:,None]*offset
 path=CubicSpline(np.arange(len(pts)),pts)(np.linspace(0,len(pts)-1,quality(10,4,3)))
 t=np.linspace(0,1,len(path))
 widths=w*(1.03-.407*t+.605*t**8+.18*np.exp(-((t-.27)/.089)**2))
 stemwood(path,widths,rgb(tone))
 return offset
# Route two stalks around neighbouring wood in the leaning crowns.
clearance={(7,7):-Z*.084,(8,76):pt(.048,-.024,0)}
tags=[]
skip={1:{2,8},7:{2},6:{75}}
if habit!=1:
 if var==1:
  # Annona muricata also bears directly on old wood, below the crown.
  sites=[(axis(t),a,rad(t)+.129) for t,a in [(.191 if not aged else .213,-1.41),(.345,-2.89),(.484,-.32),(.612,1.42)]]
  for j,(path,*_) in enumerate(limb_nodes[:-2]):
   for k in ([4,8] if j%3==0 else [6]):
    sites.append((path[k],radians(limbs[j][1])+(-1 if j%2 else 1)*1.34,.097))
  for tag,(origin,az,reach) in enumerate(sites):
   if tag in skip.get(model,[]):continue
   seed(312+tag*19+model*3)
   d=vec(az)
   top=origin+reach*d-Z*R(.084,.13)
   size,phase,ripe=R(.76,1.171),az+.77,R(.15,.93)
   offset=stalk([origin,origin+d*reach*.61-.011*Z,top+.045*Z-.012*d,top-.024*Z],.0113,0x6c743b,tag,size,ripe)
   fruit(top,-Z+.295*d,size,phase,ripe,tag,offset)
 else:
  for branch,(j,k,a) in enumerate(branchinfo):
   ix=7*j+k-4
   if ix in skip.get(model,[]) or not laden(j,k):continue
   seed(478+model*109+ix*53)
   origin=fruiting_tip(branch)
   az=a+R(-.417,.417)
   d=vec(az);left=vec(az+pi/2)
   n=2 if ix%5==(1 if var==0 else 2) else 1
   for m in range(n):
    side=(2*m-1 if n==2 else 0)*left
    top=origin+d*R(.041,.078)+side*(.064 if not var else .056)-Z*R(.042,.087)
    size,phase,ripe=R(.811,1.1),az+.76,R(.22,1.)
    offset=stalk([origin,origin+.026*d-.008*Z+side*.021,mix(origin,top,.65)+d*.009,top-.011*Z],.0041,0x677535 if var==0 else 0x826234,ix,size,ripe)
    fruit(top,-Z+.149*d+side*.109,size,phase,ripe,ix,offset)
focus=[]
for i in sorted(range(len(fruits)),key=lambda i:-fruits[i][2]+.145*fruits[i][1]):
 if all(dist(fruits[i][:3],fruits[j][:3])>.34 for j in focus):focus.append(i)
 if len(focus)==5:break

# Select an open front-facing crop at the outer edge first.
focal={}
if model in focal:
 order=focal[model]
 focus=[focus[j] for j in order]
leafCount=0
def foliage(path,angle,serial):
 global leafCount
 outer=habit!=1 and sprays[serial][4]==3 and laden(*branchinfo[parents[serial]][:2])
 gen=np.random.default_rng(12917+habit*812+serial*117+var)
 D=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
 juvenile=(serial%7==1 or serial==len(sockets)) if habit==1 else (
  (parents[serial]*17+model)%23==2 or (serial*17+5*model)%59==1)

 # Simple alternate leaves. Annona in two ranks, Manilkara with crowded shoot tips.
 count=(int(gen.integers(8,12)) if habit==1 else int(gen.integers(*[(21,29),(16,23),(22,30)][var])))
 if habit!=1 and D[-1]<.25:count=max(10,int(count*.68))
 t=(1-np.linspace(.97,.009,count)**[1.19,1.03,1.79][var])[:,None]
 pivot=np.column_stack([np.interp(t.ravel()*D[-1],D,path[:,k]) for k in range(3)])
 turn=angle+np.arange(count)[:,None]*2.39996+gen.uniform(-.31,.31,t.shape)
 if var==1:
  turn=angle+1.35+(np.arange(count)%2)[:,None]*pi+.37*np.sin(4*t)+gen.uniform(-.28,.28,t.shape)
 length=gen.uniform(.79,1.147,t.shape)*[.179,.167,.17][var]*(1-.19*t**7)
 if habit==1:length*=.758
 width=length*gen.uniform(.88,1.108,t.shape)*[.249,.218,.178][var]
 y=gen.uniform(-.96,.12,t.shape)+[.42,.61,.93][var]*t**3
 if var==2:y+=.15
 if habit!=1:
  y-=.19*(1-t)**2
  y+=.16*t**4 if juvenile else .052*t**4
 d=np.hstack([np.cos(turn),np.sin(turn),turn*0])
 tip=norm(d+Z*y+(.16 if var==1 else .035)*vec(angle))
 across=norm(np.cross(Z,tip))
 perp=norm(np.cross(tip,across))
 roll=gen.uniform(-.81,.81,t.shape)*(.72 if var==0 else .93)
 twist=gen.uniform(-.72,.72,t.shape)
 arch=gen.uniform(.106,.269,t.shape)*[.627,.691,.702][var]
 camber=gen.uniform(.14,.325,t.shape)
 hue=mix(rgb([0x113822,0x0d3d24,0x153b1e][var]),rgb([0x73903d,0x679142,0x779637][var]),gen.uniform(.08,.84,t.shape))
 hue=mix(hue,rgb(0x99b154),t**6*.413)
 if habit==1:hue=mix(hue,rgb(0xa1bd45),.128)
 if juvenile:hue=mix(hue,rgb([0xae8048,0xab7c49,0xa78b49][var]),t**2*.78)
 if juvenile:
  if var==0:
   copper=mix(rgb(0x754125),rgb(0xb78b48),gen.uniform(.0,1.,t.shape))
   hue=mix(hue,copper,np.clip((t-.22)*1.14+.14*np.sin(turn),0,.85))
   hue=mix(hue,rgb(0x86943b),.28*(1-t))
   arch*=1+.21*np.cos(turn)
  if var==1:
   camber+=.083*t**3
   width*=1-.187*t**4
   hue=mix(hue,rgb(0xdb8e69),.41*t**3)
   twist+=.21*t
 if var==2:
  hue*=np.array([.846,.946,1.087])
  arch*=1.18
  twist+=.163*np.sin(turn*3)
 elif var==1:hue*=np.array([1.012,1.021,.92])
 hue*=.806+.246*min(1,pivot[-1,2]/H)+.061*cos(angle)
 hue*=gen.uniform(.81,1.104,t.shape)
 ageing=.65*np.clip((.33-t)*2.2,0,1)*(1+.31*cos(serial))
 hue=mix(hue,rgb([0x727334,0x657329,0x887237][var]),ageing)
 if not juvenile and serial%17==1:hue=mix(hue,rgb(0xa98138),.37*(1-t))

 variant=gen.integers(0,3,t.shape)
 keep=np.ones(count,bool)
 if habit!=1 and lod==1:
  keep[(np.arange(count)+serial)%10>=[4,5,4][var]]=False
 if lod==2 and habit!=1:
  keep[(np.arange(count)+serial)%10>=[3,4,3][var]]=False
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
    shapeWidth=max(.082,1.01*sin(pi*u**[1.056,.945,1.29][var])**[.606,.767,.602][var]+.052)
   V.append(pos+width*e*shapeWidth*tangentB*1.105-up*(1-e*e)*width*camber*sin(pi*f)+up*width*(.064+.031*np.cos(8*turn))*(e**2)*np.sin(15*f+turn)*sin(pi*f))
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
  if np.linalg.norm(mid-pivot[-1])>D[-1]+1.05:continue
  q=np.concatenate([centre,(centre[:,1:]+centre[:,:-1])*.5],axis=1)-mid
  along=(q*z).sum(2)
  lateral=np.linalg.norm(q-along[:,:,None]*z,axis=2)
  gap=fruit_scale*(.94 if outer and var!=1 else 1.02)
  keep&=np.min((along/(height*.66*gap+width*1.42))**2+(lateral/(radius*1.16*gap+width*1.42))**2,axis=1)>1
  # Leave a narrow shaft of daylight above a crop, without cutting out whole sprays.
  sky=q[:,:,2]
  window=np.linalg.norm(q[:,:,:2],axis=2)
  if not outer:keep&=~np.any((sky>0)&(sky<.43)&(window<([.094,.115,.089][var]+width*.84)),axis=1)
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
# Axillary cymes in star apple, solitary bells in sapodilla and fleshy
# three-part whorls borne on old wood in soursop. All sizes are metres.
flowerSites=[]
def bloom(anchor,d,scale,key,bud=False):
 rng=random.Random(key)
 stem_len=[.022,.066,.028][var]*scale
 axis=unit(d-Z*(.49+rng.random()*.78))
 u=unit(np.cross(Z,axis));v=np.cross(axis,u)
 base=anchor+stem_len*axis
 radius=[.0066,.024,.0064][var]*scale
 path=[anchor,anchor+axis*stem_len*.51+Z*stem_len*.12,base]
 mesh=tube(np.array(path),radius*np.array([.156,.114,.152]),5)
 emit('Blossoms',mesh,rings(3,5),rgb(0x738034))
 def bulb(o,w,h,tone):
  q,f=globe(9,6)
  emit('Blossoms',o+q@np.array([w*u,w*v,h*axis]),f,tone*(.88+.13*q[:,2:]))
 bulb(base,radius*.53,radius*.40,rgb([0x77813d,0x6a852a,0x875334][var]))
 if not bud:
  mid=base+radius*axis*[.40,.78,.81][var]
  flowerSites.append([*map(float,mid[[0,2,1]]*[1,1,-1]),float(radius),*map(float,axis[[0,2,1]]*[1,1,-1])])
 if bud:
  bulb(base+axis*radius*.61,radius*.59,radius*.86,rgb([0xc7c574,0x9bac47,0xd2c88b][var]))
  return
 for layer,n in enumerate([[5],[3,3],[6]][var]):
  for petal in range(n):
   a=(petal+layer*.5)*tau/n+rng.uniform(-.05,.05)
   side=u*cos(a)+v*sin(a);cross=np.cross(axis,side)
   t,e=np.meshgrid(np.linspace(0,1,7),np.linspace(-1,1,5),indexing='ij')
   arch=np.sin(pi*t)
   extent=radius*rng.uniform(.91,1.11)*(.71 if layer else 1.)
   spread=[.18+.85*t,.20+.56*t+.27*arch,.31+.31*t+.28*t**5][var]
   rise=[.12+.42*t+.18*arch,.07+1.44*t,.02+1.52*t-.19*t**6][var]
   width=[.354,.81,.37][var]*(.4+.6*arch)*np.maximum(.04,1-t**7)
   pos=base+extent*(side*spread[:,:,None]+cross*(e*width)[:,:,None]+axis*(rise+.105*e**2*arch)[:,:,None])
   col=mix(rgb([0xb19d42,0x688535,0xc8ac68][var]),rgb([0xfffae0,0xced06a,0xfff6cb][var]),(.18+.76*t-.088*e**2)[:,:,None])
   emit('Blossoms',pos,quilt(7,5),col)
 bulb(base+axis*radius*.32,radius*.305,radius*.33,rgb(0xf3bc4f if var!=1 else 0xc8b460))
 if var!=1:
  for stamen in range(5):
   a=tau*stamen/5
   bulb(base+radius*(axis*.57+.231*(u*cos(a)+v*sin(a))),radius*.071,radius*.14,rgb(0xd79025))
clusters=0
if not lod and habit!=1:
 if var==1:
  for i,t in enumerate([.284,.431,.542,.677,.737]):
   d=vec(-1.03+i*2.31+habit*.64)
   origin=axis(t)+d*rad(t)*.74
   if any(np.linalg.norm(origin-m)<.33 for m,*_ in blockers):continue
   bloom(origin,d+Z*.21,1.34,217+i,i%3==1)
   clusters+=1
 else:
  for i,desc in enumerate(woodmeta['shoots']):
   if i in dry_shoots or (i+model*3)%11!=4:continue
   shoot=getAxis(desc)
   origin=shoot[-2]
   if any(np.linalg.norm(origin-m)<.23 for m,*_ in blockers):continue
   for q in range(3 if var==0 else 1):
    bloom(origin,vec(sprays[i][1]+q*1.87+.75),1.3+.17*cos(i+q),831+i*7+q,(i+q)%4==1)
   clusters+=1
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
 piles=[vec(R(0,tau))*R(1.96*r,[1.66,1.32,1.04][var]) for i in range(9)]
 for j in range(0 if habit==1 else quality([54,48,23][var],[15,12,7][var],0)):
  o=piles[j%9]+vec(R(0,tau))*R(.06,.639)*S+Z*.002
  d=vec(R(0,tau))*R(.109,.259)*S
  b=np.cross(Z,d)*(.096)
  col=rgb(pick([0x9a7a28,0xa79a46,0x9f8836,0x7c913a]))
  emit('Litter',[o,o+d*.54-b,o+d*.91-b*.723+Z*.008,o+d+Z*.014,o+d*.94+b*.71+Z*.011,o+d*.53+b,o+d*.58+Z*.003],[[6,i,(i+1)%6] for i in range(6)],col)
g=dict(asset=dict(version='2.0',generator='Nông Bách Chí / Vườn miệt '+'V3'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 light=.952-(.158 if not var else .56)*fissure-.399*groove+.065*noise(27,3,drift)+.037*pore+.063*fine+.018*noise(256,201)
 light+=.136*(np.roll(groove,1,1)-np.roll(groove,-1,1))
 light=np.clip(light,.31,1.18)
 scar=noise(124,28)
 light*=1-(.087 if var!=2 else .146)*np.clip((scar-.61)*5.,0,1)*np.clip((groove+.15)*1.6,0,1)
 # Broken plates of bark, narrow transverse checks and pale lichen.
 checks=np.clip(.13-abs(noise(18,58,drift)),0,.13)*np.clip(noise(9,17)+.12,0,1)
 light-=checks*[.51,.46,1.18][var]
 light+=.032*noise(19,23)*np.clip(lichen+groove,0,1)
 if var==0:light=.151+.858*light+.034*pore
 if var==1:light=.38+.61*light+.043*pore;lichen*=.68
 if habit==1:light=.74+.254*light;lichen*=.08
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 k=np.floor(u*6)
 x=((u*6)%1-.5)/.419
 y=(v-.022)/.956
 t=np.clip((y-.075)/.925,0,1)
 x=x-.045*np.sin(5*t+k)*np.sin(pi*t)
 curve=np.sin(pi*t**([1.056,.945,1.29][var]+.066*np.cos(5*k)))
 margin=curve**[.606,.767,.602][var]*(.91+.051*np.cos(7*t+k))
 margin=np.maximum((.069+.013*var)*(1-t)**4,margin)
 bite=.028*np.sin(41*t+k*14)*np.sin(9*t+k)*np.sin(pi*t)**2
 margin*=1+bite-.068*np.exp(-((t-.36-.109*k)/.039)**2)*(x<0)
 alpha=np.clip(.5+85*(margin-abs(x)),0,1)*(y>=0)*(y<1)
 centre=np.exp(-(x/(.012+.025*(1-t)))**2)
 veins=[12,10,18][var]*t-abs(x)*(1.11+.54*t)-.29*x*x+.285*np.sin(8*t+k)+np.sign(x)*.21
 vein=np.exp(-19*np.sin(veins*pi)**2)*(1-.48*abs(x))
 light=.897+.227*centre+[.172,.21,.171][var]*vein+.037*np.tanh(x*19)-.068*abs(x)+.029*np.sin(6*t+k)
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
 if name=='Fruit':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=[.34,.57,.88][var]
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .93
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=len(g['materials'])-1)]))
 if name=='Leaves' and lod==0:
  # A second single-sided surface preserves the sage underside in GLB and Blender.
  g['materials'][-1]['doubleSided']=False
  copper=(colors*.22+np.array([86.,44.,15.])*(.52+colors[:,1:2]/161.)) if var==0 else colors*.47+np.array([43.,49.,18.])*(.71+colors[:,1:2]/185.)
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
