"""Orchard trees of Vietnam. Metres, z up. python3 garden.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
model,lod=map(int,sys.argv[1:3])
habit,var=divmod(model,3)
if model not in range(9) or lod not in range(3):raise SystemExit('python garden.py [0..8] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['chom-chom', 'mang-cut', 'nhan', 'chom-chom-con', 'mang-cut-con', 'nhan-con', 'chom-chom-nghieng', 'mang-cut-nghieng', 'nhan-nghieng']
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
H=[3.81,4.94,3.46][var]
r=[.176,.157,.195][var]
idx=var
aged=False
S=[.827,.742,.85][var]
bark=rgb([0x75503a,0x534237,0x72614b][var])
profile=[
 [(0,0),(.093,.016),(.176,.101),(.102,-.083),(-.103,-.14),(-.302,-.25)],
 [(0,0),(.029,.021),(.011,.084),(.036,.01),(.117,-.048),(.113,-.112)],
 [(0,0),(-.051,-.037),(.112,-.18),(.18,.04),(.28,.17),(.26,.11)]][var]
if habit==1:
 H,r,S=[(1.143,.018,.317),(1.045,.018,.31),(1.097,.02,.357)][var]
 aged=False
 bark=rgb([0x817443,0x958257,0x718044][var])
 profile=[[(0,0),(.014,.016),(.028,.006),(.011,-.012),(-.027,.017),(-.014,.008)],
          [(0,0),(-.008,.01),(-.021,.016),(-.014,.002),(.009,-.016),(.017,-.005)],
          [(0,0),(.022,.018),(.009,-.005),(-.021,-.006),(.015,.011),(.052,.019)]][var]
elif habit==2:
 H,r,S=[(3.26,.21,.904),(4.36,.192,.78),(3.048,.236,.909)][var]
 aged=True
 profile=[[(0,0),(.202,.051),(.51,.061),(.894,-.06),(1.11,-.15),(1.143,-.177)],
          [(0,0),(-.173,.018),(-.597,-.062),(-.829,.164),(-1.022,.2),(-1.324,.279)],
          [(0,0),(.31,.063),(.856,.185),(1.226,.237),(1.557,.061),(1.875,-.063)]][var]
if habit!=1:r*=[.88,.92,.85][var]
curve=CubicSpline(np.linspace(0,1,len(profile)),profile,bc_type='natural')
seed(3181+var+habit*426)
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
  f=f+(.53 if aged else .56)*length*np.maximum(0,1-max(0,z)/(r*3.96))**2.21*np.exp((np.cos(delta)-1)*29)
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
  heights=[(.015,1.76),(.15,1.12),(.286,.61),(.41,.256),(.55,.02),(.68,-.137),(.788,-.246),(.913,-.384),(1.04,-.66)]
  for f,h in heights:
   drift=(.57*sin(6.6*f)+.21*sin(14*f+j))*f*twist+curve1*f*f
   z=R0*(h*depth+.124*sin(12*f+a)*f-.092*f*(1+sin(2*a)))
   if habit==1:z-=R0*(.045+.63*f)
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

   if not lod and k==4 and j%2==0:
    p=fork[1]
    small=[p,p+.49*R0*D-Z*.031*R0,p+.87*R0*D+.31*side*R0-Z*.054*R0,p+1.31*R0*D+.53*side*R0-Z*.21*R0]
    wood(small,R0*np.array([.079,.061,.042,.014]),'Roots',6)
def woodcolor(a,z,F,t):
 v=bark*(1-(.16 if not var else .299)*F+.049*np.sin(a*7+.71*z)+.063*np.cos(5*a+z))[:,None]
 fissure=np.sin(23*a+z*3.18+1.76*np.sin(a*7-2*z)+.42*np.cos(14*z-5*a))
 scale=(.061 if habit==1 else [.19,.128,.245][var])
 v*=1-scale*(np.maximum(0.,fissure)**3*(.71+.29*np.cos(8*z+a*6)))[:,None]
 v=mix(v,rgb(0xA48A63),.41*t**.91)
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
  for az,b,h in [] if habit==1 else [(-1.34,.222,.34 if aged else .152),(-2.55,.412,.18),(-.97,.504,.13),(.81,.132,.231),(1.38,.35,.112),(-2.34,.079,.165),(-.61,.303,.106)]:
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
# Single leader, low spreading scaffold, ascending canopy.
rootwood(r)
limbs=[];sprays=[];branchinfo=[]
count=[[12,15,12],[4,5,6],[12,14,11]][habit][var]
for j in range(count):
 seed(12537+habit*371+var*101+j*13)
 f=j/(count-1)
 t=[.172,.209,.227][var]+f*[.754,.725,.716][var]+R(-.014,.014)
 a=2.398*j+[2.97,.16,-.91][var]+R(-.27,.26)
 if var==1 and habit!=1:a=(j//2)*1.428+(j%2)*pi+.33+R(-.22,.22)
 reach=[1.846,1.742,2.136][var]*(1-.762*f**[1.86,1.21,2.64][var])*R(.9,1.14)
 lift=[1.105,.573,1.257][var]*(1-.42*f)+R(-.29,.31)
 if habit==1:
  t=[[.363,.414,.667,.706],[.306,.423,.539,.662,.758],[.25,.331,.465,.565,.657,.758]][var][j]
  if var==2:t=[.218,.306,.471,.529,.698,.811][j]
  a=[[-.26,2.64,-2.07,.85],[-2.7,.17,2.07,-1.31,.53],[.47,-2.62,-1.13,2.15,-.33,-2.15]][var][j]
  reach=[.26,.217,.266][var]*(1-.43*f)*R(.85,1.075)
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
  reach*=(1.092+.238*alignment)
  lift=lift*.815+.122-.23*alignment+.25*sin(3*j)
 limbs.append((t,degrees(a),reach,t*H+lift,.11))
# Crop placement is seeded before skinning so twig bends and fruit tags agree at all levels.
def laden(j,k):
 if habit==1 or j>=count-1:return False
 if var==1:return k in (7,9,10) or (j%3==1 and k==6)
 return k==10 or (j in ([2,6] if var==0 else [1,4,7]) and k==8)
for j,(t,az,reach,high,_) in enumerate(limbs):
 seed(1759+habit*363+101*j+var*17)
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
  if var==2 and habit!=1:rise-=.17*q**2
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
  if var==0 and k>=7:up-=.085+.052*cos(k*1.76+j)
  if laden(j,k):up-=[.105,.061,.134][var]*(1+.36*cos(k+2*j))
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
   bearing=h==3 and laden(j,k)
   if bearing:
    # Reach the outer canopy first, then arc down under the weight of the crop.
    direction=orient+.22*sin(5*j+k)
    length=length*.53+[.393,.303,.428][var]+.052*cos(j*4.4+k)
    dz=.038+.083*sin(3*j+.924*k)-[.078,.03,.114][var]
   paths=np.array([root+vec(direction)*q*length+Z*(dz*q+(.125 if bearing else .065)*sin(pi*q))+side*.048*sin(q*3) for q in np.linspace(0,1,[7,4,3][lod])])
   sprays.append((paths,direction,j,k,h))
   if lod<2:
    twigs.append((paths,np.linspace(min(.013*S,w2*.39),.0029*S,len(paths)),rgb(0x7c6238),[],h==3))
woodmeta=joined()
vertices=groups['Trunk'][0][0]
def getAxis(desc):
 off,num,n=desc
 return vertices[off:off+num*n].reshape(num,n,3).mean(1)
sockets=[getAxis(a) for a in woodmeta.get('sockets',[])]
assert len(sockets)==len(branchinfo)
if lod<2:assert len(woodmeta.get('shoots',[]))==len(sprays)
def fruiting_tip(ix):
 n=4*ix+3
 if lod==2:return sprays[n][0][-1]
 return getAxis(woodmeta['shoots'][n])[-1]
# Peduncles are anchored to the final, smoothed wood. Measurements in metres.
from fork_skin import tube
fruits=[];blockers=[];serial=0
def stemwood(path,widths,tone):
 n=quality(7,5,3)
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
def fruit(top,down,size,az,ripe,tag):
 global serial
 serial+=1
 z=unit(down);x=unit(vec(az)-z*(vec(az)@z));y=np.cross(z,x)
 key=tag*101+sum(t==tag for t in tags)+31*model
 phase=key*1.931
 gen=np.random.default_rng(key+28557)
 size*=[1.25,1.10,1.25][var]
 h=size*[.044,.063,.0281][var]*(1+.036*sin(phase))
 w=size*[.0187,.0358,.01435][var]*(1+.037*cos(phase))
 waist=top+z*h*.5
 fruits.append([*map(float,waist[[0,2,1]]*[1,1,-1]),float(h)])
 tags.append(tag)
 if var==1:blockers.append((waist,w*1.32,h,z))
 Q,F=globe(*[[(16,11),(11,7),(7,5)],[(35,25),(22,14),(12,8)],[(15,10),(10,7),(7,5)]][var][lod])
 def surface(Q):
  u,v,s=Q.T
  ang=np.arctan2(v,u)+phase
  radial=np.sqrt(np.maximum(0,1-s*s))
  # Slightly asymmetric arils, uneven shoulder, shallow pedicel depression.
  swell=1+radial*(.023*np.cos(ang*2+.25*s)+.014*np.sin(ang*3-1.2*s))-[.054,.019,.009][var]*s
  if var==1:swell+=.009*radial*np.sin(6*ang+.24*s)
  depth=s+.089*np.exp(-(1+s)*20)-[.022,.077,.019][var]*np.exp(-(1-s)*18)
  return waist+(u[:,None]*x+v[:,None]*y)*w*swell[:,None]+z*(h*.5*depth[:,None])+x*(.031*w*(1-s*s))[:,None]
 V=surface(Q)
 u,v,s=Q.T
 a=np.arctan2(v,u)+phase
 speckle=gen.normal(0.,[.041,.025,.061][var],len(Q))
 if var==0:
  blush=np.clip(ripe+.084*s+.081*np.sin(a*2+s),0,1)
  C=mix(rgb(0xf09919),rgb(0xbb0824),blush[:,None])
  C=mix(C,rgb(0xff5331),(.128+.084*np.cos(a*3-s))[:,None])
  C=mix(C,rgb(0x97b52d),np.clip((.34-blush)*3.5,0,.89)[:,None])
 elif var==1:
  # Dark plum pericarp with a warmer bloom. Keep the unripe intermediate hues.
  blend=np.clip(ripe+.072*np.sin(3*a+2*s)+.089*s,0,1)
  C=mix(rgb(0x9a2c3e),rgb(0x381b39),blend[:,None])
  C=mix(C,rgb(0xa88645),(.64*np.clip(.48-blend,0,1))[:,None])
  C*=1-.23*np.exp(-((s[:,None]+.84)/.18)**2)
 else:
  C=mix(rgb(0x97602a),rgb(0xf1c478),np.clip(.93*ripe+.088*np.sin(2*a-s)+.08*s,0,1)[:,None])
  C=mix(C,rgb(0x794c23),(.45*np.exp(-((1+s)*16)))[:,None])
  if not lod:
   stain=np.sin(a*7+.341+8*s)*np.cos(15*s+3.1*a)
   C*=1+.077*stain[:,None]
   C[gen.random(len(Q))<.091]*=.682
   V+=Q@np.array([x,y,z])*w*(.012*stain+.005*np.sin(34*a))[:,None]
 C*=(1+speckle+.035*np.sin(5*a+11*s)-.044*s)[:,None]
 N=norm(Q@np.array([x,y,z*w/(h*.5)]))
 emit('Fruit',V,F,C,N)
 q=[.0023,.0057,.00186][var]*size
 collar=top+z*h*.037
 stemwood([collar-1.6*q*z,collar-.71*q*z,collar+.24*q*z,collar+1.05*q*z],[.59*q,.79*q,1.32*q,1.13*q],rgb([0x85572c,0x728334,0x805427][var]))
 if var==0:
  # Curved, tapered spinterns. Bases penetrate the rind, green tips bend
  # away from the pole, with a separate twist and a curl for each filament.
  n=quality(124,49,22)
  i=np.arange(n); t=(i+.5)*1.926/n-.963
  a=i*2.39996+phase+gen.uniform(-.094,.094,n)
  dots=norm(np.stack([np.cos(a)*np.sqrt(1-t*t),np.sin(a)*np.sqrt(1-t*t),t],1)+gen.normal(0,.023,(n,3)))
  out=norm(dots@np.array([x,y,.86*z]))
  base=surface(dots)-out*w*quality(.062,.116,.179)
  tangent=norm(np.cross(out,z))
  tilt=gen.uniform(-1.8,1.8,(n,1))
  lean=norm(tangent*np.cos(tilt)+np.cross(out,tangent)*np.sin(tilt)+.35*z)
  side=norm(np.cross(out,lean))
  reach=w*gen.uniform(.447,.736,(n,1))*(1-.192*t[:,None]**4)
  curve=gen.uniform(.43,.98,(n,1))
  spin=gen.uniform(-.56,.56,(n,1))
  R0=w*gen.uniform(.052,.081,(n,1))*quality(1.,1.29,1.72)
  angle=tau*np.arange(3)/3
  fade=np.clip(ripe*.73+gen.uniform(-.36,.38,(n,1)),0,1)
  root=mix(rgb(0xfaa816),rgb(0xe61328),fade)
  root=mix(root,rgb(0x96b536),np.clip((.33-ripe)*3.5,0,.91))
  tip=mix(rgb(0x9dbf32),rgb(0xacb642),fade)
  tip=mix(tip,rgb(0x657c1e),gen.uniform(.1,.59,(n,1)))
  V=[];C=[];Ns=[]
  for f in [[0,.26,.59,.84,1.],[0,.44,.78,1.],[0,.56,1.]][lod]:
   pos=base+reach*(out*(f-.412*f**4)+lean*curve*f**2+side*spin*f**3)
   axial=norm(out*(1-1.648*f**3)+lean*2*curve*f+side*spin*3*f*f)
   t1=norm(np.cross(axial,side));t2=np.cross(axial,t1)
   normals=t1[:,None,:]*np.cos(angle)[None,:,None]+t2[:,None,:]*np.sin(angle)[None,:,None]
   V.append(pos[:,None,:]+normals*(R0*(.069+.947*(1-f)**1.25))[:,:,None])
   Ns.append(norm(normals+.48*out[:,None,:]))
   c=mix(root,tip,np.clip((f-.37-.26*fade)*2.58,0,1))*(.84+.235*sin(pi*f))
   C.append(np.repeat(c[:,None,:],3,axis=1))
  # The last arc terminates in one tapered point instead of a hollow ring.
  m=3*(len(V)-1)
  idx=np.arange(3)
  head=np.column_stack((m-3+idx,m-3+(idx+1)%3,idx*0+m))
  polys=np.vstack((rings(len(V)-1,3),head))
  faces=(polys[None]+(m+1)*i[:,None,None]).reshape(-1,3)
  def close(rows,apex):return np.concatenate((np.stack(rows[:-1],1).reshape(n,m,3),apex[:,None,:]),1).reshape(-1,3)
  emit('Calyx',close(V,pos),faces,close(C,c),close(Ns,axial))
 elif var==1:
  # Two opposite pairs of persistent leathery sepals clasp the shoulder.
  for j in range(4):
   azm=phase+j*pi*.5
   d=x*cos(azm)+y*sin(azm);b=np.cross(z,d)
   rows,cols=[(12,9),(8,7),(5,5)][lod]
   f=np.linspace(0,1,rows)[:,None];e=np.linspace(-1,1,cols)[None,:]
   length=(.952+.063*sin(phase+j)-.094*(j%2))
   rad=.023+length*f
   width=(.036+.448*np.sin(pi*f**1.18)**.606)*(1+.073*cos(phase+j))
   forward=(rad-.075*e*e*np.sin(pi*f))
   lateral=e*width+.035*sin(j+phase)*f**2
   high=-.092+.56*(forward**2+lateral**2)+.046*e**2-.041*(j%2)-.019*f**9-.036*np.exp(-32*e*e)
   high+=.048*np.sin(11*f+j)*e*f+.042*np.sin(10*e+6*f+phase)*(e*e)*f
   high-=.061*np.exp(-31*e*e)*np.sin(pi*f)
   high+=.015*np.sin(25*f+3*abs(e))*np.sin(pi*f)**2
   pos=top+w*(forward[:,:,None]*d+lateral[:,:,None]*b+high[:,:,None]*z)
   tone=mix(rgb(0x516a24),rgb(0xa9b345),np.clip(.19+.46*f+.189*e**4+.22*np.exp(-22*e*e)+.086*sin(j+phase),0,1)[:,:,None])
   vein=np.exp(-49*e**2)*np.sin(pi*f)
   tone=tone*(1+.186*vein[:,:,None]-.16*np.maximum(0,abs(e)**3*f)[:,:,None])
   tone=mix(tone,rgb(0x935828),np.clip(.9*f**10*(.54+.54*np.sin(5*e+j+phase)),0,.83)[:,:,None])
   thickness=w*(.074-.037*f+.009*np.cos(4*e))
   lower=pos+z*thickness[:,:,None]
   face=quilt(rows,cols);rim=np.arange(rows*cols).reshape(rows,cols)
   border=np.r_[rim[0,:-1],rim[:-1,-1],rim[-1,:0:-1],rim[:0:-1,0]]
   r2=np.roll(border,-1);L=rows*cols
   walls=np.stack([r2,border,border+L,r2,border+L,r2+L],1).reshape(-1,3)
   emit('Calyx',np.vstack((pos,lower)),np.vstack((face,face[:,::-1]+L,walls)),np.vstack((tone,tone*.68)).reshape(-1,3))
  # The brown stigma lobes indicate the number of segments beneath the rind.
  count=5+(key%3)
  foot=top+z*h*.953
  ellipsoid(foot,.178*w*x,.178*w*y,.081*w*z,rgb(0x56301f))
  for k in range(count):
   a=phase+.085*sin(k*7+phase)+k*tau/count
   d=x*cos(a)+y*sin(a);b=np.cross(z,d)
   # Folded, desiccated stigma lobes with a dark groove and weathered rim.
   Qs,Fs=globe(quality(12,8,6),quality(8,5,4))
   l,m,t=Qs.T;rib=np.exp(-26*m*m)*np.clip(t,0,1)
   reach=.151+.023*sin(k*4.24+phase)
   lobe=foot+w*((reach*(1+l))[:,None]*d+(.079*m*(.89+.246*l))[:,None]*b+(.039+.072*t-.046*rib+.012*np.cos(l*11+k)+.016*l*sin(a))[:,None]*z)
   shade=(.86+.167*np.sin(2*a)+.13*np.sin(15*l+9*m)-.37*rib+.156*l)[:,None]
   emit('Calyx',lobe,Fs,shade*rgb(0xae7241))
 else:
  # Dry stem flange and tiny style scar on the opposite pole.
  for k in range(5 if lod<2 else 3):
   a=phase+k*tau/(5 if lod<2 else 3)
   d=x*cos(a)+y*sin(a);b=np.cross(z,d)
   o=collar-.75*q*z
   mid=collar+1.06*q*d
   emit('Calyx',[o,mid+q*b*.7,mid-q*b*.7,mid+q*(d*.69+z*1.02),mid-.3*q*z],[(0,1,4),(2,0,4),(1,3,4),(3,2,4)],rgb(0x825828))
  if not lod:ellipsoid(top+z*h*.986,.063*w*x,.059*w*y,.034*w*z,rgb(0x724624),6,4)

def stalk(pts,w,tone):
 path=np.array(pts)
 path=CubicSpline(np.arange(len(path)),path)(np.linspace(0,len(path)-1,quality(9,6,5) if var==0 else quality(8,5,4)))
 m=np.linspace(0,1,len(path))
 widths=w*(.998-.359*m+.317*m**8)
 if var==2:widths+=.31*w*(.37*np.exp(-((m-.29)/.103)**2)+.33*np.exp(-((m-.84)/.073)**2))
 stemwood(path,widths,rgb(tone))
tags=[]
skip={7:[30],8:[55]}
if habit!=1:
 if var!=1:
  for ix,(j,k,a) in enumerate(branchinfo):
   if not laden(j,k):continue
   if ix in skip.get(model,[]):continue
   # A bent rachis carries a varying number of secondary fruiting sprays.
   rng=np.random.default_rng(64031+ix*173+model*981)
   rr=rng.uniform
   countB=int(rr(9,15.99) if var==0 else rr(20,35.99))
   groupsN=round(countB/(3.27 if var==0 else 4.14))
   sizes=np.full(groupsN,countB//groupsN)
   sizes[:countB%groupsN]+=1
   origin=fruiting_tip(ix)
   phi=a+rr(-.42,.42)
   d=vec(phi);side=vec(phi+pi/2)
   lean=rr(-.019,.019)
   heel=origin+d*rr(.088,.151)-Z*rr(.071,.106)
   end=heel+d*rr(.028,.051)-Z*(.073+.0065*countB if var==0 else .064+.0047*countB)+side*lean
   ctrl=[origin,heel,heel*.46+end*.54+d*.016,end]
   trunk=CubicSpline(np.arange(4),ctrl)(np.linspace(0,3,quality(15,10,7)))
   stemwood(trunk,np.linspace(.004,.0019,len(trunk)),rgb(0x82562f))
   amount=rr(.62,1.047) if var==0 else rr(.38,.93)
   centers=[];parts=[];groupA=[]
   for j,n in enumerate(sizes):
    zeta=(j+.218)/(groupsN-.48)
    az=phi+2.4*j+rr(-.46,.46)
    out=vec(az)
    mid=(1-zeta)*heel+zeta*end
    branch=mid+out*rr(.046,.074)-Z*rr(.035,.062)
    groupA.append((out,branch))
    for part in range(n):
     angle=az+part*tau/n+rr(-.352,.352)
     sz=rr(.789,1.035)
     centers.append(branch+vec(angle)*rr(.026,.041)-Z*rr(.027,.049))
     parts.append((j,angle,sz,amount+rr(-.312,.176)-(.42 if var==0 and j==0 and part==0 and ix%3==0 else 0)))
   pts=np.array(centers)
   # Settle adjacent fruit against one another without forcing a spiral.
   radii=np.array([(.0317 if var==0 else .01977)*item[2]+.00084 for item in parts])
   for step in range(48):
    delta=pts[:,None,:]-pts[None,:,:]
    length=np.linalg.norm(delta,axis=2)
    correction=np.maximum(0,radii[:,None]+radii-length)
    if step<18:pts+=.051*(centers-pts)
    pts+=.438*(norm(delta)*correction[:,:,None]).sum(1)
   branches=[]
   for j,(out,branch) in enumerate(groupA):
    u=.294+.706*j/(groupsN-1)
    i=int(round((len(trunk)-1)*u))
    base=trunk[i]
    fork=.63*branch+.37*base+Z*.01
    stalk([base,.54*base+.46*fork+Z*.005,fork],.00213,0x946037)
    branches.append(fork)
   blockers.append((pts.mean(0),.183,.429,Z))
   for pt0,(j,angle,sz,ripe) in zip(pts,parts):
    base=branches[j]
    z=unit(-Z+(pt0-base)*2.93+vec(angle)*.067)
    top=pt0-z*sz*(.0275 if var==0 else .0175625)
    stalk([base,.69*base+.31*top+Z*.005,top-.0037*z,top+z*.0057],.00156 if var==0 else .00124,0x926136)
    fruit(top,z,sz,angle,ripe,ix)
 elif var==1:
  for ix,(j,k,a) in enumerate(branchinfo):
   if ix in skip.get(model,[]) or not laden(j,k):continue
   seed(173+ix*197+model)
   origin=fruiting_tip(ix)
   az=a+R(-.35,.35)
   pair=(ix+model)%5==2
   for t in ([-1,1] if pair else [0]):
    top=origin+vec(az)*R(.068,.102)+t*vec(az+pi/2)*.056-Z*R(.064,.092)
    stalk([origin,(origin+top)*.5+Z*.013,top-Z*.009],.0047,0x748238)
    fruit(top,-Z+.23*vec(az+.6*t),R(.824,1.146),az,R(.263,1.061),ix)
focus=[]
for i in sorted(range(len(fruits)),key=lambda i:-fruits[i][2]+.145*fruits[i][1]):
 if all(dist(fruits[i][:3],fruits[j][:3])>.34 for j in focus):focus.append(i)
 if len(focus)==5:break

# Select an open front-facing crop at the outer edge first.
focal={0:[1,0,2,3,4],1:[1,0,4,2,3],2:[4,0,2,1,3],6:[3,0,1,2,4],7:[1,2,0,3,4],8:[3,0,1,2,4]}
if model in focal:
 order=focal[model]
 focus=[focus[j] for j in order]
leafCount=0
def foliage(path,angle,serial):
 global leafCount
 outer=habit!=1 and serial%4==3 and laden(*branchinfo[serial//4][:2])
 gen=np.random.default_rng(12917+habit*812+serial*117+var)
 D=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
 juvenile=serial%13==4 or (habit==1 and serial in (0,3,len(sockets)))
 if var==1:
  count=(8 if habit==1 else 2*int(gen.integers(6,10)))
  t=np.repeat(np.linspace(.043,.99,count//2),2)[:,None]**.94
  pivot=np.column_stack([np.interp(t.ravel()*D[-1],D,path[:,k]) for k in range(3)])
  turn=angle+(np.arange(count)%2)[:,None]*pi+1.218+.48*np.sin(t*5)+gen.uniform(-.117,.117,t.shape)
  length=gen.uniform(.82,1.175,t.shape)*.251*(1-.319*t**6)
  if habit==1:length*=.742
  width=length*gen.uniform(.89,1.121,t.shape)*.224
  y=gen.uniform(-.61,.066,t.shape)+.451*t**3
 else:
  # Opposite and subopposite pairs along an arching compound leaf.
  heads=2 if habit==1 else 3
  pairs=6 if var==0 else 8
  count=heads*pairs
  starts=np.linspace(.237,.978,heads)
  origins=np.column_stack([np.interp(starts*D[-1],D,path[:,k]) for k in range(3)])
  pivot=[];turn=[]
  for j,u in enumerate(starts):
   phi=angle+(-1 if j%2 else 1)*(.39+gen.uniform(.31,.96))+.23*sin(serial)
   if outer and j==heads-1:phi=angle+(1 if serial%8==3 else -1)*1.32
   L=(.201 if habit==1 else (.294 if var==0 else .334))*gen.uniform(.87,1.13)
   slope=gen.uniform(-.63,.128)+.301*u
   def rachis(q):return origins[j]+L*(vec(phi)*q+Z*(slope*q+.111*np.sin(pi*q)))
   strand=rachis(np.linspace(0,1,quality(11,6,4))[:,None])
   grid=tube(strand,np.linspace(.0024,.00086,len(strand))*(.57 if habit==1 else 1),quality(4,3,3))
   emit('Petioles',grid,rings(len(grid),grid.shape[1]),rgb(0x738d32))
   for l,w in enumerate([.161,.184,.542,.561,.981,1.] if var==0 else [.16,.205,.435,.473,.71,.742,.966,1.]):
    pivot.append([np.interp(w,np.linspace(0,1,len(strand)),c) for c in strand.T])
    turn.append([phi+((1.19-.46*w)*(-1 if l%2 else 1))+gen.uniform(-.11,.11)])
  pivot=np.array(pivot);turn=np.array(turn)
  t=np.repeat(starts,pairs)[:,None]
  length=gen.uniform(.85,1.173,t.shape)*(.134 if habit==1 else (.202 if var==0 else .174))
  length[pairs-2::pairs]*=1.055
  width=length*gen.uniform(.205,.244,t.shape) if var==0 else length*gen.uniform(.146,.189,t.shape)
  y=gen.uniform(-.578,.014,t.shape)+.18*t
 if habit!=1:
  length*=[.9,.95,.9][var];width*=[.9,.95,.9][var]
 d=np.hstack([np.cos(turn),np.sin(turn),turn*0])
 tip=norm(d+Z*y+(.16 if var==1 else .035)*vec(angle))
 across=norm(np.cross(Z,tip))
 perp=norm(np.cross(tip,across))
 roll=gen.uniform(-.81,.81,t.shape)
 twist=gen.uniform(-.72,.72,t.shape)
 arch=gen.uniform(.106,.269,t.shape)*[.627,.691,.702][var]
 camber=gen.uniform(.09,.26,t.shape)
 hue=mix(rgb([0x15452c,0x103e29,0x203f1f][var]),rgb([0x7a963e,0x547b3b,0x889d42][var]),gen.uniform(.08,.84,t.shape))
 hue=mix(hue,rgb(0x99b154),t**6*.413)
 if habit==1:hue=mix(hue,rgb(0xa1bd45),.128)
 if juvenile:hue=mix(hue,rgb([0xcd7144,0xbb6750,0xb88346][var]),t**2*.78)
 if juvenile:
  if var==0:
   copper=mix(rgb(0x754125),rgb(0xd3a052),gen.uniform(.0,1.,t.shape))
   hue=mix(hue,copper,np.clip((t-.22)*1.14+.14*np.sin(turn),0,.85))
   hue=mix(hue,rgb(0x86943b),.28*(1-t))
   arch*=1+.21*np.cos(turn)
  if var==1:
   camber+=.083*t**3
   width*=1-.187*t**4
   hue=mix(hue,rgb(0xdb8e69),.41*t**3)
   twist+=.21*t
 hue*=.806+.246*min(1,pivot[-1,2]/H)+.061*cos(angle)
 hue*=gen.uniform(.81,1.104,t.shape)
 ageing=.65*np.clip((.33-t)*2.2,0,1)*(1+.31*cos(serial))
 hue=mix(hue,rgb([0x727334,0x657329,0x887237][var]),ageing)
 if not juvenile and serial%17==1:hue=mix(hue,rgb(0xa98138),.37*(1-t))

 variant=gen.integers(0,3,t.shape)
 keep=np.ones(count,bool)
 if habit!=1 and lod==1:
  keep[(np.arange(count)+serial)%5<2]=False
  width*=1.15;length*=1.099
 if lod==2 and habit!=1:
  keep[(np.arange(count)+serial)%5>=(3 if outer else 2)]=False
  length*=1.19;width*=1.38
 fs=[0,.225,.483,.747,1] if not lod else [0,.48,1] if lod==1 else [0,1]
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
    shapeWidth=max(.082,1.01*sin(pi*u**[1.103,.961,.828][var])**[.605,.573,.768][var]+.052)
   V.append(pos+width*e*shapeWidth*tangentB*1.105-up*(1-e*e)*width*camber*sin(pi*f)+up*width*(.037+.021*np.cos(8*turn))*(e**2)*np.sin(15*f+turn)*sin(pi*f))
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
  gap=.86 if outer and var!=1 else 1.
  keep&=np.min((along/(height*.66*gap+width*1.42))**2+(lateral/(radius*1.16*gap+width*1.42))**2,axis=1)>1
  # Leave a narrow shaft of daylight above a crop, without cutting out whole sprays.
  sky=q[:,:,2]
  window=np.linalg.norm(q[:,:,:2],axis=2)
  if not outer:keep&=~np.any((sky>0)&(sky<.73)&(window<([.179,.105,.181][var]+width*.84)),axis=1)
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
 if lod<2:path=getAxis(woodmeta.get('shoots',[])[ix])
 else:
  parent=sockets[ix//4]
  start=parent[round((len(parent)-1)*(.4+.2*h))]
  path=path+(start-path[0])*np.linspace(1,0,len(path))[:,None]
  strand=tube(path,np.linspace(.0098,.0049,len(path)) if h==3 and laden(j,k) else np.linspace(.007,.002,len(path)),3)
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
g=dict(asset=dict(version='2.0',generator='Lac Viet / Trai Ngot V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 scar=noise(124,28)
 light*=1-(.087 if var!=2 else .146)*np.clip((scar-.61)*5.,0,1)*np.clip((groove+.15)*1.6,0,1)
 if var==0:light=.18+.827*light+.026*pore
 if var==1:light=.38+.61*light+.043*pore;lichen*=.68
 if habit==1:light=.74+.254*light;lichen*=.08
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 k=np.floor(u*6)
 x=((u*6)%1-.5)/.419
 y=(v-.022)/.956
 t=np.clip((y-.075)/.925,0,1)
 x=x-.045*np.sin(5*t+k)*np.sin(pi*t)
 curve=np.sin(pi*t**([1.103,.961,.828][var]+.066*np.cos(5*k)))
 margin=curve**[.605,.573,.768][var]*(.91+.051*np.cos(7*t+k))
 margin=np.maximum((.069+.013*var)*(1-t)**4,margin)
 bite=.028*np.sin(41*t+k*14)*np.sin(9*t+k)*np.sin(pi*t)**2
 margin*=1+bite-.068*np.exp(-((t-.36-.109*k)/.039)**2)*(x<0)
 alpha=np.clip(.5+85*(margin-abs(x)),0,1)*(y>=0)*(y<1)
 centre=np.exp(-(x/(.012+.025*(1-t)))**2)
 veins=[11,21,14][var]*t-abs(x)*(1.11+.54*t)-.29*x*x+.285*np.sin(8*t+k)+np.sign(x)*.21
 vein=np.exp(-19*np.sin(veins*pi)**2)*(1-.48*abs(x))
 light=.897+.227*centre+[.172,.21,.171][var]*vein+.037*np.tanh(x*19)-.068*abs(x)+.029*np.sin(6*t+k)
 # Tertiary veins cross between the main laterals.
 fineNet=np.exp(-11*np.sin(pi*(veins*.38+abs(x)*10+.18*np.sin(t*35+k)))**2)
 light+=.036*np.cos(veins*tau)*(1-.71*abs(x))+.058*fineNet*(1-abs(x))*(1-vein)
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
 if name=='Fruit':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=[.59,.425,.78][var]
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .93
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=len(g['materials'])-1)]))
 if name=='Leaves' and var==1:
  # A second single-sided surface preserves the sage underside in GLB and Blender.
  g['materials'][-1]['doubleSided']=False
  copper=colors*.47+np.array([43.,49.,18.])*(.71+colors[:,1:2]/185.)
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
