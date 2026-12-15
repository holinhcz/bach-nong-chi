import bpy,sys,os
from mathutils import Vector
root=os.getcwd();out=os.path.join(root,'cay-da-360/stills');os.makedirs(out,exist_ok=True)
def aim(o,point):o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,w,size,pos,look):
 d=bpy.data.lights.new(name,'AREA');d.energy=w;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=pos;aim(o,look)
variants=[('da-lang',6.02,9.4,.15,4.75,23.5),('da-ben',4.51,7.6,-3.63,4.88,23.4),('da-rung',7.30,11.7,.03,4.73,21.8)]
for slug,c,top,x,sz,full in variants:
 for version,view in [(v,j) for v in ('v6','v7') for j in ('cay','la','re','lod1','lod2')]:
  detail=view in ('la','re')
  lod=('-'+view) if view in ('lod1','lod2') else ''
  bpy.ops.wm.read_factory_settings(use_empty=True)
  s=bpy.context.scene
  folder='original' if version=='v6' else 'patch/thu-vien-3d/tep'
  bpy.ops.import_scene.gltf(filepath=f'{root}/.build/da/{folder}/{slug}{lod}.glb')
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
   em=nt.nodes.new('ShaderNodeEmission');nt.links.new(matcolor.outputs[0],em.inputs[0]);em.inputs[1].default_value=1.02;nt.links.new(em.outputs[0],out_node.inputs[0])
  w=bpy.data.worlds.new('Soft neutral');s.world=w;w.use_nodes=True
  w.node_tree.nodes['Background'].inputs[0].default_value=(.66,.65,.59,1)
  w.node_tree.nodes['Background'].inputs[1].default_value=.68
  cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));s.collection.objects.link(cam);s.camera=cam
  cent=(x if view!="re" else (x*.6 if slug=="da-ben" else 0),0,top+.29 if view=="la" else (2.1 if view=="re" else c))
  cam.location=(x+2.4,-14,cent[2]+(2.7 if view=="re" else 6.0));aim(cam,cent)
  cam.data.type='ORTHO';cam.data.ortho_scale=(10.5 if view=="re" else sz) if detail else full
  for name,energy,size,pos in [('Key',1480,7,(-3,-6,12)),('Fill',510,8,(4,4,8))]:light(name,energy,size,pos,cent)
  s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=False
  s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_percentage=100
  s.render.resolution_x=740 if detail else 540;s.render.resolution_y=545 if detail else 600
  s.view_settings.view_transform='Standard';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=89
  s.render.filepath=f'{out}/{slug}-{version}-{view}.jpg'
  bpy.ops.render.render(write_still=True)
