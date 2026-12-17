"""Build the Vietnamese collection with the common GLB encoder."""
import sys,ctypes as ct,subprocess,tempfile,os,traceback
from vietnam import *
sys.path.append(str(ROOT/'nguon/dia-chat'))
from generate import Model,unit
from material import unwrap,bake
from landscape import Scene,terrain,np
from scipy.spatial import cKDTree

def geometry(k,j):
 s=Scene(k,j);terrain(s)
 p,f,g,c,t=s.join()
 ids,tri,uv=unwrap(p.astype('f'),f,896)
 return dict(p=p,f=f,group=g,colors=c,tags=t,ids=ids,tri=tri,uv=uv)

class Stone(Model):
 generator='Bach Nong Chi / Da Viet Nam 3'
 def __init__(self,k,j,data,lib):
  self.k=k*10+j;self.lod=0
  self.stem=slug(k,j)
  name,_,labels,self.zone=types[k]
  self.title=name+' · '+labels[j]
  self.group=g=data['group'];self.p=p=data['p'];self.f=f=data['f']
  self.dims=np.ptp(p,0)
  self.coord=q=p*(1550/max(self.dims))
  a,b,c=p[f].transpose(1,0,2)
  fn=unit(np.cross(b-a,c-a))
  norm=np.zeros_like(p)
  for i in range(3):np.add.at(norm,f[:,i],fn)
  self.N=N=unit(norm)
  tree=cKDTree(q);ao=np.zeros(len(p))
  for start in range(0,len(p),1500):
   pts=q[start:start+1500]
   dist,idx=tree.query(pts,k=min(len(p),42))
   dot=((q[idx[:,1:]]-pts[:,None])*N[start:start+1500,None,:]).sum(2)
   ao[start:start+1500]=(np.maximum(dot,0)/(dist[:,1:]+.02)).mean(1)
  x,y,z=q.T
  cloud=.084*np.sin(x/72+z/52)*np.sin(y/79-z/94)+.071*np.cos(x/29-y/66)
  high=z/z.max()
  shade=np.maximum(.22,np.exp(-3.91*ao))*(.69+.31*np.clip(high*6,0,1))
  rgb=data['colors'][g]*(shade*(1+cloud))[:,None]
  if k==61:
   path=(z-345 if j==1 else x+(.18*j-.17)*z)+.19*y
   if j==2:path=abs(path)-133
   rgb+=(.34*np.exp(-(path/109)**2)*shade)[:,None]
  self.mask=np.stack((high,ao,data['tags'][g]),1)
  self.parts={'Rock':[(p,f,rgb)]}
  self.maps=bake(self,lib,(data['ids'],data['tri'],data['uv']))

def build(keys,cache=None):
 with tempfile.TemporaryDirectory() as tmp:
  so=Path(tmp)/'region.so'
  subprocess.run([os.environ.get('CXX','g++'),'-shared','-O3','-fPIC','-std=c++17',str(Path(__file__).with_name('region.cpp')),'-o',str(so)],check=True)
  lib=ct.CDLL(str(so));failed=[]
  for k,j in keys:
   try:
    d=geometry(k,j) if cache is None else dict(np.load(Path(cache)/(slug(k,j)+'.npz')))
    Stone(k,j,d,lib).write()
   except Exception:
    traceback.print_exc();failed.append(slug(k,j))
  if failed:raise RuntimeError(failed)
if __name__=='__main__':
 build([(k,j) for k,j in selections() if len(sys.argv)==1 or str(k) in sys.argv[1:]])
