import bpy,os
for name,title in [('da-lang','Đa làng'),('da-ben','Đa bến nước'),('da-rung','Đa rừng')]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 path=os.path.abspath('patch/thu-vien-3d/tep/'+name)
 bpy.ops.import_scene.gltf(filepath=path+'.glb')
 assert len(bpy.data.objects)>=6
 for ob in bpy.context.scene.objects:
  assert len(ob.data.color_attributes)>0
  ob.name=title+' · '+dict(Ivy='Lá dây leo',Silk='Lụa',Bank='Đá bờ nước',Air='Rễ buông',Herbs='Cỏ',Leaves='Tán',Twigs='Nhánh',Wood='Thân')[ob.name]
  ob.data.name=ob.name
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.shading.color_type='VERTEX';v.shading.light='STUDIO';v.overlay.show_overlays=False
   v.region_3d.view_distance=24;v.region_3d.view_location=(-4 if name=='da-ben' else 0,0,6);v.region_3d.view_rotation=(.77,.638,0,0)
 for img in bpy.data.images:
  if img.type=='IMAGE' and img.has_data and not img.packed_file:img.pack()
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
 bpy.ops.wm.open_mainfile(filepath=path+'.blend')
 assert len(bpy.data.objects)>=6 and all(len(o.data.color_attributes)>0 for o in bpy.data.objects)
 assert any(img.packed_file and img.size[0]==512 for img in bpy.data.images)
 print('Verified',name,flush=True)
