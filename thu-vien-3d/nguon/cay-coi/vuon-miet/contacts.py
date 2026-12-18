from mathutils.bvhtree import BVHTree as BV
import numpy as np,json,struct,pathlib
files=list(pathlib.Path('patch/thu-vien-3d/tep').glob('*.glb'))
assert len(files) in (9,18,27)
for f in files:
 raw=f.read_bytes();l=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+l]);buf=raw[28+l:]
 def read(idx,n):
  a=g['accessors'][idx];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(buf,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*n,offset=b['byteOffset']).reshape((-1,3))
 data={};B={}
 for m in g['meshes']:
  p=m['primitives'][0];v=read(p['attributes']['POSITION'],3);F=read(p['indices'],1)
  B[m['name']]=BV.FromPolygons(v.tolist(),F.tolist(),all_triangles=True);data[m['name']]=(v,F)
 if 'Pads' in B:
  if 'Calyx' in B:assert not B['Calyx'].overlap(B['Pads']),f
  height=.79 if '-con' in f.name else (1.73 if '-nghieng' in f.name else 1.81)
  v,faces=data['Props']
  for k in ([.213,.436] if '-con' in f.name else [.27,.59,.843]):
   tri=faces[np.abs(v[faces,1].mean(axis=1)-k*height)<.036]
   assert len(tri) and not BV.FromPolygons(v.tolist(),tri.tolist(),all_triangles=True).overlap(B['Pads']),f
 if '-con' in f.name:
  assert not g['extras']['fruit'] and not g['extras']['focus'] and not {'Fruit','Peduncle','Calyx'}.intersection(B)
  if 'Pads' in B:assert B['Pads'].overlap(B['Roots']) and B['Pads'].overlap(B['Trunk'])
  else:assert B['Trunk'].overlap(B['Roots']) and B['Leaves'].overlap(B['Trunk'])
  print(f.name,'sapling OK');continue
 labels={}
 for name in ['Peduncle','Fruit']:
  v,F=data[name]
  end=np.flatnonzero(np.maximum.accumulate(F.max(axis=1))[:-1] < np.minimum.accumulate(F.min(axis=1)[::-1])[::-1][1:])+1
  labels[name]=np.searchsorted(end,np.arange(len(F)),side='right')
 def links(a,b):
  return {(int(labels[a][i]),int(labels[b][j]) if b in labels else -1) for i,j in B[a].overlap(B[b])}
 P='Peduncle';A='Fruit'
 touch={i for i,j in links(P,'Pads' if 'Pads' in B else 'Trunk')}
 if 'Twigs' in B:touch.update(i for i,j in links(P,'Twigs'))
 pairs=links(P,P)
 for _ in range(4):touch.update({i for i,j in pairs if j in touch})
 ids={i for i,j in links(A,P) if j in touch}
 hits={(i,j) for i,j in links(A,A) if i<j}
 tags=g['extras']['tags']
 problems=set(range(len(tags)))-ids
 for name in ['Trunk','Petioles','Twigs','Leaves','Blossoms','Pads']:
  if name in B:problems.update(i for i,_ in links(A,name))
 problems.update(max(i,j) for i,j in hits)
 bad=sorted(set(tags[i] for i in problems))
 print(f.name,len(tags),'skip',bad,'missing',sorted(set(range(len(tags)))-ids)[:10],'fruit',sorted(hits)[:4],flush=True)
 assert not bad,f
