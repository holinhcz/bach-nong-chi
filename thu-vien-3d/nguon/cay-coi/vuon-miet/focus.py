"""Choose five unobstructed camera directions against actual bark and foliage. Run with Blender."""
import numpy as np, json,struct
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path('patch/thu-vien-3d/tep')
def glb(path):
 raw=path.read_bytes()
 n=struct.unpack_from('<I',raw,12)[0]
 return json.loads(raw[20:20+n]),raw[20+n:]
def annotate(path,ids,views):
 data,body=glb(path)
 data['extras'].update(focus=ids,views=views)
 h=json.dumps(data,separators=(',',':')).encode()
 h+=b' '*(-len(h)%4)
 path.write_bytes(struct.pack('<4s4I',b'glTF',2,len(h)+len(body)+20,len(h),0x4e4f534a)+h+body)
def choose(path):
 g,data=glb(path)
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data,{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=b['byteOffset']+8,count=a['count']*(3 if a['type']=='VEC3' else 1)).reshape(-1,3)
 vs=[];fs=[];n=0
 for m in g['meshes']:
  if m['name'] not in ('Leaves','Trunk','Fruit','Peduncle'):continue
  p=m['primitives'][0];pos=read(p['attributes']['POSITION'])
  fs.extend((read(p['indices'])+n).tolist());vs.extend(pos.tolist());n+=len(pos)
 b=BVHTree.FromPolygons(vs,fs,all_triangles=True)
 fruits=g['extras']['fruit'];opts=[]
 for i,(x,y,z,h) in enumerate(fruits):
  o=Vector((x,y,z));sun=Vector((-.66,.707,.26)).normalized()
  reach=.413 if path.name.startswith('mang') else .63
  def free(p,d):
   return b.ray_cast(p+d*12,-d,12-h*reach)[0] is None
  lit=sum(free(o+Vector((u*h,v*h,0)),sun) for u,v in [(0,0),(.22,.18),(-.22,.1),(.05,-.14)])
  scores=[]
  for a in np.arange(-pi,pi,.279):
   for e in [-.31,-.115,.108,.306]:
    d=Vector((sin(a)*cos(e),sin(e),cos(a)*cos(e)))
    if not free(o,d):continue
    U=Vector((cos(a),0,-sin(a)));V=d.cross(U)
    clear=0
    for u,v in [(0,.38),(0,-.42),(.29,0),(-.29,0),(.32,.29),(-.32,.29),(.28,-.3),(-.28,-.3),(0,.68),(.49,.12),(-.49,.12),(.53,-.54),(-.53,-.54)]:
     if free(o+(u*U+v*V)*h,d):clear+=1
    scores.append((clear+lit*.66+1.27*d.dot(sun)+.17*d.dot(o)-.54*abs(e)+1.6*h,a,e))
  if scores:opts.append((max(scores),i))
 ids=[];views=[]
 for (score,a,e),i in sorted(opts,reverse=True):
  if any(g['extras']['tags'][i]==g['extras']['tags'][j] for j in ids):continue
  ids.append(i);views.append([round(float(a),4),e])
  if len(ids)==5:break
 assert len(ids)==5,path
 print(path.name,ids,views,flush=True)
 for ext in ['','-lod1','-lod2']:annotate(path.with_name(path.stem+ext+'.glb'),ids,views)
for name,_,_ in json.loads(Path(__file__).with_name('variants.json').read_text()):
 if not name.endswith('-con'):choose(root/(name+'.glb'))
