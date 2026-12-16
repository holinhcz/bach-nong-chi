from pathlib import Path
import json,numpy as np,struct
from math import *
from scipy.ndimage import gaussian_filter
from collections import defaultdict
ids=['dua-non','dua-truong-thanh','dua-sai-qua','dua-gia','dua-moc-cum']
# Trees follow the high bank. The bent trunk extends out over the water.
places=[(4,-10.36,-1.86,.897,.91),(0,-7.54,2.45,1.05,-.3),(2,-3.21,.34,.856,-.19),(0,.24,-4.93,.79,.92),(3,3.95,1.85,.978,-1.96),(1,7.53,-3.31,.99,1.28),(0,9.49,2.01,1,.83)]
rng=np.random.default_rng(331)
groups=defaultdict(list)
N=225
z,x=np.mgrid[-24:24:complex(N),-24:24:complex(N)]
def noise(r):
 a=gaussian_filter(rng.normal(size=x.shape),r)
 return a/a.std()
bank=4.17+.64*np.sin(.47*x)+.29*np.cos(1.05*x)+.106*noise(1.5)+.053*noise(.6)
delta=bank-z
path=np.minimum(abs(x-.16*np.sin(.6*z)-1.14*np.clip(-z*.26,0,1)),abs(z+4.91+1.46*np.sin(.43*x)))
grass=np.clip((path-.68+.154*noise(2.)+.083*noise(.56))/.78,0,1)*np.clip((delta-.43)*1.2,0,1)
ao=np.ones_like(grass)
for _,a,b,sc,_ in places:
 r=((x-a)**2+(z-b)**2)/sc**2
 ao*=1-.74*np.exp(-r*.821)-.19*np.exp(-r*.098)
 grass*=1-.75*np.exp(-r*.25)
height=.022*noise(2.5)*grass-.022-.59*np.clip((.78-delta)/1.24,0,1)**1.52
tint=np.clip(.86+.13*noise(6)+.08*noise(1.2)+.09*noise(.2),.41,1.2)*ao
soil=np.array([153,100,52])
meadow=np.array([52,79,17])
color=(soil+(meadow-soil)*grass[:,:,None])*tint[:,:,None]
points=np.stack([x,height,z],axis=-1).reshape(-1,3)
dz,dx=np.gradient(height,48/(N-1))
normals=np.stack([-dx,np.ones_like(x),-dz],axis=-1).reshape(-1,3)
normals/=np.linalg.norm(normals,axis=1)[:,None]
index=np.arange(N*N).reshape(N,N)[:-1,:-1].reshape(-1,1)
groups['Ground'].append((points,(index+[0,N,1,N,N+1,1]).ravel(),normals,color.reshape(-1,3)))
# scattered ground tufts
I=np.flatnonzero((rng.random(x.shape)<.23*grass**2)&(abs(x)<16)&(abs(z)<18))
P=points[I]
a=rng.random(len(I))*tau
D=np.stack([np.cos(a),np.zeros_like(a),np.sin(a)],1)
H=rng.uniform(.08,.33,(len(I),1))
V=np.stack([P-D*.05,P+D*.05,P+H*(.57*D+[0,1,0]),P-D*.16,P+H*(-.78*D+[0,.81,0]),P+D*.11],1).reshape(-1,3)
t=np.repeat(color.reshape(-1,3)[I],6,axis=0)*np.tile([.5,.7,1.88,.74,1.64,.61],len(I))[:,None]
groups['Grass'].append((V,np.arange(len(V)),np.repeat(normals[I],6,axis=0),t))
# A separate rippled water surface and a shaded shoal.
h=-.389+.015*noise(1.13)+.007*np.sin(11*z+1.4*x)+.009*np.cos(15*z+2*x+noise(2))
wet=np.clip((delta+4)*.29,0,1)
water=np.stack([9+wet*22,52+wet*19,56-wet*11],axis=2)*(.9+.06*noise(3)+.045*noise(1))[:,:,None]
water*=1.-.51*np.exp(-.61*(x*x+(z-6)**2*.33))[:,:,None]
dz,dx=np.gradient(h,48/(N-1))
wn=np.stack([-dx,np.ones_like(x),-dz],axis=-1).reshape(-1,3)
wn/=np.linalg.norm(wn,axis=1)[:,None]
m=index[z[:-1,:-1].ravel()>1.]
groups['River'].append((np.stack([x,h,z],axis=2).reshape(-1,3),(m+[0,N,1,N,N+1,1]).ravel(),wn,water.reshape(-1,3)))
# Old landing made from uneven planks.
def face(verts,col):
 verts=np.asarray(verts,dtype=float)
 normal=np.cross(verts[1]-verts[0],verts[2]-verts[0])
 normal=normal/np.linalg.norm(normal)
 groups['Wood'].append((verts,np.array([0,1,2,2,3,0]),np.tile(normal,(4,1)),np.tile(col,(4,1))))
def cuboid(x,y,z,w,h,l,col):
 V=np.array([[x+i*w*.5,y+j*h*.5,z+k*l*.5] for i in [-1,1] for j in [-1,1] for k in [-1,1]])
 for idx,scale in [([2,3,7,6],1),([3,1,5,7],.74),([0,2,6,4],.8),([0,1,3,2],.68),([4,6,7,5],.63),([1,0,4,5],.5)]:
  face(V[idx],np.array(col)*scale)
for i in [-1,1]:
 for j in range(3):
  cuboid(i*.922,.032,4.07+j*2.47,.162,1.254,.17,[75,44,20])
 cuboid(i*.65,-.014,6.24,.19,.16,6.29,[49,29,13])
for j in range(24):
 col=np.array([117,66,32])*rng.uniform(.68,1.12)
 cuboid(rng.uniform(-.063,.063),.088+rng.uniform(0,.028),3.13+j*.278,rng.uniform(1.56,1.72),.097,.252,col)
# Floating lily pads, radially notched.
for a,b in [(-6.,7.),(-2.,5.63),(3.,9.),(10.,7.43),(-11.,10.15)]:
 for i in range(20):
  px,pz=rng.normal([a,b],[1.05,.62]);radius=rng.uniform(.11,.29)
  t=np.linspace(0,tau-.37,13)+rng.uniform(0,tau)
  v=[[px,-.323,pz]]+[[px+radius*cos(q),-.302+.011*sin(5*q),pz+radius*sin(q)] for q in t]
  idx=np.array([[0,j+2,j+1] for j in range(12)]).ravel()
  c=np.array([46,97,22])*rng.uniform(.66,1.25)
  groups['Pads'].append((np.array(v),idx,np.tile([0.,1.,0.],(14,1)),np.array([c*.49]+[c]*13)))
g=dict(asset=dict(version='2.0',generator='Dua Viet V9 / LOD 1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 index=acc(np.concatenate([a+b for a,b in zip(f,off)]),'<u4','SCALAR',5125)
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
 g['nodes'].append(dict(name=ids[i]+' '+str(j),translation=[x,-.021,z],scale=[scale]*3,rotation=[0,-sin(ang/2),0,cos(ang/2)],children=[node+1+k for k in range(len(trees[i]))]))
 g['nodes'].extend(dict(mesh=m,name=g['meshes'][m]['name']) for m in trees[i])
while len(data)%4:data.append(0)
g['extras']=dict(lod=1,revision=9,palms=len(places))
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
Path('Ben-dua-V9.glb').write_bytes(glb)
print(len(places),len(glb))
