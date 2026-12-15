import bpy,pathlib,json,sys
from mathutils import Vector
o=pathlib.Path(sys.argv[sys.argv.index('--')+1])
cam=json.loads((o/'camera.json').read_text())
for name,meta in cam.items():
 for v in ['v7','v8']:
  bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
  bpy.ops.import_scene.gltf(filepath=str(o/(name+'-'+v+'.glb')))
  n=Vector(meta['normal']).normalized();u=Vector(meta['along']).normalized()
  n=(n+.21*u).normalized();length=meta['length']
  bpy.ops.object.camera_add(location=n*1.15)
  camera=bpy.context.object
  camera.rotation_euler=(-n).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO'
  camera.data.ortho_scale=length*1.37;camera.data.clip_start=.001;scene.camera=camera
  scene.world=bpy.data.worlds.new('Tản sáng')
  scene.world.use_nodes=True;W=scene.world.node_tree.nodes.get('Background')
  W.inputs[0].default_value=(.44,.47,.41,1);W.inputs[1].default_value=.6
  bpy.ops.object.light_add(type='AREA',location=n*.9+Vector((-.4,-.1,.18)))
  l=bpy.context.object;l.data.energy=16;l.data.size=.65;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
  scene.render.engine='CYCLES';scene.cycles.samples=18
  scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=3
  scene.view_settings.view_transform='AgX'
  scene.render.resolution_x=640;scene.render.resolution_y=600;scene.render.resolution_percentage=100
  scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
  scene.render.filepath=str(o/(name+'-'+v+'-la.jpg'))
  bpy.ops.render.render(write_still=True)
