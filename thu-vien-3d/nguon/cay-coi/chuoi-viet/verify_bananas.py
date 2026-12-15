from pathlib import Path
import json,struct,numpy as np
models=sorted(Path('patch/thu-vien-3d/tep').glob('chuoi-*.glb'))
assert len(models)==15
for f in models:
 raw=f.read_bytes()
 magic,ver,total,length=struct.unpack('<4s3I',raw[:16]);assert magic==b'glTF' and total==len(raw)
 g=json.loads(raw[20:20+length]);data=raw[length+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 names={m['name'] for m in g['meshes']}
 assert {'Trunk','Ribs','Sheaths','Leaves'}.issubset(names)
 assert ('Flower' in names)==('Stalk' in names)==f.name.startswith(('chuoi-triu','chuoi-tro','chuoi-moc'))
 assert ('Fruit' in names)==f.name.startswith(('chuoi-triu','chuoi-moc'))
 assert ('Litter' in names)==('Grass' in names)==('lod2' not in f.name)
 assert ('images' in g)==('lod' not in f.name)
 nt=0
 for mesh in g['meshes']:
  p=mesh['primitives'][0];idx=read(p['indices']).ravel();nt+=len(idx)//3
  v,n,c=[read(p['attributes'][key]) for key in ['POSITION','NORMAL','COLOR_0']]
  assert len(idx)%3==0 and idx.max()<len(v)==len(n)==len(c) and np.isfinite(v).all()
  assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.001
  if 'TEXCOORD_0' in p['attributes']:assert np.isfinite(read(p['attributes']['TEXCOORD_0'])).all()
  assert np.all(np.isfinite(c)) and np.all(np.isfinite(n))
  assert v[:,1].min()>(-.23 if mesh['name']=='Trunk' else -.04)
  if mesh['name']=='Fruit' and 'lod2' not in f.name:
   count=8 if 'triu' in f.name else 6
   num=sum(13-j//3 for j in range(count))
   assert len(idx)//3==num*(45 if 'lod1' in f.name else 125)
 print(f.name,nt)
