"""Check topology, counts, GLB dimensions and the junctions of the stone."""
from pathlib import Path
import json,struct
import numpy as np

def read(path):
 raw=path.read_bytes()
 magic,version,size,n=struct.unpack_from('<4sIII',raw)
 assert magic==b'glTF' and version==2 and size==len(raw)
 g=json.loads(raw[20:20+n])
 def load(i):
  a=g['accessors'][i]
  v=g['bufferViews'][a['bufferView']]
  t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  return np.frombuffer(raw,t,v['byteLength']//np.dtype(t).itemsize,28+n+v['byteOffset']).reshape(a['count'],-1)
 assert len(g['images'])==len(g['textures'])==3
 for im in g['images']:
  view=g['bufferViews'][im['bufferView']]
  off=28+n+view['byteOffset']
  assert raw[off:off+2]==bytes.fromhex('ffd8')
  assert raw[off+view['byteLength']-2:off+view['byteLength']]==bytes.fromhex('ffd9')
 parts={}
 for mesh in g['meshes']:
  name=mesh['name'];p=mesh['primitives'][0]
  attr={k:load(v) for k,v in p['attributes'].items()}
  pos=attr['POSITION']
  f=load(p['indices']).reshape(-1,3)
  assert f.max()<len(pos) and all(len(a)==len(pos) and np.isfinite(a).all() for a in attr.values())
  assert np.allclose(np.linalg.norm(attr['NORMAL'],axis=1),1,atol=1e-4),(path,name,attr['NORMAL'].shape,pos[np.argmin(np.linalg.norm(attr['NORMAL'],axis=1))])
  if name=='Rock' or name.startswith('Pebble'):
   uv,t=attr['TEXCOORD_0'],attr['TANGENT']
   assert np.all((uv>=0)&(uv<=1))
   assert np.allclose(np.linalg.norm(t[:,:3],axis=1),1,atol=1e-4)
   assert np.all(np.abs(t[:,3])==1)
   assert np.abs((t[:,:3]*attr['NORMAL']).sum(1)).max()<1.e-4
   mat=g['materials'][p['material']]
   assert mat['pbrMetallicRoughness']['metallicRoughnessTexture']['index']==2
   assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0 and mat['normalTexture']['index']==1
  a,b,c=pos[f].transpose(1,0,2)
  assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>0,name
  assert pos[:,1].min()>=0,name
  assert len(np.unique(f))==len(pos)
  parts[name]=pos,f
 return parts,g['extras']



def sealed(data,group):
 points=[];faces=[];start=0
 for key in group:
  if key not in data:continue
  p,f=data[key]
  points.append(p);faces.append(f.astype(int)+start);start+=len(p)
 _,ids=np.unique(np.rint(np.vstack(points)*1.e6),axis=0,return_inverse=True)
 f=ids.reshape(-1)[np.vstack(faces)]
 edges=np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]))
 u,c=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
 assert (c==2).all() and len(edges)==len(np.unique(edges,axis=0)), 'Unmatched or reversed stone seam'

if __name__=='__main__':
 root=Path(__file__).resolve().parents[3]/'tep'
 paths=sorted(root.glob('da-rung-*.glb'))
 assert len(paths)==12
 for path in paths:
  data,meta=read(path)
  sealed(data,[k for k in data if k=='Rock' or k.startswith('Pebble')])
  sealed(data,['Chips'])
  level=meta['level']
  assert path.stem==meta['form']+['','-lod1','-lod2'][level]
  assert {'Rock','Moss','Spores','Chips'}==data.keys() or {'Chips'}|{f'Pebble{i:02d}' for i in range(1,15)}==data.keys()
  for v in meta['focus'].values():assert np.isfinite(v).all() and v[3]>0
  p=np.vstack([v for v,f in data.values()])
  assert abs(p[:,1].min())<1e-5
  print(path.stem,np.round(np.ptp(p,axis=0)*1000,2),sum(len(f) for p,f in data.values()))
