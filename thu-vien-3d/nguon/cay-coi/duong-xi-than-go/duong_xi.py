"""Tree fern / Cyatheaceae. Metres, z up. python3 duong_xi.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(3) or lod not in range(3):raise SystemExit('python duong_xi.py [0..2] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['duong-xi-non','duong-xi-truong-thanh','duong-xi-rung-gia']
stem=ids[var];dry=var<2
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
def Q(*a):return a[lod]
def mix(a,b,t):return (1-t)*a+t*b
def strip(rows,n,closed=False):
 i=np.arange(rows-1)[:,None]*n+np.arange(n if closed else n-1)
 j=(i//n)*n+(i+1)%n
 return np.stack((i,j,i+n,j,j+n,i+n),2).reshape(-1,3)
def mesh(name,V,F,C,N=None,T=None):
 V=np.asarray(V).reshape(-1,3);F=np.asarray(F).reshape(-1,3)
 if N is None:
  N=np.zeros_like(V)
  a,b,c=V[F].transpose(1,0,2)
  for i in range(3):np.add.at(N,F[:,i],np.cross(b-a,c-a))
  N=norm(N)
 if T is not None:uvs[name].append(np.array(T).reshape(-1,2))
 groups[name].append((V,F,np.broadcast_to(C,V.shape),np.asarray(N).reshape(-1,3)))
def tube(name,P,W,n,col,flat=1.,rough=0.,cap=False):
 P=np.array(P);W=np.broadcast_to(W,(len(P),))
 T=norm(np.gradient(P,axis=0));U=[]
 a=X if abs(T[0,0])<.88 else Y
 for e in T:
  a=unit(a-e*e.dot(a));U.append(a)
 U=np.array(U);B=np.cross(T,U)
 phi=np.arange(n)*tau/n
 N=U[:,None,:]*np.cos(phi)[None,:,None]+B[:,None,:]*np.sin(phi)[None,:,None]*flat
 u=np.arange(len(P))[:,None]/len(P)
 grain=np.cos(phi*5+u*4)*.59+np.sin(phi*9-u*6)*.41
 V=P[:,None,:]+N*(W[:,None]*(1+grain*rough))[:,:,None]
 C=np.broadcast_to(col,(len(P),3))[:,None,:]*(.974+grain*.074)[:,:,None]
 F=strip(len(P),n,True)
 if cap:
  F=np.vstack((F,(len(P)-1)*n+np.array([[0,i,i+1] for i in range(1,n-1)])))
 mesh(name,V,F,C.reshape(-1,3),norm(N))
def interp(P,t):
 a=np.clip(t,0,1)*(len(P)-1)
 i=np.minimum(np.asarray(a).astype(int),len(P)-2)
 return P[i]+(P[i+1]-P[i])*np.expand_dims(a-i,-1)
height=[.32,2.27,4.17][var]
radius=[.113,.173,.228][var]
size=[1.33,2.87,3.09][var]
total=[13,19,22][var]
curls=[3,2,2][var]
turn=2.39996323
def centre(f):
 return pt([.023*f,.089*f+.045*sin(6*f),-.85*f+.244*sin(tau*f)][var],
           [.03*f,.065*sin(4*f),.26*sin(3*f)-.092*f][var],height*f)
def width(f):
 return radius*(.862+.71*exp(-max(0,f)*height/radius*2.62)+.228*exp(-((f-.929)/.125)**2)+.031*sin(16*f))
# The root mantle runs into the trunk. Its strands share the basal flare.
seed(6232+var)
rows=Q(46,23,10) if var else Q(20,11,5)
sides=Q(32,16,9)
ring=[];tones=[];uv=[]
for f in np.linspace(-.046/height,1.012,rows):
 for a in np.linspace(0,tau,sides+1):
  flute=.058*sin(a*9+f*3)+.029*cos(a*13-3*f)+.023*sin(31*f-7*a)
  moss=max(0,cos(a*3+f*10)+sin(a*8-f*2)-.44)*.36
  shade=.64+.29*sin(pi*f)+.11*cos(6*a+f)+flute*1.6
  ring.append(centre(f)+vec(a)*width(f)*(1+flute))
  tones.append(mix(rgb(0x79543a),rgb(0x617835),moss)*shade)
  uv.append([.52+.464*a/tau,f*height*1.56])
mesh('Trunk',ring,strip(rows,sides+1),tones,T=uv)
# Interlocking teardrop-shaped remnants of old frond bases in a spiral.
for j in range(Q([17,87,129][var],[10,47,68][var],[0,0,0][var])):
 seed(417+j*541+var)
 f=1.005-j*.94/Q([17,87,129][var],[10,47,68][var],1)
 a=j*turn-.43+R(-.078,.078)
 d=vec(a);b=vec(a+pi/2);w=width(f)
 z=radius*R(.89,1.29)*(.56 if not var else 1)
 out=.096+.191*f**5
 clr=mix(rgb(0x55412e),rgb(0xb17b45),R(.02,.76))
 if var==2 and f<.74 and sin(5*f+a*3)>.28:clr=mix(clr,rgb(0x587331),.58)
 V=[];C=[]
 for h,s,c,m in [(-.74,.08,-.12,.46),(-.22,.346,.03,.67),(.226,.42,out,1.01),(.419,.27,out+.013,1.36),(.481,.183,-.193,.63)]:
  for k in [-1,0,1]:
   t=f+h*z/height
   V.append(centre(t)+d*width(t)*(1+c-abs(k)*.153)+b*w*s*k)
   C.append(clr*m*(1-.193*abs(k)))
 mesh('Scars',V,strip(5,3),C)
# A dense taper of aerial fibres, thick primary roots and branching tips.
for j in range(Q(65,28,9)):
 seed(555+var*19+j*731)
 a=j*turn+.31;d=vec(a);b=vec(a+pi/2)
 h=R(.89,3.58)*radius*(.53 if not var else 1)
 span=R(1.35,3.17)*radius*(.71 if not var else 1)
 thick=radius*R(.035,.134)*(1.48 if lod else 1)
 wavy=R(-.67,.67);P=[];sink=R(.033,.067)
 for t in np.linspace(0,1,Q(12,8,5)):
  z=h*(1-t)**3.73+.008*sin(11*t+a)*t-sink*t**6
  f=z/height
  x=width(f)*(.78+.26*min(1,t*5))+span*t**2.4
  P.append(centre(f)+d*x+b*radius*(wavy*t*2.42+.084*sin(11*t+a)))
 color=mix(rgb(0x51351f),rgb(0x8e7141),R(.08,.75))
 tube('Roots',P,np.linspace(thick,.002,len(P)),Q(5,4,3),color,rough=.16)
 if lod==0 and j%3==0:
  t=P[7]
  tube('Roots',[t,t+d*radius*.32+b*.067,t+d*radius*.83+b*.089-Z*.015,t+d*radius*1.13+b*.074-Z*.051],thick*np.array([.55,.404,.26,.071]),4,color)
top=centre(1)
seed(581+var)
tube('Crown',[centre(.86),centre(.953),top+Z*radius*.512,top+Z*radius*.84],radius*np.array([.921,1.056,.779,.39]),Q(17,9,6),rgb(0x805838),rough=.125,cap=True)
if lod<2:
 for j in range(Q(86,34,0)):
  a=turn*j;d=vec(a);b=vec(a+pi/2)
  p=centre(1-radius*R(.13,.86)/height)+d*radius*.79
  L=radius*R(.46,1.22);tip=p+d*L*.41+Z*L
  col=mix(rgb(0x80502e),rgb(0xce893e),R(.02,.9))
  mesh('Crown',[p-b*radius*.12,p+b*radius*.12,p+d*L*.359+Z*L*.46,tip],[[0,1,2],[0,2,3],[1,3,2]],[col*.49,col*.72,col,col*1.29])
# Circinate vernation. Match the spiral tangent to the rising stalk.
for j in range(curls):
 seed(711+j*47+var)
 a=[-.586,2.82,-2.13][j]+var*.095
 d=vec(a);b=vec(a+pi/2)
 L=size*([.697,.49,.356][j] if not var else [.616,.478][j])
 rr=size*([.069,.058,.045][j] if not var else [.049,.043][j])
 p=top+d*radius*.214-Z*radius*.361
 q=p+Z*L+d*size*[.148,.124,.113][j]+b*size*.029
 P=[mix(p,q,t)+d*(size*.029*sin(pi*t*1.92))+b*(.021*size*sin(pi*t)) for t in np.linspace(0,1,Q(15,9,5))]
 A=np.linspace(0,pi*2.39,Q(49,26,11))
 coil=[q+d*rr*(1-cos(t)*(1-.109*t))+Z*rr*sin(t)*(1-.109*t) for t in A]
 C=mix(rgb(0x65812c),rgb(0xc4cd49),np.linspace(0,1,len(P)+len(A)-1)[:,None])
 tube('Croziers',P[:-1]+coil,rr*np.r_[np.linspace(.26,.125,len(P)-1),np.linspace(.125,.154,len(coil))],Q(9,6,4),C,rough=.041,cap=True)
 if lod==0:
  # Soft russet scales on the curved outside and folded green pinnae within.
  for k in range(0,len(coil)-2,3):
   m=coil[k];t=A[k]
   v=cos(t)*d-Z*sin(t);u=sin(t)*d+Z*cos(t)
   for sign in [-1,1]:
    axis=unit(v*.76+b*sign)
    mid=m+rr*(axis*.178+u*.058)
    tip=m+rr*(axis*.201+u*.173)
    spread=unit(np.cross(axis,u))*rr*.081
    mesh('Croziers',[m,mid+spread,mid-spread,tip],[[0,1,2],[1,3,2]],rgb(0x8fb543)*R(.82,1.08))
  for k in range(114):
   i=int(R(0,len(coil)-2));t=A[i]
   m=mix(coil[i],coil[i+1],R(0,1))
   axis=unit(-d*cos(t)+Z*sin(t)+b*R(-1.9,1.9));u=sin(t)*d+Z*cos(t)
   mesh('Croziers',[m+axis*rr*.096,m+axis*rr*.11+u*.024*rr,m+rr*(axis*R(.16,.196)+u*.062)],[[0,1,2]],rgb(0xd99743))
 if lod<2:
  for k in range(1,len(coil)-2):
   t=A[k]
   if t>5.67:break
   m=coil[k];v=unit(-cos(t)*d+Z*sin(t));u=unit(sin(t)*d+Z*cos(t))
   for side in [-1,1]:
    c=m+b*rr*.124*side
    tip=c+rr*(v*(.096+.029*sin(k*.92))+u*.145+b*.081*side)
    mesh('Croziers',[m,c-u*rr*.103,c+u*rr*.103,c+v*rr*.087,tip],[[0,1,2],[1,3,2],[1,4,3],[2,3,4]],rgb(0xbe963f)*R(.71,1.06))
  for k in range(3,len(P)-2):
   t=P[k];v=vec(k*turn)
   mesh('Croziers',[t,t+v*rr*.24+b*.029*rr,t+v*rr*.248+Z*.176*rr,t+Z*rr*.35],[[0,1,2],[0,2,3]],rgb(0xc78e44))
# The mature fronds have a continuous rachis, two ranks of pinnae, and
# individual pinnules. Attach each rank to the sampled centreline of its parent.
def ribbon(name,P,B,w,c):
 mesh(name,np.stack([P-B*w,P+B*w],1),strip(len(P),2),c)
nodes=[];count_blades=0
def envelope(t):
 return (.246+.811*sin(pi*t)**.64)*(1-.513*t**2.3)*(1-.81*t**9)
for j in range(total):
 seed(3117+var*919+j*721)
 age=(j+.41)/total
 a=j*turn+R(-.106,.116)+[.487,1.252,.642][var]
 d=vec(a);b=vec(a+pi/2)
 worn=age>.866 and var==2
 slant=1.47-.881*age+R(-.093,.091)
 bend=.962+age*1.177+R(-.142,.129)
 if var==0:bend-=.27
 if worn:bend+=.71
 sizeF=size*R(.892,1.081)*(.726+.324*sin(age*2.391))
 if var==0 and age>.78:bend-=.29
 w=sizeF*R(.136,.168)
 base=centre(1-radius*(.09+.85*age)/height)+d*radius*(.18+.43*age)
 # Integrate tangent along arc length instead of fitting a parabola.
 t=np.linspace(0,1,129);m=(t[1:]+t[:-1])*.5
 angle=slant-bend*(m**1.16)+.06*np.sin(8*m+a)
 lean=R(-.083,.083);roll=R(-.263,.263)
 V=d*np.cos(angle[:,None])+Z*np.sin(angle[:,None])
 path=np.vstack([base,base+np.cumsum(V*sizeF/128,axis=0)])+b*lean*sizeF*(t**2)[:,None]
 if path[-1,2]<.073:path[:,2]+=(.073-path[-1,2])*(t**2)
 pairs=R(15.8,19.7)
 tint=mix(rgb([0x8fbb38,0x72a737,0x66932d][var]),rgb([0x236d2d,0x165e32,0x1b4c2c][var]),min(1,age*1.38))
 tint=mix(tint,rgb(0xc9cd45),.349*max(0,1-age*6))
 if age>.814:tint=mix(tint,rgb(0xb08a38),.24+.22*sin(a))
 if worn:tint=mix(tint,rgb(0x96632c),.78)
 tint*=R(.86,1.139)
 stalk=mix(rgb(0x69832b),rgb(0x974e22),age**2)
 stalkTop=mix(tint,rgb(0xc0c949),.393)
 sections=Q(33,19,10)
 s=np.linspace(0,1,sections)
 P=interp(path,s)
 W=sizeF*(.0109*(1-s)**1.579+.00064+.009*np.exp(-s*15))
 tones=mix(stalk,stalkTop,s[:,None]**.71)
 if lod<2:
  tube('Rachis',P,W,Q(7,4,3),tones,rough=(0 if lod==1 else .03))
 else:
  tube('Rachis',P[:4],W[:4]*1.21,3,stalk)
 tangent=norm(np.gradient(P,axis=0))
 cross=norm(np.cross(tangent,b))
 B=norm(b+cross*(roll+.187*np.sin(s*6.4+j))[:,None])
 U=norm(np.cross(tangent,B))
 if lod==2:
  V=[];N=[];C=[];uv=[]
  for f in np.linspace(0,1,10):
   u=.159+.841*f
   v=interp(P,u);e=unit(interp(B,u));up=unit(interp(U,u))
   for side in [-1,0,1]:
    V.append(v+w*(e*side-up*.159*abs(side)))
    N.append(unit(up+e*side*.38+.268*Z))
    C.append(tint*(.849+.26*f+.13*(1-abs(side))))
    uv.append([.25+.237*side,.012+.976*f])
  mesh('Leaves',V,strip(10,3),C,N,uv)
  nodes.append((j,0))
  continue
 for k in range(round(pairs)*2):
  seed(481+var*87001+j*131+k*7)
  side=(-1)**k
  t0=(k+.473+R(-.18,.18))/(round(pairs)*2)
  if worn and R(0,1)<.36:continue
  u=.186+.81*t0
  v=interp(P,u)
  along=unit(interp(tangent,u));lat=side*unit(interp(B,u));up=unit(interp(U,u))
  length=w*envelope(t0)*R(.887,1.102)
  spread=sizeF*.0349*envelope(t0)**.59*R(.851,1.15)
  if worn:length*=R(.517,1.026)
  e=unit(lat+along*(.265+t0**2*.974+R(-.051,.091))+up*R(-.174,.235))
  across=unit(np.cross(up,e));normal=unit(np.cross(e,across))
  if worn and k%5==1:normal=unit(normal+across*.45)
  n=Q(5,5,3)
  ts=np.linspace(0,1,n)[:,None]
  pin=v+length*(e*ts+normal*(.073*np.sin(ts*pi)-R(.067,.221)*ts**2)+across*R(-.096,.085)*ts**2)
  vanes=norm(np.cross(normal,np.gradient(pin,axis=0)))
  pinC=tint*R(.883,1.119)
  nodes.append((j,k))
  if lod==1:
   V=[];N=[];C=[];uv=[]
   for f,q,ea in zip(ts.ravel(),pin,vanes):
    for sn in [-1,0,1]:
     V.append(q+spread*(ea*sn-normal*.18*abs(sn)))
     N.append(unit(normal+.21*Z+.353*sn*ea))
     C.append(pinC*(.856+.248*f+.106*(1-abs(sn))))
     uv.append([.25+.237*sn,.012+.976*f])
   mesh('Leaves',V,strip(n,3),C,N,uv)
   continue
  ribbon('Veins',pin,vanes,np.linspace(.00148,.00034,n)[:,None]*sizeF,mix(pinC,rgb(0xdac871),.24))
  num=max(6,round(21*(length/w)**.627))
  order=np.arange(num)
  f=(order+.183)/num
  sign=(1-2*(order%2))[:,None]
  o=interp(pin,f)
  T=norm(interp(np.gradient(pin,axis=0),f));L=norm(interp(vanes,f))
  A=norm(sign*L+T*(.389+.227*f[:,None]+1.426*f[:,None]**5)+normal*(.073*np.sin(order*3.58+j))[:,None])
  B2=norm(np.cross(normal,A));N2=norm(np.cross(A,B2))
  length2=spread*(.626+.465*np.sin(pi*f)**.63-.17*f)[:,None]
  length2[-1]*=1.04
  wide=length/num*(1.267-.288*f)[:,None]
  mid=o+length2*(.47*A+.078*N2)
  end=o+length2*(A+N2*(.006+.1*np.sin(1.38*order+j))[:,None]+B2*(.061*np.sin(order*2.847))[:,None])
  tip=mix(mid,end,.893)
  V=np.stack([o-B2*wide*.54,o+B2*wide*.54,mid-B2*wide,mid+N2*wide*.149,mid+B2*wide,tip-B2*wide*.476,tip+B2*wide*.476,end],1)
  F=np.array([[0,1,3],[1,4,3],[0,3,2],[2,3,5],[3,6,5],[3,4,6],[5,6,7]])+8*order[:,None,None]
  C=pinC*(.945+.087*f[:,None]+.076*np.sin(order[:,None]*4.7+j))
  C=C[:,None,:]*np.array([.826,.84,.972,1.09,1.026,1.05,1.143,1.151])[None,:,None]
  N=norm(N2[:,None,:]+Z*.224+B2[:,None,:]*np.array([-.13,.13,-.267,0,.268,-.129,.13,0])[None,:,None])
  uv=np.array([[-.54,0],[.54,0],[-1,.47],[0,.47],[1,.47],[-.476,.944],[.476,.944],[0,1.]])
  mesh('Leaves',V,F,C.reshape(-1,3),N,np.tile(uv*[.237,.976]+[.25,.012],(num,1)))
  count_blades+=num
# A skirt of broken basal stipes beneath the crown, hanging lower on old plants.
if var:
 for j in range(Q(17,11,6)):
  seed(178+j*283+var)
  a=j*turn+.33;d=vec(a);b=vec(a+pi/2)
  length=radius*R(1.21,3.52)
  if var==2 and j%3==1:length*=1.966
  p=centre(1-radius*R(1.18,2.49)/height)+d*radius*.685
  short=j%2==1 and length<.654
  if short:length*=.47
  phase=R(-.37,.37)
  knots=np.linspace(0,1,Q(11,7,4))
  P=np.array([p+d*(radius*1.068*(1-exp(-6*t))+length*.113*t)+b*(phase*length*t*t+.019*sin(t*9))+Z*(radius*2.18*t*exp(-4*t)-length*(.138*t+.72*t**1.44)) for t in knots])
  tube('Skirt',P,np.linspace(.038,.006,len(P)),Q(6,4,3),rgb(0x84532e)*R(.729,1.197),rough=.136,cap=True)
  if not short and lod<2:
   for k in range(1,Q(21,10,0)):
    t=.283+.697*k/Q(21,10,1)
    if R(0,1)<.21:continue
    start=interp(P,t)
    L=R(.142,.367)*min(.81,length)
    B=b*(-1)**k
    v=unit(B*R(.44,1.22)-Z+d*R(-.381,.38))
    mid=start+v*L*.61+d*.019
    tip=start+L*v-Z*L*.47
    w=unit(np.cross(d,v))*L*R(.079,.187)
    col=rgb(pick([0x8a5423,0x9e6e39,0xae843c,0x724c27,0x916532]))*R(.73,1.17)
    mesh('Skirt',[start,mid-w,mid+w,tip,mid+w*.87+(tip-mid)*.66],[[0,1,2],[2,1,4],[1,3,4]],[col*.57,col*.9,col*1.13,col*.96,col*.84])
  if lod==0:
   for i in range(4):
    z=P[-1]+b*R(-.005,.005)
    tube('Skirt',[z,z+unit(P[-1]-P[-2])*R(.021,.093)+b*R(-.022,.024)],[.002,.00047],3,rgb(0xb68041))
# Rosettes on the root mantle, tiny ferns and moss on the older trunk.
if lod<2:
 for j in range(Q([9,19,38][var],[4,8,14][var],0)):
  seed(1439+j*187)
  a=j*turn;d=vec(a)
  if var==2 and j%2==0:
   f=R(.18,.769);p=centre(f)+d*width(f)*.904
  else:p=d*radius*R(1.24,3.16)-Z*.009
  for i in range(Q(7,5,0)):
   side=vec(a+i*turn);b=np.cross(Z,side)
   l=radius*R(.446,1.316)
   end=p+l*(side*.58+Z*R(.39,.889))
   m=mix(p,end,.417)+Z*l*.195
   w=b*l*R(.056,.171)
   c=mix(rgb(0x357034),rgb(0xa6b53a),R(.02,.874))
   mesh('Ground',[p,m-w,m+Z*.016,m+w,end],[[0,1,2],[0,2,3],[1,4,2],[2,4,3]],[c*.362,c*.88,c*1.07,c*.84,c*1.19])
g=dict(asset=dict(version='2.0',generator='Lac Viet / Duong xi V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
g['extras']=dict(lod=lod,fronds=total,pinnae=len(nodes),pinnules=count_blades,fiddleheads=curls,heightToCrown=height)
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
 import zlib
 n=Q(768,512,512)
 y,x=np.mgrid[:n,:n]/n
 v=(y-.012)/.976;u=(x-.25)/.237
 r=np.random.default_rng(97)
 def noise(a,b):
  return map_coordinates(r.normal(size=(b,a)),[y*b,x*a],order=3,mode='grid-wrap')
 ridges=noise(118,6)+.43*noise(186,24)
 bark=.781+.084*noise(29,4)+.092*ridges+.039*noise(171,175)
 bark+=.106*(np.roll(ridges,1,1)-np.roll(ridges,-1,1))
 if lod==0:
  # Short asymmetrical lobes and vein pairs on each individual pinnule.
  t=np.clip(v,0,1)
  edge=(.371+.516*np.sin(t*pi)**.732)*(1-.71*t**10)
  ax=abs(u)
  phase=8.3*t-.614*ax+.14*np.sign(u)
  edge*=1.-.159*(.5+.5*np.cos(tau*phase))**2
  mask=(ax<edge)&(v>-.003)&(v<1.003)
  light=.846+.073*t+.034*np.tanh(18*u)+.028*noise(147,143)
  light+=.174*np.exp(-(u/.071)**2)+.099*np.exp(-(np.sin(pi*phase)/.226)**2)
  light+=.079*np.exp(-((ax-edge)/.057)**2)
  light-=.137*np.exp(-((ax-.331)/.076)**2)*np.exp(-(np.cos(pi*phase)/.57)**2)
 else:
  # Silhouette derived from the same alternate branching pattern as the near mesh.
  mask=(abs(u)<.041)&(v>=0)&(v<=1)
  light=np.where(mask,1.,.864)
  count=Q(0,19,34)
  for j in range(count):
   t=(j+.37)/count
   sl=np.s_[max(0,int((t-.06)*n)):min(n,int((t+.254)*n)),:n//2]
   length=(.652+.345*sin(t*pi)**.78-.181*t) if lod==1 else envelope(t)*.965
   u0=u[sl]*(-1)**j
   f=u0/length
   k=(v[sl]-t-(.047+.053*t**3)*f+.011*np.sin(pi*f))*count
   a=np.clip(f,0,1)
   breadth=(.534+.591*np.sin(pi*a)**.67)*(1-.6*a**8)
   shade=.837+.088*a+.057*np.tanh(k*9)+.097*np.exp(-(k/.096)**2)
   if lod==1:
    breadth*=.938-.206*(.5+.5*np.cos(tau*(f*7-.56*abs(k))))**2
   if lod==2:
    ripple=.5+.5*np.cos(tau*(a*8.5-.375*abs(k)+.241*np.sign(k)))
    breadth*=.98-.31*ripple**3
    shade+=.061*ripple
   mk=(abs(k)<breadth)&(f>=-.02)&(f<=1)&(v[sl]<.994)&(v[sl]>0)
   mask[sl]|=mk
   light[sl][mk]=shade[mk]
 value=np.clip(np.where(x<.5,light,bark),.209,1.)
 img=np.round(255*np.stack([value,value,value*.979,np.where(x<.5,mask,1)],2)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if nodes:
 packed=atlas()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Duong xi / pinnae and fibre')]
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
 if name=='Leaves':g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.34)
 if name=='Leaves':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.397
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
