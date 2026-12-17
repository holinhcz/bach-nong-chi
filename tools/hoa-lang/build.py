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
names = ["dam-but", "hoa-giay", "trang-do", "hoa-nhai", "mao-ga", "van-tho", "bim-bim"]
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
        asset={"version": "2.0", "generator": "Nông Bách Chí · Hoa làng"},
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


def branch(tag, nodes, r, end, base, tip):
    N = len(nodes) - 1
    tube(
        tag,
        nodes,
        [mix(r, end, j / N) * (1.23 if not j else 1) for j in range(N + 1)],
        [mix(base, tip, j / N) for j in range(N + 1)],
        [8, 5, 3][lod],
    )
    if tag == T:
        d = unit(nodes[1] - nodes[0])
        tube(
            T,
            [nodes[0] - d * r * 0.8, nodes[0] + d * r * 0.8, nodes[0] + d * r * 2.4],
            [r, r * 1.36, r * 0.95],
            base * 0.96,
            [8, 4, 3][lod],
        )


def petal(p, d, e, length, width, rise, inside, outside, kind="round", phase=0, tag=B):
    # Project the limb on a local frame. Roll, edge waves and the midrib displace the mesh itself.
    b = d.cross(e)
    n, a = {
        "silk": (20, 14),
        "wax": (10, 6),
        "bract": (14, 8),
        "floret": (5, 4),
        "ruffle": (8, 6),
        "point": (6, 4),
    }.get(kind, (8, 6))
    n = [n, max(3, n // 2), max(2, n // 4)][lod]
    a = [a, 4 if a > 6 else 2, 2][lod]
    rows = []
    for i in range(n + 1):
        t = i / n
        z = sin(pi * t)
        radW = 0.05 + 0.95 * sin(pi * t**1.49) ** 0.57
        if kind == "wax":
            radW = 0.13 + 0.87 * sin(pi * t**1.46) ** 0.44
        if kind == "bract":
            radW = 0.018 + 0.99 * sin(pi * t**0.82) ** 0.82
        if kind == "point":
            radW = 0.017 + 0.95 * (1 - t) ** 0.71
        if kind == "ruffle":
            radW = 0.13 + 0.89 * sin(pi * t**2.7) ** 0.42
        if kind == "silk":
            radW = 0.05 + 1.05 * sin(pi * t**1.86) ** 0.51
        row = []
        for k in range(a + 1):
            x = 2 * k / a - 1
            R = t
            H = rise * t + 0.055 * z
            slide = x * radW
            tint = mix(inside, outside, t**0.67)
            if kind == "silk":
                R -= t**3 * (0.106 * x * x + 0.024 * cos(15 * x + phase))
                H += (
                    0.15 * sin(pi * t)
                    - 0.18 * t**3
                    + 0.096 * x * t
                    + 0.086 * x * x * z
                    + 0.048 * sin(19 * x + phase + 3 * t) * t**3
                )
                slide += 0.19 * t * t + 0.047 * sin(t * 7)
                tint = mix(inside, outside, min(1, t * 1.5)) * (
                    0.936 + 0.07 * cos(17 * x + t * 2)
                )
            elif kind == "bract":
                H += (
                    0.17 * abs(x) * radW
                    + 0.062 * sin(10 * t + phase) * x
                    + 0.07 * x * x * z
                )
                R += 0.057 * sin(t * 4) * x
                if k == a // 2:
                    tint *= 1.14
            elif kind == "wax":
                R -= 0.034 * x * x * t * t
                slide += 0.18 * t
                H += 0.18 * sin(t * pi) * x * x + 0.09 * x * t - 0.11 * t**3
            elif kind == "ruffle":
                H += (
                    0.19 * sin(pi * t * 0.85)
                    + 0.10 * sin(x * 8 + phase) * t**3
                    + 0.12 * x * x * t
                )
                R -= 0.055 * t * t * cos(9 * x + phase)
                slide += 0.17 * sin(t * 4 + phase) * t
            else:
                H += 0.081 * x * x * z
            row.append(
                (
                    p + length * (R * e + H * d) + b * slide * width,
                    tint * (1 - 0.069 * x * x),
                )
            )
        rows.append(row)
    strip(tag, rows, 2 if kind == "bract" else 3)


def calyx(p, d, r, c, n=5, tag=B):
    ball(tag, p - d * 0.25 * r, d, r * 0.73, r * 0.82, c, flute=0.068)
    for e in ring(d, n):
        petal(
            p - d * r * 0.48 + e * r * 0.46,
            d,
            e,
            r * 0.71,
            r * 0.46,
            1.24,
            c * 0.87,
            c * 1.18,
            "point",
            tag=tag,
        )


def terminal(p, d, i, mode):
    # Separate random streams for organ detail and plant architecture preserve the same nodes at every LOD.
    R = random.Random(11791 + stage * 2039 + sp * 211 + i * 97).uniform
    l = [0.061, 0.038, 0.04, 0.031, 0.039, 0.084, 0.054][sp] * R(0.78, 1.17)
    w = [0.00192, 0.00124, 0.0021, 0.00104, 0.0056, 0.0024, 0.00128][sp]
    if mode == 0:
        l *= 0.69
        w *= 0.78
    z = p + d * l
    tube(
        T,
        [p, mix(p, z, 0.56) - Y * l * 0.06, z],
        [w * 1.2, w * 0.87, w],
        [green(0.17), green(0.265), green(0.36)],
    )
    if mode == 0:
        meta["budCount"] += 1
        with study("budStudy", unit(frame(d)[0] + d * 0.29)):
            bud(z, d, R)
    elif mode == 2:
        meta["fruitCount"] += 1
        with study("fruitStudy", unit(frame(d)[0] + d * 0.54)):
            late(z, d, R)
    else:
        meta["bloomCount"] += 1
        if sp < 4:
            [hibiscus, paper, ixora, jasmine][sp](z, d, R)
        else:
            [crest, marigold, morning][sp - 4](z, d, R)


palettes = [
    ["164435", "226932", "579035", "b2c749"],
    ["164931", "347839", "669635", "c1c958"],
    ["144331", "245939", "4a833d", "bc9949"],
    ["174731", "316436", "619737", "aec857"],
    ["602036", "843348", "47602a", "69913a"],
    ["1b5233", "35812f", "70a939", "b2cf46"],
    ["1b5237", "3d833b", "72a83b", "bdcf62"],
]


def leaf(p, heading, length, tone, young=False, old=False):
    c = choose(palettes[sp], tone)
    if old:
        c = mix(c, dry(U(0.35, 0.69)), U(0.37, 0.87))
    if sp == 5:
        return compound(p, heading, length, c)
    heading = unit(heading - Y * heading.y)
    side = unit(Y.cross(heading))
    stemcolor = col("ab3553") if sp == 4 else mix(c, green(0.49), 0.37)
    r = length * [0.012, 0.011, 0.014, 0.015, 0.013, 0.012, 0.010][sp]
    q = p + length * [0.285, 0.27, 0.117, 0.18, 0.23, 0.12, 0.64][sp] * unit(
        heading + Y * U(0.28, 0.83)
    )
    tube(
        T,
        [p, mix(p, q, 0.55) - Y * 0.019 * length, q + unit(q - p) * r * 1.2],
        [1.38 * r, r, 0.86 * r],
        [stemcolor * 0.7, stemcolor, stemcolor * 1.13],
        [6, 4, 3][lod],
    )
    d = unit(heading + Y * (U(0.12, 0.73) + young * 0.65))
    normal = unit(d.cross(side))
    Lf = length
    w = Lf * [0.331, 0.328, 0.226, 0.34, 0.214, 0.2, 0.435][sp] * U(0.87, 1.145)
    curl = U(0.28, 0.70) * (0.54 if young else 1)
    roll = U(-0.49, 0.49)
    phase = U(0, tau)

    def at(t, x):
        width = (
            0.013
            + sin(pi * t ** [0.83, 0.85, 1.08, 0.911, 0.93, 1, 0.735][sp])
            ** [0.81, 0.85, 0.58, 0.63, 0.82, 1, 0.79][sp]
        )
        if sp == 0:
            width *= (1 + 0.061 * cos(t * 32 * pi)) * (1.16 - 0.39 * t)
        if sp == 6:
            width *= 1.39 - 0.91 * t
        k = w * width
        # Each basal lobe of morning glory folds back on either side of the petiole.
        shift = t - (
            0.40 * x * x * width * max(0, 1 - t * 2.25) ** 1.8 if sp == 6 else 0
        )
        flute = (
            0.065 * sin(t * 12 + phase) * x
            + 0.11 * abs(x)
            + 0.088 * x * x
            + roll * x * sin(pi * t)
        )
        if sp == 4:
            flute += 0.16 * sin(15 * t + phase) * x * x
        return (
            q
            + Lf
            * (d * shift - Y * curl * t * t + side * 0.034 * sin(pi * t) * sin(phase))
            + k * (side * x + normal * flute)
        )

    with (
        study("leafStudy", unit(normal + 0.21 * Y))
        if not young and not old
        else blank()
    ):
        N = [32 if sp == 0 else 20, 10, 6][lod]
        a = [6, 4, 2][lod]
        rows = []
        for j in range(N + 1):
            t = j / N
            row = []
            for k in range(a + 1):
                x = 2 * k / a - 1
                cc = c * (
                    0.85
                    + 0.18 * t
                    + 0.063 * x * x
                    + 0.055 * sin(25 * t - abs(x) * 3 + phase)
                )
                if not x:
                    cc = mix(cc, stemcolor * 1.42, 0.42)
                row.append((at(t, x), cc))
            rows.append(row)
        strip(L, rows, 2)
        if lod == 0:
            tint = mix(c, col("e8e798" if sp != 4 else "ff7690"), 0.43)
            tube(
                VN,
                [at(i / 10, 0) for i in range(11)],
                [r * (0.67 - i * 0.057) for i in range(11)],
                tint,
                4,
            )
            for k in [-1, 1]:
                for j in range(5):
                    a = 0.05 + j * 0.151
                    b = a + 0.17
                    if j < 2 and sp in (0, 6):
                        a = 0.025 + 0.016 * j
                        b = 0.19 + 0.235 * j
                    pts = [
                        at(mix(a, b, (i / 4) ** 0.84), k * 0.90 * i / 4)
                        + normal * r * 0.08
                        for i in range(5)
                    ]
                    tube(
                        VN,
                        pts,
                        [r * (0.31 - 0.065 * i) for i in range(5)],
                        tint * 0.90,
                        3,
                    )


def compound(p, h, length, c):
    d = unit(h + Y * U(0.05, 0.71))
    v = unit(Y.cross(d))
    up = d.cross(v)
    n = 7
    with study("leafStudy", up):
        path = [
            p + length * (d * t - up * 0.29 * t * t)
            for t in [i / n for i in range(n + 1)]
        ]
        tube(T, path, [0.0012 - 0.00013 * i for i in range(n + 1)], c * 1.15)
        for j in range(1, n + 1):
            for k in ([0] if j == n else [-1, 1]):
                z = path[j]
                e = unit(v * k + d * (0.31 + j * 0.055) - up * j * 0.039)
                b = up.cross(e)
                length1 = length * (0.23 + 0.09 * sin(j * 0.52)) * (1 if k else 1.21)
                N = [14, 6, 3][lod]
                rows = []
                for i in range(N + 1):
                    t = i / N
                    w = (
                        length1
                        * 0.126
                        * (0.027 + sin(pi * t) ** 0.72)
                        * (1 + 0.16 * cos(14 * pi * t))
                    )
                    mid = z + e * t * length1 + up * length1 * 0.087 * sin(pi * t)
                    rows.append(
                        [
                            (
                                mid + w * (x * b + up * x * x * 0.19),
                                c * (1.24 if x == 0 else 0.89 + 0.16 * t),
                            )
                            for x in ([-1, 0, 1] if lod < 2 else [-1, 1])
                        ]
                    )
                strip(L, rows, 2)


def woody():
    h = [
        [0.52, 1.46, 1.81],
        [0.63, 1.82, 2.09],
        [0.38, 0.845, 1.09],
        [0.32, 0.69, 0.835],
    ][sp][stage]
    m = [[3, 6, 7], [3, 5, 6], [4, 7, 8], [4, 7, 9]][sp][stage]
    size = [0.119, 0.101, 0.108, 0.065][sp]
    bark = col(["796044", "75523e", "705434", "887346"][sp])
    target = green(0.13)
    index = 0
    for i in range(m):
        ratio = i / m
        angle = i * 2.4 + U(-0.45, 0.45)
        e = rad(angle)
        v = rad(angle + pi * 0.5)
        p = e * h * ratio * 0.071
        height = h * (1 - ratio**1.39 * 0.53) * U(0.84, 1.085)
        width = h * (0.075 + ratio * [0.44, 0.55, 0.57, 0.61][sp])
        drape = (0.29 if sp == 1 else 0.103) * width
        n = [9, 10, 7, 8][sp]

        def trunk(t):
            return (
                p
                + height * Y * t
                + e * width * t**1.5
                + v * h * 0.036 * sin(t * 7)
                + X * h * ([0.06, 0.27, 0.13][stage] if sp == 1 else 0.014) * t
                - Y * drape * t**4
            )

        path = [trunk(j / n) for j in range(n + 1)]
        thick = h * [0.009, 0.0095, 0.012, 0.011][sp]
        if not stage:
            thick *= 1.29
        branch(S, path, thick, thick * 0.24, bark * 0.66, mix(bark, target, 0.64))
        shoots = [(path[-5:], angle, True)]
        for j in range(2, n):
            if sp == 2 and j not in (2, 4, 6) or stage == 0 and j % 2:
                continue
            if sp == 3 and j % 2 and j != 3:
                continue
            t = j / n
            u = path[j]
            a = angle + 2.4 * j + U(-0.52, 0.52)
            ext = h * U(0.21, 0.39) * (1 - 0.49 * t)
            head = rad(a)
            rise = U(0.30, 0.85)

            def axis(s):
                return u + ext * (
                    head * (s - 0.09 * s * s)
                    + Y * (rise * s + s * s * (0.24 if sp != 1 else -0.31))
                    + rad(a + 1.57) * 0.066 * sin(6 * s)
                )

            nodes = [axis(j / 5) for j in range(6)]
            branch(
                T,
                nodes,
                thick * (0.49 - 0.17 * t),
                max(0.00081, 0.115 * thick),
                mix(bark, target, 0.26),
                target,
            )
            shoots.append((nodes, a, False))
            if sp == 1 or j % 3 == 0 and sp != 2:
                a2 = a + U(0.78, 1.63) * (-1) ** j
                nodes2 = [
                    nodes[2] + ext * (rad(a2) * 0.61 + Y * 0.66) * k / 4
                    for k in range(5)
                ]
                branch(T, nodes2, 0.19 * thick, 0.096 * thick, target * 0.68, target)
                shoots.append((nodes2, a2, False))
        for nodes, a, lead in shoots:
            index += 1
            for j, z in enumerate(nodes[1:]):
                pct = (j + 1) / (len(nodes) - 1)
                for k in range(2 if sp in [2, 3] else 1):
                    head = rad(
                        a
                        + pi * k
                        + j * (pi / 2 if sp in [2, 3] else 2.4)
                        + U(-0.26, 0.26)
                    )
                    if sp in (0, 1):
                        tangent = unit(z - nodes[j])
                        if abs(head.dot(tangent)) > 0.5:
                            side = unit(tangent.cross(Y))
                            head = unit(
                                side * (1 if side.dot(head) > 0 else -1) + head * 0.24
                            )
                    young = pct > 0.92 and index % 3 != 0
                    shade = U(0.07, 0.55) + 0.129 * pct + young * 0.25
                    old = stage == 2 and j == 0 and U(0, 1) < 0.21
                    leaf(
                        z,
                        head,
                        size
                        * U(0.71, 1.23)
                        * (0.67 if young else 1)
                        * (0.76 if not stage else 1),
                        shade,
                        young,
                        old,
                    )
                if sp == 1 and j == 1:
                    out = rad(a + 1.3)
                    tube(
                        T,
                        [
                            z,
                            z + out * 0.007,
                            z + out * 0.011 - Y * 0.007,
                            z + out * 0.009 - Y * 0.012,
                        ],
                        [0.00221, 0.0016, 0.00084, 0.00011],
                        bark,
                    )
            last = nodes[-1]
            axisD = unit(last - nodes[-2])
            d = unit(rad(a) * 0.79 + Y * U(0.12, 0.71) + axisD * 0.42)
            if sp == 2:
                d = unit(rad(a) * 0.55 + Y * 0.91 + axisD * 0.39)
            if sp == 0:
                d = unit(d + rad(a) * 0.61 - Y * U(0.12, 0.76))
            mode = (
                0
                if not stage or index == 2 or index % 6 == 1 and not lead
                else 2 if stage == 2 and index % 3 == 0 else 1
            )
            if not stage and index % 3 != 1:
                continue
            if sp == 2 and not lead and index % 2 == 0 and index != 2:
                continue
            if sp == 0 and not lead and index % 4 == 0:
                continue
            terminal(last, d, index, mode)
            if stage and sp in [0, 1, 3] and index % 3 != 0:
                terminal(
                    nodes[-2],
                    unit(rad(a + 1.48) + Y * 0.64),
                    index + 501,
                    1 if sp == 1 else 0,
                )


def herbs():
    comb = sp == 4
    n = ([3, 5, 7] if comb else [2, 4, 5])[stage]
    h = ([0.228, 0.524, 0.585] if comb else [0.207, 0.417, 0.513])[stage]
    count = 0
    for i in range(n):
        a = i * 2.4 + U(-0.4, 0.4)
        e = rad(a)
        f = i / n
        base = e * f * h * (0.32 if comb else 0.21)
        c = col("95354b") if comb else green(0.238)
        ht = h * U(0.84, 1.09) * (1 - 0.36 * f)

        def point(t):
            return base + ht * (
                Y * t + e * (0.26 * f * t * t) + rad(a + 1.54) * 0.046 * sin(t * 5)
            )

        nodes = [point(j / 10) for j in range(11)]
        r = 0.0067 if comb else 0.0044
        branch(S, nodes, r, r * 0.58, c * 0.8, c * 1.15)
        stems = [(nodes, a, True)]
        for k in ([3, 6] if comb else [2, 4, 5, 7]):
            if not stage and k > 4:
                continue
            angle = a + k * 2.4
            start = nodes[k]
            ext = ht * U(0.29, 0.44)
            branchpts = [
                start
                + ext
                * (
                    rad(angle) * (0.91 * t - 0.25 * t * t)
                    + Y * (t * 0.6 + 0.46 * t * t)
                )
                for t in (0, 0.25, 0.5, 0.75, 1)
            ]
            branch(T, branchpts, r * 0.64, r * 0.39, c * 0.87, c * 1.24)
            stems.append((branchpts, angle, False))
        for path, angle, lead in stems:
            count += 1
            for j, q in enumerate(path[1:]):
                frac = (j + 1) / (len(path) - 1)
                u = angle + j * (2.4 if comb else pi * 0.52)
                for k in range(1 if comb or frac > 0.79 else 2):
                    l = (
                        (0.121 if comb else 0.097)
                        * U(0.82, 1.18)
                        * (0.59 + 0.47 * sin(frac * pi))
                        * (0.77 if not stage else 1)
                    )
                    leaf(
                        q,
                        rad(u + k * pi),
                        l,
                        U(0.19, 0.82),
                        frac > 0.8,
                        stage == 2 and frac < 0.23 and U(0, 1) < 0.56,
                    )
            z = path[-1]
            d = unit(Y + rad(angle) * U(0.06, 0.47))
            if not stage and not lead:
                continue
            mode = (
                0
                if not stage or (count % 4 == 2 and not lead) or count == 2
                else 2 if stage == 2 and count % 3 == 0 else 1
            )
            if comb and not lead and mode == 1 and count % 2:
                mode = 0
            terminal(z, d, count, mode)


def vine():
    # Ascending twining shoots and lower creeping runners with axillary peduncles.
    n = [2, 4, 5][stage]
    count = 0
    for i in range(n):
        a = 2.4 * i
        start = rad(a) * 0.045
        h = [0.36, 0.94, 1.15][stage] * U(0.76, 1.08)
        creep = i == n - 1
        steps = [30, 73, 89][stage]

        def center(t):
            theta = 6 * pi * t + a
            if creep:
                return (
                    start
                    + X * (0.78 * t * h)
                    + V((0, 0, 0.124 * h * sin(theta * 0.5)))
                    + Y * h * (0.054 * t + 0.078 * t * t)
                )
            return (
                start
                + Y * t * h
                + X * h * t * (i * 0.224 - 0.26)
                + rad(a + theta) * 0.029 * sin(pi * t * 0.86)
                + V((0, 0, 1)) * sin(8 * t) * h * 0.054
            )

        pts = [center(j / steps) for j in range(steps + 1)]
        branch(S, pts, 0.00285, 0.00135, col("847044"), green(0.50))
        for j in range(4, steps, 5):
            count += 1
            base = pts[j]
            direction = rad(count * 2.4 + U(-0.41, 0.42))
            young = j > steps - 8
            leaf(
                base,
                direction,
                U(0.059, 0.109) * (0.54 if young else 1),
                U(0.13, 0.65) + young * 0.29,
                young,
                stage == 2 and j % 4 == 0,
            )
            if j % 3 == 2 and stage:
                theta = a + 2.4 * j
                side = rad(theta)
                length = U(0.12, 0.25)
                branchpts = [
                    base
                    + length
                    * (
                        t * side
                        + Y * (t * 0.65 - t * t * 0.75)
                        + rad(theta + 1.57) * 0.1 * sin(pi * t)
                    )
                    for t in (0, 0.25, 0.5, 0.75, 1)
                ]
                branch(T, branchpts, 0.00171, 0.00088, green(0.22), green(0.62))
                for k in range(1, 5):
                    leaf(
                        branchpts[k],
                        rad(theta + 2.4 * k),
                        0.077 * (1 - 0.12 * k),
                        U(0.33, 0.76),
                        k == 4,
                    )
            if creep and j < steps * 0.45:
                continue
            if not stage and j % 3 != 1:
                continue
            if stage and j % 3 == 2:
                continue
            mode = (
                0
                if not stage or count % 4 == 1
                else 2 if stage == 2 and count % 3 == 0 else 1
            )
            d = unit(rad(count * 2.4 + 0.34) + Y * U(0.34, 1.16))
            terminal(base, d, count, mode)


def hibiscus(p, d, R):
    u, v = frame(d)
    with study("floretStudy", unit(d + u * 0.61 + v * 0.13)):
        calyx(p - d * 0.004, d, 0.0106, green(0.23))
        for e in ring(d, 8):
            filament(B, p - d * 0.01, p + e * 0.012 + d * 0.006, 0.00205, green(0.49))
        radius = R(0.061, 0.084)
        scarlet = mix(col("ea1632"), col("ff473c"), R(0, 0.76))
        for j, e in enumerate(ring(d, 5, R(0, 1))):
            petal(
                p,
                d,
                e,
                radius * R(0.93, 1.06),
                radius * 0.728,
                R(0.06, 0.34),
                col("72072e"),
                scarlet,
                "silk",
                j + R(0, 1),
            )

        # Staminal column with five spreading stigma pads at the tip.
        def axis(t):
            return p + radius * (d * 0.96 * t + u * 0.129 * t * t)

        tube(
            B,
            [axis(j / 9) for j in range(10)],
            [0.0036 - j * 0.00025 for j in range(10)],
            [mix(col("a51327"), col("fe6375"), j / 9) for j in range(10)],
        )
        for j, e in enumerate(ring(d, 5)):
            point = axis(1) + d * 0.009 + e * 0.0068
            tube(
                B,
                [axis(0.967), axis(1) + e * 0.0028, point],
                [0.00091, 0.00077, 0.00058],
                col("ea425c"),
            )
            ball(B, point, d, 0.0014, 0.00234, col("ed173b"))
        for j in range([66, 34, 14][lod]):
            t = 0.54 + 0.375 * (j + 0.5) / [66, 34, 14][lod]
            a = j * 2.4
            e = u * cos(a) + v * sin(a)
            tip = axis(t) + e * R(0.0058, 0.011) + d * R(0.002, 0.006)
            tube(B, [axis(t), tip], [0.00041, 0.00024], col("fabc85"), [5, 3, 3][lod])
            ball(
                B,
                tip,
                e.cross(d),
                0.00153,
                0.00088,
                choose(["efa107", "ffdf24", "fff277"], R(0, 1)),
                [7, 4, 4][lod],
                [4, 3, 2][lod],
            )


def paper(p, d, R, fade=False):
    tag = F if fade else B
    with study("floretStudy", d) if not fade else blank():
        color = (
            choose(["a80b57", "d41678", "f44c9f", "fd83bf"], R(0.12, 0.93))
            if not fade
            else choose(["a25864", "d07e97", "deaa98"], R(0, 1))
        )
        for e in ring(d, 3, R(0, 1.5)):
            axis = unit(d + e * 0.27)
            z = p + axis * R(0.015, 0.021)
            foot = p + e * 0.002
            petal(
                p,
                d,
                e,
                R(0.026, 0.039),
                R(0.013, 0.019),
                R(0.54, 1.16),
                color * 0.68,
                color * R(0.94, 1.22),
                "bract",
                R(0, 6),
                tag,
            )
            tube(
                tag,
                [p, foot + d * 0.004, mix(p, z, 0.70), z],
                [0.00124, 0.00161, 0.00114, 0.00209],
                [
                    color * 0.63,
                    color * 0.78,
                    col("d49d61"),
                    col("fff4be") if not fade else dry(0.31),
                ],
                [7, 4, 3][lod],
            )
            for b in ring(axis, 5):
                petal(
                    z,
                    axis,
                    b,
                    0.00455,
                    0.00206,
                    R(0.08, 0.52),
                    col("efd56b"),
                    col("fffdfa") if not fade else dry(0.5),
                    "floret",
                    tag=tag,
                )
            ball(
                tag,
                z + axis * 0.0008,
                axis,
                0.00092,
                0.00132,
                col("edb126") if not fade else dry(0.18),
                6,
                3,
            )


def ixora(p, d, R):
    # Terminal cymes. Small four-lobed corollas stand on long, narrow tubes.
    u, v = frame(d)
    color = choose(["c71616", "ef2211", "fa5118", "ff7021"], R(0.16, 0.84))
    with study("floretStudy", unit(d + u * 0.42)):
        for i in range(38):
            a = 2.4 * i
            t = sqrt(i / 38)
            e = u * cos(a) + v * sin(a)
            axis = unit(d * (1 - 0.38 * t) + e * 0.98 * t)
            base = p + d * 0.009 + e * 0.017 * t
            z = base + axis * R(0.027, 0.034)
            tube(
                B,
                [p, base, z - axis * 0.005, z],
                [0.00151, 0.00106, 0.00082, 0.00153],
                [green(0.18), col("ba391c"), color * 0.79, color],
                [5, 4, 3][lod],
            )
            if i % 8 == 3:
                ball(B, z, axis, 0.0053, 0.0021, color, flute=0.1)
                continue
            for b in ring(axis, 4, R(0, pi * 0.5)):
                petal(
                    z,
                    axis,
                    b,
                    R(0.0067, 0.0086),
                    0.00349,
                    R(-0.18, 0.24),
                    col("ffb52b"),
                    color * R(0.89, 1.15),
                    "floret",
                )
            ball(B, z + axis * 0.00065, axis, 0.00064, 0.00108, col("ffc452"), 5, 3)


def jasmine(p, d, R, old=False):
    tag = F if old else B
    with study("floretStudy", unit(d + 0.38 * frame(d)[0])) if not old else blank():
        base = col("ceab71") if old else col("eee3b1")
        end = col("e9c389") if old else col("fffcf5")
        ball(tag, p, d, 0.004, 0.0035, base)
        for e in ring(d, 8):
            filament(
                tag, p - d * 0.001, p + d * 0.009 + e * 0.005, 0.00097, green(0.33)
            )
        foot = p + d * 0.007
        tube(tag, [p, foot], [0.0028, 0.0031], base)
        for j, (k, r, lift) in enumerate(
            [(9, 0.014, 0.12), (8, 0.011, 0.57), (6, 0.007, 1.07), (4, 0.0038, 1.91)]
        ):
            if lod == 2 and j > 1:
                break
            for e in ring(d, k, 0.34 * j):
                petal(
                    foot + d * 0.00075 * j,
                    d,
                    e,
                    r * R(0.92, 1.12),
                    r * 0.49,
                    lift + R(-0.04, 0.11) - old * 0.46,
                    base,
                    end * R(0.92, 1.075),
                    "wax",
                )
        ball(tag, foot + d * 0.006, d, 0.0031, 0.00215, base)


def morning(p, d, R):
    u, v = frame(d)
    with study("floretStudy", unit(d + u * 0.39)):
        calyx(p, d, 0.0061, green(0.23))
        phase = R(0, 1)
        c = choose(["4838aa", "6651d7", "9b4ad6", "c168e5"], R(0.12, 0.87))
        n = [24, 12, 7][lod]
        m = [85, 40, 20][lod]
        rows = []
        for j in range(n + 1):
            t = j / n
            row = []
            for k in range(m + 1):
                a = tau * k / m
                x = cos(5 * a + phase)
                stripe = (0.5 + 0.5 * x) ** 5
                radius = (0.0025 + 0.006 * t + 0.029 * t**4.6) * (1 + 0.044 * t * x)
                height = 0.061 * t - 0.012 * t**6 + 0.0027 * x * t**5
                normal = u * cos(a) + v * sin(a)
                r = p + d * height + normal * radius
                tint = mix(col("fff8e9"), c, min(1, max(0, (t - 0.45) * 2.0)))
                tint = mix(tint, col("e7b9ff"), stripe * 0.45 * t) * (
                    0.96 + 0.044 * sin(35 * a)
                )
                row.append((r, tint))
            rows.append(row)
        strip(B, rows, 3)
        for j, e in enumerate(ring(d, 5)):
            end = p + d * R(0.033, 0.039) + e * 0.0022
            tube(B, [p, end], 0.00032, col("fff5de"), 4)
            ball(B, end, d, 0.0019, 0.00068, col("fac358"))
        tube(B, [p, p + d * 0.041], 0.00046, col("ffead5"))
        ball(B, p + d * 0.041, d, 0.0013, 0.00138, col("fff3d4"))


def crest(p, d, R, senile=False):
    # A continuous fan with a thick convoluted rim. The folds deepen from the stem to the crown.
    u, v = frame(d)
    tag = F if senile else B
    h = R(0.068, 0.108)
    phase = R(0, 6)
    ratio = R(0.55, 0.84)
    c = col("991233") if not senile else col("84422f")
    light = (
        choose(["d30932", "fc2458", "ed2258"], R(0.11, 0.98))
        if not senile
        else col("bd6351")
    )

    def pos(x, t, b):
        wave = 13 * x + phase + 1.5 * sin(5 * x + 2 * t)
        wr = (
            0.14 * sin(wave) + 0.068 * sin(27 * x + 4 * t) + 0.025 * sin(52 * x - phase)
        )
        ripple = 0.067 * cos(wave * 0.69) + 0.04 * sin(x * 24) + 0.024 * cos(51 * x + t)
        push = ratio * x * (0.08 + 0.92 * t**1.56) + 0.043 * sin(wave * 1.9) * t**4
        thickness = (0.045 + 0.062 * t + 0.026 * sin(37 * x) * t * t) * (
            0.12 + 0.88 * (1 - x * x) ** 0.42
        )
        return p + h * (
            u * push
            + d * (t * (1 - 0.225 * x * x) + t * t * ripple)
            + v * (t**2 * wr + thickness * b)
        )

    with study("floretStudy", unit(v + d * 0.69)) if not senile else blank():
        n = [128, 58, 29][lod]
        steps = [16, 9, 5][lod]
        for b in [-1, 1]:
            rows = []
            for j in range(steps + 1):
                t = j / steps
                row = []
                for k in range(n + 1):
                    x = (2 * k / n - 1) * b
                    shade = mix(c, light, t**1.36) * (
                        0.92
                        + 0.104 * cos(22 * x + phase + t * 3)
                        + 0.084 * sin(76 * x + t)
                    )
                    row.append((pos(x, t, b), shade))
                rows.append(row)
            strip(tag, rows, 3)
        rows = []
        for j in range(9):
            a = pi * j / 8
            rows.append(
                [
                    (
                        pos(2 * k / n - 1, 1, cos(a)) + d * h * 0.067 * sin(a),
                        light * (0.85 + 0.17 * sin(a) + 0.079 * cos(57 * k / n)),
                    )
                    for k in range(n + 1)
                ]
            )
        strip(tag, rows, 3)
        for x in [-1, 1]:
            strip(
                tag,
                [
                    [(pos(x, j / steps, b), c) for b in [-1, 1]]
                    for j in range(steps + 1)
                ],
                3,
            )
        for j in range([1630, 330, 65][lod]):
            x = R(-1, 1)
            a = R(0, pi)
            if j % 3:
                q = pos(x, 1, cos(a)) + d * h * 0.058 * sin(a)
                out = v * cos(a) + d * sin(a)
            else:
                side = (-1) ** j
                q = pos(x, R(0.19, 0.98), side)
                out = v * side
            color = mix(c, light, R(0.41, 1)) * R(0.77, 1.22)
            filament(
                tag,
                q,
                q + (out + u * R(-0.25, 0.25)) * R(0.001, 0.0033),
                0.00067,
                color,
            )
        for j, e in enumerate(ring(d, 24)):
            z = p + d * h * R(0.09, 0.36)
            filament(tag, p, z + e * 0.009, 0.0031, c * R(0.8, 1.22))
            if senile:
                ball(F, z + e * 0.005, d, 0.0011, 0.0009, col("332123"))


def marigold(p, d, R):
    u, v = frame(d)
    with study("floretStudy", unit(d + u * 0.57)):
        tube(
            B,
            [p - d * 0.001, p + d * 0.012, p + d * 0.018],
            [0.0041, 0.0096, 0.012],
            [green(0.24), green(0.46), green(0.31)],
            12,
        )
        for e in ring(d, 12):
            filament(B, p + e * 0.0035, p + e * 0.012 + d * 0.021, 0.00184, green(0.28))
        c = choose(["f16c07", "fe9c08", "ffbd07", "ffdc27"], R(0.16, 0.88))
        z = p + d * 0.018
        ball(B, z + d * 0.007, d, 0.014, 0.017, c * 0.89)
        for j in range([8, 6, 4][lod]):
            t = j / ([8, 6, 4][lod] - 1)
            k = round(mix([24, 16, 12][lod], 5, t))
            for e in ring(d, k, 2.4 * j):
                q = z + d * 0.013 * t + e * (0.012 - 0.011 * t)
                a = unit(e * (1.04 - t) + d * (0.14 + t * 0.86))
                span = R(0.018, 0.024)
                # Rotate each floret toward the axis without flattening the fluted edge.
                b = e.cross(d)
                normal = unit(b.cross(a))
                color = mix(c, col("ffdd23"), R(0.05, 0.44)) * R(0.94, 1.06)
                petal(
                    q,
                    normal,
                    a,
                    span,
                    0.0064 * (1 - 0.25 * t),
                    R(-0.15, 0.22),
                    col("be5105"),
                    color,
                    "ruffle",
                    R(0, tau),
                )


def bud(p, d, R):
    radius = [0.0101, 0.0062, 0.0035, 0.0055, 0.0107, 0.009, 0.0059][sp]
    length = [0.042, 0.019, 0.018, 0.016, 0.021, 0.024, 0.042][sp]
    tone = col(
        ["ea1d3a", "df2987", "ef4021", "fff8d7", "ca1942", "edaf16", "8e62c7"][sp]
    )
    if sp == 2:
        for j, e in enumerate(ring(d, 14)):
            a = unit(d + e * (0.19 + 0.46 * (j % 2)))
            end = p + a * R(0.016, 0.029)
            tube(B, [p, end], [0.0011, 0.00082], [green(0.17), tone * 0.85], 5)
            ball(B, end, a, 0.0066, 0.0023, tone, flute=0.152)
        return
    calyx(p, d, radius, green(0.32))
    base = p + d * length * 0.41
    ball(
        B, base, d, length * 0.56, radius, tone, [16, 9, 5][lod], [10, 5, 3][lod], 0.091
    )
    for k, e in enumerate(ring(d, 5 if sp != 5 else 9)):
        if sp == 6:
            pts = []
            for i in range(13):
                t = i / 12
                side = e * cos(t * 4.3) + d.cross(e) * sin(t * 4.3)
                pts.append(
                    base
                    - d * (length * 0.56 * cos(pi * t))
                    + side * radius * sin(pi * t)
                )
            tube(B, pts, 0.00042, col("d4bcf4"), 4)
        else:
            tint = green(0.39) if sp not in [1, 4] else tone * 0.74
            frac = [0.44, 1.18, 0.41, 0.38, 0.33, 0.86, 0.52][sp]
            rows = []
            for j in range([9, 5, 3][lod]):
                t = j / ([9, 5, 3][lod] - 1)
                w = radius * (0.64 if sp == 5 else 0.56) * (1 - 0.98 * t * t)
                z = (
                    p
                    + e * radius * (0.59 + 0.536 * sin(t * pi * 0.72))
                    + d * length * t * frac
                )
                rows.append(
                    [
                        (
                            z
                            + e.cross(d) * w * x
                            - e * radius * 0.13 * x * x * (1 - t),
                            tint * (0.76 + 0.37 * t),
                        )
                        for x in [-1, 0, 1]
                    ]
                )
            strip(B, rows, 0)


def late(p, d, R):
    if sp == 1:
        paper(p, d, R, True)
        return
    if sp == 3:
        jasmine(p, d, R, True)
        return
    if sp == 2:
        for j, e in enumerate(ring(d, 9)):
            a = unit(d * (0.38 + 0.5 * (j % 2)) + e)
            q = p + a * R(0.016, 0.026)
            tube(F, [p, q], [0.0014, 0.00086], col("9e5b3d"))
            c = choose(
                ["559038", "b69939", "ac3930", "581c3c", "2f142c"], R(0.19, 0.99)
            )
            ball(F, q, a, 0.0062, 0.0056, c, [11, 6, 4][lod])
            ball(F, q + a * 0.0054, a, 0.0011, 0.00167, col("5c3227"), 6, 3)
        return
    if sp == 0:
        calyx(p, d, 0.009, green(0.21), tag=F)
        for e in ring(d, 5):
            petal(
                p,
                d,
                e,
                0.012,
                0.006,
                2.8,
                col("902035"),
                col("a53f46"),
                "ruffle",
                R(0, tau),
                tag=F,
            )
        return
    if sp == 4:
        crest(p, d, R, True)
        return
    if sp == 5:
        tube(
            F,
            [p, p + d * 0.018, p + d * 0.025],
            [0.0044, 0.0088, 0.0097],
            [green(0.18), dry(0.34), dry(0.56)],
            12,
        )
        for j, e in enumerate(ring(d, 42)):
            q = p + d * 0.018 + e * R(0.003, 0.008)
            a = unit(d + e * R(0.07, 0.56))
            tube(F, [q, q + a * 0.013], [0.00061, 0.00038], col("443027"), 4)
            filament(F, q + a * 0.012, q + a * 0.021, 0.00129, dry(0.96))
            if j % 4 == 0:
                petal(
                    q,
                    d,
                    e,
                    0.009,
                    0.0031,
                    1.16,
                    dry(0.18),
                    col("b64b0a"),
                    "ruffle",
                    j,
                    tag=F,
                )
        return
    calyx(p, d, 0.0059, dry(0.47), tag=F)
    ball(F, p + d * 0.004, d, 0.0062, 0.0057, dry(0.57), [16, 8, 5][lod], flute=0.081)
    for e in ring(d, 3):
        tube(
            F,
            [p, p + d * 0.005 + e * 0.00583, p + d * 0.011],
            [0.00051, 0.00029, 0.00019],
            dry(0.22),
            4,
        )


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
        if sp < 4:
            woody()
        elif sp < 6:
            herbs()
        else:
            vine()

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
