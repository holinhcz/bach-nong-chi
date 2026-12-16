"""Run with Blender 4.3 and the original reu-dat-am.blend open."""
from pathlib import Path
import json,struct
from collections import defaultdict
import numpy as np
import bpy
root=Path(__file__).resolve().parents[3]/'tep'
scene=bpy.context.scene
rng=np.random.default_rng(15)
parts=defaultdict(list)
def append(key,p,f,c):
 v=np.asarray(p,dtype='f4')
 parts[key].append((v[:,[0,2,1]]*[.01,.01,-.01],np.array(f),np.broadcast_to(c,v.shape)))
def source(path):
 raw=path.read_bytes()
 n=struct.unpack_from('<I',raw,12)[0]
 g=json.loads(raw[20:20+n])
 def load(i):
  a=g['accessors'][i]
  v=g['bufferViews'][a['bufferView']]
  t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  return np.frombuffer(raw,t,v['byteLength']//np.dtype(t).itemsize,28+n+v['byteOffset']).reshape(a['count'],-1)
 for mesh in g['meshes']:
  m=mesh['primitives'][0];atts=m['attributes']
  yield mesh['name'],load(atts['POSITION'])[:,[0,2,1]]*[1,-1,1],load(m['indices']).reshape(-1,3),load(atts['COLOR_0'])[:,:3]/255.
def verts(me):
 p=np.empty(len(me.vertices)*3,'f4')
 me.vertices.foreach_get('co',p)
 return p.reshape(-1,3)
def polygons(me):
 me.calc_loop_triangles()
 a=np.empty(len(me.loop_triangles)*3,'i4')
 me.loop_triangles.foreach_get('vertices',a)
 return a.reshape(-1,3)
def transform(p,ob):
 mat=np.array(ob.matrix_world)
 return p@mat[:3,:3].T+mat[:3,3]
def soil():
 # Retain the relief. Extend the front edge below the outlying moss.
 ground=verts(scene.objects['Nền đất'].data).reshape(320,320,3)[::2,::2]
 rim=np.repeat(ground[:,0:1],38,axis=1)
 rim[:,:,1]-=np.arange(38,0,-1)*.22
 rim[:,:,2]=rng.uniform(-.08,.08,rim.shape[:2])
 grid=np.concatenate([rim,ground],axis=1)
 w,h=grid.shape[:2]
 i=np.arange(w*h).reshape(w,h)
 a=i[:-1,:-1].ravel();b=a+h
 f=np.vstack([np.stack((a,b,b+1),1),np.stack((a,b+1,a+1),1)])
 p=grid.reshape(-1,3)
 x,y,z=p.T
 c=(.9+.19*np.sin(x*2+y)+rng.uniform(-.4,.55,len(p)))[:,None]*[.126,.065,.028]
 append('Soil',p,f,c)
 border=np.r_[i[:,0],i[-1,1:],i[-2::-1,-1],i[0,-2:0:-1]]
 top=p[border];bottom=top.copy();bottom[:,2]=-1.9
 a=np.arange(len(top));b=np.roll(a,-1);n=len(a)
 f=np.vstack([np.stack(t,1) for t in ((a,a+n,b),(a+n,b+n,b),(b+n,a+n,a*0+2*n))])
 append('Bank',np.vstack([top,bottom,[0,0,-1.9]]),f,np.vstack((c[border]*.64,c[border]*.23,c[:1]*.23)))
soil()
slugs=['dem','bo','sao','long-chim','bao-tu']
carpets=[o for o in scene.objects if o.parent and o.name.startswith('Đệm gốc')]
master={o.data.name:int(o.users_collection[0].name[:2])-1 for o in carpets if o.users_collection[0].name[:2]!='06'}
assert len(carpets)==23 and len(master)==5
for ob in carpets:
 k=master[ob.data.name]
 lod=2 if ob.users_collection[0].name.startswith('06') else 1
 for kind,p,f,c in source(root/('reu-rung-'+slugs[k]+'-lod'+str(lod)+'.glb')):
  group='Moss' if lod==1 else 'Border'
  if kind in ['Capsules','Setae']:group='Spores'
  append(group,transform(p,ob),f.astype('i4'),c)
deps=bpy.context.evaluated_depsgraph_get()
for ob in scene.objects:
 if ob.parent or ob.name=='Nền đất' or ob.type not in ['MESH','CURVE']:continue
 stone=ob.name.startswith('Đá vụn')
 if stone and max(ob.scale)<.24:continue
 obj=ob.evaluated_get(deps)
 me=obj.to_mesh()
 p=transform(verts(me),ob);f=polygons(me)
 material=me.materials[0]
 ramp=next(n for n in material.node_tree.nodes if n.type=='VALTORGB')
 rgb=np.array(ramp.color_ramp.elements[1].color)[:3]/1.85
 if stone and max(ob.scale)<.9:
  # Six points suffice for small grains in the interactive version.
  p=transform(np.vstack((np.eye(3),-np.eye(3))),ob)
  f=np.array([[0,1,2],[1,3,2],[3,4,2],[4,0,2],[1,0,5],[3,1,5],[4,3,5],[0,4,5]])
 c=rgb[None,:]*rng.uniform(.58,1.48,(len(p),1))
 append('Stones' if stone else 'Litter',p,f,c)
 obj.to_mesh_clear()
def unit(p):return p/np.maximum(1e-20,np.linalg.norm(p,axis=1,keepdims=True))
def write():
 data=bytearray()
 g={'asset':{'version':'2.0','generator':'Reu tren dat am'},'scene':0,'scenes':[{'nodes':[]}],
    'meshes':[],'nodes':[],'materials':[],'bufferViews':[],'accessors':[]}
 def push(a,typ,kind,idx=False,position=False):
  while len(data)%4:data.append(0)
  v=len(g['bufferViews'])
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes,target=34963 if idx else 34962))
  data.extend(a.tobytes())
  att=dict(bufferView=v,componentType=typ,count=len(a),type=kind)
  if typ==5121:att['normalized']=True
  if position:att.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  g['accessors'].append(att)
  return len(g['accessors'])-1
 total=0
 for name,pieces in parts.items():
  p=np.vstack([t[0] for t in pieces])
  ptr=np.cumsum([0]+[len(t[0]) for t in pieces])
  f=np.vstack([t[1]+start for t,start in zip(pieces,ptr)])
  c=np.vstack([t[2] for t in pieces])
  a,b,d=p[f].transpose(1,0,2)
  f=f[np.linalg.norm(np.cross(b-a,d-a),axis=1)>1e-16]
  ids,indices=np.unique(f,return_inverse=True)
  f=indices.reshape(-1,3)
  p=p[ids];c=c[ids]
  norm=np.zeros_like(p)
  a,b,d=p[f].transpose(1,0,2)
  fn=unit(np.cross(b-a,d-a))
  for j in range(3):np.add.at(norm,f[:,j],fn)
  norm[np.linalg.norm(norm,axis=1)<1e-8]=[0,1,0]
  rgba=np.column_stack((c,np.ones(len(c))))
  attrs={'POSITION':push(p.astype('<f4'),5126,'VEC3',position=True),'NORMAL':push(unit(norm).astype('<f4'),5126,'VEC3'),
         'COLOR_0':push(np.clip(np.rint(rgba*255),0,255).astype('u1'),5121,'VEC4')}
  small=len(p)<65535
  idx=push(f.flatten().astype('<u2' if small else '<u4'),5123 if small else 5125,'SCALAR',True)
  i=len(g['meshes'])
  g['scenes'][0]['nodes'].append(i)
  g['nodes'].append(dict(name=name,mesh=i))
  g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=idx,material=i)]))
  g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.71 if name in ('Moss','Border','Spores') else .86)))
  total+=len(f)
 while len(data)%4:data.append(0)
 g['buffers']=[dict(byteLength=len(data))]
 h=json.dumps(g,separators=(',',':')).encode()
 h+=b' '*(-len(h)%4)
 out=root/'reu-dat-am.glb'
 out.write_bytes(struct.pack('<4s3I4s',b'glTF',2,len(h)+len(data)+28,len(h),b'JSON')+h+struct.pack('<I4s',len(data),b'BIN\0')+data)
 print('Triangles',total,'bytes',out.stat().st_size)
write()
