import bpy,os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath("Ben-dua-V9.glb"))
assert sum(o.type=='EMPTY' and 'dua-' in o.name for o in bpy.data.objects)==7
assert len(bpy.data.images)>=15
print('Grove OK',len(bpy.data.objects))
