"""Orchard trees of Vietnam. Metres, z up. python3 garden.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
model,lod=map(int,sys.argv[1:3])
habit,var=divmod(model,3)
if model not in range(9) or lod not in range(3):raise SystemExit('python garden.py [0..8] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['thanh-long', 'man-roi', 'bo-sap', 'thanh-long-con', 'man-roi-con', 'bo-sap-con', 'thanh-long-nghieng', 'man-roi-nghieng', 'bo-sap-nghieng']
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
if var:
 H=[3.81,3.357,4.617][var]
 r=[.176,.142,.168][var]
 idx=var
 aged=False
 S=[.827,.742,.85][var]
 bark=rgb([0x75503a,0x80604b,0x5f523e][var])
 profile=[
  [(0,0),(.093,.016),(.176,.101),(.102,-.083),(-.103,-.14),(-.302,-.25)],
  [(0,0),(.029,.021),(.011,.084),(.036,.01),(.117,-.048),(.327,-.175)],
  [(0,0),(-.051,-.037),(.112,-.18),(.18,.04),(.28,.17),(.26,.11)]][var]
 if habit==1:
  H,r,S=[(1.143,.018,.317),(.96,.016,.325),(1.181,.018,.362)][var]
  aged=False
  bark=rgb([0x817443,0x958257,0x718044][var])
  profile=[[(0,0),(.014,.016),(.028,.006),(.011,-.012),(-.027,.017),(-.014,.008)],
           [(0,0),(-.008,.01),(-.021,.016),(-.014,.002),(.009,-.016),(.017,-.005)],
           [(0,0),(.022,.018),(.009,-.005),(-.021,-.006),(.015,.011),(.052,.019)]][var]
 elif habit==2:
  H,r,S=[(3.26,.21,.904),(2.94,.178,.746),(4.036,.196,.861)][var]
  aged=True
  profile=[[(0,0),(.202,.051),(.51,.061),(.894,-.06),(1.11,-.15),(1.143,-.177)],
           [(0,0),(-.173,.018),(-.597,-.062),(-.829,.164),(-1.022,.2),(-1.324,.279)],
           [(0,0),(.31,.063),(.856,.185),(1.226,.237),(1.557,.061),(1.875,-.063)]][var]
 if habit!=1:r*=[.88,.92,.85][var]
 curve=CubicSpline(np.linspace(0,1,len(profile)),profile,bc_type='natural')
 seed(6167+var+habit*426)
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
   f=f+(.58 if aged else .49)*length*np.maximum(0,1-max(0,z)/(r*3.96))**2.21*np.exp((np.cos(delta)-1)*29)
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
   span=R0*length*[5.14,4.97,5.78][var]*load
   depth=R(.85,1.19)
   weight=R(.74,1.114)*load
   curve1=R(-.48,.49)
   if habit==1:weight*=1.48;span*=.99+.12*cos(5*a)
   points=[]
   heights=[(.015,1.76),(.15,1.12),(.286,.61),(.41,.256),(.55,.091),(.68,-.021),(.788,-.072),(.913,-.235),(1.04,-.66)]
   for f,h in heights:
    drift=(.57*sin(6.6*f)+.21*sin(14*f+j))*f*twist+curve1*f*f
    z=R0*(h*depth+.179*sin(12*f+a)*f+.072*f*cos(3*j)-.092*f*(1+sin(2*a)))
    if habit==1:z-=R0*(.045+.36*f)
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
  scale=(.061 if habit==1 else [.19,.213,.293][var])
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
 count=[[12,12,14],[4,5,6],[12,11,13]][habit][var]
 for j in range(count):
  seed(21341+habit*371+var*101+j*13)
  f=j/(count-1)
  t=[.172,.209,.227][var]+f*[.754,.725,.716][var]+R(-.014,.014)
  a=2.398*j+[2.97,.16,-.91][var]+R(-.27,.26)
  if var==1 and habit!=1:a+=.31*sin(j*.42)+.66
  reach=[1.846,1.715,1.757][var]*(1-.762*f**[1.86,2.06,1.661][var])*R(.9,1.14)
  lift=[1.105,.979,1.233][var]*(1-.42*f)+R(-.29,.31)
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
  if var==1:return k in (7,9,10) and (k==10 or (j+k)%5!=2)
  return k==10 or (k==8 and j%3!=2) or (k==7 and j%3==0)
 for j,(t,az,reach,high,_) in enumerate(limbs):
  seed(2695+habit*363+101*j+var*17)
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
   path=[end+side*reach2*q+d*reach2*.14*sin(pi*q)+Z*(up*q+.094*sin(4.1*q)+.092*sin(pi*q)*cos(j+2*k)) for q in np.linspace(0,1,6)]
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
     length=length*.57+[.393,.265,.306][var]+.052*cos(j*4.4+k)
     dz=.038+.083*sin(3*j+.924*k)-[.078,.03,.114][var]
    paths=np.array([root+vec(direction)*q*length+Z*(dz*q+(.137 if bearing else .075)*sin(pi*q))+side*.048*sin(q*3) for q in np.linspace(0,1,[7,4,3][lod])])
    sprays.append((paths,direction,j,k,h))
    if not lod:
     twigs.append((paths,np.linspace(min(.018*S,w2*.61) if bearing else min(.013*S,w2*.39),(.0052 if bearing else .0029)*S,len(paths)),rgb(0x7c6238),[],h==3))
 woodmeta=joined()
 vertices=groups['Trunk'][0][0]
 def getAxis(desc):
  off,num,n=desc
  return vertices[off:off+num*n].reshape(num,n,3).mean(1)
 sockets=[getAxis(a) for a in woodmeta.get('sockets',[])]
 assert len(sockets)==len(branchinfo)
 if not lod:assert len(woodmeta.get('shoots',[]))==len(sprays)
 def fruiting_tip(ix):
  n=4*ix+3
  if lod:return sprays[n][0][-1]
  return getAxis(woodmeta['shoots'][n])[-1]
# Peduncles are anchored to the final, smoothed wood. Measurements in metres.
from fork_skin import tube
fruits=[];blockers=[];serial=0
def stemwood(path,widths,tone):
 n=quality(9,3,3)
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
 # The pole along z is the blossom end, measured from the pedicel at top.
 h=size*[.152,.092,.178][var]*(1+.062*sin(phase))
 w=size*[.055,.038,.052][var]*(1+.046*cos(phase))
 if var==0:
  if tag%5==3:h*=.79;w*=.77;ripe=.085
 elif var==1:
  h*=1+.082*sin(2.37*phase)
  w*=.993+.058*cos(1.61*phase)
 else:
  h*=.975+.072*cos(phase*1.62)
  w*=1.025+.07*sin(phase*.87)
 waist=top+z*h*.5
 fruits.append([*map(float,waist[[0,2,1]]*[1,1,-1]),float(h)])
 tags.append(tag)
 blockers.append((waist,w*1.18,h,z))
 Q,F=globe(*[[(38,26),(14,10),(8,6)],[(32,24),(10,7),(5,4)],[(40,30),(12,9),(6,5)]][var][lod])
 u,v,s=Q.T;f=(s+1)*.5;rr=np.hypot(u,v)
 ang=np.arctan2(v,u)
 a=ang+.31*phase
 if var==0:
  # Waxy skin, low spiralling ribs, uneven ripeness around each bract.
  radius=w*rr*(1+.031*np.sin(5*a-8*f)*rr+.038*s)
  depth=h*(f+.028*np.exp(-40*f)-.019*f**23)
  C=mix(rgb(0xf94269),rgb(0xb80540),(.29+.39*ripe+.131*np.cos(5*a-8*f)*rr+.11*s)[:,None])
  C=mix(C,rgb(0xf48848),(.17+.76*np.exp(-14*f)+.19*(1-ripe))[:,None])
  C*=1+.145*np.sin(3*a+f*4)[:,None]*rr[:,None]
  C=mix(C,rgb(0x93ac3d) * (1+.086*np.cos(5*a-8*f))[:,None],max(0,.48-ripe)*2.1)
  offset=.016*w*s
 elif var==1:
  # Bell-shaped wax apple. Four raised lips curl into a hollow blossom basin.
  lobe=np.cos(4*a+.14*s)+.24*np.cos(2*a-.42)
  radius=w*PchipInterpolator([0,.033,.13,.31,.49,.675,.812,.897,.962,1],[0,.34,.457,.54,.749,.944,1,.959,.68,0])(f)
  radius*=1+.018*rr*np.sin(a*3)+.066*lobe*f**4+.045*cos(phase)*np.sin(2*pi*f)
  depth=h*(f+.061*np.exp(-24*f)-.128*f**18+.043*np.clip(rr*2,0,1)*f**6*lobe)
  offset=.112*w*np.sin(pi*f)*cos(phase)
  flush=np.clip(ripe+.233*s+.065*np.cos(4*a+.4)*rr+.062*np.sin(a*11+2*f),0,1)
  C=mix(rgb(0xf67f69),rgb(0x9c0128),flush[:,None])
  C=mix(C,rgb(0xf5d18b),(.79*np.exp(-f*13)+.19*(1-ripe))[:,None])
  C*=1+(.173*lobe*f**2-.54*f**24+.049*np.sin(9*a+f)*rr)[:,None]
 else:
  # Avocado, with an off-axis neck, broad rump, small pointed base and lenticels.
  radius=w*rr*(.888+(.286+.088*cos(1.42*phase))*s+.074*np.cos(4*f+2)+.042*sin(phase)*np.cos(2*pi*f))*(1+.029*np.cos(3*a)*rr+.018*np.sin(2*a+s))
  depth=h*(f+.037*np.exp(-30*f)-.011*f**23)
  offset=w*(.145+.092*sin(phase))*np.sin(pi*f)**1.2
  skin=np.clip(ripe+.16*s+.081*np.cos(3*a+6*f)*rr,.02,1.)
  C=mix(rgb(0x98aa38),rgb(0x214922),skin[:,None])
  C=mix(C,rgb(0x39452b),np.maximum(0,skin[:,None]-.67)*1.44)
  grain=gen.uniform(-.012,.012,len(Q))
  radius*=1+grain
  C*=1+grain[:,None]*5.4
  if not lod:C[gen.random(len(Q))<.039]*=1.34
 V=top+(np.cos(ang)[:,None]*x+np.sin(ang)[:,None]*y)*radius[:,None]+z*depth[:,None]+x*np.broadcast_to(offset,len(Q))[:,None]
 C*=gen.uniform(.947,1.054,(len(Q),1))
 if var==2:
  C=C*np.array([1.08,1.063,.895])+.96*rgb(0x080700)
  V+=x*w*(.114*sin(phase)*np.sin(pi*f))[:,None]
 emit('Fruit',V,F,C)
 if lod and var!=0:
  if lod==1 and var==1 and tag%3==1:
   ellipsoid(top+z*h*.893,.315*w*x,.305*w*y,.065*w*z,rgb(0x652422),6,3)
  return
 if var==0:
  # Each fleshy scale has two skins, rolled edges, a ridge and curling green point.
  for ring,(q,n,dl) in enumerate([(.14,4,.265),(.312,5,.31),(.492,5,.32),(.672,5,.334),(.826,4,.344),(.925,3,.28)]):
   for j in range(n):
    angle=az+tau*j/n+1.21*ring+gen.uniform(-.205,.205)
    d=x*cos(angle)+y*sin(angle);b=np.cross(z,d)
    start=q+gen.uniform(-.026,.026)
    L=dl*gen.uniform(.81,1.25)
    rows,cols=[(10,7),(4,3),(3,3)][lod]
    t=np.linspace(0,1,rows)[:,None];e=np.linspace(-1,1,cols)[None,:]
    bend=gen.uniform(.17,.363)
    curve=gen.uniform(-.42,.42)
    width=gen.uniform(.323,.463)*(1-t**1.66)**.93+.026
    center=start+t*L
    skin=np.sqrt(np.clip(4*start*(1-start),0,1))
    # Grow tangent to the rind. The upper scales continue into a loose crown.
    rad=skin*.828+.186*t+(1-2*start)*t*.46+bend*t**1.92
    rad=rad+.111*np.sin(pi*t)-.067*abs(e)*(1-t)+.048*np.exp(-5*e*e)*(1-t)
    rad+=.032*np.sin(7*t+angle)*t
    rad-=.052*t**4
    spread=e*width+curve*t*t
    body=top+z*h*(center-.046*t**4)[:,:,None]+w*(d*rad[:,:,None]+b*spread[:,:,None])
    thick=w*(.102*(1-t)+.029)
    spine=body-d*thick[:,:,None]
    base=mix(rgb(0xe12a56),rgb(0xf49166),gen.uniform(.06,.4))
    hue=mix(base,rgb(0xa4bf35),np.clip((t-.21)*2.2,0,1)[:,:,None])
    hue=mix(hue,rgb(0x3c7420),np.clip((t-.542)*1.9,0,1)[:,:,None])
    hue=hue*(.88+.095*np.exp(-15*e**2)+.145*e**4+.04*np.sin(t*6+angle))[:,:,None]
    if ripe<.28:hue=mix(hue,rgb(0x7ea438),.62*(1-t[:,:,None]))
    if lod:
     if lod==1 or (ring in (1,3,4,5) and j%2==0):
      emit('Calyx',body,quilt(rows,cols),hue)
     continue
    face=quilt(rows,cols);grid=np.arange(rows*cols).reshape(rows,cols)
    rim=np.r_[grid[0,:-1],grid[:-1,-1],grid[-1,:0:-1],grid[:0:-1,0]]
    nxt=np.roll(rim,-1);k=rows*cols
    walls=np.stack([nxt,rim,rim+k,nxt,rim+k,nxt+k],1).reshape(-1,3)
    emit('Calyx',np.vstack((body,spine)),np.vstack((face,face[:,::-1]+k,walls)),np.vstack((hue,hue*.74)).reshape(-1,3))
  if not lod:
   o=top+z*h*.981
   ellipsoid(o,x*w*.243,y*w*.246,z*.007,rgb(0x83532a))
   for j in range(9):
    d=x*cos(j*2.4)+y*sin(j*2.4)
    a=o+.145*w*d
    L=h*(.062+.065*sin(1.7*j)**2)
    wood([a,a+z*.42*L+.086*w*d,a+z*L+.052*w*d],[.0038,.0026,.00056],'Calyx',5)
 elif var==1:
  # Recessed dry remnants of stamens surrounded by the persistent calyx.
  bot=top+z*h*.876
  ellipsoid(bot,.305*w*x,.305*w*y,.046*w*z,rgb(0x552118))
  # Wavy, tapered, recurved sepals fused into the four ridges.
  for j in range(4):
   a=tau*j/4-.31*phase+.091*sin(phase+2*j)
   u=np.linspace(0,1,8)[:,None];v=np.linspace(-1,1,9)[None,:]
   angle=a+.736*v*(1-.44*u**3)+u*.13*sin(phase+j)
   D=x*np.cos(angle)[:,:,None]+y*np.sin(angle)[:,:,None]
   rr=.843-.638*u+.084*v*v
   rise=-.023+.235*np.sin(pi*u)**.78+.041*u-.093*v*v+.033*np.cos(v*4+j+phase)
   patch=bot+w*D*rr[:,:,None]+w*z*rise[:,:,None]
   tone=mix(rgb(0xb62339),rgb(0x621420),(.29+.41*u+.164*v*v)[:,:,None])
   emit('Calyx',patch,quilt(8,9),tone)
  for j in range(11):
   a=2.4*j+phase
   d=x*cos(a)+y*sin(a)
   o=bot+d*w*(.046+.129*sin(j*4)**2)
   wood([o,o+w*(.052*z+.018*d),o+w*(z*(.07+.061*cos(a)**2)+.055*d)],[.00057,.00041,.00059],'Calyx',4)
 else:
  # Corky pedicel collar and a dried terminal scar.
  ellipsoid(top+z*h*.037,.175*w*x,.188*w*y,z*w*.107,rgb(0x746232),12,7)
  ellipsoid(top+z*h*.988,.049*w*x,.053*w*y,.018*w*z,rgb(0x654322),8,5)

def stalk(pts,w,tone):
 path=np.array(pts)
 path=CubicSpline(np.arange(len(path)),path)(np.linspace(0,len(path)-1,quality(9,6,5) if var==0 else quality(10,3,2)))
 m=np.linspace(0,1,len(path))
 widths=w*(.998-.359*m+.317*m**8)
 if var==2:widths+=.79*w*(.37*np.exp(-((m-.29)/.103)**2)+.33*np.exp(-((m-.84)/.073)**2))
 stemwood(path,widths,rgb(tone))
tags=[]
skip={1:[24,31],7:[31,33,45,47,59],2:[88],6:[4,9,13,15]}
# A branching pitaya trained over a single weathered post. All joints
# use the same centreline knots at every LOD, including the fruit sockets.
from fork_skin import frame
def post():
 global H,r,S,aged,bark,sockets,sprays,woodmeta,leafCount
 H,r,S=(.79,.031,.36) if habit==1 else ((1.73,.084,.735) if habit==2 else (1.81,.078,.68))
 aged=habit==2;bark=rgb(0x79603d)
 sockets=[];sprays=[];woodmeta={}
 seed(71234+model*137)
 def fixed(z):return z*Z+(z/H)**1.15*pt(.261 if aged else .026,.049 if aged else .003,0)
 # Hand-hewn octagonal stake with bevelled top and a returned end-grain cap.
 n=quality(16,12,8)
 a=tau*np.arange(n)/n+.26
 sec=np.stack([np.cos(a),np.sin(a),a*0],1)
 heights=np.array([-.013,.08*H,.23*H,.65*H,.89*H,.986*H,H])
 span=np.array([1.08,1.056,1,.992,1.,1.024,.89])
 v=np.vstack([fixed(max(0,z))+Z*min(z,0)+sec*rad*r*(1+.041*np.sin(5*a))[:,None] for z,rad in zip(heights,span)])
 F=rings(len(heights),n).tolist()
 for i in range(1,n-1):F.extend([[0,i+1,i],[len(v)-n,len(v)-n+i,len(v)-n+i+1]])
 emit('Trunk',v,F,np.tile((.93+.09*np.sin(3*a))[:,None]*bark,(len(heights),1)))
 if habit!=1:
  for a in [.41,1.98]:
   wood([fixed(H*.93)+vec(a)*f for f in [-.416,0,.416]],[.03,.036,.03],'Props',10)
  ring=np.array([fixed(.957*H)+vec(t)*(.403+.017*sin(3*t)) for t in np.linspace(0,tau,quality(73,40,26))])
  wood(ring,np.full(len(ring),.021),'Props',9)
 # Fit split fibre ties over the horizontal section of all climbing stems.
 from scipy.spatial import ConvexHull
 def ties():
  for ht in ([.213,.436] if habit==1 else [.27,.59,.843]):
   z=H*ht
   rad=.0038 if habit==1 else .0054
   height=rad*(1 if lod==0 else 1.4)
   samples=[]
   for V,F,_,_ in groups['Pads']+groups['Trunk']:
    if V[:,2].max()<z-.017 or V[:,2].min()>z+.017:continue
    if not lod:samples.extend(V[np.abs(V[:,2]-z)<.016,:2])
    for h in (z-.016,z,z+.016):
     a,b=V[F.ravel()],V[np.roll(F,1,axis=1).ravel()]
     keep=(a[:,2]<=h)&(b[:,2]>h)
     a=a[keep]; b=b[keep]
     samples.extend((a+(b-a)*((h-a[:,2])/(b-a)[:,2])[:,None])[:,:2])
   points=np.array(samples)
   face=points[ConvexHull(points).vertices]
   # Offset along the intersection of the two neighbouring surface normals.
   if lod and len(face)>38:
    q=np.arange(36)*tau/36
    face=face[np.unique((face@np.vstack([np.cos(q),np.sin(q)])).argmax(axis=0))]
   e=norm(np.roll(face,-1,0)-face)
   n=np.stack([e[:,1],-e[:,0]],1)
   prev=np.roll(n,1,0)
   shift=(n+prev)/(1+(n*prev).sum(1,keepdims=True))
   shape=face+shift*height*(1.41 if not lod else 1.19)
   ring=np.c_[shape,np.full(len(shape),z)]
   ring=np.roll(ring,-ring[:,1].argmin(),0)
   o=ring[0]
   for j in ([0,1] if lod==0 else [0]):
    path=np.vstack([ring,ring[0]])+Z*((j-.5)*2.16*rad if not lod else 0)
    t=np.arange(len(path))[:,None]
    path[:,2]+=np.sin((path[:,0]-o[0])*25)*.0021
    g=tube(path,np.full(len(path),height),quality(8,5,3))
    tone=rgb(0xb18a54)*(.91+.1*np.sin(np.arange(g.shape[1])*3.1+.3*t))[:,:,None]
    emit('Props',g,rings(len(path),g.shape[1]),tone)
   if not lod:
    a=vec(-pi*.5);s=vec(0)
    for j in (-1,1):
     p=o+s*j*rad+a*rad*.69
     loop=[p+rad*(a*1.14+s*sin(q)*.65+Z*sin(q)*2.32-a*cos(q)*1.41) for q in np.linspace(0,tau,13)]
     g=tube(np.array(loop),np.ones(len(loop))*rad*.82,6)
     emit('Props',g,rings(len(loop),6),rgb(0xa28049))
     tail=np.array([o+rad*(a*1.85+Z*.5),o+rad*(a*3+s*2*j-Z*.6),o+rad*(a*4+s*4*j-Z*3),o+rad*(a*4.6+s*5.3*j-Z*(8+j*2))])
     g=tube(tail,np.array([.98,.94,.9,.61])*rad,6)
     emit('Props',g,rings(len(g),6),rgb(0xc4a061))
 def pad(ctrl,radius,angle,key,age,vertical=False):
  gen=np.random.default_rng(11667+key*87+model)
  curve=CubicSpline(np.linspace(0,1,len(ctrl)),ctrl,bc_type='natural')
  runs=np.linalg.norm(np.diff(ctrl,axis=0),axis=1).sum()
  dots=max(4,round(runs/.056))
  steps=max(10,dots*4) if not lod else (max(6,round(dots*1.75)) if lod==1 else max(4,round(dots*.67)))
  T=np.linspace(0,1,steps+1)
  T+=.219/steps*np.sin(T*pi)*np.sin(T*steps*1.24+key)
  P=curve(T)
  U,B=frame(P)
  # A three-winged fleshy stem with curved, crenate margins.
  n=quality(24,12,6)
  a=np.arange(n)*tau/n
  flare=((1+np.cos(a*3))*.5)**2.67
  spin=angle+.24*np.sin(4*T+key)+.16*T
  radial=U[:,None,:]*np.cos(a[None,:]+spin[:,None])[:,:,None]+B[:,None,:]*np.sin(a[None,:]+spin[:,None])[:,:,None]
  width=radius*(.534+.49*np.sin(T*pi)**.45)*(1+.091*np.sin(T*7+key)+.033*np.sin(T*13.2+key*2))
  if key>=120 and key<210:width*=1+.117*cos(key*.89)
  shell=.415+.568*flare[None,:]+(.084 if lod<2 else .042)*flare[None,:]*np.cos(T*tau*dots+.26*np.sin(T*14+key))[:,None]
  V=P[:,None,:]+radial*width[:,None,None]*shell[:,:,None]
  tone=mix(rgb(0x145436),rgb(0x7ba83e),np.clip(age,0,1))
  C=tone*(.93+.084*np.cos(5*T+key)+.076*T)[:,None,None]*(.84+.26*flare[None,:,None])
  C=mix(C,rgb(0x94b844),(.255*flare**2)[None,:,None])
  if vertical:
   cork=np.clip((.47-P[:,2,None]/H)*1.42+.081*np.sin(13*T[:,None]+5*a)+.089*np.cos(3*a-11*T[:,None]),0,.83)
   C=mix(C,rgb(0x806038),cork[:,:,None])
  else:
   wear=np.clip(.12-age*.12+.178*np.cos(key*2.1+T[:,None]*7+a)*np.sin(T[:,None]*5-key),0,.23)
   C=mix(C,rgb(0xa07842),wear[:,:,None])
   if key>=270 and key%3==1:C=mix(C,rgb(0xa4bc49),T[:,None,None]**2*.54)
  f=rings(len(P),n).tolist()
  for j in range(1,n-1):f.extend([[0,j+1,j],[len(P)*n-n,len(P)*n-n+j,len(P)*n-n+j+1]])
  emit('Pads',V,f,C.reshape(-1,3))
  if lod<2:
   # Small raised areoles sit directly on the ribs with short paired spines.
   x0=np.arange(4 if not lod else 6,steps,4 if not lod else 6)
   if len(x0):
    at=V[x0,::n//3].reshape(-1,3);D=radial[x0,::n//3].reshape(-1,3)
    up=np.repeat(norm(curve(T[x0],1)),3,axis=0)
    side=norm(np.cross(up,D))
    u=np.arange(len(at))[:,None,None]
    L=radius*gen.uniform(.066,.101,(len(at),1))
    base=at-D*L*.56
    grain=np.stack([base+up*L,base+side*L*.77,base-up*L,base-side*L*.77,at+D*L*.47],1)
    face=np.array([[0,1,4],[1,2,4],[2,3,4],[3,0,4]])
    emit('Eyes',grain,(face+5*u).reshape(-1,3),rgb(0xb79d62))
    if lod==0:
     for sideSign in [-1,1]:
      tip=at+L*(1.38*D+.82*sideSign*side+.45*up)
      emit('Eyes',np.stack([at+.19*up*L,at-.24*up*L,at+L*side*.25*sideSign,tip],1),np.array([[0,1,3],[1,2,3],[2,0,3]])+4*u,rgb(0x755633))
  return curve
 # Climbing mother pads, fibrous roots and narrow shoots beside the ties.
 mothers=[]
 for j in range(2 if habit==1 else 4):
  a=j*tau/(2 if habit==1 else 4)+.26
  root=vec(a)
  def axispt(f):return fixed(f*H)+vec(a+.13*sin(4*f+.5*j))*(r+(.016 if habit==1 else .029))
  joints=[0,.53,.994] if habit==1 else [0,.342,.682,.99]
  for b,(lo,hi) in enumerate(zip(joints,joints[1:])):
   end=hi if habit!=1 else hi*(.83 if j else 1.)
   start=lo if habit!=1 else lo*(.83 if j else 1.)
   mother=pad([axispt(f) for f in np.linspace(start,end,5)],.039 if habit==1 else .056,a+.71*b,10*j+b,.28+.092*b,True)
  mothers.append(mother(1))
  for q in range(3):
   d=vec(a+(q-1)*.69+.24*sin(j+q*1.18))
   L=R(.116,.211) if habit==1 else R(.294,.52)
   bend=vec(a+pi/2)*L*.127*cos(j*3+q)
   path=[axispt(.048),axispt(.014)+.13*L*d,axispt(0)+L*.42*d+bend+Z*.004,axispt(0)+L*.74*d-.012*Z+bend*.3,axispt(0)+d*L-.039*Z]
   if not lod:
    point=path[2];side=vec(a+(1 if q%2 else -1)*1.21)
    wood([point,point+side*L*.18+d*.024,point+side*L*.29+d*.043-Z*.008,point+side*L*.41+d*.092-Z*.021],[.0052,.0036,.0026,.0011],'Roots',6)
   wood(path,np.array([.024,.021,.013,.008,.004])*(.56 if habit==1 else 1),'Roots',7)
  if lod<2:
   for q in [.18,.267,.414,.516,.64,.76,.842]:
    origin=axispt(q)+vec(a+pi/2)*.019*sin(32*q+j)
    wood([origin,origin-.025*root-Z*.029+vec(a+pi/2)*.025,origin-.031*root-.079*Z+vec(a+pi/2)*.037,origin-.042*root-Z*(.095+.029*sin(j+61*q))],[.0047,.0034,.002,.001],'Roots',5)
 if habit==1:
  for q,(j,f,a) in enumerate([(0,.49,-.49),(0,.98,.44),(1,.779,3.37)]):
   o=mothers[j] if q==1 else fixed(f*H)+vec(j*pi+.26)*(r+.013)
   pad([o,o+vec(a)*.061+Z*.058,o+vec(a)*.124+Z*.163,o+vec(a)*.145+Z*.263],.037,a,84+q,.67+.149*q)
  ties()
  return
 ties()
 for i in range(16 if aged else 15):
  a=i*2.39996+.113*model+R(-.094,.094)
  d=vec(a);side=vec(a+pi*.5)
  j=round((a-.26)/(tau/4))%4
  base=mothers[j];apex=fixed(H)
  radius=R(.394,.773)+(.203*cos(a) if aged else .061*sin(a*2))
  rise=R(.194,.404) if i%3 else R(.055,.165)
  drop=R(.337,1.026)+(.232*cos(a) if aged else .136*sin(3*a+.2))
  twist=R(-.198,.201)
  p=apex+d*radius+Z*rise
  neck=p-side*twist*.38-.053*d-.083*Z
  tip=apex+d*(radius+.166+.092*sin(i*4.5))+side*twist-Z*drop
  joint=mix(p,tip,.316+.084*sin(i*4))+d*(.127+.061*sin(i*.61))
  age=R(.18,.61)
  pad([base,mix(base,neck,.37)+Z*.085,neck,p],R(.048,.075),a,120+i,age)
  pad([p,p+.099*d-Z*.037,mix(p,joint,.63)+d*.045,joint],R(.052,.079),a+.51,150+i,age+.066)
  distal=pad([joint,mix(joint,tip,.2)+d*.032,mix(joint,tip,.62)-side*.042,tip],R(.059,.084),a+.41,180+i,age+.11)
  if i%4==1:
   q=distal(.47)
   pad([q,q+side*.102+d*.055-Z*.06,q+side*.193+d*.081-Z*.16,q+side*.198+d*.086-Z*.325],.051,a,210+i,.681)
  if i%4==2:continue
  mid=distal(R(.54,.915))
  z=unit(d*R(.94,1.16)+side*R(-.18,.18)-Z*R(.145,.421))
  attach=mid+z*(.066+.008*cos(a*1.83)+(.019 if model==0 and i in (8,12) else 0))
  sizeVal=R(.829,1.096);ripeVal=R(.31,1)
  if i in skip.get(model,[]):continue
  stemwood([mid,mid+z*.024,attach-z*.012,attach+z*.011],[.012,.021,.018,.025],rgb(0x719735))
  fruit(attach,z,sizeVal,a+pi/2,ripeVal,i)
 for i in range(12):
  a=2.39996*i+1.4
  d=vec(a)
  org=mothers[round((a-.26)*2/pi)%4]
  L=R(.127,.591);up=R(.155,.532)*(.61 if i%3==0 else 1.)
  pad([org,org+d*.13+Z*.16,org+d*(L*.76)+Z*up,org+d*L+Z*(up-.062)],R(.033,.059),a,270+i,R(.52,.94))


if var==0:post()
elif habit!=1:
 for ix,(j,k,a) in enumerate(branchinfo):
  if ix in skip.get(model,[]) or not laden(j,k):continue
  seed(2759+ix*43+model*211)
  origin=fruiting_tip(ix)
  az=a+R(-.387,.387)
  d=vec(az);left=vec(az+pi/2)
  if var==1:
   n=pick([2,2,3,3,4,3])
   mid=origin+d*R(.041,.08)-Z*.028
   stalk([origin,mix(origin,mid,.42)+.009*Z,mid],.0051,0x648337)
   for m in range(n):
    ang=az+tau*m/n+.11*sin(ix)
    o=vec(ang)
    L=max(.046,.05/sin(pi/n))
    top=mid+L*o-Z*R(.033,.083)
    stalk([mid,(mid+top)*.5+Z*.008,top-.014*Z],.00349,0x879843)
    fruit(top,-Z+.234*o,R(.821,1.071),ang,R(.256,1.),ix)
  else:
   n=2 if ix%4==1 else 1
   for m in range(n):
    side=(2*m-1 if n==2 else 0)*left
    top=origin+d*R(.066,.104)+side*.076-Z*R(.091,.176)
    stalk([origin,origin+.046*d-.018*Z+side*.032,mix(origin,top,.649)+d*.021+left*.015*cos(ix),top-.018*Z],.00692,0x737638)
    fruit(top,-Z+.094*d+side*.115,R(.846,1.135),az+pi/2,R(.28,.919),ix)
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
 outer=habit!=1 and serial%4==3 and laden(*branchinfo[serial//4][:2])
 gen=np.random.default_rng(12917+habit*812+serial*117+var)
 D=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
 juvenile=serial%13==4 or (habit==1 and serial in (0,3,len(sockets)))
 if var==1:
  count=(8 if habit==1 else 2*int(gen.integers(6,10)))
  t=np.repeat(np.linspace(.043,.99,count//2),2)[:,None]**.94
  pivot=np.column_stack([np.interp(t.ravel()*D[-1],D,path[:,k]) for k in range(3)])
  turn=angle+(np.arange(count)%2)[:,None]*pi+1.218+.48*np.sin(t*5)+gen.uniform(-.117,.117,t.shape)
  length=gen.uniform(.82,1.175,t.shape)*.211*(1-.319*t**6)
  if habit==1:length*=.742
  width=length*gen.uniform(.89,1.121,t.shape)*.258
  y=gen.uniform(-.697,.097,t.shape)+.451*t**3
 else:
  # Simple alternate avocado blades, crowded just below the terminal bud.
  count=8 if habit==1 else int(gen.integers(10,16))
  t=(1-np.linspace(.973,.012,count)**1.39)[:,None]
  pivot=np.column_stack([np.interp(t.ravel()*D[-1],D,path[:,k]) for k in range(3)])
  turn=angle+np.arange(count)[:,None]*2.39996+gen.uniform(-.31,.31,t.shape)
  length=gen.uniform(.85,1.168,t.shape)*(.163 if habit==1 else .246)*(1-.184*t**6)
  width=length*gen.uniform(.16,.216,t.shape)
  y=gen.uniform(-1.13,-.042,t.shape)+.65*t**3
 if habit!=1:
  length*=[.9,.95,.9][var];width*=[.9,.95,.9][var]
 d=np.hstack([np.cos(turn),np.sin(turn),turn*0])
 tip=norm(d+Z*y+(.16 if var==1 else .035)*vec(angle))
 across=norm(np.cross(Z,tip))
 perp=norm(np.cross(tip,across))
 roll=gen.uniform(-.81,.81,t.shape)
 twist=gen.uniform(-.72,.72,t.shape)
 arch=gen.uniform(.106,.269,t.shape)*[.627,.691,.702][var]
 camber=gen.uniform(.14,.325,t.shape)
 hue=mix(rgb([0x15452c,0x17412a,0x133b22][var]),rgb([0x7a963e,0x789e45,0x799333][var]),gen.uniform(.08,.84,t.shape))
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
  keep[(np.arange(count)+serial)%5<2]=False
  width*=1.15;length*=1.099
 if lod==2 and habit!=1:
  keep[(np.arange(count)+serial)%5>=(3 if outer else 2)]=False
  length*=1.31;width*=1.59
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
    shapeWidth=max(.082,1.01*sin(pi*u**[1.103,.898,1.045][var])**[.605,.556,.811][var]+.052)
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
if var and habit==1:
 for ix,(j,k,a) in enumerate(branchinfo):foliage(sockets[ix],a,ix)
 foliage(np.array([axis(t) for t in np.linspace(.865,1,10)]),-1.21,len(sockets))
for ix,(path,a,j,k,h) in enumerate(sprays):
 if not lod:path=getAxis(woodmeta.get('shoots',[])[ix])
 else:
  parent=sockets[ix//4]
  start=parent[round((len(parent)-1)*(.4+.2*h))]
  path=path+(start-path[0])*np.linspace(1,0,len(path))[:,None]
  if lod==2 and not (h==3 and laden(j,k)):path=path[::2]
  strand=tube(path,np.linspace(.0098,.0049,len(path)) if h==3 and laden(j,k) else np.linspace(.007,.002,len(path)),3)
  if lod==2 and not (h==3 and laden(j,k)):
   if h==1 or (h==0 and ix//4%2) or (var==1 and h==2 and ix//4%3==1):continue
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
 for j in range(0 if habit==1 or not var else quality([54,48,23][var],[15,12,7][var],0)):
  o=piles[j%9]+vec(R(0,tau))*R(.06,.639)*S+Z*.002
  d=vec(R(0,tau))*R(.109,.259)*S
  b=np.cross(Z,d)*(.096)
  col=rgb(pick([0x9a7a28,0xa79a46,0x9f8836,0x7c913a]))
  emit('Litter',[o,o+d*.54-b,o+d*.91-b*.723+Z*.008,o+d+Z*.014,o+d*.94+b*.71+Z*.011,o+d*.53+b,o+d*.58+Z*.003],[[6,i,(i+1)%6] for i in range(6)],col)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Vuon Xanh V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 curve=np.sin(pi*t**([1.103,.898,1.045][var]+.066*np.cos(5*k)))
 margin=curve**[.605,.556,.811][var]*(.91+.051*np.cos(7*t+k))
 margin=np.maximum((.069+.013*var)*(1-t)**4,margin)
 bite=.028*np.sin(41*t+k*14)*np.sin(9*t+k)*np.sin(pi*t)**2
 margin*=1+bite-.068*np.exp(-((t-.36-.109*k)/.039)**2)*(x<0)
 alpha=np.clip(.5+85*(margin-abs(x)),0,1)*(y>=0)*(y<1)
 centre=np.exp(-(x/(.012+.025*(1-t)))**2)
 veins=[11,15,11][var]*t-abs(x)*(1.11+.54*t)-.29*x*x+.285*np.sin(8*t+k)+np.sign(x)*.21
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
if leafCount or not var:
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
 if name=='Fruit':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=[.491,.301,.815][var]
 if name=='Pads':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.58
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .93
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=len(g['materials'])-1)]))
 if name=='Leaves' and var!=0:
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
