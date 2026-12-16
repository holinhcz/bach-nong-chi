from pathlib import Path
import json,struct,numpy as np
from mathutils.bvhtree import BVHTree

files=sorted(Path('patch/thu-vien-3d/tep').glob('tre-*.glb'))
assert len(files)==15
centers={}
for f in files:
 raw=f.read_bytes()
 size=struct.unpack_from('<I',raw,12)[0]
 g=json.loads(raw[20:20+size]);data=raw[28+size:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b.get('byteOffset',0)+a.get('byteOffset',0):],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*dict(VEC3=3,VEC2=2,VEC4=4,SCALAR=1)[a['type']]).reshape(a['count'],-1)
 assert g['asset']['generator'].endswith('V5')
 nt=0
 for mesh in g['meshes']:
  p=mesh['primitives'][0];idx=read(p['indices']).reshape(-1,3);nt+=len(idx)
  pos=read(p['attributes']['POSITION']);normals=read(p['attributes']['NORMAL'])
  assert np.isfinite(pos).all() and idx.max()<len(pos) and np.max(abs(np.linalg.norm(normals,axis=1)-1))<.001
  if 'Lea' not in mesh['name']:continue
  pos=read(p['attributes']['POSITION'])
  k=6 if g['extras']['lod'] else 18
  blades=pos.reshape(-1,k,3)
  trees=[]
  for mesh in g['meshes']:
   if mesh['name'] in ['Branches','Culms','Thorns']:
    prim=mesh['primitives'][0]
    trees.append(BVHTree.FromPolygons(read(prim['attributes']['POSITION']).tolist(),read(prim['indices']).reshape(-1,3).tolist(),all_triangles=True))
  gaps=np.array([min(t.find_nearest(pt)[-1] for t in trees) for pt in (blades[:,0]+blades[:,1 if k==6 else 2])*.5])
  print(f.stem,len(blades),round(100*np.median(gaps),2),round(100*(gaps>.05).mean(),1),round(gaps.max()*100,3))
  assert g['materials'][p['material']]['alphaMode']=='MASK'
  assert gaps.max()<.01
  bases=(blades[:,0]+blades[:,1 if k==6 else 2])*.5
  if g['extras']['lod']<2:
   key=f.stem.replace('-lod1','')
   if key in centers:assert np.allclose(bases,centers[key],atol=1e-5)
   centers[key]=bases
  assert 'TEXCOORD_0' in p['attributes']
 print('Triangles',f.name,nt)
