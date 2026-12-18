"""Validate file contents and intersect leaf primitives at all three levels with stems using Blender's BVH."""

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
    issues = []
    if e["lod"] == 0:
        for study, expected in [
            ("leafStudy", True),
            (
                "grainStudy",
                path.name.startswith("nha-dam") or path.name.startswith("khom-gia"),
            ),
            ("nodeStudy", e.get("nodeCount")),
            ("rootStudy", True),
            ("floretStudy", e["bloomCount"]),
            ("fruitStudy", e["fruitCount"]),
            ("budStudy", e["budCount"]),
        ]:
            assert bool(expected) == (study in e), (path, study)
            if expected:
                for key, ranges in e[study]["ranges"].items():
                    for first, n in ranges:
                        assert (
                            first >= 0
                            and n > 0
                            and (first + n) <= meshes[key][1].size
                            and n % 3 == first % 3 == 0
                        )

    def tree(p, f):
        return BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True)

    # Count independent leaf primitives and require contact with the support.
    p, f = meshes["Leaves"]
    a, x = meshes["Twigs"]
    left = np.maximum.accumulate(f.max(axis=1))
    right = np.minimum.accumulate(f.min(axis=1)[::-1])[::-1]
    part = np.cumsum(np.r_[True, left[:-1] < right[1:]]) - 1
    hits = tree(p, f).overlap(tree(a, x))
    blades = part % 2 == 0 if "pads" in e else np.ones(len(part), dtype=bool)
    ids = part[blades]
    t = tree(p, f[blades])
    pairs = {(int(ids[i]), int(ids[j])) for i, j in t.overlap(t) if ids[i] < ids[j]}
    print(
        "Blades",
        path.name,
        len(set(ids)),
        len(pairs),
        sorted(pairs)[:8],
        round(p[:, 1].min() * 1000, 2),
        flush=True,
    )
    assert (
        e["revision"] == 2
        and not pairs
        and min(p[:, 1]) >= 0
        and e["leafCount"] == len(set(ids))
    ), (path, pairs)
    if path.name.startswith("khom-gia"):
        body = tree(*meshes["Fruit"])
        assert not t.overlap(body), "Pineapple overlaps leaf"
        if not e["lod"]:
            cuts = e["fruitStudy"]["ranges"]

            def selected(tag):
                v, f = meshes[tag]
                return tree(
                    v, np.concatenate([f[i // 3 : (i + n) // 3] for i, n in cuts[tag]])
                )

            stem = selected("Twigs")
            assert selected("Fruit").overlap(stem) and selected("Leaves").overlap(stem)
            axis = np.array(e["fruitAxis"])
            length = np.ptp(meshes["Fruit"][0] @ axis)
            assert 0.23 < length < 0.26
            print("Crown attached, fruit length", round(length * 100, 1))
    count = int(part[-1] + 1)
    issues = sorted(set(range(count)) - {part[i] for i, j in hits})
    if issues:
        print("Gap", path.name, len(issues), issues[:10], flush=True)
    return sum(len(v[1]) for v in meshes.values()), e, len(set(ids)), len(issues)


bad = 0
for key in "khom la-dua nha-dam".split():
    for age in ["non", "no", "gia"]:
        name = key + "-" + age
        levels = [check(base / (name + s + ".glb")) for s in ("", "-lod1", "-lod2")]
        counts = [v[0] for v in levels]
        assert counts[0] > counts[1] > counts[2]
        e = levels[0][1]
        for i, (_, u, _, gaps) in enumerate(levels):
            assert u["lod"] == i and all(
                u[v] == e[v] for v in ("bloomCount", "fruitCount", "budCount")
            )
            bad += gaps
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
assert bad == 0, bad
