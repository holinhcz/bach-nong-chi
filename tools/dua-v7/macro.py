import bpy, numpy as np, json, struct
from pathlib import Path
from mathutils import Vector
root=Path.cwd()
for slug in ('dua-non','dua-truong-thanh','dua-sai-qua','dua-gia','dua-moc-cum'):
 path=root/f'patch/thu-vien-3d/tep/{slug}.glb'
 raw=path.read_bytes();s=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+s]);data=raw[28+s:]
 p=next(m['primitives'][0] for m in g['meshes'] if m['name']=='Leaves')
 def get(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];o=v['byteOffset']
  return np.frombuffer(data[o:o+v['byteLength']],{5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1)
 V=get(p['attributes']['POSITION']);U=get(p['attributes']['TEXCOORD_0']);C=get(p['attributes']['COLOR_0']);F=get(p['indices']).reshape(-1,3)
 parents=list(range(len(V)))
 def find(i):
  while parents[i]!=i:
   parents[i]=parents[parents[i]];i=parents[i]
  return i
 for i,j,k in F.tolist():
  a=find(i);b=find(j);c=find(k);parents[b]=a;parents[c]=a
 blocks={}
 for i in range(len(V)):blocks.setdefault(find(i),[]).append(i)
 tiles=[]
 for members in blocks.values():
  if len(members)!=80:continue
  ids=np.array(members)
  if np.any(np.diff(ids)!=1) or np.mean(U[ids,0])>.75:continue
  pp=V[ids]
  l=np.linalg.norm(pp[2]-pp[-3]);w=np.linalg.norm(pp[35]-pp[39])
  if l>.38 and w>.035:tiles.append((ids,l,w))
 assert tiles
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(path))
 sc=bpy.context.scene;mat=next(o for o in sc.objects if o.name=='Leaves').data.materials[0]
 for o in list(sc.objects):bpy.data.objects.remove(o,do_unlink=True)
 color_name=next(n.layer_name for n in mat.node_tree.nodes if n.type=='VERTEX_COLOR')
 candidates=[max(tiles,key=lambda x:x[2]),max(tiles,key=lambda x:x[2]*(.98 if np.mean(U[x[0],0])<.5 else .4) if slug!='dua-gia' else x[2]*(1.4 if np.mean(U[x[0],0])>.5 else .55))]
 for k,(ids,l,w) in enumerate(candidates):
  v=V[ids];a=v[-3]-v[2];a/=np.linalg.norm(a);b=v[39]-v[35];b=b-a*b.dot(a);b/=np.linalg.norm(b);n=np.cross(a,b)
  v=(v-v[2])@np.column_stack((a,b,n))/l
  v[:,0]-=.51;v[:,1]+=(.1 if k==0 else -.12)
  angle=.055 if k==0 else -.12
  v[:,:2]=v[:,:2]@np.array([[np.cos(angle),np.sin(angle)],[-np.sin(angle),np.cos(angle)]])
  faces=F[np.all((F>=ids[0])&(F<=ids[-1]),axis=1)]-ids[0]
  m=bpy.data.meshes.new('Leaflet from GLB');m.from_pydata(v.tolist(),[],faces.tolist());m.update()
  o=bpy.data.objects.new('Lá chét từ GLB',m);sc.collection.objects.link(o);m.materials.append(mat)
  us=m.uv_layers.new(name='UVMap');color=m.color_attributes.new(name=color_name,type='FLOAT_COLOR',domain='POINT')
  for li in m.loops:
   uv=U[ids[li.vertex_index]];us.data[li.index].uv=(float(uv[0]),float(1-uv[1]))
  for j,q in enumerate(C[ids]):color.data[j].color=tuple(q.astype(float)/255)
  for x in m.polygons:x.use_smooth=True
 nodes=mat.node_tree.nodes;links=mat.node_tree.links
 bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
 src=bs.inputs['Base Color'].links[0].from_socket
 geo=nodes.new('ShaderNodeNewGeometry')
 dot=nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(.48,.47,.74)
 links.new(geo.outputs['Normal'],dot.inputs[0])
 amp=nodes.new('ShaderNodeMath');amp.operation='MULTIPLY_ADD';amp.inputs[1].default_value=.35;amp.inputs[2].default_value=.93;links.new(dot.outputs[0],amp.inputs[0])
 mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;links.new(src,mix.inputs[1]);links.new(amp.outputs[0],mix.inputs[2])
 e=nodes.new('ShaderNodeEmission');links.new(mix.outputs[0],e.inputs[0]);e.inputs[1].default_value=1.25
 links.new(e.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
 w=bpy.data.worlds.new('Pale');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.63,.63,.54,1)
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));sc.collection.objects.link(cam);sc.camera=cam
 cam.location=(0,-.08,2.2);cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=1.14
 sc.render.engine='CYCLES';sc.cycles.samples=7;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=3
 sc.render.resolution_x=1400;sc.render.resolution_y=580;sc.render.resolution_percentage=100
 sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
 sc.render.filepath=str(root/f'stills/{slug}-leaf.jpg');bpy.ops.render.render(write_still=True)
