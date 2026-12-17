"""Build, pack and reopen the three editable scenes in Blender 4.3+."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import read

names={'Timber':'Khối gỗ','Moss':'Rêu','Spores':'Túi bào tử','Flakes':'Vỏ bong','Conks':'Nấm gỗ','Leaves':'Lá khô','Debris':'Mùn gỗ','Fibres':'Xơ gãy'}
for path in sorted((Path(__file__).resolve().parents[3]/'tep').glob('go-muc-*.glb')):
 if '-lod' in path.stem:continue
 bpy.ops.wm.read_factory_settings(use_empty=True)
 parts,meta=read(path)
 stem=path.stem
 title=meta['title']
 centre=(0,0,max(p[:,1].max() for p,f in parts.values())/2)
 dist=2.16
 bpy.ops.import_scene.gltf(filepath=str(path))
 for ob in bpy.context.scene.objects:
  ob.name=title+' · '+names[ob.name]
  ob.data.name=ob.name
  if ob.name.split(' · ')[-1] in ('Khối gỗ','Vỏ bong','Xơ gãy'):
   for mat in ob.data.materials:
    nt=mat.node_tree;nodes=nt.nodes
    bs=next(q for q in nodes if q.type=='BSDF_PRINCIPLED')
    def add(kind,x,y):
     n=nodes.new('ShaderNode'+kind);n.location=(x,y);return n
    coords=add('TexCoord',-1600,-490)
    scale=add('VectorMath',-1360,-480);scale.operation='MULTIPLY'
    end=ob.name.endswith('Xơ gãy')
    scale.inputs[1].default_value=(171,171,171) if end else ((174,174,47) if stem.endswith('goc-muc') else (47,174,174))
    nt.links.new(coords.outputs['Object'],scale.inputs[0])
    grain=add('TexNoise',-1100,-490)
    nt.links.new(scale.outputs[0],grain.inputs['Vector'])
    for param,val in [('Scale',1.),('Detail',3.),('Roughness',.61),('Distortion',.48)]:grain.inputs[param].default_value=val
    bump=add('Bump',-518,-550);bump.inputs['Strength'].default_value=.64;bump.inputs['Distance'].default_value=.0045
    nt.links.new(grain.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    ramp=add('ValToRGB',-856,-218)
    lo,hi=ramp.color_ramp.elements
    lo.position=.22;lo.color=(.28,.22,.18,1)
    hi.position=.76;hi.color=(1.31,1.27,1.21,1)
    nt.links.new(grain.outputs['Fac'],ramp.inputs[0])
    mul=add('MixRGB',-495,-180);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.94
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,mul.inputs[1])
    nt.links.new(ramp.outputs[0],mul.inputs[2]);nt.links.new(mul.outputs[0],bs.inputs['Base Color'])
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
 assert all(ob.data.materials for ob in bpy.data.objects)
 for key,(p,f) in parts.items():
  obj=bpy.data.objects[title+' · '+names[key]]
  assert obj.data.color_attributes
  vtx=np.empty((len(obj.data.vertices),3),dtype='f4')
  obj.data.vertices.foreach_get('co',vtx.ravel())
  idx=np.empty(len(obj.data.loops),dtype='i4')
  obj.data.loops.foreach_get('vertex_index',idx)
  assert np.allclose(p[f.ravel()],vtx[idx][:,[0,2,1]]*[1,1,-1],atol=1e-6),key
 print('Verified',stem,len(parts),flush=True)
