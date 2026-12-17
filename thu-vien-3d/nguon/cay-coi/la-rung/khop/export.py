from graft import *
import pickle
from copy import deepcopy


def selectKnots(sites):
    p, d, a = sites.transpose(1, 0, 2)
    normals = unit(np.cross(a, d))
    score = 1 - np.abs((a * d).sum(1)) - 0.22 * abs(normals[:, 1])
    good = score > 0.6
    # Prefer visible, widely separated forks away from the centre of the tree.
    selected = []
    for k in range(6):
        v = unit(np.array([sin(k * 2.4), 0.23, cos(k * 2.4)]))
        s = p @ v + 0.25 * score + 0.28 * abs(normals @ v)
        s[~good] = -100
        i = s.argmax()
        n = normals[i] * (-1 if normals[i] @ v < 0 else 1)
        selected.append([*p[i], atan2(n[0], n[2]), np.arcsin(n[1])])
        good[norm(p - p[i]) < 0.36] = False
    return np.round(selected, 6).tolist()


def save(label, lod, raw):
    X, F, trans, sites, edits = raw
    name = label + ("-lod1" if lod else "") + ".glb"
    data = read(root / "base" / name)
    g, block, get = data
    out = np.load(root / (label + str(lod) + ".npz"))
    X, F, N = out["X"], out["F"], out["N"]
    from patch import refine

    X, F, N, knots = refine(X, F, N, sites, trans, selectKnots, lod)
    views = []
    buf = bytearray()
    acc = []
    mm = []
    nodes = []
    mmap = {}
    nmap = {}

    def view(b):
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b)))
        buf.extend(b)
        buf.extend(bytes(-len(buf) % 4))
        return len(views) - 1

    def arr(a, k):
        a = a.astype(
            ("uint16" if a.max() < 65536 else "uint32")
            if k == "idx"
            else "uint8" if k == "COLOR_0" else "float32"
        )
        t = {"float32": 5126, "uint8": 5121, "uint16": 5123, "uint32": 5125}[
            str(a.dtype)
        ]
        spec = dict(
            type="SCALAR" if k == "idx" else "VEC" + str(a.shape[1]),
            componentType=t,
            bufferView=view(a.tobytes()),
            count=len(a),
        )
        if k == "POSITION":
            spec.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        if k == "COLOR_0":
            spec["normalized"] = True
        acc.append(spec)
        return len(acc) - 1

    def write(part, attrs, faces):
        part["attributes"] = {k: arr(a, k) for k, a in attrs.items()}
        part["indices"] = arr(faces.ravel(), "idx")

    def copy(idx):
        v = deepcopy(g["accessors"][idx])
        v["bufferView"] = view(block(v["bufferView"]))
        acc.append(v)
        return len(acc) - 1

    for img in g["images"]:
        img["bufferView"] = view(block(img["bufferView"]))
    removed = {"Boughs", "Twigs", "Bridge"}
    for mi, mesh in enumerate(g["meshes"]):
        key = mesh["name"]
        if key in removed:
            continue
        mmap[mi] = len(mm)
        mm.append(mesh)
        part = mesh["primitives"][0]
        if key == "Trunk":
            trunk, triangles = tri(data, key)
            oldColor = get(part["attributes"]["COLOR_0"])
            x, y, z = X.T
            dist, ix = cKDTree(trunk).query(X, k=3)
            weights = 1 / np.maximum(dist, 0.002) ** 2
            base = (
                np.sum(weights[:, :, None] * oldColor[ix, :3], axis=1)
                / weights.sum(1)[:, None]
            )
            brown = np.array([0.174, 0.098, 0.044]) * 255
            tone = (
                0.93
                + 0.082 * np.sin(21 * x - 4 * y + 13 * z)
                + 0.066 * np.cos(14 * x + 12 * z + 7 * y)
            )
            t = np.clip((dist[:, 0] - 0.013) / 0.14, 0.0, 1.0)[:, None]
            rgb = base * (1 - t) + brown * t * tone[:, None]
            uv = np.c_[
                0.86 * x + 0.61 * z + 0.086 * np.sin(1.9 * y + 2 * z),
                0.25 + 0.222 * np.sin(y * 1.07 - 0.46 * z - 0.19 * x),
            ]
            colors = np.c_[rgb, np.full(len(X), 255)].clip(0, 255).round()
            write(part, dict(POSITION=X, NORMAL=N, COLOR_0=colors, TEXCOORD_0=uv), F)
            mesh["extras"] = {
                "forks": knots,
                "connected": True,
                "junctions": len(sites),
            }
        elif key.startswith("Foliage") or key in ("CrownBud", "CrownBlade"):
            attrs = {k: get(i).copy() for k, i in part["attributes"].items()}
            faces = get(part["indices"]).astype(int).reshape(-1, 3)
            if key.startswith("Foliage"):
                rods = split(faces)
                arms = [i for i in rods[1:] if len(i) >= 20 and len(i) % 4 == 0]
                for j, (center, a) in edits[key].items():
                    start = arms[j][0]
                    end = (
                        arms[j + 1][0] if j + 1 < len(arms) else len(attrs["POSITION"])
                    )
                    P = attrs["POSITION"][start:end]
                    P[:] = (P - center) @ yaw(a).T + center
                    normal = attrs["NORMAL"][start:end]
                    normal[:] = normal @ yaw(a).T
                remove = np.hstack([rods[0], *arms])
                mask = np.ones(len(attrs["POSITION"]), bool)
                mask[remove] = False
                renumber = mask.cumsum() - 1
                faces = renumber[faces[mask[faces].all(1)]]
                attrs = {k: a[mask] for k, a in attrs.items()}
                mesh["extras"] = {
                    "petioles": [
                        [int(renumber[q]), int(renumber[b])]
                        for _, q, b in mesh["extras"]["leafJoints"]
                    ]
                }
            else:
                attrs["POSITION"] += trans["CrownBud"]
                if key == "CrownBud":
                    # A second scene supplies the axis for isolated leaf inspection only.
                    study = deepcopy(mesh)
                    study["name"] = "CrownAxis"
                    write(
                        study["primitives"][0],
                        {k: a[:341] for k, a in attrs.items()},
                        faces[faces[:, 0] < 341],
                    )
                    faces = faces[faces[:, 0] >= 341] - 341
                    attrs = {k: a[341:] for k, a in attrs.items()}
            write(part, attrs, faces)
        else:
            part["indices"] = copy(part["indices"])
            part["attributes"] = {k: copy(i) for k, i in part["attributes"].items()}
    for i, node in enumerate(g["nodes"]):
        if node["mesh"] not in mmap:
            continue
        node["mesh"] = mmap[node["mesh"]]
        if mm[node["mesh"]]["name"].startswith("Foliage"):
            p, a, s = trans[node["name"]]
            node.update(
                translation=p.tolist(),
                rotation=[0.0, -sin(a * 0.5), 0.0, cos(a * 0.5)],
                scale=[s] * 3,
            )
        nmap[i] = len(nodes)
        nodes.append(node)
    for scene in g["scenes"]:
        scene["nodes"] = [nmap[i] for i in scene["nodes"] if i in nmap]
    if not lod:
        g["scenes"].append(dict(name="Leaf study axis", nodes=[len(nodes)]))
        nodes.append(dict(mesh=len(mm), name="CrownAxis"))
        mm.append(study)
    g.update(
        nodes=nodes,
        meshes=mm,
        accessors=acc,
        bufferViews=views,
        buffers=[dict(byteLength=len(buf))],
    )
    g["asset"]["generator"] = "Bach Nong Chi | continuous branch collars"
    b = json.dumps(g, separators=(",", ":")).encode()
    b += b" " * (-len(b) % 4)
    glb = (
        struct.pack("<4sIII4s", b"glTF", 2, len(buf) + len(b) + 28, len(b), b"JSON")
        + b
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )
    (root / "build" / name).write_bytes(glb)
    print(name, len(glb), flush=True)


for label in sys.argv[1:] or names:
    if not (root / (label + "1.npz")).exists():
        continue
    raw = pickle.load(open(root / (label + ".cache"), "rb"))
    for lod in (0, 1):
        save(label, lod, raw)
