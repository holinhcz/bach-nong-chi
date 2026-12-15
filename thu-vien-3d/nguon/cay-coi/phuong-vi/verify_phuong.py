from pathlib import Path
import json,struct,numpy as np
models=sorted(Path('patch/thu-vien-3d/tep').glob('phuong-*.glb'))
assert len(models)==9
for f in models:
 raw=f.read_bytes()
 magic,ver,total,length=struct.unpack('<4s3I',raw[:16]);assert magic==b'glTF' and total==len(raw)
 g=json.loads(raw[20:20+length]);data=raw[length+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 names={m['name'] for m in g['meshes']}
 assert {'Trunk','Roots','Boughs','Twigs','Leaves'}.issubset(names)
 assert ('Fruit' in names)==(not f.name.startswith('phuong-non') and 'lod2' not in f.name)
 assert ('Litter' in names)==('Grass' in names)==('lod2' not in f.name)
 assert g['images'] and ('Blossoms' in names)==f.name.startswith('phuong-do')
 nt=0;coords={}
 for mesh in g['meshes']:
  p=mesh['primitives'][0];idx=read(p['indices']).ravel();nt+=len(idx)//3
  v,n,c=[read(p['attributes'][key]) for key in ['POSITION','NORMAL','COLOR_0']]
  coords[mesh['name']]=v
  assert len(idx)%3==0 and idx.max()<len(v)==len(n)==len(c) and np.isfinite(v).all()
  assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.001
  if 'TEXCOORD_0' in p['attributes']:assert np.isfinite(read(p['attributes']['TEXCOORD_0'])).all()
  assert np.all(np.isfinite(c)) and np.all(np.isfinite(n))
  if mesh["name"]=="Leaves":
   assert g['materials'][p['material']]['alphaMode']=='MASK'
   assert 'TEXCOORD_0' in p['attributes']
 from scipy.spatial import cKDTree
 stride=g['extras']['leafVertices']
 foliage=coords['Leaves'].reshape(-1,stride,3)
 starts=foliage[:,1] if stride>6 else (foliage[:,0]+foliage[:,1])/2
 wood=np.vstack([coords[k] for k in ('Trunk','Boughs','Twigs')])
 distances=cKDTree(wood).query(starts)[0]
 assert distances.max()<.00001,(f,distances.max())
 assert len(np.unique(np.round(starts,4),axis=0))>=g['extras']['clusters']
 print(f.name,nt,'triangles',len(starts),'fronds',g['extras']['flowers'],'flowers',g['extras']['pods'],'pods')
