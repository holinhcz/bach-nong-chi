"""Fit the expanded leaflets using Blender BVHs. All rotations pivot at the rachis."""
import sys
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import sway

def wind(p,t):
 # Modelling coordinates are Z-up, while the viewer uses Y-up.
 q=p[:,[0,2,1]].copy()
 q[:,2]*=-1
 q=sway(q,t)
 q[:,2]*=-1
 return q[:,[0,2,1]]

def tree(p,f):
 return BVHTree.FromPolygons(p.tolist(),f,all_triangles=True)

def fit(path):
 d=np.load(path)
 leaves=d['leaves'].copy()
 rows,cols=d['shape']
 roots=leaves[:,:cols].mean(1)
 faces=d['faces'].tolist()
 wood=tree(d['wood'],d['wood_f'].tolist())
 axes=tree(d['axes'],d['axes_f'].tolist())
 # Let each leaflet enter its own petiole, but keep its blade clear of other axes.
 outer=faces[2*(cols-1)*max(1,int((rows-1)*.125)):]
 count=len(leaves)
 bvh=[tree(p,faces) for p in leaves]
 lo,hi=leaves.min(1),leaves.max(1)
 poses=[]
 def conflicts(i,p,b):
  hits=np.flatnonzero(((hi>=p.min(0)) & (lo<=p.max(0))).all(1))
  problems={j for j in hits if i!=j and b.overlap(bvh[j])}
  if poses and not problems:
   # Sample after the static pass. Triangulated curved surfaces can cross
   # in motion even if the underlying deformation field is continuous.
   for t,cache in poses:
    trial=tree(wind(p, t),faces) if b is not bvh[i] else cache[i]
    problems.update(j for j in hits if i!=j and trial.overlap(cache[j]))
  return list(problems)
 def hard(p,b):
  if b.overlap(wood):return 100
  if tree(p,outer).overlap(axes):return 10
  return 0
 def scores():
  return np.array([hard(p,bvh[i])+len(conflicts(i,p,bvh[i])) for i,p in enumerate(leaves)])
 diff=scores()
 print('Initial leaf fit',sum(diff>0),flush=True)
 # Small changes in inclination and bearing first, then variable length,
 # camber and width in the crowded inner crown.
 for sweep in range(9):
  for i in np.argsort(-diff,kind='stable'):
   if not diff[i]:break
   p=leaves[i]
   cost=hard(p,bvh[i])+len(conflicts(i,p,bvh[i]))
   if cost==0:continue
   base=roots[i]
   delta=p-base
   t=np.repeat(np.linspace(0,1,rows),cols)[:,None]
   side=p[cols*2-1]-p[cols]
   side/=np.linalg.norm(side)
   mid=delta.reshape(rows,cols,3).mean(1)
   dir=mid[rows//2]/np.linalg.norm(mid[rows//2])
   up=np.cross(dir,side)
   up/=np.linalg.norm(up)
   span=np.repeat(mid,cols,axis=0)
   span[:cols]=0
   width=delta-span
   seed=np.random.default_rng(1001+193*i+sweep*1977)
   target=None
   for j in range(105+sweep*72):
    a=min(1.,(j+6)/96+(sweep if not poses else 0)*.16)
    az,tilt,roll,bend=seed.uniform(-1,1,4)*a
    scale=1-seed.uniform(0,.23+sweep*.08)*a
    # Rodrigues rotation. Keep the base centre on its original node.
    w=.48*az*up+.68*tilt*side+.64*roll*dir
    theta=np.linalg.norm(w)
    axis=w/max(theta,1e-9)
    v=span*scale+width*(1-a*seed.uniform(0,.29))+.18*bend*t*t*np.linalg.norm(mid[-1])*up
    q=base+v*np.cos(theta)+np.cross(axis,v)*np.sin(theta)+(v@axis)[:,None]*axis*(1-np.cos(theta))
    if q[:,2].min()<.003:continue
    b=tree(q,faces)
    value=hard(q,b)
    if value>=cost:continue
    value+=len(conflicts(i,q,b))
    if value<cost:
     cost,target=value,(q,b)
     if not cost:break
   if target is not None:
    leaves[i],bvh[i]=target
    for t,cache in poses:cache[i]=tree(wind(leaves[i],t),faces)
    lo[i],hi[i]=leaves[i].min(0),leaves[i].max(0)
  diff=scores()
  print('Fit pass',sweep,'unresolved',[(int(i),int(diff[i])) for i in np.flatnonzero(diff)][:28],flush=True)
  if not diff.any() and not poses:
   for t in (.68,1.41,2.5,3.72,5.24,6.83):
    moved=wind(leaves.reshape(-1,3),t).reshape(leaves.shape)
    poses.append((t,[tree(p,faces) for p in moved]))
   diff=scores()
  if not diff.any():break
 if diff.any():raise ValueError('Unresolved leaf contact')
 np.save(path+'.npy',leaves)

if __name__=='__main__':fit(sys.argv[-1])
