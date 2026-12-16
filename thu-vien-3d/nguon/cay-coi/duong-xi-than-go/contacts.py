"""Blender background validation of physical contact, separate from welded topology."""
from pathlib import Path
import numpy as np,json,struct
from mathutils.bvhtree import BVHTree
from collections import Counter
files=sorted(Path('patch/thu-vien-3d/tep').glob('duong-xi-*.glb'))
assert len(files)==9
for f in files:
 raw=f.read_bytes()
 length=struct.unpack_from('<I',raw,12)[0]
 g=json.loads(raw[20:20+length]);data=raw[length+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 trees={};links={};ground=set()
 for m in g['meshes']:
  name=m['name']
  if name in ('Veins','Leaves','Sori'):continue
  p=m['primitives'][0];F=read(p['indices']).reshape(-1,3)
  V=read(p['attributes']['POSITION'])
  parent=list(range(len(V)))
  def root(x):
   while parent[x]!=x:x=parent[x]
   return x
  for i,j,k in F:
   parent[root(j)]=root(i);parent[root(k)]=root(i)
  labels=[(name,root(t)) for t in F[:,0]]
  tree=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
  for comp in set(labels):links[comp]=set()
  for t in np.nonzero(V[:,1]<=0)[0]:
   ground.add((name,root(t)))
  trees[name]=(tree,labels)
 for a,(t,L) in trees.items():
  for b,(s,M) in trees.items():
   if a>b:continue
   for i,j in t.overlap(s):
    if L[i]==M[j]:continue
    links[L[i]].add(M[j]);links[M[j]].add(L[i])
 trunk={key for key in links if key[0]=='Trunk'}
 assert len(trunk)==1
 assert sum(1 for group in links if group[0]=='Rachis' and links[group]&trunk)==g['extras']['fronds']
 def reachable(seeds):
  seen=set(seeds);todo=list(seeds)
  while todo:
   for k in links[todo.pop()]:
    if k not in seen:seen.add(k);todo.append(k)
  return seen
 woody=reachable(trunk)
 floating=set(links)-reachable(ground|trunk)
 print(f.name,len(links),'components;',len(floating),'isolated;',Counter(k for k,i in set(links)-woody))
 assert not floating
 assert all(name=='Ground' for name,i in set(links)-woody)
