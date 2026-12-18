"""Relax inverted collars, then separate crossed sprays without welding branches."""
import sys,numpy as np
from mathutils.bvhtree import BVHTree
file=sys.argv[-1]
with np.load(file) as data:
 v=data['v'];f=data['f']
ids=f.ravel();adj=np.roll(f,-1,axis=1).ravel()
degree=np.bincount(ids)
nb=[set() for _ in v]
for i,j in zip(ids,adj):nb[i].add(j)
cache={}
def local(i,j):
 if i not in cache:
  near=set(f[i])
  for _ in range(4):near.update(set().union(*(nb[k] for k in near)))
  cache[i]=near
 return bool(cache[i].intersection(f[j]))
def overlaps():
 tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 return [(i,j) for i,j in tree.overlap(tree) if i<j and set(f[i]).isdisjoint(f[j])]
def spread(w):
 return np.bincount(ids,weights=w[adj])/degree
best=1e9
for it in range(11):
 hits=overlaps()
 pairs=[(i,j) for i,j in hits if local(i,j)]
 print('folds',len(pairs),'crossings',len(hits)-len(pairs),flush=True)
 score=2*len(pairs)+len(hits)
 if score<best:best=score;result=v.copy();stale=0
 else:stale+=1
 if not pairs or stale>2:break
 damp=np.zeros(len(v))
 damp[np.unique(f[np.array(pairs)])]=.45
 damp=np.maximum(damp,.64*spread(damp))
 for k in range(2):
  inv=np.maximum(np.linalg.norm(v[ids]-v[adj],axis=1),1e-7)**(-.94 if it<5 else -.65)
  weights=np.bincount(ids,weights=inv)
  mean=np.column_stack([np.bincount(ids,weights=inv*x[adj])/weights for x in v.T])
  v+=damp[:,None]*(mean-v)
v=result.copy()
# Correct a collision by moving both sections along their local centre-line
# separation. Support falls off over neighbouring rings. Keep the better pass.
def section(i):
 near=set(f[i])
 for _ in range(2):near.update(set().union(*(nb[k] for k in near)))
 points=v[list(near)];center=points.mean(0)
 axis=np.linalg.eigh((points-center).T@(points-center))[1][:,-1]
 radius=np.median(np.linalg.norm(np.cross(points-center,axis),axis=1))
 return center,axis,radius,near
def shift(i,j):
 a,u,r,A=section(i);b,w,s,B=section(j)
 cross=np.cross(u,w);length=np.linalg.norm(cross)
 if length<.06:return
 normal=cross/length
 sep=normal@(a-b)
 gap=1.17*(r+s)-abs(sep)
 if gap<=0:return
 direction=normal*np.sign(sep)*min(.022,gap*.83)
 for near,d in [(A,direction*s/(r+s)),(B,-direction*r/(r+s))]:
  for z in near:
   delta[z]+=d;count[z]+=1
best=len(overlaps())
for it in range(6):
 delta=np.zeros_like(v);count=np.zeros(len(v))
 hits=overlaps()
 for i,j in hits:
  if not local(i,j):shift(i,j)
 if not count.any():break
 delta/=np.maximum(1,count[:,None])
 for k in range(4):
  delta+=np.column_stack([spread(x) for x in delta.T])*(count==0)[:,None]*.67
  count+=np.linalg.norm(delta,axis=1)>0
 v+=delta
 loss=len(overlaps())
 print('remaining',loss,flush=True)
 if loss<best:result=v.copy();best=loss
 if not loss or loss>best*1.55:break
np.save(file+".npy",result)
