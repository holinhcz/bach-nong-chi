"""Flowering trees of Vietnam. Run with Blender 4.3 in background."""

import bpy, sys, json, struct, io, random, math
from math import pi, tau, sin, cos, sqrt, exp
from mathutils import Vector as V
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from collections import defaultdict
from contextlib import contextmanager, nullcontext as blank

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "thu-vien-3d/tep"
names = "su-dai loc-vung muong-hoang-yen ken-hong".split()
Y = V((0, 1, 0))
X = V((1, 0, 0))


def unit(v):
    return v.normalized() if v.length > 1e-10 else Y.copy()


def rad(a):
    return V((cos(a), 0, sin(a)))


def frame(d):
    a = unit(d.cross(X if abs(d.x) < 0.82 else Y))
    return a, d.cross(a)


def mix(a, b, t):
    return a * (1 - t) + b * t


def col(s):
    return V(bytes.fromhex(s))


def choose(cs, t):
    q = min(len(cs) - 1.0001, max(0, t * (len(cs) - 1)))
    i = int(q)
    return mix(col(cs[i]), col(cs[i + 1]), q - i)


def green(t):
    return choose(["236549", "427d36", "6b9b32", "b1c94d", "d6d956"], t)


def dry(t):
    return choose(["75512e", "b08043", "d0aa69", "f3d693"], t)


def atlas():
    # Each quadrant supplies a different vein pattern. White padding isolates the UV islands.
    rng = random.Random(81)
    U = rng.uniform
    image = Image.new("L", (1024, 1024), 255)
    for cell in range(4):
        m = Image.new("L", (1024, 1024), 230)
        draw = ImageDraw.Draw(m)

        def line(nodes, v, w=2):
            draw.line(
                [(int(48 + 928 * x), int(48 + 928 * y)) for x, y in nodes],
                fill=int(v),
                width=w,
                joint="curve",
            )

        if cell == 0:
            # Long splits and lenticels in the bark quadrant.
            for j in range(470 if sp else 148):
                x = U(0.01, 0.99)
                y = U(-0.2, 1)
                q = U(0.018, 0.41)
                f = U(0, tau)
                pts = [
                    (x + 0.005 * sin(t * 0.47 + f) + t * 0.00076, y + q * t / 10)
                    for t in range(11)
                ]
                line(pts, U(160, 212) if sp else U(192, 226), int(U(2, 9)))
                line([(a - 0.004, b) for a, b in pts], U(236, 255), 2)
            for j in range(675):
                x, y = U(0.01, 0.99), U(0.01, 0.99)
                line(
                    [(x, y), (x + U(0.002, 0.024), y + 0.001)],
                    U(146, 253),
                    int(U(1, 6)),
                )
        if cell in (1, 2):
            for side in [-1, 1]:
                for j in range(74):
                    y = (j + U(0, 0.7)) / 74
                    pts = [
                        (
                            0.5 + side * 0.5 * t / 32,
                            y
                            + 0.11 * t / 32
                            + 0.045 * sin(t / 32 * pi)
                            + U(-0.003, 0.003),
                        )
                        for t in range(33)
                    ]
                    line(pts, 199 if j % 5 else 174, 3)
                    line(
                        [(x, y - 0.004) for x, y in pts],
                        245 if j % 5 else 255,
                        2 if j % 5 else 5,
                    )
                if cell == 1:
                    for h in [0.32, 0.445]:
                        pts = [
                            (0.5 + side * h * (0.76 + 0.24 * sin(pi * j / 70)), j / 70)
                            for j in range(71)
                        ]
                        line(pts, 164, 17)
                        line(pts, 253, 9)
            line([(0.5, 0), (0.5, 1)], 164, 30)
            line([(0.5, 0), (0.5, 1)], 255, 17)
            for j in range(280):
                x = U(50, 974)
                y = U(50, 974)
                r = U(0.8, 3.8)
                draw.ellipse((x - r, y - r, x + r, y + r), fill=int(U(142, 243)))
        if cell == 3:
            for j in range(150):
                x = U(-0.56, 0.56)
                z = U(-0.03, 0.035)
                line(
                    [
                        (0.5 + x * (0.65 + 0.35 * j / 24) + z * sin(j * 0.23), j / 24)
                        for j in range(25)
                    ],
                    U(171, 255),
                    int(U(1, 6)),
                )
        image.paste(
            m.filter(ImageFilter.GaussianBlur(0.8)).resize(
                (512, 512), Image.Resampling.LANCZOS
            ),
            (cell % 2 * 512, cell // 2 * 512),
        )
    b = io.BytesIO()
    image.save(b, format="PNG")
    return b.getvalue()


class Part:
    def __init__(self):
        self.p = []
        self.f = []
        self.c = []
        self.uv = []

    def point(self, p, c, uv=(0.0, 0.0)):
        self.p.append(tuple(p))
        self.c.append(tuple(c))
        self.uv.append(uv)

    def join(self, start, n, m, loop=False):
        for j in range(n - 1):
            for i in range(m if loop else m - 1):
                a = start + j * m + i
                b = start + j * m + (i + 1) % m
                self.f.extend([(a, b, a + m), (b, b + m, a + m)])


def tube(tag, pts, r, c, sides=None):
    m = M[tag]
    b = len(m.p)
    k = sides or [7, 4, 3][lod]
    prev = None
    for i, p in enumerate(pts):
        d = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)])
        u, v = frame(d) if prev is None else (unit(prev - d * prev.dot(d)), None)
        v = d.cross(u)
        prev = u
        for j in range(k):
            a = tau * j / k
            cc = c if isinstance(c, V) else c[i]
            m.point(
                p
                + (u * cos(a) + v * sin(a))
                * (r if isinstance(r, (float, int)) else r[i]),
                cc * (0.955 + 0.045 * cos(3 * a + 0.6 * i)),
            )
    m.join(b, len(pts), k, True)
    for j in range(1, k - 1):
        m.f.append((b, b + j + 1, b + j))
        t = b + k * (len(pts) - 1)
        m.f.append((t, t + j, t + j + 1))


def ball(tag, p, d, h, w, c, k=None, rings=None, flute=0):
    k = k or [9, 6, 4][lod]
    rings = rings or [6, 4, 2][lod]
    if lod and tag == B:
        k = min(k, 5 if lod == 1 else 4)
        rings = min(rings, 3 if lod == 1 else 2)
    d = unit(d)
    u, v = frame(d)
    m = M[tag]
    b = len(m.p)
    for i in range(1, rings):
        a = pi * i / rings
        for j in range(k):
            t = j * tau / k
            m.point(
                p
                - d * (cos(a) * h)
                + (u * cos(t) + v * sin(t)) * (w * sin(a) * (1 + flute * cos(5 * t))),
                c * (0.92 - 0.13 * cos(a) + 0.05 * sin(t * 3)),
            )
    m.join(b, rings - 1, k, True)
    s = len(m.p)
    m.point(p - d * h, c * 0.69)
    m.point(p + d * h, c * 1.04)
    for j in range(k):
        z = (j + 1) % k
        t = b + (rings - 2) * k
        m.f.extend([(s, b + z, b + j), (s + 1, t + j, t + z)])


def filament(tag, p, q, width, c, mid=None):
    # Two crossing tapering strips retain a fine silhouette from any azimuth.
    m = M[tag]
    u, v = frame(unit(q - p))
    mid = mid or (p + q) * 0.5
    for a in ((u, v) if not lod else (u,)):
        i = len(m.p)
        m.point(p - a * width, c * 0.8)
        m.point(p + a * width, c * 0.83)
        if not lod:
            m.point(mid - a * width * 0.58, c)
            m.point(mid + a * width * 0.58, c)
            m.f.extend([(i, i + 1, i + 2), (i + 1, i + 3, i + 2)])
            i += 2
        m.point(q, c * 1.1)
        m.f.append((i, i + 1, i + 2))


def strip(tag, rows, cell):
    m = M[tag]
    b = len(m.p)
    n = len(rows)
    k = len(rows[0])
    for i, row in enumerate(rows):
        for j, (p, c) in enumerate(row):
            m.point(
                p,
                c,
                (
                    (cell % 2 + 0.047 + j / (k - 1) * 0.906) / 2,
                    (cell // 2 + 0.047 + i / (n - 1) * 0.906) / 2,
                ),
            )
    m.join(b, n, k)


@contextmanager
def study(name, eye):
    if lod or name in meta:
        yield
        return
    initial = {t: (len(a.f), len(a.p)) for t, a in M.items()}
    yield
    if name in meta:
        return
    verts = []
    ranges = {}
    for t, a in M.items():
        f, p = initial.get(t, (0, 0))
        if len(a.f) > f:
            ranges[t] = [[3 * f, 3 * (len(a.f) - f)]]
            verts.extend(a.p[p:])
    if not verts:
        return
    pts = np.asarray(verts)
    ctr = (pts.max(0) + pts.min(0)) * 0.5
    e = unit(eye)
    meta[name] = dict(
        ranges=ranges,
        az=math.atan2(e.x, e.z),
        el=math.asin(min(1.0, e.y)),
        point=[*ctr, float(np.linalg.norm(pts - ctr, axis=1).max() * 2.08)],
    )


def save(path):
    g = dict(
        asset={"version": "2.0", "generator": "Nông Bách Chí · Cây hoa thân gỗ"},
        scene=0,
        scenes=[{"nodes": []}],
        nodes=[],
        meshes=[],
        materials=[],
        accessors=[],
        bufferViews=[],
        textures=[{"source": 0}],
        extras=meta,
    )
    data = bytearray()

    def block(a):
        start = len(data)
        data.extend(a)
        data.extend(b"\0" * (-len(data) % 4))
        g["bufferViews"].append(dict(buffer=0, byteOffset=start, byteLength=len(a)))
        return len(g["bufferViews"]) - 1

    def acc(x, t, ct):
        a = dict(bufferView=block(x.tobytes()), componentType=ct, count=len(x), type=t)
        if ct == 5121:
            a["normalized"] = True
        if t == "VEC3":
            a.update(min=x.min(0).tolist(), max=x.max(0).tolist())
        g["accessors"].append(a)
        return len(g["accessors"]) - 1

    g["images"] = [dict(bufferView=block(tex), mimeType="image/png")]
    count = 0
    for name, m in M.items():
        if not m.f:
            continue
        p = np.array(m.p, dtype="<f4")
        f = np.array(m.f, dtype="<u4")
        n = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
        size = np.linalg.norm(n, axis=1)
        valid = size > 1.0e-16
        assert np.all(valid), (name, int((~valid).sum()))
        n /= size[:, None]
        flat = f.ravel()
        norm = np.column_stack(
            [np.bincount(flat, np.repeat(x, 3), minlength=len(p)) for x in n.T]
        )
        d = np.linalg.norm(norm, axis=1)
        norm[d < 1e-6] = [0, 1, 0]
        norm /= np.linalg.norm(norm, axis=1)[:, None]
        c = np.clip(np.array(m.c) / 255, 0, 1)
        rgb = np.where(c < 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        colors = np.c_[rgb, np.ones(len(c))]
        attrs = dict(
            POSITION=acc(p, "VEC3", 5126),
            NORMAL=acc(norm.astype("<f4"), "VEC3", 5126),
            COLOR_0=acc(np.rint(colors * 255).astype("u1"), "VEC4", 5121),
            TEXCOORD_0=acc(np.asarray(m.uv, dtype="<f4"), "VEC2", 5126),
        )
        ix = (
            acc(flat.astype("<u2"), "SCALAR", 5123)
            if len(p) < 65536
            else acc(flat, "SCALAR", 5125)
        )
        i = len(g["nodes"])
        g["nodes"].append(dict(mesh=i, name=name))
        g["scenes"][0]["nodes"].append(i)
        g["meshes"].append(
            dict(name=name, primitives=[dict(attributes=attrs, indices=ix, material=i)])
        )
        g["materials"].append(
            dict(
                name=name,
                doubleSided=True,
                pbrMetallicRoughness=dict(
                    baseColorTexture={"index": 0},
                    metallicFactor=0,
                    roughnessFactor=0.48 if name == "Fruit" else 0.81,
                ),
            )
        )
        count += len(f)
    g["buffers"] = [dict(byteLength=len(data))]
    j = json.dumps(g, ensure_ascii=False, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    path.write_bytes(
        struct.pack("<4s4I", b"glTF", 2, 28 + len(j) + len(data), len(j), 0x4E4F534A)
        + j
        + struct.pack("<II", len(data), 0x004E4942)
        + data
    )
    print(path.name, count, len(data), flush=True)


S, T, B, F, L, VN = "Trunk", "Twigs", "Blossoms", "Fruit", "Leaves", "Veins"


def ring(d, k, phase=0):
    u, v = frame(d)
    for i in range(k):
        a = phase + i * tau / k
        yield u * cos(a) + v * sin(a)


def wood(tag, path, r0, r1, base, tip, root=False):
    # A continuous collar, irregular cambium and transported frame through each bend.
    count = len(path) - 1
    radii = [mix(r0, r1, (j / count) ** 0.8) for j in range(count + 1)]
    tones = [mix(base, tip, j / count) for j in range(count + 1)]
    if tag == T:
        p = path[0]
        delta = path[1] - p
        axis = unit(delta)
        step = axis * min(delta.length * 0.8, r0 * 2.45)
        path = [p - axis * r0 * 0.29, p + step * 0.41, p + step, *path[1:]]
        radii = [1.12 * r0, 1.32 * r0, r0, *radii[1:]]
        tones = [base * 0.8, base, base, *tones[1:]]
    elif not root:
        radii[0] *= 1.69
        radii[1] *= 1.34
        radii[2] *= 1.16
    m = M[tag]
    start = len(m.p)
    k = (
        [34, 19, 12]
        if tag == S and not root
        else [15, 9, 6] if r0 > 0.03 else [8, 5, 4]
    )[lod]
    prev = None
    strength = 0.036 if not sp else 0.127 if tag == S else 0.066
    for j, (p, r, tone) in enumerate(zip(path, radii, tones)):
        d = unit(path[min(j + 1, len(path) - 1)] - path[max(j - 1, 0)])
        u = frame(d)[0] if prev is None else unit(prev - d * prev.dot(d))
        v = d.cross(u)
        prev = u
        for i in range(k):
            a = tau * i / k
            ridge = (
                0.61 * sin(5 * a + j * 0.279)
                + 0.37 * sin(9 * a - j * 0.22)
                + 0.26 * cos(14 * a + j * 0.39)
            )
            R = r * (1 + ridge * strength * (1.74 if j < 3 else 1))
            m.point(
                p + R * (u * cos(a) + v * sin(a)),
                tone * (0.97 + 0.115 * ridge),
                (0.023 + 0.452 * i / k, 0.023 + 0.45 * j / (len(path) - 1)),
            )
    m.join(start, len(path), k, True)
    b = start + k * (len(path) - 1)
    for j in range(1, k - 1):
        m.f.extend([(start, start + j + 1, start + j), (b, b + j, b + j + 1)])


palettes = [
    ["133e26", "185c32", "42883c", "8dbb3b", "b9d066"],
    ["0f392e", "1f653c", "5e933a", "98b842", "bd6636"],
    ["134d36", "277439", "6e9d2d", "a9c345", "dfc75a"],
    ["174c32", "2c6b38", "699638", "92ac35", "baa03e"],
]


def blade(p, d, length, c, r, detail):
    side = unit(Y.cross(d))
    up = d.cross(side)
    w = length * [0.168, 0.235, 0.246, 0.234][sp] * U(0.91, 1.1)
    curl = U(0.28, 0.81) if sp == 0 else U(0.18, 0.52)
    twist = U(-0.42, 0.46)
    phase = U(0, tau)

    def at(t, x):
        width = (
            0.016
            + sin(pi * t ** [1.184, 1.284, 0.988, 1.052][sp])
            ** [0.624, 0.687, 0.69, 0.81][sp]
        )
        if sp in [1, 3]:
            width *= 1 + 0.039 * cos(28 * t * pi)
        edge = (
            0.137 * abs(x)
            + 0.073 * x * x
            + x * twist * sin(t * pi)
            + 0.062 * sin(16 * t + phase) * x * x
        )
        return (
            p
            + length
            * (d * t - up * curl * t * t + side * 0.036 * sin(phase) * sin(pi * t))
            + w * width * (side * x + up * edge)
        )

    n = [32 if detail else [16, 12, 8, 10][sp], 7, 4][lod]
    steps = [8 if detail else 4, 2, 2][lod]
    rib = mix(c, col("eedd89"), 0.57)
    rows = []
    for j in range(n + 1):
        t = j / n
        row = []
        for a in range(steps + 1):
            x = 2 * a / steps - 1
            cc = c * (
                0.905
                + 0.18 * t
                - 0.041 * abs(x)
                + 0.046 * sin(t * 44 - abs(x) * 6 + phase)
            )
            row.append((at(t, x), mix(cc, rib, 0.48 if not x else 0)))
        rows.append(row)
    strip(L, rows, 2)
    if not lod and (detail or sp == 0 and young_veins(d)):
        tube(
            VN,
            [at(i / 12, 0) for i in range(13)],
            [r * (0.66 - 0.046 * i) for i in range(13)],
            rib,
            4,
        )
        n = [21, 12, 8, 9][sp]
        for k in (-1, 1):
            for j in range(n):
                b = 0.043 + j * 0.779 / (n - 1)
                pts = [
                    at(
                        b + (0.125 if sp == 0 else 0.164) * (i / 5) ** 0.87,
                        k * 0.899 * i / 5,
                    )
                    + up * r * 0.065
                    for i in range(6)
                ]
                strip(
                    VN,
                    [
                        [
                            (q + d * r * x * (0.206 - 0.031 * i), rib * 0.89)
                            for x in (-1, 1)
                        ]
                        for i, q in enumerate(pts)
                    ],
                    2,
                )


def leaf(p, h, young, old):
    c = choose(palettes[sp], U(0.104, 0.618) + (0.28 if young else 0))
    if old:
        c = mix(c, col("c56827" if sp == 1 else "e5bf35"), U(0.38, 0.83))
    length = (
        [0.324, 0.245, 0.416, 0.317][sp]
        * U(0.78, 1.21)
        * (0.737 if young else 1)
        * (0.833 if not stage else 1)
    )
    d = unit(h + Y * (U(0.14, 0.85) + (0.83 if young else 0)))
    side = unit(Y.cross(d))
    up = d.cross(side)
    detail = "leafStudy" not in meta and not young and not old
    with study("leafStudy", unit(up + Y * 0.39)) if detail else blank():
        if sp < 2:
            r = length * (0.013 if not sp else 0.011)
            q = p + d * length * (0.22 if sp == 0 else 0.16)
            tube(
                T,
                [p, mix(p, q, 0.56) - up * r, q + d * r * 1.04],
                [r * 1.39, r, r * 0.78],
                [c * 0.97, c * 1.2, c * 1.3],
                [6, 4, 3][lod],
            )
            blade(q, d, length, c, r, detail)
        elif sp == 2:
            # Even-pinnate Cassia leaf with paired blades and no terminal leaflet.
            pairs = 4 if young else 5
            v = [
                p + length * (d * t - up * 0.37 * t * t)
                for t in [j / pairs for j in range(pairs + 1)]
            ]
            tube(
                T,
                v,
                [0.0024 - 0.00145 * i / pairs for i in range(pairs + 1)],
                c * 1.2,
                [6, 4, 3][lod],
            )
            for i, z in enumerate(v[1:], 1):
                for k in (-1, 1):
                    e = unit(side * k + d * (0.15 + 0.111 * i) + up * U(-0.09, 0.23))
                    foot = z + e * 0.007
                    tube(
                        T,
                        [z, foot + e * 0.00086],
                        [0.00115, 0.00078],
                        c,
                        [5, 3, 3][lod],
                    )
                    blade(
                        foot,
                        e,
                        length * U(0.264, 0.356),
                        c * U(0.86, 1.15),
                        0.00124,
                        detail,
                    )
        else:
            # Palmate leaflets share the same petiole, the central one being longest.
            q = p + d * length * 0.427
            tube(T, [p, q], [0.00264, 0.00168], c * 1.31, [7, 4, 3][lod])
            for j in range(-2, 3):
                a = 0.609 * j
                e = unit(d * cos(a) + side * sin(a) + up * U(-0.12, 0.14))
                foot = q + e * length * 0.052
                tube(T, [q, foot + e * 0.00124], [0.00164, 0.001], c, [5, 4, 3][lod])
                blade(
                    foot,
                    e,
                    length * (0.601 - 0.089 * abs(j)),
                    c * U(0.89, 1.11),
                    0.00184,
                    detail,
                )


def young_veins(d):
    return abs(d.y) > 0.41


def grow():
    H = [
        [1.33, 3.05, 4.04],
        [1.94, 4.05, 5.18],
        [2.33, 4.91, 6.09],
        [2.18, 4.74, 5.76],
    ][sp][stage]
    R = H * [0.034, 0.032, 0.0215, 0.023][sp] * [0.79, 1, 1.39][stage]
    bark = col(["a39885", "6d4b38", "705640", "705750"][sp])
    tip = col(["9eab59", "907237", "829544", "967558"][sp])
    lean = rad([2.96, 0.43, 2.67][stage] + sp * 1.67)

    # The old bole leans and turns back towards the crown. All branch bases are sweep nodes.
    def axis(t):
        return H * (
            Y * t * [0.469, 0.59, 0.64, 0.641][sp]
            + lean
            * (
                t * t * [0.028, 0.066, 0.169][stage]
                + [0.017, 0.034, 0.011, 0.014][sp] * sin(t * (8 + sp))
            )
            + rad(0.82) * 0.016 * sin(t * 6)
        )

    trunk = [axis(j / 15) for j in range(16)]
    with study("rootStudy", unit(rad(1.21) + Y * 0.37)):
        wood(S, trunk, R, R * 0.406, bark * 0.65, bark)
        for j in range(9 if stage else 6):
            a = j * 2.4 + 0.17 * sin(j * 47)
            out = rad(a)
            v = Y.cross(out)
            base = trunk[1]
            l = R * U(1.91, 3.99)
            side = (-1) ** j
            root = [
                base
                + out * l * t
                + side * v * R * 0.56 * sin(4.5 * t) * t
                + Y
                * (
                    -base.y * (1 - (1 - t) ** 3)
                    + R * (0.13 * sin(4.7 * t) - 0.29 * t**4)
                )
                for t in [k / 10 for k in range(11)]
            ]
            wood(S, root, R * U(0.59, 0.86), R * 0.174, bark * 0.712, bark * 0.88, True)
            if j % 2 == 0:
                q = root[5]
                wood(
                    S,
                    [
                        q,
                        q + R * (0.54 * out + 0.52 * side * v),
                        q + R * (1.09 * out + 1.47 * side * v - Y * 0.39),
                    ],
                    0.332 * R,
                    0.13 * R,
                    bark * 0.73,
                    bark * 0.84,
                    True,
                )
        if stage == 2:
            for i in (2, 5, 8):
                out = rad(i * 2.4)
                ball(
                    S,
                    trunk[i] + out * R * 0.79,
                    out,
                    R * 0.265,
                    R * 0.391,
                    bark * 0.798,
                    flute=0.091,
                )
    if not lod:
        ctr = trunk[2]
        meta["rootStudy"]["point"] = [*ctr, R * 7.8]
    arms = [[4, 7, 8], [5, 10, 12], [5, 10, 12], [4, 9, 11]][sp][stage]
    index = 0
    for i in range(arms):
        top = i == arms - 1
        a = i * 2.4 + U(-0.37, 0.37)
        out = rad(a)
        v = Y.cross(out)
        ratio = i / (arms - 1)
        base = trunk[round(([7, 6, 8, 8][sp]) + (15 - [7, 6, 8, 8][sp]) * ratio)]
        length = (
            H
            * [0.361, 0.41, 0.344, 0.34][sp]
            * (1 - 0.71 * ratio**2.13)
            * U(0.87, 1.13)
        )
        rise = H * (0.117 + ratio * 0.123) * U(0.83, 1.09)
        if sp == 0:
            rise += H * 0.071
        if top:
            rise *= 1.13

        def limb(t):
            return (
                base
                + out * (length * t)
                + v * H * 0.044 * sin(t * 5) * t
                + Y * rise * (t + 0.205 * sin(5.9 * t))
            )

        nodes = [limb(j / 8) for j in range(9)]
        radius = R * (0.53 - 0.186 * ratio)
        wood(T, nodes, radius, radius * 0.422, bark * 0.887, bark * 1.12)
        for j in ([4, 6, 8] if sp == 0 or not stage else [3, 5, 7, 8]):
            side = a + (0 if j == 8 else (-1) ** (j // 2) * U(0.75, 1.71))
            width = H * U(0.094, 0.192)
            lift = H * U(0.052, 0.164)
            z = nodes[j]
            e = rad(side)
            b = Y.cross(e)

            def fork(t):
                return (
                    z
                    + width * (e * t + b * 0.118 * sin(t * 4.87))
                    + Y * lift * (t + 0.142 * sin(t * 5.61))
                )

            paths = [fork(k / 6) for k in range(7)]
            wood(T, paths, radius * 0.478, radius * 0.247, bark, bark * 1.13)
            for k in ([3, 5, 6] if sp != 1 else [2, 4, 5, 6]):
                index += 1
                th = side + k * 2.41 + U(-0.46, 0.46)
                d = rad(th)
                v2 = Y.cross(d)
                L = H * U(0.067, 0.142)
                elev = U(0.26, 0.99) + (0.28 if not sp else 0)

                def twig(t):
                    return paths[k] + L * (
                        d * (t - 0.23 * t * t)
                        + v2 * 0.094 * sin(t * 4.8)
                        + Y * (t * elev + 0.41 * t**3 - 0.22 * sin(t * 3))
                    )

                n = [11, 12, 4, 5][sp]
                sprig = [twig(m / n) for m in range(n + 1)]
                r = max(
                    [0.015, 0.0049, 0.0041, 0.0056][sp],
                    R * [0.154, 0.075, 0.082, 0.089][sp],
                )
                wood(T, sprig, r, r * (0.72 if sp == 0 else 0.42), bark * 1.09, tip)
                for m, q in enumerate(sprig[1:], 1):
                    if sp == 3 and stage == 1 and (index % 3 == 2 or m not in (3, 5)):
                        continue
                    if sp == 2 and m == 1:
                        continue
                    if sp == 0 and m < 3:
                        continue
                    heading = rad(th + 2.4 * m + U(-0.23, 0.23))
                    tangent = unit(q - sprig[m - 1])
                    if abs(heading.dot(tangent)) > 0.58:
                        across = unit(Y.cross(tangent))
                        heading = unit(
                            across * (1 if across.dot(heading) > 0 else -1)
                            + heading * 0.38
                        )
                    leaf(
                        q,
                        heading,
                        m == n and index % 3 != 0,
                        m < 4 and stage == 2 and U(0, 1) < 0.17,
                    )
                if not sp:
                    for m in (1, 2):
                        q = sprig[m]
                        axisD = unit(q - sprig[m - 1])
                        # Raised rings of old petiole scars on the bare sections of frangipani wood.
                        tube(
                            T,
                            [q - axisD * 0.33 * r, q, q + axisD * 0.29 * r],
                            [r * 0.91, r * 1.126, r * 0.91],
                            bark * 0.86,
                            [10, 6, 4][lod],
                        )
                if not stage and index % 4:
                    continue
                mode = (
                    0
                    if not stage or index % 11 == 3
                    else 2 if stage == 2 and index % [8, 4, 4, 4][sp] == 1 else 1
                )
                if sp == 1 and stage and index % 7 == 0:
                    continue
                if sp == 0 and stage and index % 10 == 0:
                    continue
                if sp in (1, 2):
                    p = sprig[n - 2]
                    direction = unit(-Y + rad(th + 1.84) * 0.42)
                else:
                    p = sprig[-1]
                    direction = unit(Y * 0.87 + rad(th) * 0.84)
                terminal(p, direction, index, mode)


def petal(p, d, e, l, w, lift, bottom, edge, R, kind):
    # Waxy, overlapping Plumeria lobes, clawed Cassia petals and reflexed sepals.
    lateral = d.cross(e)
    n, a = (
        [(14, 8), (7, 4), (4, 2)]
        if kind == "wax"
        else [(6, 4), (4, 2), (3, 2)] if kind == "gold" else [(4, 2), (3, 2), (2, 2)]
    )[lod]
    rows = []
    phase = R(0, tau)
    k = R(0.93, 1.08)
    for i in range(n + 1):
        t = i / n
        z = sin(pi * t)
        width = 0.034 + 0.98 * sin(pi * t ** (1.74 if kind == "wax" else 1.56)) ** 0.599
        row = []
        for j in range(a + 1):
            x = j * 2 / a - 1
            slide = x * width
            if kind == "wax":
                slide += 0.556 * t**1.65
                rise = (
                    t * lift
                    + 0.173 * z
                    - 0.244 * t**3
                    + width * (0.133 * x + 0.124 * x * x * z)
                    + 0.033 * sin(8 * t + phase) * x * z
                )
                run = t - 0.119 * x * x * t * t * width
                tint = mix(bottom, edge, min(1.0, t * 1.94) ** 0.79)
            elif kind == "gold":
                run = t + 0.046 * width * t * cos(11 * x + phase)
                rise = (
                    t * lift
                    + 0.276 * x * x * z
                    + 0.057 * sin(9 * x + phase) * t * t
                    + 0.09 * z
                )
                tint = mix(bottom, edge, t**0.87)
            else:
                run = t
                rise = t * lift + 0.25 * z + 0.126 * z * x * x
                tint = mix(bottom, edge, t)
            row.append(
                (
                    p + l * (run * e + rise * d) + w * slide * lateral,
                    tint * (k - 0.042 * x * x),
                )
            )
        rows.append(row)
    strip(B, rows, 3)


def bloom(p, d, R, tint):
    u, v = frame(d)
    # Preserve a full resolution exemplar, even where repeated flowers use smaller grids.
    sample = not lod and "floretStudy" not in meta
    with (
        study("floretStudy", unit(d + u * [0.38, 1.4, 0.51, 0.68][sp]))
        if sample
        else blank()
    ):
        if sp == 0:
            q = p + d * 0.025
            tube(
                B,
                [p, p + d * 0.019, q],
                [0.0031, 0.00255, 0.0045],
                [green(0.34), col("ffe590"), col("fcac18")],
                8,
            )
            for e in ring(d, 5, R(0, 1)):
                petal(
                    q,
                    d,
                    e,
                    R(0.038, 0.048),
                    0.0237,
                    R(0.16, 0.32),
                    col("ffae06"),
                    col("fffefa"),
                    R,
                    "wax",
                )
            ball(B, q, d, 0.0013, 0.00212, col("e88d0d"), 6, 3)
        elif sp == 1:
            # Barringtonia flowers carry a radial brush of long curved stamens.
            ball(B, p, d, 0.0057, 0.0049, col("b33337"), 7, 4)
            for e in ring(d, 4):
                petal(
                    p,
                    d,
                    e,
                    0.0081,
                    0.0039,
                    0.18,
                    col("ae0f37"),
                    col("ff8d94"),
                    R,
                    "sepal",
                )
            count = 106 if sample else [30, 17, 9][lod]
            for j in range(count):
                a = 2.4 * j
                k = sqrt((j + 0.3) / count)
                e = u * cos(a) + v * sin(a)
                end = p + R(0.032, 0.045) * unit(d * (1 - 0.64 * k) + k * e)
                mid = mix(p, end, 0.51) + d * 0.0042 + v * 0.0017 * sin(a)
                color = choose(["a7061d", "ed0b2d", "ff2542", "ff7587"], R(0.17, 0.94))
                if sample:
                    tube(
                        B,
                        [p, mid, end],
                        [0.00041, 0.00023, 0.00016],
                        [col("f9ced4"), color, color * 1.13],
                        4,
                    )
                else:
                    filament(B, p, end, 0.00079, color, mid)
                if sample or not lod and j % 6 == 1:
                    ball(B, end, e, 0.00081, 0.00048, col("ffd697"), 5, 3)
            tube(
                B,
                [p, p + d * 0.039, p + d * 0.046 + v * 0.002],
                0.00037,
                col("fa3654"),
                4,
            )
        elif sp == 2:
            ball(B, p, d, 0.0048, 0.0041, col("d3a50d"), 6, 3)
            for i, e in enumerate(ring(d, 5)):
                petal(
                    p,
                    d,
                    e,
                    R(0.024, 0.031),
                    0.0143,
                    R(0.06, 0.49),
                    col("ee8e05"),
                    tint,
                    R,
                    "gold",
                )
            for j in range(10 if sample else [4, 2, 1][lod]):
                e = u * cos(2.4 * j) + v * sin(2.4 * j)
                length = 0.019 if j < 3 else 0.009
                end = p + length * (d * 0.83 - v * 0.57 + e * 0.34)
                mid = p + length * (d * 0.36 - v * 0.65 + e * 0.24)
                tube(
                    B,
                    [p, mid, end],
                    [0.00071, 0.00053, 0.00039],
                    col("ffbd12"),
                    [5, 3, 3][lod],
                )
                ball(B, end, d, 0.00197, 0.00081, col("96421b"), 6, 3)
        else:
            # A continuous five-lobed, ruffled trumpet with fine radial streaks inside.
            length = R(0.073, 0.094)
            n = [9, 5, 4][lod]
            sides = [25, 15, 10][lod]
            if sample:
                n = 24
                sides = 70
            rows = []
            for j in range(n + 1):
                t = j / n
                row = []
                for i in range(sides + 1):
                    a = tau * i / sides
                    lobe = cos(5 * a)
                    w = (
                        0.0038
                        + 0.012 * t
                        + 0.023 * t**4 * (1 + 0.216 * lobe + 0.064 * cos(20 * a + t))
                    )
                    h = length * (
                        t
                        + 0.071 * lobe * t**5
                        - 0.227 * t**8
                        + 0.023 * sin(16 * a) * t**5
                    )
                    q = p + d * h + (u * cos(a) + v * sin(a)) * w
                    tone = mix(col("ffce5f"), tint, min(1, t * 1.33)) * (
                        0.93 + 0.073 * lobe + 0.059 * sin(24 * a + 2 * t)
                    )
                    if t < 0.76 and lobe < -0.86:
                        tone = mix(tone, col("c4386a"), 0.29)
                    row.append((q, tone))
                rows.append(row)
            strip(B, rows, 3)
            for e in ring(d, 4 if not lod else 0):
                z = p + length * 0.52 * d + e * 0.0042
                tube(B, [p, z], 0.00061, col("fff3ac"), 4)
                ball(B, z, d, 0.00199, 0.00094, col("ffc03a"), 6, 3)
            ball(B, p, d, 0.008, 0.0058, green(0.26), 7, 4)


def bud(p, d, R, tint):
    length = [0.051, 0.017, 0.021, 0.041][sp] * R(0.77, 1.05)
    w = [0.0083, 0.006, 0.0086, 0.009][sp]
    if sp == 1:
        tint = col("bb263a")
    if sp == 2:
        tint = mix(green(0.681), tint, R(0.137, 0.67))
    ball(
        B,
        p + d * length * 0.376,
        d,
        length * 0.56,
        w,
        tint,
        [11, 7, 5][lod],
        [7, 4, 3][lod],
        0.086,
    )
    ball(B, p, d, length * 0.19, w * 0.793, green(0.28), 7, 4)
    for e in ring(d, 4 if sp == 1 else 5):
        if sp in [0, 3] and not lod:
            pts = []
            for j in range(10):
                t = j / 9
                a = t * 2.02
                out = e * cos(a) + d.cross(e) * sin(a)
                pts.append(
                    p
                    + d * length * (0.376 - 0.56 * cos(pi * t))
                    + w * sin(pi * t) * out
                )
            tube(B, pts, 0.000418, col("ffebad" if sp == 0 else "d55688"), 3)
        else:
            filament(
                B,
                p,
                p + e * w + d * length * 0.62,
                0.00281,
                green(0.49),
                p + e * w * 1.08 + d * length * 0.216,
            )


def fruit(p, d, R):
    if sp == 1:
        # Four lightly winged ridges and the persistent calyx at the distal end.
        c = choose(["386327", "87a139", "c78538", "903737"], R(0.12, 0.99))
        u, v = frame(d)
        n = [18, 10, 6][lod]
        rows = []
        for j in range(11):
            t = j / 10
            row = []
            for k in range(n + 1):
                a = tau * k / n
                r = (
                    0.022
                    * (0.25 + 0.77 * sin(pi * t**1.14) ** 0.69)
                    * (1 + 0.105 * cos(4 * a))
                )
                row.append(
                    (
                        p + d * (0.052 * t - 0.003) + r * (u * cos(a) + v * sin(a)),
                        c * (0.88 + 0.11 * cos(4 * a) + 0.11 * t),
                    )
                )
            rows.append(row)
        strip(F, rows, 2)
        ball(F, p, d, 0.007, 0.007, c, 7, 3)
        q = p + d * 0.049
        ball(F, q, d, 0.0045, 0.0064, dry(0.17), 6, 3)
        for e in ring(d, 4):
            filament(F, q, q + e * 0.007 + d * 0.007, 0.00375, dry(0.48))
    elif sp == 0:
        for e in ring(d, 2):
            axis = unit(d * 0.51 + e * 0.81)
            tube(
                F,
                [
                    p + axis * 0.205 * t + Y * 0.042 * t * t
                    for t in [i / 14 for i in range(15)]
                ],
                [0.001 + 0.0153 * sin(pi * i / 14) ** 0.79 for i in range(15)],
                choose(["62712c", "856432", "4c351b"], R(0.16, 0.8)),
                [10, 6, 4][lod],
            )
    else:
        length = R(0.37, 0.584) if sp == 2 else R(0.247, 0.399)
        r = 0.0128 if sp == 2 else 0.0085
        c = (
            choose(["524330", "362116", "211716"], R(0.09, 0.89))
            if sp == 2
            else choose(["4f7026", "879238", "926036"], R(0.16, 0.96))
        )
        n = [42, 16, 8][lod]
        tube(
            F,
            [
                p + length * (mix(d, -Y, t * 0.46) * t + X * 0.032 * sin(t * 5))
                for t in [i / n for i in range(n + 1)]
            ],
            [
                r * (min(1, 0.14 + min(i, n - i) * 0.39)) * (0.97 + 0.041 * cos(pi * i))
                for i in range(n + 1)
            ],
            c,
            [10, 6, 4][lod],
        )


def terminal(p, d, i, mode):
    R = random.Random(47094 + i * 821 + sp * 39 + stage).uniform
    tag = F if mode == 2 else B
    if sp == 3 and mode == 2:
        d = unit(rad(i * 2.4) * 0.26 - Y)
    droop = sp in [1, 2] or mode == 2 and sp == 3
    length = [0.215, 0.114, 0.129, 0.093][sp] * R(0.72, 1.08)
    if not mode:
        length *= 0.75
    q = p + d * length
    radius = [0.0061, 0.0028, 0.0035, 0.0043][sp]
    tube(
        T,
        [p, mix(p, q, 0.555) + Y * length * 0.082, q],
        [radius * 1.32, radius, radius * 0.87],
        green(0.29),
    )
    meta[["budCount", "bloomCount", "fruitCount"][mode]] += 1
    u, v = frame(d)
    eye = unit(rad(0.63) + Y * 0.135) if droop else unit(d + u * 0.61)
    if mode == 2 and sp == 0:
        eye = unit(v + d * 0.19)
    if mode == 2 and sp == 3:
        eye = unit(rad(i * 2.4 + pi * 0.5) + Y * 0.09)
    if not mode:
        eye = unit(0.39 * d + v)
    tint = choose(
        [
            ["fff0b9", "fffefe"],
            ["ab1331", "ee1740"],
            ["ffbb04", "fff037"],
            ["c52c6a", "ef639c", "ff95bb", "ffb9ce"],
        ][sp],
        R(0.15, 0.95),
    )
    with study(["budStudy", "sprayStudy", "fruitStudy"][mode], eye):
        if not mode:
            bud(q, d, R, tint)
        elif mode == 2 and sp != 1:
            fruit(q, d, R)
        elif droop:
            n = 5 if mode == 2 else (18 if sp == 1 else 16)
            size = R(0.38, 0.617) if sp == 1 else R(0.332, 0.518)
            path = [
                q + size * (mix(d, -Y, 0.85) * t + 0.031 * sin(5 * t) * X)
                for t in [j / n for j in range(n + 1)]
            ]
            tube(
                tag,
                path,
                [0.00229 - 0.00121 * j / n for j in range(n + 1)],
                green(0.289),
                [6, 4, 3][lod],
            )
            for j in range(n):
                e = rad(j * 2.4 + i * 1.17)
                out = unit(e * 0.83 - Y * (1.47 if mode == 2 else R(0.17, 0.83)))
                z = path[j + 1]
                end = z + out * (0.018 if sp == 1 else 0.041)
                tube(tag, [z, end], [0.00119, 0.00101], green(0.59), [5, 3, 3][lod])
                if mode == 2:
                    fruit(end, out, R)
                elif j >= n - 2:
                    bud(end, out, R, tint)
                else:
                    bloom(end, out, R, tint)
        else:
            n = 13 if sp == 3 else 9
            for j in range(n):
                a = j * 2.4
                e = u * cos(a) + v * sin(a)
                axis = unit(d + e * (j / n) * 1.71)
                base = q + axis * R(0.042, 0.087)
                tube(B, [q, base], [0.0025, 0.00193], green(0.42), [6, 4, 3][lod])
                if j in (4, 7):
                    bud(base, axis, R, tint)
                else:
                    bloom(base, axis, R, tint)


def run(s, age):
    global M, U, meta, lod, sp, stage, tex
    stage = age
    sp = s
    tex = atlas()
    for lod in range(3):
        M = defaultdict(Part)
        U = random.Random(156292 + sp * 55 + stage).uniform
        meta = dict(bloomCount=0, fruitCount=0, budCount=0, revision=1, lod=lod)
        name = names[sp] + "-" + ["non", "no", "gia"][stage]
        grow()

        for m in M.values():
            m.p = [(x, max(-0.009, y * 0.13) if y < 0 else y, z) for x, y, z in m.p]
        pos = np.concatenate([np.asarray(m.p) for m in M.values() if m.p])
        meta.update(
            height=float(pos[:, 1].max()),
            depth=float(max(0.0, -pos[:, 1].min())),
            span=float(np.ptp(pos, axis=0).max()),
            ground=float(
                np.linalg.norm(
                    pos[pos[:, 1] < meta_height(pos)][:, [0, 2]], axis=1
                ).max()
            ),
        )
        save(OUT / (name + ("" if not lod else "-lod" + str(lod)) + ".glb"))


def meta_height(pos):
    return 0.06 * pos[:, 1].max()


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else names
    for i in args:
        for a in range(3):
            run(names.index(i), a)
