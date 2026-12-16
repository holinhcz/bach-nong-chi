"""Check all triangles of green fan blades in Blender. Skip edge and vertex neighbours."""
from pathlib import Path
import numpy as np,json,struct
from mathutils.bvhtree import BVHTree
from collections import Counter
files=sorted(Path('patch/thu-vien-3d/tep').glob('co-ta-*.glb'))
assert len(files)==9
for f in files:
 raw=f.read_bytes()
 length=struct.unpack_from('<I',raw,12)[0]
 g=json.loads(raw[20:20+length]);data=raw[length+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 m=next(x for x in g["meshes"] if x["name"]=="Leaves")["primitives"][0]
 F=read(m["indices"]).reshape(-1,3)
 V=read(m["attributes"]["POSITION"])
 t=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
 size=len(F)//g["extras"]["fronds"]
 pairs=[(a,b) for a,b in t.overlap(t) if a<b and not set(F[a]).intersection(F[b])]
 cross={(i//size,j//size) for i,j in pairs if i//size!=j//size}
 within={i//size for i,j in pairs if i//size==j//size}
 print(f.name,"cross-frond pairs",len(cross),"self crossings",len(within),"out of",g["extras"]["fronds"])
 assert not within and not cross, f.name
