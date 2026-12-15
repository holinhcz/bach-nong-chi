from pathlib import Path
import struct,json,numpy as np
old=Path('baseline');new=Path('patch/thu-vien-3d/tep')
def load(p):
 b=p.read_bytes();size=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+size]),b[28+size:]
def block(g,b,i):
 q=g['bufferViews'][i];return b[q['byteOffset']:q['byteOffset']+q['byteLength']]
def acc(g,b,i):return block(g,b,g['accessors'][i]['bufferView'])
for p in sorted(old.glob('dua-*.glb')):
 g,x=load(p);h,y=load(new/p.name)
 assert g['nodes']==h['nodes']
 assert block(g,x,g['images'][0]['bufferView'])==block(h,y,h['images'][0]['bufferView']) if 'images' in g else 'images' not in h
 for a,b in zip(g['meshes'],h['meshes']):
  assert a['name']==b['name']
  ra=a['primitives'][0];rb=b['primitives'][0]
  if a['name']=='Leaves' and '-lod' not in p.name:
   assert h['accessors'][rb['attributes']['POSITION']]['count']>g['accessors'][ra['attributes']['POSITION']]['count']
   assert 'TEXCOORD_0' in rb['attributes'];assert len(h['images'])==3
   assert h['materials'][rb['material']]['normalTexture']['index']==2
   continue
  assert ra['attributes'].keys()==rb['attributes'].keys()
  for k,z in ra['attributes'].items():assert acc(g,x,z)==acc(h,y,rb['attributes'][k]),(p.name,a['name'],k)
  assert acc(g,x,ra['indices'])==acc(h,y,rb['indices'])
 print(p.name,'geometry preserved outside close leaves')
assert len(list(old.glob('dua-*.glb')))==15
