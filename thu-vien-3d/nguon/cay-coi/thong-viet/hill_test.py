import bpy,os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath("Doi-thong-V3.2.glb"))
assert sum(o.type=='EMPTY' and 'thong-' in o.name for o in bpy.data.objects)==7
assert len(bpy.data.images)>=10
print('Grove OK',len(bpy.data.objects))
# The imported stone triangles must face out, in the same direction as the exported normals.
stone=bpy.data.objects['Stone'].data
assert all(face.normal.dot(stone.corner_normals[face.loop_start].vector)>.99 for face in stone.polygons)
print('Stone normals OK',len(stone.polygons))

assert sum(o.name.startswith('Candles') for o in bpy.data.objects)>760
