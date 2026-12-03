"""Compact glTF normal attributes; do not change positions, UV, colors or topology."""
import json,struct
from pathlib import Path
import numpy as np
src=Path('nha-tre-hai-tang-v6-full.glb').read_bytes()
assert src[:4]==b'glTF'
size,tag=struct.unpack_from('<I4s',src,12);assert tag==b'JSON'
doc=json.loads(src[20:20+size]);bn,tag=struct.unpack_from('<I4s',src,20+size);assert tag==b'BIN\x00'
data=src[28+size:28+size+bn]
normals=set(p['attributes']['NORMAL'] for m in doc['meshes'] for p in m['primitives'])
idx={doc['accessors'][i]['bufferView']:i for i in normals}
assert len(idx)==len(normals)
out=bytearray()
for i,v in enumerate(doc['bufferViews']):
 a=v.get('byteOffset',0);b=a+v['byteLength'];raw=data[a:b]
 v['byteOffset']=len(out)
 if i in idx:
  ac=doc['accessors'][idx[i]]
  assert ac['componentType']==5126 and ac['type']=='VEC3' and len(raw)==ac['count']*12 and 'byteStride' not in v
  assert sum(1 for x in doc['accessors'] if x.get('bufferView')==i)==1
  p=np.frombuffer(raw,dtype='<f4').reshape(-1,3)
  q=np.zeros((len(p),4),dtype=np.int8);q[:,:3]=np.round(np.clip(p,-1,1)*127).astype(np.int8)
  raw=q.tobytes();ac['componentType']=5120;ac['normalized']=True
  ac.pop('min',None);ac.pop('max',None);v['byteStride']=4;v['byteLength']=len(raw)
 out+=raw
 out+=b'\x00'*(-len(out)%4)
for k in ['extensionsUsed','extensionsRequired']:
 L=doc.setdefault(k,[])
 if 'KHR_mesh_quantization' not in L:L.append('KHR_mesh_quantization')
doc['buffers'][0]['byteLength']=len(out)
j=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
final=struct.pack('<4sII',b'glTF',2,28+len(j)+len(out))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(out),b'BIN\x00')+out
Path('nha-tre-hai-tang-v6.glb').write_bytes(final)
print('Repacked',len(src),len(final),'bytes')
