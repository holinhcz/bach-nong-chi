"""Orchard trees of Vietnam. Metres, z up. python3 garden.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
model,lod=map(int,sys.argv[1:3])
habit,var=divmod(model,3)
if model not in range(9) or lod not in range(3):raise SystemExit('python garden.py [0..8] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['du-du-ta', 'oi-ta', 'khe-ngot', 'du-du-ta-con', 'oi-ta-con', 'khe-ngot-con', 'du-du-ta-nghieng', 'oi-ta-nghieng', 'khe-ngot-nghieng']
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
H=[3.82,2.47,3.19][var]
r=[.118,.113,.137][var]
idx=var
aged=False
S=[.64,.73,.773][var]
bark=rgb([0xa69b7b,0xb18b5e,0x846346][var])
profile=[
 [(0,0),(.064,.021),(.117,.064),(.089,.062),(.077,.027),(.121,-.01)],
 [(0,0),(.073,.032),(-.12,.089),(-.174,.01),(.07,-.14),(.234,-.09)],
 [(0,0),(-.051,-.037),(.112,-.18),(.18,.04),(.28,.17),(.26,.11)]][var]
if habit==1:
 H,r,S=[(.56,.023,.266),(.883,.015,.31),(.952,.016,.28)][var]
 aged=False
 bark=rgb([0x817443,0x958257,0x718044][var])
 profile=[[(0,0),(.014,.016),(.028,.006),(.011,-.012),(-.027,.017),(-.014,.008)],
          [(0,0),(-.008,.01),(-.021,.016),(-.014,.002),(.009,-.016),(.017,-.005)],
          [(0,0),(.022,.018),(.009,-.005),(-.021,-.006),(.015,.011),(.052,.019)]][var]
elif habit==2:
 H,r,S=[(3.52,.132,.71),(2.25,.148,.79),(2.71,.151,.797)][var]
 aged=True
 profile=[[(0,0),(.202,.051),(.51,.061),(.894,-.06),(1.11,-.15),(1.143,-.177)],
          [(0,0),(-.29,.04),(-.83,-.011),(-1.17,.14),(-1.19,.25),(-1.48,.36)],
          [(0,0),(.139,.037),(.378,.114),(.75,.04),(1.07,-.046),(1.31,-.12)]][var]
curve=CubicSpline(np.linspace(0,1,len(profile)),profile,bc_type='natural')
seed(8242+var+habit*426)
nr=[7,6,5][var]+[0,-1,1][habit]
roots=[(j*tau/nr+R(-.319,.319),R(.694,1.174),R(-1,1)) for j in range(nr)]
def axis(t):return pt(*curve(max(t,0)),t*H)
def rad(t):
 if var==0:return r*np.interp(t,[0,.041,.26,.58,.84,.957,1],[1.44,1.158,.973,.894,.764,.574,.22])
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
 if var==0:heights=np.linspace(-.22*r,H,[231,137,68][lod])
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
  if var==0:
   f=1+.018*np.cos(8*a+t*11)+.011*np.sin(17*a-5*t)+(f-1)*max(0,1-t*14)*.49
   col=mix(rgb(0x98a257 if habit==1 else 0xb0a185),rgb(0x6e942c),t**1.48)*(.971+.053*np.sin(a*9+2*t)+.034*np.sin(5*a-3*t))[:,None]
   total=10 if habit==1 else 29
   for ix,ht in enumerate(np.linspace(.046,.49 if habit==1 else .827,total)):
    if abs(t-ht)>.064:continue
    delta=a-2.39996*ix
    x=2*np.sin(delta*.5)
    b=(t-ht-.035*x*x)*total
    oval=np.hypot(1.88*x,b*2.96)
    edge=np.exp(-((oval-1)/.32)**2)
    scar=np.exp(-oval**4*1.8)
    f+=.071*edge+.037*scar
    col*=1+.15*edge[:,None]-.29*scar[:,None]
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
count=[[0,11,12],[0,5,6],[0,11,11]][habit][var]
for j in range(count):
 seed(9957+habit*371+var*101+j*13)
 f=j/(count-1)
 t=[.235,.166,.187][var]+f*[.698,.742,.717][var]+R(-.014,.014)
 a=2.398*j+[3.43,.16,-.59][var]+R(-.27,.26)
 reach=[2.54,1.56,1.79][var]*(1-.69*f**2.39)*R(.88,1.15)
 lift=[1.08,.875,1.048][var]*(1-.42*f)+R(-.29,.31)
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
 seed(1062+habit*363+101*j+var*17)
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
sockets=[getAxis(a) for a in woodmeta.get('sockets',[])]
assert len(sockets)==len(branchinfo)
if lod<2:assert len(woodmeta.get('shoots',[]))==len(sprays)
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
 m=[[32,22,12],[24,15,9],[40,25,10]][var][lod]
 n=[[25,16,9],[18,11,7],[16,10,6]][var][lod]
 phase=serial*2.4+model*.61
 h=size*[.297,.111,.157][var]*(1+.073*sin(phase))
 w=size*[.083,.056,.051][var]*(1+.051*cos(phase))
 waist=top+z*h*.5
 blockers.append((waist,w,h,z))
 fruits.append([*map(float,waist[[0,2,1]]*[1,1,-1]),float(h)])
 t=np.arange(1,n)[:,None]/n
 a=np.arange(m)[None,:]*tau/m
 b=.5-.5*np.cos(t*pi)
 d=x*np.cos(a)[:,:,None]+y*np.sin(a)[:,:,None]
 end=top+z*h
 if var==0:
  # Pear-shaped fruit grows from the leaf axil, green at the neck.
  radius=w*np.sin(t*pi)**.82*(.69+.78*b-.246*b**3-.34*b**9)
  radius=radius*(1+.038*np.cos(5*a+.36*b+phase)+.019*np.sin(2*a+2*b))
  V=top+z*h*b[:,:,None]+radius[:,:,None]*d+x*w*.127*np.sin(pi*b)[:,:,None]
  blush=np.clip(1.37*ripe-.49+.417*b+.148*np.sin(4*a+phase+b*2)+.054*np.cos(7*a-2*b),0,1)
  C=mix(rgb(0x37733b),rgb(0xf4b62e),blush[:,:,None])
  C=mix(C,rgb(0xf48126),np.maximum(blush-.775,0)[:,:,None]*2.87)
  C*=1+.073*np.cos(5*a+phase)[:,:,None]
 elif var==1:
  # Short neck and broad flattened blossom end.
  radius=w*(np.sin(pi*t)**.77)*(.934+.156*b-(.28+.14*sin(phase))*(1-b)**4)
  radius=radius*(1+.025*np.sin(5*a+2*b)+.018*np.cos(3*a-7*b+phase))
  V=top+z*h*(b-.063*b**14)[:,:,None]+radius[:,:,None]*d
  end=top+z*h*.937
  C=mix(rgb(0x539031),rgb(0xd8cd52),np.clip(ripe*.87+.114*b+.12*np.sin(3*a+phase+4*b)+.048*np.cos(7*a-11*b),0,1)[:,:,None])
 else:
  # Five flanges with concave valleys, twisted gently along the axis.
  ridge=(.5+.5*np.cos(5*a))**2.25
  shape=.465+.548*ridge
  r=w*np.sin(pi*t)**.8*(.91+.25*np.sin(pi*b)-.092*b)
  angle=a+phase+.126*b
  d=x*np.cos(angle)[:,:,None]+y*np.sin(angle)[:,:,None]
  V=top+z*h*b[:,:,None]+(r*shape)[:,:,None]*d
  C=mix(rgb(0x65a331),rgb(0xffbd20),np.clip(ripe+.12*b-.121*(1-b)**5+.04*np.sin(3*a+b),0,1)[:,:,None])
  C*=.777+.273*ridge[:,:,None]
  C=mix(C,rgb(0xb68b27),.39*ridge[:,:,None]**4*ripe)
 rng=np.random.default_rng(1021+serial)
 C=C*(1.048-.091*b+rng.normal(0,[.019,.043,.017][var],V.shape[:2]))[:,:,None]
 V=V.reshape(-1,3);C=C.reshape(-1,3)
 F=rings(n-1,m)
 u=len(V);last=(n-2)*m
 F=np.vstack([F,[[u,(i+1)%m,i] for i in range(m)],[[u+1,last+i,last+(i+1)%m] for i in range(m)]])
 emit('Fruit',np.vstack([V,top,end]),F,np.vstack([C,rgb(0x718234),C[last]*.7]))
 if lod<2:
  q=[.014,.0063,.005][var]*size
  stemwood([top-z*q*.76,top+z*q*.27,top+z*q*.67],[q*.58,q,q*.62],rgb(0x617b2c))
  # Guava bears a dry, five-lobed persistent calyx at the distal end.
  o=end-z*.002 if var==1 else top+z*q*.16
  for k in range(5):
   d=x*cos(k*tau/5)+y*sin(k*tau/5);side=np.cross(z,d)
   mid=o+q*d
   peak=mid+q*(d*.56+z*(1.13+.38*sin(phase+k) if var==1 else .62))
   emit('Calyx',[o,mid+q*side*.62,mid-q*side*.62,peak,mid+.34*q*z],[(0,1,4),(2,0,4),(1,3,4),(3,2,4)],rgb(0x654121 if var==1 else 0x738534))
  stemwood([end-z*.003,end+z*.001,end+z*.002],[.003*size,.0024*size,.001*size],rgb(0x644523))
def hang(anchor,a,reach,drop,w):
 d=vec(a)
 p=anchor+d*reach-Z*drop
 path=[anchor,anchor+d*reach*.5-Z*drop*.143,anchor+d*reach*.88-Z*drop*.52,p-Z*.008]
 if not lod:path=CubicSpline(np.arange(4),path)(np.linspace(0,3,7))
 stemwood(path,np.linspace(w,w*.72,len(path)),rgb(0x7f8936))
 return p
if habit!=1:
 if var==0:
  for i in range([13,0,15][habit]):
   t=.594+i*[.0188,0,.0187][habit]
   a=2.39996*i-1.21+habit*.218
   size=1.09-.024*i+.042*sin(i*1.86)
   top=hang(axis(t),a,rad(t)+.081*size+(.101 if habit==2 and i in (4,7,12) else 0),.072*size,.0148*size)
   fruit(top,-Z+vec(a)*(.29+.118*sin(i)),size,a,max(.094,1-i*.113))
 else:
  for ix,(j,k,a) in enumerate(branchinfo):
   if k not in (5,7,9,10) or j>=count-2:continue
   seed(519+ix*41+model)
   if R(0,1)<.21:continue
   if ix in {1: {55}, 2: {33, 10, 43, 52, 57, 31}, 7: {43, 36}, 8: {45, 50, 52, 54, 57, 59, 31}}.get(model,set()):continue
   anchor=sockets[ix][-1]
   az=a+R(-.59,.59)
   top=hang(anchor,az,R(.044,.103),R(.055,.137),.0042)
   fruit(top,-Z+vec(az)*.144,R(.89,1.17),az,R(.18,.98))
focus=[]
for i in sorted(range(len(fruits)),key=lambda i:-fruits[i][2]+.11*fruits[i][1]):
 if all(dist(fruits[i][:3],fruits[j][:3])>.25 for j in focus):focus.append(i)
 if len(focus)==5:break
def papaya():
 global leafCount
 # Leaves are a continuous pleated disc with several orders of radial lobes.
 total=[24,11,22][habit];small=habit==1
 for j in range(total):
  seed(123+model*345+j*29)
  f=j/(total-1)
  a=1.071+2.39996*j+.4*habit+R(-.094,.094)
  start=axis((.492 if small else .829)+(.498 if small else .165)*f)
  L=(.326 if small else .965)*R(.89,1.092)*(1-.67*f**5)
  elev=-.423+f*1.658+R(-.073,.073)
  side=vec(a+pi/2)
  tip=start+(vec(a)*cos(elev)+Z*sin(elev))*L
  k=quality(12,7,4)
  q=np.linspace(0,1,k)[:,None]
  shaft=start+(tip-start)*q+(Z*.076+side*.037*sin(j*1.6))*L*np.sin(pi*q)
  radius=(.0056 if small else .019)*R(.88,1.11)
  grid=tube(shaft,radius*(.56+.36*(1-q[:,0])**1.2+.63*np.exp(-q[:,0]*19)),quality(9,6,4))
  stemTint=mix(rgb(0x789940),rgb(0xadbd56),f)
  emit('Petioles',grid,rings(k,grid.shape[1]),np.repeat(stemTint*(.67+.46*q),grid.shape[1],0))
  # A saddle at the petiole and a weighted, downturned outer margin.
  B=R(.447,.564)*(.443 if small else 1)*(1-.49*f**4)
  tilt=elev*.64+R(-.28,.074)
  right=unit(side+Z*R(-.31,.31));out=unit(vec(a)*cos(tilt)+Z*sin(tilt));up=unit(np.cross(out,right));right=unit(np.cross(up,out))
  n=7 if j%4 else 9
  sectors=quality(36,24,12)
  M=n*sectors
  t=np.arange(M)*tau/M
  angle=t*n
  s=np.abs((angle+pi)%tau-pi)/pi
  u=np.exp(-3.45*s**1.05)
  lobes=.184+.83*u
  for pos,amount,width in [(.16667,.298,.11),(.41667,.393,.132),(.66667,.289,.136),(.83333,.114,.127)]:
   lobes+=amount*np.maximum(0,1-np.abs((s-pos)/width))**1.38
  lobes*=1+.032*np.sin(7*angle+.81)+.027*np.sin(3.1*angle+f)
  extent=B*lobes*(.845+.21*np.cos(t)+.041*np.sin(5*t+a))
  extent*=1-.51*np.exp(-((t-pi)/.27)**2)
  N=quality(9,5,3);frac=np.linspace(.066,1,N)[:,None]
  radial=extent[None,:]*frac
  xx=radial*np.cos(t);yy=radial*np.sin(t)
  groove=np.exp(-34*s*s)
  bend=B*(.149*np.sin(radial/B*3.5)-.34*(radial/B)**2+.048*np.cos(angle)*frac+.027*np.sin(3*t)*frac)
  V=tip+out*xx[:,:,None]+right*yy[:,:,None]+up*bend[:,:,None]
  base=mix(rgb(0x2f6a30),rgb(0x84a938),.196+.39*f+R(-.11,.17))
  if j<3:base=mix(base,rgb(0xb4a936),.33)
  color=base*(.819+.177*frac+.07*np.sin(5*t+2*frac)+.067*np.sin(t*19+frac))[:,:,None]
  color=mix(color,rgb(0xacc56a),(.36*groove*(1-frac**1.6)+.21*(1-frac)**3)[:,:,None])
  # Each sector has a shared midrib in the atlas, with no alpha clipping.
  uv=np.stack([(.5+.31*np.sin(angle*.5)*np.ones_like(frac))/6,.09+.88*frac*np.ones_like(t)],2)
  F=np.vstack([rings(N,M),[[N*M,i,(i+1)%M] for i in range(M)]])
  pts=np.vstack([V.reshape(-1,3),tip])
  emit('Leaves',pts,F,np.vstack([color.reshape(-1,3),rgb(0xa2bd64)]),UV=np.vstack([uv.reshape(-1,2),[.5/6,.082]]))
  if lod<2:
   for lane in range(0,M,sectors):
    path=np.vstack([tip,V[:-1,lane,:]])+up*B*.0014
    vein=tube(path,B*np.linspace(.0085,.0013,len(path)),3)
    emit('Petioles',vein,rings(len(path),3),rgb(0xa7bd61))
  leafCount+=1
leafCount=0
def foliage(path,angle,serial):
 global leafCount
 gen=np.random.default_rng(12917+habit*812+serial*117+var)
 D=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
 juvenile=serial%13==4 or (habit==1 and serial in (0,3,len(sockets)))
 if var==1:
  pairs=4 if habit==1 else int(gen.integers(6,9))
  count=pairs*2
  t=np.repeat(np.linspace(.065,.997,pairs),2)[:,None]
  pivot=np.column_stack([np.interp(t.ravel()*D[-1],D,path[:,k]) for k in range(3)])
  turn=angle+np.arange(count)[:,None]//2*pi*.5+np.arange(count)[:,None]%2*pi+gen.uniform(-.14,.14,t.shape)
  length=gen.uniform(.83,1.15,t.shape)*(.142 if habit==1 else .213)*(1-.38*t**6)
  width=length*gen.uniform(.242,.29,t.shape)
  y=gen.uniform(-.66,.23,t.shape)+.72*t**3
 else:
  # Opposite and subopposite pairs along an arching compound leaf.
  heads=2 if habit==1 else 3
  count=heads*7
  starts=np.linspace(.237,.978,heads)
  origins=np.column_stack([np.interp(starts*D[-1],D,path[:,k]) for k in range(3)])
  pivot=[];turn=[]
  for j,u in enumerate(starts):
   phi=angle+(-1 if j%2 else 1)*(.39+gen.uniform(.31,.96))+.23*sin(serial)
   L=(.193 if habit==1 else .319)*gen.uniform(.87,1.13)
   slope=gen.uniform(-.63,.128)+.301*u
   def rachis(q):return origins[j]+L*(vec(phi)*q+Z*(slope*q+.18*np.sin(pi*q)))
   strand=rachis(np.linspace(0,1,quality(8,5,3))[:,None])
   grid=tube(strand,np.linspace(.0024,.00086,len(strand))*(.57 if habit==1 else 1),quality(4,3,3))
   emit('Petioles',grid,rings(len(grid),grid.shape[1]),rgb(0x738d32))
   for l,w in enumerate([.17,.23,.44,.49,.71,.76,1]):
    pivot.append([np.interp(w,np.linspace(0,1,len(strand)),c) for c in strand.T])
    turn.append([phi+((1.29-.31*w)*(-1 if l%2 else 1) if l!=6 else 0)+gen.uniform(-.11,.11)])
  pivot=np.array(pivot);turn=np.array(turn)
  t=np.repeat(starts,7)[:,None]
  length=gen.uniform(.85,1.173,t.shape)*(.093 if habit==1 else .137)
  length[6::7]*=1.18
  width=length*gen.uniform(.206,.252,t.shape)
  y=gen.uniform(-.68,.03,t.shape)+.21*t
 d=np.hstack([np.cos(turn),np.sin(turn),turn*0])
 tip=norm(d+Z*y+(.16 if var==1 else .035)*vec(angle))
 across=norm(np.cross(Z,tip))
 perp=norm(np.cross(tip,across))
 roll=gen.uniform(-.84,.84,t.shape)
 twist=gen.uniform(-.72,.72,t.shape)
 arch=gen.uniform(.13,.261,t.shape)*[1,.69,.57][var]
 camber=gen.uniform(.09,.26,t.shape)
 hue=mix(rgb([0x254f29,0x305c29,0x265a21][var]),rgb([0x78983c,0x89a64e,0x85ac30][var]),gen.uniform(.08,.84,t.shape))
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
   hue=mix(hue,rgb(0xc08a44),.52*t**3)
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
    shapeWidth=max(.082,1.01*sin(pi*u**[.9,1.05,.92][var])**[.8,.56,.87][var]+.052)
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
if var==0:papaya()
elif habit==1:
 for ix,(j,k,a) in enumerate(branchinfo):foliage(sockets[ix],a,ix)
 foliage(np.array([axis(t) for t in np.linspace(.865,1,10)]),-1.21,len(sockets))
for ix,(path,a,j,k,h) in enumerate(sprays):
 if lod<2:path=getAxis(woodmeta.get('shoots',[])[ix])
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
g=dict(asset=dict(version='2.0',generator='Lac Viet / Vuon qua V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 if var==0:light=.814+.165*light+.033*pore;lichen*=.14
 if var==1:
  skin=noise(17,9,drift)+.38*noise(45,22,drift)+.097*pore
  peel=np.clip((skin+.31)*14,0,1)
  light=.76+.22*peel+.082*np.tanh(3*skin)+.057*np.sin(skin*2)+.041*pore+.018*fine+.091*np.exp(-((skin+.29)/.14)**2)
  lichen=np.clip(.22-skin*.49,0,1)*.46
 if habit==1:light=.74+.254*light;lichen*=.08
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 k=np.floor(u*6)
 x=((u*6)%1-.5)/.419
 y=(v-.022)/.956
 t=np.clip((y-.075)/.925,0,1)
 x=x-.045*np.sin(5*t+k)*np.sin(pi*t)
 curve=np.sin(pi*t**([.9,1.05,.92][var]+.066*np.cos(5*k)))
 margin=curve**[.8,.56,.87][var]*(.91+.051*np.cos(7*t+k))
 margin=np.maximum((.069+.013*var)*(1-t)**4,margin)
 alpha=np.clip(.5+85*(margin-abs(x)),0,1)*(y>=0)*(y<1)
 if var==0:alpha=np.ones_like(alpha)
 centre=np.exp(-(x/(.012+.025*(1-t)))**2)
 veins=[10,14,9][var]*t-abs(x)*(1.11+.54*t)-.29*x*x+.285*np.sin(8*t+k)+np.sign(x)*.21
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
