from pathlib import Path
import json,numpy as np,struct
from math import *
from scipy.ndimage import gaussian_filter
from collections import defaultdict
ids=['thong-non','thong-truong-thanh','thong-don-gio','thong-co-thu','thong-song-doi']
places=[(3,-11.,-4.41,.748,.7),(1,-5.64,3.96,.734,.61),(0,-11.74,4.56,1.08,-.28),(4,6.71,-6.22,.818,.43),(2,6.7,5.7,.754,-.152),(0,12.7,-1.11,.86,.12),(0,-7.8,6.57,.71,-.3)]
def relief(x,z):return 1.25-.064*z+.65*np.sin(.267*x+.129*z)+.53*np.cos(.374*z)-.29*np.sin(.19*x-.344*z)
rng=np.random.default_rng(331)
groups=defaultdict(list)
N=219
z,x=np.mgrid[-31:31:complex(N),-31:31:complex(N)]
def noise(r):
 a=gaussian_filter(rng.normal(size=x.shape),r)
 return a/a.std()
path=abs(x-3.4*np.sin(z*.251+.431)-.27*np.cos(.81*z)-.16*noise(4))
grass=np.clip((path-.72+.23*noise(2.)+.093*noise(.56))/.91,0,1)
ao=np.ones_like(grass)
height=relief(x,z)+.061*noise(3.7)*grass+.022*noise(.84)
for species,a,b,sc,_ in places:
 r=((x-a)**2+(z-b)**2)/sc**2
 fade=np.clip((np.sqrt(r)-[.85,1.67,2.,3.8,2.4][species])/1.3,0,1)
 height+=(relief(a,b)-height)*(1-fade*fade*(3-2*fade))
 ao*=1-.614*np.exp(-r*.752)-.21*np.exp(-r*.076)
 grass*=1-.73*np.exp(-r*.295)
height-=.036
tint=np.clip(.91+.13*noise(7)+.104*noise(1.22)+.086*noise(.49),.42,1.17)*ao
soil=np.array([157,83,42])
meadow=np.array([60,73,26])+np.array([12,9,3])*noise(10)[:,:,None]
color=(soil+(meadow-soil)*grass[:,:,None])*tint[:,:,None]
points=np.stack([x,height,z],axis=-1).reshape(-1,3)
dz,dx=np.gradient(height,62/(N-1))
normals=np.stack([-dx,np.ones_like(x),-dz],axis=-1).reshape(-1,3)
normals/=np.linalg.norm(normals,axis=1)[:,None]
index=np.arange(N*N).reshape(N,N)[:-1,:-1].reshape(-1,1)
groups['Ground'].append((points,(index+[0,N,1,N,N+1,1]).ravel(),normals,color.reshape(-1,3)))
# scattered ground tufts
I=np.flatnonzero((rng.random(x.shape)<.51*grass**2)&(abs(x)<16)&(abs(z)<18))
P=points[I]
a=rng.random(len(I))*tau
D=np.stack([np.cos(a),np.zeros_like(a),np.sin(a)],1)
H=rng.uniform(.08,.33,(len(I),1))
# Narrow, bent grass blades. Keep their bases below the slope.
small=np.random.default_rng(735)
for j in range(5):
 angle=a+2.4*j+small.uniform(-.19,.19,len(P))
 D=np.stack([np.cos(angle),np.zeros_like(angle),np.sin(angle)],1)
 S=np.cross(D,[0.,1.,0.])
 h=H*small.uniform(.51,.91,H.shape)
 base=P+D*h*.08-[0,.027,0]
 w=S*small.uniform(.004,.009,H.shape)
 mid=base+h*(D*.24+[0,.71,0])
 tip=base+h*(D*small.uniform(.41,1.02,H.shape)+[0,1.,0])
 V=np.stack([base-w,base+w,mid-w*.75,mid+w*.75,tip],1).reshape(-1,3)
 F=(np.arange(len(P))[:,None]*5+np.array([0,1,2,2,1,3,2,3,4])).ravel()
 tint=small.uniform(.7,1.12,H.shape)*ao.reshape(-1,1)[I]
 C=(tint[:,:,None]*np.array([[13,25,4],[21,35,5],[34,65,12],[51,83,12],[91,115,24]])).reshape(-1,3)
 G=np.stack([mid-base,mid-base,tip-base,tip-base,tip-mid],1)
 Nrm=np.cross(S[:,None,:],G).reshape(-1,3)
 Nrm/=np.linalg.norm(Nrm,axis=1,keepdims=True)
 groups['Grass'].append((V,F,Nrm,C))
# Low granite outcrops and small yellow flowers on both sides of the trail.
from scipy.spatial import ConvexHull
for cx,cz in [(-3.81,7.21),(6.,-3.8),(-14.7,-1.5),(13.8,6.1),(7.14,9.12),(-8.,-8.),(2.,-12.87),(-12.,9.3),(15.7,-6.64)]:
 for i in range(12):
  rx,rz=rng.normal([cx,cz],[1.36,.69])
  size=rng.uniform(.091,.28) if i>3 else rng.uniform(.39,1.01)
  off=rng.normal(size=(23,3))
  off/=np.linalg.norm(off,axis=1)[:,None]
  off*=rng.uniform(.73,1.11,(len(off),1))
  off*=np.array([1.27,.737,.946])*size
  hull=ConvexHull(off)
  ix,iz=np.clip(np.rint((np.array([rx,rz])+31)*(N-1)/62).astype(int),0,N-1)
  V=off[hull.simplices].reshape(-1,3)+[rx,height[iz,ix]-size*.21,rz]
  normals=hull.equations[:,:3].repeat(3,0)
  C=np.array([98,85,68])*(.91+.18*normals[:,1:2])*rng.uniform(.68,1.14)
  groups['Stone'].append((V,np.arange(len(V)),normals,C))
for j in range(95):
 cx,cz=rng.uniform(-16,16),rng.uniform(-13,13)
 if abs(cx-3.4*sin(.251*cz+.431))<1.53:continue
 for i in range(12):
  rx,rz=rng.normal([cx,cz],[.51,.34])
  ix,iz=np.clip(np.rint((np.array([rx,rz])+31)*(N-1)/62).astype(int),0,N-1)
  h=height[iz,ix]-.067
  top=h+rng.uniform(.203,.461)
  r=rng.uniform(.046,.089)
  # A distinct seed keeps all tufts and flower locations stable.
  flower=np.random.default_rng(12000+12*j+i)
  yaw=flower.uniform(0,tau)
  topv=np.array([rx,top,rz])
  lean=np.array([cos(yaw),0,sin(yaw)])
  up=np.array([0.,1.,0.])
  normal=up+lean*flower.uniform(.13,.55)
  normal/=np.linalg.norm(normal)
  U=np.cross(lean,up);W=np.cross(normal,U)
  V=[];F=[];C=[];flowerNormals=[]
  def vertex(pos,col,n):
   V.append(pos);C.append(col);flowerNormals.append(n/np.linalg.norm(n))
   return len(V)-1
  def ray(t):return U*cos(t)+W*sin(t)
  def band(a,b):
   for k in range(len(a)):
    n=(k+1)%len(a)
    F.extend([(a[k],a[n],b[n]),(b[n],b[k],a[k])])
  prev=None
  for t in [0,.55,1.]:
   center=topv-up*(1-t)*(top-h)-lean*r*.47*sin(pi*t)
   ring=[vertex(center+r*.067*ray(k*tau/3),[28,53+42*t,12],ray(k*tau/3)) for k in range(3)]
   if prev:band(prev,ring)
   prev=ring
  for sign in [-1,1]:
   a=topv-up*(top-h)*.45-lean*r*.47
   b=a+r*(U*sign*.84+up*.71)
   v=vertex(a,[14,31,8],up)
   vertex(b+W*r*.24,[31,72,10],up+W)
   vertex(b-W*r*.24,[47,89,14],up-W)
   vertex(a+r*(U*sign*1.63+up*.83),[75,114,18],up)
   F.extend([(v,v+1,v+2),(v+2,v+1,v+3)])
  # Raised pollen disk with a russet centre, golden florets and olive calyx.
  for t,w,color in [(-.03,.27,[47,71,11]),(.102,.316,[177,72,3]),(.23,.20,[247,155,8])]:
   ring=[vertex(topv+r*(normal*t+ray(k*tau/9)*w),np.array(color)*flower.uniform(.87,1.06),ray(k*tau/9)+normal*(t+.045)*5) for k in range(9)]
   if len(prev)==len(ring):band(prev,ring)
   else:
    for k in range(9):F.append((prev[k//3],ring[k],ring[(k+1)%9]))
    for k in range(3):F.append((prev[k],prev[(k+1)%3],ring[(k*3+3)%9]))
   prev=ring
  crown=vertex(topv+normal*r*.26,[175,62,1],normal)
  for k in range(9):F.append((crown,prev[k],prev[(k+1)%9]))
  # Small pollen tufts rise out of the disk.
  for k in range(15):
   angle=k*2.399963
   D=ray(angle);T=ray(angle+pi/2)
   spread=sqrt((k+.3)/15)*.245
   pore=topv+r*(spread*D+normal*(.235-.071*(spread/.245)**3))
   v=vertex(pore-T*.045*r,[159,62,3],normal-T*.54)
   vertex(pore+T*.045*r,[207,85,2],normal+T*.54)
   vertex(pore+normal*r*.08,[255,196,15],normal)
   vertex(pore+D*r*.065,[210,91,3],normal+D*.69)
   F.extend([(v,v+1,v+2),(v+1,v+3,v+2),(v+3,v,v+2)])
  petals=int(flower.integers(8,13))
  pale=flower.uniform()<.56
  for k in range(petals):
   theta=k*tau/petals+flower.uniform(-.051,.051)
   D=ray(theta);T=ray(theta+pi*.5)
   lift=flower.uniform(-.136,.34)
   length=flower.uniform(.83,1.055)
   tone=np.array([233,224,190] if pale else [250,157,12])*flower.uniform(.89,1.)
   def petal(s,w,bend,c):
    return vertex(topv+r*(D*length*s+T*w+normal*(.056+lift*s*s+bend)),c,normal-D*lift*s*1.85-T*w*1.76)
   v=petal(.182,0,0,[156,86,14])
   petal(.57,-.176,.059,tone*.81);petal(.58,0,-.016,tone*.93);petal(.57,.176,.068,tone*.88)
   petal(.91,-.139,.038,tone);petal(.991,0,.008,tone*1.022);petal(.93,.151,.05,tone)
   F.extend([(v+x,v+y,v+z) for x,y,z in [(0,1,2),(0,2,3),(1,4,2),(2,4,5),(2,5,6),(2,6,3)]])
  groups['Wild'].append((np.asarray(V),np.asarray(F).ravel(),np.asarray(flowerNormals),np.asarray(C)))
g=dict(asset=dict(version='2.0',generator='Thong Viet V3.1 / LOD 1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
for name,parts in groups.items():
 v,f,n,c=zip(*parts);p=np.concatenate(v)
 i=len(g['nodes']);g['scenes'][0]['nodes'].append(i)
 g['nodes'].append(dict(mesh=i,name=name))
 off=np.cumsum([0]+list(map(len,v)))
 faces=np.concatenate([a+b for a,b in zip(f,off)]).reshape(-1,3)
 # ConvexHull simplices and grass blades can be listed in either winding.
 a,b,d=p.astype(np.float32)[faces].transpose(1,0,2)
 dot=(np.cross(b-a,d-a)*np.concatenate(n).astype(np.float32)[faces].mean(1)).sum(1)
 flip=dot<0
 faces[flip]=faces[flip][:,[0,2,1]]
 index=acc(faces.ravel(),'<u4','SCALAR',5125)
 attrs=dict(POSITION=acc(p,'<f4','VEC3',5126,bounds=True),NORMAL=acc(np.concatenate(n),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((np.concatenate(c),np.full(len(p),255))),'u1','VEC4',5121,True))
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=i)]))
# Reuse the same five complete meshes and material sets for the 7 positions.
trees=[]
for slug in ids:
 raw=Path('patch/thu-vien-3d/tep/'+slug+'-lod1.glb').read_bytes()
 n=struct.unpack_from('<I',raw,12)[0]
 tree=json.loads(raw[20:20+n])
 while len(data)%4:data.append(0)
 shift=len(data);data.extend(raw[28+n:])
 offsets={k:len(g.setdefault(k,[])) for k in ('bufferViews','accessors','materials','meshes','textures','images')}
 for view in tree['bufferViews']:view['byteOffset']+=shift
 for a in tree['accessors']:a['bufferView']+=offsets['bufferViews']
 for tex in tree['textures']:tex['source']+=offsets['images']
 for img in tree['images']:img['bufferView']+=offsets['bufferViews']
 for mat in tree['materials']:
  mat['name']=slug+' '+mat['name']
  if 'normalTexture' in mat:mat['normalTexture']['index']+=offsets['textures']
  for key,v in mat['pbrMetallicRoughness'].items():
   if key.endswith('Texture'):v['index']+=offsets['textures']
 for m in tree['meshes']:
  for p in m['primitives']:
   p['indices']+=offsets['accessors'];p['material']+=offsets['materials']
   for k in p['attributes']:p['attributes'][k]+=offsets['accessors']
 for k in offsets:g[k].extend(tree[k])
 trees.append(list(range(offsets['meshes'],len(g['meshes']))))
for j,(i,x,z,scale,ang) in enumerate(places):
 node=len(g['nodes'])
 g['scenes'][0]['nodes'].append(node)
 g['nodes'].append(dict(name=ids[i]+' '+str(j),translation=[x,relief(x,z)-.036,z],scale=[scale]*3,rotation=[0,-sin(ang/2),0,cos(ang/2)],children=[node+1+k for k in range(len(trees[i]))]))
 g['nodes'].extend(dict(mesh=m,name=g['meshes'][m]['name']) for m in trees[i])
while len(data)%4:data.append(0)
g['extras']=dict(lod=1,revision='3.1',pines=len(places))
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
Path('Doi-thong-V3.1.glb').write_bytes(glb)
print(len(places),len(glb))
