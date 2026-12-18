"""Continuous indexed bark skin. All parent and daughter tubes share their junction edges."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.sparse import coo_matrix
tau=2*np.pi
def norm(x):
 return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-14)
def length(x):return np.linalg.norm(x,axis=-1)
def centres(x):return np.r_[0.,np.cumsum(length(np.diff(x,axis=0)))]
def frame(p):
 w=norm(np.gradient(p,axis=0))
 v=np.eye(3)[np.argmin(abs(w[0]))]
 u=[]
 for axis in w:
  v=norm(v-axis*(axis@v));u.append(v)
 return np.array(u),np.cross(w,u)
def tube(p,r,n):
 u,v=frame(p)
 a=tau*np.arange(n)/n
 D=u[:,None]*np.cos(a)[None,:,None]+v[:,None]*np.sin(a)[None,:,None]
 return p[:,None]+D*r[:,None,None]
def ring_uv(p,n,diam):
 # Fold at two generators so every edge, including the back seam, has one UV.
 u=np.abs(((np.arange(n)/n+.135)%1)-.5)*1.88+.03
 v=centres(p)/max(.6,diam*3.4)
 return np.stack(np.broadcast_arrays(u[None,:],v[:,None]),-1)

class TreeSkin:
 def __init__(self,lod):
  self.lod=lod
  self.V=[];self.C=[];self.U=[];self.F=[[],[]];self.smooth={}
  self.sockets=[];self.loops=[];self.types=[];self.counts=[];self.starts=[]
 def add(self,v,c,u):
  i=len(self.V);self.V.extend(v);self.C.extend(c);self.U.extend(u)
  return np.arange(i,len(self.V))
 def connect(self,a,b,layer):
  # Zipper triangulation between collars with unequal numbers of sides.
  i=j=0;n,m=len(a),len(b)
  f=self.F[layer]
  while i<n or j<m:
   if (2*i+1)*m<=(2*j+1)*n:
    f.append([a[i%n],a[(i+1)%n],b[j%m]]);i+=1
   else:
    f.append([a[i%n],b[(j+1)%m],b[j%m]]);j+=1
 def cap(self,ring,layer,reverse=False):
  if reverse:ring=ring[::-1]
  for i in range(1,len(ring)-1):self.F[layer].append([ring[0],ring[i],ring[i+1]])
 def mark(self,ring,k):
  for key in ring:self.smooth[key]=max(self.smooth.get(key,0.),k)
 def patch(self,geom,color,uv,kids,level=0,seam=None):
  rows,n,_=geom.shape
  p=geom.mean(1)
  idx=self.add(geom.reshape(-1,3),color.reshape(-1,3),uv.reshape(-1,2)).reshape(rows,n)
  layer=int(level==3)
  if seam is None:
   self.cap(idx[0],layer,True)
  else:
   self.connect(seam,idx[0],layer)
   self.mark(idx[0],.46 if level<3 else .23)
   self.mark(idx[1],.28 if level<3 else .047)
   if level<3:self.mark(idx[2],.19)
  full=np.ones((rows-1,n),bool)
  reserved=set();openEnd=False
  radius=length(geom-p[:,None]).mean(1)
  for child in kids:
   path,width,shade,children,tip=child
   path=np.array(path)
   if tip:
    assert not openEnd
    openEnd=True
    edge=idx[-1]
    cut=0.;out=norm(path[1]-path[0])
   else:
    # Find the centreline exit on the actual tapered, bent parent.
    s=centres(path)
    probe=np.linspace(0,s[-1]*.79,89)
    q=np.stack([np.interp(probe,s,x) for x in path.T],1)
    seg=np.diff(p,axis=0)
    k=np.clip(((q[:,None]-p[:-1])*seg).sum(2)/(seg*seg).sum(1),0,1)
    diff=q[:,None]-p[:-1]-seg*k[:,:,None]
    dist=length(diff)
    near=dist.argmin(axis=1)
    t=near+k[np.arange(len(near)),near]
    delta=dist.min(1)-np.interp(t,np.arange(rows),radius)
    h=np.argmax(delta>0) if (delta>0).any() else len(probe)-1
    cut=probe[h];out=norm(diff[h,near[h]])
    y=t[h];r0=radius[round(y)]
    hits=norm(geom[round(y)]-p[round(y)])@out
    center=hits.argmax()
    target=width[0]/r0
    arc=max(1,min(n//3,round(np.arcsin(min(.91,target*1.19))*n/np.pi)))
    step=np.linalg.norm(seg[min(rows-2,round(y))])
    span=max(1,min([7,3,2][level],round(width[0]*2.35/step)))
    j0=round(center-arc/2)
    y0=round(y-span/2)
    options=[(0,0,arc,span),(1,0,arc,span),(-1,0,arc,span)]
    options.extend((a,b,max(1,arc-z),max(1,span-z)) for z in range(max(arc,span)+1) for a,b in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(2,0),(-2,0)])
    options.extend((a,b,1,1) for step in range(2,rows) for b in (-step,step) for a in (0,-1,1,-2,2,3))
    for dx,dy,m,l in options:
     start=min(rows-2-l,max(1,y0+(span-l)//2+dy))
     if start<1:continue
     cols=(j0+(arc-m)//2+dx+np.arange(m+1))%n
     rect=idx[start:start+l+1,cols]
     if not reserved.intersection(rect.flat):break
    else:raise ValueError(('crowded fork',level,rows,n,y,center))
    reserved.update(rect.flat)
    full[start:start+l,cols[:-1]]=False
    edge=np.r_[rect[0,:-1],rect[:-1,-1],rect[-1,:0:-1],rect[:0:-1,0]]
    self.mark(edge,[.53,.52,.35][level])
   if tip:self.mark(edge,.37)
   childlevel=level+1
   self.loops.append(edge);self.types.append(childlevel)
   self.branch(path,np.asarray(width),shade,children,edge,cut,out,childlevel,tip)
  if not openEnd:self.cap(idx[-1],layer)
  a,b=np.where(full);c=(b+1)%n
  self.F[layer].extend(np.stack([idx[a,b],idx[a,c],idx[a+1,c],idx[a,b],idx[a+1,c],idx[a+1,b]],1).reshape(-1,3))
 def branch(self,path,width,shade,children,edge,cut,out,level,tip):
  L=self.lod
  border=np.array([self.V[i] for i in edge])
  pivot=border.mean(0)
  d=centres(path);s=d[-1]
  n=[[14,9,6],[8,5,3],[3,3,3]][level-1][L]
  if level==3:
   # A short neck carries the woody skin out of the parent before bending down.
   direction=norm(path[1]-pivot)
   rise=min(.33*length(path[1]-pivot),max(.018*s,width[0]*1.82))
   rootdir=norm(.65*out+.67*direction) if not tip else direction
   p=np.vstack([pivot+rootdir*rise,path[1:]])
   sample=np.r_[rise,d[1:]]
   w=np.r_[width[0],width[1:]]
  else:
   steps=([22,14,13] if level==1 else [12,10,4])[L]
   if tip:cut=0.
   # Hermite transition from the collar across the first two diameters.
   curve=CubicSpline(d,path,bc_type='natural')
   finish=min(cut+max((3.24 if level==1 else 2.65)*width[0],(.182 if level==1 else .148)*s),.62*s)
   entry=curve(finish)
   reach=length(entry-pivot)
   axis=norm(entry-pivot)
   direction=norm(out*.49+axis*1.04) if not tip else axis
   knots=np.linspace(0,1,([6,4,3] if level==1 else [4,3,2])[L])[1:,None]
   rest=np.linspace(finish,s,steps-len(knots)+1)[1:]
   seg=pivot+(entry-pivot)*knots**2*(3-2*knots)+reach*(direction*knots*(1-knots)**2-norm(curve(finish,1))*knots**2*(1-knots))
   p=np.vstack([seg,curve(rest)])
   sample=np.r_[cut+(finish-cut)*knots[:,0],rest]
   w=np.interp(sample,d,width)
   if not tip:w*=1+.111*np.exp(-((sample-cut)/max(width[0]*1.8,.04*s))**2)
  geom=tube(p,w,n)
  # Match the angular orientation at a fork without placing a texture seam there.
  ref=norm(border-pivot)
  match=np.floor(np.arange(n)*len(edge)/n+.5).astype(int)%len(edge)
  score=[(norm(np.roll(geom[0],i,axis=0)-p[0])*ref[match]).sum() for i in range(n)]
  geom=np.roll(geom,np.argmax(score),axis=1)
  # Reduce shear on the inside of very acute forks by interpolating
  # from the true, non-circular socket before restoring a round section.
  if not tip:
   if level<3:
    for i,k in enumerate([.62,.275,.072][:len(geom)]):
     geom[i]=geom[i]*(1-k)+(border[match]+p[i]-pivot)*k
   else:
    geom[0]=geom[0]*.92+(border[match]+p[0]-pivot)*.08
  uv=ring_uv(p,n,width[0])
  uv0=np.array([self.U[i] for i in edge])[match]
  col0=np.array([self.C[i] for i in edge])[match]
  u=centres(p)/max(s,.0001)
  grad=np.clip((sample-sample[0]+.02*s)/max(.19*s,width[0]*3.1),0,1)[:,None,None]
  if level<3:
   # A shared grain phase along the neck gently changes scale along the limb.
   uv[:,:,0]=uv0[:,0]*(1-grad[:,:,0])+.5*grad[:,:,0]+(uv[:,:,0]-.5)*grad[:,:,0]*[.75,.39][level-1]
   uv[:,:,1]+=uv0[:,1]*.83+uv0[:,1].mean()*.17
   rad=norm(geom-p[:,None])
   wav=np.sin((np.arange(n)*tau/n*3.0)[None,:]+u[:,None]*6.8)
   geom+=rad*(w[:,None]*(.045*wav+.024*np.sin(wav*4+u[:,None]*11)))[:,:,None]
   shade=shade[None,None,:]*(.96+.058*wav[:,:,None]+.105*rad[:,:,2:])
  else:
   uv[:,:,0]=.5+.078*(uv[:,:,0]-.5)
   uv[:,:,1]+=uv0[:,1].mean()
   shade=shade[None,None,:]*(.91+.17*u[:,None,None])
   self.starts.append((len(self.V),len(p),n))
  if level==2:
   self.sockets.append((len(self.V),len(p),n))
  C=col0[None]*(1-grad)+shade*grad
  self.patch(geom,C,uv,children,level,edge)
 def bake(self):
  v=np.array(self.V);c=np.array(self.C);uv=np.array(self.U)
  f=np.array(self.F[0]+self.F[1])
  used,rev=np.unique(f,return_inverse=True)
  remap=np.zeros(len(v),int);remap[used]=np.arange(len(used))
  f=rev.reshape(-1,3)
  v,c,uv=v[used],c[used],uv[used]
  # Distribute the collar flare around adjacent faces. Only relax the necks.
  i=f.ravel();j=np.roll(f,1,axis=1).ravel()


  # Length weighting protects narrow necks on the uppermost shoots.
  edge_len=np.maximum(length(v[i]-v[j]),1e-7)
  w=coo_matrix((edge_len**(-.87),(i,j)),shape=(len(v),)*2).tocsr()
  w=w.multiply(1/w.sum(1).A).tocsr()
  smooth=np.zeros((len(v),1))
  for k,x in self.smooth.items():smooth[remap[k]]=x
  smooth=np.maximum(smooth,.63*(w@smooth))
  for k in range(6):
   v+=smooth*(w@v-v)*(.74 if k<3 else .405)
   uv+=smooth*(w@uv-uv)*.29
   c+=smooth*(w@c-c)*.61
  # The Blender BVH detects folded triangles in an acute fork.
  import subprocess,tempfile,pathlib
  with tempfile.TemporaryDirectory() as temp:
   pp=pathlib.Path(temp)/'fork.npz'
   np.savez(pp,v=v,f=f)
   subprocess.run(['blender','-b','-t','1','--factory-startup','--python-exit-code','1','-P',str(pathlib.Path(__file__).with_name('relax.py')),'--',str(pp)],check=True)
   relaxed=np.load(str(pp)+'.npy')
   # Terminal rings are shared landmarks with all lower detail levels.
   for start,rows,n in self.starts:
    ring=remap[start+(rows-1)*n:start+rows*n]
    relaxed[ring]=v[ring]
   # Guard against two neighbouring points rounding to the same float32
   # in a very narrow collar. Restore a fraction of its pre-relaxation shape.
   a,b,d=relaxed.astype(np.float32)[f].transpose(1,0,2)
   flat=np.linalg.norm(np.cross(b-a,d-a),axis=1)==0
   if flat.any():
    restore=np.unique(f[flat])
    relaxed[restore]=.82*relaxed[restore]+.18*v[restore]
   v=relaxed
  a,b,d=v[f].transpose(1,0,2)
  normals=norm(np.cross(b-a,d-a));N=np.zeros_like(v)
  for k in range(3):
   e=norm(v[f[:,(k+1)%3]]-v[f[:,k]])
   h=norm(v[f[:,(k-1)%3]]-v[f[:,k]])
   np.add.at(N,f[:,k],normals*np.arccos(np.clip((e*h).sum(1,keepdims=True),-1,1)))
  N=norm(N);N=norm(N+1.35*smooth*(w@N))
  meta={'coreIndices':3*len(self.F[0]),'junctions':[self.types.count(i) for i in [1,2,3]],
        'shoots':[[int(remap[i]),j,k] for i,j,k in self.starts]}
  if self.sockets:meta['sockets']=[[int(remap[i]),j,k] for i,j,k in self.sockets]
  return v,f,c,N,uv,meta
