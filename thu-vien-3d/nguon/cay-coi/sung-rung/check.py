import struct, json, numpy as np, io
from PIL import Image
from pathlib import Path
from hashlib import sha256


def read(p):
    buf = p.read_bytes()
    magic, version, length, size = struct.unpack_from("<4sIII", buf)
    assert magic == b"glTF" and version == 2 and length == len(buf)
    g = json.loads(buf[20 : 20 + size])
    offset = size + 28

    def block(i):
        v = g["bufferViews"][i]
        a = offset + v.get("byteOffset", 0)
        return buf[a : a + v["byteLength"]]

    def data(i):
        a = g["accessors"][i]
        result = np.frombuffer(
            block(a["bufferView"]),
            dtype={5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[
                a["componentType"]
            ],
        )
        return result.reshape(a["count"], -1)

    img = block(g["images"][0]["bufferView"])
    Image.open(io.BytesIO(img)).verify()
    counts = {}
    allpts = []
    for m in g["meshes"]:
        prim = m["primitives"][0]
        attr = prim["attributes"]
        pos = data(attr["POSITION"])
        norm = data(attr["NORMAL"])
        idx = data(prim["indices"]).flatten()
        for i in attr.values():
            assert np.isfinite(data(i)).all() and len(data(i)) == len(pos)
        assert (
            idx.max() < len(pos)
            and len(idx) % 3 == 0
            and np.max(np.abs(np.linalg.norm(norm, axis=1) - 1)) < 1e-4
        )
        a, b, c = pos[idx.reshape(-1, 3)].transpose(1, 0, 2)
        assert np.min(np.linalg.norm(np.cross(b - a, c - a), axis=1)) > 1e-11, (
            p,
            m["name"],
        )
        if m["name"] == "Trunk":
            import pymeshlab as ml
            from scipy.sparse import csr_matrix
            from scipy.sparse.csgraph import connected_components

            faces = idx.reshape(-1, 3)
            u = faces.ravel()
            v = faces[:, [1, 2, 0]].ravel()
            adj = csr_matrix((np.ones(len(u)), (u, v)), shape=(len(pos), len(pos)))
            assert connected_components(adj, directed=False)[0] == 1
            assert adj.max() == 1 and (adj != adj.T).nnz == 0
            assert len(pos) - len(idx) // 2 + len(faces) == 2
            ms = ml.MeshSet()
            ms.add_mesh(ml.Mesh(pos, faces))
            ms.compute_selection_by_self_intersections_per_face()
            assert ms.current_mesh().selected_face_number() == 0
            print("One watertight stem, no crossing faces", p.name)
        counts[m["name"]] = len(idx) // 3
        if m["name"] in ("ShowLeaf", "Leaves"):
            assert pos[:, 1].min() > 0
        allpts.append(pos)
    return (
        sum(counts[g["meshes"][z["mesh"]]["name"]] for z in g["nodes"]),
        counts.get("Specimen", 0) + counts.get("ShowLeaf", 0),
        len(buf),
        np.round(np.vstack(allpts).max(0), 2).tolist(),
        sha256(img).hexdigest(),
    )


root = Path(__file__).resolve().parent / "build"
for name, expected in [
    ("non", [28273, 7356, 2881]),
    ("xanh", [182736, 38492, 14034]),
    ("chin", [229547, 56450, 20013]),
]:
    for lod, suffix in enumerate(["", "-lod1", "-lod2"]):
        file = root / ("sung-rung-" + name + suffix + ".glb")
        triangles, detail, size, maximum, digest = read(file)
        assert (detail > 0) == (lod == 0) and triangles == expected[lod], file
        print(
            file.name, triangles, "triangles", size, "bytes", round(maximum[1], 2), "m"
        )
