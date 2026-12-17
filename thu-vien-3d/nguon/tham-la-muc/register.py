from pathlib import Path
import json
from build import keys,names,ROOT
notes=['Mười một lá khô cong mép, cuống nhỏ và vụn lá rải thưa.','Sáu mươi ba lá chồng nhiều lớp, có lá quăn và lá đã rách.','Lá ép thấp, loang màu và đọng giọt nước sau mưa.','Phiến lá mất từng mảng, lộ gân chính, gân bên và mạng gân nhỏ.','Lá khô xen ba cành phân nhánh và hạt đất trên một mảng mùn.']
items=[]
for k,title,note in zip(keys,names,notes):
 slug='la-muc-'+k
 items.append(dict(id=slug,name=title,group='tham-nen',note=note,habitat='Tầng sát đất',assetVersion='la1',url='../tham-la-muc-360/?mon='+slug+'&v=la1',img='./anh/'+slug+'.webp?v=la1'))
card=dict(id='la-muc',name='Thảm lá mục',group='tham-nen',note='5 dạng · Lá khô, lá ẩm, lá lộ gân và mùn rừng',img=items[1]['img'],variants=items)
f=ROOT/'index.html';s=f.read_text();a=s.index('>',s.index('id="models"'))+1;b=s.index('</script>',a)
old=json.loads(s[a:b]);old=[m for m in old if m['id']!='la-muc']
assert not {m['id'] for m in old for m in m.get('variants',[])}.intersection(v['id'] for v in items)
pos=next(i for i,m in enumerate(old) if m['group']=='tham-nen')
data=old[:pos]+[card]+old[pos:]
s=s[:a]+json.dumps(data,ensure_ascii=False,separators=(',',':'))+s[b:]
if "'la-muc':'V1'" not in s:s=s.replace('const collectionRelease={',"const collectionRelease={'la-muc':'V1',")
f.write_text(s)
print(len(old),'prior entries and five new variants')
