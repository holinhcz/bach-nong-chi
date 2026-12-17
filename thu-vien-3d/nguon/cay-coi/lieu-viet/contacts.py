"""Validate V4 root support and expose possible bark collisions for inspection."""
from mathutils.bvhtree import BVHTree as BV
import numpy as np,json,struct,pathlib
files=list(pathlib.Path('patch/thu-vien-3d/tep').glob('lieu-*.glb'))
assert len(files)==9
for f in files:
 raw=f.read_bytes();l=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+l]);buf=raw[28+l:]
 def read(idx,n):
  a=g['accessors'][idx];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(buf,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*n,offset=b['byteOffset']).reshape((-1,3))
 data={};B={}
 for m in g['meshes']:
  if m['name'] not in ('Roots','Trunk'):continue
  p=m['primitives'][0];v=read(p['attributes']['POSITION'],3);F=read(p['indices'],1)
  B[m['name']]=BV.FromPolygons(v.tolist(),F.tolist(),all_triangles=True);data[m['name']]=(v,F)
 lod=g['extras']['lod']
 v,F=data['Roots']
 end=np.flatnonzero(np.maximum.accumulate(F.max(axis=1))[:-1] < np.minimum.accumulate(F.min(axis=1)[::-1])[::-1][1:])+1
 starts=np.r_[0,end];stops=np.r_[end,len(F)];size=stops-starts
 label=np.repeat(np.arange(len(size)),size)
 main=set(np.where(size>=[352,84,24][lod])[0])
 assert len(main)==(5 if 'non' in f.name else 7)
 touch={label[i] for i,j in B['Roots'].overlap(B['Trunk'])}
 assert main<=touch,(f,main-touch)
 assert all(v[F[starts[i]:stops[i]],1].min()<0<v[F[starts[i]:stops[i]],1].max() for i in main)
 pairs=[(label[i],label[j]) for i,j in B['Roots'].overlap(B['Roots'])]
 for _ in range(5):touch.update({a for a,b in pairs if b in touch})
 assert len(touch)==len(size),(f,set(range(len(size)))-touch)
 v,F=data['Trunk']
 hits=[(i,j) for i,j in B['Trunk'].overlap(B['Trunk']) if i<j and not set(F[i]).intersection(F[j])]
 print(f.name,'root support OK, overlapping nonadjacent triangles:',len(hits))
