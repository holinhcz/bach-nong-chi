import json
from catalog import *
v='dy1'
cards=[]
for family,title,rows in groups:
 items=[]
 for part,name,short,note in rows:
  slug=family+'-'+part
  items.append(dict(id=slug,name=name,group='tham-nen',note=note,habitat='Tầng sát đất' if family.endswith('rung') else 'Đá và thân gỗ',assetVersion=v,url='../dia-y-dat-360/?mon='+slug+'&v='+v,img='./anh/'+slug+'.webp?v='+v))
 cards.append(dict(id=family,name=title,group='tham-nen',note=f'{len(rows)} mẫu · '+', '.join(r[2] for r in rows),img=items[0]['img'],variants=items))
p=ROOT/'index.html';s=p.read_text()
i=s.index('>',s.index('id="models"'))+1;j=s.index('</script>',i)
old=[m for m in json.loads(s[i:j]) if m['id'] not in {x['id'] for x in cards}]
index=next(i for i,m in enumerate(old) if m['group']=='tham-nen')
s=s[:i]+json.dumps(old[:index]+cards+old[index:],ensure_ascii=False,separators=(',',':'))+s[j:]
for card in cards:
 release="'"+card['id']+"':'V1',"
 if release not in s:s=s.replace('const collectionRelease={','const collectionRelease={'+release)
assert all(s.count('"id":"'+k+'"')==1 for k in keys)
p.write_text(s)
print('Preserved',len(old),'items.')
