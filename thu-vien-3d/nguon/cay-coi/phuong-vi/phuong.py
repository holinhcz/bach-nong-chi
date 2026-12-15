"""Delonix regia. Metres, z up. python3 phuong.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(3) or lod not in range(3):raise SystemExit('python phuong.py [0..2] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['phuong-non', 'phuong-tan-xanh', 'phuong-do']
stem=ids[var];dry=var==2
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
 if name=="Leaves" or (name in ("Trunk","Boughs","Roots") and lod==0):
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
def rod(name,P,r,c,n=5):
 P=np.array(P);W=norm(np.gradient(P,axis=0));a=Y if abs(W[0,1])<.84 else X
 U=[]
 for tangent in W:
  a=unit(a-tangent*tangent.dot(a));U.append(a)
 U=np.array(U);V=np.cross(W,U)
 angle=np.arange(n)*tau/n
 normal=U[:,None,:]*np.cos(angle)[None,:,None]+V[:,None,:]*np.sin(angle)[None,:,None]
 v=P[:,None,:]+normal*np.asarray(r)[:,None,None]
 if name in ('Twigs','Fruit'):
  K=(len(P)-1)*n
  cap=[[K+j,K+(j+1)%n,K+n] for j in range(n)]
  emit(name,np.vstack([v.reshape(-1,3),P[-1]]),np.vstack((rings(len(P),n),cap)),c,np.vstack([normal.reshape(-1,3),W[-1]]))
 else:emit(name,v,rings(len(P),n),c,normal)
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
 if lod==0 and (main or roots or W[0]>.051) and len(P)>4:
  amount=2 if main or roots or W[0]>.051 else 1
  steps=np.interp(np.arange((len(P)-1)*amount+1)/amount,np.arange(len(P)),d)
  P=CubicSpline(d,P,bc_type='natural')(steps)
  W=PchipInterpolator(d,W)(steps)
  d=steps
 if not main and not roots and lod==0:
  W[:2]*=[1.34,1.06]
 if main and lod<2 and len(P)>5:
  # Add rings near the bark. Preserve branch centreline interpolation at the join.
  Rb=rad(P[0,2]/H)
  k=min(d[-1]*.39,Rb/max(.45,np.linalg.norm(unit(P[1]-P[0])[:2])))
  samp=np.unique(np.r_[d,0,k*.776,k*.96,k*1.16,k*1.47])
  W=PchipInterpolator(d,W)(samp)
  P=CubicSpline(d,P,bc_type='natural')(samp)
  lip=np.exp(-((samp-k*.84)/(.61*k))**2)
  W*=1+.33*lip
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
  D[:,:,2]*=1.07
  wave+=.086*np.cos(a*3+6*t)
 if main:
  # Broaden the lower lip of the collar, then let it flow into the limb.
  ramp=np.exp(-(t/.168)**2)
  D[:,:,2]*=1+ramp*(.52-.38*D[:,:,2])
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
  blend=np.clip((1.77-distance/radius0)/.798,0,.954)
  radial=norm(radial-E[0]*.04)
  N=norm(mix(N,radial,blend**1.24))
 if roots:
  outward=norm(V*np.array([1,1,0]))
  contact=np.clip(1.26-t*2.31,0,.914)
  N=norm(mix(N,outward,contact[:,:,None]))
 C=bark*(.96+wave[:,:,None]*1.19+N[:,:,2:]*.115)
 if aged or roots:
  patch=np.clip(.54+.42*np.sin(V[:,:,0]*4.2+V[:,:,1]*2.6+V[:,:,2]*1.9)+.22*np.cos(6*a+14*t),0,1)
  C=mix(C,rgb(0x5a6931),patch[:,:,None]*np.maximum(N[:,:,2:],0)**1.7*(.79 if roots else .59))
 C*=np.clip(.68+1.17*V[:,:,2:],.41,1)
 uv=np.stack([np.broadcast_to(a/tau,(K,m+1)),np.broadcast_to(d[:,None]/max(.74,3.92*W[0]),(K,m+1))],-1)
 emit(name,V,quilt(K,m+1),C.reshape(-1,3),N,uv)
 if name=='Boughs':
  emit(name,np.vstack([V[-1,:m],P[-1]]),[[k,(k+1)%m,m] for k in range(m)],bark*.94,np.tile(E[-1],(m+1,1)))
# Healed branch scars. The dark centre is set into a raised irregular lip.
def scar(a,t,sz):
 radial=vec(a);ac=vec(a+pi/2)
 m=16 if not lod else 9
 angles=np.arange(m)*tau/m
 points=[];colors=[];ns=[]
 for frac,rise,col in [(1.17,-.081,.68),(1.,.128,1.07),(.84,.181,1.34),(.7,.137,.72),(.56,.092,.5),(.37,.108,.73),(.003,.066,.45)]:
  h=1.38+.44*sin(12*a+4*t)
  z=t*H+sz*frac*h*np.sin(angles)*(1+.149*np.sin(3*angles+a))
  delta=a+sz*frac*(np.cos(angles)+.31*np.sin(angles)+.108*np.sin(4*angles+t)) / rad(t)
  for zz,aa in zip(z,delta):
   dist=shape(np.array([aa]),zz)[0][0]*rad(zz/H)
   points.append(axis(zz/H)+vec(aa)*(dist+sz*((.074 if sz>.16 and frac<.69 else 0)+rise+.027*sin(zz*12+3*aa))))
   colors.append(bark*col*(.27 if sz>.16 and frac<.69 else 1.))
   ns.append(unit(radial+Z*((zz-t*H)/sz)*.38+ac*(aa-a)))
 emit('Trunk',points,rings(7,m),colors,ns)
from scipy.interpolate import PchipInterpolator,CubicSpline
H=[2.66,6.64,6.16][var]
r=[.068,.326,.513][var]
idx=var
aged=var==2
S=[.49,1,1.065][var]
bark=rgb([0x878267,0x766C59,0x6b604f][var])
profile=[
 [(0,0),(-.046,.016),(-.047,-.03),(.097,.031),(.12,.048),(.203,.13)],
 [(0,0),(-.143,.111),(-.239,.182),(.257,.443),(.514,.372),(.921,.271)],
 [(0,0),(.28,.062),(.64,.128),(.145,-.041),(-.34,.056),(-1.23,.35)]][var]
curve=CubicSpline(np.linspace(0,1,len(profile)),profile,bc_type='natural')
seed(8242+var)
nr=[5,7,9][var]
roots=[(j*tau/nr+R(-.282,.282),R(.638,1.283),R(-1,1)) for j in range(nr)]
def axis(t):return pt(*curve(max(t,0)),t*H)
def rad(t):
 return r*np.interp(t,[0,.041,.159,.37,.64,.81,.94,1],[1.33,1.112,.985,.829,.51,.333,.18,.052])*(1+.028*sin(t*22+idx))
def shape(a,z):
 t=z/H
 u=a-.135*sin(6*t)-.067*z
 furrow=(.5+.5*np.sin(u*13+.49*np.sin(u*6+z*1.64)))**4
 f=1+.054*np.sin(6*u)+.029*np.cos(11*u+z)+.016*np.sin(19*a+1.25*z)-.046*furrow
 for angle,length,twist in roots:
  delta=a-angle-.099*sin(z*2+angle)*twist
  f=f+.697*length*np.maximum(0,1-max(0,z)/(r*3.96))**2.21*np.exp((np.cos(delta)-1)*29)
 # Eased swelling below the main forks.
 for fork in [[.47,.68,.83],[.336,.476,.66],[.29,.415,.6]][var]:
  f+=np.exp(-((t-fork+.008)/.034)**2)*(.106+.046*np.sin(a*4+17*t))
 return f,furrow

def trunk_grid(V,C,uv,ends=None):
 V=np.asarray(V);B=V[:,:-1]
 N=norm(np.cross(np.roll(B,-1,axis=1)-np.roll(B,1,axis=1),np.gradient(B,axis=0)))
 if ends is not None:N[0]=ends
 N=np.concatenate([N,N[:,:1]],1)
 emit('Trunk',V,quilt(len(V),V.shape[1]),np.vstack(C),N,uv)
 return N

def rootwood(R0):
 for j,(a,length,twist) in enumerate(roots):
  seed(746+var*305+j*23)
  span=length*R0*(5.02 if aged else 4.38 if var else 3.19)
  D=vec(a);V=vec(a+pi/2)
  curl=twist*R(.678,1.19)
  swing=R(-.488,.467)
  points=[]
  for u,z in [(.03,1.54),(.203,.936),(.35,.586),(.46,.309),(.603,.125),(.71,.024),(.813,-.062),(.937,-.292),(1.07,-.49)]:
   w=u*(.39*sin(6.7*u)+.153*sin(13.6*u+j))*curl+swing*u*u
   points.append(D*span*u+V*R0*w+Z*R0*(z+.114*sin(u*10+a)*u))
  W=R0*np.array([.623,.512,.419,.328,.267,.204,.161,.11,.045])*(.81+.2*length)
  keep=[0,3,5,8] if lod==2 else [0,2,3,4,6,7,8] if lod else range(9)
  wood(np.array(points)[keep],W[list(keep)],'Roots',9)
  if lod==2 or not var or length<.82:continue
  for k in ([4,6] if not lod and j%3 else [4]):
   q=points[k];side=1 if (k==4)^(j%2==0) else -1
   d=vec(a+side*R(.477,1.13))
   reach=R(.861,1.488)*R0
   p=q+d*reach*.45-Z*R0*(.152 if k==4 else .061)
   f=q+d*reach*.881+V*R0*.173*side
   f[2]=R0*R(-.16,-.096)
   wood([q,p,f,f+d*reach*.43-Z*R0*.23],R0*np.array([.163,.112,.071,.014])*(1 if k==4 else .675),'Roots',6)
   if not lod and k==4 and aged and j%3==0:
    rod('Roots',[p,p+V*R0*side*.323-Z*.095*R0,p+V*side*R0*.806-Z*.24*R0],[.074*R0,.038*R0,.008*R0],bark*.73,5)

def woodcolor(a,z,F,t):
 v=bark*(1-.194*F+.049*np.sin(a*7+.71*z)+.063*np.cos(5*a+z))[:,None]
 v=mix(v,rgb(0xA48A63),.438*t**.91)
 moss=np.clip(.224+.233*np.cos(a*3-.9*z)+.14*np.cos(14*a+4*z)+.373*np.sin(5*z+2*a),0,1)
 v=mix(v,rgb(0x586834),moss[:,None]*(.954 if aged else .654)*exp(-z*.81))
 return v*np.clip(.729+.53*z,.57,1.013)

def trunk():
 m=([24,12,6] if not var else [54,26,10] if aged else [38,18,8])[lod]
 a=np.linspace(0,tau,m+1)
 D=np.stack([np.cos(a),np.sin(a),a*0],1)
 heights=np.unique(np.r_[np.linspace(-.042,r*2.748,[10,6,3][lod]),np.linspace(0,H,[36,19,10][lod])])
 V=[];C=[];uv=[]
 for z in heights:
  t=max(0,z/H)
  f,F=shape(a,z)
  V.append(axis(z/H)+D*f[:,None]*rad(t))
  C.append(woodcolor(a,z,F,t))
  uv.append(np.stack([a/tau,z*.52+.026*np.sin(6*a+z)],1))
 trunk_grid(V,C,uv)
 emit('Trunk',np.vstack([V[-1][:m],axis(1)]),[[k,(k+1)%m,m] for k in range(m)],bark,np.tile(Z,(m+1,1)))
 if lod==0:
  if not var:
   for j in range(8):scar(-1.5+2.41*j,.144+.092*j,.009+.003*sin(j))
  if aged:scar(-1.34,.223,.177)
  for j in range([2,5,7][var]):
   seed(idx*43+j+768)
   scar(-1.74+j*2.41+R(-.34,.26),R(.086,.368),r*R(.166,.267))
 rootwood(r)
trunk()
def quality(a,b,c):return (a,b,c)[lod]
# Low, forked scaffold. Each leader fans into a different part of the umbrella.
buds=[]
def shoot(P,w):
 if lod<2:rod('Twigs',P,np.linspace(w,.26*w,len(P)),bark*1.11,quality(4,3,3))
 else:
  u=unit(P[-1]-P[0]);b=unit(np.cross(u,Z if abs(u[2])<.8 else X))
  for axis0 in [b,np.cross(u,b)]:
   emit('Twigs',[P[0]-axis0*w,P[0]+axis0*w,P[-1]],[[0,1,2]],bark)
def burst(o,a,z,key,scale):
 buds.append((o,a,z,key,scale))
def grow():
 scale=[1.276,5.64,6.626][var]
 count=[8,13,14][var]
 for j in range(count):
  seed(9217+var*317+j*827)
  a=.18+2.39996*j+R(-.158,.158)
  f=j/(count-1)
  t=[.435,.314,.291][var]+f*.522+R(-.033,.035)
  L=scale*R(.88,1.107)*(1-.54*f**1.7)
  if aged:L*=1+.126*cos(a*2+.19)
  o=axis(t);D=vec(a);B=vec(a+pi/2)
  height=H*([.756,.744,.755][var]+.307*f+R(-.083,.063))
  if not var:height-=.146*H*(1-f)
  if aged:height+=.36*cos(a*2+1.3)
  deflection=R(-.277,.288)
  wobble=R(-.06,.06)
  def line(x):
   lift=(height-o[2])*(.768*(1-exp(-3.96*x))+.232*x**3)
   return o+L*(D*x+B*(deflection*x*x+.065*sin(x*9+j)*x)+Z*(wobble*sin(6*x)+.026*x*sin(12*x+j)))+Z*lift
  nodes=[0,.054,.135,.243,.37,.491,.621,.752,.867,.94,1]
  P=[line(x) for x in nodes]
  size=rad(t)*R(.542,.674)
  W=size*np.array([1.05,.963,.83,.757,.646,.54,.427,.329,.204,.131,.06])
  wood(P,W,n=10 if var else 8,main=True)
  burst(P[-1],a,1,j*500,1)
  forks=[4,6,7,8] if not var else ([3,4,5,6,7,8,9] if L>4.1 else [4,5,6,7,8,9])
  for ii,k in enumerate(forks):
   seed(6325+j*73+k)
   sign=1 if (ii+j)%2 else -1
   ang=a+sign*R(.672,1.27)
   u=vec(ang);b=vec(ang+pi/2)
   length=L*R(.341,.59)*(1-.625*nodes[k])
   lift=R(.075,.193)*length+S*R(.153,.528)
   if not var:lift*=.655
   curl=R(-.246,.215)
   def offset(x):
    return u*length*x+b*length*(curl*x*x+.069*sin(6*x))+Z*(lift*(.646*sqrt(x)+.354*x*x)+length*.042*sin(6.27*x))
   branch=[P[k]+offset(x) for x in (0,.244,.51,.781,1.)]
   w=min(W[k]*.819,.047*length+.008*S)
   if w<.022 or lod==2:rod('Twigs',branch,np.linspace(w,w*.22,5),bark,3)
   else:wood(branch,np.array([1,.774,.552,.313,.142])*w,n=6)
   root=1+j*500+ii*20
   burst(branch[-1],ang,nodes[k],root,R(.904,1.099))
   for m in ([1,3] if length>1.29 else [2] if length>.615 else []):
    aa=ang+(-1 if (j+m)%2 else 1)*R(.827,1.413)
    span=length*R(.336,.653)*(1.17-.12*m)
    start=branch[m]
    end=start+vec(aa)*span+Z*R(.061,.371)*span
    shoot([start,mix(start,end,.51)+vec(aa+1.57)*.083*span+Z*.066*span,end],min(.022*S,w*.467))
    burst(end,aa,nodes[k],root+m,R(.78,1.01))
  if var:
   for k in (5,8):
    seed(1956+j*333+k)
    aa=a+R(-1.48,1.42)
    end=P[k]+vec(aa)*R(.223,.675)+Z*R(.331,.892)
    shoot([P[k],mix(P[k],end,.46)-D*.093,end],.024)
    burst(end,aa,nodes[k],j*500+k+179,.854)
 for m in range([5,10,9][var]):
  seed(m*87+46)
  a=m*2.399
  end=axis(1)+vec(a)*R(.217,1.358)*S+Z*R(.074,.515)*S
  shoot([axis(.933),mix(axis(.954),end,.63)+Z*.09*S,end],.032*S)
  burst(end,a,.91,9500+m,1)
 burst(axis(1),-.58,1,94123,1.)
grow()
print('buds',len(buds))
# Arc the petiole and fold each pair of pinnae down on either side.
def template():
 if not lod:
  u=np.r_[0.,.14,.368,.582,.809,1.]
  x=np.array([-1.,0.,1.])
 elif lod==1:
  u=np.array([0.,.313,.728,1.])
  x=np.array([-1.,0.,1.])
 else:
  u=np.array([0.,.59,1.]);x=np.array([-1.,1.])
 U,W=np.meshgrid(u,x,indexing='ij')
 return U.ravel(),W.ravel(),quilt(len(u),len(x))[:,::-1]
u,w,faces=template()
leafSize=len(u)
def frond(p,a,span,color,pitch,roll,bend):
 d=vec(a);b=vec(a+pi/2)
 up=Z*cos(pitch)-d*sin(pitch)
 along=d*cos(pitch)+Z*sin(pitch)
 normal=up*cos(roll)-b*sin(roll)
 cross=b*cos(roll)+up*sin(roll)
 across=w*(.268+.041*sin(7*a))
 mid=.076*np.sin(u*pi)-bend*u*u
 offset=abs(w)*(.041+.057*u)
 droop=mid-(.045+.019*cos(a*6))*w*w+.033*w*np.sin(3.7*u+3*a)
 V=p+span*(np.outer(u+offset,along)+np.outer(across+.067*sin(7*a)*u*u,cross)+np.outer(droop,normal))
 if lod==2:V[:2]=[p-b*span*.102,p+b*span*.102]
 normals=norm(normal+np.outer(2*bend*u-.237*np.cos(u*pi),along)+np.outer(.296*w-.072*u,cross)+.26*Z)
 tone=.704+.283*u+.108*abs(w)+.043*np.sin(21*u+4*a)
 uv=np.stack([.25+.238*w,.015+.97*u],1)
 emit('Leaves',V,faces,tone[:,None]*color,normals,uv)
def foliage():
 from scipy.spatial import cKDTree
 ends=np.stack([x[0] for x in buds])
 tree=cKDTree(ends)
 for p,a,t,key,size in buds:
  seed(69423+key)
  length=[.416,.843,.864][var]*size*R(.843,1.145)
  nearby=ends[tree.query_ball_point(p,length*1.73)]-p
  cover=np.clip(nearby[:,2]/length+.306,0,1)*np.exp(-np.sum(nearby**2,1)/length**2)
  shade=.72+.37*exp(-.63*cover.sum())
  palette=[[0x539434,0x79a52e,0x529334,0x408434],[0x387939,0x4a872a,0x287448,0x337937,0x528b32],[0x367530,0x4c882c,0x287244,0x3e7636]][var]
  col=rgb(pick(palette))*shade*R(.963,1.16)
  n=[R(5.9,8.5) if not var else R(5.2,7.9),5 if not var else 4,3][lod]
  for j in range(int(n)):
   k=j/(int(n)-1)
   ang=a+2.4*j+R(-.293,.293)
   pitch=-.191+.758*k**1.41+R(-.117,.126)-.089*t
   if lod==2:pitch=R(-.142,.393)
   color=mix(col,rgb(0xB3CF44),(.365 if not aged else .201)*k**3)*R(.884,1.107)
   L=length*quality(1.,1.134,1.276)*R(.898,1.146)*(1-.197*k**4)
   frond(p,ang,L,color,pitch,R(-.461,.461),R(.131,.28))
foliage()
# Woody, flattened pods with a raised seam and shallow swellings over the seeds.
podCount=0
def pod(p,a,L):
 global podCount
 podCount+=1
 d=vec(a);b=vec(a+pi/2)
 t=np.linspace(0,1,quality(14,7,4))
 D=unit(vec(a+.74)*R(.053,.264)-Z)
 B=unit(np.cross(D,b))
 A=np.cross(B,D)
 q=p+L*(np.outer(t,D)+np.outer(.064*np.sin(pi*t),B)+np.outer(.039*t*t,A))
 size=np.interp(t,[0,.096,.207,.84,.966,1],[.061,.387,.927,1,.653,.047])
 theta=np.linspace(0,tau,quality(6,5,3),endpoint=False)
 ring=B*np.cos(theta[:,None])*.057+A*np.sin(theta[:,None])*.016
 V=q[:,None,:]+L*size[:,None,None]*ring[None,:,:]*(1+.069*np.cos(49*t[:,None,None]))
 col=rgb(pick([0x624024,0x58321A,0x8C552C,0x655626,0x796032]))
 C=col*(.84+.243*np.cos(theta*2)[None,:,None]+.064*np.sin(t*41)[:,None,None])
 emit('Fruit',V,rings(len(t),len(theta)),C.reshape(-1,3))
 for j in (0,-1):
  n=len(theta)
  emit('Fruit',np.vstack([V[j],q[j]]),[[i,(i+1)%n,n] for i in range(n)],col,np.tile(D if j else -D,(n+1,1)))
if var and lod<2:
 for i,(p,a,t,key,size) in enumerate(buds):
  if i%(24 if aged else 14)!=2:continue
  seed(4193+i)
  pod(p,a,R(.756,1.04))
  if i%5<2:pod(p,a+2.447,R(.507,.897))
flowerCount=0
# Five unequal petals. The dorsal petal has a yellow-white blaze with red freckles.
def blossom(o,a,L,key):
 global flowerCount
 flowerCount+=1
 seed(key)
 up=unit(Z*R(.54,1.133)+vec(a)*R(.146,1.21))
 U=unit(np.cross(up,Z));V=np.cross(up,U)
 scarlet=rgb(pick([0xcf2416,0xe13716,0xad1c12,0xe34414,0xb21910,0xd71d0b]))
 gold=rgb(0xff8e18)
 if lod==2:
  # Lobed silhouette for distant clusters. Keep the red rim when the stamens disappear.
  w=np.arange(10)*tau/10+a
  radii=np.tile([.945,.463],5)
  rim=o+L*((np.outer(np.cos(w),U)+np.outer(np.sin(w),V))*radii[:,None]+up*.236)
  tone=np.vstack([np.tile(scarlet,(10,1)),rgb(0xed521b)])
  emit('Blossoms',np.vstack([rim,o]),[[10,i,(i+1)%10] for i in range(10)],tone,np.tile(up,(11,1)))
  return
 for k in range(5):
  t=k*tau/5+R(-.115,.114)+pi/2
  d=U*cos(t)+V*sin(t);b=V*cos(t)-U*sin(t)
  h=L*R(.843,1.123)
  # The banner rises above the four scarlet petals.
  d1=unit(d+up*(.725 if k==0 else R(-.118,.234)))
  N=np.cross(d1,b)
  if not lod:
   h1=np.array([.296,.594,.819,.956])
   w1=np.array([.107,.396,.473,.317])
   length=np.r_[0,np.repeat(h1,2),1.01,.671]
   signed=np.r_[0,np.repeat(w1,2)*np.tile([-1.,1.],4),0,0]
   length=length+.047*np.sin(7*a+signed*6+t)*abs(signed)
   face=[[0,1,2],[1,3,10],[1,10,2],[2,10,4],[10,3,5],[10,5,7],[10,7,9],[10,9,8],[10,8,6],[10,6,4]]
   fold=.239*np.sin(length*2.58)+.48*signed**2+.244*signed*sin(a*7+k)+.053*np.sin(length*11+k)*length
   points=o+h*(np.outer(length,d1)+np.outer(signed,b)+np.outer(fold,N))
   tone=mix(scarlet,gold,np.clip(1.-length*2.79,0,1)[:,None])
   if k==0:
    tone[1:3]=rgb(0xFF9A16);tone[3:7]=rgb(0xFFDB85);tone[10]=rgb(0xFFAC21)
   tone*=np.array([.95,.79,.83,.87,1.,1.08,.963,.972,.861,1.03,.905])[:,None]
   emit('Blossoms',points,face,tone,norm(N+np.outer(length*.633-.28,d1)-np.outer(signed*.947,b)))
   if k==0:
    for j in [1,3,5,6,4]:
     pos=mix(points[10],points[j],.343+.213*sin(42*j+a))+h*N*.013
     emit('Blossoms',[pos-.031*h*b,pos+.027*h*b,pos+d1*.065*h,pos-d1*.068*h],[[0,1,2],[1,0,3]],scarlet)
  else:
   rim=o+h*(d1*.724+N*.289)
   emit('Blossoms',[o,rim-b*h*.481,o+h*(d1+N*.21),rim+b*h*.481],[[0,1,2],[0,2,3]],[rgb(0xef4816),scarlet,scarlet,scarlet if k else rgb(0xffad4d)],np.tile(N,(4,1)))
 if not lod:
  for k in range(3):
   e=o+L*(up*(.439+.061*k)+U*(k-1)*.203-V*.233)
   emit('Blossoms',[o-U*L*.013,o+U*L*.013,e,e+.036*L*U,e+.037*L*up,e-.036*L*U],[[0,1,2],[2,3,4],[2,4,5]],rgb(0xffdc51),np.tile(up,(6,1)))
def flowerSpray(p,a,key):
 seed(428+key*77)
 base=p+vec(a)*R(.053,.173)+Z*R(.262,.415)
 if not lod:rod('Blossoms',[p,base],[.023,.01],rgb(0x865122),4)
 else:emit('Blossoms',[p,p+vec(a+.97)*.048,base],[[0,1,2]],rgb(0x91642d))
 count=quality(5,4,3)
 for i in range(count):
  seed(key*47+i)
  q=a+2.39996*i
  o=base+vec(q)*(.146+.068*i)+Z*(.216-.063*i+R(-.041,.041))
  if not lod:rod('Blossoms',[base,o],[.011,.006],rgb(0x9d471d),3)
  else:emit('Blossoms',[base,base+Z*.025,o],[[0,1,2]],rgb(0x915520))
  blossom(o,q,R(.166,.245)*quality(1.,1.211,1.496),key*37+i*541)
 if lod==0:
  for j in range(2):
   q=a+2.48+j*1.233
   o=base+vec(q)*.253-Z*.062
   rod('Blossoms',[base,o],[.01,.006],rgb(0x815726),3)
   d=unit(vec(q)+Z*.58)
   rod('Blossoms',[o,o+.058*d,o+.112*d],[.012,.041,.008],rgb(0xbb3411 if j else 0x9a631f),5)
if aged:
 for p,a,t,key,size in buds:
  seed(345+key)
  group=sin(p[0]*1.28+p[1]*.55)+.73*cos(p[1]*1.88+p[2]*.61)
  if group*.265+.655*t+R(0,1)>.934:flowerSpray(p,a,key)
print('flowers',flowerCount,'pods',podCount)
if lod<2:
 R0=r
 for j in range([14,19,22,32,24][var]):
  seed(2993+var+j*95)
  a=R(0,tau)
  origin=vec(a)*R0*R(1.625,3.734)-Z*.009
  for i in range(int(R(4,10)) if not lod else 3):
   u=vec(R(0,tau));v=np.cross(Z,u);h=R(.082,.226)*S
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
 piles=[vec(R(0,tau))*R(1.96*r,[.498,2.41,4.38][var]) for i in range(9)]
 for j in range(quality([17,54,169][var],[7,23,81][var],0)):
  o=piles[j%9]+vec(R(0,tau))*R(.06,.639)*S+Z*.002
  d=vec(R(0,tau))*R(.054,.149)*S
  b=np.cross(Z,d)*(.41 if aged else .21)
  col=rgb(pick([0xC63917,0xD94616,0xC32416,0xe96122,0x9d3c14] if aged else [0x946226,0xb99231,0x8e8937]))
  emit('Litter',[o,o+d*.54-b,o+d*.91-b*.723+Z*.008,o+d+Z*.014,o+d*.94+b*.71+Z*.011,o+d*.53+b,o+d*.58+Z*.003],[[6,i,(i+1)%6] for i in range(6)],col)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Phuong Vi V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
g['extras']={'clusters':len(buds),'leafVertices':leafSize,'flowers':flowerCount,'pods':podCount}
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
 n=512
 v,u=np.mgrid[:n,:n]/n
 rg=np.random.default_rng(28173+var)
 def noise(x,y,uv=u):
  return map_coordinates(rg.normal(size=(y,x)),[v*y,uv*x],order=3,mode='grid-wrap')
 drift=u+.012*noise(6,2)+.0046*noise(16,4)+.0018*noise(35,14)
 ridges=noise(58,4,drift)+.37*noise(96,12,drift)+.19*noise(101,23,drift)
 groove=np.clip((ridges-.73)*1.5,0,1)*np.clip(.66+.38*noise(9,7),.12,1)
 fine=noise(122,9,drift)
 pore=noise(151,36,drift)
 lichen=np.clip(noise(7,6)+.56*noise(28,25)+.22*pore-1.49,0,1)
 light=.916-.365*groove+.065*noise(27,3,drift)+.037*pore+.063*fine+.018*noise(256,201)
 light+=.119*(np.roll(groove,1,1)-np.roll(groove,-1,1))
 light=np.clip(light,.31,1.18)
 if var==0:light=.17+.83*light
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 # Bipinnate rachis, seven pairs of pinnae. Each pinna has paired oblong leaflets.
 # Evaluate a continuous silhouette from equations, atlas left half.
 x=abs((u-.25)/.238)
 y=(v-.015)/.97
 row=np.clip(np.floor((y-.088)/.13),0,6)
 q=(y-.088)/.13-row-.5
 span=np.array([.69,.87,.974,1.,.96,.81,.566])[row.astype(int)]
 X=x/span
 # Unequal lengths and spacing prevent a rigid comb silhouette.
 q=q-.071*np.sin(4.3*X+row*5.8)*X-.046*np.sign(u-.25)*np.sin(2.7*row)*X
 stripe=X*(8.7+.71*np.sin(row*4.87))+.058*np.sin(X*20+row*7)
 serial=np.floor(stripe)
 delta=stripe-serial-.49
 taper=.88+.19*np.sin(X*pi)-.366*X**4+.053*np.sin(10*row+serial*7.43+np.sign(q))
 width=.436*np.maximum(.19,1.-.268*X)
 # Smooth, oblong leaflets lean outwards from the rachilla.
 blade=(abs(delta-abs(q)*.57+.103)/width)**2.68+abs((abs(q)/np.maximum(.19,taper)-.175)/.23)**2.86
 alpha=np.maximum(np.clip((1.15-blade)*4,0,1),np.clip((.062-abs(q))*62,0,1))
 alpha*=np.clip((1.-X)*62,0,1)*((y>.089)&(y<.994))
 alpha=np.maximum(alpha,np.clip((.031-.017*y-x)*106,0,1)*((y>=0)&(y<.947)))
 light=.85+.099*np.cos(delta*4.)+.066*np.sin(12*row+serial*4.9)+.065*X+.045*np.sign(q)
 light=np.where((x<.026)|(abs(q)<.044),.998,light)
 img=np.where((u<.5)[:,:,None],light[:,:,None]*[.996,1.,.934],img)
 if lod:img=np.where((u>=.5)[:,:,None],.92,img)
 img=np.concatenate([img,np.where(u<.5,alpha,1.)[:,:,None]],axis=2)
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if len(buds):
 packed=atlas()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo va la kep')]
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
