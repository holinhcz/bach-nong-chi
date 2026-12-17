import bpy, sys
from pathlib import Path

root = Path(__file__).resolve().parent / "build"
assert len(list(root.glob("sung-rung-*.glb"))) == 9
for f in sorted(root.glob("sung-rung-*.glb")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.import_scene.gltf(filepath=str(f))
    assert {"Trunk", "Roots"} <= set(bpy.context.scene.objects.keys())
    count = sum(o.name.startswith("Leaves") for o in bpy.context.scene.objects)
    assert count > 100
    if "-lod" in f.stem:
        continue
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            v = area.spaces.active
            v.shading.type = "MATERIAL"
            v.overlay.show_overlays = False
            v.region_3d.view_rotation = (0.76, 0.65, 0, 0)
            v.region_3d.view_location = (
                0,
                0,
                2.06 if "non" in f.stem else 6.6 if "xanh" in f.stem else 7.8,
            )
            v.region_3d.view_distance = (
                6 if "non" in f.stem else 22 if "xanh" in f.stem else 30
            )
    for o in bpy.data.objects:
        if o.name.startswith("Cut"):
            o.name = "Mặt cắt minh họa"
            o.hide_render = True
            o.hide_set(True)
    bpy.context.scene["Sung rừng V3 · số chùm"] = (
        0 if "non" in f.stem else 84 if "xanh" in f.stem else 158
    )
    bpy.context.scene["Số quả trên cây"] = (
        0 if "non" in f.stem else 3489 if "xanh" in f.stem else 6921
    )
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(f.with_suffix(".blend")), compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(f.with_suffix(".blend")))
    assert sum(o.name.startswith("Leaves") for o in bpy.context.scene.objects) == count
    print("OK", f.name)
