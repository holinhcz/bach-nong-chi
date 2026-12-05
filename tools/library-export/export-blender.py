import bpy
import sys
from pathlib import Path
from mathutils import Vector, Euler
from math import radians
directory = Path(sys.argv[sys.argv.index("--")+1]).resolve()
verify = "--verify" in sys.argv
files = sorted(directory.glob("*.glb"))
if not files:
    raise RuntimeError("No GLB files to convert")
for model in files:
    blend = model.with_suffix(".blend")
    if verify:
        bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False)
        assert any(o.type == "MESH" for o in bpy.context.scene.objects), blend
        assert all(not im.filepath or im.packed_file or im.source in ("GENERATED","VIEWER") for im in bpy.data.images), blend
        print("Verified", blend.name, flush=True)
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(model))
    meshes=[ob for ob in bpy.context.scene.objects if ob.type=="MESH"]
    assert meshes
    points=[ob.matrix_world @ Vector(p) for ob in meshes for p in ob.bound_box]
    low=Vector([min(v[i] for v in points) for i in range(3)])
    high=Vector([max(v[i] for v in points) for i in range(3)])
    assert abs(low.z) < .006
    bpy.context.scene.unit_settings.system='METRIC'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                sp=area.spaces.active
                sp.shading.color_type='MATERIAL'
                sp.region_3d.view_location=(low+high)/2
                sp.region_3d.view_rotation=Euler((radians(63),0,radians(24)), 'XYZ').to_quaternion()
                sp.region_3d.view_distance=max(high-low)*1.72
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    print("Built", blend.name, blend.stat().st_size, flush=True)
