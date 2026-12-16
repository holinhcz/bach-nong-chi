from pathlib import Path
import json,numpy as np,struct
from math import *
from scipy.ndimage import gaussian_filter
from collections import defaultdict
ids=['gao-non','gao-truong-thanh','gao-thang-ba','gao-co-thu','gao-linh-thieng']
places=[(3,-12.03,-7.05,.674,.52),(2,-5.6,1.,.82,-.15),(0,-10.4,2.15,.958,.07),(4,6.09,-.23,.809,.33),(1,13.37,-4.23,.66,-.89)]
rng=np.random.default_rng(331)
groups=defaultdict(list)
uv=defaultdict(list)
atlas=None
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
  if mesh['name'] in ('Leaves','Petals'):
   uv[mesh['name']].append(read(p['attributes']['TEXCOORD_0']))
   view=g['bufferViews'][g['images'][1]['bufferView']]
   image=data[view['byteOffset']:view['byteOffset']+view['byteLength']]
   if atlas is None:atlas=image
   assert image==atlas
  groups[mesh['name']].append((v@M*scale+[x,0,z],idx,n@M,np.clip(c[:,:3]*gain,0,255)))
N=317
z,x=np.mgrid[-34:34:complex(N),-34:34:complex(N)]
def noise(r):
 a=gaussian_filter(rng.normal(size=x.shape),r)
 return a/a.std()
bank=4.17+.64*np.sin(.47*x)+.29*np.cos(1.05*x)+.106*noise(1.5)+.053*noise(.6)
delta=bank-z
path=np.minimum(abs(x-.16*np.sin(.6*z)-1.14*np.clip(-z*.26,0,1)),abs(z+4.91+1.46*np.sin(.43*x)))
path=np.minimum(path,np.hypot(x-2.4,z-2.5)*.62)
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
dz,dx=np.gradient(height,68/(N-1))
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
dz,dx=np.gradient(h,68/(N-1))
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
# Wayside shrine. Low stone plinth, vermilion posts and curved tiled roof.
sx,sz=2.46,1.82
def block(x,y,z,w,h,l,c):
 cuboid(x+sx,y,z+sz,w,h,l,c)
for j in range(3):
 block(0,.05+j*.138,.21-j*.083,2.6-j*.24,.156,2.39-j*.31,[117,108,90])
block(0,1.14,-.54,1.82,1.54,.26,[149,95,45])
block(0,1.23,-.397,.98,1.31,.044,[53,25,13])
block(0,1.25,-.345,.54,.87,.05,[159,25,11])
block(0,1.25,-.304,.34,.77,.05,[207,120,37])
block(0,.63,.02,1.2,.56,.68,[105,39,18])
block(0,.948,.02,1.38,.087,.8,[170,68,20])
block(0,1.057,.218,.31,.18,.27,[198,146,54])
for i in [-1,1]:
 block(i*.84,1.14,-.21,.19,1.56,.94,[170,112,51])
 block(i*.84,.53,.58,.3,.34,.3,[131,116,82])
 block(i*.84,1.3,.58,.15,1.5,.15,[147,32,12])
 block(i*.84,1.91,.58,.31,.16,.24,[189,108,23])
 block(i*.459,1.1,.164,.067,.24,.07,[226,52,12])
block(0,1.965,.56,2.33,.189,.19,[122,28,13])
block(0,1.984,.68,.86,.266,.07,[202,133,33])
block(0,2.597,0,2.11,.115,.156,[106,70,47])
for side in (-1,1):
 def tile(u,t,h):
  return (sx+u*(1.03+.31*t),2.58-.95*t+.412*t*t+.26*u**6*(.31+t)+h,sz+side*t*1.02)
 for j in range(28):
  u=j/14-1
  for k in range(10):
   t=k*.1
   for l,r,dh,dh2 in [(u,u+.027,0,.049),(u+.027,u+1/14,.049,0)]:
    q=[tile(l,t,dh),tile(l,t+.108,dh+.014),tile(r,t+.108,dh2+.014),tile(r,t,dh2)]
    face(q if side>0 else q[::-1],np.array([155,54,19])*rng.uniform(.71,1.23))
# Floating lily pads, radially notched.
for a,b in [(-6.,7.),(-2.,5.63),(3.,9.),(10.,7.43),(-11.,10.15)]:
 for i in range(20):
  px,pz=rng.normal([a,b],[1.05,.62]);radius=rng.uniform(.11,.29)
  t=np.linspace(0,tau-.37,13)+rng.uniform(0,tau)
  v=[[px,-.323,pz]]+[[px+radius*cos(q),-.302+.011*sin(5*q),pz+radius*sin(q)] for q in t]
  idx=np.array([[0,j+2,j+1] for j in range(12)]).ravel()
  c=np.array([46,97,22])*rng.uniform(.66,1.25)
  groups['Pads'].append((np.array(v),idx,np.tile([0.,1.,0.],(14,1)),np.array([c*.49]+[c]*13)))
g=dict(asset=dict(version='2.0',generator='Gao Viet V5 / LOD 1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
data=bytearray(atlas)
g['bufferViews'].append(dict(buffer=0,byteOffset=0,byteLength=len(atlas)))
g['images']=[dict(bufferView=0,mimeType='image/png')]
g['textures']=[dict(source=0)]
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
 if name in uv:
  attrs['TEXCOORD_0']=acc(np.vstack(uv[name]),'<f4','VEC2',5126)
  g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.32)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=i)]))
while len(data)%4:data.append(0)
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
Path('Ben-gao-V5.glb').write_bytes(glb)
print(len(places),len(glb))
