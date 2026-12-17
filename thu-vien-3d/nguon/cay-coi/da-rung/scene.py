import bpy,math,os,sys
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.name='Đá rừng ẩm'
scene.render.engine='CYCLES'
scene.cycles.samples=int(os.environ.get('SAMPLES','90'))
scene.cycles.use_denoising=False
scene.cycles.max_bounces=4
scene.render.resolution_percentage=100
scene.render.resolution_x=int(os.environ.get('WIDTH','1800'))
scene.render.resolution_y=round(scene.render.resolution_x*.81)
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world=bpy.data.worlds.new('Ánh sáng tản')
scene.world.color=(.215,.252,.31)
bpy.context.preferences.filepaths.save_version=0
def group(name):
 c=bpy.data.collections.new(name)
 scene.collection.children.link(c);return c
for idx,(stem,name,x,y,angle) in enumerate([
 ('tang','Đá tảng',-.73,.65,-.37),('voi','Đá vôi',.81,.69,-.18),
 ('phien','Đá phiến',-.64,-.75,-.39),('cuoi','Cuội suối',.79,-.71,-.3)]):
 coll=group('%02d · %s'%(1+idx,name))
 control=bpy.data.objects.new(name,None);coll.objects.link(control)
 control.empty_display_type='CIRCLE';control.empty_display_size=.19
 control.location=(x,y,0);control.rotation_euler[2]=angle
 with bpy.data.libraries.load(str(Path(__file__).resolve().parents[3]/'tep'/('da-rung-'+stem+'.blend')),link=False) as (available,local):
  local.objects=available.objects
 for obj in local.objects:
  coll.objects.link(obj);obj.parent=control
stage=group('05 · Nền, máy ảnh và đèn')
def relocate(obj):
 for c in list(obj.users_collection):c.objects.unlink(obj)
 stage.objects.link(obj)
bpy.ops.mesh.primitive_plane_add(size=200)
ground=bpy.context.object;ground.name='Nền chụp';relocate(ground)
mat=bpy.data.materials.new('Cát nhạt');mat.diffuse_color=(.49,.455,.368,1)
mat.use_nodes=True
mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color
mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.94
ground.data.materials.append(mat)
def light(name,position,power,size,color):
 data=bpy.data.lights.new(name,type='AREA')
 obj=bpy.data.objects.new(name,data);stage.objects.link(obj)
 obj.location=position;obj.rotation_euler=(Vector((0,0,.21))-obj.location).to_track_quat('-Z','Y').to_euler()
 data.shape='DISK';data.size=size;data.energy=power;data.color=color
light('Nắng tản',(-2.9,-3.5,4.4),557,3.,(1,.86,.69))
light('Ánh trời',(3,-2,3),212,4,(.76,.87,1))
light('Sáng viền',(.4,3.4,4.3),614,2.4,(1,.97,.78))
cam=bpy.data.cameras.new('Toàn cảnh');o=bpy.data.objects.new(cam.name,cam)
stage.objects.link(o);scene.camera=o
target=Vector((0,0,.26));o.location=(.15,-6.5,5.6)
o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
cam.type='ORTHO';cam.ortho_scale=3.83
bpy.context.view_layer.update()
points=[o.matrix_world.inverted() @ ob.matrix_world @ v.co for ob in scene.objects if ob.type=='MESH' and ob!=ground for v in ob.data.vertices]
x0,x1=min(v.x for v in points),max(v.x for v in points);y0,y1=min(v.y for v in points),max(v.y for v in points)
shift=o.rotation_euler.to_matrix() @ Vector(((x1+x0)/2,(y0+y1)/2,0))
o.location+=shift;target+=shift
cam.ortho_scale=max(x1-x0,(y1-y0)/.81)*1.12
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.shading.type='MATERIAL';v.overlay.show_overlays=False;v.region_3d.view_location=target;v.region_3d.view_rotation=o.rotation_euler.to_quaternion()
  v.region_3d.view_distance=4.1;v.region_3d.view_perspective='ORTHO'
bpy.ops.object.select_all(action='DESELECT')
scene.render.filepath='//Da-rung-V2-bon-dang.png'
dest=str(Path('Da-rung-V2-bon-dang.blend').resolve())
bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
bpy.ops.wm.open_mainfile(filepath=dest)
assert len(bpy.data.libraries)==0
assert len(bpy.data.images)==12 and all(img.packed_file for img in bpy.data.images)
assert sum(len(ob.data.polygons) for ob in bpy.context.scene.objects if ob.type=='MESH')==149370+130660+139814+73982+1
assert len(bpy.context.scene.collection.children)==5
bpy.ops.render.render(write_still=True)
