import bpy,pathlib,json,sys
p,c=sys.argv[sys.argv.index('--')+1:]
for id,*_ in json.loads(pathlib.Path(c).read_text()):
 bpy.ops.wm.open_mainfile(filepath=str(pathlib.Path(p)/(id+'.blend')))
 assert any(o.type=='MESH' and o.data.color_attributes for o in bpy.context.scene.objects),id
 print('Verified',id)
