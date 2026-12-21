import bpy,collections
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
refs=collections.defaultdict(list)
for o in objs:refs[o.data].append(o)
print('Objects',len(objs),'meshes',len(refs),'shared',sum(len(x)>1 for x in refs.values()),'placements',sum(len(x) for x in refs.values() if len(x)>1))
for data,users in refs.items():
 if len(users)<2:continue
 old=data.vertices[0].co.copy()
 data.vertices[0].co.x+=.01
 assert all(abs(o.data.vertices[0].co.x-old.x-.01)<.00001 for o in users)
 data.vertices[0].co=old
for name,count in [('Gach_tau_001',432),('Chan_cot_01',8),('Chop_1_L',2),('Chop_1_R',2),('Khung_so_1',2),('Bat_1',14),('Giuong_chieu',2),('Chen_1',5),('Song_hien_001',26)]:
 assert len(refs[bpy.data.objects[name].data])==count,name
print('PASS shared edits')

# Check the clear width between the actual wood faces in Blender metres.
from mathutils import Vector
from mathutils.bvhtree import BVHTree
for name,y in [('Vach_dat_va_khung',4.91),('Vach_bep_sau',7.46)]:
    obj=bpy.data.objects[name]
    mesh=obj.data
    tree=BVHTree.FromPolygons([obj.matrix_world@v.co for v in mesh.vertices],
                              [tuple(f.vertices) for f in mesh.polygons])
    for z in (.27,.6,1.3,1.92):
        for side in (-1,1):
            hit=tree.ray_cast(Vector((2.10,y,z)),Vector((side,0,0)),1)[3]
            assert hit is not None and abs(hit-.6)<.0001,(name,z,side,hit)
assert 1.19 < bpy.data.objects['Giuong_chieu_dong'].dimensions.x < 1.21
print('PASS 1.20 m clear openings and shared east bed')
