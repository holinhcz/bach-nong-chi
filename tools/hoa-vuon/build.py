"""Vietnamese village garden flowers. Run with Blender 4.3 in background."""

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
names = "cam-tu-mai dua-can mai-van-phuc hong-que danh-danh chuoi-ngoc nguyet-que muoi-gio-kep".split()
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
            for j in range(150):
                x = U(0, 1)
                y = U(0, 1)
                line(
                    [(x, y), (x + U(-0.004, 0.004), min(1, y + U(0.03, 0.65)))],
                    U(161, 249),
                    int(U(1, 6)),
                )
            for x in [0.16, 0.33, 0.54 if sp == 0 else 0.5, 0.67, 0.84]:
                line([(x, 0), (x, 1)], 253, 27 if 0.48 < x < 0.55 else 4)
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
        asset={"version": "2.0", "generator": "Nông Bách Chí · Hoa sân vườn"},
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


palette = [
    ["154230", "296c31", "63a03d", "b6cc4d"],
    ["154336", "287141", "68a339", "bbd95c"],
    ["103b2d", "216033", "4b9138", "b3cd57"],
    ["14382d", "2e662e", "55933a", "a2c750"],
    ["11382a", "136034", "3f9037", "a8c855"],
    ["225426", "478538", "76b231", "cbd951"],
    ["10372a", "1c5932", "398233", "a4cb41"],
    ["16623e", "3f8939", "85b535", "d4db58"],
]


def blade(p, d, length, color, r):
    # Width, shoulder position, edge teeth and bending vary independently.
    side = unit(Y.cross(d))
    normal = d.cross(side)
    w = (
        length
        * [0.14, 0.216, 0.163, 0.306, 0.25, 0.295, 0.254, 0.12][sp]
        * U(0.88, 1.09)
    )
    bend = U(0.23, 0.55)
    roll = U(-0.44, 0.44)
    phase = U(0, tau)

    def at(t, x):
        shape = (
            sin(pi * t ** [0.91, 1.19, 0.96, 0.954, 1.18, 1.11, 1.13, 1][sp])
            ** [0.69, 0.57, 0.77, 0.76, 0.67, 0.61, 0.67, 0.7][sp]
        )
        k = w * (0.019 + shape)
        if sp in [3, 5]:
            k *= 1 + (0.087 if sp == 3 else 0.069) * (
                min(t * 3, 1) if sp == 3 else max(0, 2 * t - 1)
            ) * cos((28 if sp == 3 else 18) * pi * t)
        margin = (
            0.122 * abs(x)
            + x * x * (0.115 + 0.075 * sin(14 * t + phase))
            + x * roll * sin(t * pi)
        )
        return (
            p
            + length
            * (d * t - normal * bend * t**2 + side * 0.039 * sin(pi * t) * cos(phase))
            + k * (side * x + normal * margin)
        )

    n = [28 if sp == 3 else 18 if sp == 5 else 16, 8, 5][lod]
    a = [6, 4, 2][lod]
    ribs = 7 if sp in (1, 4) else 5
    light = mix(
        color, col("f6ef9d" if sp != 1 else "fff7ca"), 0.72 if sp == 1 else 0.43
    )
    rows = []
    for j in range(n + 1):
        row = []
        t = j / n
        for i in range(a + 1):
            x = 2 * i / a - 1
            tone = color * (
                0.93
                + 0.12 * t
                - 0.056 * abs(x)
                + 0.043 * cos((t - 0.19 * abs(x) ** 1.46) * tau * ribs)
            )
            if x == 0:
                tone = mix(tone, light, 0.34)
            row.append((at(t, x), tone))
        rows.append(row)
    strip(L, rows, 2)
    if not lod:
        tube(
            VN,
            [at(i / 9, 0) for i in range(10)],
            [r * (0.7 - i * 0.064) for i in range(10)],
            light,
            4,
        )
        for j in range(ribs):
            b = 0.059 + 0.734 * j / (ribs - 1)
            for k in (-1, 1):
                pts = [
                    at(b + 0.177 * (i / 4) ** 0.86, k * 0.88 * i / 4)
                    + normal * r * 0.035
                    for i in range(5)
                ]
                strip(
                    VN,
                    [
                        [
                            (z + side * r * 0.26 * (1 - 0.21 * i) * a, light * 0.94)
                            for a in (-1, 1)
                        ]
                        for i, z in enumerate(pts)
                    ],
                    2,
                )


def foliage(p, d, young, old=False):
    length = (
        [0.028, 0.063, 0.083, 0.098, 0.121, 0.064, 0.157, 0.025][sp]
        * U(0.79, 1.21)
        * (0.73 if young else 1)
    )
    c = choose(palette[sp], U(0.14, 0.64) + young * 0.25)
    if sp == 3 and young:
        c = mix(c, col("a1442c"), U(0.36, 0.83))
    if old:
        c = mix(c, dry(U(0.42, 0.79)), 0.53)
    h = unit(d + Y * U(0.21, 0.76) * (1.8 if young else 1))
    side = unit(Y.cross(h))
    up = h.cross(side)
    with study("leafStudy", unit(up + 0.31 * Y)) if not young and not old else blank():
        if sp == 7:
            # Fleshy, almost cylindrical Portulaca foliage borne directly on the stem.
            for a in (-0.34, 0.37):
                e = unit(h + side * a + up * U(-0.18, 0.41))
                end = p + length * e
                tube(
                    L,
                    [
                        p,
                        p + e * length * 0.47,
                        p + e * length * 0.83 + up * 0.001,
                        end + up * 0.0011,
                    ],
                    [0.00068, 0.00147, 0.00134, 0.00018],
                    [c * 0.71, c, c * 1.12, mix(c, col("e09c40"), 0.39)],
                    [8, 5, 3][lod],
                )
                for i in range([5, 2, 1][lod]):
                    filament(
                        VN,
                        p,
                        p + e * 0.004 + up * 0.002 + side * 0.00064 * i,
                        0.00016,
                        col("f0e6c9"),
                    )
            return
        if sp in [3, 6]:
            # Odd-pinnate blade. Each lateral petiolule starts on an actual rachis node.
            r = 0.00089 if sp == 3 else 0.00121
            pairs = 2 if sp == 3 or young else 3
            path = [
                p + length * (h * t - up * 0.18 * t * t)
                for t in [i / (pairs + 1) for i in range(pairs + 2)]
            ]
            tube(
                T,
                path,
                [r * (1.22 - 0.67 * i / (pairs + 1)) for i in range(pairs + 2)],
                c * 1.24,
            )
            for j, z in enumerate(path[1:], 1):
                for k in ([-1, 1] if j <= pairs else [0]):
                    e = unit(h * (0.36 + 0.089 * j) + side * k + up * U(-0.067, 0.21))
                    foot = z + e * length * 0.046
                    tube(T, [z, foot + e * r * 0.52], [r * 0.74, r * 0.51], c)
                    blade(
                        foot,
                        e,
                        length * U(0.32, 0.39) * (1.34 if k == 0 else 1),
                        c * U(0.89, 1.1),
                        r * 0.67,
                    )
            return
        r = length * [0.019, 0.014, 0.011, 0.01, 0.013, 0.014, 0.01, 0.02][sp]
        foot = p + h * length * [0.172, 0.18, 0.14, 0.1, 0.16, 0.235, 0.1, 0.1][sp]
        tube(
            T,
            [p, mix(p, foot, 0.54) - Y * r, foot + h * r * 1.22],
            [1.26 * r, r, r * 0.79],
            c * 1.08,
            [6, 4, 3][lod],
        )
        blade(foot, h, length, c, r)


def branch(tag, path, r, s, base, tip):
    n = len(path) - 1
    sizes = [mix(r, s, (j / n) ** 0.83) for j in range(n + 1)]
    tones = [mix(base, tip, j / n) for j in range(n + 1)]
    p = path[0]
    dr = path[1] - p
    if tag == T:
        # Flare the branch within the same sweep to keep the collar continuous.
        k = unit(dr) * min(dr.length * 0.62, r * 3.55)
        path = [p - unit(dr) * r * 0.3, p + k * 0.29, p + k, *path[1:]]
        sizes = [r * 1.17, r * 1.32, r * 0.97, *sizes[1:]]
        tones = [base * 0.85, base, base, *tones[1:]]
    else:
        sizes[0] *= 1.37
    tube(tag, path, sizes, tones, [9, 5, 4][lod])


def shrub():
    h = [
        [0.179, 0.332, 0.427],
        [0.237, 0.47, 0.61],
        [0.301, 0.746, 0.95],
        [0.315, 0.857, 1.163],
        [0.411, 1.016, 1.291],
        [0.39, 1.11, 1.389],
        [0.39, 0.938, 1.16],
        [0.062, 0.125, 0.141],
    ][sp][stage]
    count = [
        [4, 9, 11],
        [3, 7, 8],
        [4, 9, 10],
        [3, 6, 7],
        [4, 7, 8],
        [4, 8, 9],
        [3, 6, 7],
        [5, 11, 14],
    ][sp][stage]
    bark = col(
        [
            "774e33",
            "798536",
            "866343",
            "776035",
            "765436",
            "735139",
            "716043",
            "ab3542",
        ][sp]
    )
    greenwood = green(0.29) if sp != 7 else col("d66042")
    n = [9, 7, 8, 8, 8, 9, 8, 10][sp]
    num = 0
    for i in range(count):
        a = i * 2.4 + U(-0.28, 0.28)
        ratio = (i + 0.32) / count
        e = rad(a)
        v = Y.cross(e)
        p = e * ratio * h * 0.054
        height = h * U(0.89, 1.08) * (1 - 0.49 * ratio**1.66)
        width = (
            h
            * U(0.81, 1.13)
            * (0.074 + ratio * [0.79, 0.61, 0.71, 0.53, 0.64, 0.72, 0.52, 2.01][sp])
        )
        tip = [0.12, 0.058, 0.04, 0.17, 0.085, 0.28, 0.088, 0.37][sp]
        r = h * [0.008, 0.009, 0.008, 0.0077, 0.009, 0.009, 0.011, 0.021][sp]
        r = max(r, [0.0015, 0.0026, 0.0021, 0.0027, 0.0031, 0.0029, 0.004, 0.00208][sp])
        phase = U(0, tau)

        def stem(t):
            if sp == 7:
                return (
                    p
                    + e * width * t
                    + v * h * 0.066 * sin(9 * t)
                    + Y * (0.004 + height * (0.087 * sin(pi * t) ** 2 + t**3 * 0.62))
                )
            return (
                p
                + Y * (height * t - tip * t**4 * width)
                + e * width * t**1.44
                + v * h * 0.035 * (sin(7 * t + phase) - sin(phase)) * t
            )

        path = [stem(j / n) for j in range(n + 1)]
        branch(S, path, r, r * (0.54 if sp == 7 else 0.31), bark * 0.71, greenwood)
        shoots = [(path[-6:], a, True)]
        for j in range(2 if sp != 6 else 3, n, 1 if sp in [0, 2, 5] else 2):
            if not stage and j % 3 == 0:
                continue
            angle = a + 2.4 * j + U(-0.4, 0.4)
            ext = h * U(0.23, 0.43) * (1 - j / n * 0.46)
            if sp == 7:
                ext *= 1.27
            rise = U(0.32, 0.92)
            z = path[j]

            def sec(t):
                run = t * 0.95
                lift = rise * t + (0.28 if sp in (0, 1, 2) else -0.16) * t * t
                if sp == 7:
                    lift = 0.15 * t + 0.48 * t * t
                return z + ext * (
                    rad(angle) * run
                    + Y * lift
                    + rad(angle + pi / 2) * 0.067 * sin(6 * t)
                )

            size = 4 if sp in (3, 6) else 5
            nodes = [sec(j / size) for j in range(size + 1)]
            branch(
                T,
                nodes,
                r * (0.65 if sp == 7 else 0.43),
                max(0.00068, r * 0.194),
                mix(bark, greenwood, 0.4),
                greenwood,
            )
            shoots.append((nodes, angle, False))
            if stage and sp in (3, 4, 5, 6) and j in (3, 4, 6):
                b = angle + 1.49
                sub = [
                    nodes[2] + ext * (rad(b) * 0.46 + Y * 0.51) * l / 3
                    for l in range(4)
                ]
                branch(T, sub, r * 0.24, r * 0.105, greenwood * 0.76, greenwood)
                shoots.append((sub, b, False))
        for nodes, angle, main in shoots:
            num += 1
            for j, z in enumerate(nodes[1:]):
                tangent = unit(z - nodes[j])
                dist = len(nodes) - 2 - j
                direction = (
                    angle + U(-0.28, 0.28) + j * (2.4 if sp in [3, 6, 7] else pi / 2)
                )
                if sp in (3, 6) and j == 0 and not main:
                    continue
                for k in range(1 if sp in (3, 6) else 2):
                    out = rad(direction + pi * k)
                    if abs(out.dot(tangent)) > 0.51:
                        lateral = unit(Y.cross(tangent))
                        out = unit(
                            lateral * (1 if lateral.dot(out) > 0 else -1) + out * 0.19
                        )
                    foliage(
                        z,
                        out,
                        dist == 0 and num % 4 != 1,
                        stage == 2 and j == 0 and U(0, 1) < 0.21,
                    )
                if sp == 3 and j % 2 == 1:
                    d = unit(rad(direction + 1.83) + Y.cross(tangent) * 0.72)
                    tube(
                        T,
                        [
                            z,
                            z + d * 0.005,
                            z + d * 0.009 - Y * 0.004,
                            z + d * 0.0097 - Y * 0.008,
                        ],
                        [0.0031, 0.0022, 0.00097, 0.00013],
                        col("9b5040"),
                    )
                if sp == 0 and dist in (1, 2) and stage:
                    terminal(
                        z,
                        unit(out + Y * 0.72),
                        num * 101 + j,
                        0 if (num + j) % 5 == 1 else 1,
                    )
            d = unit(rad(angle) * 0.62 + Y * U(0.47, 1.08) + tangent * 0.39)
            if sp == 5:
                d = unit(rad(angle) + Y * 0.16)
            mode = (
                0
                if not stage or num % 6 == 2
                else 2 if stage == 2 and num % 3 == 1 else 1
            )
            if (stage or num % 2) and (sp != 7 or main or num % 4 != 0):
                terminal(nodes[-1], d, num, mode)
            if stage and sp in (1, 2, 3) and num % 2:
                terminal(
                    nodes[-2],
                    unit(rad(angle + 1.91) + Y * 0.82),
                    num + 1100,
                    0 if num % 3 else 1,
                )


def lobe(tag, p, d, e, length, w, lift, inner, outer, shape, phase=0, scale=1):
    # Grow a curved blade in the plane defined by its floral axis and radial direction.
    v = d.cross(e)
    n = (
        [14, 7, 4][lod]
        if shape in ("silk", "rose", "cream", "pin", "fan")
        else [8, 4, 3][lod]
    )
    steps = [10, 4, 2][lod] if n == 14 else [6, 4, 2][lod]
    rows = []
    for j in range(n + 1):
        t = j / n
        z = sin(pi * t)
        width = 0.042 + 0.98 * sin(pi * t**1.56) ** 0.53
        if shape == "sepal":
            width = 0.062 + 0.938 * (1 - t) ** 0.71
        if shape in ("rose", "silk", "fan", "lace"):
            width = 0.06 + 0.97 * sin(pi * t**2.31) ** 0.41
        if shape == "pin":
            width = 0.048 + 0.966 * sin(pi * t**1.69) ** 0.63
        if shape == "round":
            width = 0.035 + 0.99 * sin(pi * t**1.32) ** 0.68
        if shape == "fan":
            width = 0.036 + 0.96 * sin(pi * t**1.62) ** 0.55
        row = []
        for i in range(steps + 1):
            x = 2 * i / steps - 1
            R = t
            H = t * lift
            slide = x * width
            c = mix(inner, outer, min(1, 1.16 * t**0.78))
            if shape in ("silk", "rose"):
                wave = sin(15 * x + phase + 3 * t)
                R -= t**3 * (
                    width * (0.21 * x * x + 0.022 * wave)
                    + 0.033 * exp(-26 * (width * x) ** 2)
                )
                H += (
                    0.11 * z
                    + 0.152 * x * x * z
                    + 0.16 * x * width * t
                    + (0.077 if shape == "silk" else 0.046) * wave * t**3 * width
                )
                if shape == "rose":
                    H -= 0.21 * t**5 * (1 - x * x)
                slide += 0.264 * t * t
                c *= 0.94 + 0.057 * cos(17 * x - t * 5)
            elif shape == "pin":
                slide += 0.86 * t * t
                R -= 0.16 * t * t * x * width
                H += 0.205 * x * z - 0.225 * t**3 + 0.16 * t
            elif shape == "fan":
                slide += 0.26 * t
                H += 0.098 * x * width * t + 0.062 * z - 0.06 * t**4
                R -= 0.19 * t * t * x * x * width
                c = mix(inner, outer, min(1, t * 3.46))
            elif shape == "cream":
                slide += 0.41 * t * t
                R -= 0.12 * x * x * t * t * width
                H += (
                    0.165 * z
                    + 0.144 * x * width * t
                    + 0.098 * x * x * z
                    + 0.034 * sin(13 * x + phase) * t**3
                    - 0.25 * t**4
                )
            elif shape == "lace":
                R += 0.038 * cos(11 * x) * t * t
                H += 0.089 * sin(11 * x + phase) * t**3 + 0.176 * z
                if abs(x) > 0.94 or j == n:
                    c = mix(c, col("fff8ff"), 0.94)
            elif shape == "star":
                H += 0.16 * z - 0.33 * t**3 + 0.089 * x * x * z
            else:
                H += 0.097 * z + 0.097 * x * x * z
            row.append(
                (
                    p + length * (e * R * scale + d * H) + v * slide * w,
                    c * (1 - 0.057 * x * x),
                )
            )
        rows.append(row)
    strip(tag, rows, 3)


def cup(tag, p, d, r, n=5, reach=1):
    c = green(0.34)
    ball(tag, p - d * r * 0.35, d, r * 0.81, r * 0.83, c, flute=0.12)
    for e in ring(d, n):
        lobe(
            tag,
            p - d * r * 0.69 + e * r * 0.49,
            d,
            e,
            r * 0.71,
            r * 0.43,
            reach,
            c * 0.83,
            c * 1.11,
            "sepal",
        )


def pollen(p, d, r, n, R, style=True):
    u, v = frame(d)
    for j in range(n):
        a = j * 2.4
        w = 0.38 + 0.59 * sqrt((j + 1) / n)
        e = u * cos(a) + v * sin(a)
        z = p + r * (e * w + d * R(0.54, 1.04))
        tube(
            B,
            [p + e * r * 0.12, z],
            [r * 0.063, r * 0.034],
            col("fce59a"),
            [4, 3, 3][lod],
        )
        ball(
            B,
            z,
            e,
            r * 0.151,
            r * 0.086,
            choose(["e28808", "ffb816", "ffe157"], R(0, 1)),
            [6, 4, 3][lod],
            [4, 3, 2][lod],
        )
    if style:
        end = p + d * r * 1.18
        tube(B, [p, end], r * 0.094, col("d5c465"))
        for e in ring(d, 5):
            filament(
                B,
                end - d * 0.001,
                end + e * r * 0.29 + d * r * 0.16,
                0.00043,
                col("fbda54"),
            )


def single(p, d, R):
    u, v = frame(d)
    if sp == 0:
        q = p + d * 0.0074
        tube(
            B,
            [p, p + d * 0.004, q],
            [0.00117, 0.00179, 0.001124],
            [green(0.2), col("984075"), col("bd568c")],
        )
        c = choose(["7437a1", "ab45c0", "d079df"], R(0.15, 0.95))
        for j, e in enumerate(ring(d, 6)):
            lobe(
                B,
                q,
                d,
                e,
                0.0069 if j in [0, 1] else 0.0054,
                0.00186,
                R(0.04, 0.32),
                col("fff4fb"),
                c,
                "round",
            )
        pollen(q, d, 0.00136, 4, R, False)
    elif sp in (1, 2, 4):
        a = {1: 0.024, 2: 0.014, 4: 0.029}[sp]
        r = {1: 0.022, 2: 0.0158, 4: 0.042}[sp] * R(0.87, 1.11)
        cup(B, p, d, r * 0.176, 6 if sp == 4 else 5, 2.21)
        q = p + d * a
        color = (
            col("fffcf8")
            if sp != 1
            else choose(["e63e88", "ff81ae", "ffc4d5"], R(0.06, 0.91))
        )
        throat = col("da0f51") if sp == 1 else col("f8d454")
        tube(
            B,
            [p, p + d * a * 0.76, q],
            [r * 0.103, r * 0.074, r * 0.146],
            [green(0.49), mix(throat, color, 0.65), throat],
            10,
        )
        for j, e in enumerate(ring(d, 6 if sp == 4 else 5)):
            lobe(
                B,
                q,
                d,
                e,
                r * R(0.91, 1.12),
                r * {1: 0.664, 2: 0.352, 4: 0.534}[sp],
                R(0.015, 0.17),
                throat if sp != 4 else col("f3e2a7"),
                color * R(0.954, 1.05),
                {1: "fan", 2: "pin", 4: "cream"}[sp],
                j,
            )
        if sp == 4:
            for e in ring(d, 6, 0.45):
                lobe(
                    B,
                    q,
                    d,
                    e,
                    r * 0.62,
                    r * 0.272,
                    0.82,
                    col("f3d695"),
                    col("fffbea"),
                    "cream",
                )
            pollen(q, d, 0.009, 9, R)
        else:
            ball(B, q + d * 0.00024, d, 0.00073, 0.00175, col("fff6d0"), 8, 4)
            ball(B, q + d * 0.00086, d, 0.00041, 0.00079, col("ecaf16"), 6, 3)
    elif sp in (3, 7):
        rose = sp == 3
        r = (0.031 if rose else 0.022) * R(0.84, 1.143)
        cup(B, p, d, 0.006 if rose else 0.004, 5 if rose else 2, 1.54)
        if rose:
            hues = ["c41c51", "ef3d70", "fb668a", "fc98b1"]
            layers = [
                (7, 1, 0.41),
                (7, 0.83, 0.77),
                (6, 0.61, 1.22),
                (5, 0.398, 1.91),
                (4, 0.26, 2.54),
            ]
        else:
            hues = [
                ["b90978", "ef1577", "ff549f", "fe90bc"],
                ["db3010", "fa6116", "ff9624", "ffca44"],
                ["ad0e4a", "e91358", "ff3263", "ff96a2"],
            ][stage]
            layers = [(6, 1, 0.23), (6, 0.83, 0.47), (5, 0.619, 0.927)]
        tone = R(0.48, 0.88)
        for j, (n, k, lift) in enumerate(layers):
            if lod == 2 and j > 2:
                break
            for i, e in enumerate(ring(d, n, j * 2.4)):
                outside = choose(hues, tone - 0.054 * j + R(-0.11, 0.12))
                lobe(
                    B,
                    p + d * 0.00039 * j,
                    d,
                    e,
                    r * k * R(0.92, 1.06),
                    r * k * (0.694 if rose else 0.81),
                    lift + R(-0.13, 0.11),
                    choose(hues, 0.05),
                    outside,
                    "rose" if rose else "silk",
                    i + j,
                )
        pollen(p, d, r * (0.37 if rose else 0.442), [29, 14, 6][lod], R)


def bud(p, d, R):
    w = [0.0021, 0.0038, 0.0032, 0.0091, 0.012, 0.0029, 0.003, 0.0051][sp]
    h = [0.008, 0.025, 0.019, 0.028, 0.051, 0.009, 0.01, 0.015][sp] * R(0.88, 1.15)
    tint = col(
        [
            "b768ce",
            "fc92b1",
            "fffbea",
            "dc2851",
            "f6efcc",
            "9052d6",
            "fffbe6",
            "ef2c76",
        ][sp]
    )
    if sp == 7 and stage == 1:
        tint = col("ff9d1b")
    cup(B, p, d, w, 2 if sp == 7 else 5)
    base = p + d * h * 0.424
    ball(B, base, d, h * 0.55, w, tint, [15, 9, 5][lod], [10, 6, 3][lod], 0.069)
    # Overlapping folds on the unopened corolla.
    for e in ring(d, 5):
        rows = []
        for j in range([11, 6, 3][lod]):
            t = (j + 0.28) / ([11, 6, 3][lod] - 0.45)
            a = t * (1.47 if sp in (1, 2, 4) else 0.48)
            out = e * cos(a) + d.cross(e) * sin(a)
            z = base - d * h * 0.55 * cos(pi * t) + out * w * sin(pi * t)
            rows.append(
                [
                    (
                        z
                        + out.cross(d) * w * x * 0.198 * sin(pi * t)
                        + out * 0.076 * w * (1 - x * x),
                        mix(tint * 0.7, tint * 1.09, t) * (0.98 + 0.1 * x),
                    )
                    for x in [-1, 0, 1]
                ]
            )
        strip(B, rows, 3)
    for e in ring(d, 2 if sp == 7 else 5):
        rows = []
        for j in range(9):
            t = j / 8
            z = (
                p
                + e * w * (0.58 + 0.59 * sin(t * pi * 0.77))
                + d * h * t * [0.63, 0.34, 0.31, 0.86, 0.64, 0.43, 0.34, 0.74][sp]
            )
            rows.append(
                [
                    (
                        z
                        + e.cross(d)
                        * w
                        * x
                        * (1 - 0.97 * t * t)
                        * (0.86 if sp == 7 else 0.56)
                        - e * w * 0.14 * x * x * (1 - t),
                        green(0.19 + t * 0.26),
                    )
                    for x in [-1, 0, 1]
                ]
            )
        strip(B, rows, 0)


def late(p, d, R):
    if sp == 1:
        cup(F, p, d, 0.003)
        for e in ring(d, 2):
            q = p + unit(d + e * 0.23) * R(0.028, 0.042)
            tube(
                F,
                [p, mix(p, q, 0.39) + e * 0.0017, mix(p, q, 0.92), q],
                [0.00163, 0.00206, 0.0012, 0.00028],
                [green(0.2), green(0.53), dry(0.62), dry(0.22)],
            )
    elif sp == 2:
        cup(F, p, d, 0.0037)
        q = p + d * 0.013
        tube(F, [p, q], 0.00148, col("c6a365"))
        for i, e in enumerate(ring(d, 5)):
            lobe(
                F,
                q,
                d,
                e,
                0.011,
                0.0035,
                0.77,
                col("d3ab65"),
                col("bb8241"),
                "pin",
                i,
                0.42,
            )
    elif sp in (3, 4):
        r = 0.009 if sp == 3 else 0.0161
        h = r * (1.12 if sp == 3 else 1.45)
        shade = choose(
            ["5c832d", "efa113", "f86115", "b3240a"], R(0.13, 1 if sp == 3 else 0.77)
        )
        ball(
            F,
            p + d * h * 0.78,
            d,
            h,
            r,
            shade,
            [18, 10, 5][lod],
            [11, 6, 3][lod],
            0.025 if sp == 3 else 0.11,
        )
        tip = p + d * h * 1.68
        for e in ring(d, 5):
            if sp == 4:
                tube(
                    F,
                    [
                        p
                        + d * h * (0.78 - 0.978 * cos(pi * t / 12))
                        + e * r * sin(pi * t / 12) * 1.089
                        for t in range(13)
                    ],
                    r * 0.067,
                    shade * 1.12,
                    4,
                )
            lobe(
                F,
                tip,
                d,
                e,
                r * 0.61,
                r * 0.23,
                1.85 if sp == 4 else 0.55,
                dry(0.16),
                dry(0.48),
                "sepal",
            )
        ball(F, tip + d * 0.001, d, 0.0017, 0.0031, dry(0.05))
    else:
        r = 0.0022 if sp == 0 else 0.0044
        cup(F, p, d, r, 5 if sp == 0 else 2)
        q = p + d * r * 1.13
        tube(F, [p, p + d * r * 0.72, q], [r * 0.68, r, r * 0.95], dry(0.61), 12)
        if sp == 7:
            for j, e in enumerate(ring(d, 14)):
                ball(
                    F,
                    q + e * r * (0.45 + 0.21 * (j % 2)),
                    d,
                    0.00055,
                    0.00062,
                    col("302626"),
                    6,
                    3,
                )
            e = frame(d)[0]
            ball(
                F,
                q + e * r * 0.86 + d * 0.00167,
                unit(d - e),
                r * 0.53,
                r * 0.94,
                dry(0.69),
            )
        else:
            ball(F, q, d, 0.0021, 0.0023, dry(0.4), flute=0.14)


def cluster(p, d, mode, R):
    tag = F if mode == 2 else B
    u, v = frame(d)
    trailing = sp == 5
    n = (12 if trailing else 6) if mode != 0 else 5
    if trailing:
        path = [
            p
            + (d * 0.043 * t - Y * 0.115 * t**1.54 + u * 0.009 * sin(pi * t))
            * (0.59 if mode == 0 else 1)
            for t in [j / n for j in range(n + 1)]
        ]
        tube(tag, path, [0.0014 - 0.00083 * i / n for i in range(n + 1)], green(0.38))
    for j in range(n):
        a = 2.4 * j
        out = cos(a) * u + sin(a) * v
        if trailing:
            foot = path[j + 1]
            axis = unit(rad(a) + d * 0.29 - Y * 0.35)
            q = foot + axis * 0.007
        else:
            foot = p
            axis = unit(d * (1 - j * 0.14) + out * (0.23 + j * 0.137))
            q = p + axis * R(0.014, 0.028)
        tube(
            tag,
            [foot, mix(foot, q, 0.59), q],
            [0.00098, 0.00069, 0.00093],
            green(0.32),
            [6, 4, 3][lod],
        )
        if mode == 0 or mode == 1 and j > n - 3:
            bud(q, axis, R)
        elif mode == 2:
            w = 0.0057 if trailing else 0.0069
            h = w * (1 if trailing else 1.46)
            c = choose(
                (
                    ["689d24", "f8c307", "ff8506"]
                    if trailing
                    else ["529a2e", "f88211", "ed2b0d", "b91417"]
                ),
                R(0.23, 0.99),
            )
            cup(F, q, axis, w * 0.44)
            ball(F, q + axis * h * 0.81, axis, h, w, c, [11, 7, 4][lod], [7, 4, 3][lod])
            ball(F, q + axis * h * 1.76, axis, w * 0.128, w * 0.112, dry(0.13), 5, 3)
        elif trailing:
            z = q + axis * 0.008
            c = choose(["512799", "8142bf", "9972dc"], R(0.04, 0.91))
            tube(B, [q, z], [0.00119, 0.0017], c)
            for k, e in enumerate(ring(axis, 5)):
                lobe(
                    B,
                    z,
                    axis,
                    e,
                    0.0068 if k == 0 else 0.00539,
                    0.00369,
                    0.16,
                    col("fff6ed"),
                    c,
                    "lace",
                    k,
                )
            ball(B, z, axis, 0.00063, 0.00105, col("ffe791"), 5, 3)
        else:
            cup(B, q, axis, 0.00251)
            for e in ring(axis, 5, j):
                lobe(
                    B,
                    q,
                    axis,
                    e,
                    0.00984,
                    0.00328,
                    R(0.17, 0.48),
                    col("ffea99"),
                    col("fffdfa"),
                    "star",
                )
            pollen(q, axis, 0.00485, [10, 5, 3][lod], R)


def terminal(p, d, i, mode):
    R = random.Random(73896 + sp * 431 + i * 373 + stage * 39).uniform
    length = [0.009, 0.016, 0.022, 0.053, 0.038, 0.031, 0.024, 0.009][sp] * R(
        0.85, 1.12
    )
    width = [0.00065, 0.00148, 0.00141, 0.00198, 0.00276, 0.00144, 0.0016, 0.00183][sp]
    if not mode:
        length *= 0.77
    q = p + d * length
    tube(
        T,
        [p, mix(p, q, 0.55) - Y * length * 0.078, q],
        [width * 1.1, width * 0.83, width],
        [green(0.11), green(0.27), green(0.39)],
    )
    meta[["budCount", "bloomCount", "fruitCount"][mode]] += 1
    side = frame(d)[0]
    eye = unit(d + side * 0.42) if mode == 1 else unit(side + d * 0.35)
    if sp == 5:
        eye = unit(Y.cross(d) + Y * 0.21)
    if sp == 1 and mode == 2:
        eye = unit(frame(d)[1] + d * 0.16)
    with study(["budStudy", "floretStudy", "fruitStudy"][mode], eye):
        if sp in (5, 6):
            cluster(q, d, mode, R)
        elif mode == 0:
            bud(q, d, R)
        elif mode == 2:
            late(q, d, R)
        else:
            single(q, d, R)


def run(s, age):
    global M, U, meta, lod, sp, stage, tex
    stage = age
    sp = s
    tex = atlas()
    for lod in range(3):
        M = defaultdict(Part)
        U = random.Random(37910 + sp * 55 + stage).uniform
        meta = dict(bloomCount=0, fruitCount=0, budCount=0, revision=1, lod=lod)
        name = names[sp] + "-" + ["non", "no", "gia"][stage]
        shrub()

        for m in M.values():
            m.p = [(x, max(-0.0009, y * 0.045) if y < 0 else y, z) for x, y, z in m.p]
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
