import bpy, sys
from pathlib import Path

root = Path(__file__).resolve().parent / "build"
assert len(list(root.glob("ke-rung-*.glb"))) == 9
for f in sorted(root.glob("ke-rung-*.glb")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.import_scene.gltf(filepath=str(f))
    assert len(bpy.context.scene.objects) >= 4
    if "-lod" in f.stem:
        continue
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            v = area.spaces.active
            v.shading.type = "MATERIAL"
            v.overlay.show_overlays = False
            v.region_3d.view_rotation = (0.76, 0.65, 0, 0)
            v.region_3d.view_location = (
                0.14 if "qua" in f.stem else 0,
                0,
                0.52 if "non" in f.stem else 1.23 if "hoa" in f.stem else 1.43,
            )
            v.region_3d.view_distance = (
                2.6 if "non" in f.stem else 4.8 if "hoa" in f.stem else 5.7
            )
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(f.with_suffix(".blend")), compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(f.with_suffix(".blend")))
    assert any(o.name == "Leaves" for o in bpy.context.scene.objects)
    print("OK", f.name)
