"""Check topology, counts, GLB dimensions and the junctions of the moss shoots."""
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
 parts={}
 for mesh in g['meshes']:
  name=mesh['name'];p=mesh['primitives'][0]
  attr={k:load(v) for k,v in p['attributes'].items()}
  pos=attr['POSITION']
  f=load(p['indices']).reshape(-1,3)
  assert f.max()<len(pos) and all(len(a)==len(pos) and np.isfinite(a).all() for a in attr.values())
  assert np.allclose(np.linalg.norm(attr['NORMAL'],axis=1),1,atol=1e-4)
  if name!="Leaves":
   edges=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
   assert (np.unique(edges,axis=0,return_counts=True)[1]==2).all(),name
  a,b,c=pos[f].transpose(1,0,2)
  assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>0,name
  assert pos[:,1].min()>=0,name
  assert len(np.unique(f))==len(pos)
  parts[name]=pos,f
 return parts,g['extras']


if __name__=='__main__':
 root=Path(__file__).resolve().parents[3]/'tep'
 paths=sorted(root.glob('reu-rung-*.glb'))
 assert len(paths)==15
 for path in paths:
  data,meta=read(path)
  level=meta['level']
  assert path.stem==meta['form']+['','-lod1','-lod2'][level]
  assert {'Carpet','Leaves'}<=data.keys()
  assert ('Setae' in data)==('Capsules' in data)==('capsule' in meta['focus'])
  p=data['Carpet'][0]
  assert p[:,1].min()==0 and (p[:,1]==0).sum()*2==len(p)
  a=np.vstack([p for p,f in data.values()])
  for v in meta['focus'].values():assert np.isfinite(v).all() and v[3]>0
  print(path.stem,np.round(np.ptp(a,axis=0)*1000,2),sum(len(f) for p,f in data.values()))
