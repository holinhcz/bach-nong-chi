"""Geology. All surfaces are built in mm, Z up. GLBs are metres, Y up."""
from pathlib import Path
from material import bake
from mesh import model
from catalog import rows,slug,zones
import sys,struct,json,ctypes as ct
from scipy.spatial import cKDTree
import numpy as np
from numpy import sin,cos,pi,exp,sqrt
OUT=Path(__file__).resolve().parents[2]/'tep'
def vec(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def unit(p):return p/np.maximum(1.e-16,np.linalg.norm(p,axis=-1,keepdims=True))
def rgb(h):return (np.array([h>>16,h>>8&255,h&255])/255.)**2.2
def mix(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def clip(t):return np.clip(t,0.,1.)
def phase(x,y):
 return .4*sin(.53*x+.49*y)+.28*cos(.82*y-.79*x)+.21*sin(1.36*x+sin(2*y))+.11*sin(3.2*y+2.1*x)
class Model:
 def __init__(self,n):
  self.k=n;self.lod=0
  self.stem=slug(*divmod(n,3))
 def build(self,p,f,groups,lib):
  self.group=groups
  self.p=p;self.f=f
  a,b,c=p[f].transpose(1,0,2);fn=unit(np.cross(b-a,c-a))
  normals=np.zeros_like(p)
  for j in range(3):np.add.at(normals,f[:,j],fn)
  N=unit(normals);self.N=N
  k,j=divmod(self.k,3)
  self.title=rows[k][0]+' · '+rows[k][3].split('|')[j]
  self.dims=np.ptp(p,axis=0)
  self.coord=p*1500/self.dims[0]
  x,y,z=self.coord.T
  # Ambient occlusion from neighbouring surface points in the positive hemisphere.
  tree=cKDTree(self.coord)
  shade=np.zeros(len(p))
  for start in range(0,len(p),1600):
   q=self.coord[start:start+1600]
   _,ids=tree.query(q,k=51)
   v=self.coord[ids[:,1:]]-q[:,None]
   dot=(v*N[start:start+1600,None,:]).sum(2)
   shade[start:start+1600]=np.maximum(dot/(np.linalg.norm(v,axis=2)+.01),0).mean(1)
  ao=np.maximum(.17,exp(-4.36*shade))
  light,dark=[rgb(int(t,16)) for t in rows[k][2].split()]
  cloud=phase(.011*x+.021*z+.571*self.k,.014*y-.007*z)
  grit=phase(.129*x+.177*z,.093*y-.146*x)
  high=z/z.max()
  ratio=clip(.51+.43*cloud+.22*grit+.16*N[:,2])
  color=mix(dark,light,ratio)
  if groups.max() and k not in (45,47):
   rng=np.random.default_rng(self.k)
   palette=[0x898c82,0xae9176,0x807873,0x706561,0x674937,0x606663,0x575456,0xbaa686,0x7a7974]
   base=np.array([rgb(h) for h in palette])[rng.integers(0,len(palette),groups.max()+1)]
   color=mix(color,base[groups],.83 if k in (11,18,40) else .19 if k in (7,43) else .42)
  if k in (36,39):
   hue=[[0xeae6de,0x986cc6,0x8d807a],[0x8657ac,0xece8e2,0xe2aa4c]][int(k==39)][j]
   coverage=clip((high-.15)*6) if k==36 else clip((.415-np.sqrt((x/1510-.063*(j-1))**2+(.563-high)**2))*18)*clip((-y+435)/184)
   color=mix(color,rgb(hue)*(.6+.41*high+.19*grit)[:,None],coverage)
  if k==37:
   color*=np.array([[1,1,1],[.37,.78,.59],[1,.76,.46]])[j]
  if k==15:color=mix(color,rgb(0xe4dbc4),clip((high-.74)*5.5))
  if k in (8,9,10,12,13,14,15,19,32,33):
   bio=clip((.61*cloud+.64*shade+.19*grit-.18)*2.3)*clip(1.3-high*1.4)
   color=mix(color,rgb(0x4e592d),bio*.7)
  if k not in (28,30):ao*=.52+.48*clip(high*5.6)
  color*=ao[:,None]
  self.mask=vec(high,shade,ratio)
  self.parts={'Rock':[(p,f,color)]}
  self.maps=bake(self,lib)
 def write(self):
  data=bytearray()
  g={'asset':{'version':'2.0','generator':getattr(self,'generator','Bach Nong Chi / Dia chat 2')},'scene':0,'scenes':[{'nodes':[]}],
     'meshes':[],'nodes':[],'materials':[],'bufferViews':[],'accessors':[],
     'extras':{'form':self.stem,'title':self.title,'level':0,'dimensions':(self.dims/1000).tolist(),'zone':self.zone if hasattr(self,'zone') else zones[self.k//12]}}
  def push(a,typ,kind,idx=False,position=False):
   while len(data)%4:data.append(0)
   v=len(g['bufferViews'])
   g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes,target=34963 if idx else 34962))
   data.extend(a.tobytes())
   att=dict(bufferView=v,componentType=typ,count=len(a),type=kind)
   if typ==5121:att['normalized']=True
   if position:att.update(min=a.min(0).tolist(),max=a.max(0).tolist())
   g['accessors'].append(att)
   return len(g['accessors'])-1
  remap,triangles,uv,tangent,maps=self.maps
  g['images']=[];g['textures']=[]
  for label,image in zip(('Vân đá','Độ nổi','Độ nhám'),maps):
   while len(data)%4:data.append(0)
   view=len(g['bufferViews'])
   g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(image)))
   data.extend(image)
   g['textures'].append(dict(source=len(g['images'])))
   g['images'].append(dict(bufferView=view,mimeType='image/jpeg',name=self.stem+' · '+label))
  total=0
  # Split the shared atlas by shell so each river stone can be moved alone.
  for label,pieces in self.parts.items():
   copies=int(self.group.max())+1 if label=='Rock' else 1
   for j in range(copies):
    name=label if copies==1 else 'Pebble%02d'%(j+1)
    total+=self.mesh(g,label,name,j,pieces,push)
  while len(data)%4:data.append(0)
  g['buffers']=[dict(byteLength=len(data))]
  h=json.dumps(g,separators=(',',':')).encode()
  h+=b' '*(-len(h)%4)
  out=OUT/(self.stem+'.glb')
  out.write_bytes(struct.pack('<4s3I4s',b'glTF',2,len(h)+len(data)+28,len(h),b'JSON')+h+struct.pack('<I4s',len(data),b'BIN\0')+data)
  print(out.name,total,len(data),flush=True)
 def mesh(self,g,label,name,part,pieces,push):
   remap,triangles,uv,tangent,_=self.maps
   p=np.vstack([t[0] for t in pieces])[:,[0,2,1]]*[.001,.001,-.001]
   ptr=np.cumsum([0]+[len(t[0]) for t in pieces])
   f=np.vstack([t[1]+start for t,start in zip(pieces,ptr)])
   c=np.vstack([t[2] for t in pieces])
   norm=np.zeros_like(p)
   a,b,d=p[f].transpose(1,0,2)
   fn=unit(np.cross(b-a,d-a))
   for j in range(3):np.add.at(norm,f[:,j],fn)
   if label=='Rock':
    take=self.group[remap]==part
    f=triangles[take[triangles[:,0]]]
    f=(np.cumsum(take)-1)[f]
    remap=remap[take];uv=uv[take];tangent=tangent[take]
    p,c,norm=p[remap],c[remap],norm[remap]
   rgba=np.column_stack((c,np.ones(len(c))))
   attrs={'POSITION':push(p.astype('<f4'),5126,'VEC3',position=True),'NORMAL':push(unit(norm).astype('<f4'),5126,'VEC3'),
          'COLOR_0':push(np.clip(np.rint(rgba*255),0,255).astype('u1'),5121,'VEC4')}
   if label=='Rock':
    attrs['TEXCOORD_0']=push(uv.astype('<f4'),5126,'VEC2')
    attrs['TANGENT']=push((tangent[:,[0,2,1,3]]*[1,1,-1,1]).astype('<f4'),5126,'VEC4')
   small=len(p)<65535
   idx=push(f.flatten().astype('<u2' if small else '<u4'),5123 if small else 5125,'SCALAR',True)
   i=len(g['meshes'])
   g['scenes'][0]['nodes'].append(i)
   g['nodes'].append(dict(name=name,mesh=i))
   g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=idx,material=i)]))
   g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=1 if self.k==116 else 0,roughnessFactor=.73)))
   if label=='Rock':
    g['materials'][-1]['pbrMetallicRoughness'].update(baseColorTexture=dict(index=0),roughnessFactor=1.,metallicRoughnessTexture=dict(index=2))
    g['materials'][-1]['normalTexture']=dict(index=1,scale=1.0)
   return len(f)
if __name__=='__main__':
 import os,subprocess,tempfile
 with tempfile.TemporaryDirectory() as temp:
  shared=Path(temp)/'field.so'
  subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17','-shared','-fPIC',str(Path(__file__).with_name('surface.cpp')),'-o',str(shared)],check=True)
  lib=ct.CDLL(str(shared));lib.erode.restype=None
  for n in list(map(int,sys.argv[1:])) or range(144):
   m=Model(n)
   m.build(*model(*divmod(n,3),lib),lib)
   m.write()
