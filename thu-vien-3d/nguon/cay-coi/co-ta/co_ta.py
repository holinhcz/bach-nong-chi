"""Cọ ta · Livistona saribus. Metres, z up. python3 co_ta.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(3) or lod not in range(3):raise SystemExit('python co_ta.py [0..2] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['co-ta-non','co-ta-truong-thanh','co-ta-lau-nam']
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
# Z-up metres. Curved stem, flared root collar, spiral of old leaf bases.
H=[.595,3.28,6.28][var]
rad=[.137,.232,.254][var]
total=[15,25,24][var]
scale=[.585,1.,1.04][var]
ga=pi*(3-sqrt(5))
def center(h):
 f=max(0,h/H)
 return pt([.02*f,.132*sin(f*3.5),-1.43*f*f+.33*f**4][var],.084*f*sin(4*f+var),h)
# Root bundles swell out of the actual collar surface before dividing at ground level.
seed(149+var)
bundles=[(i*tau/10+R(-.13,.13),R(.065,.139),R(.13,.24),R(.09,.19),R(-.27,.27)) for i in range(10)]
def flare(h,a):
 z=max(h,0)
 return sum(w*exp(-((z/r)**1.73)+(cos(a-ang-turn*z/r)-1)*101) for ang,w,r,l,turn in bundles)
def width(h,a):
 f=h/H
 return rad*(1+.55*exp(-max(h,0)/.179)+.106*exp(-((f-.95)/.12)**2)+.031*sin(4*a+f*2)+.02*cos(11*a-h)+flare(h,a))
def skin(h,a,k=1):return center(h)+vec(a)*width(h,a)*k
seed(191+var)
A=Q(68,24,10);M=Q(int(36*H+31),int(6*H+13),int(H+5))
V=[];C=[];UV=[]
for j,h in enumerate(np.linspace(-.06,H+.08*scale,M)):
 for i in range(A):
  a=i*tau/A
  scar=(h*6.7+.14*sin(h*3.85)+.21*sin(a*2+h*3)+.091*cos(7*a-h*4)+.057*sin(17*a+h))%1
  rim=exp(-((scar-.65)/.117)**2)
  low=exp(-((scar-.86)/.092)**2)
  x=h+.008*sin(a*3+h)*sin(pi*j/(M-1))
  grain=.012*sin(19*a+x*3)*cos(9*a-x)
  V.append(skin(x,a,(1+(.029*rim-.038*low+grain if not lod else 0))*(1-.795*max(0,1-(H+.08*scale-h)/(.26*scale))**1.58)))
  col=mix(rgb(0x705b43),rgb([0x926947,0x997557,0x998471][var]),min(1,max(h*2,0)))
  C.append(col*(.97+.085*sin(a*6+h)+.064*cos(a*13-x)+.15*rim-.197*low+flare(h,a))*R(.925,1.075))
  UV.append((i/A,.646+.333*((x*.81+.177)%1)))
F=strip(M,A,True)
cap=np.array([[0,i,i+1] for i in range(1,A-1)])
mesh('Trunk',V,np.vstack([F,cap[:,::-1],cap+A*(M-1)]),C,T=UV)
if lod<2:
 for a,w,r,d,b in bundles:
  for k in range(Q(7,2,0)):
   offset=R(-.14,.14)
   h=r*R(.54,1.32)
   length=d*R(.36,1.16)*(.65 if not var else 1)
   P=[];n=Q(12,5,0)
   radius=R(.005,.012) if k else .018
   for t in np.linspace(0,1,n):
    x=h*(1-t)**2.5-.035*t**4+.006*sin(8*t+k)*t
    theta=a+b*x/r+offset*(.34+t*1.6)+.018*sin(7*t+k)
    P.append(skin(x,theta,.84+.171*sin(min(1,t*2.36)*pi/2))+vec(theta)*length*t**2)
   tube('Roots',P,radius*np.linspace(1.18,.11,n),Q(6,4,0),np.linspace(rgb(0x766047),rgb(0x58422a),n)*R(.79,1.04),rough=.073)
 if not lod:
  # Short, tangled fibres in the gaps between the larger buttresses.
  seed(5930+var)
  for k in range(102):
   a=ga*k
   h=R(.039,.117);direction=R(-.24,.24);span=R(.02,.097)
   P=[]
   for t in np.linspace(0,1,8):
    z=h*(1-t)**1.85-.021*t**3
    angle=a+direction*t+.017*sin(k+6*t)
    P.append(skin(z,angle,.871+.143*sin(min(t*2.52,1)*pi/2))+vec(angle)*span*t*t)
   tube('Roots',P,np.linspace(R(.003,.0074),.001,8),4,rgb(0x695438)*R(.72,1.17),rough=.11)
 # Layered, weathered leaf bases with a fibrous margin and irregular torn crown.
 for j,h in enumerate(np.arange(.105 if var<2 else 2.38,H-.07,.042 if not var else .051)):
  seed(var*31581+291+j)
  a=j*ga+.38
  aged=(h/H)**1.5
  length=R(.242,.383)*(.917+.29*aged)*scale
  extent=R(.694,.97)
  col=rgb(pick([0x956943,0x795338,0x9f7954,0x906448,0x86654b]))
  V=[];C=[];n=Q(15,5,0);m=Q(8,4,0)
  twist=R(-.15,.135);split=R(-.75,.75)
  for t in np.linspace(0,1,m):
   for u in np.linspace(-1,1,n):
    theta=a+extent*u*(1-.694*t**1.36)+twist*t
    notch=.208*exp(-((u-split)/.21)**2)
    z=h+length*(t-.23*u*u*(1-t)+(.125*abs(u)-notch+R(-.089,.074))*t**6)
    k=.891+.193*sin(t*1.93)+(.063+.18*aged)*t**4-.12*u**4+.022*cos(u*14+t)
    V.append(skin(z,theta,k))
    C.append(col*(.68+.417*t+.13*cos(u*17)+.18*t**10)*R(.85,1.12))
  mesh('Boots',V,strip(m,n),C)
  for k in range(Q(6,1,0)):
   column=rng.randrange(1,n-1)
   strand=np.array(V).reshape(m,n,3)
   P=[row[min(n-1,max(0,column+round(t*2*sin(k+1))))]+vec(a)*.003*t for row,t in zip(strand,np.linspace(0,1,m))]
   P.append(P[-1]+vec(a+R(-.8,.8))*R(.002,.026)+Z*R(.013,.063))
   tube('Scars',P,np.linspace(.004,.00059,m+1),3,col*R(.82,1.45))
# Shared radial stations keep the pleats ordered even with independent tears.
def fan(o,axis,side,up,L,arc,tone,age,dry):
 roll=R(-.38,.38)
 side,up=side*cos(roll)+up*sin(roll),up*cos(roll)-side*sin(roll)
 sag=R(.078,.143)+age*.098+dry*.158
 sway=R(-.032,.032)
 phase=R(0,tau)
 def point(t,s,ridge,drop):
  q=s*arc
  depth=(.145*s*s+.048*sin(q*3+phase))*t+ridge-sag*t**2.72-drop
  return o+L*(axis*t*cos(q)+side*.865*t*sin(q)+up*depth+side*sway*t*t)
 V=[];C=[];F=[];UV=[]
 if not lod:
  shared={}
  steps=[.004,.112,.247,.366,.481,.573,.647,.713,.774,.834,.895,.953,1.]
  cuts=[(rng.randrange(2,5) if R(0,1)<.19 else rng.randrange(4,8))-(1 if dry else 0) for _ in range(41)]
  for i in range(40):
   f=(i+.5)/20-1
   reach=R(.954,1.023)-.115*f*f+.047*sin(10*f+phase)+.034*cos(4*f-phase)
   flop=R(.07,.161)*(1+age*.68)+.04*sin(13*f+phase)
   if dry:reach*=R(.71,1.);flop+=.14
   nick=R(0,1)<(.42 if dry else .076+.1*age)
   if nick:reach*=R(.8,.95)
   shade=R(.942,1.049)
   bias=R(-.25,.25)
   prev=None
   for j,z in enumerate(steps):
    row=[]
    for k in range(3):
     edge=i+(k==2)
     cut=cuts[edge] if k!=1 else min(cuts[i],cuts[i+1])
     free=max(0,(z-steps[cut])/(1-steps[cut]))
     if k!=1 and j<=cut:
      key=(edge,j)
      if key in shared:row.append(shared[key]);continue
      shared[key]=len(V)
     row.append(len(V))
     end=max(0,(z-.713)/.287)
     t=z+(max(.805,reach)-1)*end
     w=(k-1)*(1-.18*free-.802*free**3.8)+bias*end**2
     s=f+w/40
     rib=(.018 if k==1 else -.004)*t**.82*(1-.92*free**3)
     V.append(point(t,s,rib,flop*max(0,(z-.647)/.353)**2.34))
     UV.append(((i+k*.5)/40,.012+z*.58))
     wear=(.117+.49*age+.37*nick)*free**4.27
     c=mix(tone,rgb(0xc69c59),wear if not dry else .25*free)
     C.append(c*shade*(.785+.23*t+.083*(k==1)+.043*sin(11*f+phase)))
    if prev:
     for k in range(2):F.extend([(prev[k],row[k],prev[k+1]),(row[k],row[k+1],prev[k+1])])
    prev=row
 else:
  n=37 if lod==1 else 10
  stations=[.005,.23,.45,.66,.79,.91,1] if lod==1 else [.005,.715,1.]
  for t in stations:
   for i,s in enumerate(np.linspace(-1,1,n)):
    z=t*(1+(-.115*s*s+.047*sin(10*s+phase)+.034*cos(4*s-phase))*t*t)
    V.append(point(z,s,.018*(i%2)*z,(.119+.07*age+.14*dry+.032*sin(s*13+phase))*max(0,(t-.647)/.353)**2.34))
    UV.append(((s+1)/2,.012+.58*t))
    C.append(tone*(.876+.125*(i%2)+.06*sin(s*12+phase)))
  F=strip(len(stations),n)[:,::-1]
 mesh('Skirt' if dry else 'Leaves',V,F,C,T=None if dry else UV)

# Poses tuned against the full canopies at all levels of detail.
poses=[{11: (0.04132, -0.03914, 1.03771, 0.98953), 12: (-0.00619, -0.07032, 1.14406, 0.84986), 13: (0.16626, 0.01102, 1.12533, 0.61645)},
{2: (-0.06473, -0.09024, 1.06721, 0.98376), 10: (-0.08681, -0.15389, 1.00405, 0.96829), 11: (-0.11484, -0.11137, 1.02204, 0.95113), 12: (-0.01608, -0.11927, 1.01879, 0.99153), 15: (0.24766, -0.25754, 1.04915, 0.99067), 20: (0.01532, -0.08538, 1.06194, 0.97086), 21: (-0.09545, -0.10302, 1.06101, 0.98187), 23: (-0.09489, -0.10003, 1.07359, 0.95581), 27: (-0.07504, 0.04558, 1.05123, 0.92263)},
{7: (0.0209, -0.05809, 1.13424, 1.00149), 8: (0.04794, -0.05332, 1.10994, 1.01667), 11: (-0.01423, -0.087, 1.03375, 1.01598), 19: (0.02893, -0.02384, 1.14246, 1.01075), 20: (0.02123, 0.04972, 1.10057, 1.01379), 27: (-0.03975, -0.04111, 0.95237, 0.95757), 29: (0.11024, -0.18481, 1.065, 0.98206)}]
def frond(i,dry=False):
 seed(84311+var*915+i)
 age=i/(total-1) if not dry else 1.
 da,dp,dl,ds=poses[var].get(i,(0,0,1,1))
 a=ga*i+var*.767+R(-.119,.119)+da
 E=vec(a);B=vec(a+pi/2)
 h=H+scale*(.005-.46*age-.23*dry)
 phi=(1.436-1.81*age+R(-.134,.134)) if not dry else R(-1.29,-.976)
 if not var:phi+=.628*age**3
 if var==2 and not dry:phi+=.164*sin(a+.31)-.188*age
 phi+=dp
 L=scale*R(1.085,1.426)*(1-.33*dry)
 size=scale*R(1.028,1.296)*(1-.26*(1-age)**6)*(R(.52,.81) if dry else 1.)
 arc=R(1.397,1.723)-.57*(1-age)**5 if not dry else R(.512,1.05)
 L*=dl*[.848,1.,1.146+.14*sin(a)][var]
 size*=ds*[1.,1.,.94+.111*cos(a-.35)][var]
 if dry:L*=.91
 col=mix(rgb(0x99af53),rgb([0x508748,0x457c47,0x4f7645][var]),min(1,age*2.25))
 col=mix(col,rgb(0xa18c48),max(0,age-.72)*1.41)*R(.93,1.09)
 if dry:col=rgb(pick([0x9d7842,0x956e43,0x785437]))
 D=E*cos(phi)+Z*sin(phi)
 start=skin(h,a,.53)
 end=skin(h+.18*scale,a,1.08)+D*L
 arch=scale*(.119+.14*dry)
 def path(t):return mix(start,end,t)+Z*4*t*(1-t)*arch
 # Broad base transitions into a slender, channelled petiole.
 shaft='Skirt' if dry else 'Rachis'
 gold=rgb(0xc29b58) if dry else mix(rgb(0xb3ae58),col,.48)
 n=Q(12,5,3);m=Q(14,5,3)
 V=[];C=[];edges=[]
 for t in np.linspace(0,1,m):
  T=unit(path(t+.01)-path(t-.01));U=np.cross(T,B)
  w=scale*(.025+.024*(1-t)+.15*exp(-t*8))
  P=path(t)+D*(.039*scale*t**8 if lod==2 else 0)
  edges.append((P,w,U))
  for q in np.arange(n)*tau/n:
   V.append(P+w*(B*cos(q)+U*(.63*sin(q)+.34*cos(q)**2)))
   C.append(mix(rgb(0x885133),gold,min(1,t*3+.134))*(.95+.13*cos(2*q)+.076*sin(q*5)))
 mesh(shaft,V,strip(m,n,True),C)
 axis=unit(D-Z*(.134+age*.195)); up=np.cross(axis,B)
 if lod!=2:tube(shaft,[path(.95),end,end+axis*size*.066,end+axis*size*.198],[.032*scale,.042*scale,.024*scale,.001],Q(9,4,3),gold*1.11,.63)
 if not lod and not dry:
  for k in range(3,10):
   P,w,U=edges[k];T=unit(edges[k+1][0]-P)
   for side in (-1,1):
    b=P+side*B*w*.91+U*w*.31
    apex=b+side*B*w*.58+U*w*.18
    tube(shaft,[b,apex,apex-T*w*.43+side*B*w*.23],[w*.245,w*.134,.0006],4,rgb(0xa9742d))
 if lod<2 and not dry:
  # Cupped clasp around the base, changing from fibre to green.
  apron=[];colors=[]
  n=Q(13,7,0);m=Q(9,4,0)
  for t in np.linspace(0,1,m):
   T=unit(path(.32*t+.01)-path(.32*t-.01))
   U=np.cross(T,B)
   for u in np.linspace(-1,1,n):
    foot=skin(h+scale*(-.318+.14*abs(u)+.32*t),a+u*.706,.74+.46*sin(t*2.211)-.072*u**4)
    tip=path(t*.32)+B*u*scale*.046-U*scale*.026*(1-1.6*u*u)
    apron.append(mix(foot,tip,t**2.74))
    colors.append(mix(rgb(0x804724),gold,t**2.92)*(.874+.078*cos(23*u)+.052*sin(37*u)+.14*abs(u)))
  mesh('Crown',apron,strip(m,n),colors)
 seed(542+var*444+i)
 fan(end,axis,B,up,size,arc,col,age,dry)
for i in range(total):frond(i)
if lod<2:
 for i in range([0,3,6][var]):frond(total+i,True)
# Partly opened spears, fluted at the base with fine, staggered points.
for j in range(3):
 a=j*ga+.2;e=vec(a);side=vec(a+pi/2)
 length=scale*(2.09-j*.279)
 V=[];C=[]
 m=Q(14,7,3);n=Q(19,7,3)
 for t in np.linspace(0,1,m):
  ar=.09+.038*t+(.19+.13*j)*t*t
  for k,u in enumerate(np.linspace(-1,1,n)):
   p=center(H-.164*scale)+Z*(length*t-scale*t**7*(.19*u*u+.048*sin(14*u)))+e*ar*scale
   wid=(.026+(.071+.077*j)*sin(pi*t)**1.21)*scale
   V.append(p+side*u*wid+e*wid*(.4*u*u+.23*(k%2)))
   C.append(mix(rgb(0x79803d),rgb(0xb6c95f),t)*(.849+.176*(k%2)))
 mesh('Spears',V,strip(m,n),C)
berryCount=0
def berry(p,r,col):
 global berryCount
 berryCount+=1
 n=8;m=6
 V=[];C=[];N=[]
 for angle in np.linspace(-1.48,1.48,m):
  for q in np.arange(n)*tau/n:
   normal=vec(q)*cos(angle)+Z*sin(angle)
   V.append(p+r*(normal+Z*.24*sin(angle)))
   N.append(normal);C.append(col*(1+.22*sin(angle)))
 F=strip(m,n,True)
 cap=np.array([[0,i,i+1] for i in range(1,n-1)])
 mesh('Fruit',V,np.vstack([F,cap[:,::-1],cap+n*(m-1)]),C,N)
if not lod and var:
 for j in range(2+var):
  seed(41+j*781+var)
  a=-1.09+j*ga;E=vec(a);B=vec(a+pi/2)
  h=H-R(.34,.52)
  length=R(.75,1.14)
  P=[skin(h,a,.68)+E*length*t+Z*(.09*t-.64*t*t)+B*.112*sin(4*t) for t in np.linspace(0,1,13)]
  tube('Fruit',P,np.linspace(.023,.004,13),8,rgb(0x97663e))
  for k in range(4,13):
   axis=vec(a+(1 if k%2 else -1)*R(.48,1.6))
   d=R(.17,.33);drop=R(.165,.334)
   branch=[mix(P[k-1],P[k],.79)+axis*t*d+Z*(.034*t-drop*t*t) for t in np.linspace(0,1,6)]
   tube('Fruit',branch,np.linspace(.009,.003,6),5,rgb(0xb68349))
   for x in range(11):
    base=interp(np.array(branch),.19+x*.079)
    end=base+.046*vec(x*ga)-Z*R(.039,.09)
    tube('Fruit',[base,end],[.0034,.0027],4,rgb(0xad793e))
    berry(end,R(.015,.025),rgb(pick([0x2b3433,0x333531,0x464946,0x384442] if j!=1 else [0x928541,0x797f39,0x625e34])))
g=dict(asset=dict(version='2.0',generator='Lac Viet / Co ta V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
g['extras']=dict(lod=lod,fronds=total,heightToCrown=H,fruits=berryCount)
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
 n=768 if not lod else 512
 y,x=np.mgrid[0:n,0:n]/n
 noise=np.random.default_rng(418).standard_normal(x.shape)
 def field(a,b):
  t=gaussian_filter(noise,[a,b],mode='wrap')
  return t/t.std()
 # Lower half: longitudinal bark fibres. Upper: radial blade in angular UVs.
 bark=208+14*field(41,2)+10*field(13,.61)+7*field(2,.76)+11*field(7,9)+6*noise
 bark-=np.clip((field(34,1.12)-.793)*32,0,68)+np.clip((field(1.5,7)-1.7)*22,0,49)
 v=(y-.012)/.58
 u=x*40
 r=np.abs((u%1)-.5)
 rib=np.exp(-r*r*420)
 veins=8*np.cos(u*6*tau)+5*np.sin(u*3*tau)+3*np.cos(u*8*tau)
 leaf=215+veins+6*field(35,.54)+4*field(8,3)+2*noise+44*rib-51*r**2
 age=field(8,8)+.4*field(3,1)
 leaf-=np.clip(age-1.36,0,1)*36
 leaf+=12*np.exp(-r*r*1360)-7*np.exp(-((r-.062)*26)**2)
 leaf-=np.clip(field(2,2)+.12*noise-2.31,0,1)*58
 img=np.empty((n,n,4),np.uint8)
 img[:,:,:3]=np.clip(np.where(y<.62,leaf,bark),110,255).astype('u1')[:,:,None]
 cut=.57+.11*np.sin(np.floor(u)*3.81)+.084*np.cos(np.floor(u)*1.6)
 slit=(r>.482-.46*np.maximum(0,v-cut))&(v>cut)
 tips=v>.983-.19*(2*r)**1.23-.027*np.cos(np.floor(u)*5)-.016*np.sin(np.floor(u)*1.6)
 slit|=(v>.72)&(r>.43-.37*(v-.72))
 img[:,:,3]=np.where((y<.62)&(slit|tips)&(lod>0),0,255)
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if groups:
 packed=atlas()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Co ta / palm folds and fibres')]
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
 if name=='Leaves' and lod:g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.34)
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
