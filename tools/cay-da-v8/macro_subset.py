import struct,json,pathlib,sys
import numpy as np
old,new,out=map(pathlib.Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
def save(j,b,p):
 while len(b)%4:b.append(0)
 j['buffers']=[dict(byteLength=len(b))]
 h=json.dumps(j,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
 p.write_bytes(struct.pack('<4s4I',b'glTF',2,len(h)+len(b)+28,len(h),0x4e4f534a)+h+struct.pack('<2I',len(b),0x004e4942)+b)
ids=['da-lang','da-ben','da-rung'];cameras={}
for id in ids:
 for version,src,n in [('v7',old,28),('v8',new,39)]:
  d=(src/(id+'.glb')).read_bytes();size=struct.unpack_from('<I',d,12)[0];o=json.loads(d[20:20+size]);b=d[28+size:]
  p=next(m['primitives'][0] for m in o['meshes'] if m['name']=='Leaves')
  def get(i):
   a=o['accessors'][i];v=o['bufferViews'][a['bufferView']]
   return np.frombuffer(b,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=v['byteOffset']).reshape((-1,))[:a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]]
  pos=get(p['attributes']['POSITION']).reshape(-1,n,3)
  color=get(p['attributes']['COLOR_0']).reshape(-1,n,4)
  if version=='v7':
   L=np.linalg.norm(pos[:,12]-pos[:,0],axis=1)
   green=color[:,:,1].mean(1)
   chosen=int(np.argmin(abs(L-np.median(L))+.0075*abs(green-67)))
   ref=pos[chosen]-(pos[chosen,0]+pos[chosen,12])/2
   # Use previous orientation for both versions. Convert GLB Y-up to Blender Z-up.
   vec=lambda r: [float(r[0]),float(-r[2]),float(r[1])]
   along=np.array(vec(ref[12]-ref[0]))
   across=np.array(vec(ref[18]-ref[6]))
   normal=np.cross(along,across);normal=normal/(np.linalg.norm(normal)+1e-9)
   if normal[2]<0:normal=-normal
   cameras[id]=dict(idx=chosen,along=vec(ref[12]-ref[0]),normal=normal.tolist(),length=float(L[chosen]),mid=((pos[chosen,0]+pos[chosen,12])/2).tolist())
  cam=cameras[id];k=cam['idx']*n
  mid=np.array(cam['mid'],dtype=np.float32)
  data=bytearray();j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='Phiến lá đa')],bufferViews=[],accessors=[],materials=[o['materials'][p['material']]],meshes=[])
  def view(x):
   while len(data)%4:data.append(0)
   i=len(j['bufferViews']);j['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(x)));data.extend(x)
   return i
  def ac(a,x):
   t=o['accessors'][a].copy();t['bufferView']=view(x.tobytes());t['count']=len(x)
   for q in ('byteOffset','min','max'):t.pop(q,None)
   j['accessors'].append(t);return len(j['accessors'])-1
  att={}
  for key,i in p['attributes'].items():
   d=get(i).reshape((len(pos),n,-1))[cam['idx']].copy()
   if key=='POSITION':d-=mid
   att[key]=ac(i,d)
  ind=get(p['indices']).reshape(-1,3);ind=ind[ind[:,0]//n==cam['idx']]-k
  assert ind.min()==0 and ind.max()<n
  idx=ac(p['indices'],ind.reshape(-1))
  T=j['materials'][0]['pbrMetallicRoughness']['baseColorTexture'];im=o['images'][o['textures'][T['index']]['source']];v=o['bufferViews'][im['bufferView']]
  x=b[v['byteOffset']:v['byteOffset']+v['byteLength']]
  j['images']=[dict(bufferView=view(x),mimeType='image/png')];j['textures']=[dict(source=0)];T['index']=0
  j['meshes']=[dict(primitives=[dict(attributes=att,indices=idx,material=0)])]
  save(j,data,out/(id+'-'+version+'.glb'))
(out/'camera.json').write_text(json.dumps(cameras))
