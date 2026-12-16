import bpy,os
names={'Culms':'Thân và mắt đốt','Leaves':'Lá tre','Thorns':'Gai','Branches':'Cành','Grass':'Thảm thực vật','Shoots':'Măng non','Sheaths':'Bẹ tre','Rocks':'Đá bờ sông','Roots':'Rễ'}
for name,title,y,dist in [('tre-lang','Tre làng',6.08,18),('tre-gai','Tre gai',4.89,16),('tre-rung','Tre rừng',7.7,22),('tre-ven-song','Tre ven sông',4.6,17),('tre-gia-kho','Tre già khô',4.62,15)]:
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
   v.region_3d.view_distance=dist;v.region_3d.view_location=(-3 if name=='tre-ven-song' else 0,0,y);v.region_3d.view_rotation=(.77,.638,0,0)
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
 bpy.ops.wm.open_mainfile(filepath=path+'.blend')
 assert len(bpy.data.objects)==count and all(len(o.data.color_attributes)>0 and len(o.data.polygons)>0 for o in bpy.data.objects)
 assert sum(bool(img.packed_file) for img in bpy.data.images)>=3
 print('Verified',name,count,flush=True)
