"""Pack GLBs into standalone Blender projects and verify reopened meshes."""
import bpy,sys,math,numpy as np,struct,json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]/'tep'
def renderable(file):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(file),merge_vertices=False)
 objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 for ob in objs:
  assert ob.data.uv_layers and ob.data.color_attributes
  ob['asset']=file.stem
  ob.data.update()
 points=np.array([v[:] for ob in objs for v in ob.bound_box]);D=max(np.ptp(points,axis=0));center=Vector((points.min(0)+points.max(0))*.5)
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=72;s.cycles.use_denoising=False;s.cycles.use_preview_denoising=False
 s.render.resolution_x=1320;s.render.resolution_y=900;s.render.resolution_percentage=100
 s.world=bpy.data.worlds.new('Tán sáng');s.world.use_nodes=True
 w=s.world.node_tree.nodes.get('Background')
 w.inputs[0].default_value=(.74,.79,.84,1);w.inputs[1].default_value=.42
 s.render.film_transparent=True
 for name,at,en,size in [('Sáng tán rừng',(-.46,-.32,.76),12,.56),('Sáng viền',(.23,.62,.52),7,.6)]:
  lamp=bpy.data.lights.new(name,'AREA');lamp.energy=en;lamp.shape='DISK';lamp.size=size
  o=bpy.data.objects.new(name,lamp);s.collection.objects.link(o);o.location=center+Vector(at)*D*1.38;lamp.energy*=(D*1.38)**2;lamp.size*=D*1.38
  o.rotation_euler=(-Vector(at)).to_track_quat('-Z','Y').to_euler()
 cam=bpy.data.cameras.new('Toàn mẫu');cam.type='ORTHO';cam.ortho_scale=1.5*D;cam.clip_start=.0001
 o=bpy.data.objects.new('Góc xem',cam);s.collection.objects.link(o)
 o.location=center+Vector((-.43,-.98,.72))*D*2;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
 for scr in bpy.data.screens:
  for a in scr.areas:
   if a.type=='VIEW_3D':
    v=a.spaces.active;v.overlay.show_overlays=False
    v.clip_start=.0004;v.region_3d.view_distance=cam.ortho_scale;v.region_3d.view_rotation=o.rotation_euler.to_quaternion()
    v.region_3d.view_location=center;v.region_3d.view_perspective='ORTHO'
    v.shading.type='MATERIAL'
 bpy.ops.object.select_all(action='DESELECT')
 for im in bpy.data.images:
  if im.type=='IMAGE' and not im.packed_file:im.pack()
 store=file.with_suffix('.blend')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(store),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(store))
 blob=file.read_bytes();n=struct.unpack_from('<I',blob,12)[0]
 g=json.loads(blob[20:20+n])
 for m in g['meshes']:
  o=bpy.data.objects[m['name']];prim=m['primitives'][0]
  a=g['accessors'][prim['attributes']['POSITION']]
  offset=g['bufferViews'][a['bufferView']]['byteOffset']
  p=np.frombuffer(blob,dtype='<f4',offset=28+n+offset,count=a['count']*3).reshape(-1,3)
  q=np.empty(len(o.data.vertices)*3,'f')
  o.data.vertices.foreach_get('co',q)
  q=q.reshape(-1,3)
  assert q.shape==p.shape and np.allclose(q,p[:,[0,2,1]]*[1,-1,1],atol=1e-6), (q.shape,p.shape)
  assert len(o.data.polygons)*3==g['accessors'][prim['indices']]['count']
  assert all(np.isfinite(q.flatten()))
  assert o.data.uv_layers and o.data.color_attributes
 images=[im for im in bpy.data.images if im.type=='IMAGE']
 assert len(images)>=3 and all(im.packed_file for im in images)
 print('VERIFIED',file.stem,len(images),store.stat().st_size,flush=True)
for path in sorted(root.glob('nen-dy-*.glb')):renderable(path)
