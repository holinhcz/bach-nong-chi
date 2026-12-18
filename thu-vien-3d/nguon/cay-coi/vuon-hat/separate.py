import bpy,os
names={'Scars':'Mắt cành và sẹo lá','Nuts':'Hạt điều và vỏ ngoài','Twigs':'Cành quả','Blossoms':'Hoa và nụ','Petioles':'Cuống lá','Trunk':'Thân và cành','Leaves':'Lá','Roots':'Rễ','Grass':'Cỏ','Fruit':'Quả','Peduncle':'Cuống','Calyx':('Đế cuống','Cuống và đầu quả','Sẹo hoa'),'Litter':'Lá rụng'}
import json,sys
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for i,(name,title,desc) in enumerate(json.load(open(os.path.join(os.path.dirname(__file__),'variants.json')))):
 if args and str(i) not in args:continue
 if not os.path.exists('patch/thu-vien-3d/tep/'+name+'.glb'):continue
 bpy.ops.wm.read_factory_settings(use_empty=True)
 path=os.path.abspath('patch/thu-vien-3d/tep/'+name)
 bpy.ops.import_scene.gltf(filepath=path+'.glb')
 count=len(bpy.context.scene.objects)
 assert count>=(4 if name.endswith('-con') else 7)
 for ob in bpy.context.scene.objects:
  assert len(ob.data.color_attributes)>0
  ob.name=title+' · '+(names[ob.name][i%3] if ob.name=='Calyx' else names[ob.name]);ob.data.name=ob.name
 pts=[o.matrix_world@Vector(corner) for o in bpy.data.objects for corner in o.bound_box]
 lo=Vector([min(p[d] for p in pts) for d in range(3)])
 hi=Vector([max(p[d] for p in pts) for d in range(3)])
 dist=max(hi-lo)*1.78
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.shading.type='MATERIAL';v.shading.color_type='VERTEX';v.shading.light='STUDIO';v.overlay.show_overlays=False
   v.region_3d.view_distance=dist;v.region_3d.view_location=(hi+lo)*.5;v.region_3d.view_rotation=(.77,.638,0,0)
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
 bpy.ops.wm.open_mainfile(filepath=path+'.blend')
 assert len(bpy.data.objects)==count and all(len(o.data.color_attributes)>0 and len(o.data.polygons)>0 for o in bpy.data.objects)
 assert any(img.packed_file and img.size[0]==1024 for img in bpy.data.images)
 print('Verified',name,count,flush=True)
