"""Replace only the Ivy blade primitive of the published near Đa rừng model."""
import struct,json,pathlib,sys,io,copy
import numpy as np
from scipy.interpolate import PchipInterpolator
from PIL import Image
src,dst=map(pathlib.Path,sys.argv[1:3])
def read(d):
 n=struct.unpack_from('<I',d,12)[0];return json.loads(d[20:20+n]),bytearray(d[28+n:])
g,b=read(src.read_bytes()); original=bytes(b)
p=next(m['primitives'][0] for m in g['meshes'] if m['name']=='Ivy')
old=copy.deepcopy(p)
def arr(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 return np.frombuffer(original,{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']],v['byteOffset']).copy()
def view(raw):
 while len(b)%4:b.append(0)
 i=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(raw)));b.extend(raw);return i
def acc(x,t,c,normalized=False,bounds=False):
 a=dict(bufferView=view(np.ascontiguousarray(x).tobytes()),componentType=c,count=len(x),type=t)
 if normalized:a['normalized']=True
 if bounds:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
 g['accessors'].append(a);return len(g['accessors'])-1
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
P=arr(p['attributes']['POSITION']).reshape(-1,7,3)
N0=arr(p['attributes']['NORMAL']).reshape(-1,7,3).mean(1)
C=arr(p['attributes']['COLOR_0']).reshape(-1,7,4)
assert len(P)==228
t=np.array([0,.033,.071,.115,.166,.224,.285,.35,.421,.499,.58,.661,.739,.811,.875,.927,.967,1.])
shape=PchipInterpolator([0,.039,.105,.22,.355,.54,.70,.84,.946,1],[0,.17,.60,.91,1,.89,.69,.43,.19,0])(t)
axis=P[:,3]-P[:,0];length=np.linalg.norm(axis,axis=1)
lateral=(P[:,5]-P[:,1])*.50
lateral=lateral-(lateral*unit(axis)).sum(1)[:,None]*unit(axis)
W=np.linalg.norm(lateral,axis=1)
up=unit(np.cross(unit(axis),unit(lateral)))
up*=np.where((up*N0).sum(1)<0,-1,1)[:,None]
way=np.array([-1,-.52,0,.52,1.])
verts=[];norms=[];cols=[];uv=[];faces=[]
ym=.31*np.sin(np.arange(len(P))*2.47)
for k in range(len(P)):
 offset=len(verts); coords=[(0,0),*[(i,j) for i in range(1,len(t)-1) for j in way],(len(t)-1,0)]
 for i,s in coords:
  z=t[i]; a=shape[i]*s*(1+.09*s*ym[k])
  cp=P[k,0]+z*axis[k]+a*lateral[k]+up[k]*W[k]*(.29*np.sin(np.pi*z)*(1-.67*s*s)+ym[k]*a*z*.19)
  if i==0: cp=P[k,0]
  elif i==len(t)-1: cp=P[k,3]
  verts.append(cp)
  norms.append(unit(up[k]+.21*s*shape[i]*unit(lateral[k])+.13*(z-.50)*unit(axis[k])))
  rgba=C[k,3].astype(float)
  rgba[:3]*=(.75+.22*np.sin(np.pi*z)+.11*z)*(1+.08*ym[k]-.068*s)
  cols.append(np.clip(np.rint(rgba),0,255).astype('u1'))
  uv.append((.5+a*.442,.035+.93*z))
 local=[]
 for j in range(4):local.append((0,2+j,1+j))
 for row in range(len(t)-3):
  for j in range(4):
   i=1+row*5+j;local.extend([(i,i+1,i+6),(i,i+6,i+5)])
 end=len(coords)-1
 for j in range(4):local.append((end,end-5+j,end-4+j))
 # Orient consistently with the upper side. All surfaces remain double-sided.
 f=np.asarray(local);v=np.array(verts[offset:])
 cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
 if np.median(cross@up[k])<0:f=f[:,[0,2,1]]
 assert (np.linalg.norm(cross,axis=1)>1e-8).all()
 faces.extend(f+offset)
V=np.asarray(verts,dtype='<f4');np.testing.assert_array_equal(V.reshape(len(P),-1,3)[:,0],P[:,0])
np.testing.assert_array_equal(V.reshape(len(P),-1,3)[:,-1],P[:,3])
p['attributes']={'POSITION':acc(V,'VEC3',5126,bounds=True),'NORMAL':acc(np.asarray(norms,dtype='<f4'),'VEC3',5126),'COLOR_0':acc(np.asarray(cols,dtype='u1'),'VEC4',5121,True),'TEXCOORD_0':acc(np.asarray(uv,dtype='<f4'),'VEC2',5126)}
p['indices']=acc(np.asarray(faces,dtype='<u2').ravel(),'SCALAR',5123)
# Atlas follows the ivy blade chart, with a fine midrib, 7 angled lateral veins and satin grain.
yy,xx=np.mgrid[:512,:512]/511
s=(xx-.5)/.442;v=(yy-.035)/.93;zz=np.clip(v,0,1);q=abs(s); fade=np.clip(zz*15,0,1)*np.clip((1-zz)*10,0,1)
mt=.021+.025*(1-zz)
a=218+fade*(27*np.exp(-(s/mt)**2)-22*np.exp(-((q-mt)/.020)**2))+4.7*np.sin(zz*37+s*6)*np.sin(zz*19-s*11)
for j in range(7):
 y=.17+j*.092+np.where(s<0,.010,0)
 d=v-y-(.19+.041*j/6)*q-.055*q*q
 arm=np.clip(q*11,0,1)*np.clip((.94-q)*9,0,1)
 a+=arm*(24*np.exp(-(d/.012)**2)-20*np.exp(-((d+.019)/.011)**2))
 a+=arm*4*np.exp(-((d-.031+.048*q)/.006)**2)
a+=np.random.default_rng(738201).normal(0,1.5,a.shape)
atlas=io.BytesIO();Image.fromarray(np.uint8(np.clip(a,0,255))).save(atlas,format='PNG',optimize=True)
i=len(g['images']);g['images'].append(dict(name='Mặt và gân lá dây leo',mimeType='image/png',bufferView=view(atlas.getvalue())))
tx=len(g['textures']);g['textures'].append(dict(source=i))
g['materials'][p['material']]['pbrMetallicRoughness'].update(baseColorTexture=dict(index=tx),roughnessFactor=.78)
g['asset']['generator']='Lac Viet / Ficus V8 + Ivy'
while len(b)%4:b.append(0)
assert original==bytes(b[:len(original)])
def save(meta,bin,path):
 meta['buffers']=[dict(byteLength=len(bin))]
 h=json.dumps(meta,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
 path.write_bytes(struct.pack('<4s4I',b'glTF',2,len(h)+len(bin)+28,len(h),0x4e4f534a)+h+struct.pack('<2I',len(bin),0x004e4942)+bin)
save(g,b,dst)
# Standalone Ivy object, for replacing the one object in the existing .blend without touching anything else.
mini=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='Ivy')],meshes=[dict(name='Ivy',primitives=[])],materials=[copy.deepcopy(g['materials'][p['material']])],accessors=[],bufferViews=[],textures=[dict(source=0)],images=[],buffers=[])
buf=bytearray()
def mini_view(i):
 v=g['bufferViews'][i];start=v['byteOffset']
 while len(buf)%4:buf.append(0)
 n=len(mini['bufferViews']);mini['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v['byteLength']));buf.extend(b[start:start+v['byteLength']]);return n
def mini_acc(i):
 a=copy.deepcopy(g['accessors'][i]);a['bufferView']=mini_view(a['bufferView'])
 mini['accessors'].append(a);return len(mini['accessors'])-1
mini['meshes'][0]['primitives'].append(dict(attributes={k:mini_acc(v) for k,v in p['attributes'].items()},indices=mini_acc(p['indices']),material=0))
mini['images'].append(dict(g['images'][i],bufferView=mini_view(g['images'][i]['bufferView'])))
mini['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']=0
while len(buf)%4:buf.append(0)
save(mini,buf,dst.with_name('ivy-only.glb'))
print(f'{len(P)} blades, 7 → {len(coords)} vertices per blade; base and tip positions unchanged')
