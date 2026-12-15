from pathlib import Path
import json,struct,numpy as np
models=sorted(Path('patch/thu-vien-3d/tep').glob('bang-*.glb'))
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
 assert ('Fruit' in names)==(not f.name.startswith('bang-non') and 'lod2' not in f.name)
 assert ('Litter' in names)==('Grass' in names)==('lod2' not in f.name)
 assert ('images' in g)==('lod' not in f.name)
 nt=0;coords={}
 for mesh in g['meshes']:
  p=mesh['primitives'][0];idx=read(p['indices']).ravel();nt+=len(idx)//3
  v,n,c=[read(p['attributes'][key]) for key in ['POSITION','NORMAL','COLOR_0']]
  coords[mesh['name']]=v
  assert len(idx)%3==0 and idx.max()<len(v)==len(n)==len(c) and np.isfinite(v).all()
  assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.001
  if 'TEXCOORD_0' in p['attributes']:assert np.isfinite(read(p['attributes']['TEXCOORD_0'])).all()
  assert np.all(np.isfinite(c)) and np.all(np.isfinite(n))
  if mesh["name"]=="Leaves":assert len(idx)//3%g['extras']['leafTriangles']==0
 # Every blade must have its base at the end of a limb, even at long range.
 from scipy.spatial import cKDTree
 step={'21':19,'8':9,'3':5}[str(g['extras']['leafTriangles'])]
 verts=coords['Leaves']
 assert len(verts)%step==0
 starts=verts[0::step]
 tips=np.unique(starts,axis=0)
 assert len(tips)==g['extras']['clusters']*g['extras']['shootNodes']
 wood=np.vstack([coords[key] for key in ('Trunk','Boughs','Twigs')])
 dist=cKDTree(wood).query(tips)[0]
 assert dist.max()<.00001,(f,dist.max(),sum(dist>.00001))
 print(f.name,nt,'triangles',len(starts),'leaves',len(tips),'shoot nodes')
 if step==19:
  # Signed angle from the petiole to the leaf tip in the rest pose, y up.
  delta=verts[18::step]-starts
  angle=np.degrees(np.arctan2(delta[:,1],np.linalg.norm(delta[:,[0,2]],axis=1)))
  assert -10<np.median(angle)<0 and np.mean(angle>20)<.16
  print('  median %.1f degrees, %.2f%% above 20 degrees'%(np.median(angle),100*np.mean(angle>20)))
