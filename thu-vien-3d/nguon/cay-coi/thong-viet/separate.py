import bpy,os
names={'Trunk':'Thân thông','Leaves':'Lá kim','Boughs':'Cành chính','Candles':'Chồi non','Grass':'Cỏ dưới gốc','Cones':'Nón thông','Roots':'Rễ nổi','Twigs':'Cành con','Litter':'Lá kim rụng'}
for name,title,y,dist in [('thong-non', 'Thông non', 1.94, 7), ('thong-truong-thanh', 'Thông trưởng thành', 7.65, 25), ('thong-don-gio', 'Thông đón gió', 5.68, 23), ('thong-co-thu', 'Thông cổ thụ', 6.08, 28), ('thong-song-doi', 'Thông song đôi', 6.9, 26)]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 path=os.path.abspath('patch/thu-vien-3d/tep/'+name)
 bpy.ops.import_scene.gltf(filepath=path+'.glb')
 shoots=[o for o in bpy.data.objects if o.name.split('.')[0]=='Candles']
 assert len(shoots)>90 and len({o.data.as_pointer() for o in shoots})==1
 count=len(bpy.context.scene.objects)
 assert count>=6
 for ob in bpy.context.scene.objects:
  assert len(ob.data.color_attributes)>0
  ob.name=title+' · '+names[ob.name.split('.')[0]];ob.data.name=ob.name
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.shading.color_type='VERTEX';v.shading.light='STUDIO';v.overlay.show_overlays=False
   v.region_3d.view_distance=dist;v.region_3d.view_location=(2.55 if name=="thong-don-gio" else 0,0,y);v.region_3d.view_rotation=(.77,.638,0,0)
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
 bpy.ops.wm.open_mainfile(filepath=path+'.blend')
 assert len(bpy.data.objects)==count and all(len(o.data.color_attributes)>0 and len(o.data.polygons)>0 for o in bpy.data.objects)
 assert any(img.packed_file and img.size[0]==768 for img in bpy.data.images)
 assert any(img.packed_file and img.size[0]==64 for img in bpy.data.images)
 print('Verified',name,count,flush=True)
