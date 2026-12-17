"""Blender geometry pass. Relax local foldovers without welding unrelated branches."""
import sys,numpy as np
from mathutils.bvhtree import BVHTree
file=sys.argv[-1]
with np.load(file) as data:
 v=data['v'];f=data['f']
# Only fix local folds. Crossings of different sprays in the canopy are independent.
ids=f.ravel();adj=np.roll(f,-1,axis=1).ravel()
degree=np.bincount(ids)
nb=[set() for i in v]
for i,j in zip(ids,adj):nb[i].add(j)
cache={}
def local(i,j):
 if i not in cache:
  near=set(f[i])
  for _ in range(4):near.update(set().union(*(nb[k] for k in near)))
  cache[i]=near
 return bool(cache[i].intersection(f[j]))
original=v.copy()
best=1e9
for it in range(8):
 tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(f[i]).intersection(f[j]) and local(i,j)]
 print('folds',len(pairs),flush=True)
 if len(pairs)<best:best=len(pairs);result=v.copy()
 if not pairs or len(pairs)>best*1.4:break
 affected=np.unique(f[np.array(pairs)])
 damp=np.zeros(len(v))
 damp[affected]=.48
 damp=np.maximum(damp,.69*np.bincount(ids,weights=damp[adj])/np.bincount(ids))
 for k in range(2):
  inv=1/np.maximum(np.linalg.norm(v[ids]-v[adj],axis=1),1e-7)
  degree=np.bincount(ids,weights=inv)
  mean=np.column_stack([np.bincount(ids,weights=inv*x[adj])/degree for x in v.T])
  v+=damp[:,None]*(mean-v)
np.save(file+".npy",result*.87+original*.13)
