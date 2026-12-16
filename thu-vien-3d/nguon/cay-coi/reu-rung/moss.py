"""Five small moss colonies. Work in millimetres, export Y-up in metres."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
from scipy.stats import qmc
from scipy.interpolate import LinearNDInterpolator
from numpy import sin,cos,pi

OUT=Path(__file__).resolve().parents[3]/'tep'
slugs=['dem','bo','sao','long-chim','bao-tu']
titles=['Rêu đệm','Rêu bò','Rêu sao','Rêu lông chim','Rêu mang túi bào tử']
# centre, radii, rise, rotation. Small satellites soften the edges.
fields=[
 [(-12,0,24,22,22,0),(16,-9,17,16,14,0),(23,12,14,11,11,.5),(-5,20,14,10,7,0),(-36,14,9,9,5,0),(32,-20,8,7,6,0),(2,-24,10,7,6,.2)],
 [(-18,2,25,15,4,.32),(4,-9,24,12,4.5,-.6),(28,-13,17,11,4,.4),(25,9,14,8,3,.7),(-16,19,18,6,3,.4),(-37,-13,13,7,3,.88),(41,19,8,4,2,.8),(-43,9,9,5,2,-.4),(-3,-24,11,5,3,-.34)],
 [(-10,-6,22,18,6,0),(16,3,17,19,4,0),(-20,13,17,9,4,-.6),(-1,17,12,9,4,.25),(26,-15,7,9,3,0)],
 [(-20,-8,22,13,6,-.4),(2,-2,25,20,6,.6),(21,14,21,10,6,.3),(26,-7,12,9,4,.7),(-22,14,17,9,4,-.3),(-40,5,7,6,3,0)],
 [(-17,3,24,16,9,.1),(4,-11,23,11,9,-.25),(23,3,17,14,6,-.6),(2,16,16,9,5,.1),(-34,-14,10,7,4,-.3),(35,13,9,6,3,.45)]]
def col(h):
 return (np.array([h>>16,h>>8&255,h&255])/255.)**2.2
def mix(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def unit(p):return p/np.maximum(1e-12,np.linalg.norm(p,axis=-1,keepdims=True))
def circle(a):return np.stack((cos(a),np.zeros_like(a),sin(a)),axis=-1)
def uvw(v):
 a=unit(np.cross(v,[0,0,1]))
 return a,np.cross(v,a)
Y=np.array([0.,1.,0.])

class Model:
 def __init__(self,k,lod):
  self.k=k
  self.lod=lod
  self.parts={}
  self.focus={}
  self.seed=5119+k*173
  self.rng=np.random.default_rng(self.seed)
  self.stem='reu-rung-'+slugs[k]
 def add(self,name,p,f,c):
  p=p.reshape(-1,3)
  assert p.shape==c.reshape(-1,3).shape
  self.parts.setdefault(name,[]).append((p,f.reshape(-1,3),c.reshape(-1,3)))
 def field(self,x,z):
  a=x+1.7*sin(.32*z+.13*x)+.54*sin(1.3*z+.3*x)
  b=z+1.3*cos(.45*x+.07*z)+.68*sin(1.02*x+z)
  h=np.zeros_like(x)
  for u,v,w,d,e,t in fields[self.k]:
   r=((a-u)*cos(t)+(b-v)*sin(t))**2/w**2+((b-v)*cos(t)-(a-u)*sin(t))**2/d**2
   h=np.maximum(h,e*np.maximum(0,1-r)**(.63 if self.k==0 else .77))
  return h*(1+.055*sin(x*.6+z*.52)+.031*cos(x*1.4-z*.84))
 def mat(self):
  step=1.31
  x,z=np.mgrid[-57:57:step,-38:38:step].reshape(2,-1)
  x,z=np.array([x,z])+np.random.default_rng(423).uniform(-.21,.21,(2,len(x)))*step
  h=self.field(x,z)
  p=np.array([x,h+1.1,z]).T
  tri=Delaunay(p[:,[0,2]])
  f=tri.simplices[(h[tri.simplices]>.04).all(1)][:,[0,2,1]]
  # Split point contacts along concave boundaries by discarding bowtie vertices.
  while True:
   e=np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1)
   _,ind,n=np.unique(e,axis=0,return_index=True,return_counts=True)
   edge=f[:,[0,1,1,2,2,0]].reshape(-1,2)[ind[n==1]]
   bad=np.where(np.bincount(edge.ravel())>2)[0]
   if not len(bad):break
   f=f[~np.isin(f,bad).any(1)]
  # Retain the same footprint at every resolution and taper into the soil.
  boundary=np.unique(edge)
  from scipy.spatial import cKDTree
  dist=cKDTree(p[boundary][:,[0,2]]).query(p[:,[0,2]])[0]
  p[:,1]=.17+(p[:,1]-.17)*np.minimum(1,dist/3.6)**.74
  self.rim=p[boundary]
  if self.lod:
   inside=np.zeros(len(tri.simplices),bool)
   inside[tri.find_simplex(p[f].mean(1)[:,[0,2]])]=True
   take=np.unique(np.r_[boundary,np.unique(f)[::[1,3,8][self.lod]]])
   coarse=Delaunay(p[take][:,[0,2]])
   faces=take[coarse.simplices[:,[0,2,1]]]
   query=tri.find_simplex(p[faces].mean(1)[:,[0,2]])
   f=faces[(query>=0)&inside[query]]
   # Boundary edges are preserved Delaunay edges.
   e=np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1)
   vals,counts=np.unique(e,axis=0,return_counts=True)
   assert set(map(tuple,vals[counts==1]))==set(map(tuple,np.sort(edge,axis=1)))
   tri=Delaunay(p[take][:,[0,2]])
   self.alt=LinearNDInterpolator(tri,p[take,1])
  else:self.alt=LinearNDInterpolator(tri,p[:,1])
  self.tri=tri
  self.valid=np.isin(np.arange(len(tri.simplices)),tri.find_simplex(p[f].mean(1)[:,[0,2]]))
  ids,idx=np.unique(f,return_inverse=True)
  edge=np.searchsorted(ids,edge)
  f=idx.reshape(-1,3)
  p=p[ids]
  lower=p.copy();lower[:,1]=0
  n=len(p)
  a,b=edge.T
  side=np.vstack((np.array([b,a,a+n]).T,np.array([b,a+n,b+n]).T))
  shade=.5+.21*sin(p[:,0]*.35+p[:,2]*.18)+.16*cos(p[:,2]*.61)+.11*sin(p[:,0]*2)
  base=mix(col(0x243616),col(0x526d21),shade)*[.64,.87,1.2][self.lod]
  self.add('Carpet',np.vstack((p,lower)),np.vstack((f,f[:,::-1]+n,side)),np.vstack((base,base*.26+[.015,.003,0])))
 def sample(self,space):
  pts=qmc.PoissonDisk(2,radius=space/108,seed=self.seed).fill_space()*108-54
  pts=pts[abs(pts[:,1])<35]
  si=self.tri.find_simplex(pts)
  pts=pts[(si>=0)&self.valid[si]]
  return np.column_stack((pts[:,0],self.alt(pts),pts[:,1]))
 def tubes(self,name,path,radii,shade,sides):
  count,m,_=path.shape
  d=unit(np.gradient(path,axis=1))
  # Parallel transport the first ring to avoid twists on curved stalks.
  a,b=uvw(d[:,0])
  rings=[]
  t=np.arange(sides)*2*pi/sides
  for j in range(m):
   b=unit(np.cross(d[:,j],a));a=np.cross(b,d[:,j])
   rings.append(a[:,None]*cos(t)[:,None]+b[:,None]*sin(t)[:,None])
  p=path[:,:,None,:]+np.stack(rings,axis=1)*np.broadcast_to(radii,(count,m))[:,:,None,None]
  p[:,:,:,1]=np.maximum(p[:,:,:,1],.018)
  c=np.broadcast_to(shade[:,:,None,:],p.shape)
  i=np.arange(sides*m).reshape(m,sides)
  a=i[:-1].flatten();b=np.roll(i[:-1],-1,axis=1).flatten()
  f=np.vstack([np.stack([a,b,a+sides],1),np.stack([b,b+sides,a+sides],1)])
  cap=np.array([[0,j+1,j] for j in range(1,sides-1)])
  f=np.vstack((f,cap,cap[:,::-1]+sides*(m-1)))
  self.add(name,p,f+np.arange(count)[:,None,None]*sides*m,c)
 def blades(self,p,v,w,length,width,arch,shade,tip):
  # A keeled leaf with a lighter central rib and a swept, pointed apex.
  lod=self.lod
  if lod==0:
   shape=[(0,0,0),(.32,-1,1),(.33,0,-.38),(.32,1,1),(.69,-.69,.8),(.7,0,-.23),(.69,.69,.8),(1,0,0)]
   faces=[[0,1,2],[0,2,3],[1,4,2],[2,4,5],[2,5,3],[3,5,6],[4,7,5],[5,7,6]]
  elif lod==1:
   shape=[(0,0,0),(.44,-1,1),(.51,0,-.38),(.44,1,1),(1,0,0)]
   faces=[[0,1,2],[0,2,3],[1,4,2],[2,4,3]]
  else:
   shape=[(0,0,0),(.48,-1,0),(.48,1,0),(1,0,0)]
   faces=[[0,1,2],[1,3,2]]
  t,u,r=np.array(shape).T[:,:,None]
  v=unit(v)
  w=unit(w-(w*v).sum(1)[:,None]*v)
  keel=np.cross(w,v)
  points=p[:,None]+v[:,None]*t*length[:,None,None]+w[:,None]*u*width[:,None,None]
  points+=keel[:,None]*(r*.33*width[:,None,None]+arch[:,None,None]*t*t)
  points[:,:,1]=np.maximum(points[:,:,1],.025)
  colors=shade[:,None]*(.34+.86*t)+tip[:,None]*(t**3)*.35
  colors*=1.-.17*r
  self.add('Leaves',points,np.array(faces)+np.arange(len(p))[:,None,None]*len(t),colors)
 def shoots(self):
  k=self.k;lod=self.lod
  root=self.sample([1.57,1.79,3.86,2.,1.72][k])
  n=len(root)
  x,y,z=root.T
  rng=self.rng
  rand=lambda a,b:rng.uniform(a,b,n)
  h=[4.3,3.1,11,3.,5.3][k]*rand(.63,1.25)*(.7+.3*np.minimum(y/5,1))
  az=rand(0,2*pi)
  slope=np.stack([self.field(x-.45,z)-self.field(x+.45,z),np.zeros(n),self.field(x,z-.45)-self.field(x,z+.45)],1)
  axis=unit(Y+.41*slope+circle(az)*rand(.03,.48)[:,None])
  if k==1:axis=unit(axis+circle(.7+.8*sin(z*.21)+rand(-.54,.54))*1.4)
  base=root-Y*np.minimum(.92,y*.58)[:,None]
  end=root+axis*h[:,None]
  amount=np.clip(.48+.22*sin(.28*x+.06*z)+.18*sin(z*.45-x*.11)+rand(-.2,.2),0,1)
  dark=col([0x356821,0x245726,0x20502a,0x214a25,0x36591c][k])
  sun=col([0xa3bf31,0x80a642,0x80ad36,0x80a623,0x9db335][k])
  tint=mix(dark,sun,amount)*rand(.72,1.23)[:,None]
  tint=mix(tint,col(0x9c6628),np.where(rand(0,1)<.053,.77,0))
  if k==3:tint*=.62
  pivot=np.argmin(np.linalg.norm(end-[0,8,7],axis=1))
  self.focus['shoot']=[*end[pivot],28 if k==2 else 17]
  self.focus['edge']=[*root[np.argmax(z-.46*abs(x))],34]
  keep=rand(0,1)<[1,.78,.39][lod] if k!=2 else np.ones(n,bool)
  if k==4:
   self.selected=self.cluster(end)
   keep[self.selected]=True
  if lod!=2 or k in (2,4):
   self.tubes('Axes',np.stack((base[keep],end[keep]),1),[.14,.095],np.stack((tint[keep]*.19+col(0x412009),tint[keep]*.77),1),3)
  a,b=uvw(axis)
  m=[10,11,18,7,10][k]
  leaf=[]
  for j in range(m):
   t=(j+1)/m
   theta=az+j*2.39996+rand(-.28,.28)
   radial=cos(theta)[:,None]*a+sin(theta)[:,None]*b
   spread=[.96,1.12,1.5,.96,1.1][k]*(1-.68*t**3)+rand(-.13,.13)
   size=[2.9,2.7,6.4,2.4,3.45][k]*rand(.78,1.23)*(.63+.37*sin(pi*t*.86))
   if k==2:
    size*=.59+.52*t
    spread-=.29*(t<.42)
   width=size*[.15,.216,.113,.16,.157][k]*rand(.83,1.19)
   depth=rand(.17,.38)*size
   v=unit(cos(spread)[:,None]*axis+sin(spread)[:,None]*radial)
   w=np.cross(axis,radial)
   anchor=mix(base,end,.17+.83*(t if k!=2 else 1-(1-t)**1.56))
   shade=mix(col(0x634827),tint,min(1,t*2))*(.46+.63*t)*rand(.75,1.14)[:,None]
   if lod==1 and j%3==0:continue
   if lod==2 and j%3!=1:continue
   if lod==2 and k!=2:
    anchor=root-Y*np.minimum(.3,y*.3)[:,None]
    v=unit(end-anchor+v*size[:,None])
    size=np.linalg.norm(end-anchor,axis=1)+size*.9
   leaf.append(tuple(q[keep] for q in (anchor,v,w,size,width*[1,1.24,1.92][lod],depth,shade,tint+.24*sun)))
  self.blades(*map(np.concatenate,zip(*leaf)))
  if k==4:self.capsules(end,tint)
  if lod<2:self.fringe()
  if k in (1,3):self.fronds(k)
 def fronds(self,k):
  # Paired sprays on a curving runner or a raised, arching feather.
  feather=k==3
  root=self.sample(6.5 if feather else 7.1)
  n=len(root);x,y,z=root.T
  rand=lambda a,b:self.rng.uniform(a,b,n)
  heading=.74*sin(.15*z)+rand(-.93,.93)+(-1.32 if feather else .47)
  f=circle(heading);w=circle(heading+pi/2)
  ring=rand(-.9,.9)
  length=rand(13,23) if feather else rand(9,16)
  reach=length*rand(.54,.91)
  height=length*rand(.69,1.18) if feather else rand(4,7)
  def line(t):
   return root+f*(reach*t**1.45)[:,None]+Y*(height*(1.6*t-.66*t*t)-np.minimum(y*.28,.55))[:,None]+w*(ring*sin(pi*t)*2)[:,None]
  m=[14,9,6][self.lod]
  path=np.stack([line(t) for t in np.linspace(0,1,m)],1)
  tint=mix(col(0x28732e),col(0xa0bf3b),rand(.04,.94))
  self.tubes('Runners',path,np.linspace(.25,.085,m),tint[:,None]*np.linspace(.32,1,m)[:,None],[5,4,3][self.lod])
  j=np.argmin(np.linalg.norm(line(.8)-[0,19,4],axis=1))
  self.focus['shoot']=[*line(.8)[j],33 if feather else 21]
  arms=[];tips=[]
  for i in range(13 if feather else 10):

   for sign in [-1,1]:
    t=.2+.79*(i+(.41 if sign<0 else .06))/(13 if feather else 10)
    u=t*(m-1);a=int(u)
    p=mix(path[:,a],path[:,a+1],u-a)
    d=unit(path[:,a+1]-path[:,a])
    side=unit(w+Y*(.19*ring+rand(-.15,.15))[:,None])
    ray=unit(sign*side+d*(.28+.65*t*t)+Y*rand(.02,.42)[:,None])
    L=(5.4 if feather else 3.6)*rand(.74,1.12)*(.28+.74*sin(pi*t)**.68)
    q=p+ray*L[:,None]
    color=tint*(.49+.63*t)*rand(.8,1.16)[:,None]
    if self.lod==2 and i%2:continue
    if feather and self.lod<2:
     arms.append((p,q,color))
     for r in range(7 if not self.lod else 4):
      pos=r/(7 if not self.lod else 4)
      point=mix(p,q,pos)
      v=unit(ray+(-1)**r*d*(.99-.43*pos)+Y*.25)
      size=L*.28+.52
      tips.append((point,v,d,size,size*.226,size*.16,color*(.68+.48*pos),tint))
    else:
     size=L*1.18
     tips.append((p,ray,d,size,size*(.22 if self.lod!=2 else .34),size*.17,color,tint))
  if arms:
   p,q,c=map(np.concatenate,zip(*arms))
   self.tubes('Runners',np.stack([p,q],1),[.125,.071],np.stack([c*.74,c],1),3)
  self.blades(*map(np.concatenate,zip(*tips)))
 def fringe(self):
  # Short outward growing shoots soften the transition to the ground.
  rng=np.random.default_rng(self.seed+23)
  p=self.rim
  n=len(p)
  x,y,z=p.T
  axis=unit(np.stack((self.field(x-1,z)-self.field(x+1,z),np.full(n,1.43),self.field(x,z-1)-self.field(x,z+1)),1))
  a,b=uvw(axis)
  tint=mix(col(0x506e1b),col(0x879c33),rng.random(n))
  if self.k in (1,2,3):tint*=np.array([.64,1.,1.35])
  tips=[]
  for j in range([6,3][self.lod]):
   angle=rng.uniform(0,2*pi,n)
   radial=cos(angle)[:,None]*a+sin(angle)[:,None]*b
   v=unit(axis+radial*.88+Y*.19)
   v[:,1]=np.maximum(v[:,1],.14)
   size=rng.uniform(.77,2.68,n)
   tips.append((p,v,np.cross(v,radial),size,size*.19,size*.13,tint*.74,tint))
  self.blades(*map(np.concatenate,zip(*tips)))
 def cluster(self,end):
  # Each seta starts on an actual shoot. Cluster mature and unripe capsules.
  x,y,z=end.T
  fit=np.maximum.reduce([1-((x-a)/s)**2-((z-b)/r)**2 for a,b,s,r in [(-15,0,15,12),(12,-9,10,9),(22,7,10,7),(-26,7,6,5)]])
  order=np.argsort(self.rng.random(len(x))-.58*fit)
  ids=[]
  for i in order:
   if fit[i]<0 or any(np.linalg.norm(end[i,::2]-end[j,::2])<3.7 for j in ids):continue
   ids.append(i)
   if len(ids)>=37:break
  return ids
 def capsules(self,end,tint):
  p=end[self.selected];n=len(p);rand=lambda a,b:self.rng.uniform(a,b,n)
  age=rand(0,1)
  height=rand(15,30)+.12*p[:,0]+age*3
  theta=rand(0,2*pi)
  side=circle(theta)
  d=circle(.4+rand(-1.24,1.42))
  tilt=rand(.08,.32)
  bend=rand(-1,1)
  def curve(t):
   return p+Y*(height*t)[:,None]+d*(height*tilt*t*t)[:,None]+side*(2.4*bend*sin(pi*t))[:,None]
  m=[10,7,4][self.lod]
  path=np.stack([curve(t) for t in np.linspace(0,1,m)],1)
  c=mix(col(0x92a63a),col(0xb3451b),np.minimum(1,age*1.8))
  self.tubes('Setae',path,np.linspace(.156,.112,m),c[:,None]*np.linspace(.45,1.3,m)[:,None],[6,4,3][self.lod])
  neck=path[:,-1]
  axis=unit(curve(1)-curve(.94))
  rot=.4+age*1.32
  v=unit(d*sin(rot)[:,None]+Y*cos(rot)[:,None])
  length=rand(2.5,3.94)
  r=rand(.45,.72)
  shade=mix(col(0xb8ce45),col(0xa5360d),age)
  cap=mix(col(0xe6c354),col(0x692511),age)
  rows=[(0,.18,c),(.14,.52,shade*.68),(.36,1,shade),(.57,.95,shade*1.23),(.72,.77,shade),(.76,.79,cap*.48),(.79,.84,cap*1.42),(.86,.6,cap),(.99,.055,cap*1.55)]
  if self.lod==1:rows=[rows[i] for i in (0,2,3,4,6,8)]
  if self.lod==2:rows=[rows[i] for i in (0,2,4,8)]
  path=np.stack([neck+length[:,None]*(v*t+axis*(.17*sin(t*pi))) for t,_,_ in rows],1)
  self.tubes('Capsules',path,r[:,None]*np.array([a for _,a,_ in rows]),np.stack([c for _,_,c in rows],1),[10,7,4][self.lod])
  self.focus['capsule']=[*path[np.argmax(height+neck[:,1]),len(rows)//2],15]
 def write(self):
  self.mat();self.shoots()
  data=bytearray()
  g={'asset':{'version':'2.0','generator':'Bach Nong Chi / Moss 1'},'scene':0,'scenes':[{'nodes':[]}],
     'meshes':[],'nodes':[],'materials':[],'bufferViews':[],'accessors':[],
     'extras':{'form':self.stem,'title':titles[self.k],'level':self.lod,'focus':{k:list(np.array(v)/1000) for k,v in self.focus.items()}}}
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
  total=0
  for name,pieces in self.parts.items():
   p=np.vstack([t[0] for t in pieces])*.001
   ptr=np.cumsum([0]+[len(t[0]) for t in pieces])
   f=np.vstack([t[1]+start for t,start in zip(pieces,ptr)])
   c=np.vstack([t[2] for t in pieces])
   norm=np.zeros_like(p)
   a,b,d=p[f].transpose(1,0,2)
   fn=unit(np.cross(b-a,d-a))
   for j in range(3):np.add.at(norm,f[:,j],fn)
   rgba=np.column_stack((c,np.ones(len(c))))
   attrs={'POSITION':push(p.astype('<f4'),5126,'VEC3',position=True),'NORMAL':push(unit(norm).astype('<f4'),5126,'VEC3'),
          'COLOR_0':push(np.clip(np.rint(rgba*255),0,255).astype('u1'),5121,'VEC4')}
   small=len(p)<65535
   idx=push(f.flatten().astype('<u2' if small else '<u4'),5123 if small else 5125,'SCALAR',True)
   i=len(g['meshes'])
   g['scenes'][0]['nodes'].append(i)
   g['nodes'].append(dict(name=name,mesh=i))
   g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=idx,material=i)]))
   g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.71 if name=='Leaves' else .86)))
   total+=len(f)
  while len(data)%4:data.append(0)
  g['buffers']=[dict(byteLength=len(data))]
  h=json.dumps(g,separators=(',',':')).encode()
  h+=b' '*(-len(h)%4)
  out=OUT/(self.stem+['','-lod1','-lod2'][self.lod]+'.glb')
  out.write_bytes(struct.pack('<4s3I4s',b'glTF',2,len(h)+len(data)+28,len(h),b'JSON')+h+struct.pack('<I4s',len(data),b'BIN\0')+data)
  print(out.name,total,len(data),flush=True)

if __name__=='__main__':
 for k in list(map(int,sys.argv[1:])) or range(5):
  for lod in range(3):Model(k,lod).write()
