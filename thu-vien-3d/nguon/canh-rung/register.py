from pathlib import Path
import json
from build import keys,names,ROOT
notes=['Đầu gãy lệch, dăm xé dọc thớ và lớp gỗ non dưới vỏ.','Thân khô đổi hướng ở mắt cành, có rãnh nứt và vảy vỏ cong.','Chạc bất đối xứng, cổ cành nở và nhánh tăm xen đầu gãy.','Ruột mục lõm, vỏ sẫm, rêu thấp và nấm mọc tầng bên hông.','Bảy cành lớn nhỏ gác chéo, xen cành ngắn, mảnh gỗ chẻ và vỏ cuộn.']
items=[]
for k,title,note in zip(keys,names,notes):
 slug='canh-rung-'+k
 items.append(dict(id=slug,name=title,group='tham-nen',note=note,habitat='Tầng sát đất',assetVersion='cr2',url='../canh-rung-360/?mon='+slug+'&v=cr2',img='./anh/'+slug+'.webp?v=cr2'))
card=dict(id='canh-rung',name='Cành cây rụng',group='tham-nen',note='5 dáng · Cành gãy, nhánh khô, cành mục và cụm vụn',img=items[0]['img'],variants=items)
f=ROOT/'index.html';s=f.read_text();a=s.index('>',s.index('id="models"'))+1;b=s.index('</script>',a)
old=json.loads(s[a:b]);old=[m for m in old if m['id']!='canh-rung']
assert not {m['id'] for m in old for m in m.get('variants',[])}.intersection(v['id'] for v in items)
pos=next(i for i,m in enumerate(old) if m['group']=='tham-nen')
data=old[:pos]+[card]+old[pos:]
s=s[:a]+json.dumps(data,ensure_ascii=False,separators=(',',':'))+s[b:]
s=s.replace("'canh-rung':'V1'","'canh-rung':'V2'")
if "'canh-rung':'V2'" not in s:s=s.replace('const collectionRelease={',"const collectionRelease={'canh-rung':'V2',")
f.write_text(s)
print(len(old),'unrelated entries and five updated variants')
