"""Detect proper triangle crossings within each exported part in Blender."""
from pathlib import Path
import sys,numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
OUT=Path(__file__).resolve().parents[2]/"tep"
from vietnam import ROOT,types,selections,slug
sys.path.insert(0,str(ROOT/"nguon/dia-chat"))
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


numbers=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for k,j in selections():
 if numbers and str(k) not in numbers:continue
 path=OUT/(slug(k,j)+'.glb')
 assert path.exists(),path
 data,meta=read(path)
 for key,(p,f) in data.items():
  p=p.astype(float)*1000
  # Unify identical chart boundaries for intersection tests.
  p,inv=np.unique(p,axis=0,return_inverse=True)
  f=inv.reshape(-1)[f]
  b=tree(p,f)
  pairs=np.array([(x,y) for x,y in b.overlap(b) if x<y],int).reshape(-1,2)
  pairs=pairs[~(f[pairs[:,0]][:,:,None]==f[pairs[:,1]][:,None,:]).any((1,2))]
  if proper(p[f[pairs[:,0]]],p[f[pairs[:,1]]]).any():print('FOLD',path.stem,key,flush=True)
 print(path.stem,'ok',flush=True)
