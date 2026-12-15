from pathlib import Path
import json,numpy as np,struct
from math import *
from scipy.ndimage import gaussian_filter
from collections import defaultdict
ids=['phuong-non','phuong-tan-xanh','phuong-do']
places=[(2,-9.65,-4.18,.807,-.19),(0,-9.94,4.9,1.12,-.72),(1,6.18,-5.12,.827,.21),(0,12.,2.8,.94,.66),(2,-2.65,6.25,.674,-.42),(0,7.55,6.01,1.16,-.41)]
land=.827
def relief(x,z):return 1.25-.064*z+.65*np.sin(.267*x+.129*z)+.53*np.cos(.374*z)-.29*np.sin(.19*x-.344*z)
rng=np.random.default_rng(331)
groups=defaultdict(list)
leafUV=[]
for i,x,z,scale,ang in places:
 raw=Path('patch/thu-vien-3d/tep/'+ids[i]+'-lod1.glb').read_bytes()
 size=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+size]);data=raw[size+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 M=np.array([[cos(ang),0,sin(ang)],[0,1,0],[-sin(ang),0,cos(ang)]])
 gain=rng.uniform(.86,1.119)*np.array([rng.uniform(.85,1.15),1,rng.uniform(.87,1.11)])
 for mesh in g['meshes']:
  p=mesh['primitives'][0];idx=read(p['indices']).ravel()
  v,n,c=[read(p['attributes'][key]) for key in ['POSITION','NORMAL','COLOR_0']]
  if mesh['name']=='Leaves':leafUV.append(read(p['attributes']['TEXCOORD_0']))
  groups[mesh['name']].append((v@M*scale+land*np.array([x,relief(x,z),z]),idx,n@M,np.clip(c[:,:3]*gain,0,255)))
N=219
z,x=np.mgrid[-31:31:complex(N),-31:31:complex(N)]
def noise(r):
 a=gaussian_filter(rng.normal(size=x.shape),r)
 return a/a.std()
path=abs(x-3.4*np.sin(z*.251+.431)-.27*np.cos(.81*z)-.16*noise(4))
grass=np.clip((path-.72+.23*noise(2.)+.093*noise(.56))/.91,0,1)
ao=np.ones_like(grass)
height=relief(x,z)+.061*noise(3.7)*grass+.022*noise(.84)
for _,a,b,sc,_ in places:
 r=((x-a)**2+(z-b)**2)/sc**2
 height+=(relief(a,b)-height)*np.exp(-r*r*.046)
 ao*=1-.614*np.exp(-r*.752)-.21*np.exp(-r*.076)
 grass*=1-.73*np.exp(-r*.295)
height+=.014
tint=np.clip(.91+.13*noise(7)+.104*noise(1.22)+.086*noise(.49),.42,1.17)*ao
soil=np.array([157,83,42])
meadow=np.array([36,62,19])+np.array([12,9,3])*noise(10)[:,:,None]
color=np.clip((soil+(meadow-soil)*grass[:,:,None])*tint[:,:,None],3,220)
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
groups['Grass'].append((V*land,np.arange(len(V)),np.repeat(normals[I],6,axis=0),t))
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
  V=off[hull.simplices].reshape(-1,3)+[rx,relief(rx,rz)-size*.21,rz]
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
src=g
g=dict(asset=dict(version='2.0',generator='Phuong Vi V1 / LOD 1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
im=src['bufferViews'][src['images'][0]['bufferView']]
atlas=data[im.get('byteOffset',0):im.get('byteOffset',0)+im['byteLength']]
data=bytearray(atlas)
g['images']=[dict(bufferView=0,mimeType='image/png')]
g['textures']=[dict(source=0)]
g['bufferViews'].append(dict(buffer=0,byteOffset=0,byteLength=len(data)))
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
 if name in ("Ground","Stone","Wild"):p=p*land
 i=len(g['nodes']);g['scenes'][0]['nodes'].append(i)
 g['nodes'].append(dict(mesh=i,name=name))
 off=np.cumsum([0]+list(map(len,v)))
 index=acc(np.concatenate([a+b for a,b in zip(f,off)]),'<u4','SCALAR',5125)
 attrs=dict(POSITION=acc(p,'<f4','VEC3',5126,bounds=True),NORMAL=acc(np.concatenate(n),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((np.clip(np.concatenate(c),0,255),np.full(len(p),255))),'u1','VEC4',5121,True))
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if name=='Leaves':
  attrs['TEXCOORD_0']=acc(np.vstack(leafUV),'<f4','VEC2',5126)
  g['materials'][i]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
  g['materials'][i].update(alphaMode='MASK',alphaCutoff=.32)
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=i)]))
while len(data)%4:data.append(0)
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
Path('Hang-phuong-V1.glb').write_bytes(glb)
print(len(places),len(glb))
