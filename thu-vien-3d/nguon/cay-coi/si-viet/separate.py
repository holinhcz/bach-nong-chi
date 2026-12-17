import bpy, os
from pathlib import Path

names = {
    "Petioles": "Cuống lá",
    "Stone": "Đá rêu",
    "AirRoots": "Rễ buông",
    "Trunk": "Thân",
    "Leaves": "Lá si",
    "Roots": "Rễ",
    "Boughs": "Cành khung",
    "Grass": "Cỏ",
    "Fruit": "Quả si",
    "Twigs": "Cành nhỏ",
    "Litter": "Lá rụng",
    "Blossoms": "Hoa và nụ",
}
for name, title, y, dist in [
    ("si-non", "Si non", 1.52, 6.9),
    ("si-co-thu", "Si cổ thụ", 3.73, 20.6),
    ("si-om-da", "Si ôm đá", 3.34, 14.7),
]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = str(Path(__file__).resolve().parents[3] / "tep" / name)
    bpy.ops.import_scene.gltf(filepath=path + ".glb")
    count = len(bpy.context.scene.objects)
    assert count >= 6
    for ob in bpy.context.scene.objects:
        assert len(ob.data.color_attributes) > 0
        ob.name = title + " · " + names[ob.name]
        ob.data.name = ob.name
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            v = area.spaces.active
            v.shading.type = "MATERIAL"
            v.shading.color_type = "VERTEX"
            v.shading.light = "STUDIO"
            v.overlay.show_overlays = False
            v.region_3d.view_distance = dist
            v.region_3d.view_location = (-0.2 if name == "si-om-da" else 0, 0, y)
            v.region_3d.view_rotation = (0.77, 0.638, 0, 0)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=path + ".blend", compress=True)
    bpy.ops.wm.open_mainfile(filepath=path + ".blend")
    assert len(bpy.data.objects) == count and all(
        len(o.data.color_attributes) > 0 and len(o.data.polygons) > 0
        for o in bpy.data.objects
    )
    assert any(img.packed_file and img.size[0] == 2040 for img in bpy.data.images)
    print("Verified", name, count, flush=True)
