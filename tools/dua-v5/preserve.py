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
changed_fruit=0
for p in ps:
 g,x=load(p);h,y=load(new/p.name)
 assert g['nodes']==h['nodes']
 assert g['materials']==h['materials']
 assert len(g.get('images',[]))==len(h.get('images',[]))
 for a,b in zip(g.get('images',[]),h.get('images',[])):
  assert block(g,x,a['bufferView'])==block(h,y,b['bufferView'])
 for a,b in zip(g['meshes'],h['meshes']):
  assert a['name']==b['name']
  ra=a['primitives'][0];rb=b['primitives'][0]
  if a['name'] in ['Fruit','Bunch']:
   if a['name']=='Fruit':
    assert acc(g,x,ra['attributes']['POSITION'])!=acc(h,y,rb['attributes']['POSITION']);changed_fruit+=1
   continue
  assert ra['attributes'].keys()==rb['attributes'].keys()
  for k,z in ra['attributes'].items():assert acc(g,x,z)==acc(h,y,rb['attributes'][k]),(p.name,a['name'],k)
  assert acc(g,x,ra['indices'])==acc(h,y,rb['indices'])
 print(p.name,'leaves, bark, roots and non-fruit geometry preserved')
assert changed_fruit==9
