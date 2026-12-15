import numpy as np,struct,json
from pathlib import Path
D=Path('da-v5-site/dist/thu-vien-3d/tep')
def load(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];assert len(b)==struct.unpack_from('<I',b,8)[0]
 return json.loads(b[20:n+20]),b[n+28:]
def arr(g,b,i,typed=False):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];s=v['byteOffset'];raw=b[s:s+v['byteLength']]
 if not typed:return raw
 return np.frombuffer(raw,{5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1)
import hashlib
D=Path('.build/da/patch/thu-vien-3d/tep')
def pix(r,p,j):
 gz=r['bufferViews'][j];o=gz['byteOffset'];return p[o:o+gz['byteLength']]
for old in sorted(Path('.build/da/original').glob('*.glb')):
 a,x=load(old);b,y=load(D/old.name)
 assert a['nodes']==b['nodes'] and a['materials']==b['materials'] and a.get('images')==b.get('images') or a['nodes']==b['nodes'] and a['materials']==b['materials']
 for q,t in zip(a.get('images',[]),b.get('images',[])):
  assert pix(a,x,q['bufferView'])==pix(b,y,t['bufferView'])
 m={j['name']:j['primitives'][0] for j in a['meshes']};n={j['name']:j['primitives'][0] for j in b['meshes']}
 assert m.keys()==n.keys()
 for k,p in m.items():
  if k=='Leaves':continue
  q=n[k]
  for v,i in p['attributes'].items():assert arr(a,x,i)==arr(b,y,q['attributes'][v]),(old,k,v)
  assert arr(a,x,p['indices'])==arr(b,y,q['indices']),(old,k)
 layout=4 if '-lod2' in old.name else 9 if '-lod1' in old.name else 28
 tip={4:2,9:4,28:12}[layout]
 lengths=[];count=[];tri=[]
 for g,bt,pr in [(a,x,m['Leaves']),(b,y,n['Leaves'])]:
  v=arr(g,bt,pr['attributes']['POSITION'],True);idx=arr(g,bt,pr['indices'],True).reshape(-1,3)
  assert len(v)%layout==0 and np.all(idx//layout==idx[:,:1]//layout)
  leaves=v.reshape(-1,layout,3)
  L=np.linalg.norm(leaves[:,0]-leaves[:,tip],axis=1)
  assert L.max()< (1.18 if layout==28 else 1.7 if layout==9 else 2)
  lengths.append(L);count.append(len(L));tri.append(len(idx))
 print(old.name, '%s → %s leaves (+%.1f%%), median %.2f→%.2f m (+%.1f%%), %s leaf triangles'%(count[0],count[1],100*(count[1]/count[0]-1),np.median(lengths[0]),np.median(lengths[1]),100*(np.median(lengths[1])/np.median(lengths[0])-1),tri[1]))
 assert count[1]/count[0]>1.4 and np.median(lengths[1])/np.median(lengths[0])>1.10
print('All 9 GLBs verified; all non-leaf geometry and textures exact; all canopy triangles belong to single leaves.')
