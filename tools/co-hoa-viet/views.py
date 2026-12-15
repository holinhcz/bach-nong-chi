import bpy,math,sys,pathlib,json,os
from mathutils import Vector as V
root=pathlib.Path(sys.argv[sys.argv.index('--')+1])
ids=sys.argv[sys.argv.index('--')+2:]
dist=root/'site/dist'
for name in ids:
 f=dist/'models'/f'{name}.glb'
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(f))
 scene=bpy.context.scene
 meshes=[o for o in scene.objects if o.type=='MESH']
 pts=[ob.matrix_world@V(c) for ob in meshes for c in ob.bound_box]
 mi=V([min(v[i] for v in pts) for i in range(3)])
 ma=V([max(v[i] for v in pts) for i in range(3)])
 center=(mi+ma)/2;s=max(ma-mi);mid=(center.x,center.y,center.z)
 for o in meshes:
  for m in o.data.materials:
   if m and m.use_nodes:
    for n in m.node_tree.nodes:
     if n.type=='BSDF_PRINCIPLED':n.inputs['Specular IOR Level'].default_value=.27
 angle=os.environ.get('FLORA_ANGLE','top')
 if angle!='below':
  bpy.ops.mesh.primitive_plane_add(size=s*200,location=(center.x,center.y,mi.z-s*.008))
  mat=bpy.data.materials.new('Nền sáng');mat.diffuse_color=(.54,.59,.49,1);bpy.context.object.data.materials.append(mat)
 bpy.ops.object.camera_add(location=center+V((.05,-.25,3.7) if angle=='top' else (1.7,-3.2,-1.10)).normalized()*s*4)
 cam=bpy.context.object
 cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO';cam.data.ortho_scale=s*1.38;cam.data.clip_start=s*.015;cam.data.clip_end=s*230;scene.camera=cam
 for pos,power,scale,color in [((-1.6,-1.9,3.5),105,3.2,(1,.957,.866)),((2.4,-.2,2.7),65,3.2,(.85,.93,1)),((.5,1.8,3.4),55,2.6,(1,.972,.885))]:
  bpy.ops.object.light_add(type='AREA',location=center+V(pos)*s)
  o=bpy.context.object;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power*s*s;o.data.size=scale*s;o.data.color=color
 scene.world=bpy.data.worlds.new('Ánh sáng tản');scene.world.use_nodes=True
 scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.65,.68,.63,1)
 scene.world.node_tree.nodes['Background'].inputs[1].default_value=.85
 scene.render.engine='CYCLES';scene.cycles.samples=10;scene.cycles.use_denoising=False
 scene.cycles.max_bounces=5
 scene.render.resolution_x=580;scene.render.resolution_y=500;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='WEBP';scene.render.image_settings.quality=86
 scene.view_settings.view_transform='AgX'
 scene.render.filepath=str(dist/'thumbs'/f'{name}-{angle}.webp')
 bpy.ops.render.render(write_still=True)
 print('PREVIEW',name,'bounds',mi[:],ma[:],flush=True)
