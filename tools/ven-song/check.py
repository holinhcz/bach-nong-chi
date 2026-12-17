"""Validate file contents and intersect each detailed leaf with stems using Blender's BVH."""

import json, struct
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np

base = Path(__file__).resolve().parents[2] / "thu-vien-3d/tep"


def check(path):
    b = path.read_bytes()
    assert b[:4] == b"glTF" and struct.unpack_from("<I", b, 8)[0] == len(b)
    n = struct.unpack_from("<I", b, 12)[0]
    g = json.loads(b[20 : 20 + n])

    def get(k):
        a = g["accessors"][k]
        v = g["bufferViews"][a["bufferView"]]
        dt = {5121: "u1", 5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
        return np.frombuffer(
            b,
            dt,
            count=v["byteLength"] // np.dtype(dt).itemsize,
            offset=28 + n + v["byteOffset"],
        ).reshape(a["count"], -1)

    meshes = {}
    for m in g["meshes"]:
        prim = m["primitives"][0]
        p, norm, c, uv = [
            get(prim["attributes"][k])
            for k in ("POSITION", "NORMAL", "COLOR_0", "TEXCOORD_0")
        ]
        f = get(prim["indices"]).astype(int).reshape(-1, 3)
        assert np.isfinite(p).all() and np.allclose(
            np.linalg.norm(norm, axis=1), 1, atol=0.0001
        )
        assert np.isfinite(uv).all() and uv.min() >= 0 and uv.max() <= 1
        assert (
            len(p) == len(norm) == len(uv) == len(c)
            and f.max() < len(p)
            and f.min() >= 0
        )
        meshes[m["name"]] = (p, f)
    e = g["extras"]
    leafcount = 0
    missing = []
    if e["lod"] == 0:
        for name, exists in [
            ("floretStudy", e["bloomCount"]),
            ("fruitStudy", e["fruitCount"]),
            ("rootStudy", path.name.startswith(("rau-", "luc-binh"))),
            ("leafStudy", True),
        ]:
            assert bool(exists) == (name in e)
            if not exists:
                continue
            for key, ranges in e[name]["ranges"].items():
                for start, count in ranges:
                    assert (
                        start >= 0
                        and count > 0
                        and start + count <= meshes[key][1].size
                        and start % 3 == count % 3 == 0
                    )
        p, f = meshes["Leaves"]
        a, x = meshes["Twigs"]
        b, y = meshes["Trunk"]

        def tree(p, f):
            return BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True)

        wood = tree(np.vstack([a, b]), np.vstack([x, y + len(a)]))
        hit = tree(p, f).overlap(wood)
        step = (
            24
            if path.name.startswith("dien-dien")
            else 736 if path.name.startswith(("rau-", "luc-binh")) else 136
        )
        assert len(f) % step == 0
        leafcount = len(f) // step
        missing = sorted(set(range(leafcount)) - {i // step for i, j in hit})
        if missing:
            print(path.name, "No stem contact", len(missing), missing[:6], flush=True)
    return sum(len(x[1]) for x in meshes.values()), e, leafcount, len(missing)


bad = 0
for key in [
    "lau-bai",
    "say-song",
    "co-nen",
    "rau-mac",
    "rau-muong-nuoc",
    "luc-binh",
    "dien-dien",
]:
    for stage in ["non", "no", "gia"]:
        name = key + "-" + stage
        levels = [check(base / (name + s + ".glb")) for s in ("", "-lod1", "-lod2")]
        counts = [l[0] for l in levels]
        assert counts[0] > counts[1] > counts[2]
        e = levels[0][1]
        for i, (_, j, _, _) in enumerate(levels):
            assert i == j["lod"] and all(
                e[k] == j[k] for k in ("bloomCount", "fruitCount")
            )
        bad += levels[0][3]
        print(
            "GLB",
            name,
            round(e["height"], 3),
            e["bloomCount"],
            e["fruitCount"],
            levels[0][2],
            *counts,
            flush=True
        )
assert not bad, bad
