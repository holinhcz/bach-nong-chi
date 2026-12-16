"""Run with Blender in background. Intersections exclude shared hub contacts."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import numpy as np,struct,json
files=sorted(Path('patch/thu-vien-3d/tep').glob('gao-*.glb'))
assert len(files)==15
def smooth(a,b,v):
 t=np.clip((v-a)/(b-a),0.,1.)
 return t*t*(3-2*t)
def sway(v):
 x,y,z=v.T
 if not t:return v
 h=y-1.
 flex=smooth(.45,1.85,y)
 a=.0061*np.sin(1.53*t)+.0024*np.sin(3.28*t)
 b=.0034*np.sin(1.11*t)+.0015*np.sin(2.62*t)
 roll=.0027*np.sin(2.03*t)
 return v+flex[:,None]*np.stack([a*h-z*roll,-.7*(x*a+z*b),b*h+x*roll],axis=1)
for t,file in [(t,f) for t in (0.,.5,2.1,3.9,5.3,8.7) for f in files]:
 print("wind",t,flush=True)
 raw=file.read_bytes();size=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+size]);data=raw[28+size:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 M={m['name']:m['primitives'][0] for m in g['meshes']}
 def geo(k):
  p=M[k];return sway(read(p['attributes']['POSITION'])),read(p['indices']).reshape(-1,3)
 def BV(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 ex=g['extras'];lod=ex['lod']
 print(file.name,ex,flush=True)
 for k in M:
  v,f=geo(k)
  assert np.isfinite(v).all() and f.max()<len(v)
  u,w,x=v[f].transpose(1,0,2)
  assert np.min(np.linalg.norm(np.cross(w-u,x-u),axis=1))>1.e-12,(file,k)
 if 'Leaves' in M:
  v,f=geo('Leaves')
  stride=len(v)//(ex['compound']*5)
  nf=len(f)//(ex['compound']*5)
  s=BV(v,f)
  pairs=[(a,b) for a,b in s.overlap(s) if a<b and a//nf!=b//nf and not (a//(5*nf)==b//(5*nf) and a%nf<([2,1,1][lod]) and b%nf<([2,1,1][lod]))]
  assert not pairs,(file,len(pairs))
  print('leaf hits',len(pairs),'different clusters',sum(a//(5*nf)!=b//(5*nf) for a,b in pairs),flush=True)
 if 'Petals' in M:
  v,f=geo('Petals')
  nf=len(f)//ex['flowers']
  s=BV(v,f)
  petals=nf//5
  hits=[(a,b) for a,b in s.overlap(s) if a<b and a//petals!=b//petals]
  print("intersecting petals",len(hits),flush=True)
  assert not hits
  for name in ('Boughs','Twigs','Trunk'):
   hits=s.overlap(BV(*geo(name)))
   assert not hits,(file,name,len(hits))
 # Branch and root groups should contact the trunk.
 trunk=BV(*geo('Trunk'))
 for name in ['Roots','Boughs']:
  assert trunk.overlap(BV(*geo(name))),name
