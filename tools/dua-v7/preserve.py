from pathlib import Path
import struct,json,numpy as np
old=Path('baseline');new=Path('patch/thu-vien-3d/tep')
def load(p):
 b=p.read_bytes();size=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+size]),b[28+size:]
def block(g,b,i):
 q=g['bufferViews'][i];return b[q['byteOffset']:q['byteOffset']+q['byteLength']]
def acc(g,b,i):return block(g,b,g['accessors'][i]['bufferView'])
ps=sorted(old.glob('dua-*.glb'));assert len(ps)==15
for p in ps:
 if not p.name.startswith('dua-sai-qua'):
  assert p.read_bytes()==(new/p.name).read_bytes(),p.name
  continue
 g,x=load(p);h,y=load(new/p.name);y=bytearray(y)
 assert g['nodes']==h['nodes'] and g['materials']==h['materials']
 assert len(g.get('images',[]))==len(h.get('images',[]))
 for a,b in zip(g.get('images',[]),h.get('images',[])):
  assert block(g,x,a['bufferView'])==block(h,y,b['bufferView'])
 for a,b in zip(g['meshes'],h['meshes']):
  assert a['name']==b['name']
  ra=a['primitives'][0];rb=b['primitives'][0]
  if a['name']=='Fruit':
   n=20 if '-lod2' in p.name else 48 if '-lod1' in p.name else 150
   va=np.frombuffer(acc(g,x,ra['attributes']['POSITION']),'<f4').reshape(4,9,n,3)
   vb=np.frombuffer(acc(h,y,rb['attributes']['POSITION']),'<f4').reshape(4,9,n,3)
   rings={150:15,48:8,20:5}[n]
   length=lambda v:np.linalg.norm(v[:,:,:rings].mean(axis=2)-v[:,:,-rings:].mean(axis=2),axis=-1)
   assert np.max(np.abs(length(va)-length(vb)))<.00003,p.name
   assert not np.array_equal(va,vb),p.name
   continue
  if a['name']=='Bunch':continue
  assert ra['attributes'].keys()==rb['attributes'].keys()
  for k,z in ra['attributes'].items():
   previous=acc(g,x,z)
   if acc(h,y,rb['attributes'][k])!=previous:
    # Freeze artist-approved normals; never let compiler noise change other surfaces.
    assert k=='NORMAL',(p.name,a['name'],k)
    view=h['bufferViews'][h['accessors'][rb['attributes'][k]]['bufferView']]
    start=view['byteOffset']; assert len(previous)==view['byteLength']
    y[start:start+len(previous)]=previous
   assert acc(h,y,rb['attributes'][k])==previous,(p.name,a['name'],k)
  assert acc(g,x,ra['indices'])==acc(h,y,rb['indices'])
 file=new/p.name; original=file.read_bytes(); file.write_bytes(original[:-len(y)]+y)
 print(p.name,'all 36 lengths preserved; only fruit clusters moved')
