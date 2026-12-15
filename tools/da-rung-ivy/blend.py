"""Run inside Blender with source blend, isolated ivy GLB, output blend."""
import bpy,sys
a,b,c=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=a)
before={o.name for o in bpy.data.objects}
candidates=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons)==228*6 and any(m and m.name.split('.')[0]=='Ivy' for m in o.data.materials)]
assert len(candidates)==1,[(o.name,len(o.data.polygons),[m.name for m in o.data.materials if m]) for o in bpy.data.objects if o.type=='MESH']
old=candidates[0]
name=old.name
bpy.ops.import_scene.gltf(filepath=b)
new=[o for o in bpy.data.objects if o.name not in before and o.type=='MESH']
assert len(new)==1 and len(new[0].data.polygons)==228*128,[(o.name,len(o.data.polygons)) for o in new]
fresh=new[0]
mesh=fresh.data
mesh.transform(old.matrix_world.inverted()@fresh.matrix_world)
old.data=mesh
bpy.data.objects.remove(fresh,do_unlink=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=c,compress=True)
bpy.ops.wm.open_mainfile(filepath=c)
assert {o.name for o in bpy.data.objects}==before
assert len(bpy.data.objects[name].data.polygons)==228*128
print('Blender reopened. Ivy only replaced.')
