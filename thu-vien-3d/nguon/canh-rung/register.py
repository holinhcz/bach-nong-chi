from pathlib import Path
import json
from build import keys,names,ROOT
notes=['Đầu gãy xé dọc thớ, lộ lõi sáng và các dải vỏ bật ra.','Thân khô uốn cong, có mắt cành và vệt bong dài.','Cành chạc xòe nhiều hướng, nhánh nhỏ thu dần về chồi.','Vỏ gỗ sẫm, rêu mọc thành đám và nấm tai nhỏ bám hông.','Bảy cành lớn nhỏ xếp chéo, xen mười bốn đoạn gãy ngắn.']
items=[]
for k,title,note in zip(keys,names,notes):
 slug='canh-rung-'+k
 items.append(dict(id=slug,name=title,group='tham-nen',note=note,habitat='Tầng sát đất',assetVersion='cr1',url='../canh-rung-360/?mon='+slug+'&v=cr1',img='./anh/'+slug+'.webp?v=cr1'))
card=dict(id='canh-rung',name='Cành cây rụng',group='tham-nen',note='5 dáng · Cành gãy, nhánh khô, cành mục và cụm vụn',img=items[0]['img'],variants=items)
f=ROOT/'index.html';s=f.read_text();a=s.index('>',s.index('id="models"'))+1;b=s.index('</script>',a)
old=json.loads(s[a:b]);old=[m for m in old if m['id']!='canh-rung']
assert not {m['id'] for m in old for m in m.get('variants',[])}.intersection(v['id'] for v in items)
pos=next(i for i,m in enumerate(old) if m['group']=='tham-nen')
data=old[:pos]+[card]+old[pos:]
s=s[:a]+json.dumps(data,ensure_ascii=False,separators=(',',':'))+s[b:]
if "'canh-rung':'V1'" not in s:s=s.replace('const collectionRelease={',"const collectionRelease={'canh-rung':'V1',")
f.write_text(s)
print(len(old),'prior entries and five new variants')
