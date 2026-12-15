import bpy, os
from pathlib import Path
from mathutils import Vector
root=Path.cwd()
out=root/'stills';out.mkdir(exist_ok=True)
rows=[
 ('dua-non',1.19,0,5.05,.66,0),
 ('dua-truong-thanh',6.03,.52,14.9,8.1,1.36),
 ('dua-sai-qua',4.99,-.38,12.7,5.25,-.49),
 ('dua-gia',5.38,-2.5,15.9,7.03,-5.74),
 ('dua-moc-cum',5.35,-.5,14.4,7.52,-3.06),
]
for name,z,x,span,tip,tx in [rows[2]]:
 for mode in ('full','detail'):
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.ops.import_scene.gltf(filepath=str(root/f'patch/thu-vien-3d/tep/{name}.glb'))
  sc=bpy.context.scene
  for mat in bpy.data.materials:
   if not mat.use_nodes:continue
   n=mat.node_tree.nodes;l=mat.node_tree.links
   p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
   o=next(x for x in n if x.type=='OUTPUT_MATERIAL')
   src=p.inputs['Base Color']
   geo=n.new('ShaderNodeNewGeometry')
   dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(.62,-.5,.62);l.new(geo.outputs['Normal'],dot.inputs[0])
   amp=n.new('ShaderNodeMath');amp.operation='MULTIPLY_ADD';amp.inputs[1].default_value=.52;amp.inputs[2].default_value=.86;l.new(dot.outputs['Value'],amp.inputs[0])
   color=n.new('ShaderNodeMixRGB');color.blend_type='MULTIPLY';color.inputs[0].default_value=1
   if src.is_linked:l.new(src.links[0].from_socket,color.inputs[1])
   else:color.inputs[1].default_value=src.default_value
   l.new(amp.outputs[0],color.inputs[2])
   e=n.new('ShaderNodeEmission');l.new(color.outputs[0],e.inputs[0]);l.new(e.outputs[0],o.inputs[0])
  w=bpy.data.worlds.new('Background');sc.world=w;w.use_nodes=True
  w.node_tree.nodes['Background'].inputs[0].default_value=(.67,.68,.61,1)
  cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));sc.collection.objects.link(cam);sc.camera=cam
  c=Vector((x,0,z)) if mode=='full' else Vector((tx,0,tip))
  cam.location=c+Vector((3.1,-16,3.8 if mode=='full' else 1.8))
  cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO'
  cam.data.ortho_scale=span if mode=='full' else (1.8 if name=='dua-non' else 4.62)
  sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=False
  sc.render.threads_mode='FIXED';sc.render.threads=3
  sc.render.resolution_x=672;sc.render.resolution_y=644 if mode=='full' else 448;sc.render.resolution_percentage=100
  sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=91
  sc.render.filepath=str(out/f'{name}-{mode}.jpg');bpy.ops.render.render(write_still=True)
