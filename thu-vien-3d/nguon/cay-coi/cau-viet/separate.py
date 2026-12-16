import bpy,os
names={'Trunk':'Thân cau','Leaves':'Lá chét','Rachis':'Sống lá','Crown':'Bẹ cau','Grass':'Cỏ dưới gốc','Fruit':'Quả cau','Bunch':'Cuống buồng cau','Roots':'Rễ'}
for name,title,y,dist in [('cau-non', 'Cau non', 1.82, 8.122), ('cau-truong-thanh', 'Cau trưởng thành', 5.19, 16.585), ('cau-sai-qua', 'Cau sai quả', 5.0, 16.089000000000002), ('cau-gia', 'Cau già', 5.28, 17.019000000000002), ('cau-moc-cum', 'Cau mọc cụm', 4.86, 15.686)]:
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
   v=area.spaces.active;v.shading.type='MATERIAL';v.shading.color_type='VERTEX';v.shading.light='STUDIO';v.overlay.show_overlays=False
   v.region_3d.view_distance=dist;v.region_3d.view_location=(.93 if name=='cau-gia' else 0,0,y);v.region_3d.view_rotation=(.77,.638,0,0)
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
 bpy.ops.wm.open_mainfile(filepath=path+'.blend')
 assert len(bpy.data.objects)==count and all(len(o.data.color_attributes)>0 and len(o.data.polygons)>0 for o in bpy.data.objects)
 assert sum(bool(img.packed_file) and img.size[0]==512 for img in bpy.data.images)>=2
 print('Verified',name,count,flush=True)
