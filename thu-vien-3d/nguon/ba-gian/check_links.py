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
