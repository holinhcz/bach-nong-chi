import bpy, sys
from pathlib import Path

root = Path(__file__).resolve().parent / "build"
assert len(list(root.glob("*.glb"))) == 18
for f in sorted(root.glob("*.glb")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.import_scene.gltf(filepath=str(f))
    assert {"Trunk", "Roots", "Foliage0"} <= set(bpy.context.scene.objects.keys())
    if "-lod" in f.stem:
        continue
    height = (
        (3.4 if "bua" in f.name else 4.3 if "chay" in f.name else 6.1)
        if "non" in f.name
        else 13 if "chay-rung-hoa" in f.name else 10.2
    )
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            v = area.spaces.active
            v.shading.type = "MATERIAL"
            v.overlay.show_overlays = False
            v.region_3d.view_rotation = (0.76, 0.65, 0, 0)
            v.region_3d.view_location = (0, 0, height * 0.5)
            v.region_3d.view_distance = height * 1.67
    for o in bpy.data.objects:
        if o.name.startswith(("Cut", "CrownAxis")):
            o.name = (
                "Mặt cắt minh họa"
                if o.name.startswith("Cut")
                else "Trục xem riêng cành lá"
            )
            o.hide_render = True
            o.hide_set(True)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(f.with_suffix(".blend")), compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(f.with_suffix(".blend")))
    assert any(o.name == "Foliage0" for o in bpy.context.scene.objects)
    wood = bpy.data.objects["Trunk"].data
    assert len(wood.vertices) - len(wood.edges) + len(wood.polygons) == 2
    assert not wood.validate()
    print("OK", f.name)
