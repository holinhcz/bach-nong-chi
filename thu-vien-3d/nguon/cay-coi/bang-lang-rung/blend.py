import bpy
from pathlib import Path

names = {
    "Petioles": "Cuống lá",
    "Fruit": "Quả nang",
    "Litter": "Lá rụng",
    "Trunk": "Thân",
    "Leaves": "Lá",
    "Roots": "Rễ",
    "Boughs": "Cành khung",
    "Twigs": "Cành nhỏ",
    "Blossoms": "Hoa và nụ",
}
for name, title, y, dist in [
    ("bang-lang-than-thang", "Thân thẳng", 4.5, 14),
    ("bang-lang-than-doi", "Thân đôi", 3.8, 14),
    ("bang-lang-than-nghieng", "Thân nghiêng", 3.9, 14),
]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = str(Path(__file__).resolve().parents[3] / "tep" / name)
    bpy.ops.import_scene.gltf(filepath=path + ".glb")
    count = len(bpy.context.scene.objects)
    assert count == len(names)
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
            v.region_3d.view_location = (1.32 if name.endswith("nghieng") else 0, 0, y)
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
    assert any(
        img.packed_file and tuple(img.size) == (2040, 2040) for img in bpy.data.images
    )
    print("Verified", name, count, flush=True)
