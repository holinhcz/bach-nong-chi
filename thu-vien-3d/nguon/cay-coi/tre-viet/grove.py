from pathlib import Path
import json,numpy as np,struct
from math import *
from scipy.ndimage import gaussian_filter
from collections import defaultdict
ids=['tre-lang','tre-gai','tre-rung','tre-ven-song','tre-gia-kho']
# Coordinates in metres, arching around a clearing
places=[(2,-14,-7,.94,1),(0,-9,-6,.83,2.2),(2,-4,-10,.92,-.8),(2,1.4,-9,.72,1.7),(0,5.3,-7.4,.8,4.6),(4,-3.3,-4.1,.87,.6),(1,-11,-1,.95,2.6),(3,-7.9,2.2,.88,.43),(0,11,-5.4,.82,3.5),(1,14.3,-1,.97,1.6),(2,8.3,-.2,.87,3.7),(4,13.6,4.3,.68,2.1),(3,8.6,5.9,.91,3.27),(0,-13,6.9,1.,.63),(1,-9,9,.68,4.6),(0,-4.7,9,.8,1.9),(2,-15,13,.82,2.1),(1,14,11,1.03,.5),(3,9,12,.67,3.5)]
rng=np.random.default_rng(331)
groups=defaultdict(list)
for i,x,z,scale,ang in places:
 raw=Path('patch/thu-vien-3d/tep/'+ids[i]+'-lod1.glb').read_bytes()
 size=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+size]);data=raw[size+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 M=np.array([[cos(ang),0,sin(ang)],[0,1,0],[-sin(ang),0,cos(ang)]])
 gain=rng.uniform(.83,1.1)*np.array([rng.uniform(.9,1.12),1,rng.uniform(.87,1.11)])
 for mesh in g['meshes']:
  p=mesh['primitives'][0];idx=read(p['indices']).ravel()
  v,n,c=[read(p['attributes'][key]) for key in ['POSITION','NORMAL','COLOR_0']]
  groups[mesh['name']].append((v@M*scale+[x,0,z],idx,n@M,np.clip(c[:,:3]*gain,0,255)))
N=321
z,x=np.mgrid[-24:24:complex(N),-24:24:complex(N)]
def noise(r):
 a=gaussian_filter(rng.normal(size=x.shape),r)
 return a/a.std()
d=abs(x-1.55-1.93*np.sin(z*.33)-.67*np.sin(z*.68))+.19*noise(2.)+.09*noise(.56)
grass=np.clip((d-.86+.33*noise(4))/1.65,0,1)
ao=np.ones_like(grass)
for _,a,b,sc,_ in places:
 r=((x-a)**2+(z-b)**2)/sc**2
 ao*=1-.78*np.exp(-r*.265)-.16*np.exp(-r*.023)
 grass*=1-.75*np.exp(-r*.25)
height=.022*noise(2.5)*grass-.03
tint=np.clip(.86+.13*noise(6)+.08*noise(1.2)+.09*noise(.2),.41,1.2)*ao
soil=np.array([128,78,35])
meadow=np.array([56,82,20])
color=(soil+(meadow-soil)*grass[:,:,None])*tint[:,:,None]
points=np.stack([x,height,z],axis=-1).reshape(-1,3)
dz,dx=np.gradient(height,.15)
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
g=dict(asset=dict(version='2.0',generator='Tre Viet V3 / LOD 1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
data=bytearray()
source=Path('bamboo.py').read_text()
exec(source[source.index('def acc('):source.index('from scipy.ndimage')])
for name,parts in groups.items():
 v,f,n,c=zip(*parts);p=np.concatenate(v)
 i=len(g['nodes']);g['scenes'][0]['nodes'].append(i)
 g['nodes'].append(dict(mesh=i,name=name))
 off=np.cumsum([0]+list(map(len,v)))
 index=acc(np.concatenate([a+b for a,b in zip(f,off)]),'<u4','SCALAR',5125)
 attrs=dict(POSITION=acc(p,'<f4','VEC3',5126,bounds=True),NORMAL=acc(np.concatenate(n),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((np.concatenate(c),np.full(len(p),255))),'u1','VEC4',5121,True))
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=i)]))
exec(source[source.index('while len(data)%4:',source.index("print(name,len(f)")):source.index('pathlib.Path(')])
Path('Rang-tre-V3.glb').write_bytes(glb)
print(len(places),len(glb))
