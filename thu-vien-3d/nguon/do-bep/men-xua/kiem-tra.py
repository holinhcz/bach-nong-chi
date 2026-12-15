import json,pathlib,struct,sys,shutil
from PIL import Image
O,R=map(pathlib.Path,sys.argv[1:])
dst=R/'thu-vien-3d'
(dst/'anh').mkdir(parents=True,exist_ok=True)
(dst/'tep').mkdir(parents=True,exist_ok=True)
for form in ('chen','dia','to'):
 for decor in ('ga','lam'):
  key=f'{form}-{decor}'
  asset=key+'-men-xua'
  glb=(O/'tep'/f'{key}.glb')
  b=glb.read_bytes();magic,v,size,jlen,kind=struct.unpack_from('<4sIII4s',b)
  assert (magic,v,size,kind)==(b'glTF',2,len(b),b'JSON')
  doc=json.loads(b[20:20+jlen])
  assert len(doc['meshes'])==1 and len(doc['materials'])==3 and len(doc['images'])==1
  assert len(doc['meshes'][0]['primitives'])==3
  assert all('TEXCOORD_0' in p['attributes'] for p in doc['meshes'][0]['primitives'])
  blend=O/'tep'/f'{key}.blend'
  assert blend.stat().st_size>10000
  for f in (glb,blend):shutil.copy(f,dst/'tep'/(asset+f.suffix))
  I=Image.open(O/'stills'/f'{key}.png').convert('RGB')
  I.thumbnail((576,432))
  I.save(dst/'anh'/(asset+'.webp'),quality=88,method=6)
  print(asset, len(b), blend.stat().st_size)
