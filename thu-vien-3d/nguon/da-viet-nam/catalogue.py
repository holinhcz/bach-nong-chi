"""Update the gallery from the current main index, preserving all unrelated entries."""
from vietnam import *
import json,re
viewer=ROOT.parent/'dia-chat-360'
def dump(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def card(k):
 name,c,forms,zone=types[k]
 values=[dict(id=slug(k,j),name=name+' · '+label,group='dia-chat',img='./anh/'+slug(k,j)+'.webp?v=dc3',assetVersion='dc3',url='../dia-chat-360/?mon='+slug(k,j)+'&v=dc3') for j,label in enumerate(forms)]
 return dict(id='dc-%02d'%k,group='dia-chat',zone=zone,name=name,note=zone+' · '+str(len(forms))+' dáng',img=values[0]['img'],variants=values)
p=ROOT/'index.html'
s=p.read_text()
start=s.index('>',s.index('id="models"'))+1
end=s.index('</script>',start)
items=json.loads(s[start:end])
old=[m for m in items if m['group']=='dia-chat' and int(m['id'][3:])<49]
assert len(old)==48
other=[m for m in items if m['group']!='dia-chat']
pos=next(i for i,m in enumerate(items) if m['group']=='dia-chat')
rocks=list(map(card,types))
byId={m['id']:m for m in old+rocks}
assert len(byId)==124
# Bring the regional collection to the front. Use permanent numerical order in the viewer.
content=other[:pos]+rocks+old+other[pos:]
s=s[:start]+dump(content)+s[end:]
s=s.replace("collectionRelease[rock.id]='V2';","collectionRelease[rock.id]=rock.variants[0].assetVersion==='dc3'?'V3':'V2';")
s=s.replace('Đá & Địa chất · 12 nhóm địa hình','Đá & Địa chất · 18 nhóm')
s=s.replace('Từ đỉnh núi đến bờ biển. Chọn một loại đá để xoay, so sánh ba dáng và tải tệp 3D.','Từ bờ ruộng, giếng làng đến đường phố và miền núi. Chọn mẫu để xoay, đổi dáng và tải tệp 3D.')
s=s.replace('./anh/dc-45-1.webp?v=dc2\':byId','./anh/dc-71-1.webp?v=dc3\':byId')
s=s.replace("const label=clean([m.zone,m.name,...m.variants.map(v=>v.name)].join(' '));","const label=clean([m.zone,m.name,m.id,collectionRelease[m.id],...m.variants.map(v=>v.name)].join(' ')).replaceAll('×','x');")
s=s.replace("const words=clean(query.value).split","const words=clean(query.value).replaceAll('×','x').split")
p.write_text(s)
entries=[]
for i in range(1,len(byId)+1):
 m=byId['dc-%02d'%i]
 entries.append([m['name'],[v['name'].split(' · ')[-1] for v in m['variants']],m['zone']])
(viewer/'catalog.js').write_text('const types='+dump(entries)+';\n')
