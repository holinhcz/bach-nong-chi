from finish import *
import json

for label in names:
    for level in ("", "-lod1"):
        name = label + level + ".glb"
        data = read(root / "build" / name)
        original = read(root / "base" / name)
        x, f = tri(data, "Trunk")
        test(x, f)
        assert not quality(x, f).any()
        g = data[0]
        m = {a["name"]: a for a in g["meshes"]}
        assert not set(m) & {"Bridge", "Boughs", "Twigs"}
        assert len(m["Trunk"]["extras"]["forks"]) == 6
        for *center, i, count in m["Trunk"]["extras"]["forks"]:
            assert i % 3 == 0 and (i + count) <= f.size
            faces = f[i // 3 : (i + count) // 3]
            assert norm(x[faces] - np.array(center[:3])).min() < 0.013
        for k in m:
            if k.startswith(("Foliage", "Crown", "Trunk")):
                continue
            assert all(
                np.array_equal(a, b) for a, b in zip(tri(data, k), tri(original, k))
            )
        for mesh in m.values():
            p = mesh["primitives"][0]
            assert data[2](p["indices"]).max() < len(
                data[2](p["attributes"]["POSITION"])
            )
        print(name, len(x), len(f), m["Trunk"]["extras"]["junctions"], "OK", flush=True)
