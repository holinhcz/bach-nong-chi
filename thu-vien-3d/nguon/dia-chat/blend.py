"""Build, pack and reopen the editable scenes in Blender 4.3+."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import read

from catalog import slug
root=Path(__file__).resolve().parents[2]/'tep'
numbers=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def local_name(key):
 if key=='Rock':return 'Khối đá'
 i=int(key[6:])
 if n//3==45:return ['Bệ đá','Tảng cân bằng'][i-1]
 if n//3==47:return ['Vách A','Vách B'][i-1]
 if n//3==7 and i==1:return 'Chân vách'
 return 'Viên %02d'%i

for n in list(map(int,numbers)) or range(144):
 path=root/(slug(*divmod(n,3))+'.glb')
 bpy.ops.wm.read_factory_settings(use_empty=True)
 parts,meta=read(path)
 stem=path.stem
 title=meta['title']
 centre=(0,0,max(p[:,1].max() for p,f in parts.values())/2)
 dist=max(meta['dimensions'])*1.63
 bpy.ops.import_scene.gltf(filepath=str(path))
 for ob in bpy.context.scene.objects:
  if ob.name.startswith('Pebble'):
   from mathutils import Vector,Matrix
   P=parts[ob.name][0]
   offset=Vector([(P[:,0].max()+P[:,0].min())*.5,-(P[:,2].max()+P[:,2].min())*.5,P[:,1].min()])
   ob.data.transform(Matrix.Translation(-offset))
   ob.location=offset
  ob.name=local_name(ob.name)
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
 assert len(bpy.data.images)==3 and all(i.packed_file for i in bpy.data.images)
 rock=next(iter(bpy.context.scene.objects))
 assert rock.data.uv_layers.active
 assert any(n.type=='NORMAL_MAP' for n in rock.data.materials[0].node_tree.nodes)
 assert len(bpy.data.objects)==len(parts)
 assert all(ob.data.materials for ob in bpy.data.objects)
 for key,(p,f) in parts.items():
  obj=bpy.data.objects[local_name(key)]
  assert obj.data.color_attributes
  vtx=np.empty((len(obj.data.vertices),3),dtype='f4')
  obj.data.vertices.foreach_get('co',vtx.ravel())
  idx=np.empty(len(obj.data.loops),dtype='i4')
  obj.data.loops.foreach_get('vertex_index',idx)
  vtx+=np.array(obj.location)
  assert np.allclose(p[f.ravel()],vtx[idx][:,[0,2,1]]*[1,1,-1],atol=1e-6),key
 print('Verified',stem,len(parts),flush=True)
