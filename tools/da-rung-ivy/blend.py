"""Run inside Blender with source blend, isolated ivy GLB, output blend."""
import bpy,sys
a,b,c=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=a)
old=bpy.data.objects.get('Ivy')
assert old and old.type=='MESH'
collections=list(old.users_collection)
before={o.name for o in bpy.data.objects}
bpy.ops.import_scene.gltf(filepath=b)
new=[o for o in bpy.data.objects if o.name not in before and o.type=='MESH']
assert len(new)==1 and len(new[0].data.vertices)==228*82
fresh=new[0]
bpy.data.objects.remove(old,do_unlink=True)
for col in list(fresh.users_collection):
 if col not in collections: col.objects.unlink(fresh)
for col in collections:
 if fresh.name not in col.objects:col.objects.link(fresh)
fresh.name='Ivy'
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=c,compress=True)
bpy.ops.wm.open_mainfile(filepath=c)
assert {o.name for o in bpy.data.objects}==before and len(bpy.data.objects['Ivy'].data.vertices)==228*82
print('Blender reopened. Ivy only replaced.')
