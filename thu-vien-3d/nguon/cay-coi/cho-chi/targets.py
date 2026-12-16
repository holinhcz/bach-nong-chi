import struct,json,numpy as n
from pathlib import Path
from scipy.spatial import cKDTree
ids=['cho-truong-thanh','cho-dai-thu','cho-ngan-nam']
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

 p=xyz('Leaves').reshape(-1,15,3)[:,7]
 focus('leaf',p,[14.5,11.83,11.93][idx],az=-.79,el=.74)
 focus('spray',p,[7.2,6.2,6.1][idx],az=2.39,el=.45)
 focus('fern',xyz('Fern'),[6.,4.43,4.18][idx],az=-.22,el=.21)
 targets.append(target)
Path('targets.json').write_text(json.dumps(targets))
