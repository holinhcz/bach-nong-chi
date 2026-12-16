"""Blender 4.3. Read only. Verify all 15 meshes, including nut attachment at each LOD."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
from itertools import combinations
import numpy as np,json,struct
def build(v,f):
 return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
files=sorted(Path('patch/thu-vien-3d/tep').glob('dua-*.glb'))
tot=0
errors=[]
assert len(files)==15
for path in files:
 lod=2 if 'lod2' in path.name else 1 if 'lod1' in path.name else 0
 raw=path.read_bytes()
 nb,=struct.unpack('<I',raw[12:16]);g=json.loads(raw[20:20+nb]);buf=raw[28+nb:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  dtype={5126:'f',5123:'H',5125:'I'}[a['componentType']]
  return np.frombuffer(buf,dtype=dtype,count=b['byteLength']//np.dtype(dtype).itemsize,offset=b['byteOffset']).reshape((-1,3))
 data={m['name']:(read(p['attributes']['POSITION']),read(p['indices'])) for m in g['meshes'] for p in m['primitives']}
 if 'Fruit' not in data:continue
 meshes={k:build(v,f) for k,(v,f) in data.items()}
 v,f=data['Fruit']
 nv=[150,72,54][lod];nf=[270,120,90][lod]
 nuts=[build(v[i*nv:(i+1)*nv],part-i*nv) for i,part in enumerate(f.reshape((-1,nf,3)))]
 assert len(nuts)==(36 if 'sai-qua' in path.name else 10)
 fruit=v.reshape((-1,nv,3))
 ring=[15,12,9][lod]
 length=np.linalg.norm(fruit[:,:ring].mean(1)-fruit[:,-ring:].mean(1),axis=1)
 assert .26 < length.min() <= length.max() <= .482,(path.name,length.min(),length.max())
 print(path.name,'fruit length in cm:',round(length.min()*100),round(length.max()*100))
 tot+=len(nuts)
 for i,j in combinations(range(len(nuts)),2):
  if nuts[i].overlap(nuts[j]):errors.append((path.name,i+1,j+1))
 for name in ['Bunch','Crown','Rachis','Trunk','Leaves']:
  hits=[i+1 for i,n in enumerate(nuts) if bool(n.overlap(meshes[name]))!=(name=='Bunch')]
  if hits:errors.append((path.name,name,hits))
print('Checked',tot,'fruit instances. Errors:',errors,flush=True)
assert tot==168 and not errors
