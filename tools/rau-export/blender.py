import sys
import bpy
from pathlib import Path
src,dst=map(Path,sys.argv[sys.argv.index('--')+1:][:2])
dst.mkdir(exist_ok=True,parents=True)
expected=sorted(src.glob('rau-*.glb'))
assert len(expected)==21,len(expected)
for file in expected:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(file))
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='METERS'
    scene.name=file.stem
    assert all(o.data.color_attributes for o in scene.objects if o.type=='MESH')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.shading.color_type='VERTEX'
                space.region_3d.view_distance=2.5
                space.region_3d.view_location.z=.65
    mesh_faces={o.name:len(o.data.polygons) for o in scene.objects if o.type=='MESH'}
    assert len(mesh_faces)>=2 and all(mesh_faces.values())
    out=dst/(file.stem+'.blend')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(out))
    assert mesh_faces=={o.name:len(o.data.polygons) for o in bpy.context.scene.objects if o.type=='MESH'}
    assert not bpy.data.libraries
