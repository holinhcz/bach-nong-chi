"""Vietnamese pond and paddy flora. Blender 4.3, metric, Y up."""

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
names = "sen-hong sung-tim rau-dua-nuoc co-man-trau co-gung co-gau co-long-vuc".split()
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
            for i in range(175):
                x = U(0.01, 0.99)
                ph = U(0, 6)
                line(
                    [(x + 0.003 * sin(j * 0.54 + ph), j / 36) for j in range(37)],
                    U(177, 248),
                    int(U(1, 6)),
                )
            for i in range(520):
                x = U(0, 1)
                y = U(0, 1)
                line([(x, y), (x + 0.001, y + U(0.003, 0.02))], U(133, 236), 2)
            for i in range(9):
                line([(i / 8, 0), (i / 8, 1)], 187, 6)
                line([(i / 8 + 0.002, 0), (i / 8 + 0.002, 1)], 255, 2)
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
            m.filter(ImageFilter.GaussianBlur(0.53)).resize(
                (512, 512), Image.Resampling.LANCZOS
            ),
            (cell % 2 * 512, cell // 2 * 512),
        )
    b = io.BytesIO()
    image.point(lambda x: 4 * (x // 4)).save(b, format="PNG")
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
        asset={"version": "2.0", "generator": "Nông Bách Chí · Ao làng và bờ ruộng"},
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
        if len(m.f) == 0:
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


L, T, B, F, R, VN = "Leaves", "Twigs", "Blossoms", "Fruit", "Roots", "Veins"


def N(a, b, c):
    return (a, b, c)[lod]


def steps(n):
    return [j / n for j in range(n + 1)]


def bow(p, q, bend, t):
    return mix(p, q, t) + bend * (4 * t * (1 - t))


def cord(tag, p, q, bend, r, r2, c, n=None, k=None):
    t = steps(n or N(12, 7, 4))
    tube(
        tag,
        [bow(p, q, bend, j) for j in t],
        [mix(r, r2, j) for j in t],
        [c * (0.78 + 0.24 * j) for j in t],
        k,
    )


def plane(d, a):
    u, v = frame(d)
    return u * cos(a) + v * sin(a)


def roots(p, sz, num=12):
    # Root tips curve downward, with smaller laterals on the proximal half.
    for i in range(num):
        e = rad(i * 2.4 + U(-0.3, 0.3))
        l = sz * U(0.52, 1.23)
        r = sz * U(0.008, 0.018)
        c = choose(["754024", "b87c50", "e8c089"], U(0.08, 0.98))

        def at(t):
            return p + l * (
                e * (0.53 * t + 0.08 * sin(8 * t))
                - Y * (0.37 * t + 0.51 * t * t)
                + Y.cross(e) * (0.045 * sin(11 * t))
            )

        a = steps(N(14, 7, 4))
        tube(R, [at(t) for t in a], [r * (1 - 0.89 * t) for t in a], c, N(5, 4, 3))
        if not lod:
            for j in range(2, 12):
                q = at(j / 14)
                h = rad(j * 2.4 + i)
                filament(
                    R,
                    q,
                    q + l * (h * 0.124 - Y * 0.169),
                    r * 0.42,
                    c * 1.23,
                    q + h * l * 0.117 - Y * l * 0.041,
                )


def petal(p, d, h, length, width, spread, arch, colors, curve=0.09, sharp=0.78, tag=B):
    # Longitudinal camber, transverse cup, rolled edge and a slight twist.
    side = unit(d.cross(h))
    phase = U(0, tau)
    twist = U(-0.18, 0.18)
    rows = []
    k = N(12, 6, 4)
    for t in steps(N(20, 10, 6)):
        a = spread * t + arch * sin(pi * t)
        rise = sqrt(max(0.034, 1 - spread**2)) * t - 0.36 * arch * t * t
        center = p + length * (
            h * a + d * rise + side * 0.032 * t * t * sin(phase + 2 * t)
        )
        w = width * (0.012 + sin(pi * t**1.19) ** sharp)
        cc = choose(colors, t)
        row = []
        for ix in range(k + 1):
            x = ix * 2 / k - 1
            z = curve * x * x + x * twist + 0.037 * sin(phase + 7 * t + 4 * x) * x * x
            q = center + w * (
                side * x + (d * spread - h * sqrt(max(0.02, 1 - spread**2))) * z
            )
            row.append((q, cc * (1 - 0.103 * abs(x) + 0.049 * cos(11 * x + t * 1.8))))
        rows.append(row)
    strip(tag, rows, 3)


def axis_body(tag, p, d, h, width, profile, colors, k):
    rows = []
    for i, r in enumerate(profile):
        t = i / (len(profile) - 1)
        rows.append(
            [
                (
                    p + d * h * t + plane(d, tau * x) * width * r,
                    choose(colors, t) * (0.965 + 0.035 * cos(x * 35)),
                )
                for x in steps(k)
            ]
        )
    strip(tag, rows, 0)


def pad(p, d, a, r, floating, age):
    u = unit(rad(a) - d * d.dot(rad(a)))
    v = d.cross(u)
    phase = U(0, tau)
    n = 16 if not sp else 14
    tones = (
        ["26574e", "347369", "5b976b", "86b556"]
        if not sp
        else ["103931", "155435", "347234", "648c34"]
    )
    if age:
        tones = ["73512c", "968131", "b7a042", "dac653"]

    def at(t, w):
        th = (0.167 + w * (tau - 0.334)) if sp else tau * w
        h = u * cos(th) + v * sin(th)
        ring = 0.027 * sin(5 * th + phase) + 0.057 * sin(3 * th + 2 * phase)
        serr = 0.024 * ((53 * w) % 1) ** 1.4 if sp else 0.0
        x = t * (1 + ring + serr + (0.138 * cos(th) if sp else -0.052 * sin(th)))
        wave = (
            0.079 * sin(4 * th + phase)
            + 0.053 * sin(7 * th)
            + 0.02 * sin(16 * th + phase)
        )
        z = (
            0.04 * t**7 + wave * 0.17 * t**4
            if floating
            else 0.046 * t + 0.246 * t * t + wave * t**3
        )
        z -= 0.012 * cos(tau * n * w) * sin(t * pi)
        return p + r * (x * h + z * d)

    with study("leafStudy", unit(d + 0.56 * rad(a + 1))):
        rows = []
        k = N(224, 112, 56) if sp else N(160, 80, 48)
        for x in steps(N(19, 11, 6)):
            t = 0.008 + 0.992 * x
            row = []
            for j in range(k + 1):
                w = j / k
                mottled = sin(w * 72 + 3 * sin(t * 8)) * cos(t * 21 + cos(w * 57) * 3)
                cc = choose(
                    tones,
                    0.37
                    + 0.21 * t
                    + 0.14 * sin(t * 8 + w * tau * 3)
                    + 0.105 * mottled
                    + 0.078 * sin(tau * n * w),
                )
                if sp and mottled > 0.52:
                    cc = mix(cc, col("843f38"), 0.74 * (mottled - 0.52) * 2)
                if t > 0.999:
                    cc = mix(cc, col("d6b957" if not sp else "9c6043"), 0.44)
                row.append((at(t, w), cc))
            rows.append(row)
        strip(L, rows, 0)
        ball(L, p, d, r * 0.014, r * 0.048, col("b4c058" if not sp else "73943d"))
        for j in range(n):
            w = j / n
            tvals = steps(N(19, 10, 6))
            vein = col("a5bf70" if not sp else "79a354")
            pts = [at(0.008 + t * 0.955, w) + d * r * 0.0014 for t in tvals]
            tube(VN, pts, [r * (0.0058 - 0.005 * t) for t in tvals], vein, N(5, 3, 3))
            if not lod:
                for side in (-1, 1):
                    if sp and not j and side < 0:
                        continue
                    for i in range(4, 17, 2):
                        t = i / 19 * 0.955 + 0.008
                        b = [
                            at(t + x * 0.128, w + side * x * 0.46 / n) + d * r * 0.001
                            for x in steps(6)
                        ]
                        tube(
                            VN,
                            b,
                            [r * (0.00177 - 0.00148 * x) for x in steps(6)],
                            vein * 0.88,
                            3,
                        )


def receptacle(p, d, scale, old):
    tag = F if old else B
    r = scale * (0.052 if old else 0.018)
    h = r * 1.02
    palette = ["55452a", "977432", "b7a252"] if old else ["de7913", "ffb421", "ffdb44"]
    axis_body(
        tag,
        p,
        d,
        h,
        r,
        [0.11, 0.38, 0.63, 0.79, 0.90, 0.973, 1, 0.998, 0.92],
        palette,
        N(49, 24, 14),
    )
    top = p + d * h
    ball(
        tag,
        top - d * r * 0.042,
        d,
        r * 0.081,
        r * 0.954,
        col(palette[-1]),
        N(44, 22, 12),
        N(10, 6, 4),
    )
    for ring, (count, dist) in enumerate([(1, 0), (6, 0.372), (11, 0.739)]):
        for j in range(count):
            a = tau * j / count + ring * 0.59 + 0.047 * sin(j * 11.42)
            z = (
                top
                + d * (0.034 - 0.034 * dist**2) * r
                + plane(d, a) * ((dist + 0.018 * cos(j * 4.28)) * r)
            )
            size = r * (0.125 + 0.013 * sin(j * 13.44 + ring))
            ball(
                tag,
                z,
                d,
                r * 0.031,
                size * 1.135,
                col("473221" if old else "ea8a0c"),
                N(15, 8, 5),
                N(5, 4, 3),
            )
            if old and j == 5 and ring == 2:
                continue
            hue = (
                choose(
                    ["65522a", "818637", "a3a84b"], 0.48 + 0.46 * sin(j * 7.3 + ring)
                )
                if old
                else col("ecd242")
            )
            ball(
                tag,
                z - d * r * 0.027,
                d,
                r * (0.106 if old else 0.083),
                size * 0.94,
                hue,
                N(14, 7, 5),
                N(9, 5, 3),
            )
            ball(
                tag,
                z + d * r * (0.078 if old else 0.055),
                d,
                r * 0.009,
                r * 0.021,
                col("493423" if old else "886631"),
                N(7, 4, 3),
                N(4, 3, 2),
            )


def bloom(p, d, s, bud):
    violet = ["fff4c6", "cabbfc", "9060da", "6223bd", "50229f"]
    pink = ["ffe797", "fff5de", "ffdfdf", "fa97b8", "e13977"]
    sep = ["426329", "57932e", "aac045", "983f3e"]
    c = violet if sp else pink
    eye = unit(d * (0.65 if bud else 1.65) + rad(0.97))
    with study("budStudy" if bud else "floretStudy", eye):
        meta["budCount" if bud else "bloomCount"] += 1
        ball(B, p, d, 0.013 * s, 0.013 * s, col("849737"))
        if bud:
            for i in range(2):
                n = [6, 5][i]
                for j in range(n):
                    petal(
                        p - d * 0.007 * s * i,
                        d,
                        plane(d, tau * j / n + i * 0.43),
                        s * (0.108 - i * 0.021),
                        s * (0.016 if sp else 0.024),
                        0.048 + i * 0.059,
                        0.179 if sp else 0.246,
                        c if not i else sep,
                        0.43,
                        0.67,
                    )
            ball(
                B,
                p + 0.038 * s * d,
                d,
                0.039 * s,
                (0.013 if sp else 0.021) * s,
                col(c[3]),
            )
            return
        for k, n in enumerate([4, 10, 10, 9] if sp else [5, 7, 6, 5]):
            for j in range(n):
                h = plane(d, tau * (j + U(-0.063, 0.063)) / n + 1.722 * k)
                spread = [0.989, 0.953, 0.788, 0.525][k] + U(-0.036, 0.011)
                size = [0.081, 0.112, 0.102, 0.084][k] * U(0.927, 1.08)
                petal(
                    p + d * s * (k - 1) * 0.003,
                    d,
                    h,
                    s * size,
                    s * size * (0.155 if sp else 0.382),
                    spread,
                    U(0.028, 0.133),
                    c if k else sep,
                    0.28,
                    0.96 if sp else 0.665,
                )
        if not sp:
            receptacle(p, d, s, False)
        else:
            ball(B, p + 0.012 * s * d, d, 0.012 * s, 0.012 * s, col("eda911"))
        count = N(102, 58, 29) if not sp else N(76, 46, 23)
        for j in range(count):
            t = j / count
            h = plane(d, 2.4 * j)
            a = p + h * s * 0.009 + d * s * 0.003
            q = (
                p
                + (
                    h * (0.038 - 0.023 * t)
                    + d * (0.024 + 0.016 * t + 0.004 * cos(j * 13.7))
                )
                * s
            )
            if sp:
                tip = unit(d + h * 0.37)
                tube(
                    B,
                    [a, mix(a, q, 0.68), q],
                    [s * 0.0024, s * 0.0029, s * 0.0012],
                    col("ffbb0c"),
                    N(6, 4, 3),
                )
                ball(
                    B,
                    q,
                    tip,
                    s * 0.009,
                    s * 0.00178,
                    choose(["663dba", "c790db", "ffdf48"], t * 1.63),
                    N(7, 4, 3),
                    N(6, 3, 2),
                )
            else:
                cord(
                    B,
                    a,
                    q,
                    h * s * 0.004,
                    s * 0.00091,
                    s * 0.00064,
                    col("ffd847"),
                    N(5, 3, 2),
                    N(5, 3, 3),
                )
                ball(
                    B,
                    q,
                    unit(q - a),
                    s * 0.0035,
                    s * 0.00139,
                    col("f5a21d"),
                    N(7, 4, 3),
                    N(5, 3, 2),
                )
                ball(
                    B,
                    q + unit(q - a) * 0.0036 * s,
                    d,
                    s * 0.00115,
                    s * 0.00104,
                    col("fff2c6"),
                    N(6, 4, 3),
                    N(4, 3, 2),
                )


def pond():
    o = Y * (-0.188 if sp else -0.244)
    with study("rootStudy", unit(rad(1.12) + Y * 0.52)):
        for j in [-1, 0, 1]:
            p = o + X * j * 0.063
            ball(
                R,
                p,
                X,
                0.043,
                0.023,
                col("967046" if sp else "dac486"),
                N(16, 9, 6),
                N(12, 6, 4),
                0.048,
            )
            roots(p, 0.069, 9)

    def peduncle(q, e, r):
        a = o + X * U(-0.078, 0.078)
        bend = e * U(-0.067, 0.043) + Y.cross(e) * U(-0.062, 0.065)
        cord(
            T,
            a,
            q,
            bend,
            r * 1.24,
            r,
            col("a35548" if sp else "809931"),
            N(23, 14, 8),
            N(12, 7, 5),
        )
        if not sp and not lod:
            for j in range(7, 23):
                p = bow(a, q, bend, j / 23)
                h = rad(j * 2.4)
                filament(
                    T,
                    p + h * r * 0.79,
                    p + h * r * 1.64 - Y * r * 0.46,
                    r * 0.36,
                    col("968331"),
                )

    count = ([5, 9, 10] if not sp else [5, 7, 8])[stage]
    phase = U(0, tau)
    for j in range(count):
        a = phase + tau * (j + U(-0.065, 0.065)) / count
        e = rad(a)
        floating = sp or j % 3 == 0 or (stage == 0 and j % 2 == 0)
        r = U(0.111, 0.155) if sp else U(0.155, 0.232)
        if not stage:
            r *= 0.82
        dist = (0.282 if sp else 0.382) * U(0.938, 1.15) * (0.86 if not stage else 1.0)
        if sp:
            # Offset each leaf by a separate petiole length, keeping the floating pads apart.
            dist = [
                (0.158, 0.277, 0.225, 0.313, 0.217),
                (0.165, 0.327, 0.207, 0.346, 0.269, 0.201, 0.339),
                (0.334, 0.198, 0.352, 0.246, 0.343, 0.199, 0.327, 0.224),
            ][stage][j]
            r = min(r, 0.106 if dist < 0.23 else 0.138)
        height = (
            0.004
            if floating
            else (0.37 - 0.139 * e.z + U(-0.12, 0.095)) * (0.69 if not stage else 1)
        )
        q = e * dist + Y * height
        d = Y if floating else unit(Y + rad(a + U(-0.81, 0.76)) * U(0.22, 0.81))
        peduncle(q, e, 0.0051 if sp else 0.0064)
        pad(q, d, a + pi + U(-0.37, 0.37), r, floating, stage == 2 and j == 1)
    for i in range([1, 3, 4][stage]):
        e = rad([1.38, 3.21, 5.51, 4.12][i] + U(-0.18, 0.18))
        dist = [0.071, 0.214, 0.198, 0.132][i] * (0.61 if sp else 1)
        pod = stage == 2 and i in [0, 2]
        bud = not stage or i == 1
        h = ([0.122, 0.084, 0.157, 0.082] if sp else [0.67, 0.511, 0.648, 0.543])[i]
        if not stage:
            h *= 0.65
        if pod and sp:
            h = -0.068
        q = e * dist + Y * h
        d = unit(Y + rad(1.31 + i * 1.74) * (0.84 if pod else 0.28))
        peduncle(q, e, 0.0056 if sp else 0.0074)
        if pod:
            with study("fruitStudy", unit(d + rad(0.52))):
                meta["fruitCount"] += 1
                if sp:
                    ball(
                        F,
                        q,
                        d,
                        0.032,
                        0.023,
                        col("717e3f"),
                        N(19, 10, 6),
                        N(12, 6, 4),
                        0.046,
                    )
                    for k in range(13):
                        h = plane(d, k * tau / 13)
                        cord(
                            F,
                            q + d * 0.031,
                            h * 0.024 + q + d * 0.017,
                            h * 0.002,
                            0.0016,
                            0.001,
                            col("754529"),
                            4,
                        )
                else:
                    receptacle(q, d, 1, True)
        else:
            bloom(q, d, (0.69 if sp else 1.0) * U(0.94, 1.12), bud)


def waterleaf(p, e, age, senescent):
    d = unit(e + Y * U(0.41, 1.21))
    side = unit(Y.cross(d))
    up = d.cross(side)
    size = U(0.051, 0.091) * (0.72 if age > 0.77 else 1)
    q = p + d * size * 0.18
    c = choose(
        ["18492b", "307337", "65a030", "b4c640"], 0.21 + age * 0.61 + U(-0.1, 0.13)
    )
    if senescent:
        c = mix(c, col("bd6b21"), 0.69)
    with study("leafStudy", unit(up + Y * 0.62 + side * 0.14)):
        tube(T, [p, q + d * 0.0012], [0.00135, 0.00088], col("8da238"))
        skew = U(-0.16, 0.16)
        curl = U(0.19, 0.56)

        def at(t, x):
            w = 0.009 + sin(pi * t**1.33) ** 0.655
            return q + size * (
                t * d
                + side * (0.209 * w * x + 0.045 * sin(pi * t))
                + up
                * (
                    0.053 * w * x * x
                    + skew * x * w * 0.37
                    - curl * t * t
                    + 0.009 * sin(18 * t) * x * x
                )
            )

        rows = []
        for t in steps(N(22, 11, 6)):
            rows.append(
                [
                    (
                        at(t, x),
                        mix(c, col("e3dd98"), 0.47 if x == 0 else 0.012)
                        * (0.88 + 0.14 * t + 0.046 * sin(t * 44 - abs(x) * 5)),
                    )
                    for x in [2 * j - 1 for j in steps(N(6, 4, 2))]
                ]
            )
        strip(L, rows, 2)
        if not lod:
            rib = mix(c, col("ebe287"), 0.53)
            for i in range(1, 8):
                for j in (1, -1):
                    pts = [
                        at(i * 0.097 + 0.219 * t, 0.891 * j * t) + up * 0.00003
                        for t in steps(5)
                    ]
                    strip(
                        VN,
                        [
                            [
                                (q + d * size * 0.0031 * (1 - 0.76 * k / 5) * x, rib)
                                for x in [-1, 1]
                            ]
                            for k, q in enumerate(pts)
                        ],
                        0,
                    )


def waterbloom(q, d, kind):
    c = col("b9923c") if kind == 2 else col("81a234")
    tag = F if kind == 2 else B
    l = [0.014, 0.019, 0.036][kind]
    p = q + d * l
    with study(
        ["budStudy", "floretStudy", "fruitStudy"][kind],
        unit(d * 0.72 + rad(0.93)) if kind != 1 else unit(d * 1.79 + rad(0.93)),
    ):
        meta[["budCount", "bloomCount", "fruitCount"][kind]] += 1
        axis_body(
            tag,
            q,
            d,
            l,
            0.00294 if kind == 2 else 0.00155,
            [0.55, 0.75, 0.82, 0.93, 1, 0.98, 0.97, 0.81],
            ["758839", "b3772d" if kind == 2 else "b5c449"],
            N(15, 8, 5),
        )
        ball(tag, p, d, 0.00165, 0.00254, c)
        for j in range(5):
            h = plane(d, (j + 0.5) * tau / 5)
            petal(
                p - d * 0.0021,
                d,
                h,
                0.007,
                0.00194,
                0.989 if kind == 1 else 0.55,
                0.082,
                ["6b8b35", "a28837"],
                0.18,
                0.82,
                tag,
            )
        if kind == 2:
            if not lod:
                for j in range(10):
                    h = plane(d, j * tau / 10)
                    tube(
                        F,
                        [
                            mix(q, p, t) + h * 0.00284 * (0.65 + 0.37 * sin(t * 2.1))
                            for t in steps(7)
                        ],
                        0.00019,
                        col("db9c44"),
                        4,
                    )
            return
        if not kind:
            ball(B, p + d * 0.0039, d, 0.0047, 0.00376, col("f5eab7"))
            for j in range(5):
                petal(
                    p,
                    d,
                    plane(d, j * tau / 5),
                    0.009,
                    0.003,
                    0.062,
                    0.42,
                    ["8c9930", "709134", "d8dc97"],
                    0.34,
                    0.74,
                )
            return
        for j in range(5):
            h = plane(d, j * tau / 5)
            petal(
                p,
                d,
                h,
                U(0.011, 0.0135),
                0.00634,
                0.976,
                U(0.025, 0.116),
                ["ffc21c", "ffe020", "fffff2", "fffefe", "fffdee"],
                0.21,
                0.48,
            )
        ball(B, p, d, 0.00162, 0.00282, col("ffd31b"))
        for j in range(10):
            h = plane(d, j * tau / 10)
            top = p + 0.0032 * h + d * (0.003 if j % 2 else 0.0042)
            tube(B, [p, top], 0.00021, col("ffbe19"), N(6, 4, 3))
            ball(B, top, h, 0.00085, 0.00037, col("e99709"))
        tube(B, [p, p + d * 0.0049], 0.00045, col("ffdc4a"))
        ball(B, p + 0.005 * d, d, 0.00056, 0.00108, col("f1db4b"))


def creeper():
    meta["nodeCount"] = 1

    def runner(p, a, n, l, branch=False):
        e = rad(a)
        side = Y.cross(e)
        phase = U(0, 6)
        prev = None
        for j in range(n):
            t = j / (n - 1)
            e = rad(a + sin(phase + t * 6) * 0.48)
            if j:
                q = (
                    p
                    + e * l * U(0.84, 1.18)
                    + Y
                    * (
                        0.001
                        + 0.132 * l * sin(t * 7 + phase)
                        + 0.101 * max(0, t - 0.69)
                        - p.y
                    )
                )
                cord(
                    T,
                    p,
                    q,
                    Y * 0.003,
                    0.00381 - 0.002 * t,
                    0.00366 - 0.002 * t,
                    choose(["a0472d", "ae7138", "97b13a"], t),
                    N(8, 5, 3),
                )
                prev = p
                p = q
            h = unit(Y.cross(e) * (-1) ** j + e * 0.26)
            with study("nodeStudy", unit(Y + e)) if j == 2 else blank():
                ball(T, p, e, 0.0054, 0.00463, col("a58738"))
                if j < n - 2:
                    with study("rootStudy", unit(e + Y * 0.24)):
                        roots(p, 0.052, 7)
                        for k in range(5):
                            d = unit(rad(k * 2.4 + j) - Y * U(0.41, 1.25))
                            sz = U(0.011, 0.023)
                            ball(
                                R,
                                p + d * sz * 0.51,
                                d,
                                sz * 0.583,
                                0.00351,
                                col("fff2cb"),
                                N(10, 6, 4),
                                N(8, 4, 3),
                                0.067,
                            )
                waterleaf(p, h, t, stage == 2 and j == 1)
                if j >= n - 2:
                    waterleaf(p, unit(e * 0.79 - h), 0.98, False)
                if j > 0 and j < n - 1:
                    if j == n - 2:
                        kind = 0
                    elif not stage:
                        continue
                    elif stage == 2 and j % 3 != 0:
                        kind = 2
                    else:
                        kind = 1
                    d = unit(Y * 1.68 + e * 0.34 + h * 0.51)
                    q = p + d * U(0.019, 0.044)
                    cord(
                        T, p, q, h * 0.003, 0.00132, 0.00103, col("9d9939"), N(6, 4, 2)
                    )
                    waterbloom(q, d, kind)
            if not branch and stage and j in [2, 5] and j < n - 2:
                runner(p, a + (-1) ** j * 1.321, 4 + stage, 0.045, True)

    zero = Y * 0.001
    runner(zero, 0.26, [5, 8, 10][stage], 0.056)
    runner(zero, 3.44, [3, 6, 7][stage], 0.05, True)
    if stage:
        runner(zero, -1.52, 5 + stage, 0.052, True)


# Poaceae and Cyperaceae
def grassleaf(p, e, axis, size, width, tone, lean, fall, detail=False):
    e = unit(e)
    side = unit(Y.cross(e))
    phase = U(0, tau)
    twist = U(-0.93, 0.93)
    swing = U(-0.26, 0.26)

    def at(t, x):
        a = lean + t * fall
        # Integral of a rotating tangent: a real bent blade keeps its length.
        center = p + size * (
            (axis * (sin(a) - sin(lean)) + e * (cos(lean) - cos(a))) / fall
            + side * swing * t * t
        )
        tangent = unit(axis * cos(a) + e * sin(a) + side * 2 * swing * t)
        across = unit(side - tangent * tangent.dot(side))
        up = unit(tangent.cross(across))
        rot = twist * t + 0.086 * sin(phase + t * 8)
        u = across * cos(rot) + up * sin(rot)
        v = up * cos(rot) - across * sin(rot)
        profile = (
            (1 - 0.32 * t**6)
            * (0.61 + 0.39 * sin(t * pi) ** 0.63)
            * (1 - t**14) ** 0.38
            if sp == 4
            else (0.762 + 0.33 * sin(pi * t)) * (1 - t**1.63) ** 0.93
        )
        w = width * (0.006 + profile)
        z = (
            0.33 * abs(x)
            + 0.16 * x * x
            + 0.079 * x * sin(t * 18 + phase)
            + 0.04 * sin(t * 53) * x * x
        )
        if sp == 5:
            z = 0.52 * abs(x) + 0.06 * x * x
        return center + w * (u * x + v * z)

    c = choose(["153d2b", "286331", "518c30", "89ac3d", "b7c552"], tone)
    if sp == 5:
        c = mix(c, col("184325"), 0.24)
    old = stage == 2 and U(0, 1) < 0.215
    if old:
        c = mix(c, col("b18737"), 0.65)
    rib = mix(c, col("eee39b"), 0.49)
    with (
        study("leafStudy", unit(Y * 0.87 + side * 0.55 - e * 0.63))
        if detail
        else blank()
    ):
        rows = []
        for t in (
            [x * 0.96 for x in steps(N(27, 14, 8))] + [0.984, 0.996, 1.0]
            if sp == 4
            else steps(N(27, 14, 8))
        ):
            cc = mix(
                c, dry(0.78), max(0, t - 0.79) * 4 if old else max(0, t - 0.949) * 6
            )
            row = []
            for v in steps(N(8, 4, 2)):
                x = 2 * v - 1
                row.append(
                    (
                        at(t, x),
                        mix(cc, rib, 0.68 if x == 0 else 0.11 * abs(x))
                        * (0.827 + 0.229 * t + 0.03 * cos(t * 31 + x)),
                    )
                )
            rows.append(row)
        strip(L, rows, 0)
        if detail and not lod:
            for k in [-1, 1]:
                for j in [0.42, 0.74, 0.967]:
                    strip(
                        VN,
                        [
                            [
                                (at(t, k * (j + x)), mix(c, rib, 0.53))
                                for x in [-0.018, 0.018]
                            ]
                            for t in steps(27)
                        ],
                        0,
                    )


def glume(p, d, side, l, w, c, tag, awn=0):
    # Two folded bracts enclose a grain, paler along their ridges.
    side = unit(side - d * d.dot(side))
    normal = d.cross(side)
    if not lod and "grainStudy" not in meta:
        # The inspected spikelet is part of the inflorescence. Two keeled bracts
        # clasp a floret, with longitudinal nerves rolled into the margins.
        ball(
            tag,
            p + d * l * 0.428,
            d,
            l * 0.443,
            w * 0.694,
            mix(c, dry(0.92), 0.33),
            16,
            12,
        )
        for sign in [-1, 1]:
            rows = []
            for t in steps(18):
                width = 0.018 + sin(pi * t**0.88) ** 0.73
                row = []
                for u in steps(18):
                    x = 2 * u - 1
                    z = (
                        0.94 - 0.933 * abs(x) ** 1.69 + 0.053 * cos(4 * pi * x)
                    ) * width + 0.176 * t * t
                    point = (
                        p
                        + d * t * l * (0.942 + 0.058 * sign)
                        + w * (side * x * width + normal * sign * z)
                    )
                    color = mix(
                        c,
                        dry(0.92),
                        0.092
                        + 0.32 * t * t
                        + 0.38 * abs(x) ** 6
                        + 0.17 * cos(x * pi * 4) ** 8,
                    )
                    row.append((point, color * (0.65 + 0.45 * t)))
                rows.append(row)
            strip(tag, rows, 0)
        if tag == B:
            for j in range(3):
                h = plane(d, j * tau / 3)
                end = p + d * l * (0.71 + 0.09 * j) + h * w * 1.31
                cord(
                    tag,
                    p + d * 0.39 * l,
                    end,
                    d * 0.18 * l,
                    w * 0.057,
                    w * 0.038,
                    col("eedda2"),
                    8,
                    5,
                )
                ball(
                    tag,
                    end,
                    unit(h + d * 0.52),
                    l * 0.103,
                    w * 0.129,
                    col("f8b92c"),
                    9,
                    6,
                    0.136,
                )
        if awn:
            base = p + d * l * 0.9 + normal * w * 0.54
            cord(
                tag,
                base,
                base + unit(d + normal * 0.26) * awn,
                normal * w * 0.23,
                w * 0.121,
                w * 0.012,
                mix(c, dry(0.94), 0.43),
                9,
                6,
            )
        return

    rows = N(4, 2, 2)
    k = N(6, 4, 3)
    m = M[tag]
    b = len(m.p)
    for i in range(rows + 1):
        t = i / rows
        r = w * (0.021 + sin(pi * t**0.91) ** 0.627)
        center = p + d * l * t + normal * w * 0.32 * sin(pi * t)
        for j in range(k):
            a = j * tau / k
            v = cos(a)
            z = sin(a)
            cc = mix(c, dry(0.96), (0.39 if not j else 0.092) * t + 0.26 * t * t)
            m.point(
                center + r * (side * v + normal * z * 0.72),
                cc * (0.76 + 0.368 * t + 0.113 * cos(a * 2)),
            )
    m.join(b, rows + 1, k, True)
    if not lod:
        # Secondary lemma, tipped away from the main keel.
        q = p + normal * w * 0.015
        strip(
            tag,
            [
                [
                    (
                        q
                        + d * (l * 0.92 * t)
                        + normal * w * (0.976 * sin(pi * t) + 0.242 * t)
                        + side * w * x * (0.027 + 0.73 * sin(pi * t)),
                        mix(c, dry(0.94), 0.24 * t + 0.22 * abs(x)),
                    )
                    for x in [-1, 0, 1]
                ]
                for t in steps(4)
            ],
            0,
        )
    if awn > 0 and lod < 2:
        v = p + d * l * 0.96
        filament(
            tag,
            v,
            v + unit(d + normal * 0.26) * awn,
            w * 0.115,
            mix(c, dry(0.91), 0.55),
        )


def spike(p, e, length, ripe, idx):
    tag = F if ripe else B
    side = unit(Y.cross(e))
    up = e.cross(side)
    if up.y < 0:
        up = -up
    bend = -Y * length * (0.056 if sp != 5 else 0.031) + side * length * 0.028 * sin(
        idx
    )

    def at(t):
        return p + length * t * e + bend * t * t

    r = [0.00085, 0.00042, 0.00045][sp - 3]
    tint = dry(0.51) if ripe else green(0.57)
    tube(
        tag,
        [at(t) for t in steps(N(13, 7, 4))],
        [r * (1 - 0.83 * t) for t in steps(N(13, 7, 4))],
        tint,
        N(6, 4, 3),
    )
    count = max(7, int(length / [0.00198, 0.00234, 0.00135][sp - 3]))
    for j in range(count):
        t = (j + 0.37) / count * 0.963
        a = at(t)
        h = unit(e + bend * 2 * t / length)
        s = (-1) ** j
        colr = choose(
            (
                ["7b5228", "ad7736", "d9ac5a"]
                if ripe
                else ["427026", "8fad3c", "c4d567"]
            ),
            0.45 + 0.32 * sin(j * 0.871 + idx),
        )
        with (
            study("grainStudy", unit(up * 0.81 + side * 0.45 - h * 0.26))
            if j == count // 2
            else blank()
        ):
            if sp == 3:
                v = unit(h * 0.83 + side * s * 0.46 - up * 0.64)
                for k in range(N(4, 2, 1)):
                    q = a + v * 0.00083 * k
                    glume(
                        q,
                        unit(v + side * s * 0.16 * (-1) ** k),
                        side,
                        0.00264 if not lod else 0.00434,
                        0.00089 if not lod else 0.00104,
                        colr,
                        tag,
                    )
            elif sp == 4:
                glume(
                    a,
                    unit(h + side * s * 0.33 - up * 0.29),
                    side,
                    0.00343,
                    0.00072,
                    colr,
                    tag,
                )
            else:
                colr = choose(
                    (
                        ["512137", "7e3429", "b75f33", "c29751"]
                        if not ripe
                        else ["482d22", "794023", "bd893d"]
                    ),
                    0.39 + 0.32 * sin(j * 0.66 + idx),
                )
                glume(a, unit(h + side * s * 0.52), side, 0.00326, 0.00119, colr, tag)
            if not lod and not ripe and j != count // 2 and (j + idx) % 4 == 0:
                tip = a + h * 0.00156 + side * s * 0.0026 - up * 0.00165
                filament(B, a, tip, 0.00016, col("fadb84"))
                ball(B, tip, -up, 0.00054, 0.00022, col("ffcd45"), 5, 3)


def panicle(p, d, length, ripe, seed):
    tag = F if ripe else B
    h = rad(seed)

    def at(t):
        return p + length * (
            d * t
            + h * t * t * (0.36 if not ripe else 0.74)
            - Y * t**3 * (0.158 if not ripe else 0.631)
        )

    tube(
        tag,
        [at(t) for t in steps(N(18, 10, 5))],
        [0.00148 * (1 - 0.855 * t) for t in steps(N(18, 10, 5))],
        dry(0.47) if ripe else green(0.44),
        N(8, 5, 3),
    )
    for j in range(17):
        t = j / 17
        ng = N(18, 10, 5)
        i = int(ng * t)
        q = mix(at(i / ng), at((i + 1) / ng), ng * t - i)
        a = unit(at((i + 1) / ng) - at(i / ng))
        b = plane(a, seed + j * 2.4)
        v = unit(a * (0.66 + 0.45 * t) + b * U(0.22, 0.53))
        s = unit(v.cross(b))
        l = length * (0.39 - 0.21 * t) * U(0.85, 1.18)
        count = max(5, int(l / 0.00244))
        cord(
            tag,
            q,
            q + v * l,
            b * l * 0.046,
            0.00069,
            0.00029,
            green(0.52) if not ripe else dry(0.64),
            N(7, 4, 2),
        )
        for k in range(count):
            x = (k + 0.39) / count
            base = bow(q, q + v * l, b * l * 0.046, x)
            with (
                study("grainStudy", unit(b * 0.75 + s * 0.27))
                if k == count // 2
                else blank()
            ):
                for side in (1, -1):
                    e = unit(v + s * side * (0.48 + 0.17 * sin(k * 2.76)) + b * 0.23)
                    cc = choose(
                        (
                            ["68352b", "9e682b", "deac4d"]
                            if ripe
                            else ["6f2544", "98435e", "69872e", "97bb41"]
                        ),
                        0.5 + 0.44 * sin(x * 6 + j * 1.39),
                    )
                    glume(
                        base,
                        e,
                        s,
                        0.0054,
                        0.00168,
                        cc,
                        tag,
                        0.009 * (0.74 + 0.25 * cos(k * 2.66 + j)),
                    )


def head(p, d, ripe, number, sz):
    tag = F if ripe else B
    with study(
        "fruitStudy" if ripe else "floretStudy",
        unit(rad(0.91) + Y * (1.38 if sp < 6 else 0.28)),
    ):
        meta["fruitCount" if ripe else "bloomCount"] += 1
        ball(tag, p, d, 0.0024, 0.0019, dry(0.42) if ripe else green(0.61))
        if sp == 6:
            panicle(p, d, 0.153 * sz, ripe, number * 2.69)
            return
        n = (
            [6, 5, 7, 6][number % 4]
            if sp == 3
            else 2 + int(number % 3 == 1) if sp == 4 else 6
        )
        for j in range(n):
            a = number * 2.41 + tau * j / n + U(-0.21, 0.21)
            e = rad(a)
            q = p
            if sp == 5:
                if j < 3:
                    grassleaf(
                        p - d * 0.00265,
                        rad(tau * j / 3 + number),
                        d,
                        sz * [0.117, 0.099, 0.061][j],
                        0.0032,
                        0.429,
                        0.74,
                        0.94,
                    )
                if j:
                    q = p + unit(e + Y * U(0.52, 1.71)) * U(0.033, 0.066) * sz
                    cord(tag, p, q, e * 0.001, 0.00049, 0.00034, green(0.39), 5)
                for k in range(6 + j % 3):
                    v = unit(rad(k * 2.40 + a) + Y * U(0.18, 1.19))
                    spike(q, v, U(0.014, 0.025) * sz, ripe, k)
            else:
                if j == n - 1 and (sp == 3 or n == 3):
                    q = p - d * (0.018 if sp == 3 else 0.011)
                v = unit(e + Y * (U(0.54, 1.49) if sp == 3 else U(1.07, 1.89)))
                spike(q, v, U(0.057, 0.09) * sz, ripe, j)


def field():
    origin = Y * 0.0003
    size = [0.69, 1, 1.07][stage]
    n = [[7, 13, 16], [7, 13, 18], [3, 6, 8], [6, 11, 13]][sp - 3][stage]
    meta["nodeCount"] = 1 if sp != 5 else 0
    if sp == 5:
        with study("rootStudy", unit(Y * 0.71 + rad(1.04))):
            roots(origin, 0.073, 14)
            for j in range([2, 4, 5][stage]):
                e = rad(j * 2.4)
                q = origin
                for k in range([1, 2, 3][stage]):
                    end = (
                        q
                        + e * U(0.032, 0.068)
                        + Y * U(-0.036, -0.014)
                        + Y.cross(e) * U(-0.014, 0.018)
                    )
                    cord(
                        R,
                        q,
                        end,
                        -Y * 0.009,
                        0.00125,
                        0.00106,
                        col("856038"),
                        N(8, 5, 3),
                    )
                    ball(
                        R,
                        end,
                        unit(end - q),
                        0.012,
                        0.0053,
                        col("664027" if stage else "b68a51"),
                        N(11, 7, 4),
                        N(9, 5, 3),
                        0.181,
                    )
                    for h in [-1, 1]:
                        ball(
                            R,
                            end + unit(end - q) * h * 0.004,
                            unit(end - q),
                            0.00113,
                            0.00521,
                            col("43291a"),
                        )
                    roots(end, 0.023, 3)
                    q = end
    else:
        with study("rootStudy", unit(rad(1.01) + Y * 0.31)):
            roots(origin, [0.087, 0.056, 0.071, 0.119][sp - 3], 23)
    foot = origin
    last = {}
    for j in range(n):
        a = j * 2.4 + U(-0.26, 0.26)
        e = rad(a)
        side = Y.cross(e)
        if sp == 4:
            branch = j % 3
            e = rad(branch * tau / 3 + 0.26 + U(-0.399, 0.399))
            q = last.get(branch, origin)
            foot = q + e * U(0.031, 0.054) * size + Y * (0.004 - q.y)
            with study("nodeStudy", unit(rad(1.38) + Y * 0.62)):
                cord(
                    T,
                    q,
                    foot,
                    Y * 0.006,
                    0.00184,
                    0.00141,
                    col("b28546") if stage == 2 else green(0.38),
                    N(8, 4, 2),
                )
                ball(T, foot, e, 0.0039, 0.00262, col("b08448"))
                roots(foot, 0.031, 5)
            last[branch] = foot
        elif sp == 5:
            foot = e * U(0.014, 0.086) * size
            cord(R, origin, foot, -Y * 0.027, 0.00223, 0.00184, col("875331"))
            roots(foot, 0.042, 7)
            ball(T, foot, Y, 0.012, 0.0052, col("884321"))
        else:
            foot = e * U(0.002, 0.025) * size
            tube(T, [origin, foot], 0.00375, col("896438"))
        flowers = (
            stage
            and j
            < [
                0,
                0,
                0,
                [0, 6, 8][stage],
                [0, 5, 7][stage],
                [0, 4, 5][stage],
                [0, 5, 7][stage],
            ][sp]
        )
        old = stage == 2 and j % 4 != 3
        h = (
            [0.321, 0.189, 0.371, 0.69][sp - 3]
            * size
            * U(0.72, 1.17)
            * (1 if flowers else 0.516)
        )
        slant = (0.135 if sp in [5, 6] else 0.272) + (
            0.332 if sp == 5 else 0.702
        ) * j / n
        footdir = unit(Y + e * slant)
        re = [0.00234, 0.0013, 0.0021, 0.00355][sp - 3] * size

        def at(t):
            return foot + h * (
                footdir * t + side * 0.042 * sin(pi * t) + e * 0.119 * sin(pi * t) * t
            )

        top = at(1)
        dr = unit(top - at(0.955))
        # End the culm with a straight rachis for the lower, offset raceme.
        ts = [t for t in steps(N(21, 14, 7)) if t < 0.87]
        path = [at(t) for t in ts] + [top - dr * min(0.036, h * 0.121), top]
        tube(
            T,
            path,
            [re * mix(1, 0.44, t) for t in ts + [0.91, 1]],
            green(U(0.34, 0.63)),
            3 if sp == 5 else N(9, 6, 4),
        )
        m = [6, 5, 7, 7][sp - 3]
        for k in range(m):
            t = 0.012 + k * 0.008 if sp == 5 else 0.038 + 0.742 * k / (m - 1)
            # Evaluate at the actual polygonal segment, including the reduced levels.
            i = min(int(t * N(21, 14, 7)), len(ts) - 2)
            pt = (
                mix(path[i], path[i + 1], (t - ts[i]) / (ts[i + 1] - ts[i]))
                if t < ts[-1]
                else mix(path[-3], path[-2], (t - ts[-1]) / (0.91 - ts[-1]))
            )
            direction = unit(path[i + 1] - path[i])
            az = a + pi * k * (2 / 3 if sp == 5 else 1) + U(-0.29, 0.29)
            leaflen = (
                [0.173, 0.095, 0.252, 0.347][sp - 3]
                * size
                * U(0.661, 1.23)
                * (1 - 0.2 * k / m)
            )
            width = [0.0049, 0.0077, 0.0041, 0.0091][sp - 3] * U(0.77, 1.18)
            if sp != 5:
                widthstem = re * (1 - 0.54 * t)
                with (
                    study("nodeStudy", unit(rad(0.54) + Y * 0.17))
                    if j == 0 and k == 3 and sp != 4
                    else blank()
                ):
                    r = widthstem
                    base = pt - direction * min(0.026, h * 0.107)
                    tube(
                        T,
                        [base, pt, pt + direction * 0.008],
                        [r * 0.96, r * 1.22, r * 1.067],
                        [green(0.25), green(0.64), green(0.52)],
                        N(10, 6, 4),
                    )
                    ball(
                        T,
                        pt,
                        direction,
                        0.00149,
                        r * 1.29,
                        col("ad903e") if old else green(0.36),
                    )
                    if sp in [3, 4]:
                        for w in range(N(12, 6, 3)):
                            v = plane(direction, w * 2.4)
                            filament(
                                T,
                                pt + v * r,
                                pt + v * r * 1.85 + direction * 0.0032,
                                0.00013,
                                col("e5dba6"),
                            )
            grassleaf(
                pt,
                rad(az),
                direction,
                leaflen,
                width,
                U(0.17, 0.65) + 0.126 * k / m,
                U(0.24, 0.78) * (1 - 0.46 * k / m),
                U(0.52, 1.89) * (1 - 0.48 * k / m),
                j == 0 and k == 3,
            )
        if flowers:
            head(top, dr, old, j, size * U(0.87, 1.113))


def run(s, age):
    global lod, meta, M, stage, sp, U, tex
    stage = age
    sp = s
    tex = atlas()
    for lod in range(3):
        M = defaultdict(Part)
        U = random.Random(57231 + sp * 73 + stage * 241).uniform
        meta = dict(bloomCount=0, fruitCount=0, budCount=0, revision=1, lod=lod)
        name = names[sp] + "-" + ["non", "no", "gia"][stage]
        if sp < 2:
            pond()
        elif sp == 2:
            creeper()
        else:
            field()
        pos = np.concatenate([np.asarray(m.p) for m in M.values() if m.p])
        meta.update(
            height=float(pos[:, 1].max()),
            depth=float(max(0.0, -pos[:, 1].min())),
            span=float(np.ptp(pos, axis=0).max()),
            ground=float(
                np.linalg.norm(
                    pos[pos[:, 1] < 0.08 * pos[:, 1].max()][:, [0, 2]], axis=1
                ).max()
            ),
        )
        save(OUT / (name + ("" if not lod else "-lod" + str(lod)) + ".glb"))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else names
    for i in args:
        for a in range(3):
            run(names.index(i), a)
