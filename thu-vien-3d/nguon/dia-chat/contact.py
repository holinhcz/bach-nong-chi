"""Check exported GLB geometry, including all three levels, inside Blender."""
from pathlib import Path
import sys,numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
OUT=Path(__file__).resolve().parents[2]/"tep"
from check import read
from mathutils.bvhtree import BVHTree

def tree(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def proper(A,B):
 # Strict interior edge-face crossings only, excluding touches and near-coplanar pairs.
 good=np.zeros(len(A),bool)
 for tri,side in [(A,B),(B,A)]:
  start=side
  d=np.roll(side,-1,axis=1)-start
  a,b,c=tri[:,0:1],tri[:,1:2],tri[:,2:3]
  e,f=b-a,c-a
  h=np.cross(d,f)
  def dot(u,v):return (u*v).sum(-1)
  det=dot(e,h)
  valid=abs(det)>1e-10
  det[~valid]=1
  u=dot(start-a,h)/det
  q=np.cross(start-a,e)
  v=dot(d,q)/det
  t=dot(f,q)/det
  good|=(valid&(u>.00001)&(v>.00001)&(u+v<.99999)&(t>.00001)&(t<.99999)).any(1)
 return good


from catalog import slug
numbers=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n in list(map(int,numbers)) or range(144):
 path=OUT/(slug(*divmod(n,3))+'.glb')
 data,meta=read(path)
 label=path.stem
 meshes={k:(p.astype(float)*1000,f.astype(int)) for k,(p,f) in data.items()}
 bodies={k:tree(*v) for k,v in meshes.items()}
 shells=[key for key in meshes if key=='Rock' or key.startswith('Pebble')]
 for i,key in enumerate(shells):
  for other in shells[i+1:]:
   assert not bodies[key].overlap(bodies[other]),(label,key,other)
  p,f=meshes[key]
  # Unify identical chart boundaries for intersection tests.
  p,inv=np.unique(p,axis=0,return_inverse=True)
  f=inv.reshape(-1)[f]
  b=tree(p,f)
  pairs=np.array([(x,y) for x,y in b.overlap(b) if x<y],int).reshape(-1,2)
  pairs=pairs[~(f[pairs[:,0]][:,:,None]==f[pairs[:,1]][:,None,:]).any((1,2))]
  assert not proper(p[f[pairs[:,0]]],p[f[pairs[:,1]]]).any(),(label,key)
  if n//3 not in (43,45):assert p[:,1].min()<1.e-5
 print(label,'ok',len(shells),'shells',flush=True)
