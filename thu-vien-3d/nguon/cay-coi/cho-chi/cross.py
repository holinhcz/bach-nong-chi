from pathlib import Path
import numpy as np,struct,json
from mathutils.bvhtree import BVHTree
for file in sorted(Path('patch/thu-vien-3d/tep').glob('cho-*.glb')):
 raw=bytearray(file.read_bytes());size=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+size]);data=memoryview(raw)[28+size:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 M={m['name']:m['primitives'][0] for m in g['meshes']}
 def geo(k):
  p=M[k];return read(p['attributes']['POSITION']),read(p['indices']).reshape(-1,3)
 def BV(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 v,f=geo('Trunk')
 # Relax only intersections introduced by simplification, leaving distant ridges untouched.
 a=f.ravel();b=np.roll(f,1,axis=1).ravel()
 a,b=np.r_[a,b],np.r_[b,a]
 touched=np.zeros(len(v),dtype=bool)
 for step in range(40):
  s=BV(v,f)
  hits=[(i,j) for i,j in s.overlap(s) if i<j and not set(f[i])&set(f[j])]
  if not hits:break
  mask=np.zeros(len(v),dtype=bool)
  mask[f[np.asarray(hits)].ravel()]=True
  if step%4==3:mask[b[mask[a]]]=True
  touched|=mask
  if step>=6 and "dai-thu-lod2" in file.name:
   normals=read(M["Trunk"]["attributes"]["NORMAL"])
   v[mask]+=.032*normals[mask]
  acc=np.zeros_like(v)
  np.add.at(acc,a,v[b])
  v[mask]=.5*v[mask]+.5*acc[mask]/np.bincount(a)[mask,None]
 print(file.name,'crossings',len(hits),'relaxed',touched.sum())
 assert not hits
 if touched.any():
  primitive=M['Trunk']
  normals=read(primitive['attributes']['NORMAL'])
  nf=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
  acc=np.zeros_like(v)
  for i in range(3):np.add.at(acc,f[:,i],nf)
  adj=touched.copy()
  adj[b[touched[a]]]=True
  n=acc[adj]
  normals[adj]=n/np.linalg.norm(n,axis=1,keepdims=True)
  pos=g['accessors'][primitive['attributes']['POSITION']]
  pos['min']=v.min(axis=0).tolist()
  pos['max']=v.max(axis=0).tolist()
  head=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
  head+=b' '*(-len(head)%4)
  file.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(head)+len(data),len(head),0x4e4f534a)+head+raw[20+size:])
 for k in ('Boughs','Roots','Fern','Ivy','Deadwood'):
  if k in M:
   count=len(s.overlap(BV(*geo(k))))
   assert count>0,(file,k)
   print(k,count,end=' ')
 print()
 # Check each component individually, including indirect connections through the parent.
 # The wood builder emits each branch as a tube and its own matching end cap.
 for k in ['Boughs','Roots']:
  if k not in M:continue
  p,q=geo(k)
  cum=np.maximum.accumulate(q.max(axis=1))
  comp=np.cumsum(np.r_[True,cum[:-1]<q[1:].min(axis=1)])
  if k=='Boughs':comp=(comp+1)//2
  tree=BV(p,q)
  hits=set(comp[i] for i,j in tree.overlap(s))
  connections={ (comp[i],comp[j]) for i,j in tree.overlap(tree) if comp[i]!=comp[j]}
  while True:
   more={a for a,b in connections if b in hits}-hits
   if not more:break
   hits.update(more)
  missing=set(comp)-hits
  print(k,'attached',len(hits),'of',int(comp.max()))
  assert not missing,(file,k,missing)
