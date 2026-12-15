from pathlib import Path
import json,numpy as np,struct
from math import *
from scipy.ndimage import gaussian_filter
from collections import defaultdict
ids=['cau-non','cau-truong-thanh','cau-sai-qua','cau-gia','cau-moc-cum']
# Side plantings flank the open entrance of the court.
places=[(4,-12.25,1.1,.91,.62),(1,-8.4,1.19,.805,1.25),(0,-5.9,2.1,.84,-.98),(2,-3.66,1.16,.935,.22),(3,3.72,1.18,.87,.08),(1,8.41,1.22,.99,-1.335),(4,12.46,1.49,.82,-.65)]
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
N=271
z,x=np.mgrid[-24:24:complex(N),-24:24:complex(N)]
def noise(r):
 a=gaussian_filter(rng.normal(size=x.shape),r)
 return a/a.std()
d=abs(x)+.24*noise(2.)+.1*noise(.56)
grass=np.clip((d-1.47+.27*noise(4))/.93,0,1)*np.clip(z*4,0,1)
grass*=np.clip(.51*abs(z-6.12-.36*np.sin(.47*x))-.39+.12*noise(6),0,1)
ao=np.ones_like(grass)
for _,a,b,sc,_ in places:
 r=((x-a)**2+(z-b)**2)/sc**2
 ao*=1-.74*np.exp(-r*.821)-.19*np.exp(-r*.098)
 grass*=1-.75*np.exp(-r*.25)
height=.018*noise(2.5)*grass-.018
tint=np.clip(.86+.13*noise(6)+.08*noise(1.2)+.09*noise(.2),.41,1.2)*ao
soil=np.array([111,67,33])
meadow=np.array([48,74,18])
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
# Terracotta village courtyard, verge, stone stairs and a shaded timber veranda.
def face(verts,col):
 verts=np.asarray(verts,dtype=float)
 normal=np.cross(verts[1]-verts[0],verts[2]-verts[0])
 normal=normal/np.linalg.norm(normal)
 groups['Stone'].append((verts,np.array([0,1,2,2,3,0]),np.tile(normal,(4,1)),np.tile(col,(4,1))))
def cuboid(x,y,z,w,h,l,col):
 V=np.array([[x+i*w*.5,y+j*h*.5,z+k*l*.5] for i in [-1,1] for j in [-1,1] for k in [-1,1]])
 for idx,scale in [([2,3,7,6],1),([3,1,5,7],.74),([0,2,6,4],.8),([0,1,3,2],.68),([4,6,7,5],.63),([1,0,4,5],.5)]:
  face(V[idx],np.array(col)*scale)
for i in range(-29,30):
 for j in range(16):
  px=i*.534
  pz=-.48-j*.534
  edge=1-.42*exp(-j*.5)-.5*exp(-abs(j-15)*.38)
  top=rng.uniform(.028,.038)
  cuboid(px,top-.06,pz,.523,.12,.521,np.array([126.,54.,26.])*rng.uniform(.78,1.16)*edge)
 if abs(i)<3:
  for j in range(24):
   cuboid(px,.003,.054+j*.534,.523,.083,.523,np.array([122.,76.,41.])*rng.uniform(.79,1.12))
 else:
  cuboid(px,.05,-.228,.525,.17,.24,[63,61,46])
for i in range(-15,16):
 for j in range(3):
  cuboid(i*1.04,.13+j*.176,-7.54-j*.37,1.035,.198,.386,np.array([102,95,75])*rng.uniform(.77,1))
cuboid(0,.29,-10.2,32,.59,3.09,[74,64,50])
cuboid(0,2.07,-11.36,32,3,.21,[36,13,6])
for i in range(-6,7):
 a=i*2.56
 cuboid(a,.73,-8.89,.58,.24,.58,[98,94,81])
 cuboid(a,.91,-8.89,.418,.173,.418,[79,70,46])
 cuboid(a,2.4,-8.89,.296,2.92,.296,[51,16,6])
 for t in [-1,1]:
  cuboid(a+t*.27,3.33,-8.89,.41,.212,.304,[84,30,12])
cuboid(0,3.61,-8.89,32,.305,.34,[75,27,9])
for j in range(15):
 d=j*.334
 for k in range(-31,32):
  a=k*.524
  b=3.77+.32*d+.036*d*d
  c=np.array([72,25,11])*rng.uniform(.8,1.24)
  for t in [0.,.27]:
   x0=a+t
   z0=-7.71-d
   face([(x0,b,z0),(x0+.263,b,z0),(x0+.263,b+.142+.023*d,z0-.36),(x0,b+.142+.023*d,z0-.36)],c)
   face([(x0,b,z0),(x0,b-.051,z0),(x0+.263,b-.051,z0),(x0+.263,b,z0)],c*.32)
   face([(x0,b,z0),(x0+.062,b+.043,z0),(x0+.062,b+.18+.023*d,z0-.36),(x0,b+.142+.023*d,z0-.36)],c*1.16)

g=dict(asset=dict(version='2.0',generator='Cau Viet V3 / LOD 1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
data=bytearray()
source=Path('areca.py').read_text()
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
Path('San-lang-Cau-V3.glb').write_bytes(glb)
print(len(places),len(glb))
