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
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    p0, f0 = meshes["Trunk"]
    graph = coo_matrix(
        (np.ones(f0.size, dtype="B"), (f0.ravel(), f0[:, [1, 2, 0]].ravel())),
        shape=(len(p0), len(p0)),
    ).tocsr()
    count = connected_components(graph, directed=False, return_labels=False)
    sk = e["skeleton"]
    assert count == 1 and sk["maxRatio"] < 1 and sk["maxAngle"] < 90
    assert sk["primarySites"] == sk["counts"][0] and sk["measured"] == sum(sk["counts"])
    print(
        "Wood",
        path.name,
        count,
        *sk["counts"],
        sk["maxRatio"],
        sk["maxAngle"],
        flush=True
    )
    if e["lod"] == 0:
        for name, exists in [
            ("floretStudy", e["bloomCount"]),
            ("fruitStudy", e["fruitCount"]),
            ("leafStudy", True),
            ("budStudy", True),
            ("jointStudy", True),
            ("rootStudy", True),
            ("sprayStudy", e["bloomCount"]),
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

        # The writer appends one primitive at a time without sharing vertices.
        # A split is valid only where earlier faces and later faces are disjoint.
        def groups(faces):
            left = np.maximum.accumulate(faces.max(axis=1))
            right = np.minimum.accumulate(faces.min(axis=1)[::-1])[::-1]
            return np.cumsum(np.r_[True, left[:-1] < right[1:]]) - 1

        leaves = groups(f)
        leafcount = int(leaves[-1] + 1)
        missing = sorted(set(range(leafcount)) - {leaves[i] for i, j in hit})
        pieces = groups(np.vstack([x, y + len(a)]))
        origin = pieces[len(x)]
        joins = [set() for _ in range(pieces[-1] + 1)]
        for i, j in wood.overlap(wood):
            u, v = pieces[i], pieces[j]
            if u != v:
                joins[u].add(v)
                joins[v].add(u)
        seen = set(range(origin, len(joins)))
        pending = list(seen)
        while pending:
            for nxt in joins[pending.pop()] - seen:
                seen.add(nxt)
                pending.append(nxt)
        gaps = sorted(set(range(origin)) - seen)
        if gaps:
            # A petiole may be fully enclosed in the trunk, without a surface crossing.
            from mathutils import Vector

            bark = tree(b, y)

            def interior(i):
                vertex = x[np.nonzero(pieces[: len(x)] == i)[0][0], 0]
                q = Vector(a[vertex])
                loc, normal, tri, dist = bark.find_nearest(q)
                print(
                    "Embedded?",
                    path.name,
                    i,
                    round((q - loc).dot(normal), 6),
                    flush=True,
                )
                return (q - loc).dot(normal) < 0

            gaps = [i for i in gaps if not interior(i)]
        if gaps:
            print("Separate twigs", path.name, len(gaps), gaps[:6], flush=True)
        print(
            "Contact",
            path.name,
            int(origin),
            len(gaps),
            leafcount,
            len(missing),
            flush=True,
        )
        assert not gaps, (path.name, gaps)
        if missing:
            print(path.name, "No stem contact", len(missing), missing[:6], flush=True)
    return sum(len(x[1]) for x in meshes.values()), e, leafcount, len(missing)


bad = 0
for key in "su-dai loc-vung muong-hoang-yen ken-hong".split():
    for stage in ["non", "no", "gia"]:
        name = key + "-" + stage
        levels = [check(base / (name + s + ".glb")) for s in ("", "-lod1", "-lod2")]
        counts = [l[0] for l in levels]
        assert counts[0] > counts[1] > counts[2]
        e = levels[0][1]
        for i, (_, j, _, _) in enumerate(levels):
            assert i == j["lod"] and all(
                e[k] == j[k] for k in ("bloomCount", "fruitCount", "budCount")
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
