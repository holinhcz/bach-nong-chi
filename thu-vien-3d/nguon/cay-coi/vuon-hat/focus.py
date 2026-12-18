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
def annotate(path,ids,views,flowers):
 data,body=glb(path)
 data['extras'].update(focus=ids,views=views)
 if not data['extras']['lod']:data['extras']['flowerViews']=flowers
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
  if m['name'] not in ('Leaves','Trunk','Fruit','Peduncle','Blossoms','Nuts'):continue
  p=m['primitives'][0];pos=read(p['attributes']['POSITION'])
  fs.extend((read(p['indices']).astype(np.int64)+n).tolist());vs.extend(pos.tolist());n+=len(pos)
 b=BVHTree.FromPolygons(vs,fs,all_triangles=True)
 fruits=g['extras']['fruit'];opts=[]
 for i,(x,y,z,h) in enumerate(fruits):
  o=Vector((x,y,z));sun=Vector((-.66,.707,.26)).normalized()
  reach=.65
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
    broadside=abs(d.dot(Vector(g['extras']['nutFace'][i]))) if 'nutFace' in g['extras'] else 0
    scores.append((clear+6.0*broadside+lit*.66+1.27*d.dot(sun)+.17*d.dot(o)-.54*abs(e)+1.6*h,a,e))
  if scores:opts.append((max(scores),i))
 ids=[];views=[]
 for (score,a,e),i in sorted(opts,reverse=True):
  if any(g['extras']['tags'][i]//100==g['extras']['tags'][j]//100 for j in ids) and path.name.startswith('ca-phe'):continue
  ids.append(i);views.append([round(float(a),4),e])
  if len(ids)==5:break
 assert len(ids)==5,path
 # Aim towards an open corolla from the lit side, away from overhanging blades.
 candidates=[]
 for x,y,z,r,ax,ay,az in g['extras']['flowerSites']:
  center=Vector((x,y,z));axis=Vector((ax,ay,az))
  best=None
  for a in np.arange(-pi,pi,.37):
   for elev in (-1.09,-.77,-.49,-.26,.04,.24):
    d=Vector((sin(a)*cos(elev),sin(elev),cos(a)*cos(elev)))
    if d.dot(axis)<.08:continue
    U=Vector((cos(a),0,-sin(a)));V=d.cross(U)
    def visible(u,v):
     o=center+(u*U+v*V)*r
     return b.ray_cast(o+d*12,-d,12-r*1.24)[0] is None
    if not visible(0,0):continue
    score=sum(visible(u,v) for u,v in [(-.58,0),(.58,0),(0,.58),(0,-.58),(1,1),(-1,1),(1,-1),(-1,-1),(0,1.5),(0,-1.5),(-1.5,0),(1.5,0)])
    score+=2.4*axis.dot(d)+1.34*d.dot(sun)+.33*center.dot(d)
    if best is None or score>best[0]:
     best=(score,[x,y,z,r*(8.25 if path.name.startswith("dieu") else 6.8),round(float(a),4),elev])
  if best:candidates.append(best)
 flowers=[]
 for score,view in sorted(candidates,reverse=True):
  if all((Vector(view[:3])-Vector(p[:3])).length>.08 for p in flowers):flowers.append(view)
  if len(flowers)==4:break
 assert flowers,path
 print(path.name,ids,len(flowers),'flower views',flush=True)
 for ext in ['','-lod1','-lod2']:annotate(path.with_name(path.stem+ext+'.glb'),ids,views,flowers)
for name,_,_ in json.loads(Path(__file__).with_name('variants.json').read_text()):
 if not name.endswith('-con'):choose(root/(name+'.glb'))
