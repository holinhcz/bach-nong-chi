import pathlib,struct,json,sys
import numpy as np
OLD,NEW=map(pathlib.Path,sys.argv[1:3])
def model(path):
 raw=path.read_bytes(); l=struct.unpack_from('<I',raw,12)[0]; prefix=raw[:28+l]; blob=bytearray(raw[28+l:])
 doc=json.loads(raw[20:20+l]);return prefix,blob,doc
def faces(j):return {m['name']:m['primitives'][0] for m in j['meshes']}
def attr(j,x,a):
 acc=j['accessors'][a]; v=j['bufferViews'][acc['bufferView']]
 i=v.get('byteOffset',0)+acc.get('byteOffset',0)
 assert 'byteStride' not in v
 return memoryview(x)[i:i+v['byteLength']]
def array(j,x,a,d,n):return np.frombuffer(attr(j,x,a),dtype=d).reshape(-1,n)
def image(j,x,i):
 v=j['bufferViews'][j['images'][i]['bufferView']]
 return memoryview(x)[v['byteOffset']:v['byteOffset']+v['byteLength']]
for f in sorted(NEW.glob('gao-*.glb')):
 h,x,j=model(f);_,o,k=model(OLD/f.name)
 a,b=faces(j),faces(k);assert a.keys()==b.keys()
 assert len(j['images'])==(2 if 'Leaves' in a else 1)
 if image(j,x,0)!=image(k,o,0):
  # Keep the exact previously published PNG even if zlib/SciPy builds differ.
  while len(x)%4:x.append(0)
  old=bytes(image(k,o,0));bark=j['bufferViews'][j['images'][0]['bufferView']]
  bark.update(byteOffset=len(x),byteLength=len(old));x.extend(old)
  while len(x)%4:x.append(0)
  j['buffers'][0]['byteLength']=len(x)
  text=json.dumps(j,separators=(',',':')).encode()
  text+=b' '*(-len(text)%4)
  h=struct.pack('<4s4I',b'glTF',2,len(text)+len(x)+28,len(text),0x4e4f534a)+text+struct.pack('<2I',len(x),0x004e4942)
 for name in a:
  a1,b1=a[name],b[name]
  if name=='Leaves':continue
  assert a1['attributes'].keys()==b1['attributes'].keys()
  assert attr(j,x,a1['indices'])==attr(k,o,b1['indices'])
  for key in a1['attributes']:
   u,v=attr(j,x,a1['attributes'][key]),attr(k,o,b1['attributes'][key])
   if u==v:continue
   assert key in ('POSITION','NORMAL','TEXCOORD_0'), (f.name,name,key)
   np.testing.assert_allclose(np.frombuffer(u,dtype='<f4'),np.frombuffer(v,dtype='<f4'),rtol=0,atol=2e-6)
   assert len(u)==len(v)
   u[:]=v
 if 'Leaves' not in a:
  f.write_bytes(h+x);print(f.name,'no leaves; previous mesh preserved');continue
 A,B=a['Leaves'],b['Leaves'];a0,b0=A['attributes'],B['attributes']
 assert j['materials'][A['material']]['pbrMetallicRoughness']['baseColorTexture']['index']==1
 P=array(j,x,a0['POSITION'],'<f4',3).reshape(-1,26,3)
 O=array(k,o,b0['POSITION'],'<f4',3)
 ia=k['accessors'][B['indices']]
 ids=array(k,o,B['indices'],{5123:'<u2',5125:'<u4'}[ia['componentType']],3)
 prev=[];prev_tips=[];end=0
 for i in ids:
  z=int(min(i))
  if z<end:continue
  n=9 if int(max(i))-z==8 else 4
  prev.append(O[z]);prev_tips.append(O[z+(4 if n==9 else 2)]);end=z+n
 assert end==len(O) and len(prev)==len(P)
 np.testing.assert_allclose(P[:,0],prev,rtol=0,atol=2e-6)
 np.testing.assert_allclose(P[:,-1],prev_tips,rtol=0,atol=2e-6)
 uv=array(j,x,a0['TEXCOORD_0'],'<f4',2);assert len(uv)==P.size//3 and np.min(uv)>=0 and np.max(uv)<=1
 ia=j['accessors'][A['indices']];ind=array(j,x,A['indices'],{5123:'<u2',5125:'<u4'}[ia['componentType']],3)
 assert len(ind)==32*len(P) and 0<=ind.min() and ind.max()<26*len(P)
 pp=P.reshape(-1,3)[ind];n=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0])
 assert np.all(np.linalg.norm(n,axis=1)>1e-10)
 assert np.all(n[:,1]>0), f.name
 f.write_bytes(h+x)
 print(f.name,len(P),'leaflets unchanged at base and tip;',len(ind),'triangles; atlas; all other buffers exact')
