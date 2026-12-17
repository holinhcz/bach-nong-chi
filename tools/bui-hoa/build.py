"""Vietnamese roadside and hillside flora. Run with Blender 4.3 in background."""

import bpy, sys, json, struct, io, random, math
from math import pi, tau, sin, cos, sqrt, exp
from mathutils import Vector as V
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from collections import defaultdict
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "thu-vien-3d/tep"
names = ["co-may", "co-duoi-chon", "xuyen-chi", "co-lau", "hoa-mua", "hoa-sim"]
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
            for j in range(230):
                x = U(0, 1)
                y = U(0, 1)
                line(
                    [(x, y), (x + U(-0.004, 0.004), min(1, y + U(0.03, 0.65)))],
                    U(161, 249),
                    int(U(1, 6)),
                )
            for x in [0.16, 0.33, 0.5, 0.67, 0.84]:
                line([(x, 0), (x, 1)], 253, 14 if x == 0.5 else 4)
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
    image.convert("RGB").save(b, format="PNG")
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
        asset={"version": "2.0", "generator": "Nông Bách Chí · Bụi cỏ và hoa"},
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


def blade(p, heading, up, L, W, curve, c, old):
    side = unit(up.cross(heading))
    twist = U(-1.5, 1.5)
    tilt = U(0.045, 0.62)
    swing = U(-0.16, 0.16)
    crease = U(0.04, 0.14)
    tip = U(0.57, 0.93) if old else U(0.91, 1.23)
    tan = dry(U(0.33, 0.86))

    def axis(t):
        a = tilt + curve * t
        return p + L * (
            (sin(a) - sin(tilt)) / curve * up
            + (cos(tilt) - cos(a)) / curve * heading
            + side * swing * t * t
        )

    rows = []
    n = [17, 9, 5][lod]
    for i in range(n + 1):
        t = i / n
        a = tilt + curve * t
        v = up * sin(a) - heading * cos(a)
        cross = side * cos(twist * t) + v * sin(twist * t)
        normal = v * cos(twist * t) - side * sin(twist * t)
        w = W * (0.6 + 0.47 * sin(pi * t**0.63)) * (1 - 0.975 * t**4)
        tint = mix(c * (0.76 + 0.32 * t), tan, min(1, max(0, (t - tip) * 9)))
        row = []
        for x in (
            [-1, -0.22, 0, 0.22, 1] if not lod else [-1, 0, 1] if lod == 1 else [-1, 1]
        ):
            h = abs(x) * (
                crease + 0.19 * (1 - t) + 0.07 * sin(17 * t + x)
            ) + 0.15 * x * sin(11 * t)
            row.append(
                (
                    axis(t) + w * (cross * x + normal * h),
                    tint * (1.1 if x == 0 else 1.0),
                )
            )
        rows.append(row)
    strip("Leaves", rows, 0)


def spike(base, d, L, tint, ripe):
    # Dense, bristly Setaria raceme
    u, v = frame(d)
    bend = unit(rad(U(0, tau)) + 0.12 * u) * U(0.15, 0.46)

    def axis(t):
        return base + L * (d * t + bend * t * t)

    tube(
        "Blossoms",
        [axis(t / 9) for t in range(10)],
        [0.00125 * (1 - 0.84 * t / 9) for t in range(10)],
        tint * 0.83,
    )
    seed = dry(0.72) if ripe else mix(tint, col("daea66"), 0.35)
    silk = mix(seed, col("a74b28") if ripe else col("eddb72"), U(0.21, 0.61))
    for i in range(216):
        t = i / 216
        angle = 2.39996 * i
        e = u * cos(angle) + v * sin(angle)
        width = 0.0054 * (0.56 + 0.44 * sin(pi * t) ** 0.43) * U(0.82, 1.19)
        a = axis(t)
        b = a + e * width + d * 0.0027
        mid = mix(a, b, 0.66)
        if lod == 2 and i % 4:
            continue
        if lod == 1 and i % 2:
            continue
        ball(
            "Blossoms",
            mid,
            b - a,
            0.00255,
            0.00105,
            seed * (0.77 + 0.26 * ((i * 13) % 31) / 30),
            [5, 4, 4][lod],
            [3, 2, 2][lod],
        )
        for j in range([3, 2, 1][lod]):
            ray = unit(
                e + d * (0.32 + 0.38 * sin(i * 2.4 + j)) + (d.cross(e)) * (j - 1) * 0.47
            )
            end = b + ray * (0.0055 + 0.0023 * sin(i * 5.17 + j * 0.54)) + d * 0.0031
            filament("Blossoms", mid, end, 0.000125 if lod == 0 else 0.00021, silk)


def mayhead(base, d, L, tint, ripe):
    u, v = frame(d)
    s = U(-0.06, 0.11)

    def axis(t):
        return base + L * (d * t + u * s * t * t)

    tube(
        "Blossoms",
        [axis(t / 6) for t in range(7)],
        [0.00052 * (1 - 0.91 * t / 6) for t in range(7)],
        tint,
    )
    for i in range(31):
        t = (i // 3) * 0.094 + U(0, 0.035)
        a = i * 2.394
        e = cos(a) * u + sin(a) * v
        b = axis(t)
        q = b + L * (e * U(0.07, 0.14) + d * U(0.1, 0.21)) * (1.1 - 0.52 * t)
        stemc = mix(tint, col("a45148"), 0.35)
        tube("Blossoms", [b, q], [0.00029, 0.00016], stemc, [4, 3, 3][lod])
        for j in [-1, 0, 1]:
            w = unit(q - b + d * 0.72 + d.cross(e) * 0.42 * j)
            c = choose(
                (
                    ["775029", "c28a52", "e2bc80"]
                    if ripe
                    else ["833e58", "be6a6b", "e4ab85"]
                ),
                U(0, 1),
            )
            if lod == 2 and j != 0:
                continue
            ball(
                "Blossoms",
                q + 0.0021 * w,
                w,
                0.0023,
                0.00061 if not lod else 0.00075,
                c,
                [6, 4, 3][lod],
                [4, 2, 2][lod],
            )
            filament(
                "Blossoms",
                q + 0.0036 * w,
                q + w * (0.014 if not j else 0.007) + d * 0.0008,
                0.000087,
                c * 1.14,
            )


def plume(base, d, L, tint, ripe):
    u, v = frame(d)
    bend = U(0.12, 0.42) * u

    def axis(t):
        return base + L * (d * t + bend * t * t)

    tube(
        "Blossoms",
        [axis(t / 11) for t in range(12)],
        [0.0021 * (1 - 0.93 * t / 11) for t in range(12)],
        tint,
    )
    for i in range(53):
        t = 0.963 * (i / 53)
        a = i * 2.39996
        out = cos(a) * u + sin(a) * v
        reach = U(0.25, 0.46) * (1 - 0.68 * t)
        q = axis(t)
        dr = unit(d + 2 * t * bend)

        def branch(f):
            return q + L * reach * (
                dr * f
                + out * (0.69 * f - 0.22 * f * f)
                - Y * (0.28 if ripe else 0.09) * f**3
            )

        gold = choose(
            ["b28050", "dbc196", "f8efd6"] if ripe else ["bc8b80", "eddbbe", "fffbea"],
            U(0.1, 1),
        )
        tube(
            "Blossoms",
            [branch(f) for f in [0, 0.4, 0.72, 1]],
            [0.00086, 0.00061, 0.00042, 0.00012],
            gold * 0.93,
            [4, 3, 3][lod],
        )
        for j in range(18):
            if lod and j % (2 * lod):
                continue
            f = 0.065 + 0.934 * j / 18
            b = branch(f)
            e = unit(
                dr + out * 0.43 + v * cos(j * 2.36) * 0.66 + u * sin(j * 2.36) * 0.66
            )
            tip = b + e * (0.027 + 0.012 * cos(j * 41 + i))
            filament("Blossoms", b, tip, 0.00074 if not lod else 0.0011, gold)
            for k in range([5, 3, 1][lod]):
                hair = unit(
                    e + u * sin(k * 4.6 + j) * 0.43 + v * cos(k * 4.6 + j) * 0.47
                )
                filament(
                    "Blossoms",
                    mix(b, tip, 0.18),
                    b + hair * (0.031 + 0.011 * sin(k * 78 + j * 0.3)),
                    0.00027 if not lod else 0.00039,
                    mix(gold, col("fffce8"), 0.57),
                )


def grasses():
    k = [0, 1, 3].index(sp)
    S = [0.36, 0.63, 2.19][k]
    age = stage
    radius = [0.18, 0.124, 0.32][k] * [0.62, 1, 1.38][age]
    clumps = [[8, 19, 27], [7, 15, 20], [8, 15, 20]][k][age]
    bearing = U(0, tau)
    wind = rad(bearing)
    # Stolons in may grass, tightly tillering crowns in Setaria and wild cane.
    for i in range(clumps):
        a = i * 2.39996 + U(-0.38, 0.38)
        offset = sqrt(i / clumps)
        out = rad(a)
        foot = out * radius * offset * U(0.62, 1.19)
        if k == 0 and i:
            prev = foot * 0.38
            tube(
                "Roots",
                [prev - Y * 0.003, foot * 0.7 + Y * 0.004, foot],
                [0.0018, 0.00145, 0.0011],
                dry(0.3),
            )
        for j in range(3 if k != 1 else 2):
            t = a + j * 2.39996 + U(-0.55, 0.55)
            e = rad(t)
            rb = [0.0014, 0.0023, 0.0066][k] * U(0.76, 1.16)
            origin = foot + e * (j * rb * 1.49)
            flower = (
                j == 0 and age > 0 and (i < 2 or U(0, 1) < (0.85 if k != 2 else 0.69))
            )
            height = (
                S
                * U(0.77, 1.14)
                * [0.31, 1, 1.04][age]
                * (1 if flower else [0.38, 0.56, 0.54][k])
                * (1 - 0.19 * offset)
            )
            lean = (
                (0.045 + 0.24 * offset) * out
                + e * U(0.06, 0.29)
                + wind * [0.02, 0.11, 0.35][age]
            )
            old = age == 2 and (U(0, 1) < 0.45 or offset > 0.9)
            col0 = dry(U(0.35, 0.78)) if old else green(U(0.13, 0.68))

            def axis(f):
                return origin + height * (
                    Y * (f - 0.095 * f**3) + lean * (0.46 * f + 0.64 * f**2)
                )

            def tip(f):
                return unit(Y * (1 - 0.285 * f * f) + lean * (0.46 + 1.28 * f))

            nodes = [0.0, 0.12, 0.27, 0.43, 0.61, 0.8, 1]
            tube(
                "Trunk",
                [axis(f) for f in nodes],
                [rb * (1 - 0.61 * f) for f in nodes],
                [mix(dry(0.12), col0, min(1, f * 5)) for f in nodes],
            )
            for m, f in enumerate(nodes[: [4, 5, 6][k]]):
                st = axis(f)
                up = tip(f)
                hd = rad(t + pi * m + U(-0.28, 0.28))
                heading = unit(hd - up * up.dot(hd))
                length = (
                    [0.148, 0.254, 1.1][k]
                    * U(0.77, 1.23)
                    * (1.1 - 0.54 * f)
                    * (0.63 if not age else 1)
                )
                half = (
                    [0.0032, 0.0086, 0.0167][k]
                    * U(0.74, 1.21)
                    * (0.72 if not age else 1)
                )
                yellow = (m == 0 and U(0, 1) < 0.73 and age != 0) or (
                    old and U(0, 1) < 0.76
                )
                color = (
                    dry(U(0.22, 0.83))
                    if yellow
                    else green(U(0.15, 0.64) + 0.29 * f + (0.11 if not age else 0))
                )
                arc = U(0.68, 1.8) + (0.88 if m < 2 else 0) + (0.48 if yellow else 0)
                arc = min(arc, 0.92 + 2.5 * st.y / length) if m > 0 else U(0.58, 1.16)
                # Sheath, collar and blade share the same stem node.
                r = rb * (1 - 0.61 * f)
                tube(
                    "Twigs",
                    [
                        st - up * min(st.y, 0.028 * S) + up * 0.00001,
                        st + up * 0.35 * r,
                        st + up * 2.25 * r,
                    ],
                    [1.03 * r, 1.33 * r, r],
                    mix(color, dry(0.59), 0.31),
                    [7, 4, 3][lod],
                )
                with (
                    study("leafStudy", up * 0.65 + heading.cross(up) + heading * 0.4)
                    if i == 0 and j == 0 and m == 2
                    else blank()
                ):
                    blade(st, heading, up, length, half, arc, color, yellow)
            if flower:
                d = unit(tip(1) + (0.35 * e if k == 1 else 0.02 * e))
                L = [0.09, 0.092, 0.49][k] * U(0.8, 1.21)
                with study("floretStudy", unit(d.cross(X)) + 0.23 * Y):
                    [mayhead, spike, plume][k](
                        axis(1), d, L, col0, old or (age == 2 and i == 0)
                    )
                meta["bloomCount"] += 1


from contextlib import nullcontext as blank


def leaf(p, d, up, L, w, c, droop):
    # Curved, folded blade with longitudinal ribs. Bidens has saw-toothed margins.
    k = [32 if sp == 2 else 16, 10, 5][lod]
    twist = U(-0.45, 0.45)
    offset = U(-0.12, 0.12)
    side = unit(d.cross(up))
    up = unit(side.cross(d))
    rows = []
    for i in range(k + 1):
        t = i / k
        fac = 0.012 + sin(
            pi * (t ** (0.86 if sp == 2 else 1.17 if sp == 5 else 0.97))
        ) ** (0.59 if sp == 5 else 0.86)
        if sp == 2 and i % 2 and not lod:
            fac *= 0.855
        a = twist * t
        h = up * cos(a) + side * sin(a)
        e = side * cos(a) - up * sin(a)
        # Seat the blade inside the tapered petiole, past its cap.
        centre = p + L * (
            d * (t - 0.009 * (1 - t) ** 8)
            + up * (0.07 * sin(t * pi) - droop * t * t)
            + side * offset * t * t
        )
        row = []
        for x in (
            [-1, -0.81, -0.56, -0.16, 0, 0.16, 0.56, 0.81, 1]
            if not lod
            else [-1, -0.53, 0, 0.53, 1] if lod == 1 else [-1, 0, 1]
        ):
            relief = (
                0.22 * abs(x)
                - 0.12 * x * x
                + 0.064 * x * sin(t * 16 + x * 3)
                + (0.035 if abs(x) == 0.56 else 0)
            )
            pt = centre + w * fac * (x * e + h * relief)
            color = c * (0.79 + 0.26 * t + 0.068 * abs(x) + 0.059 * sin(12 * t + x * 4))
            if x == 0:
                color = mix(color, col("d2da77"), 0.35)
            if sp == 4 and abs(x) == 0.56:
                color *= 1.17
            row.append((pt, color))
        rows.append(row)
    strip("Leaves", rows, 2 if sp == 2 else 1)


def leaves(origin, d, angle, scale, tone, senile, force=False):
    L = [0.066, 0.131, 0.082][sp - 3 if sp >= 4 else 0] * scale
    lateral = unit(rad(angle) + Y * U(-0.22, 0.36) + d * 0.25)
    cross = unit(Y.cross(lateral))
    up = unit(lateral.cross(cross))
    hue = U(-0.13, 0.13) + tone
    c = (
        green(hue)
        if sp == 2
        else choose(
            (
                ["1e5141", "357041", "73943a", "bec856", "db8940"]
                if sp == 4
                else ["245946", "3e7843", "749d49", "acbc60", "b86539"]
            ),
            hue,
        )
    )
    if senile and U(0, 1) < 0.37:
        c = choose(["995535", "cf9244", "b99939"], U(0, 1))
    with study("leafStudy", up + cross * 0.24) if force else blank():
        p = origin + lateral * L * (0.47 if sp == 2 else 0.14)
        w = L * (0.014 if sp == 2 else 0.012)
        tube(
            "Twigs",
            [origin, p],
            [w, w * 0.7],
            mix(c, col("936230"), 0.27),
            [5, 4, 3][lod],
        )
        leaf(
            p,
            lateral,
            up,
            L,
            L * (0.223 if sp == 2 else 0.21 if sp == 4 else 0.313),
            c,
            U(0.11, 0.38),
        )
        if sp == 2:
            for side in [-1, 1]:
                for t in ([0.32, 0.77] if scale > 1.03 else [0.52]):
                    a = unit(
                        lateral * (0.16 + 0.6 * t) + side * cross + up * U(-0.2, 0.22)
                    )
                    q = mix(origin, p, t)
                    pt = q + a * L * 0.105
                    tube("Twigs", [q, pt], w * 0.54, c * 0.8, 4)
                    leaf(pt, a, up, L * 0.66, L * 0.148, c * U(0.84, 1.11), 0.2)


def corolla(p, d, r, c, generator):
    R = generator.uniform
    u, v = frame(d)
    n = R(5, 8.9) if sp == 2 else 5
    n = int(n)
    for j in range(n):
        a = j * tau / n + R(-0.065, 0.065)
        ray = cos(a) * u + sin(a) * v
        side = d.cross(ray)
        l = r * R(0.91, 1.09)
        bias = R(-0.14, 0.14)
        w = l * R(0.121, 0.188) if sp == 2 else l * R(0.48, 0.57)
        face = R(-0.33, 0.14) if sp == 2 else R(0.16, 0.51)
        tint = c * R(0.91, 1.08)
        base = col("ffe376") if sp == 2 else col("902978") if sp == 4 else col("b62965")
        if sp == 5:
            base = mix(base, col("fff0d2"), 0.4)
        rows = []
        k = [10, 6, 3][lod]
        m = [12, 6, 3][lod]
        for i in range(k + 1):
            t = i / k
            b = (
                0.03 + sin(pi * t * 0.88) ** 0.62
                if sp == 2
                else 0.035 + sin(pi * t**1.35 * 0.93) ** 0.67
            )
            row = []
            for h in range(m + 1):
                x = 2 * h / m - 1
                edge = (
                    0.056 * cos(x * pi * 2.8) * t**7
                    if sp == 2
                    else (0.009 * sin(15 * x + j) - 0.137 * x * x - 0.017 * cos(x * 6))
                    * t**5
                )
                s = 0.19 + 0.81 * t if sp == 2 else t
                cup = (
                    face * t
                    + 0.083 * sin(t * 3.14)
                    + 0.076 * b * x * x
                    + 0.016 * b * sin(15 * x + 6 * t)
                    + bias * x * b
                )
                if sp == 2:
                    cup *= 0.69
                point = (
                    p
                    + ray * l * (s + edge)
                    + side * (b * w * x + 0.052 * l * t * t)
                    + d * (l * cup)
                )
                val = mix(base, tint, min(1, 0.14 + 1.24 * t**0.59)) * (
                    0.953 + 0.036 * cos(15 * x + 6 * t) + 0.044 * t
                )
                row.append((point, val))
            rows.append(row)
        strip("Blossoms", rows, 3)


def openflower(p, d, r, R):
    u, v = frame(d)
    rand = R.uniform
    if sp == 2:
        c = col("fffef3")
    elif sp == 4:
        c = choose(["b238c1", "da54d5", "f48ddc", "cc5ebc"], rand(0, 1))
    else:
        c = choose(["cf3979", "f36a99", "ffb9c8", "fff1e7"], rand(0, 1))
    corolla(p, d, r, c, R)
    if sp == 2:
        ball("Blossoms", p, d, 0.18 * r, 0.29 * r, col("d99412"))
        for i in range([65, 28, 9][lod]):
            a = i * 2.39996
            x = sqrt((i + 0.5) / [65, 28, 9][lod])
            e = u * cos(a) + v * sin(a)
            q = p + d * r * (0.18 - 0.08 * x * x) + e * x * r * 0.253
            ball(
                "Blossoms",
                q,
                d + e * 0.5,
                0.06 * r,
                r * [0.034, 0.059, 0.097][lod],
                mix(col("d88409"), col("ffdb31"), x) * rand(0.91, 1.09),
                5,
                3,
            )
        return
    ball("Blossoms", p + d * r * 0.066, d, r * 0.14, r * 0.16, col("ffce55"))
    for i in range(10 if sp == 4 else [74, 35, 14][lod]):
        a = (i % 5) * tau / 5 + (0 if i < 5 else 0.628) if sp == 4 else i * 2.39996
        ray = u * cos(a) + v * sin(a)
        x = rand(0.15, 0.52)
        if sp == 4:
            purple = i < 5
            stem = col("ab367e") if purple else col("f6ba32")
            tip = p + r * (
                ray * (0.51 if purple else 0.285) + d * (0.28 if purple else 0.32)
            )
            mid = p + r * (
                ray * (0.21 if purple else 0.145) + d * (0.14 if purple else 0.215)
            )
            w = r * 0.02
        else:
            stem = col("ffdfbb")
            w = r * 0.0095
            mid = p + r * (ray * x * 0.41 + d * 0.22)
            tip = p + r * (ray * x + d * rand(0.31, 0.53))
        tube("Blossoms", [p, mid, tip], [w * 1.2, w, w * 0.69], stem, [5, 3, 3][lod])
        if sp == 4:
            end = tip + d * 0.158 * r - ray * 0.113 * r
            tube(
                "Blossoms",
                [tip, tip + d * 0.1 * r, end],
                [w * 1.78, w * 1.26, w * 0.43],
                col("772595") if purple else col("ffbd19"),
                [7, 5, 4][lod],
            )
            ball("Blossoms", tip, ray, 0.044 * r, 0.036 * r, col("ffca13"), 6, 3)
        else:
            ball("Blossoms", tip, ray, 0.028 * r, 0.018 * r, col("ffbd20"), 5, 3)
    tube(
        "Blossoms",
        [p, p + d * r * 0.37, p + (d * 0.56 + v * 0.19) * r],
        [r * 0.022, r * 0.017, r * 0.014],
        col("f4be79"),
        5,
    )
    ball(
        "Blossoms",
        p + (d * 0.56 + v * 0.19) * r,
        d,
        0.023 * r,
        0.026 * r,
        col("bb6944"),
        5,
        3,
    )


def fruit(p, d, r, R):
    u, v = frame(d)
    if sp == 2:
        ball("Fruit", p, d, 0.002, 0.003, col("846338"))
        for i in range(34):
            h = 0.035 + 0.946 * i / 34
            a = i * 2.39996
            e = u * cos(a) + v * sin(a)
            axis = unit(e * sqrt(1 - h * h) + d * h)
            end = p + axis * R.uniform(0.009, 0.014)
            tube(
                "Fruit",
                [p, end],
                [0.00044, 0.00027],
                col("34211b") * R.uniform(0.77, 1.46),
                [5, 4, 3][lod],
            )
            for k in [-1, 1]:
                tip = end + axis * 0.0027 + d.cross(e) * k * 0.00051
                filament("Fruit", end, tip, 0.000139, col("7e5837"))
                if not lod:
                    filament(
                        "Fruit",
                        mix(tip, end, 0.25),
                        mix(tip, end, 0.47) + d.cross(e) * k * 0.00029,
                        0.00007,
                        col("978457"),
                    )
    elif sp == 5:
        color = choose(
            ["242039", "432747", "6f354f", "a64e63", "8f913c"], R.uniform(0, 1)
        )
        ball(
            "Fruit", p, d, r * 1.22, r, color, [32, 12, 7][lod], [17, 8, 5][lod], 0.024
        )
        ball("Fruit", p + d * r * 1.14, d, r * 0.076, r * 0.29, col("623b2f"))
        for j in range(5):
            e = u * cos(j * tau / 5) + v * sin(j * tau / 5)
            tube(
                "Fruit",
                [
                    p + r * (d * 0.92 + e * 0.43),
                    p + r * (d * 1.27 + e * 0.41),
                    p + r * (d * 1.46 + e * 0.59),
                ],
                [r * 0.19, r * 0.15, r * 0.016],
                col("884b43") * R.uniform(0.7, 1.1),
                5,
            )
    else:
        ball(
            "Fruit",
            p - d * 0.16 * r,
            d,
            0.83 * r,
            r,
            col("994a44"),
            [30, 12, 7][lod],
            [14, 7, 4][lod],
            0.065,
        )
        ball("Fruit", p + d * 0.31 * r, d, 0.46 * r, 0.84 * r, col("5b1c42"))
        for j in range(5):
            e = u * cos(j * tau / 5) + v * sin(j * tau / 5)
            tube(
                "Fruit",
                [
                    p + r * (d * 0.07 + e * 0.72),
                    p + r * (d * 0.48 + e * 0.83),
                    p + r * (d * 0.76 + e * 1.16),
                ],
                [0.31 * r, 0.23 * r, 0.036 * r],
                col("bc5853"),
                [7, 4, 3][lod],
            )
        for j in range([65, 21, 7][lod]):
            f = sqrt(j / 67)
            a = j * 2.39996
            e = cos(a) * u + sin(a) * v
            ball(
                "Fruit",
                p + r * (e * 0.72 * f + d * (0.77 - 0.235 * f * f)),
                d,
                0.071 * r,
                0.069 * r,
                choose(["281324", "61143d", "b52e57"], R.uniform(0, 1)),
                5,
                3,
            )


def organ(root, d, fruiting, bud=False):
    # Draw all organs using independent random streams so LOD sampling cannot move a stalk.
    R = random.Random(int(U(1, 1e8)))
    r = [0.0144, 0.036, 0.025][sp - 3 if sp >= 4 else 0] * U(0.83, 1.12)
    if fruiting:
        r = [0.009, 0.0084, 0.0078][sp - 3 if sp >= 4 else 0] * U(0.85, 1.18)
    if bud:
        r *= 0.36
    tag = "Fruit" if fruiting else "Blossoms"
    y = unit(d + 0.13 * Y)
    p = root + y * (U(0.033, 0.079) if sp == 2 else U(0.019, 0.048))
    if fruiting and sp == 5:
        p = root + unit(d - Y * 1.2) * 0.031
    if fruiting and sp == 5:
        y = unit(p - root)
    w = 0.00068 if sp == 2 else 0.00134
    tube(tag, [root, p], [w, w * 0.8], col("6d8836"), [7, 5, 4][lod])
    kind = "fruitStudy" if fruiting else "floretStudy"
    inspect = not bud
    if fruiting and sp == 5:
        # Preview the berry's colour without advancing its per-fruit stream.
        state = R.getstate()
        maturity = R.random()
        R.setstate(state)
        kind = "greenStudy" if maturity > 0.955 else "fruitStudy"
        inspect = maturity > 0.955 or 0.16 < maturity < 0.34
    with study(kind, y * 0.87 + frame(y)[0] * 0.61) if inspect else blank():
        if fruiting:
            meta["fruitCount"] += 1
            fruit(p, y, r, R)
        else:
            b = 0.0036 if sp == 2 else 0.0066
            ball(
                tag,
                p - y * b * 0.48,
                y,
                b * 0.79,
                b * 0.85,
                col("638436") if sp != 4 else col("a76057"),
                [10, 7, 4][lod],
                [7, 5, 4][lod],
                0.109,
            )
            a0, v = frame(y)
            for i in range(6):
                e = cos(i * tau / 6) * a0 + sin(i * tau / 6) * v
                filament(
                    tag,
                    p - y * b * 0.89,
                    p + b * (e * 1.28 + y * 0.02),
                    b * 0.36,
                    col("668733"),
                )
            if bud:
                ball(
                    tag,
                    p + y * b * 0.5,
                    y,
                    b,
                    b * 0.7,
                    col("c5b343") if sp == 2 else col("ca598a"),
                )
            else:
                meta["bloomCount"] += 1
                openflower(p, y, r, R)


def shrubs():
    k = [2, 4, 5].index(sp)
    age = stage
    H = [0.55, 0.91, 0.94][k] * [0.32, 1, 1.12][age]
    radius = H * [0.092, 0.093, 0.082][k]
    num = ([4, 7, 8] if sp == 2 else [3, 8, 10])[age]
    lean = rad(U(0, tau)) * [0.16, 0.12, 0.31][age]

    def spray(p, axis, L, thick, rank, az, tone):
        spread = rad(az)

        def point(t):
            return p + L * (
                axis * t
                + (Y - axis) * 0.26 * t * t
                + spread * 0.047 * sin(t * pi * 1.6)
            )

        count = ([5, 4, 3] if sp == 2 else [7, 5, 4])[rank]
        stem = (
            green(tone)
            if sp == 2 or rank == 2
            else choose(["573b2e", "815745", "95774a", "798a47"], U(0.1, 0.9))
        )
        if sp == 4 and rank:
            stem = mix(stem, col("ad503f"), 0.51)
        nodes = [point(i / count) for i in range(count + 1)]
        tube(
            "Trunk" if rank == 0 else "Twigs",
            nodes,
            [thick * (1 - 0.73 * i / count) for i in range(count + 1)],
            [
                mix(stem, green(tone + 0.23), (i / count) ** 3 * 0.57)
                for i in range(count + 1)
            ],
            [9 if not rank else 6, 5, 3][lod],
        )
        if rank and not lod:
            # Widen and taper each branch collar into its parent.
            direction = unit(nodes[1] - p)
            tube(
                "Twigs",
                [
                    p - direction * thick * 0.34,
                    p + direction * thick * 0.94,
                    p + direction * thick * 2.62,
                ],
                [1.4 * thick, 1.16 * thick, thick * 0.93],
                stem * 0.97,
                8,
            )
        for i in range(1, count + 1):
            f = i / count
            node = nodes[i]
            d = unit(node - nodes[i - 1])
            a = az + i * pi * 0.511
            has_leaves = rank > 0 or not age or f >= 0.63
            if sp == 2 and rank == 0:
                has_leaves = True
            if has_leaves:
                for j in range(2):
                    magnitude = (
                        U(0.85, 1.15) * (1.25 - 0.39 * f) * (0.68 if not age else 1)
                    )
                    leaves(
                        node,
                        d,
                        a + pi * j,
                        magnitude,
                        tone + 0.34 * f,
                        age == 2 and i < 3,
                        rank == 1 and i == 2 and not j,
                    )
            if rank < 1 and i >= 2 and i < count and (age or i >= count - 2):
                branch = unit(rad(a) * U(0.73, 1.48) + axis * 0.32 + Y * U(0.03, 0.63))
                size = L * U(0.46, 0.73) * (1.21 - 0.55 * f)
                spray(node, branch, size, thick * U(0.33, 0.55), 1, a, U(0.01, 0.61))
            elif (
                rank == 1
                and age
                and ((sp != 2 and i in (2, 3, 4)) or (sp == 2 and i == 3 and L > 0.18))
            ):
                branch = unit(rad(a) * 0.94 + axis * 0.4 + Y * U(0.14, 0.76))
                spray(node, branch, L * U(0.34, 0.59), thick * 0.43, 2, a, U(0.05, 0.6))
        if not age:
            return
        if rank == 2 and U(0, 1) < (0.56 if sp == 5 else 0.69 if sp == 4 else 0.17):
            return
        # Fruiting shoots retain some late flowers; older canes bear mostly fruit.
        mature = age == 2 and (
            meta["fruitCount"] == 0 or (meta["bloomCount"] > 0 and U(0, 1) < 0.8)
        )
        d = unit(nodes[-1] - nodes[-2])
        for j in range(3 if sp == 2 else 2 if sp == 4 else 1):
            tilt = rad(az + j * 2.39996 + U(-0.5, 0.5)) * (1.06 if j else U(0.17, 0.87))
            side = unit(d * 0.5 + Y * U(0.24, 0.69) + tilt)
            organ(nodes[-1], side, mature, j > 0 and not mature and U(0, 1) < 0.63)

    for i in range(num):
        theta = 2.39996 * i + U(-0.34, 0.34)
        ray = rad(theta)
        edge = sqrt(i / num)
        origin = ray * radius * edge
        d = unit(Y + ray * edge * U(0.79, 1.49) + lean * U(0.71, 1.38))
        L = H * U(0.87, 1.17) * (1 - 0.23 * edge)
        thick = [0.0037, 0.012, 0.0135][k] * U(0.8, 1.12) * [0.5, 1, 1.22][age]
        if sp != 2 and i:
            tube(
                "Roots",
                [V((0, -0.0004, 0)), origin * 0.69 + Y * 0.011, origin],
                [thick * 1.1, thick, thick * 0.87],
                col("795440"),
            )
        spray(origin, d, L, thick, 0, theta, U(0.04, 0.46))


def run(s, stage):
    global M, U, meta, lod, sp
    sp = s
    for lod in range(3):
        M = defaultdict(Part)
        U = random.Random(8423 + sp * 35 + stage).uniform
        meta = dict(bloomCount=0, fruitCount=0, revision=1, lod=lod)
        name = names[sp] + "-" + ["non", "no", "gia"][stage]
        if sp in [0, 1, 3]:
            grasses()
        else:
            shrubs()
        positions = np.concatenate([np.asarray(m.p) for m in M.values() if m.p])
        # Rest the lowest leaf tips on the ground.
        for m in M.values():
            m.p = [(x, max(-0.0008, y * 0.04) if y < 0 else y, z) for x, y, z in m.p]
        meta["height"] = float(positions[:, 1].max())
        meta["span"] = float(np.ptp(positions, axis=0).max())
        meta["ground"] = float(
            np.linalg.norm(
                positions[positions[:, 1] < meta["height"] * 0.04][:, [0, 2]], axis=1
            ).max()
        )
        save(OUT / (name + ("" if not lod else "-lod" + str(lod)) + ".glb"))


tex = atlas()
if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else names
    for i in args:
        for stage in range(3):
            run(names.index(i), stage)
