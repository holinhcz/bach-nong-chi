"""Forest stones. All surfaces are built in mm, Z up. GLBs are metres, Y up."""
from pathlib import Path
from material import bake
from geometry import geometry
import sys,struct,json,ctypes as ct
from scipy.spatial import cKDTree
import numpy as np
from numpy import sin,cos,pi,exp,sqrt
OUT=Path(__file__).resolve().parents[3]/'tep'
names=['Đá tảng','Đá phiến','Đá vôi','Cuội suối']
slugs=['tang','phien','voi','cuoi']
Z=np.array([0.,0.,1.]);X=np.array([1.,0.,0.]);Y=np.array([0.,1.,0.])
def vec(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def unit(p):return p/np.maximum(1.e-16,np.linalg.norm(p,axis=-1,keepdims=True))
def rgb(h):return (np.array([h>>16,h>>8&255,h&255])/255.)**2.2
def mix(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def clip(t):return np.clip(t,0.,1.)
def phase(x,y):
 return .4*sin(.53*x+.49*y)+.28*cos(.82*y-.79*x)+.21*sin(1.36*x+sin(2*y))+.11*sin(3.2*y+2.1*x)
class Model:
 def __init__(self,k,lod):
  self.k=k;self.lod=lod;self.parts={};self.stem='da-rung-'+slugs[k]
  self.focus={}
 def add(self,key,p,f,c):
  self.parts.setdefault(key,[]).append((p.reshape(-1,3),np.asarray(f).reshape(-1,3),np.broadcast_to(c,p.shape).reshape(-1,3)))
 def surface(self,key,p,c,wrap=True,ends=False,flip=False):
  n,m=p.shape[:2]
  i=np.arange(n*m).reshape(n,m)
  a=i[:-1];b=np.roll(a,-1,axis=1)
  if not wrap:a=a[:,:-1];b=b[:,:-1]
  f=np.concatenate((vec(a,b,a+m).reshape(-1,3),vec(b,b+m,a+m).reshape(-1,3)))
  c=np.broadcast_to(c,p.shape)
  if ends:
   p=np.vstack((p.reshape(-1,3),p[[0,-1]].mean(1)))
   c=np.vstack((c.reshape(-1,3),c[[0,-1]].mean(1)))
   f=np.vstack((f,vec(i[0],n*m,np.roll(i[0],-1)),vec(i[-1],np.roll(i[-1],-1),n*m+1)))
  self.add(key,p,f[:,::-1] if flip else f,c)
 def tube(self,key,path,r,c,sides=7,fiber=0):
  v=unit(np.gradient(path,axis=0))
  a=unit(np.cross(v[0],X if abs(v[0,0])<.9 else Z))
  angles=np.arange(sides)*2*pi/sides
  rings=[]
  for d in v:
   b=unit(np.cross(d,a));a=np.cross(b,d)
   rings.append(cos(angles[:,None])*a+sin(angles[:,None])*b)
  wave=sin(angles*7+.52*sin(angles*3))+cos(angles*3)*.34
  p=path[:,None]+np.array(rings)*np.asarray(r).reshape(-1,1,1)*(1+.035*wave[None,:,None])
  color=np.asarray(c).reshape(-1,1,3)*(1+fiber*wave[None,:,None])
  self.surface(key,p,color,ends=True)
 def build(self,p,f,groups,lib,fragments=None):
  self.group=groups
  self.p=p;self.f=f
  normals=np.zeros_like(p)
  a,b,d=p[f].transpose(1,0,2);fn=unit(np.cross(b-a,d-a))
  for j in range(3):np.add.at(normals,f[:,j],fn)
  N=unit(normals);self.N=N
  self.faces=p[f];self.fn=fn;self.centers=self.faces.mean(1)
  self.area=np.linalg.norm(np.cross(b-a,d-a),axis=1)
  x,y,z=p.T;k=self.k
  # Neighbouring faces occlude skylight inside cracks and along bedding planes.
  tree=cKDTree(p)
  shadow=np.zeros(len(p))
  for i in range(0,len(p),3000):
   q=p[i:i+3000]
   _,ids=tree.query(q,k=92)
   delta=p[ids[:,1:]]-q[:,None]
   dot=(delta*N[i:i+3000,None,:]).sum(2)
   shadow[i:i+3000]=np.mean(np.maximum(dot/(np.linalg.norm(delta,axis=2)+1),0),1)
  ao=np.maximum(.13,exp(-4.9*shadow))
  rough=phase(x*.119+y*.084,z*.147-y*.072)
  bloom=phase(x*.022+y*.014,z*.026-y*.021)+.28*rough
  stain=phase(.007*x+.017*z,.011*y+.004*x)+.25*bloom
  c=mix(rgb([0x625e51,0x6b584a,0x5f6361,0x59524a][k]),rgb([0xdbd4c4,0xd5b188,0xebebd8,0xb9bcb4][k]),clip(.54+.43*stain+.26*bloom))
  # Moss grows mostly on shaded shoulders, around fissures and at damp feet.
  damp=phase(.014*x+.006*z+k,.016*y-.009*z)+.41*bloom+.13*rough
  damp+=.19*N[:,2]+.74*clip(5*shadow)+.36*clip(1-z/125)+.14*phase(x*.044,y*.03+z*.003)
  mat=clip((damp-[.53,.61,.58,1][k])*2.8)*clip((z-16)/31)*clip(.58+N[:,2]*1.4)
  if k==3:
   hues=[0x988f83,0x9b8264,0x585e61,0x918778,0xa4b0a5,0x717365,0xb5a794,0x98563a,0x605c5c,0xbcc3bd,0x946648,0xa69c84,0x525655,0x80705b]
   c=np.array([rgb(h) for h in hues])[groups]*(1.16+.33*stain+.18*bloom)[:,None]
   mat*=0
  green=mix(rgb(0x263619),rgb(0x95a346),clip(.41+.45*bloom+.2*rough))
  c=mix(c,green,mat*.85)
  c*=((.46+.54*clip(z/(49 if k==3 else 116)))*ao)[:,None]
  self.mask=vec(.28+.35*bloom+.23*stain+.51*mat,shadow,mat)
  self.mat=mat[f].mean(1)
  self.add('Rock',p,f,c)
  self.maps=bake(self,lib)
  if k!=3:self.moss()
  if fragments is None:self.chips()
  else:self.parts["Chips"]=fragments
  self.focus=dict(zip(('end','detail','base'),[
   [[45,20,537,895],[262,-277,381,739],[-255,-326,178,681]],
   [[62,32,345,1081],[58,-330,196,761],[-359,-328,149,745]],
   [[-65,0,802,813],[53,-120,408,765],[-304,-219,205,719]],
   [[-174,42,68,482],[125,154,54,428],[94,-96,50,447]]][k]))
 def chips(self):
  # Place angular fragments in small fans near the foot. Use the same
  # scatter at all distances so the ground pattern does not jump.
  from scipy.spatial import ConvexHull
  k=self.k;g=np.random.default_rng(959+k)
  hubs=[[(294,-360),(-395,-323),(-532,294),(595,0)],
        [(143,-383),(-463,-255),(588,-342),(-645,82),(450,408)],
        [(-318,-298),(168,-315),(424,143),(-450,247)],
        [(-138,-176),(46,25),(168,-26),(334,53),(-321,17),(209,-176),(-29,169)]][k]
  palette=[[0x858177,0x665f53,0xa5a198],[0x856951,0xb7936b,0x695440],
           [0x8c8d84,0x727674,0xaca99f],[0x816858,0x55514a,0xb4aa90,0x616860,0x926445]][k]
  placed=[]
  for hub in hubs:
   for i in range(90):
    if len(placed)>=[32,45,31,68][k]:break
    radius=g.uniform(5,18) if k==3 else g.uniform(8,27)
    if i<7:radius*=1.56
    center=np.array(hub)+g.normal(size=2)*([67,76,61,43][k])
    if any(np.linalg.norm(center-xy)<radius+r+1 for xy,r in placed):continue
    if abs(center[0])>[652,730,556,453][k] or abs(center[1])>[473,452,367,247][k]:continue
    # Conservative footprint at fragment height, including the ground contact.
    near=self.p[self.p[:,2]<radius*1.55+22,:2]
    if np.min(np.linalg.norm(near-center,axis=1))<radius+[24,28,24,9][k]:continue
    if sum(np.linalg.norm(xy-hub)<100 for xy,r in placed)>=([6,9,7,10][k]):break
    placed.append((center,radius))
    u=unit(g.normal(size=(32,3)))*g.uniform(.67,1,(32,1))
    angle=g.uniform(-pi,pi) if k!=3 else g.normal(-.57,.5)
    u[:,1]*=g.uniform(.42,.9)
    u[:,2]=np.maximum(-.42,u[:,2])*g.uniform(.24,.42 if k==1 else .78)
    u[:,:2]=u[:,:2]@np.array([[cos(angle),sin(angle)],[-sin(angle),cos(angle)]])
    u*=radius;u[:,:2]+=center;u[:,2]-=u[:,2].min()
    hull=ConvexHull(u)
    f=hull.simplices.copy()
    a,b,c=u[f].transpose(1,0,2)
    flip=(np.cross(b-a,c-a)*hull.equations[:,:3]).sum(1)<0
    f[flip]=f[flip,::-1]
    ids,idx=np.unique(f,return_inverse=True)
    tone=rgb(int(g.choice(palette)))*g.uniform(.74,1.1)
    self.add('Chips',u[ids],idx.reshape(-1,3),tone*(.45+.72*u[ids,2:]/u[:,2].max()))
  assert len(placed)>=10,(k,len(placed))
 def picks(self,weights,count,g):
  weights=weights*self.area
  assert weights.sum()>0
  ids=g.choice(len(weights),size=count,p=weights/weights.sum())
  p=(self.faces[ids]*g.dirichlet([2,2,2],count)[:,:,None]).sum(1)
  return p,self.fn[ids],ids
 def moss(self):
  k=self.k;lod=self.lod;g=np.random.default_rng(891+k)
  x,y,z=self.centers.T
  # Foliage rooted in the carpet. Neighbouring shoots share colour and height.
  counts=[[6200,1860,380],[3160,1110,255],[4800,1610,344]]
  count=counts[k][lod]
  w=self.mat**1.84*clip((z-17)/28)*clip((self.fn[:,2]+.4)*4)
  points,N,ids=self.picks(w,count,g)
  U=unit(np.cross(N,vec(.17,.24,.97)));V=np.cross(N,U)
  spin=g.uniform(0,2*pi,(count,1));D=U*cos(spin)+V*sin(spin);S=np.cross(N,D)
  dx,dy,dz=points.T
  patch=phase(.021*dx+dy*.018,dz*.026)
  size=g.uniform(4.5,14.5,(count,1))*(.59+.52*self.mat[ids,None]+.25*patch[:,None])*[1,1.23,1.57][lod]
  root=points-N*1.35;tip=points+size*(N*.77+.63*D+.36*Z)
  mid=points+size*(N*.49+.14*D+.12*Z);side=S*size*g.uniform(.154,.342,(count,1))
  verts=np.stack([root,mid-side,points+N*.9,mid+side,tip],1)
  faces=np.array([[0,1,2],[0,2,3],[1,4,2],[2,4,3]])+5*np.arange(count)[:,None,None]
  green=mix(rgb(0x223214),rgb(0x7e9639),clip(.39+.46*patch+g.uniform(-.31,.34,count)))
  colors=green[:,None,:]*np.array([.115,.55,.43,.71,1.15])[None,:,None]
  groups=np.arange(count)
  shoots=[verts.reshape(-1,3)];mfaces=[faces.reshape(-1,3)];tones=[colors.reshape(-1,3)]
  # Curved opposing leaf pairs on the longer shoots, rooted in the midrib.
  ids=np.flatnonzero(size[:,0]>[9.,12.,100.][lod])[::2]
  if len(ids):
   start=mid[ids];end=tip[ids]
   for j in range(4):
    base=mix(verts[ids,1 if j%2 else 3],end,.11+.185*j)
    spread=S[ids]*size[ids]*(1 if j%2 else -1)*(.34-.035*j)
    apex=base+spread+(end-start)*.34
    shoulder=(base+apex)*.5+N[ids]*size[ids]*.064
    across=D[ids]*size[ids]*.091
    leaf=np.stack([shoulder-across,shoulder+across,apex],1)
    off=sum(map(len,shoots))+3*np.arange(len(ids))
    anchor=ids*5+((1 if j%2 else 3) if j<2 else 4)
    mfaces.extend((vec(anchor,off,off+1),vec(off,off+2,off+1)))
    shoots.append(leaf.reshape(-1,3))
    tones.append((green[ids,None,:]*np.array([.79,.58,1.18])[None,:,None]).reshape(-1,3))
  owners=np.concatenate([groups.repeat(5)]+[ids.repeat(3)]*(len(shoots)-1))
  order=np.argsort(owners,kind='stable')
  tris=np.vstack(mfaces)
  tris=tris[np.argsort(owners[tris[:,0]],kind='stable')]
  self.add('Moss',np.vstack(shoots)[order],np.argsort(order)[tris],np.vstack(tones)[order])
  for j in range([85,28,9][lod]):
   i=j*3
   h=N[i]+Z*.48
   line=points[i]+np.array([-1.2,8,17,20])[:,None]*h+D[i]*np.array([0,1,3,5])[:,None]
   self.tube('Spores',line,[.45,.32,1.12,.57],rgb(0x9d652d),5)
 def write(self):
  data=bytearray()
  g={'asset':{'version':'2.0','generator':'Bach Nong Chi / Forest stones 2'},'scene':0,'scenes':[{'nodes':[]}],
     'meshes':[],'nodes':[],'materials':[],'bufferViews':[],'accessors':[],
     'extras':{'form':self.stem,'title':names[self.k],'level':self.lod,'focus':{k:list(np.array(v)[[0,2,1,3]]*[.001,.001,-.001,.001]) for k,v in self.focus.items()}}}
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
  out=OUT/(self.stem+['','-lod1','-lod2'][self.lod]+'.glb')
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
   g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.73)))
   if label=='Rock':
    g['materials'][-1]['pbrMetallicRoughness'].update(baseColorTexture=dict(index=0),roughnessFactor=1.,metallicRoughnessTexture=dict(index=2))
    g['materials'][-1]['normalTexture']=dict(index=1,scale=1.0)
   return len(f)
if __name__=='__main__':
 import os,subprocess,tempfile
 with tempfile.TemporaryDirectory() as temp:
  shared=Path(temp)/'field.so'
  subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17','-shared','-fPIC',str(Path(__file__).with_name('surface.cpp')),'-o',str(shared)],check=True)
  lib=ct.CDLL(str(shared))
  lib.volume.restype=None
  for k in list(map(int,sys.argv[1:])) or range(4):
   fragments=None
   for lod in range(3):
    model=Model(k,lod)
    model.build(*geometry(k,lod,lib),lib,fragments)
    fragments=model.parts["Chips"]
    model.write()
