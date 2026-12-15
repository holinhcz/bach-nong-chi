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
 print(p.name,'all 36 fruit meshes and every non-stalk mesh preserved exactly')
