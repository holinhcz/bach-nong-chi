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
rad=[.159,.241,.254][var]
total=[13,25,29][var]
scale=[.585,1.,1.04][var]
ga=pi*(3-sqrt(5))
def center(h):
 f=max(0,h/H)
 return pt([.02*f,.132*sin(f*3.5),-1.43*f*f+.33*f**4][var],.084*f*sin(4*f+var),h)
def width(h,a):
 f=h/H
 return rad*(1+.48*exp(-max(h,0)/.227)+.13*exp(-((f-.95)/.12)**2)+.029*sin(4*a+f*2)+.018*cos(11*a-h)+.089*exp(-max(0,h)*4)*cos(9*a+h))
def skin(h,a,k=1):return center(h)+vec(a)*width(h,a)*k
seed(191+var)
A=Q(54,24,10);M=Q(int(41*H+22),int(7*H+9),int(H+5))
V=[];C=[];UV=[]
for j,h in enumerate(np.linspace(-.047,H+.08*scale,M)):
 for i in range(A):
  a=i*tau/A
  scar=(h*7.36+.19*sin(a*2+h)+.053*cos(6*a-h))%1
  rim=exp(-((scar-.65)/.14)**2)
  low=exp(-((scar-.86)/.1)**2)
  x=h+.009*sin(a*3+h)*sin(pi*j/(M-1))
  V.append(skin(x,a,(1+(.039*rim-.025*low if not lod else 0))*(1-.795*max(0,1-(H+.08*scale-h)/(.26*scale))**1.58)))
  col=mix(rgb(0x756439),rgb([0x967054,0x967358,0xad9173][var]),min(1,max(h*1.8,0)))
  C.append(col*(.95+.085*sin(a*6+h)+.062*cos(a*13-x)+.12*rim-.19*low)*R(.95,1.05))
  UV.append((i/A,.65+.32*((x*.56+.17)%1)))
F=strip(M,A,True)
cap=np.array([[0,i,i+1] for i in range(1,A-1)])
mesh('Trunk',V,np.vstack([F,cap[:,::-1],cap+A*(M-1)]),C,T=UV)
if lod<2:
 for i in range(Q(73,17,0)):
  a=i*ga;h=R(.058,.154);b=R(-.42,.42)
  d=R(.061,.268)*(.66 if not var else 1.);P=[]
  for t in np.linspace(0,1,Q(10,4,0)):
   x=h*(1-t)**1.76-.045*t+.028*sin(t*5+i)*sin(t*pi)
   P.append(skin(x,a+b*t,.81+.22*sin(min(1,t*3)*pi/2))+vec(a+b*t)*(d*t*t))
  tube('Roots',P,np.linspace(R(.008,.021),.002,len(P)),Q(7,4,0),rgb(pick([0x705637,0x624730,0x816443])),rough=.06)
 # Each boot hugs the stem and folds outward to a torn, offset end.
 for j,h in enumerate(np.arange(.07 if var<2 else 2.67,H-.07,.045 if not var else .052)):
  a=j*ga+.38
  aged=(h/H)**1.5
  length=R(.24,.39)*(.96+.28*aged)*scale
  extent=R(.59,.72)
  col=rgb(pick([0x94613a,0x885332,0xb48454,0x885838,0x9a6a46]))
  V=[];C=[];n=Q(11,5,0);m=Q(8,4,0)
  for t in np.linspace(0,1,m):
   for u in np.linspace(-1,1,n):
    theta=a+extent*u*(1-.71*t*t)+.135*t
    z=h+length*(t-.18*u*u*(1-t)+.13*abs(u)*t**4+R(-.061,.061)*t**8)
    k=.922+.195*sin(t*1.7)+(.082+.26*aged)*t**4-.061*u*u+.021*cos(u*14+t)
    V.append(skin(z,theta,k))
    C.append(col*(.62+.5*t+.093*cos(u*17)+.16*t**10)*R(.92,1.1))
  mesh('Boots',V,strip(m,n),C)
  for k in range(Q(6,1,0)):
   P=np.array(V).reshape(m,n,3)[:,rng.randrange(1,n-1)]
   P=P+np.linspace(0,.004,m)[:,None]*vec(a)
   tube('Scars',P,np.linspace(.005,.0012,m),3,col*R(.72,1.38))
# Fan blade parameterisation. Sideways spread, costa, pleats, independent cleft depths.
def fan(o,axis,side,up,L,arc,tone,age,dry):
 N=40; roll=R(-.49,.49)
 side,up=side*cos(roll)+up*sin(roll),up*cos(roll)-side*sin(roll)
 sag=R(.052,.178)+age*.122+dry*.134
 bend=R(-.12,.12)
 def point(t,s,pleat=0,drop=0):
  q=s*arc
  return o+L*(axis*(t*cos(q)*(.88+.12*cos(q))+.092*t*t*s*s)+side*(sin(q)*t*(1-.159*t*t)+bend*t*t)+up*(.164*t*s*s+.076*t*sin(q*3)+pleat)-Z*(sag*t**2.83+drop))
 V=[];C=[];F=[];UV=[]
 if not lod:
  # Shared valleys extend to different distances. Split tips taper and hang freely.
  cuts=[R(.49,.72) if i%4 else R(.22,.49) for i in range(N+1)]
  if dry:cuts=[x*.65 for x in cuts]
  shared={}
  for i in range(N):
   f=(i+.5)/N*2-1
   reach=R(.899,1.017)-.118*abs(f)**2+.072*sin(12*f)-dry*R(0,.25)
   flop=R(.038,.177)*(1+age)+.108*dry
   tint=R(.937,1.06)
   apex=R(-.74,.74)
   prev=None
   for j in range(9):
    row=[]
    for k in range(3):
     q=(i+k*.5)/N
     split=min(cuts[i+(k==2)] if k!=1 else .65,reach*.86)
     v=max(0,(j-4)/4)
     t=split*j/4 if j<=4 else mix(split,reach-(.065 if k!=1 else 0),v)
     t=max(.004,t)
     w=(k-1)*(1-.16*v-.781*v**4)+apex*v*v
     s=f+w/N
     if k!=1 and j<=4:
      key=(i+(k==2),j)
      if key in shared:
       row.append(shared[key]);continue
      shared[key]=len(V)
     row.append(len(V))
     p=point(t,s,(.022 if k==1 else -.009)*t**.76*(1-.75*v**3),flop*v**2.54)
     V.append(p);UV.append((q,.01+t*.6))
     c=mix(tone,rgb(0xdead60),.5*v**9*(.25+age) if not dry else .13)
     C.append(c*tint*(.79+.26*t+.135*(k==1)+.057*cos(11*f)))
    if prev:
     for k in range(2):F.extend([(prev[k],row[k],prev[k+1]),(row[k],row[k+1],prev[k+1])])
    prev=row
 else:
  n,m=Q(0,41,9),Q(0,7,3)
  for t in np.linspace(.006,1,m):
   for i,s in enumerate(np.linspace(-1,1,n)):
    z=t*(1-.141*s*s+.05*sin(s*11))
    V.append(point(z,s,.019*(i%2)*z,.104*t**5))
    UV.append(((s+1)/2,.01+.6*t))
    C.append(tone*(.91+.13*(i%2)+.053*sin(s*12)))
  F=strip(m,n)[:,::-1]
 mesh('Skirt' if dry else 'Leaves',V,F,C,T=None if dry else UV)
def frond(i,dry=False):
 seed(84311+var*915+i)
 age=i/(total-1) if not dry else 1.
 a=ga*i+var*.767+R(-.09,.09)
 E=vec(a);B=vec(a+pi/2)
 h=H+scale*(.005-.46*age-.23*dry)
 phi=(1.436-1.81*age+R(-.134,.134)) if not dry else R(-1.29,-.976)
 if not var:phi+=.52*age**3
 L=scale*R(1.085,1.426)*(1-.33*dry)
 size=scale*R(1.028,1.296)*(1-.26*(1-age)**6)*(R(.52,.81) if dry else 1.)
 arc=R(1.49,1.87)-.57*(1-age)**5 if not dry else R(.512,1.05)
 col=mix(rgb(0x9aba46),rgb([0x378842,0x357948,0x367649][var]),min(1,age*2.25))
 col=mix(col,rgb(0xaa9838),max(0,age-.83)*2.14)*R(.93,1.09)
 if dry:col=rgb(pick([0xb08852,0x745135,0x805c3b]))
 D=E*cos(phi)+Z*sin(phi)
 start=skin(h,a,.53)
 end=skin(h+.18*scale,a,1.08)+D*L
 arch=scale*(.119+.14*dry)
 def path(t):return mix(start,end,t)+Z*4*t*(1-t)*arch
 # Broad base transitions into a slender, channelled petiole.
 shaft='Skirt' if dry else 'Rachis'
 gold=rgb(0xc29b58) if dry else mix(rgb(0xc9c147),col,.48)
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
    foot=skin(h+scale*(-.274+.11*abs(u)+.28*t),a+u*.706,.795+.45*sin(t*2.1))
    tip=path(t*.32)+B*u*scale*.046-U*scale*.026*(1-1.6*u*u)
    apron.append(mix(foot,tip,t**2.74))
    colors.append(mix(rgb(0x804724),gold,t**2.92)*(.84+.1*cos(19*u)+.2*abs(u)))
  mesh('Crown',apron,strip(m,n),colors)
 seed(542+var*444+i)
 fan(end,axis,B,up,size,arc,col,age,dry)
for i in range(total):frond(i)
if lod<2:
 for i in range([0,3,6][var]):frond(total+i,True)
for j in range(3):
 a=j*ga+.2
 e=vec(a)
 l=scale*(2.2-j*.36)
 P=[center(H-.16*scale)+Z*l*t+e*(.09+.31*t*t)*scale for t in np.linspace(0,1,Q(10,5,3))]
 tube('Spears',P,scale*np.interp(np.linspace(0,1,len(P)),[0,.56,1],[.024,.065,.002]),Q(12,6,3),np.linspace(rgb(0x869035),rgb(0xdeeb67),len(P)),.55,.15)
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
  tube('Fruit',P,np.linspace(.023,.004,13),8,rgb(0xbf813a))
  for k in range(4,13):
   axis=vec(a+(1 if k%2 else -1)*R(.48,1.6))
   d=R(.17,.33);drop=R(.165,.334)
   branch=[mix(P[k-1],P[k],.79)+axis*t*d+Z*(.034*t-drop*t*t) for t in np.linspace(0,1,6)]
   tube('Fruit',branch,np.linspace(.009,.003,6),5,rgb(0xdd9341))
   for x in range(11):
    base=interp(np.array(branch),.19+x*.079)
    end=base+.046*vec(x*ga)-Z*R(.039,.09)
    tube('Fruit',[base,end],[.0034,.0027],4,rgb(0xe4912f))
    berry(end,R(.019,.028),rgb(pick([0x403056,0x383551,0x514671,0x303149] if j!=1 else [0xa69a37,0x8f9734,0x777b34])))
g=dict(asset=dict(version='2.0',generator='Lac Viet / Co ta V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 v=(y-.01)/.6
 u=x*40
 r=np.abs((u%1)-.5)
 rib=np.exp(-r*r*210)
 veins=4*np.cos(u*8*tau)+3*np.sin(u*3*tau)
 leaf=218+veins+6*field(35,.54)+4*field(8,3)+2*noise+30*rib-29*r**2
 age=field(8,8)+.4*field(3,1)
 leaf-=np.clip(age-1.65,0,1)*28
 img=np.empty((n,n,4),np.uint8)
 img[:,:,:3]=np.clip(np.where(y<.62,leaf,bark),110,255).astype('u1')[:,:,None]
 cut=.57+.11*np.sin(np.floor(u)*3.81)+.084*np.cos(np.floor(u)*1.6)
 slit=(r>.486-.13*np.maximum(0,v-cut))&(v>cut)
 tips=v>1-.19*(r*2)**4-.057*np.cos(np.floor(u)*5)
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
