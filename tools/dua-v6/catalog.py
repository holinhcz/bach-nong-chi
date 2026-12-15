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
  if item.get('id')!='dua-sai-qua' or '/dua-viet-360/' not in item.get('url',''):continue
  assert item['assetVersion']=='dua-5',item
  item['assetVersion']='dua-6'
  item['url']=item['url'].replace('dua-5','dua-6')
  item['img']=item['img'].replace('dua-5','dua-6')
  updates.append(item['id'])
 if 'anh/dua-sai-qua' in row.get('img',''):
  row['img']=row['img'].replace('dua-5','dua-6')
assert updates==['dua-sai-qua'],updates
p.write_text(s[:m.start(1)]+json.dumps(items,ensure_ascii=False,separators=(',',':'))+s[m.end(1):])
