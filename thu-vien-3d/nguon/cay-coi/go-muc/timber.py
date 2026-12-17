"""Decaying timber. All surfaces are built in mm, Z up. GLBs are metres, Y up."""
from pathlib import Path
from material import bake
import sys,struct,json,ctypes as ct
from scipy.spatial import cKDTree
def ptr(a):return a.ctypes.data_as(ct.c_void_p)
import numpy as np
from numpy import sin,cos,pi,exp,sqrt
OUT=Path(__file__).resolve().parents[3]/'tep'
names=['Thân gãy','Thân rỗng','Gốc mục']
slugs=['than-gay','than-rong','goc-muc']
Z=np.array([0.,0.,1.]);X=np.array([1.,0.,0.]);Y=np.array([0.,1.,0.])
def vec(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def unit(p):return p/np.maximum(1.e-16,np.linalg.norm(p,axis=-1,keepdims=True))
def radial(a):return vec(cos(a),sin(a),0.)
def rgb(h):return (np.array([h>>16,h>>8&255,h&255])/255.)**2.2
def mix(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def ramp(t,stops):
 x,c=zip(*stops)
 return np.stack([np.interp(t,x,q) for q in np.array([rgb(i) for i in c]).T],-1)
def clip(t):return np.clip(t,0.,1.)
def phase(x,y):
 return .4*sin(.53*x+.49*y)+.28*cos(.82*y-.79*x)+.21*sin(1.36*x+sin(2*y))+.11*sin(3.2*y+2.1*x)
class Model:
 def __init__(self,k,lod):
  self.k=k;self.lod=lod;self.parts={};self.stem='go-muc-'+slugs[k]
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
 def tree(self,p,f,lib):
  # Reverse FlyingEdges winding (the field has negative solid values).
  f=f[:,::-1].copy()
  self.f=f
  info=np.empty((len(p),7),np.float32)
  lib.detail(self.k,len(p),ptr(p),ptr(info))
  cls,crack,grain,hue,age,raw,limb=info.T
  p=p.astype(float);z0=p[:,2].min()
  # Small bearing patches, retaining a curved underside between them.
  h=p[:,2]-z0
  threshold=1.72 if self.k!=2 else .93
  p[:,2]=np.maximum(h-threshold,0)
  self.p=p
  normals=np.zeros_like(p)
  a,b,d=p[f].transpose(1,0,2);fn=unit(np.cross(b-a,d-a))
  for j in range(3):np.add.at(normals,f[:,j],fn)
  N=unit(normals);self.N=N
  self.faces=p[f];self.fn=fn;self.centers=self.faces.mean(1)
  self.area=np.linalg.norm(np.cross(b-a,d-a),axis=1)
  x,y,z=p.T;k=self.k
  # Ambient occlusion estimated from local concavity at two scales.
  tree=cKDTree(p)
  shadow=np.zeros(len(p))
  for i in range(0,len(p),4500):
   q=p[i:i+4500]
   _,ids=tree.query(q,k=64)
   delta=p[ids[:,1:]]-q[:,None]
   dot=(delta*N[i:i+4500,None,:]).sum(2)
   shadow[i:i+4500]=np.mean(np.maximum(dot/(np.linalg.norm(delta,axis=2)+1),0),1)
  ao=np.maximum(.19,exp(-4.6*shadow))
  dust=phase(x*.11+z*.071,y*.182-z*.034)
  scab=phase(x*.017+y*.008,z*.022+y*.018)+.34*dust
  bark=mix(rgb(0x35281d),rgb(0x816953),clip(.42+.24*grain+.32*hue+.22*scab))
  pale=mix(rgb(0x5c3922),rgb(0xbf915e),clip(.53+.36*grain+.29*dust))
  bark=mix(bark,pale,raw*.84)
  bark*=((1-.5*crack)*(.89+.15*dust))[...,None]
  lichen=clip((scab-.41)*3.4)*clip(1.27-raw)*.37
  bark=mix(bark,rgb(0xa6a58b),lichen*(1-.65*crack))
  # Discontinuous ring bands around an offset pith; the fractured relief
  # is independent of ring angle, so the two do not form radial pleats.
  dist=np.hypot(x-33,y-8) if k==2 else np.hypot(y+28,z-201)
  band=sin(.39*dist+2.4*hue+.86*scab+.81*dust)
  end=mix(rgb(0x814420),rgb(0xcfa372),clip(.52+.25*band+.26*grain+.24*dust+.18*hue))
  end*=((.94+.18*hue)*(1-.26*crack))[...,None]
  rot=mix(rgb(0x321b10),rgb(0x8c5833),clip(.42+.26*grain+.27*dust+.3*age))
  c=np.where((cls==0)[:,None],bark,np.where((cls==1)[:,None],end,rot))
  c*=((.36+.64*clip(z/103))*ao)[...,None]
  wet=(phase(.012*x+.004*z,.017*y+.008*z)+.43*phase(.038*x+.029*y,.031*z)+.13*dust)
  wet+=.65*clip(1-z/234) if k==2 else .48*N[:,2]
  wet+=.35*clip(shadow*4)-.49*(cls!=0)
  mat=clip((wet-.39)*2.35)*clip(.58+N[:,2]*1.45+(.31 if k==2 else .06))*clip(z/32)
  green=mix(rgb(0x253214),rgb(0x556629),clip(.42+.45*scab+.42*dust))*ao[:,None]
  c=mix(c,green,mat)
  c*=np.where((cls==2)[:,None],.71,1.)
  self.mat=mat[f].mean(1);self.cls=cls[f]
  # Coverage of retained bark, decayed wood, branch collars and roots.
  collar=clip(.5-limb/108)
  if k==2:
   root=clip((235-z)/130)*clip((np.hypot(x,y)-143)/137)
   collar=np.maximum(root,collar*clip((z-251)/120))
  self.collar=collar[f].mean(1)
  self.bodytone=c[f].mean(1)
  self.mask=vec((cls==0)*(1-.94*raw)*(1-mat*.9),1.*(cls==2)-1.*(cls==1),collar)
  # Compensate for albedo maps in linear colour, keeping AO and moss.
  c*=np.where((cls==0)[:,None],1.94,1.73)
  self.add('Timber',p,f,c)
  self.maps=bake(self,lib)
 def picks(self,weights,count,g):
  weights=weights*self.area
  assert weights.sum()>0
  ids=g.choice(len(weights),size=count,p=weights/weights.sum())
  p=(self.faces[ids]*g.dirichlet([2,2,2],count)[:,:,None]).sum(1)
  return p,self.fn[ids],ids
 def flow(self,p):
  x,y,z=p.T
  if self.k==2:
   h=clip((310-z)/230)
   return unit(vec(-x*h,-y*h,210-82*h))
  return unit(vec(1,.25*cos(x*.004),.21*sin(x*.006)))
 def moss(self):
  k=self.k;lod=self.lod;g=np.random.default_rng(891+k)
  x,y,z=self.centers.T
  # Foliage rooted in the carpet. Neighbouring shoots share colour and height.
  counts=[[7800,3020,825],[8800,3420,890],[9200,3580,940]]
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
  for j in range([109,35,0][lod]):
   i=j*3
   h=N[i]+Z*.48
   line=points[i]+np.array([-1.2,8,17,20])[:,None]*h+D[i]*np.array([0,1,3,5])[:,None]
   self.tube('Spores',line,[.45,.32,1.12,.57],rgb(0x9d652d),5)
 def fragments(self):
  k=self.k;lod=self.lod;g=np.random.default_rng(465+k)
  x,y,z=self.centers.T
  flow=self.flow(self.centers)
  # Flakes are curled slivers with a dark underside and a lighter broken lip.
  for key,n in [('Flakes',[91,49,15][lod]),('Fibres',[146,64,23][lod])]:
   peel=key=='Flakes'
   alignment=(flow*self.fn).sum(1)
   dist=np.abs(x) if k!=2 else z
   if peel:w=(self.cls==0).all(1)*(abs(alignment)<.43)*clip((z-89)/55)*(1-self.mat)
   else:
    exposed=(dist>[602,476,433][k])&(abs(alignment)>.34)
    w=exposed*(self.cls==1).any(1)*clip((z-108)/48)
   pts,norms,idx=self.picks(w,n,g)
   centers=[]
   for foot,N,i in zip(pts,norms,idx):
    if any(np.linalg.norm(foot-b)<(44 if peel else 14) for b in centers):continue
    centers.append(foot)
    grain=flow[i]
    across=unit(np.cross(N,grain))
    tangent=np.cross(across,N)
    if peel and g.random()<.43:tangent=-tangent;across=-across
    size=g.uniform(30,86) if peel else g.uniform(14,69)*(1 if k==0 else .68)
    width=g.uniform(6,18) if peel else g.uniform(2.5,7.2)
    if peel:
     direction=unit(tangent+g.uniform(.025,.089)*N)
     if self.collar[i]>.24:continue
    else:
     direction=unit(grain*np.sign(alignment[i])+N*.19+across*g.uniform(-.17,.17))
    if foot[2]+size*direction[2]<45:continue
    A=unit(np.cross(N,direction));B=np.cross(direction,A)
    if np.linalg.norm(A)<.9:continue
    t=np.linspace(0,1,[9,6,4][lod])[:,None]
    a=np.arange([8,6,5][lod])[None,:]*2*pi/[8,6,5][lod]
    warp=t+(.054*cos(a)+.032*sin(a*3+i))*t*t
    path=foot-3*N+size*(warp[...,None]*direction+(warp**2)[...,None]*N*(.096 if peel else .02))
    thick=width*(.17 if peel else .46)
    w=width*(1-.82*t+.14*sin(t*7+i))
    if peel:
     w=w*(1+.16*sin(21*t+cos(a)*2+i)+.08*sin(37*t-2*cos(a)))
     w=np.maximum(w,width*.055)
    h=thick*(1-.78*t)
    p=path+A*(w*cos(a))[...,None]+B*(h*sin(a))[...,None]
    # Anchor a narrow basal ring across the local tangent plane.
    if peel:
     p[0]=foot+A*(cos(a[0])*.88*width)[:,None]+B*(sin(a[0])*1.25)[:,None]
    tone=.27+.31*t+.16*sin(a)+.1*cos(a*3)+.11*cos(i)
    c=mix(rgb(0x271813 if peel else 0x623519),rgb(0x906448 if peel else 0xd7a369),clip(tone))
    if peel:
     # Broken flaky lips and shaded underside inherit the colour at the socket.
     texture=phase(p[...,0]*.59+p[...,1]*.77,p[...,2]*.91+p[...,1]*.57)
     lip=clip((t-.81)*5)*clip(.66+.38*cos(i))
     c=mix(self.bodytone[i],rgb(0x987341),lip*.51)
     c=c*(.68+.22*sin(a)+.21*cos(4*a+i)+.32*texture+.13*t)[...,None]
    self.surface(key,p,c,ends=True)
 def floor(self):
  # Dry, curled leaves caught in recesses, with smaller fragments of humus.
  k=self.k;lod=self.lod;g=np.random.default_rng(204+k)
  x,y,z=self.centers.T
  wet=(self.cls==2).any(1)
  low=clip((151-z)/81)*clip(z/26)
  pockets=(wet+.12*low)*(self.fn[:,2]>.69)*(z>28)
  if not k:pockets=(.64*low+.3*wet+.015)*(self.fn[:,2]>.68)*(z>36)
  elif k==2:pockets+=1.4*((z<186)&(np.hypot(x,y)<151)&(self.fn[:,2]>.56))
  n=[22,12,6][lod]
  pts,norms,ids=self.picks(pockets,n+[242,112,31][lod],g)
  chosen=[]
  for i,(foot,N) in enumerate(zip(pts,norms)):
   U=unit(np.cross(N,X));V=np.cross(N,U)
   a=g.random()*pi*2;D=cos(a)*U+sin(a)*V;S=np.cross(N,D)
   if i<n:
    if any(np.linalg.norm(foot-b)<51 for b in chosen):continue
    chosen.append(foot)
    L=g.uniform(45,92)
    s=np.linspace(-1,1,[11,7,5][lod])[:,None];t=np.linspace(-1,1,[7,5,3][lod])[None,:]
    width=(.018+.18*(1-s*s))*(1+.17*cos(13*s+i)+.08*sin(t*3+i))
    p=foot+L*(s[...,None]*D*.5+(width*t+.04*sin(s*3))[...,None]*S)
    p+=N*(L*(.08*s*s+.05*abs(t)+.07*t*t+.04*s*t+.014*sin(8*s)*t)-.93)[...,None]
    c=mix(rgb(0x472111),rgb(0xb77935),clip(.48+.19*cos(13*s-abs(t)*4)+.22*cos(i)+.2*(abs(t)<.1)))
    self.surface('Leaves',p,c,wrap=False)
   else:
    size=g.uniform(2,10)
    c=g.choice([0x492d1b,0x633817,0x332118,0x835026,0x735032])
    path=foot+np.array([-.36,.24,.64])[:,None]*N*size+.13*D*size
    self.tube('Debris',path,size*np.array([.6,1,.57]),rgb(int(c)),5,.25)
 def conks(self):
  # Small overlapping brackets positioned on a patch of damp bark.
  if self.k!=1:return
  for j,(x,z,R) in enumerate([(-415,241,79),(-502,174,55),(-366,139,48),(-441,91,29),(-533,115,31)]):
   p=self.centers
   root=p[np.argmin((p[:,0]-x)**2+(p[:,2]-z)**2+np.maximum(0,p[:,1]+175)**2+.25*(p[:,1]+336)**2+7000*(self.fn[:,1]>-.36))]
   a=np.arange([62,38,22][self.lod])[None,:]*2*pi/[62,38,22][self.lod]
   r=np.linspace(.016,1,[17,11,6][self.lod])[:,None]
   s=r*(1+.06*sin(a*5+j)+.029*cos(13*a))
   t=r+.035*sin(7*a+j)*r
   plane=root+R*vec(s*sin(a),-s*(.78*cos(a)+.56),.13*(1-r*r)+.074*sin(3*a+j)*r*r+.025*sin(11*a)*r)
   color=ramp(t,[(0,0x542e17),(.29,0x9b5c2d),(.41,0x60331a),(.56,0xad6b34),(.67,0x764122),(.82,0xb37334),(.94,0xd9a45a),(1,0xf7ddac)])
   lower=plane-Z*(R*(.22-.157*r))[...,None]
   rim=(plane[-1:]+lower[-1:])*.5+R*.018*vec(sin(a),-cos(a),0)
   self.surface('Conks',np.vstack((plane,rim,lower[::-1])),np.vstack((color,color[-1:],np.broadcast_to(rgb(0xc79d6e),color.shape))),ends=True,flip=True)
 def build(self,p,f,lib):
  self.tree(p,f,lib)
  self.moss();self.conks();self.fragments();self.floor()
  self.focus=dict(zip(('end','detail','base'),[
   [[735,16,191,890],[-324,-41,438,677],[358,-236,288,664]],
   [[549,-18,195,831],[-80,-125,305,844],[-425,-260,218,547]],
   [[30,-10,469,982],[-65,-151,349,863],[42,-271,117,1026]]][self.k]))
 def write(self):
  data=bytearray()
  g={'asset':{'version':'2.0','generator':'Bach Nong Chi / Decaying timber 3'},'scene':0,'scenes':[{'nodes':[]}],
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
  for label,image in zip(('Vân gỗ','Độ nổi'),maps):
   while len(data)%4:data.append(0)
   view=len(g['bufferViews'])
   g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(image)))
   data.extend(image)
   g['textures'].append(dict(source=len(g['images'])))
   g['images'].append(dict(bufferView=view,mimeType='image/jpeg',name=self.stem+' · '+label))
  total=0
  for name,pieces in self.parts.items():
   p=np.vstack([t[0] for t in pieces])[:,[0,2,1]]*[.001,.001,-.001]
   ptr=np.cumsum([0]+[len(t[0]) for t in pieces])
   f=np.vstack([t[1]+start for t,start in zip(pieces,ptr)])
   c=np.vstack([t[2] for t in pieces])
   norm=np.zeros_like(p)
   a,b,d=p[f].transpose(1,0,2)
   fn=unit(np.cross(b-a,d-a))
   for j in range(3):np.add.at(norm,f[:,j],fn)
   if name=='Timber':
    p,c,norm,f=p[remap],c[remap],norm[remap],triangles
   rgba=np.column_stack((c,np.ones(len(c))))
   attrs={'POSITION':push(p.astype('<f4'),5126,'VEC3',position=True),'NORMAL':push(unit(norm).astype('<f4'),5126,'VEC3'),
          'COLOR_0':push(np.clip(np.rint(rgba*255),0,255).astype('u1'),5121,'VEC4')}
   if name=='Timber':
    attrs['TEXCOORD_0']=push(uv.astype('<f4'),5126,'VEC2')
    attrs['TANGENT']=push((tangent[:,[0,2,1,3]]*[1,1,-1,1]).astype('<f4'),5126,'VEC4')
   small=len(p)<65535
   idx=push(f.flatten().astype('<u2' if small else '<u4'),5123 if small else 5125,'SCALAR',True)
   i=len(g['meshes'])
   g['scenes'][0]['nodes'].append(i)
   g['nodes'].append(dict(name=name,mesh=i))
   g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=idx,material=i)]))
   g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.64 if name in ('Rot','Moss','Conks') else .89)))
   if name=='Timber':
    g['materials'][-1]['pbrMetallicRoughness'].update(baseColorTexture=dict(index=0),roughnessFactor=.86)
    g['materials'][-1]['normalTexture']=dict(index=1,scale=1.0)
   total+=len(f)
  while len(data)%4:data.append(0)
  g['buffers']=[dict(byteLength=len(data))]
  h=json.dumps(g,separators=(',',':')).encode()
  h+=b' '*(-len(h)%4)
  out=OUT/(self.stem+['','-lod1','-lod2'][self.lod]+'.glb')
  out.write_bytes(struct.pack('<4s3I4s',b'glTF',2,len(h)+len(data)+28,len(h),b'JSON')+h+struct.pack('<I4s',len(data),b'BIN\0')+data)
  print(out.name,total,len(data),flush=True)

## Volume extraction
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
def grid(k,step):
 lo,hi=[((-1072,-535,-37),(1175,510,756)),((-950,-551,-37),(980,530,740)),((-842,-735,-37),(802,720,989))][k]
 o=np.array(lo,'f');nx,ny,nz=map(int,np.ceil((hi-o)/step)+1)
 d=np.empty((nz,ny,nx),'f')
 lib.volume(k,nx,ny,nz,ptr(o),ct.c_float(step),ptr(d))
 assert all(np.take(d,[0,-1],axis=i).min()>0 for i in range(3)),'Clipped volume'
 from scipy.ndimage import gaussian_filter
 d=gaussian_filter(d.clip(-12,12),1.12,truncate=3)
 return d,o
def surface(d,o,step):
 g=vtk.vtkImageData();g.SetDimensions(*d.shape[::-1]);g.SetOrigin(*o);g.SetSpacing(step,step,step)
 g.GetPointData().SetScalars(numpy_to_vtk(d.ravel()))
 mc=vtk.vtkFlyingEdges3D();mc.SetInputData(g);mc.SetValue(0,.027);mc.ComputeNormalsOff();mc.ComputeGradientsOff()
 main=vtk.vtkPolyDataConnectivityFilter();main.SetInputConnection(mc.GetOutputPort());main.SetExtractionModeToLargestRegion()
 clean=vtk.vtkCleanPolyData();clean.SetInputConnection(main.GetOutputPort());clean.PointMergingOff()
 sm=vtk.vtkSmoothPolyDataFilter();sm.SetInputConnection(clean.GetOutputPort());sm.SetRelaxationFactor(.29);sm.SetNumberOfIterations(3);sm.Update()
 return sm.GetOutput()
def simplify(model,count):
 dec=vtk.vtkDecimatePro();dec.SetInputData(model);dec.PreserveTopologyOn();dec.SplittingOff()
 dec.SetFeatureAngle(115);dec.SetMaximumError(1.0)
 dec.SetTargetReduction(max(0,1-count/model.GetNumberOfPolys()));dec.Update()
 m=dec.GetOutput()
 p=vtk_to_numpy(m.GetPoints().GetData()).copy()
 f=vtk_to_numpy(m.GetPolys().GetData()).reshape(-1,4)[:,1:].copy()
 return p,f

if __name__=='__main__':
 import os,subprocess,tempfile
 with tempfile.TemporaryDirectory() as temp:
  shared=Path(temp)/'field.so'
  subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17','-shared','-fPIC',str(Path(__file__).with_name('surface.cpp')),'-o',str(shared)],check=True)
  lib=ct.CDLL(str(shared))
  lib.volume.restype=None
  lib.detail.restype=None
  for k in list(map(int,sys.argv[1:])) or range(3):
   for lod,target in enumerate([176000,66600,19400]):
    step=[[5.25,8.6,15.4],[5.25,8.9,15.4],[5.25,8.6,12.4]][k][lod]
    d,o=grid(k,step)
    p,f=simplify(surface(d,o,step),target)
    mesh=Model(k,lod)
    mesh.build(p,f,lib)
    mesh.write()
