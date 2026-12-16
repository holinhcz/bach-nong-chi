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
V=np.stack([P-D*.05,P+D*.05,P+H*(.57*D+[0,1,0]),P-D*.16,P+H*(-.78*D+[0,.81,0]),P+D*.11],1).reshape(-1,3)
t=np.repeat(color.reshape(-1,3)[I],6,axis=0)*np.tile([.5,.7,1.88,.74,1.64,.61],len(I))[:,None]
groups['Grass'].append((V,np.arange(len(V)),np.repeat(normals[I],6,axis=0),t))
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
  V=[[rx-.019,h,rz],[rx+.019,h,rz],[rx,top,rz]]
  C=[[47,68,21],[61,83,37],[107,126,24]]
  for k in range(6):
   a=k*tau/6
   V.extend([[rx,top,rz],[rx+cos(a+.39)*r,top+.03,rz+sin(a+.39)*r],[rx+cos(a-.39)*r,top+.03,rz+sin(a-.39)*r]])
   C.extend([[194,71,12],[243,171,26],[238,132,15]])
  groups['Wild'].append((np.asarray(V),np.arange(len(V)),np.tile([0.,1.,0.],(len(V),1)),np.asarray(C)))
g=dict(asset=dict(version='2.0',generator='Thong Viet V3 / LOD 1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
g['extras']=dict(lod=1,revision=3,pines=len(places))
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
Path('Doi-thong-V3.glb').write_bytes(glb)
print(len(places),len(glb))
