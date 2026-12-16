"""Sample 12 phases of the WebGL breeze on each individual GLB in Blender."""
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
 # Sample the viewer's deformation at 12 different phases.
 def smooth(a,b):
  r=np.clip((V[:,1]-a)/(b-a),0,1)
  return r*r*(3-2*r)
 flex=smooth(.22,2.4)*(.52+.48*smooth(2,8))
 x,y,z=V.T
 for breeze in np.arange(1,13)*.71:
  phase=breeze*1.76+x*.61+z*.39
  wave=np.sin(phase)+.4*np.sin(1.92*phase+z*1.12)
  W=V+flex[:,None]*np.stack([.066*wave,.041*np.sin(phase*1.45+x*2.06),.036*np.cos(.87*phase)],1)
  tree=BVHTree.FromPolygons(W.tolist(),F.tolist(),all_triangles=True)
  pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a]).intersection(F[b])]
  assert not pairs,(f,breeze,len(pairs))
 print(f.name,'12 phases OK',flush=True)
