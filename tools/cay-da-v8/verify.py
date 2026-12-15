import json,struct,pathlib,sys
import numpy as np
old,new=map(pathlib.Path,sys.argv[1:3])
def gload(p):
 b=p.read_bytes();l=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+l]),bytearray(b[28+l:])
def gsave(p,j,x):
 while len(x)%4:x.append(0)
 j['buffers'][0]['byteLength']=len(x)
 t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
 p.write_bytes(struct.pack('<4s4I',b'glTF',2,len(t)+len(x)+28,len(t),0x4e4f534a)+t+struct.pack('<2I',len(x),0x004e4942)+x)
def payload(j,x,view):
 v=j['bufferViews'][view];n=v.get('byteOffset',0);return memoryview(x)[n:n+v['byteLength']]
def acc(j,x,i):return payload(j,x,j['accessors'][i]['bufferView'])
def meshes(j):return {x['name']:x['primitives'][0] for x in j['meshes']}
def img(j,x,key):
 im=next(i for i in j['images'] if i['name']==key)
 return payload(j,x,im['bufferView'])
for id in ['da-lang','da-ben','da-rung']:
 f=new/(id+'.glb');j,b=gload(f);k,o=gload(old/f.name)
 A,B=meshes(j),meshes(k);assert A.keys()==B.keys()
 if img(j,b,'Ficus bark')!=img(k,o,'Ficus bark'):
  while len(b)%4:b.append(0)
  v=bytes(img(k,o,'Ficus bark'));view=next(i['bufferView'] for i in j['images'] if i['name']=='Ficus bark')
  j['bufferViews'][view].update(byteOffset=len(b),byteLength=len(v));b.extend(v)
 for n in A:
  if n=='Leaves':continue
  x,y=A[n],B[n]
  assert acc(j,b,x['indices'])==acc(k,o,y['indices']) and x['attributes'].keys()==y['attributes'].keys()
  for t in x['attributes']:
   m,r=acc(j,b,x['attributes'][t]),acc(k,o,y['attributes'][t])
   if m==r:continue
   assert t in ('POSITION','NORMAL','TEXCOORD_0'),(id,n,t)
   np.testing.assert_allclose(np.frombuffer(m,dtype='<f4'),np.frombuffer(r,dtype='<f4'),rtol=0,atol=3e-6)
   m[:]=r
 p=A['Leaves'];q=B['Leaves']
 low=np.frombuffer(acc(k,o,q['attributes']['POSITION']),'<f4').reshape(-1,28,3)
 high=np.frombuffer(acc(j,b,p['attributes']['POSITION']),'<f4').reshape(-1,39,3)
 assert len(low)==len(high)
 np.testing.assert_allclose(low[:,[0,12]],high[:,[0,17]],rtol=0,atol=2e-6)
 assert img(j,b,'Gân và mặt lá đa V8')[:8]==b'\x89PNG\r\n\x1a\n'
 uv=np.frombuffer(acc(j,b,p['attributes']['TEXCOORD_0']),'<f4').reshape(-1,2)
 assert len(uv)==len(high)*39 and uv.min()>=0 and uv.max()<=1
 index=j['accessors'][p['indices']]
 F=np.frombuffer(acc(j,b,p['indices']),{5123:'<u2',5125:'<u4'}[index['componentType']]).reshape(-1,3)
 assert F.max()<len(high)*39 and (F[:,0]//39==F[:,1]//39).all() and (F[:,0]//39==F[:,2]//39).all()
 assert all(len(x)==39 for x in high) and 36<=len(F)//len(high)<=52
 assert img(j,b,'Ficus bark')==img(k,o,'Ficus bark')
 gsave(f,j,b)
 print(id,len(low),'leaves: identical base/tips; refined mesh; other meshes exact')
