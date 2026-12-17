"""Check exported GLB geometry, including all three levels, inside Blender."""
from pathlib import Path
import sys,numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timber import Model,OUT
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

for k in range(3):
 for lod in range(3):
  m=Model(k,lod);m.build()
  label=m.stem+['','-lod1','-lod2'][lod]
  data,meta=read(OUT/(label+'.glb'))

  parts={};bvh={}
  for key,objects in m.parts.items():
   # Recover individual specimens from the combined primitive, verifying
   # that its vertex order and triangle spans match the file on disk.
   p,f=data[key];p=p*1000
   n=r=0;parts[key]=[]
   for po,fo,c in objects:
    a=p[n:n+len(po)];b=f[r:r+len(fo)].astype(int)-n
    assert np.array_equal(b,fo) and np.max(abs(a-po[:,[0,2,1]]*[1,1,-1]))<.0001,(label,key)
    parts[key].append((a,b))
    n+=len(po);r+=len(fo)
   assert (n,r)==(len(p),len(f)),(label,key)
   bvh[key]=tree(p,f)
  bark=bvh['Bark']
  for key in ['Limbs','Flakes','Conks','Spores','Roots']:
   if key not in parts:continue
   missing=[i for i,obj in enumerate(parts[key]) if (key!='Limbs' or i%2==0) and not tree(*obj).overlap(bark)]
   assert not missing,(label,key,missing)
  for key in ['Bark','Rot','Endgrain','Fracture','Limbs','Conks','Flakes','Roots']:
   if key not in parts:continue
   p,f=data[key];p=p.astype(float)*1000
   pairs=np.array([(x,y) for x,y in bvh[key].overlap(bvh[key]) if x<y],dtype=int).reshape(-1,2)
   pairs=pairs[~(f[pairs[:,0]][:,:,None]==f[pairs[:,1]][:,None,:]).any((1,2))]
   crossed=proper(p[f[pairs[:,0]]],p[f[pairs[:,1]]])
   assert not crossed.any(),(label,key,'folds',crossed.sum())
  if 'Rot' in bvh:
   for q in ['Bark','Roots','Limbs','Conks','Flakes','Moss']:
    if q in bvh:assert not bvh[q].overlap(bvh['Rot']),(label,q,'inside hollow')
  missing=set(range(len(parts["Moss"][0][1])//4))-{i//4 for i,j in bvh["Moss"].overlap(bark)}
  assert not missing,(label,'moss',len(missing))
  print('Done',label,flush=True)
