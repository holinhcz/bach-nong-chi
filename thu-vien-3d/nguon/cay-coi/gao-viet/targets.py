import struct,json,numpy as n
from pathlib import Path
from scipy.spatial import cKDTree
ids=['gao-non','gao-truong-thanh','gao-thang-ba','gao-co-thu','gao-linh-thieng']
targets=[]
for idx,slug in enumerate(ids):
 target=[]
 raw=Path('patch/thu-vien-3d/tep/'+slug+'.glb').read_bytes()
 size=struct.unpack_from('<I',raw,12)[0]
 g=json.loads(raw[20:20+size]);data=raw[28+size:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return n.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 M={m['name']:m['primitives'][0] for m in g['meshes']}
 def xyz(k):return read(M[k]['attributes']['POSITION'])
 def focus(name,P,zoom,az=.05,el=.38):
  x,y,z=P.T
  u=x*n.cos(az)-z*n.sin(az);v=y*n.cos(el)-n.sin(el)*(x*n.sin(az)+z*n.cos(az))
  d=y*n.sin(el)+n.cos(el)*(x*n.sin(az)+z*n.cos(az))
  k=n.argmax(d-.09*abs(u))
  target.append([name,float(az),float(el),zoom,float(u[k]),float(v[k])])
 print(slug,flush=True)

 if 'Leaves' in M:
  p=xyz('Leaves').reshape(-1,5,20,3)
  focus('leaf',p[:,:,10,:].reshape(-1,3),20 if idx==0 else 15,el=.84)
  focus('twig',p[:,0,0,:],12,az=-1.8,el=.14)
 if 'Petals' in M:
  blooms=xyz('Petals').reshape(-1,5,70,3)[:,:,0,:].mean(1)
  focus('flower',blooms,24,.21,.6)
  focus('more',blooms,35,-1.63,.88)
  focus('bud',xyz('Buds').reshape(-1,180,3)[:,47,:],24,.21,.6)
  focus('floor',xyz('Litter'),10,.033,.46)
 targets.append(target)
Path('targets.json').write_text(json.dumps(targets))
