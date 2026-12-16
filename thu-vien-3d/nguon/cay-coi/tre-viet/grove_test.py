import bpy,os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath("Rang-tre-V5.glb"))
assert sum(o.type=='EMPTY' and 'tre-' in o.name for o in bpy.data.objects)==19
assert len(bpy.data.images)>=10
print('Grove OK',len(bpy.data.objects))
