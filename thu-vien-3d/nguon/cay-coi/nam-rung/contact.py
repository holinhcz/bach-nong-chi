"""Check exported GLB geometry, including all three levels, inside Blender."""
from pathlib import Path
import sys,numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fungi import Model,OUT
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

for k in range(9):
 for lod in range(3):
  m=Model(k,lod);m.build()
  label=m.stem+['','-lod1','-lod2'][lod]
  data,meta=read(OUT/(label+'.glb'))
  assert meta['first']==m.first,label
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
  cap='Ears' if k==5 else 'Fans' if k==6 else 'Caps'
  base='Bark' if k>=5 else 'Humus'
  tops=[tree(*t) for t in parts[cap]]
  neck=[tree(*t) for t in parts['Stems']]
  assert len(tops)==len(neck)
  for i,(p,f) in enumerate(parts[cap]):
   # Equal ring counts above and below the rolled rim, then two pole vertices.
   pole=len(p)-2
   sides=max(f[0])
   cut=(pole-sides)//2
   upper=tree(p,f[np.all((f<cut)|(f==pole),axis=1)])
   assert tops[i].overlap(neck[i]),(label,'stem gap',i)
   assert not tops[i].overlap(bvh[base]),(label,"embedded cap",i)
   assert tops[i].overlap(bvh[base]) or neck[i].overlap(bvh[base]),(label,'floating',i)
   assert not upper.overlap(bvh['Stems']),(label,'protruding stem',i)
   assert 'Gills' not in bvh or not upper.overlap(bvh['Gills']),(label,'protruding gills',i)
   for j in range(len(tops)):
    if j<i:assert not tops[i].overlap(tops[j]),(label,'caps',i,j)
    if j!=i:assert not tops[i].overlap(neck[j]),(label,'other stem',i,j)
   pairs=np.array([(x,y) for x,y in tops[i].overlap(tops[i]) if x<y],dtype=int).reshape(-1,2)
   pairs=pairs[~(f[pairs[:,0]][:,:,None]==f[pairs[:,1]][:,None,:]).any((1,2))]
   crossed=proper(p[f[pairs[:,0]]].astype(float),p[f[pairs[:,1]]].astype(float))
   assert not crossed.any(),(label,'fold',i)
  for key,target in [('Litter',base),('Moss',base),('Gills',cap),('Scales',cap),('Veil','Stems')]:
   if key not in parts:continue
   marked={a for a,b in bvh[key].overlap(bvh[target])}
   start=0
   for i,(p,f) in enumerate(parts[key]):
    assert any(a in marked for a in range(start,start+len(f))),(label,key,i,'detached')
    start+=len(f)
  print('Verified contacts',label,len(tops),flush=True)
