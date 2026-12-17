from pathlib import Path
from math import sin, cos, pi, tau
import struct, io, json, sys, random
import numpy as np
from PIL import Image, ImageDraw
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
    g["images"][0].update(bufferView=block(b.getvalue()), mimeType="image/png")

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
    head = json.dumps(g, default=lambda val: val.item(), separators=(",", ":")).encode()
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
    juvenile = key == "si-non"
    median = 0.079 if juvenile else (0.103 if key == "si-om-da" else 0.108)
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
            shift = at(P[j], t) - P[i][0]
            P[i] += shift * np.linspace(1, 0, len(P[i]))[:, None] ** 2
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
        copies = (2 if juvenile else 6) + int(rng.random() < 0.44)
        fwd = unit(P[i][-1] - P[i][0])
        u, v = frame(fwd)
        phase = rng.uniform(0, tau)
        for k in range(copies):
            t = 0.19 + 0.7 * (k + rng.uniform(0.16, 0.83)) / copies
            start = at(P[i], t)
            angle = phase + 2.4 * k
            h = u * cos(angle) + v * sin(angle)
            span = median * rng.uniform(1.9, 3.85)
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
            r = min(r, 0.003 if juvenile else 0.0052)
        if i in links:
            j, t = links[i]
            limit = float(at(size(j), t))
            r = min(limit * (0.51 + 0.12 * sin(i * 3.9)), max(r, 0.002))
        elif len(p) == 4:
            r = min(r, 0.0034 if juvenile else 0.0052)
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
            r = np.r_[r[0], r[0] * 1.3, r[0] * 0.96, r[1:]]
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


def plate(sp, j):
    # Nine laminae per species, with species-specific marginal profiles and venation.
    H, W = 680, 340
    rng = np.random.default_rng(j + 310)
    v, u = np.mgrid[:H, :W].astype("f")
    t = np.clip((v - 12) / (H - 24), 0, 1)
    x = (u - W * 0.5) / (W * 0.381)
    b = sp == "si"
    oil = sp == "bang"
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
        213
        + 7 * np.tanh(xp * 29)
        + 49 * rib
        + 42 * branch
        + 20 * fine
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
        tile = plate(sp, j) if lod != 2 else None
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
    w = length0 * rng.uniform(0.225, 0.278, (n, 1)) * (1 if sp == "cho" else 1.105)
    tip = start + petdir * length0 * rng.uniform(0.154, 0.223, (n, 1))
    # Match the palette to the nearby authored shoots, with softer copper flushes.
    old = A["Petioles"][0]["POSITION"].reshape(-1, 6, 3)[:, :3].mean(1)
    oi = cKDTree(old).query(start)[1]
    pigment = A["Leaves"][0]["COLOR_0"].reshape(-1, 15, 4)[oi, 7, :3].astype(float)
    pigment = pigment * rng.uniform(0.82, 1.13, (n, 1))
    leafAge = rng.random(n)
    pigment[juvenile] = 0.52 * pigment[juvenile] + 0.48 * np.array(
        [99, 95, 14] if sp == "si" else [112, 63, 18]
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
                pts.append(q + median * 1.34 * side * (x + z * (t - 0.5) * 0.86))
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


def study(pts, eye, ranges, scale=1.12):
    p = pts.reshape(-1, 3)
    eye = unit(eye)
    u, v = frame(eye)
    c = (p.max(0) + p.min(0)) * 0.5
    span = max(2 * abs((p - c) @ u).max(), 2 * abs((p - c) @ v).max(), 0.001) * scale
    return dict(
        point=[*c, float(span)],
        az=float(np.arctan2(eye[0], eye[2])),
        el=float(np.arcsin(eye[1])),
        ranges=ranges,
    )


def grid(R, S, closed=False):
    f = []
    for j in range(R - 1):
        for i in range(S if closed else S - 1):
            a = j * S + i
            b = j * S + (i + 1) % S
            f.extend([[a, b, b + S], [a, b + S, a + S]])
    return np.array(f)


def surface(p, c, closed=False, uv=None):
    # N independent grids with smooth normals, no seams along interior edges.
    N, R, S, _ = p.shape
    across = (
        (np.roll(p, -1, 2) - np.roll(p, 1, 2)) if closed else np.gradient(p, axis=2)
    )
    normals = unit(np.cross(across, np.gradient(p, axis=1)))
    return mesh(
        p,
        normals,
        np.broadcast_to(c, p.shape),
        repeat_faces(grid(R, S, closed), N, R * S),
        uv,
    )


def lathe(p, d, height, radius, profile, color, sides, flutes=0):
    u, v = frame(d)
    a = np.arange(sides) * tau / sides
    rays = u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None]
    rays *= 1 + flutes * np.cos(a * 6)[None, :, None]
    P = np.stack(
        [
            p[:, None] + d[:, None] * height[:, None] * z + rays * radius[:, None] * r
            for z, r in profile
        ],
        axis=1,
    )
    return surface(P, color, True)


def count(M):
    return M[1].size


def segment(path, width, c, sides, closed=True):
    N, R, _ = path.shape
    t = unit(np.gradient(path, axis=1))
    u = frame(t[:, 0])[0]
    U = []
    for j in range(R):
        u = unit(u - (u * t[:, j]).sum(1, keepdims=True) * t[:, j])
        U.append(u)
    u = np.stack(U, 1)
    v = np.cross(t, u)
    a = np.arange(sides) * tau / sides
    normal = (
        u[:, :, None] * np.cos(a)[None, None, :, None]
        + v[:, :, None] * np.sin(a)[None, None, :, None]
    )
    x = path[:, :, None] + width[:, :, None, None] * normal
    faces = grid(R, sides, True).tolist()
    if closed:
        end = (R - 1) * sides
        for j in range(1, sides - 1):
            faces.extend([[0, j + 1, j], [end, end + j, end + j + 1]])
    return mesh(
        x,
        normal,
        np.broadcast_to(
            c[:, None, None] * np.linspace(0.82, 1.11, R)[None, :, None, None], x.shape
        ),
        repeat_faces(faces, N, R * sides),
    )


def add_roots(M, key):
    rng = np.random.default_rng(154)
    for name in (["AirRoots", "Roots"] if key == "si-om-da" else ["AirRoots"]):
        if name not in M:
            continue
        v = M[name][0]["POSITION"]
        paths = []
        sizes = []
        cols = []
        if name == "Roots":
            import igl

            rock, faces = M["Stone"]
            stone = rock["POSITION"].astype(float)
        for ix in components(M[name]):
            if name == "AirRoots":
                if len(ix) != 45:
                    continue
                mat = v[ix].reshape(9, 5, 3).astype(float)
                axis = mat.mean(1)
                for j in range(rng.integers(1, 4)):
                    k = rng.integers(1, 6)
                    a = rng.random() * tau
                    u = np.array([cos(a), 0, sin(a)])
                    w = length(mat[k, 0] - axis[k])[0]
                    spread = rng.uniform(0.045, 0.155)
                    H = rng.uniform(0.35, 0.88) * (axis[k, 1] - axis[-1, 1])
                    paths.append(
                        [
                            axis[k]
                            - Y * H * t
                            + u
                            * (spread * (1 - np.exp(-8 * t)) + 0.028 * sin(13 * t) * t)
                            + np.cross(Y, u) * 0.032 * sin(t * 5)
                            for t in np.linspace(0, 1, 11)
                        ]
                    )
                    sizes.append(np.linspace(0.46 * w, 0.0011, 11))
                    cols.append(np.array([62, 36, 17]) * rng.uniform(0.71, 1.38))
            else:
                if len(ix) != 319:
                    continue
                axis = v[ix].reshape(29, 11, 3)[:, :10].mean(1)
                for j in range(5):
                    k = 5 + j * 3
                    q = axis[k : k + 10].astype(float)
                    side = unit(np.cross(Y, q))
                    sign = (-1) ** j
                    p = (
                        q
                        + side
                        * sign
                        * (
                            np.linspace(0, 0.48, 10)
                            + 0.092 * np.sin(np.arange(10) * 1.34)
                        )[:, None]
                    )
                    _, f, surf = igl.point_mesh_squared_distance(
                        p, stone, faces.astype(np.int64)
                    )
                    path = (
                        surf
                        + unit(surf - [0.23, 0.86, 0])
                        * np.linspace(0.014, 0.003, 10)[:, None]
                    )
                    path[0] = q[0]
                    paths.append(path)
                    sizes.append(np.linspace(0.034, 0.003, 10))
                    cols.append([53, 34, 17])
        B, F = segment(np.array(paths), np.array(sizes), np.array(cols), 5)
        if "TEXCOORD_0" in M[name][0]:
            B["TEXCOORD_0"] = np.tile([0.77, 0.42], (len(B["POSITION"]), 1))
        M[name] = combine(M[name], (B, F))


def figs(M, L, E, lod, key):
    if key == "si-non":
        return
    loc = L["start"]
    idx = np.where(L["order"] == 2)[0]
    closest = idx[loc[idx, 2].argmax()]
    rng = np.random.default_rng(152)
    idx = np.r_[
        closest,
        rng.choice(
            idx[idx != closest], 139 if key == "si-co-thu" else 119, replace=False
        ),
    ]
    p = np.repeat(loc[idx], 2, axis=0)
    n = len(p)
    a = np.tile([-1.0, 1.0], len(idx))[:, None]
    u = np.repeat(L["out"][idx], 2, axis=0)
    d = unit(u * 0.42 + a * unit(np.cross(Y, u)) * 0.86 - Y * 0.56)
    r = rng.uniform(0.0052, 0.0084, (n, 1))
    r[:2] = [[0.0072], [0.0067]]
    f = np.repeat(L["f"][idx], 2, axis=0)
    d = unit(d - 0.8 * f * (f * d).sum(1, keepdims=True))
    q = p + d * (r * 0.84 + 0.0036)
    c = np.array(
        [[121, 12, 4], [164, 48, 6], [110, 108, 14], [75, 10, 5], [68, 89, 10]]
    )[rng.integers(0, 5, n)]
    c[:2] = [[135, 19, 5], [159, 79, 9]]
    h = r * 2.06
    profile = [
        (-0.035, 0.04),
        (0.07, 0.46),
        (0.19, 0.79),
        (0.36, 0.957),
        (0.53, 1),
        (0.71, 0.936),
        (0.85, 0.75),
        (0.943, 0.47),
        (0.989, 0.242),
        (1, 0.148),
        (0.967, 0.102),
        (0.962, 0.006),
    ]
    if lod:
        profile = [
            profile[i]
            for i in ([0, 2, 4, 5, 7, 9, 11] if lod == 1 else [0, 3, 5, 8, 11])
        ]
    shade = np.array([0.60 + 0.46 * sin(t * 2.69) for t, _ in profile])
    color = c[:, None, None, :] * shade[None, :, None, None]
    color[:, -1] = [32, 5, 1]
    if not lod:
        color[:, -2] = [48, 9, 2]
        color[:, -3] *= 1.39
    body = lathe(q, d, h, r, profile, color, [24, 11, 6][lod])
    stalk = tubes(
        p,
        q + d * r * 0.51,
        0.00022,
        0.00091,
        np.tile([71, 78, 12], (n, 1)),
        [5, 4, 3][lod],
    )
    M["Fruit"] = combine(stalk, body)
    E.update(fruitCount=n, fruitDiameterMM=round(float(np.median(r) * 2000), 2))
    if not lod:
        eye = unit(d[0] * 0.76 + d[1] * 0.32 + np.cross(d[0], d[1]) * 1.65)
        E["fruitStudy"] = study(
            np.vstack(
                [p[:2], body[0]["POSITION"].reshape(n, -1, 3)[:2].reshape(-1, 3)]
            ),
            eye,
            dict(
                Fruit=[[0, count(stalk) * 2 // n], [count(stalk), count(body) * 2 // n]]
            ),
            1.31,
        )


def si(M, E, A, im, lod, key, state):
    if not state:
        D = axis_data(A, "si", key)
        state.extend([D, leafset(D, A, "si")])
    D, L = state
    M["Twigs"] = wood(D, lod, E)
    M["Leaves"], pet = foliage(D, L, lod, E)
    if pet:
        M["Petioles"] = pet
    if not lod:
        add_roots(M, key)
    figs(M, L, E, lod, key)
    return atlas(im, "si", lod)


def append(base, part):
    return combine(base, part) if base else part


def flowers(base, E, o, d, r, pigment, red, lod=0, first=0):
    # Arrays of centres, local axes and radii in metres. Preserve these at each LOD.
    rng = np.random.default_rng(761)
    n = len(o)
    u, v = frame(d)
    ranges = []

    def insert(m):
        nonlocal base
        step = count(m) // n
        ranges.append([(count(base) if base else 0) + first * step, step])
        base = append(base, m)

    pnum = 5 if red else 6
    # Keep the banner aligned with the upper edge even for inclined inflorescences.
    ang = np.arange(pnum)[None, :, None] * tau / pnum + rng.uniform(
        -0.12, 0.12, (n, pnum, 1)
    )
    ang += (
        np.arctan2(v[:, 1], u[:, 1])[:, None, None]
        if red
        else rng.uniform(-pi, pi, (n, 1, 1))
    )
    outward = u[:, None] * np.cos(ang) + v[:, None] * np.sin(ang)
    tangent = np.cross(d[:, None], outward)
    banner = (np.arange(pnum) == 0)[None, :, None] * red
    curve = rng.uniform(-0.11, 0.12, (n, pnum, 1)) + 0.11
    C = np.broadcast_to(pigment[:, None], (n, pnum, 3))
    phase = rng.uniform(0, tau, (n, pnum, 1))
    wave = 0.067 if red else 0.121
    # Same profile stations on each petal. Taper the claw under the coloured fan.
    rows = (
        (
            [0, 0.20, 0.39, 0.56, 0.73, 0.89, 1.0]
            if red
            else [0, 0.22, 0.43, 0.66, 0.86, 1.0]
        )
        if not lod
        else ([0, 0.4, 0.78, 1.0] if lod == 1 else [0, 1.0])
    )
    lanes = (
        (
            [-1, -0.76, -0.53, -0.26, 0, 0.26, 0.53, 0.76, 1]
            if red
            else np.linspace(-1, 1, 9)
        )
        if not lod
        else ([-1, 0, 1] if lod == 1 else [-1, 1])
    )
    factor = rng.uniform(0.90, 1.05, (n, pnum, 1))
    P = []
    colors = []
    for t in rows:
        pp = []
        cc = []
        width = 0.018 + (0.424 if red else 0.405) * sin(pi * (t**1.92) * 0.953) ** 0.87
        if lod == 2:
            width = 0.365 if t else 0.048
        for x in lanes:
            w = x * width
            radial = (
                t - 0.216 * x * x * t**3 + wave * 0.34 * np.sin(10 * x + phase) * t**2
            )
            height = (
                0.078 * sin(pi * t)
                + curve * t
                + 0.14 * x * x * t
                + 0.053 * np.sin(4 * t + phase) * x
                + 0.55 * banner * t**1.31
            )
            height += (
                wave
                * (
                    np.sin(11 * x + phase + 0.9 * t)
                    + 0.39 * np.sin(17 * x - 1.8 * phase)
                )
                * t**1.54
            )
            side = w + 0.07 * np.sin(phase) * t * t
            coord = outward * radial * factor + tangent * side + d[:, None] * height
            pp.append(o[:, None] + r[:, None] * coord)
            flare = np.exp(-(((t - 0.32) / 0.24) ** 2))
            tone = C * (0.82 + 0.27 * t + 0.072 * np.sin(10 * x + phase + 0.9 * t))
            if red:
                tone = tone * (1 - 0.32 * flare) + np.array([248, 74, 5]) * 0.32 * flare
                # Gold and ivory central streak, with irregular scarlet splashes integral to the surface.
                motif = np.clip((0.83 - 0.29 * t - abs(x)) * 4, 0, 1) * np.clip(
                    (t - 0.21) * 4, 0, 1
                )
                splash = (
                    np.sin(phase * 4 + 22 * x - 23 * t)
                    + np.cos(14 * x + phase + 31 * t)
                    > 0.74
                )
                gold = (
                    np.array([246, 128, 10]) * (1 - t) + np.array([252, 238, 171]) * t
                )
                tone = tone * (1 - banner * motif) + banner * motif * np.where(
                    splash, [147, 9, 3], gold
                )
            else:
                tone = tone * (0.65 + 0.38 * t) + np.array([39, 13, 29]) * t
            cc.append(tone)
        P.append(np.stack(pp, 2))
        colors.append(np.stack(cc, 2))
    P = np.stack(P, 2).reshape(n * pnum, len(rows), len(lanes), 3)
    colors = np.stack(colors, 2).reshape(P.shape)
    insert(surface(P, colors))
    if lod:
        return base
    # Slender curved filaments and individual anthers.
    k = 10 if red else 17
    alpha = np.arange(k)[None, :, None] * 2.39996 + ang[:, :1]
    side = np.cos(alpha) * u[:, None] + np.sin(alpha) * v[:, None]
    size = (
        rng.uniform(0.39, 0.72, (n, k, 1))
        if red
        else rng.uniform(0.19, 0.40, (n, k, 1))
    )
    spread = (
        rng.uniform(0.13, 0.37, (n, k, 1))
        if red
        else rng.uniform(0.058, 0.184, (n, k, 1))
    )
    end = o[:, None] + r[:, None] * (side * spread + d[:, None] * size)
    start = o[:, None] + side * r[:, None] * 0.023 - d[:, None] * r[:, None] * 0.04
    mid = (start + end) * 0.5 - side * r[:, None] * 0.062
    w = unit(np.cross(side, d[:, None])) * r[:, None] * (0.015 if red else 0.012)
    line = np.stack(
        [
            start - w,
            start + w,
            mid - 0.78 * w,
            mid + 0.78 * w,
            end - 0.56 * w,
            end + 0.56 * w,
        ],
        2,
    ).reshape(-1, 3, 2, 3)
    insert(
        surface(
            line,
            np.array(
                [[176, 54, 9], [235, 116, 12], [250, 207, 60]]
                if red
                else [[166, 57, 12], [236, 142, 19], [252, 211, 56]]
            )[None, :, None],
        )
    )
    a = unit(end - mid) * r[:, None] * 0.034
    m = unit(np.cross(a, w)) * r[:, None] * 0.023
    pts = np.stack([end - a, end - w * 2, end + m, end + w * 2, end - m, end + a], 2)
    nf = unit(pts - end[:, :, None])
    insert(
        mesh(
            pts,
            nf,
            np.broadcast_to([220, 115, 6] if red else [243, 156, 9], pts.shape),
            repeat_faces(
                [
                    [0, 2, 1],
                    [0, 3, 2],
                    [0, 4, 3],
                    [0, 1, 4],
                    [1, 2, 5],
                    [2, 3, 5],
                    [3, 4, 5],
                    [4, 1, 5],
                ],
                n * k,
                6,
            ),
        )
    )
    heart = lathe(
        o - d * r * 0.09,
        d,
        r * 0.27,
        r * 0.108,
        [(0, 0.11), (0.26, 0.82), (0.56, 1), (0.92, 0.61), (1, 0.025)],
        np.array([201, 104, 9]),
        8,
    )
    insert(heart)
    sample = P.reshape(n, -1, 3)[first]
    E["floretStudy"] = study(
        sample,
        d[first] + u[first] * 0.24 + v[first] * 0.18,
        dict(Blossoms=ranges),
        1.11,
    )
    E["bloomCount"] = n
    from scipy.spatial.distance import pdist

    E["flowerMedianCM"] = round(
        float(np.median([pdist(q).max() for q in P.reshape(n, -1, 3)])) * 100, 2
    )
    return base


def find_joint(A, E, sp):
    # Select one true bifurcation. Save element indices instead of cloning it for the viewer.
    W, F = A["Twigs"]
    a = W["POSITION"].astype(float)
    axes = []
    interval = []
    for ix in components(A["Twigs"]):
        if sp == "bang":
            if len(ix) not in (8, 15):
                continue
            p = a[ix].reshape(-1, 4 if len(ix) == 8 else 5, 3)[:, :-1].mean(1)
        else:
            p = a[ix[:-1]].reshape(-1, 3 if len(ix) == 16 else 4, 3).mean(1)
        axes.append(p)
        interval.append(ix)
    near = cKDTree([p[0] for p in axes])
    samples = []
    for j, p in enumerate(axes):
        for b in range(1, len(p) - 1):
            for k in near.query_ball_point(p[b], 0.0005):
                if k == j:
                    continue
                eye = np.cross(unit(p[b + 1] - p[b - 1]), unit(axes[k][1] - p[b]))
                samples.append((float(length(eye)[0]), j, k, b, eye))
    if samples:
        _, j, k, b, eye = max(samples, key=lambda s: s[0])
        ranges = []
        for t in [j, k]:
            f = np.flatnonzero(np.isin(F[:, 0], interval[t]))
            assert f[-1] - f[0] + 1 == len(f)
            ranges.append([int(f[0]) * 3, len(f) * 3])
        r = length(a[interval[j][0]] - axes[j][0])[0]
        span = max(0.082, r * 19)
        E["jointStudy"] = dict(
            point=[*axes[j][b], span],
            az=float(np.arctan2(eye[0], eye[2])),
            el=float(np.arcsin(unit(eye)[1])),
            ranges=dict(Twigs=ranges),
        )


def compact(M, mask):
    a, f = M
    idx, inv = np.unique(f[mask], return_inverse=True)
    return {k: v[idx] for k, v in a.items()}, inv.reshape(-1, 3)


def tile_bloom():
    x, y = np.meshgrid(np.linspace(-1, 1, 340), np.linspace(-1, 1, 680))
    t = np.arctan2(y, x)
    d = np.hypot(x, y)
    a = (t + pi / 6) % (pi / 3) - pi / 6
    r = 0.96 - 0.19 * (a * 1.9) ** 2 + 0.029 * np.sin(t * 41) + 0.03 * np.sin(t * 27)
    mask = (d < r) & ((abs(a) < np.minimum(0.52, 0.17 + 0.68 * d)) | (d < 0.19))
    c = 159 + d * 69 + 17 * np.sin(18 * a + d * 3) + 19 * np.cos(28 * a)
    rgb = np.stack([c, c, c], 2)
    rgb[d < 0.155 + 0.043 * np.sin(14 * t)] = [250, 178, 12]
    return Image.fromarray(np.clip(np.dstack((rgb, 255 * mask)), 0, 255).astype("u1"))


def panicle_data(A):
    a, f = A["Blossoms"]
    P = a["POSITION"].astype(float)
    # Six consecutive fans per flower, each beginning with the same four triangles.
    ix = np.arange(len(f) - 73)
    for j, face in enumerate([[0, 1, 2], [0, 2, 3], [1, 4, 2], [2, 10, 3]]):
        ix = ix[np.all(f[ix + j] - f[ix, :1] == face, axis=1)]
    for j in range(1, 6):
        ix = ix[f[ix + 10 * j, 0] == f[ix, 0] + 11 * j]
    ix = ix[f[ix + 53, 1] == f[ix, 0] + 65]
    ix = ix[f[ix + 51, 0] == f[ix, 0] + 55]
    idx = f[ix, 0]
    o = P[idx]
    d = unit(o - P[idx[:, None] - np.arange(8, 5, -1)].mean(1))
    radii = length(P[idx + 7] - o) * 0.822
    c = a["COLOR_0"][idx + 2, :3].astype(float) / 0.78
    mask = np.ones(len(f), bool)
    mask[ix[:, None] + np.arange(74)] = False
    base = compact(A["Blossoms"], mask)
    # An inflorescence always starts with a five-ring axis. First cluster retained for inspection.
    stop = np.flatnonzero(np.diff(idx) > 116)[0] + 1
    end = idx[stop] - 28
    firstn = int((f[:, 0] < end).sum() - 74 * stop)
    return base, stop, firstn, o, d, radii, c, idx


def capsules(M, A, E, lod):
    a, f = A["Twigs"]
    P = a["POSITION"]
    tips = np.array(
        [P[ix[4:7]].mean(0) for ix in components(A["Twigs"]) if len(ix) == 8]
    )
    blossom = A["Blossoms"][0]["POSITION"]
    free = cKDTree(blossom).query(tips)[0]
    order = np.argsort(-free)
    starts = [order[0]]
    for j in order[1:]:
        if np.min(length(tips[starts] - tips[j])) > 0.59:
            starts.append(j)
        if len(starts) == 28:
            break
    p = tips[starts]
    d = unit(Y * 0.94 + unit(p - [0, 4, 0]) * 0.52)
    n = len(p)
    q = p + d * 0.184
    axis = tubes(p, q, 0.00168, 0.00104, np.tile([75, 45, 10], (n, 1)), [6, 4, 3][lod])
    u, v = frame(d)
    ang = np.arange(n * 3)[:, None] * 2.4
    side = np.repeat(u, 3, 0) * np.cos(ang) + np.repeat(v, 3, 0) * np.sin(ang)
    z = np.repeat(d, 3, 0)
    origin = np.repeat(p, 3, 0) + z * np.tile([0.043, 0.094, 0.138], n)[:, None]
    forward = unit(side * 0.82 + z)
    foot = origin + forward * 0.063
    branches = tubes(
        origin,
        foot + forward * 0.004,
        0.00127,
        0.00089,
        np.tile([67, 39, 8], (n * 3, 1)),
        [4, 3, 3][lod],
    )
    h = 0.024 + 0.005 * np.cos(ang)
    r = h * 0.389
    green = np.arange(n * 3)[:, None] % 3 == 1
    color = np.where(green, [78.0, 86, 14], [73, 35, 9])[:, None, None, :]
    shell = lathe(
        foot,
        forward,
        h,
        r,
        (
            [
                (0, 0.053),
                (0.11, 0.66),
                (0.42, 1),
                (0.66, 0.93),
                (0.87, 0.57),
                (1, 0.013),
            ]
            if not lod
            else [(0, 0.05), (0.48, 1), (1, 0.04)]
        ),
        color,
        [24, 12, 6][lod],
        0.12,
    )
    # Pigmented grooves where the six valves separate.
    C = shell[0]["COLOR_0"].reshape(n * 3, -1, [24, 12, 6][lod], 4)
    if lod < 2:
        C[:, :, 2 if not lod else 1 :: 4 if not lod else 2, :3] *= 0.45
    parts = [axis, branches, shell]
    if not lod:
        # Reflexed six-pointed calyx retained below each seed capsule.
        up, ac = frame(forward)
        R = (
            up[:, None] * np.cos(np.arange(6) * pi / 3)[None, :, None]
            + ac[:, None] * np.sin(np.arange(6) * pi / 3)[None, :, None]
        )
        S = np.cross(forward[:, None], R)
        b = foot[:, None]
        size = r[:, None]
        mid = b + size * (R * 0.78 - forward[:, None] * 0.06)
        X = np.stack(
            [
                b + size * R * 0.12,
                mid - S * size * 0.35,
                mid + S * size * 0.35,
                b + size * (R * 1.19 - forward[:, None] * 0.39),
            ],
            2,
        )
        parts.append(
            mesh(
                X,
                np.broadcast_to(-forward[:, None, None], X.shape),
                np.broadcast_to([63, 42, 9], X.shape),
                repeat_faces([[0, 1, 2], [1, 3, 2]], n * 3 * 6, 4),
            )
        )
    M["Fruit"] = None
    rr = []
    for x in parts:
        offset = count(M["Fruit"]) if M["Fruit"] else 0
        rr.append([offset, count(x) // n])
        M["Fruit"] = append(M["Fruit"], x)
    E["fruitCount"] = n * 3
    if not lod:
        E["fruitStudy"] = study(
            np.vstack([p[0], q[0], foot[:3] + h[:3] * forward[:3]]),
            [0.26, 0.19, 1],
            dict(Fruit=rr),
            1.24,
        )


def bang(M, E, A, im, lod, key, state):
    if not state:
        state.extend(panicle_data(A))
    base, stop, firstn, o, d, r, c, idx = state
    assert len(o) == E["flowers"]
    atlas0 = im.resize((2040, 2040), Image.Resampling.BILINEAR)
    if lod == 0:
        find_joint(A, E, "bang")
    if not lod:
        M["Blossoms"] = flowers(base, E, o, d, r, c, False, 0)
        ranges = [[0, 3 * firstn]] + [
            [s, total * int(stop)]
            for s, total in E["floretStudy"]["ranges"]["Blossoms"]
        ]
        pts = base[0]["POSITION"][np.unique(base[1][:firstn])]
        E["flowerStudy"] = study(pts, [0.49, 0.29, 1], dict(Blossoms=ranges), 1.53)
    else:
        # One cutout for each individual flower, with the same stem and position at both game distances.
        u, v = frame(d)
        n = len(o)
        m = np.stack([o + r * (i * u + j * v) for j in [-1, 1] for i in [-1, 1]], 1)
        uv = np.array(
            [
                [(1700 + 10) / 2040, 1370 / 2040],
                [2030 / 2040, 1370 / 2040],
                [1710 / 2040, 2030 / 2040],
                [2030 / 2040, 2030 / 2040],
            ]
        )
        petals = mesh(
            m,
            np.broadcast_to(unit(d + Y * 0.38)[:, None], m.shape),
            np.broadcast_to(c[:, None], m.shape),
            repeat_faces([[0, 1, 2], [2, 1, 3]], n, 4),
            np.tile(uv, (n, 1)),
        )
        stems = A["Blossoms"][0]["POSITION"][idx[:, None] - np.arange(8, 5, -1)].mean(1)
        first = idx[np.r_[True, np.diff(idx) > 116]]
        assert len(first) == E["panicles"]
        p = A["Blossoms"][0]["POSITION"]
        a = p[first[:, None] - np.arange(28, 25, -1)].mean(1)
        b = p[first[:, None] - np.arange(12, 9, -1)].mean(1)
        x = np.vstack([a, stems])
        y = np.vstack([b, o])
        width = np.repeat([0.0032, 0.00155], [len(a), n])[:, None]
        side = frame(unit(y - x))[0] * width
        xy = np.stack([x - side, x + side, y], 1)
        rod = mesh(
            xy,
            np.broadcast_to(Y, xy.shape),
            np.broadcast_to([67, 51, 10], xy.shape),
            repeat_faces([[0, 1, 2]], len(xy), 3),
            np.tile([0.24, 0.2], (len(xy) * 3, 1)),
        )
        M["Blossoms"] = combine(rod, petals)
    E["bloomCount"] = len(o)
    capsules(M, A, E, lod)
    if lod < 2:
        # Use the collision-screened original stem positions, curl blades about the midrib.
        a, f = A["Leaves"]
        p = a["POSITION"].reshape(-1, 7, 2, 3).astype(float)
        n = len(p)
        rng = np.random.default_rng(320)
        tile = rng.integers(0, 6, n)
        tile[rng.random(n) < 0.08] = 6
        C = a["COLOR_0"].reshape(-1, 7, 2, 4)[:, 3, :, :3].mean(1)
        mid = p.mean(2)
        vec = unit(p[:, 3, 1] - p[:, 3, 0])
        l = length(mid[:, -1] - mid[:, 0])
        up = unit(np.cross(mid[:, -1] - mid[:, 0], vec))
        # Ensure the petiole exits the twig even when the old blade was nearly parallel.
        twig = A["Twigs"]
        v = twig[0]["POSITION"]
        parts = np.array(
            [
                v[ix].reshape(2, 4, 3)[:, :3].mean(1)
                for ix in components(twig)
                if len(ix) == 8
            ]
        )
        targets = np.vstack(
            [
                parts[:, 0] * (1 - t) + parts[:, 1] * t
                for t in [0.096, 0.334, 0.572, 0.81]
            ]
        )
        nearest = cKDTree(targets).query(mid[:, 0])[1] % len(parts)
        tangent = unit(parts[nearest, 1] - parts[nearest, 0])
        out = mid[:, 1] - mid[:, 0]
        perp = out - tangent * (tangent * out).sum(1, keepdims=True)
        shift = np.maximum(0.0068 - length(perp), 0) * unit(perp)
        mid[:, 1] += shift
        width = l * rng.uniform(0.174, 0.207, (n, 1))
        twist = rng.uniform(-0.54, 0.54, (n, 1))
        fold = rng.uniform(0.06, 0.25, (n, 1))
        pts = []
        uv = []
        pig = []
        N = []
        rows = (
            [
                (0, 0.51),
                (0.199, 1.04),
                (0.455, 1.21),
                (0.71, 1.17),
                (0.899, 0.843),
                (1, 0.25),
            ]
            if not lod
            else [(0, 0.65), (0.46, 1.25), (1, 0.74)]
        )
        cols = [-1, 0, 1] if not lod else [-1, 1]
        for t, w in rows:
            q = mid[:, 1] * (1 - t) + mid[:, -1] * t + up * l * 0.063 * sin(pi * t)
            angle = twist * (t - 0.5)
            B = vec * np.cos(angle) + up * np.sin(angle)
            U = up * np.cos(angle) - vec * np.sin(angle)
            for x in cols:
                pts.append(q + width * (x * w * B - abs(x) * fold * U * sin(pi * t)))
                N.append(
                    unit(
                        U
                        + 0.32 * x * B
                        + (t - 0.5) * unit(mid[:, -1] - mid[:, 1]) * 0.22
                    )
                )
                uv.append(uv_at(tile, x * w, t) + [0.5, 0])
                pig.append(C * (0.82 + 0.23 * t + 0.065 * (1 - abs(x))))
        X = np.stack(pts, 1)
        blade = mesh(
            X,
            np.stack(N, 1),
            np.stack(pig, 1),
            repeat_faces(grid(len(rows), len(cols)), n, X.shape[1]),
            np.stack(uv, 1),
        )
        if not lod:
            pet = tubes(
                mid[:, 0], mid[:, 1], 0.00133, 0.00079, np.tile([68, 71, 11], (n, 1)), 4
            )
            i = int(
                np.argmin(
                    abs(C[:, 1] - 64) + 0.52 * abs(C[:, 0] - 32) + 12 * (tile >= 6)
                )
            )
            eye = unit(N[7][i])
            pts0 = np.vstack([mid[i, 0], X[i, 1::3]])
            E["leafStudy"] = study(
                pts0,
                eye,
                dict(
                    Leaves=[[i * (count(blade) // n), count(blade) // n]],
                    Petioles=[[36 * i, 36]],
                ),
                1.36,
            )
        else:
            V = np.stack(
                [mid[:, 0] - vec * 0.0015, mid[:, 0] + vec * 0.0015, mid[:, 1]], 1
            )
            pet = mesh(
                V,
                np.broadcast_to(up[:, None], V.shape),
                np.broadcast_to([75, 71, 15], V.shape),
                repeat_faces([[0, 1, 2]], n, 3),
            )
        M.update(Leaves=blade, Petioles=pet)
        E.update(
            individualLeaves=n,
            bladeMedianCM=round(
                float(np.median(length(mid[:, -1] - mid[:, 1])) * 100), 2
            ),
        )
        for j in range(7):
            atlas0.paste(plate("bang", j), (1020 + 340 * (j % 3), 680 * (j // 3)))
    else:
        # Place one bent, cut-out spray along each original leafy shoot.
        arr = A["Twigs"]
        p = arr[0]["POSITION"]
        axes = np.array(
            [
                p[ix].reshape(2, 4, 3)[:, :3].mean(1)
                for ix in components(arr)
                if len(ix) == 8
            ]
        )
        n = len(axes)
        d0 = unit(axes[:, 1] - axes[:, 0])
        u, v = frame(d0)
        az = np.arange(n)[:, None] * 2.4
        side = u * np.cos(az) + v * np.sin(az)
        pts = []
        uv = []
        N = []
        C = []
        tiles = np.arange(n) % 8
        for t in [0, 0.5, 1]:
            q = axes[:, 0] * (1 - t) + axes[:, 1] * t + d0 * t * 0.151
            for j in [-1, 1]:
                pts.append(q + 0.196 * j * side + Y * 0.057 * sin(pi * t))
                uv.append(uv_at(tiles, j * 1.235, t) + [0.5, 0])
                N.append(unit(Y + side * j * 0.35 + d0 * 0.66))
                C.append(np.array([30, 65, 9]) * (0.68 + 0.45 * t + 0.22 * np.sin(az)))
        M["Leaves"] = mesh(
            np.stack(pts, 1),
            np.stack(N, 1),
            np.stack(C, 1),
            repeat_faces(grid(3, 2), n, 6),
            np.stack(uv, 1),
        )
        leaf = atlas(im, "bang", 2).resize((2040, 2040))
        atlas0.paste(leaf.crop((0, 0, 1020, 2040)), (1020, 0))
        E.update(sprays=n, individualLeaves=0)
    if lod:
        atlas0.paste(tile_bloom(), (1700, 1360))
    return atlas0 if not lod else atlas0.resize((1020, 1020), Image.Resampling.LANCZOS)


def pinnate(im, lod):
    atlas0 = im.resize((2040, 2040), Image.Resampling.BILINEAR)
    for k in range(4):
        # Four independent masks of doubly pinnate foliage. Trace each leaflet about its own axis.
        r = random.Random(828 + k).uniform
        tile = Image.new("RGBA", (1020, 2040), (213, 213, 213, 0))
        draw = ImageDraw.Draw(tile)

        def line(x, y, c, w):
            draw.line([tuple(v) for v in (x, y)], fill=(c, c, c, 255), width=w)

        def pos(t):
            return np.array([510 + sin(pi * t) * sin(4 * t + k) * 24, 14 + t * 1980])

        n = 18 + k
        for i in range(n):
            t = 0.09 + 0.882 * i / (n - 1)
            for side in (-1, 1):
                origin = pos(t + r(-0.004, 0.004))
                width = (0.87 + 0.12 * sin(4 * t) - 0.54 * t**6) * r(0.89, 1.04)
                dx = side * 462 * width
                vec = np.array([dx, r(16, 67) + 34 * t])
                length1 = np.linalg.norm(vec)

                def at_t(f):
                    return (
                        origin
                        + vec * f
                        + np.array([0, 14 * sin(pi * f + k * 0.56) * f])
                    )

                m = int(11 + width * 7 + r(-1, 2))
                for j in range(m):
                    h = (j + 0.46) / m
                    for sign in [-1, 1]:
                        if k == 3 and r(0, 1) < 0.049:
                            continue
                        P = at_t(h + r(-0.013, 0.013))
                        l = r(37, 51) * (0.92 + 0.12 * sin(pi * h) - 0.35 * h**5)
                        direction = unit(np.array([side * r(0.18, 0.51), float(sign)]))
                        tangent = np.array([-direction[1], direction[0]])
                        c = int(r(165, 229))
                        w = 0.41 * length1 / m
                        for edge in [-1, 1]:
                            outline = [P, P + direction * l]
                            for a in np.linspace(0.97, 0.03, 12):
                                outline.append(
                                    P
                                    + direction * l * a
                                    + tangent
                                    * (
                                        edge * w * sin(pi * a**1.22) ** 0.48
                                        + 0.08 * a * w
                                    )
                                )
                            draw.polygon(
                                [tuple(v) for v in outline],
                                fill=tuple([c + edge * 12] * 3 + [255]),
                            )
                        line(P, P + direction * l * 0.65, 225, 2)
                for j in range(11):
                    line(at_t(j / 11), at_t((j + 1) / 11), 187, 5 if j < 6 else 3)
        for j in range(100):
            line(pos(j / 100), pos((j + 1) / 100), 213, max(4, 12 - j // 11))
        atlas0.paste(
            tile.resize((510, 1020), Image.Resampling.LANCZOS),
            (510 * (k % 2), 1020 * (k // 2)),
        )
    return (
        atlas0
        if not lod
        else atlas0.resize(
            (1530, 1530) if lod == 1 else (1020, 1020), Image.Resampling.LANCZOS
        )
    )


def stem_axes(A, p):
    # Enter normal to the cap, then arc into the outgoing ray.
    w = [A[k][0] for k in ("Twigs", "Boughs", "Trunk")]
    x = np.vstack([a["POSITION"] for a in w])
    n = np.vstack([a["NORMAL"] for a in w])
    delta, ids = cKDTree(x).query(p)
    return unit(n[ids].astype(float))


def leader(A, p, q, width, shade, lod):
    n = len(p)
    u = unit(q - p)
    axis = stem_axes(A, p)
    path = np.stack(
        [
            p - axis * width * 0.45,
            p + axis * width * 0.26,
            p + u * width * 2.36 + axis * width * 0.61,
            p + (q - p) * 0.52 + Y * width * 1.86,
            q,
        ],
        1,
    )
    sizes = width * np.array([0.081, 0.535, 1.0, 0.71, 0.255])
    if lod == 2:
        v = frame(u)[0] * width
        X = np.stack([p - v, p + v, q], 1)
        return (
            mesh(
                X,
                np.broadcast_to(Y, X.shape),
                np.broadcast_to(np.array(shade), X.shape),
                repeat_faces([[0, 1, 2]], n, 3),
            ),
            path,
        )
    return (
        segment(
            path,
            np.broadcast_to(sizes, (n, 5)),
            np.tile(shade, (n, 1)),
            6 if not lod else 3,
        ),
        path,
    )


def fern(M, E, A, im, lod, key):
    rng = np.random.default_rng(42)
    old = A["Leaves"][0]
    buds = old["POSITION"].reshape(-1, 18, 3)[:, 1].astype(float)
    _, ii = np.unique(np.round(buds, 4), axis=0, return_index=True)
    p = buds[ii]
    n = len(p)
    young = key == "phuong-non"
    reps = 2 if young else 4
    q = np.repeat(p, reps, axis=0)
    angle = (
        np.repeat(rng.uniform(0, tau, (n, 1)), reps, axis=0)
        + np.tile(np.arange(reps), n)[:, None] * 2.4
    )
    outward = unit((q - q.mean(0)) * [1, 0, 1])
    d = unit(
        np.c_[np.cos(angle), rng.uniform(-0.42, 0.94, (len(q), 1)), np.sin(angle)]
        + outward * 0.46
    )
    tip = q + d * rng.uniform(0.17, 0.41, (len(q), 1)) * (0.65 if young else 1.0)
    rods, path = leader(A, q, tip, 0.0039 if young else 0.0069, [65, 46, 14], lod)
    M["Twigs"] = combine(A["Twigs"] if not lod else M["Twigs"], rods)
    N = len(q)
    R = 5 if not young else 4
    j = np.tile(np.arange(R), N)[:, None]
    k = N * R
    alpha = np.repeat(angle, R, 0) + j * 2.4 + rng.uniform(-0.35, 0.35, (k, 1))
    # Insert leaves at successive nodes along each added shoot, keeping all origins at all three distances.
    f = (j + 0.34) / (R + 0.14)
    start = (
        np.repeat(path[:, 2], R, 0)
        + np.repeat(path[:, 3] - path[:, 2], R, 0) * np.minimum(2 * f, 1)
        + np.repeat(path[:, 4] - path[:, 3], R, 0) * np.maximum(2 * f - 1, 0)
    )
    pitch = rng.uniform(-0.38, 0.396, (k, 1)) + 0.56 * f**2
    vec = unit(np.c_[np.cos(alpha), pitch, np.sin(alpha)] + np.repeat(d, R, 0) * 0.41)
    B = unit(np.cross(Y, vec))
    up = unit(np.cross(vec, B))
    l = (
        (0.289 if young else 0.436)
        * rng.uniform(0.81, 1.16, (k, 1))
        * (1 - 0.16 * f**5)
    )
    w = l * rng.uniform(0.208, 0.268, (k, 1))
    # Shoots at adjacent branch tips often flush together. Work in crown
    # coordinates and reuse the same age distribution at each mesh resolution.
    light = rng.uniform(0.90, 1.08, (k, 1))
    season = np.random.default_rng(737 + n)
    pos = (p - p.mean(0)) / np.maximum(np.ptp(p, axis=0), 0.01)
    phase = season.uniform(0, tau, 9)
    waves = unit(season.normal(size=(9, 3))) * np.linspace(8, 28, 9)[:, None]
    patch = np.sin(pos @ waves.T + phase).sum(1, keepdims=True)
    patch = (patch - patch.mean()) / max(patch.std(), 0.01)
    # A shoot carries a succession of ages, with the tender leaf at the end.
    flush = 0.48 + 0.26 * patch + 0.24 * pos[:, 1:2] + (0.11 if young else 0)
    shoot = np.repeat(flush, reps, axis=0) + season.normal(0, 0.115, (N, 1))
    age = np.repeat(shoot, R, axis=0) + 0.42 * (f - 0.43)
    age += season.normal(0, 0.05, (k, 1))
    # Linear RGB, from blue-green interior leaves to yellow-green new growth.
    stops = [0.04, 0.32, 0.53, 0.73, 0.94, 1.19]
    palette = np.array([
        [6, 48, 23], [8, 68, 18], [19, 80, 8],
        [51, 110, 8], [111, 153, 13], [161, 161, 23],
    ])
    pigment = np.column_stack([
        np.interp(age[:, 0], stops, channel) for channel in palette.T
    ])
    # A few older basal leaflets turn olive and gold, especially below the crown.
    old_shoot = season.random((N, 1)) < (0.045 if young else 0.095)
    fading = np.repeat(old_shoot, R, axis=0) * np.clip((0.49 - f) * 2.55, 0, 1)
    ochre = np.array([142, 94, 10]) * season.uniform(0.72, 1.14, (k, 1))
    pigment = (pigment * (1 - fading) + ochre * fading) * light
    edge = season.uniform(-0.11, 0.11, (k, 1))

    tile = rng.integers(0, 4, k)
    bend = rng.uniform(0.09, 0.29, (k, 1))
    roll = rng.uniform(-0.56, 0.56, (k, 1))
    twist = rng.uniform(-0.55, 0.55, (k, 1))
    P = []
    C = []
    uv = []
    normals = []
    rows = (
        [0, 0.078, 0.23, 0.4, 0.58, 0.76, 0.91, 1]
        if not lod
        else [0, 0.21, 0.58, 1] if lod == 1 else [0, 0.54, 1]
    )
    cols = [-1, -0.43, 0, 0.43, 1] if not lod else ([-1, 0, 1] if lod == 1 else [-1, 1])
    for t in rows:
        a = roll + twist * t
        u = B * np.cos(a) + up * np.sin(a)
        v = up * np.cos(a) - B * np.sin(a)
        mid = start + l * (vec * t + up * (0.073 * sin(pi * t) - bend * t * t))
        for side in cols:
            P.append(
                mid
                + w
                * (
                    side * u
                    - v * 0.28 * side**2 * sin(pi * t)
                    + vec * abs(side) * 0.07 * sin(pi * t)
                )
            )
            # Lighter distal pinnae with a small difference between both sides.
            gradient = np.array([0.72 + 0.52 * t, 0.87 + 0.22 * t, 1.10 - 0.26 * t])
            C.append(pigment * gradient * (0.97 + edge * side + 0.064 * abs(side)))
            uv.append(
                np.column_stack(
                    [
                        ((tile % 2) + 0.5 + side * 0.484) * 0.25,
                        ((tile // 2) + 0.007 + t * 0.985) * 0.5,
                    ]
                )
            )
            normals.append(unit(v + u * 0.39 * side + Y * 0.27 + vec * (t - 0.4) * 0.5))
    X = np.stack(P, 1)
    size = X.shape[1]
    M["Leaves"] = mesh(
        X,
        np.stack(normals, 1),
        np.stack(C, 1),
        repeat_faces(grid(len(rows), len(cols)), k, size),
        np.stack(uv, 1),
    )
    E.update(
        leafVertices=size,
        compoundLeaves=k,
        bladeMedianCM=round(float(np.median(l) * 100), 3),
    )
    if not lod:
        i = int(
            np.argmin(
                abs(l[:, 0] - (0.28 if young else 0.425)) + abs(roll[:, 0]) * 0.036
            )
        )
        total = count(M["Leaves"]) // k
        E["leafStudy"] = study(
            X[i], normals[17][i], dict(Leaves=[[total * i, total]]), 1.08
        )
        find_joint(A, E, "phuong")
        if "jointStudy" not in E:
            # Show a real bough and its attached secondary shoot.
            W, F = A["Twigs"]
            shoots = components(A["Twigs"])
            j = max(
                range(len(shoots)),
                key=lambda h: length(
                    W["POSITION"][shoots[h][-1]] - W["POSITION"][shoots[h][0]]
                )[0],
            )
            twig = shoots[j]
            x = W["POSITION"][twig[: 3 if len(twig) == 16 else 4]].mean(0)
            h, G = A["Boughs"]
            bough = min(
                components(A["Boughs"]),
                key=lambda ix: length(h["POSITION"][ix] - x).min(),
            )

            def clip(f, ix):
                m = np.flatnonzero(np.isin(f[:, 0], ix))
                return [[int(m[0]) * 3, len(m) * 3]]

            eye = unit(np.cross(W["POSITION"][twig[-1]] - x, Y) + Y * 0.13)
            E["jointStudy"] = dict(
                point=[*x, 0.234],
                az=float(np.arctan2(eye[0], eye[2])),
                el=float(np.arcsin(eye[1])),
                ranges=dict(Twigs=clip(F, twig), Boughs=clip(G, bough)),
            )
    return pinnate(im, lod)


def pods(M, E, A, lod):
    P = A["Fruit"][0]["POSITION"].reshape(-1, 98, 3).astype(float)
    n = len(P)
    p = P[:, 90]
    u = unit(P[:, 97] - p)
    a = unit(P[:, 42] - P[:, 45])
    b = unit(np.cross(u, a))
    a = unit(np.cross(b, u))
    size = np.clip(length(P[:, 97] - p) * 0.56, 0.31, 0.55)
    R, S = [(42, 14), (19, 8), (9, 5)][lod]
    ang = np.arange(S) * tau / S
    rays = (
        np.cos(ang)[None, :, None] * a[:, None]
        + 0.29 * np.sin(ang)[None, :, None] * b[:, None]
    )
    P = []
    C = []
    pigment = A["Fruit"][0]["COLOR_0"].reshape(n, 98, 4)[:, 41, :3].astype(float)
    for t in np.linspace(0, 1, R):
        x = p + size * (u * t + a * 0.058 * sin(pi * t) + b * 0.035 * t**2)
        width = np.interp(
            t, [0, 0.035, 0.12, 0.79, 0.93, 1], [0.017, 0.13, 0.88, 1, 0.76, 0.044]
        )
        seam = abs(np.cos(ang)) ** 20
        swell = 1 + 0.21 * np.sin(87 * t + ang) * np.sin(ang) ** 2 + 0.1 * seam
        P.append(
            x[:, None] + size[:, None] * rays * width * 0.052 * swell[None, :, None]
        )
        C.append(
            pigment[:, None]
            * (0.83 + 0.075 * sin(87 * t) + 0.52 * seam + 0.057 * np.cos(ang * 3))[
                None, :, None
            ]
        )
    X = np.stack(P, 1)
    pod = surface(X, np.stack(C, 1), True)
    stem, _ = leader(
        A, p, p + u * size * 0.102 + a * 0.016 * size, 0.0026, [67, 37, 8], lod
    )
    M["Fruit"] = combine(stem, pod)
    E.update(fruitCount=n, podMedianCM=round(float(np.median(size) * 100), 2))
    if not lod:
        E["fruitStudy"] = study(
            X[0],
            b[0] + 0.31 * a[0],
            dict(Fruit=[[0, count(stem) // n], [count(stem), count(pod) // n]]),
            1.18,
        )


def scarlet(M, E, A, lod):
    v = A["Blossoms"][0]["POSITION"].astype(float).reshape(-1, 545, 3)
    p = v[:, :4].mean(1)
    q = v[:, 4:8].mean(1) + Y * 0.105
    main, path = leader(A, p, q, 0.0051, [77, 44, 7], lod)
    n = len(p)
    k = 17
    rng = np.random.default_rng(512)
    j = np.tile(np.arange(k), n)[:, None]
    a = j * 2.4 + np.repeat(rng.uniform(0, tau, (n, 1)), k, 0)
    axis = np.repeat(unit(q - p), k, 0)
    u, w = frame(axis)
    side = np.cos(a) * u + np.sin(a) * w
    t = 0.05 + 0.92 * j / k
    start = np.repeat(path[:, 3], k, 0) * (1 - t) + np.repeat(q, k, 0) * t
    d = unit(side + axis * (0.44 + t * 0.39))
    o = start + d * rng.uniform(0.125, 0.197, (n * k, 1))
    face = unit(d * 0.87 + Y * 0.61 + axis * 0.12)
    size = rng.uniform(0.042, 0.055, (n * k, 1))
    pigment = np.array(
        [[187, 9, 3], [203, 17, 3], [174, 6, 4], [223, 22, 4], [154, 5, 3]]
    )[rng.integers(0, 5, n * k)]
    if lod == 2:
        xyz = np.stack([start - u * 0.002, start + u * 0.002, o], 1)
        stems = mesh(
            xyz,
            np.broadcast_to(Y, xyz.shape),
            np.broadcast_to([81, 41, 10], xyz.shape),
            repeat_faces([[0, 1, 2]], n * k, 3),
        )
    else:
        stems = tubes(
            start,
            o + d * 0.0004,
            0.00149,
            0.00097,
            np.tile([79, 36, 9], (n * k, 1)),
            4 if not lod else 3,
        )
    parts = [main, stems]
    if not lod:
        ids = np.arange(n * 2) // 2 * k + np.arange(n * 2) % 2 * 8
        root = start[ids]
        budaxis = unit(-side[ids] + axis[ids] * 0.92)
        bud = root + budaxis * 0.123
        parts.append(
            tubes(
                root,
                bud + budaxis * 0.002,
                0.0016,
                0.00118,
                np.tile([76, 42, 9], (n * 2, 1)),
                4,
            )
        )
        parts.append(
            lathe(
                bud,
                budaxis,
                np.full((n * 2, 1), 0.029),
                np.full((n * 2, 1), 0.009),
                [(0, 0.045), (0.24, 0.84), (0.49, 1), (0.8, 0.64), (1, 0.026)],
                np.array(
                    [
                        [53, 69, 6],
                        [76, 83, 9],
                        [123, 59, 12],
                        [175, 18, 6],
                        [202, 41, 15],
                    ]
                )[None, :, None],
                10,
                0.06,
            )
        )
    base = None
    rr = []
    for m in parts:
        rr.append([count(base) if base else 0, count(m) // n])
        base = append(base, m)
    M["Blossoms"] = flowers(base, E, o, face, size, pigment, True, lod)
    if not lod:
        rr.extend(
            [
                [offset, total * k]
                for offset, total in E["floretStudy"]["ranges"]["Blossoms"]
            ]
        )
        E["flowerStudy"] = study(
            np.vstack([p[0], o[:k]]), [0.38, 0.59, 1], dict(Blossoms=rr), 1.47
        )
    E.update(bloomCount=n * k, flowers=n * k, clustersInBloom=n)


def phuong(M, E, A, im, lod, key, state):
    target = fern(M, E, A, im, lod, key)
    if key != "phuong-non":
        pods(M, E, A, lod)
    if key == "phuong-do":
        scarlet(M, E, A, lod)
    E["pods"] = E.get("fruitCount", 0)
    return target


def build(source, dest, key):
    state = []
    sp = key.split("-")[0]
    _, A, _ = read(source / (key + ".glb"))
    for lod in range(3):
        name = key + ("" if not lod else "-lod" + str(lod)) + ".glb"
        g, M, im = read(source / name)
        E = g["extras"]
        E.update(revision=2 if sp == "phuong" else 3, lod=lod)
        im = globals()[sp](M, E, A, im, lod, key, state)
        if sp == "bang":
            for mat in g["materials"]:
                if mat["name"] == "Leaves":
                    mat.update(alphaMode="MASK", alphaCutoff=0.32)
        write(dest / name, g, M, im)


if __name__ == "__main__":
    for key in sys.argv[3:]:
        build(Path(sys.argv[1]), Path(sys.argv[2]), key)
