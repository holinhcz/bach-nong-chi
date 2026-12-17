from pathlib import Path
import json,struct,numpy as np
from mathutils.bvhtree import BVHTree
class Net:
 def __init__(self,n):self.links=list(range(n))
 def parent(self,i):
  while i!=self.links[i]:
   self.links[i]=self.links[self.links[i]]
   i=self.links[i]
  return i
 def merge(self,i,j):
  x,y=self.parent(i),self.parent(j)
  if x!=y:self.links[max(x,y)]=min(x,y)
def arr(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n])
 def get(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
  return np.frombuffer(b,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],count=a['count']*(3 if a['type']=='VEC3' else 1),offset=n+28+v['byteOffset'])
 return {m['name']:(get(q['attributes']['POSITION']).reshape(-1,3),get(q['indices']).astype(int).reshape(-1,3)) for m in g['meshes'] for q in m['primitives']}
def combine(meshes):
 x=[];f=[];base=0
 for p,q in meshes:
  x.append(p);f.append(q+base);base+=len(p)
 return np.vstack(x),np.vstack(f)
def bv(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True,epsilon=0.)
def check(path):
 a=arr(path)
 wood=combine([a['Trunk'],a['Boughs'],a['Twigs']]);P,F=wood
 vertices=Net(len(P))
 for i,j,k in F.tolist():
  vertices.merge(i,j);vertices.merge(j,k)
 ix=[vertices.parent(i) for i in range(len(P))]
 distinct=sorted(set(ix));m={i:j for j,i in enumerate(distinct)}
 labels=np.array([m[i] for i in ix]);flabel=labels[F[:,0]]
 surface=bv(P,F)
 network=Net(len(distinct))
 cross=surface.overlap(surface)
 joins=set()
 for j,k in cross:
  u,v=flabel[j],flabel[k]
  if u!=v:
   network.merge(u,v);joins.add(tuple(sorted((int(u),int(v)))))
 free=[i for i in range(len(distinct)) if network.parent(i)!=network.parent(0)]
 # Caps and bark have split vertices on texture/normal seams.
 if free:
  main=set(map(tuple,P[~np.isin(labels,free)]))
  free=[i for i in free if not any(tuple(v) in main for v in P[labels==i])]
 lost=int(sum(np.bincount(labels)[free]))
 info=dict(id=path.stem,parts=len(distinct),contacts=len(joins),unreachable=len(free),missVertices=lost)
 if 'Petioles' in a:
  p,f=a['Petioles']
  n=10
  touched=set(f[i,0]//n for i,j in bv(p,f).overlap(surface))
  info['noPetioleHit']=len(p)//n-len(touched)
 if 'Fruit' in a:
  p,f=a['Fruit']
  info['fruitHits']=len(bv(p,f).overlap(surface))
  info['fruitNearest']=float(min(surface.find_nearest(tuple(v))[3] for v in p[::4])) if not info['fruitHits'] else 0.
 assert info['unreachable']==info['noPetioleHit']==0, info
 print(info,flush=True)
 return info
base=Path(__file__).resolve().parents[2]/'tep'
for stem in ('lim-than-tru','lim-tan-o','lim-song-than','tram-than-thang','tram-tan-rong','tram-don-sang','sao-non','sao-truong-thanh','sao-co-thu'):
 check(base/(stem+'.glb'))
