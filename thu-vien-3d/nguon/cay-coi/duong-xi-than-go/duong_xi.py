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
# One sealed mantle from the buried flare to the apical dome. Its surface
# carries the root buttresses and recessed petiole scars, even without fibres.
top=centre(1)
seed(890+var)
butts=[]
for i in range([5,8,10][var]):
 a=turn*i+R(-.19,.19)
 butts.append((a,R(.149,.302),R(.48,1.46)*[.677,.91,1.0][var],R(.86,2.09),R(-.31,.31)))
sides=Q(64,23,9)
h=height/radius
grid=np.r_[np.linspace(-.19,.91,Q(24,8,4),endpoint=False),
           np.linspace(.91,h-.73,Q([25,86,118][var],[8,20,26][var],[3,7,7][var]),endpoint=False),
           np.linspace(h-.73,h+.54,Q(17,7,3))]
a=np.arange(sides)[None,:]*tau/sides
z=grid[:,None]
f=z/h
dist=np.maximum(0,z)
flute=np.sin(8*a+.67*z+np.cos(4*a))*.044+.024*np.cos(13*a+.45*z)+.014*np.cos(21*a-1.9*z)
R0=.843+.045*np.sin(11*f)+.06*np.sin(6*f+2*a)+flute
R0+=.42*np.exp(-dist*1.48)+.156*np.exp(-((z-h+.28)/.93)**2)
R0+=.063*np.exp(-dist*.64)*np.sin(14*a+1.7*z+.59*np.sin(7*a-4*z))
R0+=.053*np.exp(-((z-h)/.7)**2)*np.sin(9*a+3.2*z)
R0-=.695*(np.maximum(0,z-h+.02)/.56)**1.86
for angle,s,l,up,curve in butts:
 phase=a-angle-curve*np.sin(1.1*dist)
 ridge=np.exp(-(1-np.cos(phase))/(s*s))
 R0+=l*ridge*(.57*np.exp(-dist*7.76)+.43*np.exp(-dist*2.36/up))
# Depress the fibre bed locally. A raised lower rim surrounds each crescent.
scar=np.zeros_like(R0);lip=scar.copy()
for j in range([8,55,76][var]):
 seed(6177+var+j*19)
 centreZ=h-.18-j*(h-.89)/[8,55,76][var]
 u=2*np.sin(.5*(a-j*turn-.37+R(-.14,.14)))/R(.235,.411)
 v=(z-centreZ)/R(.278,.483)
 rr=np.sqrt((u*(1-.17*np.tanh(v)))**2+(v+.31*u**2)**2)
 weight=np.clip(dist*.8+.09,0,1)
 scar=np.maximum(scar,weight*np.exp(-rr**4*2.4))
 lip=np.maximum(lip,weight*np.exp(-((rr-.9)/.192)**2)*np.clip(.84-.36*v,.18,1))
R0+=.072*lip-.117*scar
def shell(t,theta):
 row=np.clip(np.searchsorted(grid,t)-1,0,len(grid)-2)
 y=np.clip((t-grid[row])/(grid[row+1]-grid[row]),0,1)
 x=(theta/tau%1)*sides
 j=int(x)%sides;k=(j+1)%sides
 return mix(mix(R0[row,j],R0[row,k],x%1),mix(R0[row+1,j],R0[row+1,k],x%1),y)
def surface(t,theta,offset=0.):
 return centre(t/h)+vec(theta)*radius*(shell(t,theta)+offset)
D=np.stack([np.cos(a),np.sin(a),np.zeros_like(a)],2)
V=np.array([centre(t/h) for t in grid])[:,None,:]+D*radius*R0[:,:,None]
fiber=a+.024*np.sin(2.3*z+6*a)+.049*np.cos(4*a+.85*z)
velvet=np.clip(.18+.24*np.sin(3*a+1.7*z)+.26*np.sin(6*a+.8*z)+.322*np.exp(-.83*dist)+.127*np.cos(fiber*18+3*z),0,1)
velvet*=np.clip((h-z)/1.37,0,1)
wood=rgb([0x826042,0x78553b,0x674935][var])
C=mix(wood,rgb(0x546329),velvet[:,:,None]*[.52,.77,.91][var])
C=mix(C,rgb(0x432c1c),scar[:,:,None]*.71)
C=mix(C,rgb(0xb28657),lip[:,:,None]*.52)
C*=np.clip(.711+.292*np.tanh(3*dist)+flute*1.45+.116*np.sin(fiber*28)+.092*np.cos(15*fiber+z),.33,1.23)[:,:,None]
uv=np.stack([.75+.23*np.sin(fiber*1.01),np.broadcast_to(z*.29+.03*np.sin(9*a+z),fiber.shape)],-1)
F=strip(len(grid),sides,True)
low=len(grid)*sides
ends=np.arange(sides);nextE=(ends+1)%sides
caps=np.vstack([np.stack([nextE,ends,np.full(sides,low)],1),np.stack([low-sides+ends,low-sides+nextE,np.full(sides,low+1)],1)])
mesh('Trunk',np.vstack([V.reshape(-1,3),centre(grid[0]/h),centre(grid[-1]/h)]),np.vstack([F,caps]),np.vstack([C.reshape(-1,3),wood*.51,wood*.74]),T=np.vstack([uv.reshape(-1,2),[.74,0],[.74,1]]))
# Smaller strands nest against the sampled surface and progressively disappear
# into the soil. The woody primary flares above are continuous with the stem.
rootCount=Q([24,42,55][var],[10,20,24][var],[4,5,6][var])
for j in range(rootCount):
 seed(317+j*991+var*49)
 a0,s,l,up,curve=butts[j%len(butts)]
 a0+=R(-.22,.22)
 span=R(.43,1.6)*(.74 if not var else 1)
 height0=R(.68,1.77)*up*(.5 if not var else 1)
 depth=R(.126,.279)
 thick=R(.038,.073)*radius*(1.18 if lod else 1)
 drift=R(-.422,.422)
 A=np.linspace(0,1,Q(14,8,3))
 P=[]
 for u in A:
  t=height0*(1-u)**2.414-depth*u**5
  theta=a0+curve*sin(1.1*t)+drift*u**2+.046*sin(9*u+j)
  q=surface(max(t,0),theta,(-.157*exp(-7.7*u)-.028+.018*sin(12*u+a0)+span*u**4))
  P.append(q+Z*min(0,t)*radius)
 colors=mix(wood*.764,rgb(0x64472c),A[:,None])*(.81+.167*np.sin(A*pi))[:,None]
 tube('Roots',P,thick*(.995-.951*A**1.55),Q(5,4,3),colors,rough=.087)
 if not lod and j%3==0:
  q=P[10];d=vec(a0+drift+R(-.83,.83))
  tube('Roots',[q,q+d*.22*radius,q+d*.39*radius+vec(a0+1)*.093*radius-Z*.019,q+d*.61*radius-Z*.049],[thick*k for k in (.57,.46,.24,.06)],4,wood*.89)
# Broken strands of the old basal fibres, with both ends inside the mantle.
if lod<2:
 for j in range(Q([112,217,326][var],[12,39,54][var],0)):
  seed(j*143+var+34);a0=turn*j
  t0=R(.03,h-.32) if j%3 else R(.018,.69)
  extent=min(h-.18-t0,R(.5,2.23))
  drift=R(-.286,.286)
  A=np.linspace(0,1,Q(8,4,3))
  P=[surface(t0+extent*t,a0+drift*t+.058*sin(5*t+j),.007-.101*(2*t-1)**6) for t in A]
  col=mix(wood,rgb(0x946538),R(-.41,.37))
  tube('Scars',P,radius*R(.008,.022)*(.47+.56*np.sin(A*pi)),3,col)
# Tight, asymmetric croziers with soft scales and pinnae unfolding in pairs.
for j in range(curls):
 seed(711+j*47+var)
 a=[-.586,2.82,-2.13][j]+var*.095
 d=vec(a);b=vec(a+pi/2)
 L=size*[[.688,.451,.322],[.60,.505],[.61,.433]][var][j]
 rr=size*[[.066,.052,.041],[.056,.042],[.049,.041]][var][j]
 p=top+d*radius*.154-Z*radius*.23
 q=p+Z*L+d*size*[.148,.124,.113][j]+b*size*.029
 roll=.214+.203*j-.122*var
 steps=Q(16,9,5)
 stalk=[mix(p,q,t)+d*(size*.022*sin(pi*t*1.898))+b*(.038*size*sin(pi*t)) for t in np.linspace(0,1,steps)]
 end=pi*([2.36,2.59,2.92][j]+.146*var)
 A=np.linspace(0,end,Q(53,27,11))
 coil=[q+d*rr*(1-cos(t)*(1-.801*t/end))+Z*rr*(sin(t)*(1-.831*t/end)*(1.07-.14*var)+roll*(1-cos(t))*.46)+b*rr*.17*sin(.66*t) for t in A]
 C=mix(rgb(0x557128),rgb([0xbaca45,0xaec849,0xb0993a][var]),np.linspace(0,1,steps+len(A)-1)[:,None])
 tube('Croziers',stalk[:-1]+coil,rr*np.r_[np.linspace(.267,.139,steps-1),np.linspace(.139,.118,len(A))],Q(9,6,4),C,cap=True)
 if lod<2:
  for i in range(Q(32,14,0)):
   t=(i+.16)/Q(32,14,1)
   u=1.22*t-.34
   m=interp(np.array(coil),u) if u>=0 else interp(np.array(stalk),1+u*.733)
   theta=max(0,u)*end
   along=d*sin(theta)+Z*cos(theta)
   s=(-1)**i
   side=unit(b*s*.92+cos(theta)*d*.68-Z*sin(theta)*.59)
   length=rr*(.336+.696*(1-t)**4+.68*sin(pi*t)**2*(1-t)**2)*R(.86,1.19)
   axis=unit(along*.55+side*.859)
   cross=unit(np.cross(axis,side))
   mid=m+axis*length*.57+side*length*.148
   tip=m+axis*length+along*length*.18
   w=length*.277
   col=mix(rgb(0x769330),rgb(0xc2be52),t)
   mesh('Croziers',[m,mid-w*cross,mid+side*w*.43,mid+w*cross,tip],[[0,1,2],[0,2,3],[1,4,2],[2,4,3]],[col*.61,col*.91,col*1.124,col*.79,col*1.08])
 if not lod:
  for k in range(163):
   i=int(R(0,len(coil)-2));t=A[i]
   m=mix(coil[i],coil[i+1],R(0,1))
   axis=unit(-d*cos(t)+Z*sin(t)+b*R(-1.92,1.91));u=sin(t)*d+Z*cos(t)
   side=unit(np.cross(axis,u))
   base=m+axis*rr*.054
   mid=m+rr*(axis*.156+u*.036)
   tip=mid+rr*(u*R(.038,.101)+axis*.056)
   w=side*rr*.014
   mesh('Croziers',[base,mid-w,mid+w,tip],[[0,1,2],[1,3,2]],rgb(0xbb8a42)*R(.63,1.23))
# The mature fronds have a continuous rachis, two ranks of pinnae, and
# individual pinnules. Attach each rank to the sampled centreline of its parent.
def ribbon(name,P,B,w,c):
 mesh(name,np.stack([P-B*w,P+B*w],1),strip(len(P),2),c)
nodes=[];count_blades=0;soriCount=0
def envelope(t):
 return (.246+.811*sin(pi*t)**.64)*(1-.513*t**2.3)*(1-.81*t**9)
for j in range(total):
 seed(3117+var*919+j*721)
 age=(j+.41)/total
 a=j*turn+R(-.217,.243)+[.487,1.252,.642][var]
 d=vec(a);b=vec(a+pi/2)
 worn=age>.882 and var==2
 slant=1.47-.912*age+R(-.127,.113)
 bend=.962+age*1.177+R(-.142,.129)
 if var==0:bend-=.158
 if worn:bend+=R(.62,.923);a+=.279;d=vec(a);b=vec(a+pi/2)
 sizeF=size*R(.861,1.106)*(.726+.324*sin(age*2.391))
 if var==0 and age>.78:bend-=.29
 w=sizeF*R(.141,.173)
 base=centre(1-radius*(.09+.85*age)/height)+d*radius*(.18+.43*age)
 # Integrate tangent along arc length instead of fitting a parabola.
 t=np.linspace(0,1,129);m=(t[1:]+t[:-1])*.5
 angle=slant-bend*(m**1.16)+.06*np.sin(8*m+a)
 lean=R(-.123,.123);roll=R(-.263,.263)
 V=d*np.cos(angle[:,None])+Z*np.sin(angle[:,None])
 path=np.vstack([base,base+np.cumsum(V*sizeF/128,axis=0)])+b*lean*sizeF*(t**2)[:,None]
 if path[-1,2]<.073:path[:,2]+=(.073-path[-1,2])*(t**2)
 pairs=R(15.8,19.7)
 tint=mix(rgb([0x79a538,0x62943b,0x5e893b][var]),rgb([0x236d2d,0x165e32,0x1b4c2c][var]),min(1,age*1.38))
 tint=mix(tint,rgb(0xc4b84a),.196*max(0,1-age*6))
 if age>.814:tint=mix(tint,rgb(0xb08a38),.24+.22*sin(a))
 if worn:tint=mix(tint,rgb(0x96632c),.78)
 tint*=R(.853,1.096)
 stalk=mix(rgb(0x69832b),rgb(0x974e22),age**2)
 stalkTop=mix(tint,rgb(0xc0c949),.393)
 sections=Q(33,19,10)
 s=np.linspace(0,1,sections)
 P=interp(path,s)
 W=sizeF*(.0109*(1-s)**1.579+.00064+.009*np.exp(-s*15))
 tones=mix(stalk,stalkTop,s[:,None]**.71)
 tangent=norm(np.gradient(P,axis=0))
 cross=norm(np.cross(tangent,b))
 B=norm(b+cross*(roll+.187*np.sin(s*6.4+j))[:,None])
 U=norm(np.cross(tangent,B))
 rings=Q(10,5,3);rows=sections if lod<2 else 4
 phi=np.arange(rings)*tau/rings
 # Channel on the upper side of the stipe, transitioning from a wide,
 # cupped foot to a narrow ridge. Re-centre each cross section on the rachis.
 lateral=np.cos(phi);vertical=np.sin(phi)
 vertical-=.409*np.maximum(vertical,0)**11 if not lod else 0.
 vertical-=vertical.mean()
 vv=vertical[None,:,None]*U[:rows,None,:];ee=lateral[None,:,None]*B[:rows,None,:]
 ramp=np.exp(-(s[:rows]/.073)**2)
 Ww=(W[:rows]*(1+.31*ramp)+radius*.079*ramp)[:,None,None]
 V=P[:rows,None,:]+Ww*(ee+vv*.83)
 colors=tones[:rows,None,:]*(.872+.193*vertical[None,:,None]+.108*abs(lateral)[None,:,None])
 colors=mix(colors,rgb(0x83522a),ramp[:,None,None]*.673)
 mesh('Rachis',V,strip(rows,rings,True),colors.reshape(-1,3),norm(ee+vv))
 # Sheath edges hug the shaft instead of rising vertically between stipes.
 # The base is embedded in the mantle; the narrow end closes inside the stalk.
 rows2=Q(8,5,3);cols=Q(9,5,3)
 V=[];C=[]
 c0=centre(1-radius*(.09+.85*age)/height)
 leafBase=mix(rgb(0x76652e),rgb(0x6f442c),age**.879)
 for t in np.linspace(0,1,rows2):
  heel=c0+radius*(d*(.721+.41*sin(pi*t))-Z*(.84*(1-t)**2))
  f=.159*t**1.38
  v=interp(P,f)
  u=unit(interp(U,f));e=unit(interp(B,f))
  outer=mix(heel,v,t**1.19)
  for l in np.linspace(-1,1,cols):
   span=(.419*(1-t)**.91+.032)*radius
   ridge=radius*(.038*cos(l*8+t)*sin(pi*t)**2-.196*l*l*(1-t))
   q=outer+e*l*span+d*ridge-u*radius*.166*sin(t*pi)
   if t==1:q=v+e*l*interp(W,f)*.42
   V.append(q)
   C.append(mix(leafBase,interp(tones,f),t**1.43)*(.67+.296*t+.11*sin(t*pi)+.099*cos(8*l+t)))
 mesh('Crown',V,strip(rows2,cols),C)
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
  mesh('Leaves',V,strip(10,3)[:,::-1],C,N,uv)
  nodes.append((j,0))
  continue
 for k in range(round(pairs)*2):
  seed(481+var*87001+j*131+k*7)
  side=(-1)**k
  t0=(k+.473+R(-.18,.18))/(round(pairs)*2)
  if (worn and R(0,1)<.43) or (age>.706 and k%17==j%7 and R(0,1)<.57):continue
  u=.186+.81*t0
  v=interp(P,u)
  along=unit(interp(tangent,u));lat=side*unit(interp(B,u));up=unit(interp(U,u))
  length=w*envelope(t0)*R(.887,1.102)
  spread=sizeF*.0355*envelope(t0)**.59*R(.851,1.15)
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
   mesh('Leaves',V,strip(n,3)[:,::-1],C,N,uv)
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
  # Each leaflet is built on a raised midrib, with side lobes that bend
  # independently. The vertices along the tip taper into the terminal point.
  length2*=1.053+.096*np.sin(2.19*order+j)[:,None]
  wide*=(.966+.113*np.cos(1.94*order+k))[:,None]
  phase=order[:,None]*1.84+j*.91+k
  bend=.088+.051*np.cos(phase)
  twist=.28*np.sin(phase*1.5)
  tipDrop=-.092+.107*np.cos(phase*1.71)-(.323 if worn else 0.)
  V=[];C=[];N=[];uv=[]
  fertile=var and .38<age<.82 and k%9 in (0,2)
  fade=(np.sin(phase*5.716)>.76)*(.186 if not worn else .63)
  pigment=mix(pinC*(.91+.125*f[:,None]+.077*np.sin(phase)),rgb(0xad7e31),fade)
  for t,scale,cols in [(0,.34,[-1,1]),(.249,.953,[-1,0,1]),(.516,1.,[-1,0,1]),(.79,.731,[-1,0,1]),(1,0,[0])]:
   mid=o+length2*(t*A+N2*(bend*sin(pi*t)+tipDrop*t*t)+B2*(.067*np.sin(phase)*t*t))
   angle=twist*(t-.21)
   across=norm(B2+angle*N2)
   up=norm(N2-angle*B2-A*(pi*bend*cos(pi*t)+tipDrop*2*t))
   for side in cols:
    x=scale*side
    offset=.081*np.sin(phase+t*13.17)*side
    V.append(mid+wide*(across*x+up*((1-abs(side))*.172+offset)*sin(pi*t)))
    C.append(pigment*(.832+.202*t+.122*(1-abs(side))+.039*side))
    N.append(norm(up+Z*.16+across*(side*.264-offset)))
    uv.append([.25+.237*x,.012+.976*t])
  F=np.vstack([[[0,1,3],[0,3,2],[1,4,3]],strip(3,3)+2,[[8,9,11],[9,10,11]]])
  # Winding follows the upper normal of the blade.
  V=np.stack(V,1)
  mesh('Leaves',V,F[None,:,::-1]+12*order[:,None,None],np.stack(C,1).reshape(-1,3),np.stack(N,1),np.tile(uv,(num,1)))
  count_blades+=num
  # Sori sit on the underside of selected mature pinnae. Place them
  # barycentrically on the actual triangles and give the rims a shallow dome.
  if fertile:
   for sel in ([2,3,5],[3,4,6],[5,6,8],[6,7,9]):
    x,y,z=V[:,sel].transpose(1,0,2)
    centreS=.27*x+.39*y+.34*z
    back=norm(np.cross(z-x,y-x))
    back*=np.where(np.sum(back*N2,axis=1)<0,1.,-1.)[:,None]
    u=norm(y-x);v=norm(np.cross(back,u))
    angles=np.arange(5)*tau/5
    radS=wide*.129
    pts=centreS[:,None,:]+radS[:,None,:]*(np.cos(angles)[None,:,None]*u[:,None,:]+np.sin(angles)[None,:,None]*v[:,None,:]-back[:,None,:]*.081)
    cap=centreS+radS*back*.642
    ff=np.array([[i,(i+1)%5,5] for i in range(5)])
    col=np.tile(np.vstack([np.tile(rgb(0x8c471c),(5,1)),rgb(0xd79334)]),(num,1))
    mesh('Sori',np.concatenate((pts,cap[:,None,:]),1),ff[None,:,:]+6*order[:,None,None],col)
    soriCount+=num
# A skirt of broken basal stipes beneath the crown, hanging lower on old plants.
if var:
 for j in range(Q(16,10,4)):
  seed(178+j*283+var)
  a=j*turn+.33;d=vec(a);b=vec(a+pi/2)
  length=radius*R(1.21,3.52)
  if var==2 and j%3==1:length*=1.856
  p=centre(1-radius*R(.98,1.86)/height)+d*radius*.685
  short=j%2==1 and length<.654
  if short:length*=.47
  phase=R(-.37,.37)
  knots=np.linspace(0,1,Q(11,7,4))
  P=np.array([p+d*(radius*.857*(1-exp(-6*t))+length*.173*sin(3.16*t))+b*(phase*length*t*t+.052*sin(t*5.46))+Z*(radius*2.18*t*exp(-4*t)-length*(.138*t+.72*t**1.44)) for t in knots])
  tube('Skirt',P,np.linspace(.042,.006,len(P)),Q(6,4,3),rgb(0x79502e)*R(.73,1.147),rough=.121,cap=True)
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
    length0=R(.37,.84)
    edge=mix(mid,tip,length0)
    mesh('Skirt',[start,mid-w,mid+w,tip,edge+w*.45,edge-w*.62,edge+Z*.018,mid+d*.021],
     [[0,1,7],[0,7,2],[1,5,7],[5,6,7],[7,6,2],[6,4,2],[4,3,6],[5,6,3]],
     [col*.49,col*.82,col*1.07,col*.65,col*.78,col*.902,col*.924,col])
  if lod==0:
   for i in range(3):
    z=P[-1]*.62+P[-2]*.38
    tube('Skirt',[z,z+unit(P[-1]-P[-2])*R(.021,.093)+b*R(-.022,.024)],[.002,.00047],3,rgb(0xb68041))
# Small epiphytes use cupped, pointed leaves; on the old trunk each rhizome
# is seated at an explicitly sampled point of the recessed stem.
if lod<2:
 for j in range(Q([5,9,19][var],[3,6,10][var],0)):
  seed(j*149+810+var*314)
  onTrunk=var==2 and j%2==1
  a=turn*j+.76;d=vec(a);b=vec(a+pi/2)
  if onTrunk:
   t0=R(2.48,h-3.38)
   p=surface(t0,a,-.083)
   start=p+d*radius*.194
   tube('Ground',[p,start+d*radius*.061],radius*np.array([.071,.044]),5,rgb(0x69702a))
  else:
   p=d*radius*R(1.75,3.216)-Z*.009
   start=p
  for i in range(Q(8,4,0)):
   th=a+turn*i
   e=unit(d+vec(th)*.875) if onTrunk else vec(th)
   across=np.cross(Z,e)
   L=R(.416,1.21)*radius
   width0=L*R(.061,.136)
   color=mix(rgb(0x24582a),rgb(0x92a637),R(.11,.84))
   vv=[];cc=[]
   tilt=R(.22,.91)
   for t in np.linspace(0,1,Q(6,4,0)):
    q=start+L*(e*t**1.62*.76+Z*(tilt*sin(1.996*t)+.135*t)+across*.085*sin(pi*t))
    for side in [-1,0,1]:
     vv.append(q+width0*((.032+sin(pi*t)**.77)*across*side+(.37*abs(side)*sin(pi*t))*Z))
     cc.append(color*(.53+.59*t-.085*abs(side)))
   mesh('Ground',vv,strip(len(vv)//3,3),cc)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Duong xi V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
g['extras']=dict(lod=lod,fronds=total,pinnae=len(nodes),pinnules=count_blades,fiddleheads=curls,heightToCrown=height,sori=soriCount,rootBundles=len(butts),fineRoots=rootCount)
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
 ridges=noise(103,8)+.42*noise(179,26)+.19*noise(251,84)
 ridges+=.39*np.sin(339*x+.21*noise(17,7)+6*y)
 bark=.87+.084*noise(29,4)+.092*ridges+.039*noise(171,175)
 bark+=.106*(np.roll(ridges,1,1)-np.roll(ridges,-1,1))
 if lod==0:
  # Relief of the principal vein with oblique, bifurcating lateral veins.
  t=np.clip(v,0,1)
  u=u+.017*np.sin(9*t)
  ax=abs(u)
  phase=6.82*t-.653*ax+.121*np.sign(u)-.11*ax**2
  outline=np.interp(t,[0,.13,.249,.516,.79,1],[.287,.56,.816,.939,.608,0])
  lobes=(.5+.5*np.cos(tau*phase))**1.74
  edge=outline*(1-(.067+.143*np.sin(pi*t))*lobes)
  edge*=1-.036*np.sin(phase*3.49+u*1.91)
  mask=(ax<edge)&(v>-.003)&(v<1.003)
  light=.851+.047*t+.037*np.tanh(19*u)+.023*noise(163,198)
  ridge=np.exp(-(u/(.062-.032*t))**2)
  ribs=np.exp(-(np.sin(pi*phase)/.249)**2)
  fork=np.exp(-(np.sin(pi*(phase+.86*(ax-.26)))/.173)**2)*np.clip((ax-.206)*6,0,1)
  light+=.225*ridge+.114*ribs+.078*fork+.064*np.exp(-((ax-edge)/.038)**2)
  light+=.031*np.sin(phase*tau)*np.clip(ax*6,0,1)
 else:
  # Silhouette derived from the same alternate branching pattern as the near mesh.
  mask=(abs(u)<.041)&(v>=0)&(v<=1)
  light=np.where(mask,1.,.864)
  count=Q(0,19,36)
  for j in range(count):
   t=(j+.38+.117*sin(3.68*j))/count
   sl=np.s_[max(0,int((t-.06)*n)):min(n,int((t+.254)*n)),:n//2]
   length=(.652+.345*sin(t*pi)**.78-.181*t) if lod==1 else envelope(t)*.965
   length*=.965+.056*cos(j*2.23)
   u0=u[sl]*(-1)**j
   f=u0/length
   k=(v[sl]-t-(.047+.053*t**3)*f+.011*np.sin(pi*f))*count
   a=np.clip(f,0,1)
   breadth=(.476+.574*np.sin(pi*a)**.64)*(1-.79*a**5)
   shade=.837+.088*a+.057*np.tanh(k*9)+.097*np.exp(-(k/.096)**2)
   if lod==1:
    breadth*=.932-.237*(.5+.5*np.cos(tau*(f*7-.56*abs(k))))**2
    shade+=.068*np.exp(-(np.sin(pi*(f*7-.56*abs(k)))/.263)**2)
   if lod==2:
    ripple=.5+.5*np.cos(tau*(a*(8.1+1.21*sin(j*7))-.47*abs(k)+.229*np.sign(k)))
    breadth*=1.009-.693*ripple**2.48
    shade+=.147*(.51-ripple)+.047*sin(j*4.88)
    shade+=.116*np.exp(-(k/.081)**2)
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
