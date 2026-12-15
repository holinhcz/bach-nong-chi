import bpy,os
names={'Trunk':'Thân gạo','Leaves':'Lá kép','Boughs':'Cành chính','Prickles':'Gai thân','Grass':'Cỏ dưới gốc','Flowers':'Hoa và nụ','Roots':'Rễ nổi','Twigs':'Cành con và cuống','Litter':'Hoa rụng'}
for name,title,y,dist in [('gao-non', 'Gạo non', 2.63, 9), ('gao-truong-thanh', 'Gạo trưởng thành', 7.3, 24), ('gao-thang-ba', 'Gạo tháng ba', 7, 24), ('gao-co-thu', 'Gạo cổ thụ', 7.86, 28), ('gao-linh-thieng', 'Gạo linh thiêng', 7.1, 25)]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 path=os.path.abspath('patch/thu-vien-3d/tep/'+name)
 bpy.ops.import_scene.gltf(filepath=path+'.glb')
 count=len(bpy.context.scene.objects)
 assert count>=6
 for ob in bpy.context.scene.objects:
  assert len(ob.data.color_attributes)>0
  ob.name=title+' · '+names[ob.name];ob.data.name=ob.name
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.shading.color_type='VERTEX';v.shading.light='STUDIO';v.overlay.show_overlays=False
   v.region_3d.view_distance=dist;v.region_3d.view_location=(0,0,y);v.region_3d.view_rotation=(.77,.638,0,0)
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
 bpy.ops.wm.open_mainfile(filepath=path+'.blend')
 assert len(bpy.data.objects)==count and all(len(o.data.color_attributes)>0 and len(o.data.polygons)>0 for o in bpy.data.objects)
 assert any(img.packed_file and img.size[0]==512 for img in bpy.data.images)
 print('Verified',name,count,flush=True)
