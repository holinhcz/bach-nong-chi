from pathlib import Path
import json,struct,numpy as np
models=sorted(Path('patch/thu-vien-3d/tep').glob('thong-*.glb'))
assert len(models)==15
for f in models:
 raw=f.read_bytes()
 magic,ver,total,length=struct.unpack('<4s3I',raw[:16]);assert magic==b'glTF' and total==len(raw)
 g=json.loads(raw[20:20+length]);data=raw[length+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 names={m['name'] for m in g['meshes']}
 assert {'Trunk','Twigs','Boughs'}.issubset(names)
 assert 'Leaves' in names and ('Candles' in names)==('lod2' not in f.name)
 assert ('Cones' in names)==(not f.name.startswith('thong-non') and 'lod2' not in f.name)
 assert 'Roots' in names and ('Grass' in names)==('lod2' not in f.name)
 assert ('images' in g)==('lod' not in f.name)
 nt=0
 for mesh in g['meshes']:
  p=mesh['primitives'][0];idx=read(p['indices']).ravel();nt+=len(idx)//3
  v,n,c=[read(p['attributes'][key]) for key in ['POSITION','NORMAL','COLOR_0']]
  assert len(idx)%3==0 and idx.max()<len(v)==len(n)==len(c) and np.isfinite(v).all()
  assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.001
  if 'TEXCOORD_0' in p['attributes']:assert np.isfinite(read(p['attributes']['TEXCOORD_0'])).all()
  if mesh['name']=='Trunk' and f.name.startswith('thong-song-doi'):
   # Cut at the two branches above the crotch and weld texture seams by position.
   _,reindex=np.unique(v.round(5),axis=0,return_inverse=True)
   triangles=idx.reshape(-1,3)
   low=triangles[np.max(v[triangles,1],axis=1)<2.34]
   edges=np.vstack([low[:,[0,1]],low[:,[1,2]],low[:,[2,0]]])
   middle=edges[(v[edges,1].min(axis=1)>.001)&(v[edges,1].max(axis=1)<1.725)]
   e=reindex.ravel()[middle]
   undirected,count=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
   assert len(undirected)>50 and np.all(count==2),(f,len(undirected),np.sum(count!=2))
   assert len(np.unique(e,axis=0))==len(e)
 print(f.name,nt)
