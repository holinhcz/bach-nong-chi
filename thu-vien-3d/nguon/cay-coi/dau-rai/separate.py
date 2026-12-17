import bpy, os
from pathlib import Path

names = {
    "Deadwood": "Cành khô",
    "Ivy": "Dây leo",
    "Petioles": "Cuống lá",
    "Stone": "Đá rêu",
    "AirRoots": "Rễ buông",
    "Trunk": "Thân",
    "Leaves": "Lá dầu rái",
    "Roots": "Rễ",
    "Boughs": "Cành khung",
    "Grass": "Cỏ",
    "Fruit": "Quả hai cánh",
    "Twigs": "Cành nhỏ",
    "Litter": "Lá rụng",
    "Blossoms": "Hoa và nụ",
}
for name, title, y, dist in [
    ("dau-non", "Dầu non", 2.54, 7.7),
    ("dau-truong-thanh", "Dầu trưởng thành", 9.2, 26),
    ("dau-co-thu", "Dầu cổ thụ", 10.5, 32),
    ("dau-moc-lech", "Dầu mọc lệch", 8, 25),
    ("dau-rung-gia", "Dầu rừng già", 11, 33),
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
            v.region_3d.view_location = (-3.45 if name == "dau-moc-lech" else 0, 0, y)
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
