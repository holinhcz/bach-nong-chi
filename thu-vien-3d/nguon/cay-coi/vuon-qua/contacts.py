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
 if '-con' in f.name:
  assert not g['extras']['fruit'] and not g['extras']['focus'] and not {'Fruit','Peduncle','Calyx'}.intersection(B)
  assert B['Trunk'].overlap(B['Roots']) and ((B['Trunk'].overlap(B['Petioles']) and B['Leaves'].overlap(B['Petioles'])) if f.name.startswith(('khe','du-du')) else B['Leaves'].overlap(B['Trunk']))
  print(f.name,'sapling OK');continue
 labels={}
 for name in ['Peduncle','Fruit']:
  v,F=data[name]
  end=np.flatnonzero(np.maximum.accumulate(F.max(axis=1))[:-1] < np.minimum.accumulate(F.min(axis=1)[::-1])[::-1][1:])+1
  labels[name]=np.searchsorted(end,np.arange(len(F)),side='right')
 def links(a,b):
  return {(int(labels[a][i]),int(labels[b][j]) if b in labels else -1) for i,j in B[a].overlap(B[b])}
 P='Peduncle';A='Fruit'
 touch={i for i,j in links(P,'Trunk')}
 pairs=links(P,P)
 for _ in range(4):touch.update({i for i,j in pairs if j in touch})
 ids={i for i,j in links(A,P) if j in touch}
 hits={(i,j) for i,j in links(A,A) if i<j}
 print(f.name, 'missing',sorted(set(range(len(g['extras']['fruit'])))-ids),'collisions',hits,'foliage',links(A,'Leaves'),'wood',links(A,'Trunk'),'other',[(n,links(A,n)) for n in ('Petioles','Twigs','Blossoms') if n in B and links(A,n)],flush=True)
 assert len(ids)==len(g['extras']['fruit']) and not hits and not links(A,'Leaves') and not links(A,'Trunk'),f

 for n in ('Petioles','Twigs','Blossoms'):
  if n in B:assert not links(A,n),f
