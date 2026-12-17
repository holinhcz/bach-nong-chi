"""Vietnamese riverbank flora. Run with Blender 4.3 in background."""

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
names = [
    "lau-bai",
    "say-song",
    "co-nen",
    "rau-mac",
    "rau-muong-nuoc",
    "luc-binh",
    "dien-dien",
]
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
        asset={"version": "2.0", "generator": "Nông Bách Chí · Ven sông"},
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
    if sp == 2:
        tilt = U(0.015, 0.12)
        twist *= 0.36
        swing *= 0.35
    if sp == 1:
        tilt = U(0.52, 0.86)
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
        if sp == 2:
            w = W * (0.94 + 0.04 * sin(4 * t)) * (1 - 0.975 * t**8)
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
                    axis(t)
                    - up * (0.06 * W * (1 - t) ** 6)
                    + w * (cross * x + normal * h),
                    tint * (1.1 if x == 0 else 1.0),
                )
            )
        rows.append(row)
    strip("Leaves", rows, 0)


def strand_root(p, d, length, width, c, count, seed):
    # Submerged trailing roots and their fine lateral rootlets.
    R = random.Random(seed).uniform
    for j in range(count):
        a = rad(j * 2.39996 + R(-0.27, 0.27))
        extent = length * R(0.5, 1.08)
        wobble = R(0, tau)

        def axis(t):
            return p + extent * (
                -Y * t
                + d * (t * t * 0.39)
                + a * (0.17 * sin(3 * t) + 0.035 * sin(11 * t + wobble) * t)
            )

        n = [10, 5, 3][lod]
        line = [axis(i / n) for i in range(n + 1)]
        tube(
            "Roots",
            line,
            [width * (1 - 0.91 * i / n) for i in range(n + 1)],
            [c * (0.69 + 0.62 * i / n) for i in range(n + 1)],
            [4, 3, 3][lod],
        )
        if lod == 2:
            continue
        k = 24 if lod == 0 else 7
        for i in range(k):
            t = (i + 1) / (k + 2) * n
            q = mix(line[int(t)], line[int(t) + 1], t % 1)
            v = rad(i * 2.39 + wobble)
            filament(
                "Roots",
                q,
                q + extent * (v * 0.076 - Y * 0.081) * (0.82 + 0.33 * cos(i * 7)),
                width * 0.32,
                c * 1.06,
            )


def plume(base, d, L, tint, ripe, seed):
    R = random.Random(seed).uniform
    u, v = frame(d)
    reed = sp == 1
    lean = rad(R(0, tau)) * 0.13 + (X * 0.48 if reed else X * 0.21)

    def axis(t):
        return base + L * (d * t + lean * t * t)

    spine = [axis(t / 10) for t in range(11)]
    tube("Blossoms", spine, [0.0023 * (1 - 0.92 * t / 10) for t in range(11)], tint)
    palette = (
        (
            ["4e2432", "904958", "ba856f", "d7b693"]
            if reed
            else ["bd9582", "e7cbb4", "fff5dd", "fffef7"]
        )
        if not ripe
        else ["9e6841", "b58c60", "e7c899", "f2dcb9"]
    )
    branches = 34 if reed else 44
    for i in range(branches):
        t = 0.948 * i / branches
        a = i * 2.39996
        out = u * cos(a) + v * sin(a)
        h = t * 10
        root = mix(spine[int(h)], spine[int(h) + 1], h % 1)
        extend = R(0.24, 0.51) * (1 - 0.76 * t)
        dir = unit(d + lean * 2 * t)

        def branch(f):
            return root + L * extend * (
                dir * f
                + out * ((0.82 if reed else 0.66) * f - 0.22 * f * f)
                - Y * (0.43 if reed else 0.175) * f**3
            )

        c = choose(palette, R(0.12, 0.95))
        shaft = [branch(t / 4) for t in range(5)]
        tube(
            "Blossoms",
            shaft,
            [0.00085, 0.00068, 0.00048, 0.00031, 0.00015],
            c * 0.83,
            [4, 3, 3][lod],
        )
        for j in range(16):
            if j % [1, 2, 4][lod]:
                continue
            h = 4 * (j + 1) / 16.05
            p = mix(shaft[int(h)], shaft[int(h) + 1], h % 1)
            e = unit(
                dir
                + out * 0.29
                + u * sin(j * 2.4) * 0.63
                + v * cos(j * 2.4) * 0.63
                - Y * (0.34 if reed else 0.04)
            )
            tip = p + e * (0.02 + 0.008 * cos(j * 26 + i))
            if reed:
                ball(
                    "Blossoms",
                    mix(p, tip, 0.5),
                    e,
                    (tip - p).length * 0.52,
                    0.0016 if lod < 2 else 0.0025,
                    c * (0.9 + 0.18 * sin(j)),
                    [4, 3, 3][lod],
                    3 if not lod else 2,
                )
            else:
                filament("Blossoms", p, tip, 0.00076 + 0.00023 * lod, c)
            kmax = [3, 2, 1][lod] if reed else [6, 3, 2][lod]
            for k in range(kmax):
                hair = unit(
                    e + u * sin(k * 4.6 + j) * 0.46 + v * cos(k * 4.6 + j) * 0.5
                )
                end = p + hair * (
                    (0.022 if reed else 0.033) + 0.011 * sin(k * 78 + j * 0.3)
                )
                filament(
                    "Blossoms",
                    p,
                    end,
                    (0.00023 + 0.00013 * lod),
                    mix(c, col("fbe8c4"), 0.19 if reed else 0.48),
                )


def cattail(p, d, L, ripe, seed):
    R = random.Random(seed).uniform
    r = R(0.0105, 0.015)
    u, v = frame(d)
    c = choose(["4c2015", "762e14", "a75326"], R(0.06, 0.98))
    # Pistillate cylinder below the thinner staminate spike and bare tip.
    n = [32, 14, 8][lod]
    pts = []
    radii = []
    cs = []
    for i in range(n + 1):
        t = i / n
        pts.append(p + d * t * L)
        radii.append(
            r * (0.51 + 0.49 * min(1, (1 - t) * 17, t * 17)) * (1 + 0.029 * sin(t * 41))
        )
        cs.append(c * (0.88 + 0.21 * sin(pi * t) + 0.041 * sin(25 * t)))
    tube("Blossoms", pts, radii, cs, [24, 12, 7][lod])
    q = pts[-1]
    tube(
        "Blossoms",
        [q, q + d * 0.03, q + d * 0.163],
        [0.0023, 0.0019, 0.0008],
        dry(0.53),
    )
    if not ripe:
        tube(
            "Blossoms",
            [q + d * h for h in [0.018, 0.026, 0.114, 0.145, 0.15]],
            [0.003, 0.0061, 0.0058, 0.004, 0.001],
            dry(0.73),
            [14, 8, 5][lod],
        )
    if lod == 2:
        return
    for i in range(1050 if not lod else 230):
        a = i * 2.39996
        t = R(0.035, 0.966)
        e = cos(a) * u + sin(a) * v
        x = p + d * L * t
        w = 0.00053 if not lod else 0.00079
        puff = ripe and sin(a + 14 * t) + sin(22 * t) + R(-0.35, 0.45) > 0.72
        base = x + r * 0.87 * e
        if puff:
            for j in range(3):
                filament(
                    "Blossoms",
                    base,
                    x
                    + e * R(0.015, 0.026)
                    + d * R(-0.014, 0.017)
                    + d.cross(e) * R(-0.006, 0.006),
                    w,
                    dry(R(0.5, 1)) * 1.13,
                )
        else:
            filament(
                "Blossoms",
                base,
                x + e * (r + 0.0013) + d * 0.0018,
                w,
                c * R(0.73, 1.48),
            )
        if not ripe and i % 3 == 0:
            x = q + d * R(0.022, 0.14)
            filament(
                "Blossoms",
                x + 0.0039 * e,
                x + 0.0075 * e + d * 0.003,
                w * 1.48,
                dry(R(0.5, 1)),
            )


def reeds():
    a = stage
    S = [2.19, 2.02, 1.38][sp]
    num = [[8, 14, 15], [9, 17, 22], [4, 9, 13]][sp][a]
    wind = unit(X + 0.23 * rad(0.76))
    tufts = 2 if sp == 0 else 1
    for i in range(num):
        e = rad(i * 2.39996)
        edge = sqrt(i / num)
        if sp == 0:
            foot = V(((i / num - 0.5) * [1.42, 2.31, 2.63][a], 0, U(-0.24, 0.24)))
        else:
            foot = e * (0.19 + 0.18 * a) * edge * U(0.75, 1.04)
        for j in range(tufts):
            origin = foot + e * j * 0.062
            mature = a > 0 and (i == 0 or U(0, 1) < 0.83) and not j
            old = a == 2 and (i == 0 or U(0, 1) < 0.59)
            tall = S * U(0.74, 1.2) * (0.49 if not a else 0.67 if not mature else 1)
            if sp == 0:
                lean = e * 0.17 + wind * [0.19, 0.38, 1.02][a] * U(0.65, 1.1)
            else:
                lean = e * edge * U(0.12, 0.34) + wind * [0.02, 0.095, 0.31][a]
            c = dry(U(0.27, 0.68)) if old else green(U(0.18, 0.5))
            rb = [0.0068, 0.0088, 0.006][sp] * U(0.81, 1.17)

            def axis(t):
                return origin + tall * (
                    Y * (t - (0.29 if sp == 0 and a == 2 else 0.042) * t**3)
                    + lean * (0.39 * t + 0.54 * t * t)
                )

            n = [8, 11, 2][sp]
            pts = [axis(t / n) for t in range(n + 1)]
            tube(
                "Trunk",
                pts,
                [rb * (1 - 0.61 * t / n) for t in range(n + 1)],
                [mix(dry(0.18), c, min(1, t * 0.52)) for t in range(n + 1)],
                [9, 5, 3][lod],
            )
            A = U(0, tau)
            for m in range(8 if sp == 2 else n - 1):
                f = m / n if sp != 2 else 0
                node = pts[m] if sp != 2 else origin + Y * 0.008
                up = unit(pts[m + 1] - node) if sp != 2 else Y
                head = rad(A + pi * m + U(-0.21, 0.21))
                if sp == 0:
                    head = unit(head * 0.78 + wind * (0.28 + 0.23 * a))
                if sp == 2:
                    head = rad(A + pi * m + 0.087 * m)
                hd = unit(head - up * head.dot(up))
                yellow = (a and m == 0 and U(0, 1) < 0.9) or (old and U(0, 1) < 0.74)
                hue = (
                    dry(U(0.15, 0.75))
                    if yellow
                    else green(U(0.10, 0.52) + 0.23 * f + 0.13 * (a == 0))
                )
                if sp == 2:
                    hue = mix(hue, col("397957"), 0.31) if not yellow else hue
                    node += hd * 0.0018 * (8 - m)
                    tube(
                        "Twigs",
                        [origin - Y * 0.004, node, node + Y * 0.02, node + Y * 0.096],
                        [0.005, 0.0054, 0.0058, 0.001],
                        hue * 0.7,
                        [7, 4, 3][lod],
                    )
                    arc = U(0.22, 0.5) + (7 - m) * 0.139 + (0.65 if yellow else 0)
                    L = S * (0.63 if not a else 1) * U(0.75, 1.16) * (0.75 + 0.05 * m)
                else:
                    r = rb * (1 - 0.61 * f)
                    tube(
                        "Twigs",
                        [node - up * 0.055, node + up * r, node + up * r * 2.64],
                        [r * 1.09, r * 1.25, r],
                        mix(hue, dry(0.4), 0.37),
                        [8, 5, 3][lod],
                    )
                    L = (
                        [1.14, 0.52][sp]
                        * U(0.75, 1.22)
                        * (0.72 if not a else 1)
                        * (1 - 0.39 * f)
                    )
                    arc = U(0.89, 1.94) if not sp else U(0.46, 1.27)
                    if m == 0:
                        arc = min(arc, 0.89)
                with (
                    study(
                        "leafStudy", unit(up.cross(hd)) * 0.62 + up * 0.86 - hd * 0.25
                    )
                    if i == 0 and j == 0 and m == 3
                    else blank()
                ):
                    blade(
                        node,
                        hd,
                        up,
                        L,
                        [0.0158, 0.019, 0.0086][sp] * U(0.78, 1.19),
                        arc,
                        hue,
                        yellow,
                    )
            if mature:
                d = unit(pts[-1] - pts[-2])
                L = [0.51, 0.326, 0.212][sp] * U(0.82, 1.18)
                with study("floretStudy", unit(d.cross(X)) + 0.15 * Y):
                    seed = int(U(1, 1e8))
                    if sp == 2:
                        cattail(pts[-1], d, L, old, seed)
                    else:
                        plume(pts[-1], d, L, c, old, seed)
                meta["bloomCount"] += 1


def aqualeaf(p, e, d, L, W, c, old):
    # The base of an arrow-shaped blade has two lobes and a recessed petiole insertion.
    w = unit(d.cross(e))
    n = unit(e.cross(w))
    twist = U(-0.48, 0.48)
    curve = U(0.09, 0.37)
    notch = U(0.26, 0.46) if sp == 3 else U(0.15, 0.34)
    rows = []
    k = [23, 11, 6][lod]
    s = [16, 8, 4][lod]
    for i in range(k + 1):
        t = i / k
        row = []
        for j in range(s + 1):
            x = j * 2 / s - 1
            if sp == 5:
                width = 0.187 + 0.81 * sin(pi * (t**0.89)) ** 0.6
                dist = (
                    t
                    - 0.014
                    - 0.085 * sin(pi * abs(x)) * (1 - t) ** 4
                    - 0.17 * x * x * t**4
                )
            else:
                width = (
                    (0.92 + 0.08 * sin(pi * t) - 0.89 * t**1.32)
                    if sp == 3
                    else (0.76 + 0.24 * sin(pi * t**0.66)) * (1 - 0.98 * t**1.84)
                )
                dist = t - 0.014 - notch * (sin(abs(x) * 2.09) ** 2.4) * (1 - t) ** 3
                if sp == 4:
                    dist += 0.086 * (x**6) * (1 - t) ** 3
            h = (
                0.17 * x * x
                + 0.043 * sin(15 * t + 4 * x) * x * x
                + 0.06 * abs(x)
                + 0.044 * sin(7 * x) * t
            )
            pt = (
                p
                + e * L * dist
                + w * (W * x * width)
                + n
                * (
                    W * width * (h + x * t * twist)
                    + L * (0.079 * sin(pi * t) - curve * t * t)
                )
            )
            tint = c * (0.87 + 0.18 * t + 0.053 * cos(13 * x + 6 * t))
            if abs(x) < 0.04:
                tint = mix(tint, col("d4df89"), 0.39)
            if old:
                tint = mix(tint, dry(0.65), max(0.0, t - 0.68) * 1.99 * abs(x))
            row.append((pt, tint))
        rows.append(row)
    strip("Leaves", rows, 1 if sp in [3, 5] else 2)


def violet(p, d, r, rng):
    # Six tepals, with a coloured eye on the upper tepal of the water hyacinth.
    U0 = rng.uniform
    floaters = sp == 5
    u = unit(Y - d * Y.dot(d))
    v = d.cross(u)
    c = choose(
        (
            ["8057c7", "bc99f1", "d1b3fa", "9985e3"]
            if floaters
            else ["4745bd", "6259d9", "9176ec", "a484df"]
        ),
        U0(0, 1),
    )
    for j in range(6):
        a = j * tau / 6 + U0(-0.053, 0.053)
        ray = u * cos(a) + v * sin(a)
        w = d.cross(ray)
        eye = floaters and j == 0
        width = U0(0.276, 0.35) if not eye else 0.45
        l = r * U0(0.89, 1.07) * (1.14 if eye else 1)
        n = [16, 8, 4][lod]
        m = [12, 6, 4][lod]
        lift = U0(0.08, 0.32)
        rows = []
        for i in range(n + 1):
            row = []
            t = i / n
            for k in range(m + 1):
                x = 2 * k / m - 1
                b = 0.044 + sin(pi * (t**1.28 * 0.957)) ** 0.69
                z = (
                    lift * t
                    + 0.113 * sin(pi * t)
                    + b * (0.11 * x * x + 0.017 * sin(14 * x + 8 * t) + 0.09 * x)
                )
                q = p + l * (
                    ray * (t - 0.078 * t**6 * x * x) + w * (x * b * width) + d * z
                )
                cc = mix(col("7041b6"), c, min(1, 0.16 + 1.35 * t))
                if eye:
                    dist = (x / 0.52) ** 2 + ((t - 0.644) / 0.27) ** 2
                    cc = mix(cc, col("5331b3"), min(1, max(0, 1.57 - dist)))
                    cc = mix(cc, col("ffdb24"), min(1, max(0, (0.32 - dist) * 6.8)))
                row.append((q, cc * (0.927 + 0.065 * cos(15 * x) + 0.091 * t)))
            rows.append(row)
        strip("Blossoms", rows, 3)
    for i in range(6):
        a = i * tau / 6
        e = cos(a) * u + sin(a) * v
        end = p + r * (d * U0(0.29, 0.52) + e * (0.32 if i == 3 else 0.17) - u * 0.1)
        tube(
            "Blossoms",
            [p, p + d * r * 0.17 + e * r * 0.12, end],
            [r * 0.022, r * 0.014, r * 0.01],
            col("e6c8f6"),
            [5, 4, 3][lod],
        )
        ball(
            "Blossoms",
            end,
            e + d,
            0.09 * r,
            0.034 * r,
            col("57348a") if i == 3 or floaters else col("ffd322"),
            [7, 5, 4][lod],
            [5, 3, 2][lod],
        )
    ball("Blossoms", p, d, 0.075 * r, 0.13 * r, col("9872d8"))


def cluster(base, scale, i):
    hyacinth = sp == 5
    lean = rad(U(0, tau)) * (0.19 if hyacinth else 0.5)
    size = (0.242 if hyacinth else 0.51) * scale
    p = base + (Y + lean) * size
    w = 0.008 if hyacinth else 0.0052
    tube(
        "Trunk",
        [base, base + size * (Y * 0.51 + lean * 0.27), p],
        [w * 1.11, w, w * 0.75],
        col("6f9b38"),
    )
    H = (0.133 if hyacinth else 0.11) * U(0.87, 1.18)
    count = int(U(11, 17)) if hyacinth else int(U(9, 15))
    axis = unit(Y + lean * 0.69)
    tube("Blossoms", [p, p + axis * H], [w * 0.75, 0.0024], col("84ac45"))
    for j in range(count):
        t = j / count
        e = rad(2.39996 * j + 0.84 * i + 1.25)
        q = p + axis * t * H
        d = unit(e + Y * (0.16 + 0.95 * t) + lean * 0.22)
        z = q + d * (0.017 if hyacinth else 0.031) * U(0.79, 1.18)
        bud = t > 0.8
        capsule = sp == 3 and stage == 2 and (j < 3 or j % 4 == 0)
        tag = "Fruit" if capsule else "Blossoms"
        tube(tag, [q, z], [0.00142, 0.0012], col("83a054"), [6, 4, 3][lod])
        if capsule:
            with study("fruitStudy", unit(d.cross(Y)) + 0.33 * d):
                ball(
                    tag,
                    z + d * 0.005,
                    d,
                    0.0066,
                    0.0047,
                    choose(["738231", "a17939", "b5b152"], U(0, 1)),
                    [15, 8, 5][lod],
                    [9, 5, 3][lod],
                    0.068,
                )
                for b in range(3):
                    a, v = frame(d)
                    filament(
                        tag,
                        z,
                        z
                        + d * 0.009
                        + 0.0044 * (a * cos(b * tau / 3) + v * sin(b * tau / 3)),
                        0.0019,
                        col("827234"),
                    )
            meta["fruitCount"] += 1
        elif bud:
            ball(
                tag,
                z + 0.007 * d,
                d,
                0.008,
                0.0047,
                col("9881c4"),
                [12, 8, 4][lod],
                [6, 4, 3][lod],
                0.075,
            )
        else:
            with study("floretStudy", d + 0.09 * Y + 0.11 * axis):
                violet(
                    z,
                    d,
                    U(0.020, 0.026) if hyacinth else U(0.011, 0.015),
                    random.Random(i * 120 + j + 773),
                )
            meta["bloomCount"] += 1


def rosettes():
    hyacinth = sp == 5
    count = ([1, 3, 7] if hyacinth else [2, 5, 7])[stage]
    centres = []
    for i in range(count):
        a = i * 2.39996 + 0.42
        p = rad(a) * sqrt(i) * (0.213 if hyacinth else 0.143)
        if i:
            parent = min(centres, key=lambda q: (q - p).length)
            tube(
                "Trunk",
                [parent, (parent + p) * 0.5 + Y * 0.008, p],
                [0.005, 0.004, 0.005],
                col("8da148"),
            )
        centres.append(p)
        H = U(0.8, 1.07) * ([0.61, 1, 0.95][stage]) * (1 - 0.26 * i / count)
        ball("Trunk", p, Y, 0.027 * H, 0.028 * H, green(0.3), 12, 6)
        with study("rootStudy", V((0.3, 0.12, 1))):
            strand_root(
                p,
                X,
                0.236 * H if hyacinth else 0.109 * H,
                0.00154 if hyacinth else 0.00089,
                col("513544") if hyacinth else col("835730"),
                19 if hyacinth else 7,
                521 + i,
            )
        blades = int(U(8, 12)) if hyacinth else int(U(7, 10))
        for m in range(blades):
            f = (m + 0.32) / blades
            v = rad(a + m * 2.39996 + U(-0.17, 0.17))
            old = stage == 2 and f < 0.22
            shade = U(0.06, 0.43) + 0.37 * f
            c = choose(["245239", "3b7e35", "78aa30", "b8d448"], shade)
            if old:
                c = mix(c, dry(U(0.32, 0.77)), U(0.28, 0.93))
            L = H * (U(0.107, 0.14) if hyacinth else U(0.28, 0.46)) * (0.83 + 0.37 * f)
            theta = (1 - f) * 1.09 + 0.091 if hyacinth else (1 - f) * 0.72 + 0.045
            d = Y * cos(theta) + v * sin(theta)
            q = p + d * L
            up = unit(v * (1.14 - f * 0.64) + Y * (0.53 + f * 0.91))
            with (
                study("leafStudy", unit(Y * 0.78 - v * 0.65) + v.cross(Y) * 0.29)
                if m == 3
                else blank()
            ):
                if hyacinth:
                    # Swollen, tapered buoyant petiole terminating at a recessed notch.
                    steps = [16, 9, 6][lod]
                    stem = [
                        mix(p, q, t / steps) - Y * (0.056 * L * sin(pi * t / steps))
                        for t in range(steps + 1)
                    ]
                    radii = [
                        H
                        * (
                            0.0046
                            + 0.019
                            * (1 - 0.34 * f)
                            * sin(pi * (t / steps) ** 0.88) ** 1.37
                        )
                        for t in range(steps + 1)
                    ]
                    tube(
                        "Twigs",
                        stem,
                        radii,
                        [mix(col("9baf4a"), c, t / steps) for t in range(steps + 1)],
                        [15, 9, 5][lod],
                    )
                else:
                    tube(
                        "Twigs",
                        [p, mix(p, q, 0.62) - v * 0.027, q],
                        [0.0065, 0.0046, 0.0038],
                        c,
                        [8, 5, 3][lod],
                    )
                size = (0.111 if hyacinth else 0.158) * U(0.76, 1.21) * H
                aqualeaf(q, up, Y, size, size * (0.52 if hyacinth else 0.33), c, old)
        if stage and (i == 0 or (i % 2 == 0 if hyacinth else i % 3 != 1)):
            cluster(p, H, i)


def funnel(p, d, r, hue):
    u, v = frame(d)
    rows = []
    n = [20, 11, 6][lod]
    m = [65, 35, 20][lod]
    for j in range(n + 1):
        t = j / n
        row = []
        for i in range(m + 1):
            a = tau * i / m
            ridge = cos(5 * a)
            w = (
                r
                * (0.099 + 0.89 * t**3.28)
                * (1 + 0.068 * ridge * t + 0.013 * cos(a * 17) * t)
            )
            z = r * (1.47 * t + 0.06 * t**3 * ridge + 0.047 * sin(9 * a) * t**6)
            pt = p + z * d + w * (u * cos(a) + v * sin(a))
            c = mix(col("8a255e"), hue, min(1, max(0, (t - 0.265) * 1.64)))
            c = mix(c, col("f9d5df"), (0.18 + 0.15 * t) * max(0, ridge) ** 5)
            row.append((pt, c))
        rows.append(row)
    strip("Blossoms", rows, 3)
    for j in range(5):
        a = j * tau / 5
        side = u * cos(a) + v * sin(a)
        tip = p + d * r * (0.98 + 0.1 * sin(j * 2.39)) + side * 0.081 * r
        tube(
            "Blossoms",
            [p + d * r * 0.12 + side * 0.095 * r, tip],
            [0.00062, 0.00036],
            col("ffe0f7"),
            [5, 4, 3][lod],
        )
        ball("Blossoms", tip, d, 0.00144, 0.00063, col("f5c770"), 6, 4)
        filament(
            "Blossoms",
            p - d * 0.002,
            p + side * 0.0045 + d * 0.009,
            0.0021,
            col("62862d"),
        )


def morning_glory():
    for i in range([2, 4, 6][stage]):
        a = (i % 2) * pi * 0.66 + 0.56 * i - 0.61
        p = rad(a) * i * 0.028
        n = [5, 9, 12][stage]
        nodes = [p]
        for j in range(n):
            nodes.append(
                nodes[-1]
                + rad(a + 0.6 * sin(j * 0.91 + i)) * U(0.066, 0.116)
                + Y * U(-0.002, 0.002)
            )
        tube(
            "Trunk",
            nodes,
            [0.0051 - 0.0024 * j / n for j in range(n + 1)],
            [mix(col("805038"), green(0.46), t / n) for t in range(n + 1)],
            [9, 6, 4][lod],
        )
        for j, q in enumerate(nodes):
            e = rad(a + 1.58 * (-1) ** j + U(-0.72, 0.72))
            v = unit(e * 0.58 + Y * U(0.24, 1.54))
            c = green(U(0.06, 0.53) + 0.28 * j / n)
            if stage == 2 and j < 3:
                c = mix(c, dry(0.37), 0.53)
            ball("Trunk", q, v, 0.0062, 0.0058, c * 0.8, 7, 4)
            if j % 2 == 0:
                with study("rootStudy", V((0.32, 0.16, 1))):
                    strand_root(
                        q, X, U(0.063, 0.117), 0.00091, col("ae875b"), 5, i * 89 + j
                    )
            L = U(0.076, 0.153) * (0.69 if not stage else 1)
            base = q + v * L
            with (
                study("leafStudy", unit(Y * 0.86 - e * 0.21) + e.cross(Y) * 0.39)
                if j == 2
                else blank()
            ):
                tube(
                    "Twigs",
                    [q, mix(q, base, 0.49) + Y * 0.02, base],
                    [0.0029, 0.0022, 0.00187],
                    c,
                    [6, 4, 3][lod],
                )
                size = U(0.093, 0.167) * (0.68 if not stage else 1)
                aqualeaf(
                    base,
                    unit(e + Y * U(0.06, 0.65)),
                    Y,
                    size,
                    size * U(0.18, 0.27),
                    c,
                    False,
                )
            if stage and j % 4 == 2:
                d = unit(v + Y * 0.59 - e * 0.39)
                p = q + d * U(0.136, 0.199)
                ripe = stage == 2 and j == 2
                tag = "Fruit" if ripe else "Blossoms"
                tube(
                    tag,
                    [q, mix(q, p, 0.61) + e * 0.023, p],
                    [0.0022, 0.00166, 0.0014],
                    green(0.33),
                )
                if ripe:
                    with study("fruitStudy", d.cross(X) + d * 0.29):
                        ball(
                            tag,
                            p + d * 0.005,
                            d,
                            0.0067,
                            0.0058,
                            dry(0.29),
                            [16, 8, 5][lod],
                            [10, 6, 3][lod],
                            0.075,
                        )
                        for l in range(5):
                            dx, dz = frame(d)
                            filament(
                                tag,
                                p,
                                p
                                + d * 0.008
                                + 0.0059
                                * (dx * cos(l * tau / 5) + dz * sin(l * tau / 5)),
                                0.003,
                                col("aa8a51"),
                            )
                    meta["fruitCount"] += 1
                else:
                    with study("floretStudy", d + e * 0.29):
                        funnel(
                            p,
                            unit(d + e * 0.18),
                            U(0.021, 0.029),
                            choose(["fffcf2", "fbedfa", "e8b9e9"], U(0, 1)),
                        )
                    meta["bloomCount"] += 1
                    bud = unit(d - e * 0.81)
                    t = p + bud * 0.036
                    tube(tag, [p, t], 0.0011, c)
                    ball(
                        tag,
                        t + bud * 0.009,
                        bud,
                        0.012,
                        0.0046,
                        col("dda3ca"),
                        8,
                        6,
                        0.08,
                    )


def pinnate(root, e, L, tint, age, seed):
    R = random.Random(seed).uniform
    pairs = int(R(15, 23))
    side = unit(e.cross(Y))
    up = unit(side.cross(e))
    roll = R(-0.84, 0.84)
    droop = R(0.14, 0.46)

    def tip(t):
        return root + L * (
            e * t
            + Y * (0.09 * sin(pi * t) - droop * t * t)
            + side * 0.06 * sin(t * 5.1)
        )

    rachis = [tip(i / (pairs + 2)) for i in range(pairs + 3)]
    tube(
        "Twigs",
        rachis,
        [0.00114 * (1 - 0.79 * i / (pairs + 3)) for i in range(pairs + 3)],
        mix(tint, col("b5c059"), 0.42),
        [5, 3, 3][lod],
    )
    for i in range(pairs):
        t = (i + 2) / (pairs + 2)
        tangent = unit(rachis[i + 3] - rachis[i + 1])
        across = side * cos(roll * t) + up * sin(roll * t)
        for sign in [-1, 1]:
            v = unit(
                across * sign + tangent * (0.28 + 0.53 * t**5) + up * R(-0.15, 0.19)
            )
            l = (
                R(0.019, 0.029)
                * (0.84 + 0.24 * sin(pi * t) - 0.23 * t**7)
                * min(1, L / 0.17)
            )
            w = l * R(0.123, 0.188)
            xdir = unit(up.cross(v))
            normal = unit(v.cross(xdir))
            p = rachis[i + 2]
            c = mix(tint, green(0.81), R(0.0, 0.15) + 0.13 * t)
            if age and R(0, 1) < 0.116:
                c = mix(c, dry(0.78), 0.72)
            rows = []
            steps = [6, 4, 2][lod]
            for j in range(steps + 1):
                a = j / steps
                row = []
                for x in ([-1, 0, 1] if not lod else [-1, 1]):
                    pt = (
                        p
                        + v * l * (a - 0.018 * (1 - a) ** 7)
                        + xdir * w * x * (0.054 + sin(pi * a**1.2) ** 0.47)
                        + normal
                        * l
                        * (0.077 * sin(pi * a) - 0.136 * a**2 + 0.016 * x * x)
                    )
                    row.append((pt, c * (0.82 + 0.22 * a + 0.11 * (x == 0))))
                rows.append(row)
            strip("Leaves", rows, 2)


def pea(p, d, R):
    # Broad reflexed standard, paired wings and a folded keel.
    u = unit(Y - d * Y.dot(d))
    v = unit(d.cross(u))
    r = R.uniform(0.019, 0.025)
    ball(
        "Blossoms",
        p,
        d,
        r * 0.18,
        r * 0.17,
        col("85a237"),
        [9, 6, 4][lod],
        [6, 4, 3][lod],
        0.09,
    )
    for j in range(5):
        a = j * 2 * pi / 5
        filament(
            "Blossoms",
            p - d * 0.001,
            p + d * 0.006 + (u * cos(a) + v * sin(a)) * 0.004,
            0.00137,
            col("8d9d44"),
        )
    for i in range(5):
        standard = i == 0
        wing = i in (1, 2)
        sign = 1 if i in [1, 3] else -1
        c = col("ffdf38") if standard else col("ffc118") if wing else col("ed910b")
        n = [11, 6, 4][lod]
        m = [10, 6, 4][lod]
        rows = []
        for j in range(n + 1):
            t = j / n
            w = 0.073 + sin(pi * (t**1.47 * 0.971)) ** 0.63
            row = []
            for k in range(m + 1):
                x = k * 2 / m - 1
                if standard:
                    pt = p + r * (
                        d * (0.89 * t - 0.54 * t**4 + 0.13 * x * x * w)
                        + u * (0.71 * t * t + 0.038 * cos(9 * x) * t**6)
                        + v * (0.45 * x * w)
                    )
                elif wing:
                    pt = p + r * (
                        d * (0.88 * t - 0.09 * t**5 * x * x)
                        + u * (0.196 * x * w + 0.088 * sin(t * 4))
                        + v * (sign * (0.23 * w + 0.08 * t - 0.06 * w * x * x))
                    )
                else:
                    pt = p + r * (
                        d * (0.92 * t - 0.04 * x * x)
                        + u * (0.19 * w * x - 0.19 * sin(t * pi) + 0.16 * t**4)
                        + v * (sign * (0.083 * w - 0.062 * x * x * w))
                    )
                shade = mix(col("c4540b"), c, min(1, t * 2.76)) * (
                    0.93 + 0.07 * sin(7 * x) + 0.07 * t
                )
                if standard:
                    shade = mix(
                        shade,
                        col("a04417"),
                        max(0, 0.58 - t) * max(0.0, cos(24 * x)) ** 6,
                    )
                row.append((pt, shade))
            rows.append(row)
        strip("Blossoms", rows, 3)
    for j in range(7):
        end = p + r * (d * 0.74 + u * 0.13 + v * (j - 3) * 0.022)
        tube(
            "Blossoms",
            [p, p + d * r * 0.41 - u * r * 0.075, end],
            r * 0.01,
            col("fff2b5"),
            3,
        )
        ball("Blossoms", end, u, r * 0.025, r * 0.018, col("df810e"), 5, 3)


def pod(root, e, R):
    L = R.uniform(0.145, 0.234)
    r = R.uniform(0.00148, 0.00212)
    tint = choose(["6e913d", "94a53d", "ba8943", "804d2f"], R.random())
    grains = int(R.uniform(22, 34))
    n = [4 * grains, 2 * grains, 16][lod]
    pts = []
    radii = []
    colors = []
    for j in range(n + 1):
        t = j / n
        b = sin(grains * t * tau)
        pts.append(
            root
            + L
            * (
                e * (0.115 * sin(t * pi) + 0.11 * t)
                - Y * (0.95 * t - 0.017 * sin(t * 4.2))
            )
        )
        radii.append(r * (1 - 0.095 * b) * (0.2 + 0.8 * min(1, t * 17, (1 - t) * 11)))
        colors.append(tint * (0.95 - 0.076 * b + 0.04 * cos(4 * t)))
    tube("Fruit", pts, radii, colors, [9, 5, 3][lod])


def sesbania():
    H = [0.55, 1.63, 2.04][stage]
    density = [2, 4, 5][stage]
    for i in range(density):
        e = rad(i * 2.39996 + 0.23)
        base = e * 0.04 * i
        scalar = H * U(0.76, 1.04)
        lean = e * (0.11 + 0.29 * i / density) + X * 0.11 * stage
        r = [0.0058, 0.012, 0.017][stage] * U(0.76, 1.14)
        n = [7, 11, 12][stage]
        nodes = [
            base
            + scalar * (Y * t / n + lean * (t / n) ** 1.44 + e * 0.038 * sin(7 * t / n))
            for t in range(n + 1)
        ]
        tube(
            "Trunk",
            nodes,
            [r * (1 - 0.78 * t / n) for t in range(n + 1)],
            [mix(col("694e30"), green(0.38), (t / n) ** 2) for t in range(n + 1)],
            [10, 6, 4][lod],
        )
        for j in range(2, n + 1):
            f = j / n
            ray = rad(j * 2.39996 + i)
            a = nodes[j]
            if j % 2 == 0 and j < n and (stage or j == 4):
                L = scalar * (1.17 - 0.74 * f) * U(0.29, 0.49)
                q = [
                    a + L * (ray * t / 6 + Y * (0.32 * t / 6 + 0.46 * (t / 6) ** 2))
                    for t in range(7)
                ]
                tube(
                    "Twigs",
                    q,
                    [r * (0.51 - 0.39 * t / 6) for t in range(7)],
                    mix(col("a07542"), green(0.17), 0.49),
                    [7, 4, 3][lod],
                )
            else:
                q = [a]
            for m, x in enumerate(q):
                if len(q) > 1 and not m:
                    continue
                h = rad(j * 2.39996 + i + (-1) ** m * U(0.69, 1.49)) if m else ray
                d = unit(h + Y * U(0.16, 0.84))
                tint = green(U(0.056, 0.53) + 0.25 * f)
                L = U(0.147, 0.238) * (0.66 if not stage else 1)
                with study("leafStudy", Y + d.cross(Y) * 0.32) if j == 3 else blank():
                    pinnate(x, d, L, tint, stage == 2, int(U(1, 1e8)))
                if not stage or (m and m not in (2, 5)) or (not m and j < 4):
                    continue
                if U(0, 1) < 0.25 and meta["bloomCount"] > 0:
                    continue
                fruit = stage == 2 and (
                    not meta["fruitCount"] or (meta["bloomCount"] and U(0, 1) < 0.63)
                )
                tag = "Fruit" if fruit else "Blossoms"
                stem = unit(h - Y * 0.48)
                stalk = x + stem * 0.062
                tube(tag, [x, stalk], [0.00162, 0.00083], green(0.47))
                k = int(U(2, 5)) if fruit else int(U(4, 8))
                for t in range(k):
                    heading = rad(2.4 * t + j)
                    org = mix(x, stalk, 0.28 + 0.72 * t / k)
                    z = org + (0.02 * heading + 0.009 * h - 0.008 * Y)
                    tube(tag, [org, z], [0.00089, 0.00067], green(0.48), [5, 4, 3][lod])
                    R = random.Random(int(U(1, 1e7)))
                    if fruit:
                        with study("fruitStudy", unit(heading.cross(Y)) + 0.19 * Y):
                            pod(z, heading, R)
                        meta["fruitCount"] += 1
                    elif t == k - 1:
                        ball(
                            tag,
                            z + heading * 0.003,
                            heading,
                            0.0062,
                            0.0033,
                            col("dfb433"),
                        )
                    else:
                        direction = unit(heading - Y * U(0.34, 0.92))
                        with study(
                            "floretStudy",
                            direction + Y * 0.57 + direction.cross(Y) * 0.8,
                        ):
                            pea(z, direction, R)
                        meta["bloomCount"] += 1


def run(s, age):
    global M, U, meta, lod, sp, stage
    stage = age
    sp = s
    for lod in range(3):
        M = defaultdict(Part)
        U = random.Random(32982 + sp * 55 + stage).uniform
        meta = dict(bloomCount=0, fruitCount=0, revision=1, lod=lod)
        name = names[sp] + "-" + ["non", "no", "gia"][stage]
        if sp < 3:
            reeds()
        elif sp in [3, 5]:
            rosettes()
        elif sp == 4:
            morning_glory()
        else:
            sesbania()
        if sp < 3 or sp == 6:
            for m in M.values():
                m.p = [
                    (x, max(-0.0009, y * 0.045) if y < 0 else y, z) for x, y, z in m.p
                ]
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


tex = atlas()
if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else names
    for i in args:
        for a in range(3):
            run(names.index(i), a)
