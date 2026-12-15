from pathlib import Path
from PIL import Image
import re,json
p=Path('thu-vien-3d/index.html')
s=p.read_text()
m=re.search(r'<script type="application/json" id="models">(.*?)</script>',s,re.S);assert m
items=json.loads(m[1])
updated=[]
def walk(entries):
 for item in entries:
  if item.get('variants'):walk(item['variants'])
  url=item.get('url','')
  for folder,old,new in [('cau-viet-360','cau-3','cau-4'),('tre-viet-360','tre-3','tre-4'),('cay-da-360','da-4','da-7')]:
   if '/'+folder+'/' not in url:continue
   slug=item['id']
   item['url']=url.replace(old,new)
   item['assetVersion']=new
   item['img']=f'./anh/{slug}.webp?v={new}'
   im=Image.open(f'{folder}/stills/{slug}-v{new[-1]}-cay.jpg').convert('RGB')
   im.thumbnail((300,340))
   im.save(f'thu-vien-3d/anh/{slug}.webp',quality=88)
   updated.append(slug)
  if item.get('variants') and item.get('img'):
   for child in item['variants']:
    if child['id'] in updated and item['img'].split('?')[0]==child['img'].split('?')[0]:
     item['img']=child['img']
walk(items)
assert len(updated)==13,updated
p.write_text(s[:m.start(1)]+json.dumps(items,ensure_ascii=False,separators=(',',':'))+s[m.end(1):])
