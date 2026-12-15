import bpy,sys,os
from mathutils import Vector
root=os.getcwd();out=os.path.join(root,'tre-viet-360/stills');os.makedirs(out,exist_ok=True)
def aim(o,point):o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,w,size,pos,look):
 d=bpy.data.lights.new(name,'AREA');d.energy=w;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=pos;aim(o,look)
variants=[
 ('tre-lang',6.08,10.43,0,3.7,15.5),
 ('tre-gai',4.89,7.15,.35,3.6,14),
 ('tre-rung',7.7,12.58,0,4.6,17.7),
 ('tre-ven-song',4.65,7.92,-3.2,4.05,15.7),
 ('tre-gia-kho',4.62,6.72,.08,3.5,12.4)
]
for slug,c,top,x,sz,full in variants:
 for version,detail in [('v4',True),('v3',True),('v4',False),('v3',False)]:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  s=bpy.context.scene
  folder='original' if version=='v3' else 'patch/thu-vien-3d/tep'
  bpy.ops.import_scene.gltf(filepath=f'{root}/.build/tre/{folder}/{slug}.glb')
  for mat in bpy.data.materials:
   if not mat.use_nodes:continue
   nt=mat.node_tree
   p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
   out_node=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
   if not p or not out_node:continue
   base=p.inputs['Base Color']
   matcolor=nt.nodes.new('ShaderNodeMixRGB');matcolor.blend_type='MULTIPLY';matcolor.inputs[0].default_value=1
   if base.is_linked:nt.links.new(base.links[0].from_socket,matcolor.inputs[1])
   else:matcolor.inputs[1].default_value=base.default_value
   geo=nt.nodes.new('ShaderNodeNewGeometry')
   dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(.43,-.55,.72);nt.links.new(geo.outputs['Normal'],dot.inputs[0])
   absolute=nt.nodes.new('ShaderNodeMath');absolute.operation='ABSOLUTE';nt.links.new(dot.outputs['Value'],absolute.inputs[0])
   ramp=nt.nodes.new('ShaderNodeMath');ramp.operation='MULTIPLY_ADD';ramp.inputs[1].default_value=.45;ramp.inputs[2].default_value=.92;nt.links.new(absolute.outputs[0],ramp.inputs[0])
   nt.links.new(ramp.outputs[0],matcolor.inputs[2])
   em=nt.nodes.new('ShaderNodeEmission');nt.links.new(matcolor.outputs[0],em.inputs[0]);em.inputs[1].default_value=1.45;nt.links.new(em.outputs[0],out_node.inputs[0])
  w=bpy.data.worlds.new('Soft neutral');s.world=w;w.use_nodes=True
  w.node_tree.nodes['Background'].inputs[0].default_value=(.47,.49,.47,1)
  w.node_tree.nodes['Background'].inputs[1].default_value=.55
  cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));s.collection.objects.link(cam);s.camera=cam
  cent=(x,0,top+.29 if detail else c)
  cam.location=(x+2.4,-14,cent[2]+(7.4 if detail else 7.2));aim(cam,cent)
  cam.data.type='ORTHO';cam.data.ortho_scale=sz if detail else full
  for name,energy,size,pos in [('Key',1480,7,(-3,-6,12)),('Fill',510,8,(4,4,8))]:light(name,energy,size,pos,cent)
  s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False
  s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_percentage=100
  s.render.resolution_x=740 if detail else 540;s.render.resolution_y=545 if detail else 600
  s.view_settings.view_transform='Standard';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=89
  s.render.filepath=f'{out}/{slug}-{version}-{"la" if detail else "cay"}.jpg'
  bpy.ops.render.render(write_still=True)
