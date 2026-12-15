import json,re,sys
from pathlib import Path
p=Path(sys.argv[1] if len(sys.argv)>1 else 'thu-vien-3d/index.html')
s=p.read_text()
pattern=r'<script type="application/json" id="models">(.*?)</script>'
m=re.search(pattern,s,re.S); assert m
items=json.loads(m[1])
updates=[]
for row in items:
 for item in row.get('variants',[row]):
  if '/dua-viet-360/' not in item.get('url',''):continue
  assert item['assetVersion']=='dua-4',item
  item['assetVersion']='dua-5'
  item['url']=item['url'].replace('dua-4','dua-5')
  item['img']=item['img'].replace('dua-4','dua-5')
  updates.append(item['id'])
 if 'anh/dua-' in row.get('img',''):
  row['img']=row['img'].replace('dua-4','dua-5')
assert len(updates)==5,updates
p.write_text(s[:m.start(1)]+json.dumps(items,ensure_ascii=False,separators=(',',':'))+s[m.end(1):])
