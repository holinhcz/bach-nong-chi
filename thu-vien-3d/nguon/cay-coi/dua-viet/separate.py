import bpy,os
names={'Trunk':'Thân dừa','Leaves':'Lá chét','Rachis':'Sống lá','Crown':'Bẹ dừa','Grass':'Cỏ dưới gốc','Fruit':'Quả dừa','Bunch':'Cuống buồng dừa','Roots':'Rễ'}
for name,title,y,dist in [('dua-non', 'Dừa non', 1.55, 9.8), ('dua-truong-thanh', 'Dừa trưởng thành', 5.19, 16.585), ('dua-sai-qua', 'Dừa sai quả', 5.0, 16.089000000000002), ('dua-gia', 'Dừa già', 5.44, 20.8000000000002), ('dua-moc-cum', 'Dừa mọc cụm', 4.96, 23.02)]:
 if os.environ.get('ONLY_TREE') not in (None,name):continue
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
   v.region_3d.view_distance=dist;v.region_3d.view_location=({'dua-gia':-4.75,'dua-truong-thanh':1.2}.get(name,0),0,y);v.region_3d.view_rotation=(.77,.638,0,0)
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
 bpy.ops.wm.open_mainfile(filepath=path+'.blend')
 assert len(bpy.data.objects)==count and all(len(o.data.color_attributes)>0 and len(o.data.polygons)>0 for o in bpy.data.objects)
 assert sorted(img.size[0] for img in bpy.data.images if img.packed_file)==[512,768,768]
 print('Verified',name,count,flush=True)
