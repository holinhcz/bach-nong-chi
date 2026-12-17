from pathlib import Path
from math import sin, cos, pi, tau
import struct, io, json, sys, random
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

Y = np.array([0.0, 1.0, 0.0])


def length(d):
    return np.linalg.norm(d, axis=-1, keepdims=True)


def unit(d):
    return d / np.maximum(1.0e-10, length(d))


def frame(d):
    u = unit(np.cross(d, np.where(abs(d[..., 1:2]) < 0.9, Y, [1, 0, 0])))
    return u, np.cross(d, u)


def read(p):
    buf = p.read_bytes()
    n = struct.unpack_from("<I", buf, 12)[0]
    g = json.loads(buf[20 : 20 + n])
    data = buf[28 + n :]

    def block(i):
        v = g["bufferViews"][i]
        j = v.get("byteOffset", 0)
        return data[j : j + v["byteLength"]]

    def get(i):
        a = g["accessors"][i]
        return (
            np.frombuffer(
                block(a["bufferView"]),
                {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]],
            )
            .reshape(a["count"], -1)
            .copy()
        )

    meshes = {}
    for m in g["meshes"]:
        p = m["primitives"][0]
        meshes[m["name"]] = (
            {k: get(i) for k, i in p["attributes"].items()},
            get(p["indices"]).reshape(-1, 3),
        )
    im = Image.open(io.BytesIO(block(g["images"][0]["bufferView"]))).convert("RGBA")
    return g, meshes, im


def write(out, g, M, im):
    data = bytearray()
    g["bufferViews"] = []
    g["accessors"] = []

    def block(blob):
        data.extend(bytes(-len(data) % 4))
        g["bufferViews"].append(
            dict(buffer=0, byteOffset=len(data), byteLength=len(blob))
        )
        data.extend(blob)
        return len(g["bufferViews"]) - 1

    b = io.BytesIO()
    im.save(b, format="PNG")
    g["images"][0]["bufferView"] = block(b.getvalue())

    def acc(a, k):
        a = np.asarray(a)
        n = a.shape[-1]
        typ = "SCALAR" if n == 1 else "VEC" + str(n)
        if k == "index":
            dt, ct = ("<u4", 5125) if a.max() > 65535 else ("<u2", 5123)
        elif k == "COLOR_0":
            dt, ct = "u1", 5121
            a = np.clip(a, 0, 255).round()
        else:
            dt, ct = "<f4", 5126
        a = np.ascontiguousarray(a, dtype=dt).reshape(-1, n)
        assert np.isfinite(a).all()
        z = dict(
            bufferView=block(a.tobytes()), count=len(a), componentType=ct, type=typ
        )
        if k == "POSITION":
            z.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        if ct == 5121:
            z["normalized"] = True
        g["accessors"].append(z)
        return len(g["accessors"]) - 1

    for name, (a, f) in M.items():
        assert (
            len(set(len(v) for v in a.values())) == 1
            and f.max() < len(a["POSITION"])
            and f.min() >= 0
        )
        if not any(m["name"] == name for m in g["meshes"]):
            i = len(g["meshes"])
            j = len(g["materials"])
            g["materials"].append(
                dict(
                    name=name,
                    doubleSided=True,
                    pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=0.72),
                )
            )
            g["scenes"][0]["nodes"].append(len(g["nodes"]))
            g["nodes"].append(dict(name=name, mesh=i))
            g["meshes"].append(dict(name=name, primitives=[dict(material=j)]))
        p = next(m for m in g["meshes"] if m["name"] == name)["primitives"][0]
        p.update(
            attributes={k: acc(v, k) for k, v in a.items()},
            indices=acc(f.reshape(-1, 1), "index"),
        )
    data.extend(bytes(-len(data) % 4))
    g["buffers"] = [dict(byteLength=len(data))]
    head = json.dumps(g, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    assert len(data) + len(head) < 95 * 1024**2
    out.write_bytes(
        struct.pack(
            "<4sIII4s", b"glTF", 2, len(head) + len(data) + 28, len(head), b"JSON"
        )
        + head
        + struct.pack("<I4s", len(data), b"BIN\x00")
        + data
    )
    print(
        out.name,
        round(out.stat().st_size / 1e6, 1),
        "MB",
        sum(len(f) for a, f in M.values()),
        "triangles",
        flush=True,
    )


def repeat_faces(f, n, stride):
    return (np.array(f)[None] + np.arange(n)[:, None, None] * stride).reshape(-1, 3)


def mesh(p, n, c, f, uv=None):
    pts = p.reshape(-1, 3)
    a = dict(
        POSITION=pts,
        NORMAL=unit(n.reshape(-1, 3)),
        COLOR_0=np.c_[c.reshape(-1, 3), np.full(len(pts), 255)],
    )
    if uv is not None:
        a["TEXCOORD_0"] = uv.reshape(-1, 2)
    return a, f


def combine(old, new):
    a, f = old
    b, h = new
    return {k: np.vstack([v, b[k]]) for k, v in a.items()}, np.vstack(
        [f, h + len(a["POSITION"])]
    )


def tubes(p, q, r, s, col, sides=5):
    d = unit(q - p)
    u, v = frame(d)
    angle = np.arange(sides) * tau / sides
    normal = (
        u[:, None] * np.cos(angle)[None, :, None]
        + v[:, None] * np.sin(angle)[None, :, None]
    )
    a = p[:, None] + normal * np.broadcast_to(r, (len(p), 1))[:, None]
    b = q[:, None] + normal * np.broadcast_to(s, (len(p), 1))[:, None]
    f = []
    for j in range(sides):
        k = (j + 1) % sides
        f.extend([[j, k, j + sides], [k, k + sides, j + sides]])
    for j in range(1, sides - 1):
        f.extend([[0, j + 1, j], [sides, j + sides, j + sides + 1]])
    n = np.concatenate([normal, normal], 1)
    return mesh(
        np.concatenate([a, b], 1),
        n,
        np.broadcast_to(col[:, None, :], n.shape)
        * np.repeat([0.83, 1.12], sides)[None, :, None],
        repeat_faces(f, len(p), 2 * sides),
    )


from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from collections import defaultdict


def components(M):
    a, f = M
    u = f.ravel()
    v = np.roll(f, 1, 1).ravel()
    _, labels = connected_components(
        csr_matrix((np.ones(len(u)), (u, v)), shape=(len(a["POSITION"]),) * 2),
        directed=False,
    )
    return np.split(np.arange(len(labels)), np.flatnonzero(np.diff(labels)) + 1)


def at(p, t):
    x = t * (len(p) - 1)
    j = min(len(p) - 2, int(x))
    return p[j] + (p[j + 1] - p[j]) * (x - j)


def axis_data(A, sp, key):
    # Recover the authored centre lines, including the last cap of each twig.
    a = A["Twigs"][0]
    P = []
    R = []
    C = []
    for ix in components(A["Twigs"]):
        v = a["POSITION"][ix[:-1]].astype(float).reshape(-1, 3, 3)
        p = v.mean(1)
        P.append(p)
        C.append(a["COLOR_0"][ix[0], :3] * 1.0)
        R.append(float(length(v[0, 0] - p[0])[0]))
    median = {"cho": 0.212, "da": 0.219, "dau": 0.27}[sp]
    juvenile = key == "dau-non"
    if juvenile:
        median = 0.144
    seed = sum(map(ord, key))
    rng = np.random.default_rng(seed)
    orig = np.arange(len(P))
    first = np.array([p[0] for p in P])
    last = np.array([p[-1] for p in P])
    dist, parent = cKDTree(last).query(first)
    links = {}
    lateral = defaultdict(list)
    for i in orig:
        if dist[i] < 1e-5 and i != parent[i]:
            lateral[parent[i]].append(i)
    # Parent tip was often a pin carrying several thick tubes. Distribute the
    # origins along the last internode. Keep authored scaffold points intact.
    for j, ids in lateral.items():
        for b, i in enumerate(ids):
            t = 1 - (0.08 + 0.73 * (b + 0.34) / len(ids)) / (len(P[j]) - 1)
            P[i][0] = at(P[j], t)
            links[i] = (int(j), t)
    # Match shoots growing at an interior node too.
    inner = [(i, j) for i, p in enumerate(P) for j in range(1, len(p) - 1)]
    di, idx = cKDTree([P[i][j] for i, j in inner]).query(first)
    for i in orig:
        if i not in links and di[i] < 1e-5:
            j, h = inner[idx[i]]
            if j != i:
                links[i] = (j, h / (len(P[j]) - 1))
    carriers = []
    counts = []
    src = []
    for i in orig:
        if len(P[i]) != 4:
            continue
        carriers.append(i)
        src.append(i)
        counts.append(int(rng.integers(8, 12)))
        copies = 0 if juvenile else (2 if sp == "cho" else 3 if sp == "dau" else 3)
        if key in ["dau-co-thu", "da-rung", "da-lang"]:
            copies += 1
        if key == "cho-truong-thanh" and rng.random() < 0.57:
            copies -= 1
        if juvenile and rng.random() < 0.28:
            copies = 1
        if key in ["cho-dai-thu", "cho-ngan-nam"] and rng.random() < 0.42:
            copies += 1
        fwd = unit(P[i][-1] - P[i][0])
        u, v = frame(fwd)
        phase = rng.uniform(0, tau)
        for k in range(copies):
            t = 0.19 + 0.7 * (k + rng.uniform(0.16, 0.83)) / copies
            start = at(P[i], t)
            angle = phase + 2.4 * k
            h = u * cos(angle) + v * sin(angle)
            span = median * rng.uniform(1.77, 3.12)
            d = unit(h + fwd * rng.uniform(0.58, 1.52) + Y * rng.uniform(-0.48, 0.32))
            curve = (Y * 0.09 + np.cross(d, h) * rng.uniform(-0.17, 0.17)) * span
            path = np.array(
                [
                    start + d * span * x + curve * sin(pi * x)
                    for x in [0, 0.37, 0.72, 1.0]
                ]
            )
            j = len(P)
            P.append(path)
            R.append(span * 0.009)
            C.append(C[i] * rng.uniform(0.86, 1.17))
            links[j] = (int(i), t)
            carriers.append(j)
            src.append(i)
            counts.append(int(rng.integers(6, 10)))
    child = set(j for j, t in links.values())
    radii = {}

    def size(i):
        if i in radii:
            return radii[i]
        p = P[i]
        r = R[i]
        if len(p) != 4:
            r = max(r, float(length(p[-1] - p[0])[0]) * 0.015)
        else:
            r = min(r, 0.0068 if sp == "cho" else 0.008)
        if i in links:
            j, t = links[i]
            limit = float(at(size(j), t))
            r = min(limit * (0.51 + 0.12 * sin(i * 3.9)), max(r, 0.004))
        elif len(p) == 4:
            r = min(r, 0.0085 if sp == "cho" else 0.012)
        end = 0.59 if i in child else 0.26
        rad = r * np.linspace(1, end, len(p))
        radii[i] = rad
        return rad

    for i in range(len(P)):
        size(i)
    ratios = [size(i)[0] / at(size(j), t) for i, (j, t) in links.items()]
    assert max(ratios) < 0.64

    # Choose an inspection fork near the outer crown with an appreciable collar.
    def score(j):
        shoot = lateral[j]
        d = unit(P[j][-1] - P[j][-2])
        return np.mean(
            [
                size(k)[0] * np.linalg.norm(np.cross(d, unit(P[k][1] - P[k][0])))
                for k in shoot
            ]
        ) / (1 + abs(len(shoot) - 2))

    focus = max(lateral, key=score) if lateral else list(child)[0]
    return (
        P,
        radii,
        C,
        links,
        np.array(carriers),
        np.array(counts),
        np.array(src),
        median,
        seed,
        focus,
    )


def wood(D, lod, E):
    P, R, C, links, ids, counts, src, median, seed, focus = D
    points = []
    normal = []
    tone = []
    faces = []
    offset = 0
    interval = {}
    joint = {}
    parents = {j for j, t in links.values()}
    n = (6, 4, 2)[lod]
    for i, p in enumerate(P):
        r = R[i]
        q = p.copy()
        if len(p) != 4 and i in parents:
            # Round off the tip beyond the last fork, keeping all branch insertions.
            q = np.vstack([p[:-1], at(p, 1 - 0.14 / (len(p) - 1)), p[-1]])
            r = np.r_[r[:-1], r[-1], r[-1] * 0.41]
        first = unit(q[1] - q[0])
        collar = min(float(length(q[1] - q[0])[0]) * 0.34, r[0] * 2.6)
        if not lod:
            if i in links:
                j, t = links[i]
                parentR = at(R[j], t)
                collar = min(
                    float(length(q[1] - q[0])[0]) * 0.55, parentR * 1.47 + 3.8 * r[0]
                )
            q = np.vstack(
                [q[0], q[0] + first * collar * 0.37, q[0] + first * collar, q[1:]]
            )
            r = np.r_[r[0], r[0] * 1.52, r[0] * 0.96, r[1:]]
        tang = unit(np.gradient(q, axis=0))
        u, _ = frame(tang[0])
        U = []
        for direction in tang:
            u = unit(u - direction * (u @ direction))
            U.append(u)
        U = np.array(U)
        V = np.cross(tang, U)
        theta = np.arange(n) * tau / n + i * 0.618
        N = (
            U[:, None] * np.cos(theta)[None, :, None]
            + V[:, None] * np.sin(theta)[None, :, None]
        )
        X = q[:, None] + r[:, None, None] * N
        start = len(faces)
        for j in range(len(q) - 1):
            for k in range(1 if n == 2 else n):
                a = offset + j * n + k
                b = offset + j * n + (k + 1) % n
                faces.extend([[a, b, b + n], [a, b + n, a + n]])
        col = (
            C[i][None, None, :]
            * (1 + 0.083 * np.cos(theta * 2 + i))[None, :, None]
            * (0.8 + 0.29 * np.linspace(0, 1, len(q)))[:, None, None]
        )
        if not lod:
            col[1] *= 0.81
        if n > 2:
            for k in range(1, n - 1):
                h = offset + (len(q) - 1) * n
                faces.extend(
                    [[offset, offset + k + 1, offset + k], [h, h + k, h + k + 1]]
                )
        else:
            N = np.repeat(V[:, None], 2, 1)
        points.append(X.reshape(-1, 3))
        normal.append(N.reshape(-1, 3))
        tone.append(col.reshape(-1, 3))
        interval[i] = [start * 3, (len(faces) - start) * 3]
        offset += len(q) * n
    if not lod:
        kids = [i for i, (j, t) in links.items() if j == focus]
        p = P[focus]
        anchor = P[kids[0]][0]
        eye = unit(np.cross(p[-1] - p[-2], P[kids[0]][1] - P[kids[0]][0]))
        span = max(
            R[focus][-1] * 14,
            min(float(length(p[-1] - p[-2])[0]) * 0.81, R[focus][-1] * 32),
        )
        E["jointStudy"] = dict(
            point=[*anchor, span],
            az=float(np.arctan2(eye[0], eye[2])),
            el=float(np.arcsin(eye[1])),
            ranges={"Twigs": [interval[j] for j in [focus] + kids]},
        )
        E["junctions"] = len(links)
        E["maxRadiusRatio"] = max(
            float(R[i][0] / at(R[j], t)) for i, (j, t) in links.items()
        )
    return mesh(np.vstack(points), np.vstack(normal), np.vstack(tone), np.array(faces))


def rootlets(M):
    # Follow young aerial roots with progressively finer, asymmetrical offshoots.
    A, F = M["AirRoots"]
    rng = np.random.default_rng(17)
    rays = []
    w = []
    col = []
    components_cache = components(M["AirRoots"])
    for ix in components_cache:
        if len(ix) != 60:
            continue
        p = A["POSITION"][ix].reshape(12, 5, 3).astype(float)
        v = p.mean(1)
        th = rng.uniform(0, tau)
        d = np.array([sin(th), 0, cos(th)])
        sway = (
            d[None] * np.sin(np.arange(12)[:, None] * 0.58) * rng.uniform(0.017, 0.093)
        )
        v2 = v + sway
        thick = rng.uniform(0.68, 1.19)
        A["POSITION"][ix] = (v2[:, None] + (p - v[:, None]) * thick).reshape(-1, 3)
        for ix2 in components_cache:
            if (
                len(ix2) == 12
                and np.linalg.norm(A["POSITION"][ix2[:3]].mean(0) - v[4]) < 1.0e-4
            ):
                A["POSITION"][ix2] += sway[4].astype("f")
        if rng.random() < 0.47:
            continue
        j = rng.integers(4, 9)
        H = (v[0, 1] - v[-1, 1]) * rng.uniform(0.14, 0.48)
        path = [
            v2[j] - Y * H * t + d * 0.13 * sin(t * 2.44) for t in (0, 0.29, 0.71, 1)
        ]
        for m in range(3):
            rays.append([path[m], path[m + 1]])
            w.append([0.007 - 0.0017 * m, 0.0054 - 0.0017 * m])
            col.append(A["COLOR_0"][ix[0], :3])
    a, b = np.array(rays).transpose(1, 0, 2)
    r, s = np.array(w).T
    B, G = tubes(a, b, r[:, None], s[:, None], np.array(col), 4)
    B["TEXCOORD_0"] = np.tile([0.73, 0.5], (len(B["POSITION"]), 1))
    return combine((A, F), (B, G))


def plate(sp, j):
    # Nine laminae per species, with species-specific marginal profiles and venation.
    H, W = 680, 340
    rng = np.random.default_rng(j + 310)
    v, u = np.mgrid[:H, :W].astype("f")
    t = np.clip((v - 12) / (H - 24), 0, 1)
    x = (u - W * 0.5) / (W * 0.381)
    b = sp == "da"
    oil = sp == "dau"
    xp = x - (0.028 + 0.019 * sin(j * 2.2)) * np.sin(t * pi * 2.12)
    shape = (4 * t * (1 - t)) ** (
        (0.52 if b else 0.477 if oil else 0.595) + 0.03 * cos(j)
    )
    shape *= (
        (1.093 - 0.225 * t) if b else (0.932 + 0.08 * t) if oil else (1.013 - 0.12 * t)
    )
    shape *= 1 - (0.53 if b else 0.76 if oil else 0.921) * t ** (6 + j % 4)
    shape *= (
        1
        + 0.055 * np.sign(xp) * sin(j + 0.34)
        + 0.013 * np.sin(46 * t + 3 * xp + j)
        + 0.007 * np.sin(108 * t + 2 * j)
    )
    edge = shape + 0.058 * (1 - t) ** 32 - abs(xp)
    if j >= 6:
        for c in range(2 + j % 3):
            y = rng.uniform(0.21, 0.76)
            a = round(y * (H - 24) + 12)
            cx = shape[a, W // 2] * (-1) ** (c + j)
            edge = np.minimum(
                edge, np.hypot(xp - cx, (t - y) * 4.9) - rng.uniform(0.07, 0.196)
            )
    mask = np.clip(0.5 + edge * 83, 0, 1) * ((v >= 9) & (v < H - 11))
    rib = np.exp(-np.square(xp / (0.042 - 0.028 * t)))
    X = abs(xp)
    branch = 0
    fine = 0
    count = (8 if b else 12 if oil else 11) + j % 3 - 1
    for h in range(count):
        start = 0.059 + h * (0.84 / (count - 1)) + rng.uniform(-0.011, 0.011)
        a = start + np.sign(xp) * rng.uniform(-0.018, 0.018)
        slope = (0.12 if oil else 0.148 if b else 0.174) * rng.uniform(0.82, 1.22)
        path = (
            a
            + (slope + 0.041 - 0.08 * start) * X
            + (0.102 if b else 0.068) * X**3
            + 0.009 * np.sin(8 * X + h) * X
        )
        cut = np.clip((shape - X) * 5, 0, 1) * (1 - 0.41 * X)
        branch = np.maximum(
            branch,
            cut
            * np.exp(-np.square((t - path) / (0.0054 - 0.0025 * np.minimum(X, 1.0)))),
        )
        for m in range(1, 4):
            z = X - 0.18 * m - 0.047 * sin(h * 3.1 + m + j)
            fine = np.maximum(
                fine,
                np.exp(-np.square((t - path - 0.043 * np.sin(z * 6.8)) / 0.00225))
                * cut
                * np.clip(11 * z, 0, 1),
            )
    noise = rng.normal(size=t.shape).astype("f")
    pores = gaussian_filter(noise, 4)
    light = (
        215
        + 7 * np.tanh(xp * 29)
        + 44 * rib
        + 34 * branch
        + 15 * fine
        + 10 * np.exp(-np.square(edge / 0.026))
    )
    light += (
        4 * np.sin(t * 68 - 7 * X)
        + 4 * noise
        + 64 * pores
        - 36 * np.clip(-pores * 8 - 1.34, 0, 1)
    )
    light = np.where(mask > 0.05, light, 217)
    return Image.fromarray(
        np.clip(np.stack([light, light, light * 0.99, mask * 255], 2), 0, 255).astype(
            "u1"
        )
    )


def atlas(im, sp, lod):
    # Preserve the bark half of the source atlas.
    target = im.resize((2040, 2040), Image.Resampling.BILINEAR)
    for j in range(9):
        tile = plate(sp, j)
        if lod == 2:
            rng = random.Random(j + 178)
            tile = Image.new("RGBA", (340, 680), (218, 218, 218, 0))
            d = ImageDraw.Draw(tile)
            d.line((170, 9, 170, 585), fill=(153, 153, 153, 255), width=6)
            for i in range(10):
                y = 65 + i * 50
                sign = 1 if i % 2 else -1
                dx = sign * rng.uniform(103, 151) * (1 - 0.37 * i / 10)
                dy = rng.uniform(60, 96)
                if i == 9:
                    dx = 9
                    dy = 145
                d.line(
                    (170, y, 170 + dx * 0.18, y + dy * 0.18),
                    fill=(185, 185, 185, 255),
                    width=4,
                )
                for side in [-1, 1]:
                    edge = []
                    for k in range(20):
                        t = k / 19
                        w = (
                            side
                            * (0.204 if sp == "cho" else 0.252)
                            * sin(pi * t) ** 0.68
                        )
                        edge.append(
                            (
                                170 + dx * (0.09 + 0.91 * t) + dy * w,
                                y + dy * (0.09 + 0.91 * t) - dx * w,
                            )
                        )
                    c = int(rng.uniform(188, 225) + side * 8)
                    d.polygon(edge, fill=(c, c, c, 255))
                d.line(
                    (170, y, 170 + dx * 0.8, y + dy * 0.8),
                    fill=(232, 232, 232, 255),
                    width=2,
                )
        target.paste(tile, (340 * (j % 3), 680 * (j // 3)))
    return target if not lod else target.resize((1020, 1020), Image.Resampling.LANCZOS)


def uv_at(tiles, x, t):
    return np.column_stack(
        [
            ((tiles % 3) * 340 + 170 + x * 129.54) / 2040,
            ((tiles // 3) * 680 + 12 + t * 656) / 2040,
        ]
    )


def leafset(D, A, sp):
    P, R, C, links, ids, counts, src, median, seed, focus = D
    rng = np.random.default_rng(seed + 132)
    n = sum(counts)
    paths = np.array([P[i] for i in ids])
    shoot = np.repeat(np.arange(len(ids)), counts)
    order = np.arange(n) - np.repeat(np.cumsum(counts) - counts, counts)
    t = 0.092 + 0.89 * (order + rng.uniform(-0.19, 0.19, n)) / (counts[shoot] - 1)
    t = np.clip(t, 0.054, 0.975)
    j = (t * 3).astype(int)
    p = paths[shoot, j]
    d = paths[shoot, j + 1] - p
    start = p + d * (t * 3 - j)[:, None]
    f = unit(d)
    h, v = frame(f)
    phase = (
        rng.uniform(0, tau, len(ids))[shoot]
        + order * (pi - 0.17)
        + 0.77 * t
        + rng.uniform(-0.32, 0.32, n)
    )[:, None]
    out = h * np.cos(phase) + v * np.sin(phase)
    juvenile = (t > 0.84) & (rng.random(n) < 0.56)
    length0 = median * rng.uniform(0.78, 1.24, (n, 1)) * (1 - 0.23 * juvenile[:, None])
    petdir = unit(out + 0.61 * f + Y * rng.uniform(-0.43, 0.44, (n, 1)))
    # Direct petioles out of tight bends instead of burying them in the next internode.
    onward = unit(
        paths[shoot, np.minimum(j + 2, 3)] - paths[shoot, np.minimum(j + 1, 2)]
    )
    inside = (j < 2) & (t * 3 - j > 0.86) & ((onward * petdir).sum(1) > 0.936)
    petdir[inside] = unit(petdir[inside] - 0.78 * onward[inside])
    d = unit(
        out
        + f * (rng.uniform(0.26, 0.88, (n, 1)) + 0.74 * (t > 0.86)[:, None])
        + Y * (rng.uniform(-0.8, 0.14, (n, 1)) + 0.41 * juvenile[:, None])
    )
    w = length0 * rng.uniform(0.206, 0.26, (n, 1)) * (1 if sp == "cho" else 1.105)
    tip = start + petdir * length0 * rng.uniform(0.117, 0.194, (n, 1))
    # Match the palette to the nearby authored shoots, with softer copper flushes.
    old = A["Petioles"][0]["POSITION"].reshape(-1, 6, 3)[:, :3].mean(1)
    oi = cKDTree(old).query(start)[1]
    pigment = A["Leaves"][0]["COLOR_0"].reshape(-1, 15, 4)[oi, 7, :3].astype(float)
    pigment = pigment * rng.uniform(0.82, 1.13, (n, 1))
    leafAge = rng.random(n)
    pigment[juvenile] = 0.52 * pigment[juvenile] + 0.48 * np.array(
        [99, 95, 14] if sp != "dau" else [137, 66, 21]
    )
    tiles = rng.integers(0, 6, n)
    worn = (leafAge < 0.102) & (~juvenile)
    tiles[worn] = rng.integers(6, 9, worn.sum())
    pigment[worn] *= [1.39, 0.86, 0.72]
    b = unit(np.cross(Y, d))
    up = unit(np.cross(d, b))
    roll = rng.uniform(-0.77, 0.77, (n, 1))
    twist = rng.uniform(-0.67, 0.67, (n, 1))
    arch = rng.uniform(0.051, 0.138, (n, 1))
    bend = rng.uniform(-0.095, 0.095, (n, 1))
    fold = rng.uniform(-0.245, -0.064, (n, 1)) + 0.56 * juvenile[:, None]
    radius0 = length0 * rng.uniform(0.0074, 0.0115, (n, 1))
    localR = np.array([R[i] for i in ids])
    u = (t * 3 - j)[:, None]
    stemR = localR[shoot, j, None] * (1 - u) + localR[shoot, j + 1, None] * u
    radius0 = np.minimum(radius0, stemR * 0.48)
    return locals()


def foliage(D, L, lod, E):
    ids = D[4]
    median = D[7]
    if lod == 2:
        paths = L["paths"]
        N = len(ids)
        rng = np.random.default_rng(170)
        tiles = rng.integers(0, 9, N)
        d = unit(paths[:, -1] - paths[:, 0])
        u, v = frame(d)
        a = rng.uniform(-1.1, 1.1, (N, 1))
        x = u * np.cos(a) + v * np.sin(a)
        z = unit(np.cross(d, x))
        hue = L["pigment"][np.cumsum(D[5]) - 3]
        pts = []
        uv = []
        normals = []
        colors = []
        for k, t in enumerate([0, 0.5, 1]):
            q = (
                paths[:, 0]
                if k == 0
                else (
                    paths[:, 3] + d * median * 0.58
                    if k == 2
                    else paths[:, 1] * 0.34 + paths[:, 2] * 0.66
                )
            )
            for side in [-1, 1]:
                pts.append(q + median * 1.17 * side * (x + z * (t - 0.5) * 0.51))
                uv.append(uv_at(tiles, side * 1.238, t))
                normals.append(unit(z * 0.55 + Y * 0.68 + d * 0.21 + side * 0.27 * x))
                colors.append(hue * (0.89 + 0.26 * t))
        E.update(individualLeaves=0, sprays=N)
        return (
            mesh(
                np.stack(pts, 1),
                np.stack(normals, 1),
                np.stack(colors, 1),
                repeat_faces([[0, 2, 1], [1, 2, 3], [2, 4, 3], [3, 4, 5]], N, 6),
                np.stack(uv, 1),
            ),
            None,
        )
    start, tip, d, w, b, up, roll, twist, arch, bend, fold, pigment, tiles, l, r = [
        L[k]
        for k in (
            "start",
            "tip",
            "d",
            "w",
            "b",
            "up",
            "roll",
            "twist",
            "arch",
            "bend",
            "fold",
            "pigment",
            "tiles",
            "length0",
            "radius0",
        )
    ]
    N = len(d)
    pts = []
    normals = []
    colors = []
    uv = []
    faces = []
    rows = (
        [(0, 0.51), (0.228, 1.095), (0.51, 1.22), (0.784, 1.13), (1, 0.445)]
        if not lod
        else [(0, 0.63), (0.51, 1.245), (1, 0.75)]
    )
    sides = [-1, 0, 1] if not lod else [-1, 1]
    for j, (t, s) in enumerate(rows):
        angle = roll + twist * (t - 0.5)
        q = tip + l * (d * t + (up * arch + b * bend) * sin(pi * t))
        tangent = unit(d + (up * arch + b * bend) * pi * cos(pi * t))
        right = unit(np.cross(up, tangent))
        cross = right * np.cos(angle) + np.cross(tangent, right) * np.sin(angle)
        normal = unit(np.cross(tangent, cross))
        for k, side in enumerate(sides):
            offset = fold * abs(side) * s * sin(pi * t) + 0.042 * side * np.sin(
                9 * t + tiles[:, None]
            ) * sin(pi * t)
            pts.append(q + w * (side * cross * s + normal * offset))
            normals.append(unit(normal - cross * side * fold * 1.63 + 0.13 * Y))
            colors.append(pigment * (0.85 + 0.158 * t + 0.041 * (1 - abs(side))))
            uv.append(uv_at(tiles, side * s, t))
            if k and j:
                a = j * len(sides) + k
                m = len(sides)
                faces.extend([[a - 1, a - m, a - m - 1], [a - 1, a, a - m]])
    V = np.stack(pts, 1)
    Nv = np.stack(normals, 1)
    blade = mesh(
        V, Nv, np.stack(colors, 1), repeat_faces(faces, N, V.shape[1]), np.stack(uv, 1)
    )
    E.update(
        individualLeaves=int(N),
        sprays=len(ids),
        bladeMedianCM=round(float(np.median(l) * 100), 3),
    )
    if lod:
        u, _ = frame(unit(tip - start))
        x = np.stack([start - u * r, start + u * r, tip], 1)
        stalk = mesh(
            x,
            Nv[:, :3],
            np.broadcast_to([53, 51, 10], x.shape),
            repeat_faces([[0, 1, 2]], N, 3),
        )
    else:
        stalk = tubes(
            start,
            tip,
            r,
            r * 0.56,
            np.minimum(pigment * 0.56 + [41, 37, 6], [97, 109, 38]),
            4,
        )
        # Focus an intact, mature blade. Use its true index ranges.
        i = int(
            np.argmin(
                abs(l[:, 0] - median)
                + 0.062 * abs(d[:, 1] - 0.34)
                + 0.09 * abs(Nv[:, 7, 1] - 0.79)
                + 0.2 * (tiles >= 6)
                + 0.1 * (pigment[:, 1] < 28)
            )
        )
        eye = Nv[i, 7]
        cm = tip[i] + d[i] * l[i] * 0.406
        E["leafStudy"] = dict(
            point=[*cm, float(l[i, 0] * 1.21)],
            az=float(np.arctan2(eye[0], eye[2])),
            el=float(np.arcsin(eye[1])),
            ranges={"Leaves": [[48 * i, 48]], "Petioles": [[36 * i, 36]]},
        )
    return blade, stalk


def reproduction(M, E, L, sp, key, lod):
    if key == "dau-non":
        return
    oil = sp == "dau"
    fig = sp == "da"
    # Do not rescale the fruit with camera distance. Use the same axils at every LOD.
    rng = random.Random(L["seed"] + 1971)
    r = rng.uniform
    origins = L["start"]
    aim = L["out"]
    candidates = np.flatnonzero((L["order"] == 2) & (L["t"] < 0.65))
    ranked = candidates[
        np.argsort(
            -length(origins[candidates][:, [0, 2]])[:, 0]
            + 0.014 * origins[candidates, 1]
        )
    ]
    chosen = [candidates[origins[candidates, 2].argmax()]]
    total = (
        (29 if key == "da-ben" else 30)
        if fig
        else (20 if key == "dau-co-thu" else 16) if oil else 22
    )
    for i in ranked:
        if np.min(length(origins[chosen] - origins[i])) > L["median"] * 3.25:
            chosen.append(i)
        if len(chosen) >= total * 2:
            break

    def ring(p, d, radius, c, n, slope=0, wave=0):
        a, b = frame(d)
        ids = []
        for j in range(n):
            ang = j * tau / n
            v = a * cos(ang) + b * sin(ang)
            ids.append(len(pos))
            pos.append(p + radius * v * (1 + wave * cos(5 * ang)))
            norm.append(v + d * slope)
            col.append(np.array(c) * (1 + 0.046 * sin(j * 17 + len(pos) * 0.8)))
        return ids

    def skin(x, y):
        for j in range(len(x)):
            k = (j + 1) % len(x)
            faces.extend([[x[j], x[k], y[k]], [x[j], y[k], y[j]]])

    def branch(p, q, w, t, c, n=4):
        d = unit(q - p)
        skin(ring(p, d, w, np.array(c) * 0.81, n), ring(q, d, t, c, n))

    def egg(p, d, h, w, c, n=7, ostiole=False):
        profile = [
            (-0.02, 0.07, -2),
            (0.11, 0.53, -0.77),
            (0.26, 0.826, -0.52),
            (0.49, 1.0, 0),
            (0.7, 0.947, 0.41),
            (0.88, 0.696, 1),
            (0.97, 0.329, 1.8),
            (1, 0.139, 2.7),
            (0.937, 0.074, -0.14),
        ]
        if lod:
            profile = profile[::2] if lod == 1 else [profile[j] for j in [0, 3, 7]]
        last = None
        for t, z, slope in profile:
            clr = (
                np.array([34, 10, 6])
                if ostiole and z < 0.15 and t > 0.9
                else np.array(c) * (0.79 + 0.21 * sin(pi * t) + 0.061 * t)
            )
            cur = ring(p + d * h * t, d, w * z, clr, n, slope, 0.016 if fig else 0.042)
            if last is not None:
                skin(last, cur)
            else:
                faces.extend([[cur[0], cur[j + 1], cur[j]] for j in range(1, n - 1)])
            last = cur
        faces.extend([[cur[0], cur[j], cur[j + 1]] for j in range(1, n - 1)])

    def foil(p, d, side, h, w, c0, c1, twist, petal=False):
        # Ribbed calyx lobes and overlapping corolla blades share a twisted surface.
        normal = unit(np.cross(d, side))
        side = np.cross(normal, d)
        coords = (
            [0, 0.09, 0.23, 0.42, 0.61, 0.77, 0.91, 0.977, 1.0]
            if not lod
            else [0, 0.36, 0.72, 1.0] if lod == 1 else [0, 0.69, 1.0]
        )
        lanes = (
            [-1, -0.57, -0.095, 0, 0.095, 0.57, 1]
            if not lod
            else [-1, 0, 1] if lod == 1 else [-1, 1]
        )
        for j, t in enumerate(coords):
            a = twist * t
            u = cos(a) * side + sin(a) * normal
            v = cos(a) * normal - sin(a) * side
            width = w * (0.089 + (sin(pi * t**1.53) ** 0.65) * (0.73 + 0.32 * t))
            mid = p + h * (
                d * t
                + normal * (0.12 * sin(t * pi) - 0.07 * t * t)
                + 0.084 * side * t**2
            )
            for m, x in enumerate(lanes):
                ridge = (
                    0.12 * abs(x) ** 1.6
                    + 0.095 * (x == 0)
                    + 0.038 * sin(8 * t + 3 * x) * abs(x)
                )
                pos.append(mid + width * (x * u + v * ridge))
                norm.append(v - u * (x * 0.42) + d * (t - 0.5) * 0.6)
                base = (1 - t) * np.array(c0) + t * np.array(c1)
                col.append(
                    base
                    * (1 + 0.26 * (x == 0) - 0.12 * abs(x) + 0.04 * cos(t * 37 + x * 2))
                )
                if m and j:
                    i = len(pos) - 1
                    k = len(lanes)
                    faces.extend([[i - k - 1, i - 1, i], [i - k - 1, i, i - k]])

    def floret(center, d, h, closed):
        egg(center - 0.19 * h * d, d, 0.42 * h, 0.26 * h, [62, 83, 13], 6)
        if closed:
            egg(
                center,
                d,
                0.95 * h,
                0.34 * h,
                [195, 144, 87] if oil else [207, 185, 86],
                7,
            )
            return
        u, v = frame(d)
        for j in range(5):
            ang = tau * j / 5 + 0.21
            a = u * cos(ang) + v * sin(ang)
            b = np.cross(d, a)
            foil(
                center,
                unit(0.85 * a + 0.45 * d + 0.24 * b),
                b,
                h * (0.93 + 0.07 * sin(j)),
                0.36 * h,
                [129, 22, 29] if oil else [205, 142, 21],
                [255, 224, 213] if oil else [252, 242, 174],
                0.83,
                True,
            )
        egg(center, d, 0.46 * h, 0.184 * h, [232, 156, 18], 7)
        for j in range(8):
            a = u * cos(j * pi / 4) + v * sin(j * pi / 4)
            w = unit(d + 0.57 * a)
            end = center + h * w * (0.43 + 0.071 * sin(j * 3.4))
            branch(center, end, 0.021 * h, 0.015 * h, [246, 193, 76], 3)
            egg(end - 0.03 * h * w, w, 0.107 * h, 0.041 * h, [223, 110, 8], 4)

    for name in ["Fruit"] + (["Blossoms"] if not fig and not lod else []):
        pos = []
        norm = []
        col = []
        faces = []
        num = 0
        subset = chosen[:total] if name == "Fruit" else chosen[total:]
        for j, i in enumerate(subset):
            origin = origins[i]
            direction = unit(aim[i] + Y * 0.07)
            u, v = frame(direction)
            if name == "Blossoms":
                axis = unit(direction + Y * (0.42 if not oil else -0.32))
                u, v = frame(axis)
                H = 0.128 if oil else 0.145
                end = origin + axis * H
                branch(origin, end, 0.0021, 0.00084, [77, 81, 15])
                for k in range(5 if oil else 9):
                    angle = k * 2.4 + j
                    side = u * cos(angle) + v * sin(angle)
                    p = origin + (end - origin) * (0.23 + k * (0.185 if oil else 0.096))
                    stem = unit(0.71 * axis + side)
                    q = p + stem * (0.029 + 0.029 * (1 - k / 10))
                    if j == k == 0:
                        firstFace = len(faces) * 3
                        eyeFlower = unit(stem * 0.75 + Y * (0.14 if not oil else -0.56))
                        center = q.copy()
                    branch(p, q, 0.00132, 0.00085, [84, 86, 17])
                    floret(
                        q,
                        unit(stem * 0.75 + Y * (0.14 if not oil else -0.56)),
                        (0.025 if oil else 0.012) * r(0.86, 1.13),
                        k >= (4 if oil else 7) or k == 2,
                    )
                    if j == k == 0:
                        E["floretStudy"] = dict(
                            ranges={
                                "Blossoms": [[firstFace, len(faces) * 3 - firstFace]]
                            },
                            point=[*center, 0.071 if oil else 0.037],
                            az=float(np.arctan2(eyeFlower[0], eyeFlower[2])) + 0.21,
                            el=float(np.arcsin(eyeFlower[1])) * 0.87,
                        )
                    num += 1
            elif fig:
                for sign in [-1, 1]:
                    axis = unit(0.6 * direction + sign * u * 0.87 - Y * 0.71)
                    rad = 0.013 + 0.006 * (0.5 + 0.5 * sin(i * 521 + sign * 7))
                    neck = origin + axis * rad * 1.01
                    branch(
                        origin,
                        neck + 0.21 * axis * rad,
                        0.0017,
                        0.0021,
                        [60, 65, 12],
                        3,
                    )
                    pigment = [
                        [94, 105, 14],
                        [163, 76, 12],
                        [146, 23, 7],
                        [112, 9, 11],
                        [127, 55, 11],
                    ][int(i + sign) % 5]
                    egg(neck, axis, rad * 2.07, rad, pigment, [16, 9, 5][lod], True)
                    num += 1
            else:
                axis = unit(0.36 * direction - Y)
                u, v = frame(axis)
                stalk = origin + axis * (0.146 if oil else 0.129)
                branch(origin, stalk, 0.0033, 0.0019, [71, 54, 15], 4)
                for k in range(2 if oil else 3):
                    h = (
                        stalk
                        + (0.048 if oil else 0.037)
                        * (u * cos(k * 2.3) + v * sin(k * 2.3))
                        - axis * (0.039 * k)
                    )
                    branch(stalk, h, 0.0021, 0.0017, [79, 54, 12], 3)
                    d = unit(
                        axis + u * 0.35 * sin(k + j) + v * 0.42 * cos(k * 1.38 + j)
                    )
                    a, b = frame(d)
                    rad = (0.021 if oil else 0.013) * (0.99 + 0.12 * cos(j + k))
                    egg(
                        h,
                        d,
                        rad * 2.27,
                        rad,
                        [94, 39, 11] if oil else [99, 69, 21],
                        [12, 7, 4][lod],
                    )
                    for m in range(5):
                        theta = (
                            m * (pi if oil and m < 2 else tau / 5)
                            + k * 1.743
                            + j * 0.717
                        )
                        side = a * cos(theta) + b * sin(theta)
                        H = (
                            (0.157 if m < 2 else 0.024)
                            if oil
                            else (0.094 if m < 3 else 0.066)
                        )
                        H *= 1 + 0.16 * cos(j * 2.321 + k * 1.104 + m * 3.11)
                        axis2 = unit(side * (0.84 + 0.17 * sin(theta)) - 0.83 * d)
                        foil(
                            h + rad * d * 0.17,
                            axis2,
                            np.cross(side, d),
                            H,
                            H * (0.112 if not oil else 0.126 if m < 2 else 0.29),
                            [96, 23, 9] if oil else [47, 58, 12],
                            [211, 116, 34] if oil else [171, 130, 44],
                            0.61 + 0.33 * sin(theta),
                        )
                    num += 1
            if j == 0 and not lod:
                pts = np.asarray(pos)
                q = (pts.min(0) + pts.max(0)) * 0.5
                size = float(np.linalg.norm(np.ptp(pts, axis=0)))
                eye = (
                    eyeFlower
                    if name == "Blossoms"
                    else unit(np.cross(pts[-1] - origin, pts[len(pts) // 3] - origin))
                )
                E["fruitStudy" if name == "Fruit" else "flowerStudy"] = dict(
                    ranges={name: [[0, len(faces) * 3]]},
                    point=[*q, size * 0.83],
                    az=float(np.arctan2(eye[0], eye[2])) + 0.2,
                    el=float(np.arcsin(eye[1])) * 0.84,
                )
        E["fruitCount" if name == "Fruit" else "bloomCount"] = num
        M[name] = mesh(
            np.asarray(pos), np.asarray(norm), np.asarray(col), np.asarray(faces)
        )


def build(source, dest, key):
    sp = key.split("-")[0]
    _, A, original = read(source / (key + ".glb"))
    D = axis_data(A, sp, key)
    L = leafset(D, A, sp)
    print(key, "leaves", len(L["tip"]), flush=True)
    for lod in (0, 1, 2):
        file = key + ("" if not lod else "-lod" + str(lod)) + ".glb"
        g, M, im = read(source / file)
        E = g["extras"]
        E["revision"] = 11 if sp == "da" else 3
        M["Twigs"] = wood(D, lod, E)
        M["Leaves"], pet = foliage(D, L, lod, E)
        if pet:
            M["Petioles"] = pet
        if sp == "da" and not lod:
            M["AirRoots"] = rootlets(M)
        reproduction(M, E, L, sp, key, lod)
        write(dest / file, g, M, atlas(im, sp, lod))


if __name__ == "__main__":
    for key in sys.argv[3:]:
        build(Path(sys.argv[1]), Path(sys.argv[2]), key)
