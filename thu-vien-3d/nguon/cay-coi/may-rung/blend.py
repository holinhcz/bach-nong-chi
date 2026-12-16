"""Build, pack and reopen the three editable scenes in Blender 4.3+."""
from pathlib import Path
import sys
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import read

names={'Cane':'Thân mây','Sheaths':'Bẹ và xơ gốc','Rachis':'Cuống và trục lá','Spines':'Gai và móc bám',
       'Leaves':'Lá chét','Spear':'Đọt non','Whips':'Roi bám','Litter':'Lá khô'}
for stem,title,centre,dist in [('bui-non','Bụi non',(0,0,.63),3.8),('bui-xoe','Bụi xòe',(0,0,1.),5.7),('vuon-moc','Vươn móc',(.29,0,1.6),6.5)]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 path=Path(__file__).resolve().parents[3]/'tep'/('may-rung-'+stem+'.glb')
 parts,meta=read(path)
 bpy.ops.import_scene.gltf(filepath=str(path))
 for ob in bpy.context.scene.objects:
  ob.name=title+' · '+names[ob.name]
  ob.data.name=ob.name
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active
   v.shading.type='MATERIAL'
   v.overlay.show_overlays=False
   v.region_3d.view_distance=dist
   v.region_3d.view_location=centre
   v.region_3d.view_rotation=(.79,.573,-.114,-.157)
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.file.pack_all()
 dest=str(path.with_suffix('.blend'))
 bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
 bpy.ops.wm.open_mainfile(filepath=dest)
 assert len(bpy.data.objects)==len(parts)
 assert any(img.packed_file and tuple(img.size)==(512,1024) for img in bpy.data.images)
 for key,(p,f) in parts.items():
  obj=bpy.data.objects[title+' · '+names[key]]
  assert obj.data.color_attributes
  vtx=np.empty((len(obj.data.vertices),3),dtype='f4')
  obj.data.vertices.foreach_get('co',vtx.ravel())
  idx=np.empty(len(obj.data.loops),dtype='i4')
  obj.data.loops.foreach_get('vertex_index',idx)
  assert np.allclose(p[f.ravel()],vtx[idx][:,[0,2,1]]*[1,1,-1],atol=1e-6),key
 print('Verified',stem,len(parts),flush=True)
