"""Check exported GLB geometry, including all three levels, inside Blender."""
from pathlib import Path
import sys,numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
OUT=Path(__file__).resolve().parents[3]/"tep"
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


def objects(f):
 # Disjoint pieces are packed in increasing, contiguous vertex ranges.
 left=np.maximum.accumulate(f.max(1))[:-1]
 right=np.minimum.accumulate(f.min(1)[::-1])[::-1][1:]
 return np.r_[0,np.nonzero(left<right)[0]+1,len(f)]

paths=sorted(OUT.glob('go-muc-*.glb'))
assert len(paths)==9
for path in paths:
 data,meta=read(path)
 label=path.stem
 meshes={k:(p.astype(float)*1000,f.astype(int)) for k,(p,f) in data.items()}
 bodies={k:tree(*v) for k,v in meshes.items()}
 body=bodies['Timber']
 for key,(p,f) in meshes.items():
  if key=='Timber':continue
  marked=np.zeros(len(f),bool)
  marked[[a for a,b in bodies[key].overlap(body)]]=True
  ranges=objects(f)
  miss=np.flatnonzero(~np.logical_or.reduceat(marked,ranges[:-1]))
  assert not len(miss),(label,key,'detached',miss[:8])
 for key in ['Timber','Conks','Flakes','Fibres','Leaves']:
  if key not in meshes:continue
  p,f=meshes[key]
  pairs=np.array([(x,y) for x,y in bodies[key].overlap(bodies[key]) if x<y],dtype=int).reshape(-1,2)
  pairs=pairs[~(f[pairs[:,0]][:,:,None]==f[pairs[:,1]][:,None,:]).any((1,2))]
  idx=np.searchsorted(objects(f)[1:],pairs,side='right')
  if key not in ['Timber','Conks']:
   pairs=pairs[idx[:,0]==idx[:,1]]
  crossed=proper(p[f[pairs[:,0]]],p[f[pairs[:,1]]])
  assert not crossed.any(),(label,key,'folds',crossed.sum())
 p,f=meshes['Timber']
 flat=p[f[(p[f,1]<.00001).all(1)]]
 a,b,c=flat.transpose(1,0,2)
 area=np.linalg.norm(np.cross(b-a,c-a),axis=1).sum()/200
 assert area>0 and flat[:,:,0].min()<0<flat[:,:,0].max(),label
 print(label,'cm2',round(area,1), 'contact X',np.round([flat[:,:,0].min(),flat[:,:,0].max()]),flush=True)
