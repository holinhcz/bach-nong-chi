"""Import the native scale GLBs into editable, packed Blender files."""

from pathlib import Path
import sys, json, struct
import bpy
from mathutils import Vector

folder = Path(__file__).resolve().parents[2] / "thu-vien-3d/tep"
labels = {
    "Trunk": "Thân, rễ và cành gỗ",
    "Roots": "Rễ và rễ con",
    "Twigs": "Cuống hoa, cuống lá và bẹ",
    "Leaves": "Lá",
    "Veins": "Gân lá",
    "Fruit": "Quả và hạt",
    "Blossoms": "Bông, hoa và nụ",
}
for key in sys.argv[sys.argv.index("--") + 1 :]:
    for state in ["no", "non", "gia"]:
        name = key + "-" + state
        path = folder / (name + ".glb")
        with path.open("rb") as f:
            f.seek(12)
            size, _ = struct.unpack("<II", f.read(8))
            g = json.loads(f.read(size))
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(path))
        H = g["extras"]["height"]
        span = g["extras"]["span"]
        for ob in bpy.context.scene.objects:
            ob.name = labels[ob.name]
            ob.data.name = ob.name
        for area in bpy.context.screen.areas:
            if area.type == "VIEW_3D":
                v = area.spaces.active
                v.shading.type = "MATERIAL"
                v.overlay.show_overlays = False
                v.region_3d.view_distance = span * 1.54
                v.region_3d.view_location = (0, 0, (H - g["extras"]["depth"]) * 0.5)
                v.region_3d.view_rotation = (0.77, 0.638, 0, 0)
                v.clip_start = 0.0005
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.file.pack_all()
        dest = str(path.with_suffix(".blend"))
        bpy.ops.wm.save_as_mainfile(filepath=dest, compress=True)
        bpy.ops.wm.open_mainfile(filepath=dest)
        objects = bpy.context.scene.objects
        assert len(objects) == len(g["meshes"])
        assert all(
            len(o.data.color_attributes) > 0 and o.data.uv_layers and o.data.polygons
            for o in objects
        )
        assert any(img.packed_file and img.size[0] == 1024 for img in bpy.data.images)
        triangles = sum(len(o.data.polygons) for o in objects)
        assert triangles == sum(
            g["accessors"][a["primitives"][0]["indices"]]["count"] // 3
            for a in g["meshes"]
        )
        print("Verified", name, triangles, flush=True)
