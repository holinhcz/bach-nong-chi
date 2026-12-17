"""Vietnamese hillside flora. Run with Blender 4.3 in background."""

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
    "co-tranh-doi",
    "choi-chit",
    "guot",
    "da-quy",
    "ngu-sac",
    "mam-xoi-rung",
    "do-quyen",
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
        asset={"version": "2.0", "generator": "Nông Bách Chí · Ven đồi"},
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
    heading = side.cross(up)
    twist = U(-1.5, 1.5)
    tilt = U(0.045, 0.62)
    swing = U(-0.16, 0.16)
    if sp == 1:
        tilt = U(0.42, 0.95)
        twist *= 0.55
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


B = "Blossoms"
T = "Twigs"
F = "Fruit"
S = "Trunk"


def plume(p, d, size, seed):
    R = random.Random(seed).uniform
    u, v = frame(d)
    with study("floretStudy", v):
        meta["bloomCount"] += 1
        if sp == 0:
            straw = col("dfbe84" if stage == 2 else "b59865")
            axis = lambda t: p + size * (d * t + u * 0.067 * t * t)
            tube(
                B,
                [axis(j / 5) for j in range(6)],
                [0.0011 - 0.00018 * j for j in range(6)],
                straw,
            )
            for i in range([206, 94, 48][lod]):
                t = R(0, 0.94)
                a = i * 2.4
                e = u * cos(a) + v * sin(a)
                z = axis(t)
                foot = z + d * R(0.004, 0.011) + e * 0.0026
                fuzz = (
                    choose(["c8a778", "edddbb", "fffbee"], R(0.27, 1))
                    if stage == 2
                    else choose(["c1aa91", "f6e8d0", "ffffff"], R(0.45, 1))
                )
                reach = (
                    0.011
                    * (0.45 + 0.55 * sin(pi * t) ** 0.45)
                    * (1.25 if stage == 2 else 1)
                )
                if lod == 0:
                    filament(B, z, foot, 0.0008, straw)
                    ball(B, foot, d, 0.0018, 0.00073, col("99643c"), 4, 2)
                for j in range([6, 5, 3][lod]):
                    tip = (
                        foot
                        + d * R(0.006, 0.021)
                        + e * reach * R(0.4, 1.26)
                        + e.cross(d) * R(-0.004, 0.004)
                    )
                    filament(
                        B,
                        foot if not lod else z,
                        tip,
                        [0.00034, 0.00085, 0.0016][lod],
                        fuzz,
                    )
        else:
            # An open panicle with arched primary branches, spraylets and tiny spikelets.
            c = col("b79564" if stage == 2 else "938253")

            def spine(t):
                return p + size * (d * t - Y * t * t * 0.36)

            tube(
                B,
                [spine(i / 10) for i in range(11)],
                [0.0024 - 0.00021 * i for i in range(11)],
                c,
            )
            for i in range(20):
                t = (i + 0.1) / 21
                a = i * 2.4
                e = u * cos(a) + v * sin(a)
                ax = d * R(0.61, 0.97) + e * R(0.29, 0.48) - Y * t * 0.54
                length = size * (1 - t) ** 0.68 * R(0.58, 0.84)
                q = spine(t)

                def arm(h):
                    return q + length * (ax * h - Y * 0.34 * h * h)

                tube(
                    B,
                    [arm(j / 5) for j in range(6)],
                    [0.00088 - 0.00014 * j for j in range(6)],
                    c,
                    [4, 3, 3][lod],
                )
                for j in range(9):
                    h = 0.21 + 0.77 * j / 9
                    z = arm(h)
                    w = unit(ax - Y * h * 0.7 + e.cross(d) * (-1) ** j * 0.43)
                    end = z + w * R(0.028, 0.068)
                    color = choose(
                        (
                            ["bf9350", "efd3a1", "fff4c4"]
                            if stage == 2
                            else ["865043", "ad7951", "dbc07e"]
                        ),
                        R(0.02, 0.98),
                    )
                    filament(B, z, end, 0.0007, color)
                    for k in range([8, 5, 3][lod]):
                        r = mix(z, end, k / [8, 5, 3][lod])
                        direction = unit(w + e.cross(d) * (-1) ** k * R(0.14, 0.62))
                        if not lod:
                            ball(
                                B,
                                r + direction * 0.0028,
                                direction,
                                0.0036,
                                0.00108,
                                color * R(0.73, 1.2),
                                4,
                                2,
                            )
                        else:
                            filament(B, r, r + direction * 0.01, 0.0021, color)


def grasses():
    n = ([21, 32, 41] if sp == 0 else [6, 10, 14])[stage]
    radius = ([0.20, 0.32, 0.42] if not sp else [0.105, 0.18, 0.275])[stage]
    for i in range(n):
        a = 2.4 * i + U(-0.37, 0.37)
        r = sqrt(i / n)
        e = rad(a)
        p = e * r * radius
        flower = stage and (i % 3 == 0 if not sp else i % 3 != 2)
        h = (
            ([0.092, 0.158, 0.16] if not sp else [0.6, 1.65, 1.82])[stage]
            * U(0.72, 1.19)
            * (1 - 0.46 * r**3)
        )
        if sp and not flower:
            h *= 0.69
        wind = X * ([0.03, 0.11, 0.45][stage])

        def stem(t):
            return p + h * (
                Y * t
                + e * (0.058 + r * r * 0.47) * t
                + wind * t * t
                + rad(a + 1.4) * 0.046 * sin(5 * t)
            )

        count = 6 if not sp else 11
        nodes = [stem(j / count) for j in range(count + 1)]
        width = 0.0031 if not sp else 0.0087
        c = green(U(0.08, 0.39))
        tube(
            S,
            nodes,
            [width * (1.35 - 0.76 * j / count) for j in range(count + 1)],
            [mix(dry(0.29), c, min(1, j / 3)) for j in range(count + 1)],
        )
        for j in range(1, count + 1):
            t = j / count
            d = unit(nodes[j] - nodes[j - 1])
            base = nodes[j]
            w = width * (1.35 - 0.76 * t)
            if sp:
                tube(
                    T,
                    [base - d * 0.028, base - d * 0.005, base, base + d * 0.003],
                    [w, w * 1.23, w * 1.25, w * 0.82],
                    [c, c, col("b3a467"), c],
                )
                if j < 3:
                    continue
            else:
                tube(T, [base - d * 0.018, base + d * w * 0.78], [w, w * 1.24], c)
            old = j <= 3 + sp and U(0, 1) < [0.1, 0.45, 0.87][stage]
            color = dry(U(0.25, 0.84)) if old else green(U(0.08, 0.38) + 0.37 * t)
            L = (
                (U(0.43, 0.73) if sp else U(0.45, 0.86))
                * (0.65 if stage == 0 else 1)
                * (0.58 + 0.42 * sin(t * pi))
            )
            with (
                study("leafStudy", Y + rad(a) * 0.27) if j == 4 and not old else blank()
            ):
                blade(
                    base,
                    rad(a + j * pi + U(-0.48, 0.48)),
                    d,
                    L,
                    U(0.019, 0.036) if sp else U(0.0038, 0.008),
                    U(0.6, 1.64) + (0.66 if old else 0) + 0.44 * (1 - t),
                    color,
                    old,
                )
        if flower:
            z = nodes[-1]
            d = unit(Y + wind + e * r * U(0.22, 0.62))
            m = z + d * U(0.11, 0.25) if sp else z + d * U(0.51, 0.91)
            tube(T, [z, m], [width * 0.6, width * 0.36], green(0.47))
            plume(m, d, U(0.33, 0.54) if sp else U(0.105, 0.18), i + 915 * stage)


def fork_leaf(p, d, L, shade, fertile):
    v = unit(Y.cross(d))
    normal = unit(d.cross(v))
    curve = U(0.25, 0.73)
    roll = U(-0.47, 0.47)
    N = int(L * 88)
    nodes = [
        p + L * (d * t - Y * curve * t * t * 0.61 + v * 0.047 * sin(4 * t))
        for t in [j / N for j in range(N + 1)]
    ]
    with study("leafStudy", normal) if fertile or not stage else blank():
        tube(T, nodes, [0.00145 - 0.00112 * j / N for j in range(N + 1)], shade * 0.81)
        for j in range(1, N + 1):
            t = j / N
            along = unit(nodes[j] - nodes[j - 1])
            side = unit(v + normal * (roll * t + 0.15 * sin(4 * t)))
            w = 0.0046 * (1 - 0.48 * t**5)
            for sign in [-1, 1]:
                a = unit(
                    side * sign + along * (0.29 + 0.88 * t**3) + normal * U(0.07, 0.29)
                )
                b = unit(normal.cross(a))
                up = unit(a.cross(b))
                z = nodes[j]
                l = (
                    (0.025 + 0.031 * sin(pi * t**0.74))
                    * (1 - 0.73 * t**7)
                    * U(0.89, 1.11)
                )
                c = shade * U(0.87, 1.13)

                def rib(u):
                    return z + l * (a * u + along * 0.13 * u * u - up * 0.15 * u * u)

                spores = fertile and 3 <= j <= N - 4
                with (
                    study("fruitStudy", -up + 0.22 * b)
                    if spores and sign == 1
                    else blank()
                ):
                    n = [6, 4, 2][lod]
                    rows = []
                    for h in range(n + 1):
                        u = h / n
                        r = w * (0.84 + 0.18 * sin(4 * u)) * (1 - 0.958 * u**5)
                        rows.append(
                            [
                                (
                                    rib(u) + r * (b * x + up * x * x * 0.21),
                                    c * (1.14 if not x else 0.96),
                                )
                                for x in ([-1, 0, 1] if not lod else [-1, 1])
                            ]
                        )
                    strip("Leaves", rows, 2)
                    if spores:
                        meta["fruitCount"] += 1
                        if not lod:
                            for i in range(7):
                                for k in [-1, 1]:
                                    u = 0.17 + 0.096 * i + 0.026 * k
                                    pt = rib(u) + b * k * 0.00144 - up * 0.00017
                                    ball(
                                        F,
                                        pt,
                                        up,
                                        0.00039,
                                        0.00062,
                                        choose(["8a471c", "e2a043"], i / 7),
                                        5,
                                        3,
                                    )


def fern():
    n = [6, 13, 19][stage]
    for i in range(n):
        a = 2.4 * i + U(-0.47, 0.47)
        r = sqrt(i / n)
        e = rad(a)
        p = e * r * [0.11, 0.23, 0.32][stage]
        h = U(0.68, 1.07) * [0.32, 0.65, 0.76][stage] * (1 - 0.57 * r * r)
        q = p + h * (Y + e * r * 0.52) + X * 0.12 * stage * r
        c = green(U(0.08, 0.39))
        drying = stage == 2 and i % 4 == 2
        if drying:
            c = dry(0.34)
        tube(
            S,
            [p, mix(p, q, 0.51) - e * h * 0.084, q],
            [0.004, 0.0033, 0.0027],
            [dry(0.11), col("536024"), c],
        )
        for k in [-1, 1]:
            heading = rad(a + k * 0.79)
            z = q + (heading + Y * U(0.21, 0.81)) * U(0.10, 0.20)
            tube(T, [q, mix(q, z, 0.5) + Y * 0.018, z], [0.0028, 0.0023, 0.0019], c)
            ball(T, z, heading, 0.0032, 0.0032, col("967639"))
            for side in [-1, 1]:
                d = unit(rad(a + k * 0.79 + side * 0.64) + Y * U(-0.07, 0.67))
                fork_leaf(
                    z,
                    d,
                    U(0.20, 0.346) * (0.72 if not stage else 1),
                    c * (1.32 if stage == 0 else 1.13),
                    stage and i % 4 == 0 and side == 1,
                )
    for i in range([3, 4, 2][stage]):
        p = rad(i * 2.4) * 0.115
        e = rad(0.43 + i * 2.4)
        q = p + (Y + e * 0.46) * U(0.42, 0.68)
        tube(S, [p, mix(p, q, 0.5) - e * 0.06, q], [0.0036, 0.003, 0.0028], green(0.4))
        with study("floretStudy", e.cross(Y) + 0.31 * Y):
            meta["bloomCount"] += 1

            def curl(t):
                a = 11.8 * t
                return (
                    q
                    + e * 0.0375
                    + (Y * sin(a) - e * cos(a)) * (0.0375 * (1 - 0.884 * t))
                )

            nn = [54, 28, 16][lod]
            tube(
                B,
                [curl(i / nn) for i in range(nn + 1)],
                [0.003 - 0.00184 * i / nn for i in range(nn + 1)],
                [green(0.34 + 0.5 * i / nn) for i in range(nn + 1)],
            )
            for j in range(22):
                t = 0.07 + 0.035 * j
                d = unit(curl(t + 0.01) - curl(t))
                point = curl(t) + e.cross(Y) * 0.0038 * (-1) ** j
                ball(B, point, d, 0.0053, 0.0031, green(0.53 + 0.31 * t))


def folium(p, h, L, shade, young):
    # Attached petiole and arched midrib. Parametric edge lobes keep their shape from both sides.
    s = sp - 3
    side = unit(Y.cross(h))
    a = unit(h + Y * U(0.18, 0.61))
    q = p + a * L * [0.32, 0.29, 0.62, 0.25][s]
    w = L * [0.397, 0.356, 0.511, 0.219][s] * U(0.86, 1.10)
    r = L * [0.012, 0.012, 0.014, 0.017][s]
    stem = green(0.4) if sp != 5 else col("9a5034")
    tube(
        T,
        [p, mix(p, q, 0.58) - Y * L * 0.028, q + a * r * 1.10],
        [r * 1.36, r, r * 0.85],
        [stem * 0.69, stem, shade],
    )
    d = unit(h + Y * (U(0.18, 0.56) + young * 0.68))
    n = unit(d.cross(side))
    phase = U(0, tau)
    bend = U(0.30, 0.79) if not young else U(0.13, 0.43)
    tilt = U(-0.43, 0.43)

    def vertex(t, x):
        ax = q + L * (t * d - Y * bend * t * t + side * 0.027 * sin(t * 5))
        if sp == 3:
            f = (
                0.64
                + 0.48 * exp(-(((t - 0.29) / 0.084) ** 2))
                + 0.21 * exp(-(((t - 0.13) / 0.048) ** 2))
                - 0.27 * exp(-(((t - 0.432) / 0.06) ** 2))
            )
            width = (0.02 + 0.98 * sin(pi * t) ** 0.81) * (1.24 - 0.54 * t) * f
        elif sp == 5:
            width = (
                (0.026 + 0.974 * sin(pi * t) ** 0.54)
                * (1.52 - 1.11 * t)
                * (
                    0.98
                    + 0.11 * cos(5 * pi * t + 0.68)
                    - 0.18 * exp(-(((t - 0.62) / 0.045) ** 2))
                )
            )
        elif sp == 4:
            width = (0.02 + 0.98 * sin(pi * t) ** 0.78) * (1.31 - 0.71 * t)
        else:
            width = (0.025 + 0.975 * sin(pi * t) ** 0.674) * (0.58 + 0.76 * t)
        if sp != 6:
            width *= 1 + 0.044 * cos(36 * pi * t + phase)
        u = w * width
        sag = (
            0.137 * abs(x)
            + tilt * x * sin(t * pi)
            + 0.047 * x * x * sin(17 * t + phase + x)
        )
        if sp == 4:
            sag += 0.055 * sin(39 * t - 3 * abs(x)) * abs(x)
        pt = ax + u * (side * x + n * sag)
        if sp == 5:
            pt -= d * (u * x * x * 0.55 * max(0, 1 - 2.5 * t) ** 2)
        return pt

    m = [36 if sp != 6 else 16, 12, 6][lod]
    cols = [8 if sp != 6 else 4, 4, 2][lod]
    with study("leafStudy", unit(n + Y * 0.32)) if not young else blank():
        rows = []
        for i in range(m + 1):
            t = i / m
            row = []
            for j in range(cols + 1):
                x = 2 * j / cols - 1
                c = shade * (
                    0.84
                    + 0.17 * t
                    + 0.086 * abs(x)
                    + 0.047 * cos(27 * t + phase + x * 4)
                )
                if not x:
                    c = mix(c, col("d7db7b"), 0.22)
                row.append((vertex(t, x), c))
            rows.append(row)
        strip("Leaves", rows, 2)
        if not lod:
            vein = mix(shade, col("e2e292"), 0.51)
            tube(
                "Veins",
                [vertex(i / 12, 0) for i in range(13)],
                [r * (0.77 - 0.06 * i) for i in range(13)],
                vein,
                4,
            )
            if sp != 6:
                for i in range(5):
                    t = 0.049 + i * 0.155
                    for k in [-1, 1]:
                        tip = (
                            [0.14, 0.29, 0.58, 0.67, 0.78]
                            if sp == 3
                            else (
                                [0.18, 0.36, 0.56, 0.687, 0.83]
                                if sp == 5
                                else [0.227, 0.388, 0.544, 0.71, 0.85]
                            )
                        )[i]
                        pts = [
                            vertex(t + (tip - t) * j / 5, k * j * 0.184) + n * r * 0.09
                            for j in range(6)
                        ]
                        tube(
                            "Veins",
                            pts,
                            [r * (0.34 - 0.059 * j) for j in range(6)],
                            vein * 0.89,
                            3,
                        )


def branch(nodes, r, tip, c, tag=T):
    d = unit(nodes[1] - nodes[0])
    tube(
        tag,
        nodes,
        [
            mix(r, tip, i / (len(nodes) - 1)) * (1.26 if i == 0 else 1)
            for i in range(len(nodes))
        ],
        c,
        [9, 6, 4][lod],
    )
    if tag == T:
        tube(
            T,
            [nodes[0] - d * r * 0.64, nodes[0] + d * r * 0.86, nodes[0] + d * r * 2.6],
            [r * 0.83, r * 1.39, r * 0.97],
            c * 0.94,
        )
    if sp == 5:
        for i, p in enumerate(nodes[1:]):
            a = rad(i * 2.4 + c.x)
            size = max(0.007, mix(r, tip, (i + 1) / (len(nodes) - 1)) * 2.1)
            tube(
                T,
                [p, p + a * size * 0.63, p + a * size - Y * 0.006],
                [0.0026, 0.0017, 0.00014],
                col("963f29"),
                [6, 4, 3][lod],
            )


def shrub():
    s = sp - 3
    # Structure is sampled once per form. Each level replays identical dimensions and branch junctions.
    h = [
        [0.70, 1.47, 1.63],
        [0.43, 0.85, 1.12],
        [0.46, 1.12, 1.33],
        [0.43, 0.97, 1.28],
    ][s][stage]
    trunks = [[4, 7, 9], [4, 6, 8], [4, 7, 9], [5, 8, 10]][s][stage]
    leaf_size = [0.181, 0.084, 0.107, 0.054][s]
    c = col(["797133", "826037", "915837", "795237"][s])
    idx = 0
    for i in range(trunks):
        f = i / trunks
        a = 2.4 * i + U(-0.36, 0.36)
        u = rad(a)
        base = u * (0.012 + f * 0.065) * h
        length = h * U(0.78, 1.09) * (1 - 0.4 * f**1.62)
        sway = h * f * [0.46, 0.69, 0.82, 0.59][s]
        count = [9, 8, 9, 8][s]

        def axis(t):
            return (
                base
                + Y * (length * t - t**3 * sway * (0.74 if sp == 5 else 0.09))
                + u * sway * t * (0.35 + 0.7 * t)
                + rad(a + 1.37) * h * 0.037 * sin(7 * t)
            )

        nodes = [axis(j / count) for j in range(count + 1)]
        r = h * [0.009, 0.011, 0.0068, 0.0098][s]
        branch(nodes, r, r * 0.32, c, S)
        branches = [(nodes[-4:], a, True)]
        for j in range(2, count - 1):
            if (sp == 3 and j % 2 == 0 and j != 2) or (
                sp != 3 and stage == 0 and j % 2
            ):
                continue
            start = nodes[j]
            angle = a + 2.39 * j + U(-0.33, 0.33)
            direction = rad(angle)
            span = h * U(0.24, 0.51) * (1 - 0.44 * j / count)
            rise = U(0.37, 1.01) if sp != 5 else U(0.29, 0.79)

            def at(t):
                return start + span * (
                    direction * (0.87 * t - 0.15 * t * t)
                    + Y * (rise * t + t * t * (0.23 if sp != 5 else -0.49))
                    + rad(angle - 1.57) * 0.06 * sin(t * 5)
                )

            arm = [at(k / 5) for k in range(6)]
            branch(arm, r * 0.53, r * 0.17, mix(c, green(0.18), 0.29))
            branches.append((arm, angle, False))
            if sp in (4, 6) and j % 2 == 1:
                b = angle + 1.25
                z = arm[2]
                spur = [
                    z + (rad(b) * 0.76 + Y * 0.89) * span * t * 0.57
                    for t in (0, 0.33, 0.67, 1)
                ]
                branch(spur, r * 0.29, r * 0.128, c)
                branches.append((spur, b, False))
        for path, ang, leader in branches:
            idx += 1
            for j, pt in enumerate(path[1:]):
                pair = 2 if sp == 4 else 1
                if sp == 6:
                    pair = 5 if j == len(path) - 2 else 2
                for k in range(pair):
                    t = (j + 1) / (len(path) - 1)
                    head = rad(
                        ang
                        + j * (pi * 0.5 if sp == 4 else 2.4)
                        + k * tau / pair
                        + U(-0.28, 0.28)
                    )
                    young = t > 0.85 and (stage == 0 or idx % 4 == 1)
                    L = (
                        leaf_size
                        * U(0.69, 1.215)
                        * (0.73 if young else 1)
                        * (0.74 if stage == 0 else 1)
                    )
                    shade = choose(
                        [
                            ["225b37", "4b842f", "a0c343"],
                            ["164b30", "427c31", "95bc4a"],
                            ["224e37", "377638", "99b440"],
                            ["153e30", "2a6235", "7ea33b"],
                        ][s],
                        U(0.11, 0.73) + young * 0.29,
                    )
                    if stage == 2 and not young and U(0, 1) < 0.07:
                        shade = mix(shade, dry(0.51), 0.68)
                    folium(pt, head, L, shade, young)
            if stage == 0:
                continue
            p = path[-1]
            d = unit(Y * U(0.39, 1.13) + rad(ang) * 0.58 + unit(p - path[-2]) * 0.27)
            if idx % 7 == 0:
                bud(p, d, leaf_size * 0.11)
                continue
            if stage == 2 and idx % 3 != 0:
                fruit(p, d, idx)
            else:
                flowers(p, d, idx)


def whorl(d, n):
    u, v = frame(d)
    for i in range(n):
        yield u * cos(i * tau / n) + v * sin(i * tau / n)


def petal(tag, p, d, e, L, W, lift, c1, c2, shape=0):
    b = d.cross(e)
    steps = [10, 6, 3][lod] if not shape else [5, 2, 1][lod]
    cols = [6, 4, 2][lod] if not shape else [4, 2, 2][lod]
    rows = []
    for i in range(steps + 1):
        t = i / steps
        w = W * (0.13 + 0.87 * sin(pi * t**1.57) ** 0.54)
        row = []
        for j in range(cols + 1):
            x = j * 2 / cols - 1
            h = (
                lift * t
                + (0.11 + 0.05 * shape) * sin(pi * t)
                + 0.088 * x * x * sin(t * pi)
                + 0.023 * sin(x * 11) * t * t
            )
            z = t - 0.038 * t**5 * cos(8 * x)
            row.append(
                (
                    p + e * L * z + d * L * h + b * x * w,
                    mix(c1, c2, t**0.68) * (1 - 0.09 * x * x),
                )
            )
        rows.append(row)
    strip(tag, rows, 3)


def bud(p, d, r):
    z = p + d * r * 2.8
    tube(T, [p, z], [r * 0.21, r * 0.13], green(0.28))
    ball(
        B,
        z,
        d,
        r * 1.23,
        r * 0.7,
        col(["a2a72f", "df852c", "e9daca", "c53a5b"][sp - 3]),
        flute=0.095,
    )
    for e in whorl(d, 5):
        petal(B, z - d * r, d, e, r * 0.76, r * 0.37, 1.45, green(0.16), green(0.53), 1)


def receptacle(z, d, r, n):
    ball(B, z - d * r * 0.19, d, r * 0.58, r * 0.94, green(0.26))
    for e in whorl(d, n):
        petal(
            B,
            z - d * r * 0.53,
            d,
            e,
            r * 1.15,
            r * 0.34,
            0.38,
            green(0.13),
            green(0.54),
            1,
        )


def sunflower(z, d, R):
    with study("floretStudy", d):
        meta["bloomCount"] += 1
        receptacle(z, d, 0.014, 11)
        for e in whorl(d, int(R(10, 15))):
            petal(
                B,
                z + e * 0.006,
                d,
                e,
                R(0.035, 0.049),
                R(0.0073, 0.0112),
                R(-0.35, 0.09),
                col("da7608"),
                col("ffdd17"),
            )
        ball(B, z + d * 0.002, d, 0.007, 0.0143, col("d27b0d"), [18, 10, 7][lod])
        u, v = frame(d)
        for j in range([104, 43, 17][lod]):
            t = sqrt((j + 0.35) / [104, 43, 17][lod])
            e = u * cos(2.4 * j) + v * sin(2.4 * j)
            m = z + d * (0.002 + 0.0066 * sqrt(1 - t * t)) + e * 0.0139 * t
            axis = unit(d + e * t * 0.58)
            c = choose(["995414", "f39702", "ffcd04", "fff365"], t)
            if not lod:
                tube(
                    B,
                    [m - axis * 0.0007, m + axis * 0.003, m + axis * 0.004],
                    [0.00088, 0.00113, 0.00129],
                    c,
                    5,
                )
                ball(B, m + axis * 0.0042, axis, 0.0008, 0.00088, col("ffce22"), 5, 3)
                for k in [-1, 1]:
                    filament(
                        B,
                        m + axis * 0.004,
                        m + axis * 0.006 + e * k * 0.00085,
                        0.00031,
                        col("ffea48"),
                    )
            else:
                ball(B, m + axis * 0.0016, axis, 0.003, 0.00194, c, 5, 2)


def lantana(z, d, R):
    with study("floretStudy", d):
        meta["bloomCount"] += 1
        receptacle(z, d, 0.009, 10)
        u, v = frame(d)
        for i in range([28, 21, 14][lod]):
            a = i * 2.4
            t = sqrt(i / [28, 21, 14][lod])
            e = u * cos(a) + v * sin(a)
            axis = unit(d + e * (0.19 + t * 1.13))
            foot = z + e * t * 0.007
            end = foot + axis * 0.009 + d * 0.003
            c = choose(
                ["ffe44b", "ffbf10", "fe771e", "ec3930", "b41656"],
                t**1.6 + R(-0.13, 0.08),
            )
            tube(
                B,
                [foot, mix(foot, end, 0.74), end],
                [0.00086, 0.00102, 0.00181],
                [col("dfae65"), c, c],
                [7, 4, 3][lod],
            )
            ball(B, end, axis, 0.00055, 0.00134, col("c45207"), 6, 3)
            for k, j in enumerate(whorl(axis, 4)):
                petal(
                    B,
                    end + j * 0.00097,
                    axis,
                    j,
                    0.00305 if k else 0.00394,
                    0.00203,
                    R(-0.15, 0.25),
                    mix(col("ffdb36"), c, 0.45),
                    c,
                    1,
                )


def bramble(z, d, R):
    with study("floretStudy", d):
        meta["bloomCount"] += 1
        receptacle(z, d, 0.006, 5)
        for e in whorl(d, 5):
            petal(
                B, z, d, e, 0.011, 0.00545, R(0.12, 0.56), col("fff5bd"), col("fffdf8")
            )
        ball(B, z + d * 0.001, d, 0.003, 0.00346, col("c1cc50"))
        for j, e in enumerate(whorl(d, 32)):
            base = z + e * 0.0024
            tip = base + e * R(0.0011, 0.0037) + d * R(0.0037, 0.0065)
            tube(B, [base, tip], [0.00017, 0.000086], col("fff1cf"), 4)
            ball(B, tip, e, 0.00051, 0.00033, col("e4ad35"), 5, 3)


def azalea(z, d, R):
    with study("floretStudy", d):
        meta["bloomCount"] += 1
        receptacle(z, d, 0.0057, 5)
        # Funnel with a shared corolla below the five spreading lobes.
        n = [60, 30, 20][lod]
        k = [14, 8, 5][lod]
        up = unit(Y - d * d.y)
        side = d.cross(up)
        tint = R(0, 1)
        c = mix(col("ef2550"), col("fa617b"), tint)

        def cor(t, a):
            lobe = (0.5 + 0.5 * cos(5 * a)) ** 0.55
            w = 0.00245 + 0.027 * t**2 * (1 + 0.067 * sin(15 * a) * t)
            tip = 0.58 + 0.44 * lobe
            w *= 1 - (1 - tip) * t**4
            return (
                z
                + d * (0.032 * sin(t * 1.84) + 0.003 * sin(10 * a) * t**4)
                + w * (up * cos(a) + side * sin(a))
            )

        rows = []
        for j in range(k + 1):
            t = j / k
            rows.append(
                [
                    (
                        cor(t, tau * i / n),
                        mix(col("a81037"), c, t**0.69)
                        * (0.94 + 0.09 * cos(5 * tau * i / n) + 0.09 * t),
                    )
                    for i in range(n + 1)
                ]
            )
        strip(B, rows, 3)
        if not lod:
            for j in range(47):
                a = R(-0.54, 0.54)
                t = R(0.43, 0.87)
                ball(B, cor(t, a), d, 0.00059, R(0.00029, 0.00081), col("861335"), 5, 3)
        for i, e in enumerate(whorl(d, 10)):
            tip = z + d * R(0.035, 0.043) + e * 0.008 + up * 0.004
            tube(
                B,
                [z, z + d * 0.015 + e * 0.002, z + d * 0.029 + e * 0.005, tip],
                [0.00052, 0.00034, 0.00032, 0.00024],
                col("f39d9c"),
                [6, 4, 3][lod],
            )
            ball(B, tip, d, 0.00145, 0.00071, col("762031"))
        tube(B, [z, z + d * 0.031, z + d * 0.046 + up * 0.006], 0.00058, col("f8c593"))
        ball(B, z + d * 0.046 + up * 0.006, d, 0.0012, 0.0011, col("bd4828"))


def flowers(p, d, idx):
    R = random.Random(107 * idx + stage).uniform
    for i, e in enumerate(whorl(d, [1, 1 + (idx % 3 == 0), 3, 3][sp - 3])):
        axis = unit(d + e * (0.16 if sp == 3 else 0.68))
        z = p + axis * R(0.8, 1.2) * [0.144, 0.066, 0.053, 0.016][sp - 3]
        w = [0.0028, 0.0011, 0.00092, 0.0014][sp - 3]
        tube(T, [p, mix(p, z, 0.57) - Y * w * 2, z], [w, w * 0.72, w], green(0.28))
        if i == 2 and idx % 3 == 0:
            bud(z, axis, 0.006 if sp == 6 else 0.004)
        else:
            [sunflower, lantana, bramble, azalea][sp - 3](z, axis, R)


def fruit(p, d, idx):
    R = random.Random(idx * 893).uniform
    axis = unit(d - Y * (1.04 if sp == 5 else 0))
    z = p + axis * [0.093, 0.054, 0.058, 0.026][sp - 3]
    w = [0.0024, 0.00113, 0.0013, 0.00149][sp - 3]
    tube(T, [p, mix(p, z, 0.45) + Y * 0.008, z], [w, w * 0.76, w], green(0.28))
    with study("fruitStudy", axis * 0.77 + frame(axis)[0]):
        meta["fruitCount"] += 1
        if sp == 3:
            ball(F, z, axis, 0.009, 0.014, dry(0.23))
            for e in whorl(axis, 14):
                petal(
                    F,
                    z - axis * 0.008,
                    axis,
                    e,
                    0.015,
                    0.0038,
                    0.43,
                    dry(0.29),
                    dry(0.66),
                    1,
                )
            for j in range([66, 35, 18][lod]):
                u, v = frame(axis)
                r = sqrt(j / [66, 35, 18][lod])
                e = u * cos(2.4 * j) + v * sin(2.4 * j)
                a = unit(axis + e * r)
                q = z + e * 0.012 * r
                tube(
                    F,
                    [q, q + a * 0.007, q + a * 0.012],
                    [0.0012, 0.0016, 0.00092],
                    dry(R(0.01, 0.5)),
                    [5, 3, 3][lod],
                )
                for t in [-1, 1]:
                    filament(
                        F,
                        q + a * 0.012,
                        q + a * 0.015 + e * t * 0.001,
                        0.00044,
                        dry(0.86),
                    )
        if sp == 4:
            ball(F, z, axis, 0.004, 0.006, green(0.25))
            for j in range(13):
                u, v = frame(axis)
                r = sqrt(j / 13)
                a = unit(
                    axis * (1.06 - r) + 0.65 * r * (u * cos(2.4 * j) + v * sin(2.4 * j))
                )
                q = z + a * 0.011
                tube(F, [z, q], 0.00051, col("765337"))
                c = choose(
                    ["a3bb45", "568140", "442b4e", "211931"], R(0.32, 0.91) + r * 0.31
                )
                ball(F, q, a, 0.00391, 0.00362, c, [12, 7, 5][lod])
                ball(F, q + a * 0.00376, a, 0.00032, 0.00061, col("594635"), 5, 3)
        if sp == 5:
            for e in whorl(axis, 5):
                petal(F, z, axis, e, 0.009, 0.0036, -0.37, green(0.31), dry(0.55), 1)
            ctr = z + axis * 0.008
            ball(F, ctr, axis, 0.009, 0.009, col("9c1118"))
            for i in range([63, 41, 25][lod]):
                u, v = frame(axis)
                t = 1 - 1.84 * i / [63, 41, 25][lod]
                a = axis * t + sqrt(1 - t * t) * (u * cos(i * 2.4) + v * sin(i * 2.4))
                q = ctr + a * 0.0092
                tone = R(0.18, 0.71) + (0.28 if idx % 4 else -0.12)
                ball(
                    F,
                    q,
                    a,
                    0.00304,
                    [0.00275, 0.00312, 0.0038][lod],
                    choose(["f3c244", "ff6b30", "e92825", "b8092a"], tone),
                    [9, 6, 4][lod],
                    [6, 4, 3][lod],
                )
                if not lod:
                    filament(
                        F,
                        q + a * 0.0025,
                        q + a * 0.0041 + v * 0.00071,
                        0.00015,
                        dry(0.42),
                    )
        if sp == 6:
            for e in whorl(axis, 5):
                tube(
                    F,
                    [z, z + axis * 0.007 + e * 0.0023, z + axis * 0.015 + e * 0.0029],
                    [0.0011, 0.00179, 0.00049],
                    [dry(0.22), dry(0.41), dry(0.79)],
                )
            tube(
                F,
                [z, z + axis * 0.016, z + axis * 0.029],
                [0.0013, 0.00073, 0.00026],
                dry(0.36),
            )


def run(s, age):
    global M, U, meta, lod, sp, stage, tex
    stage = age
    sp = s
    tex = atlas()
    for lod in range(3):
        M = defaultdict(Part)
        U = random.Random(63381 + sp * 55 + stage).uniform
        meta = dict(bloomCount=0, fruitCount=0, revision=1, lod=lod)
        name = names[sp] + "-" + ["non", "no", "gia"][stage]
        if sp < 2:
            grasses()
        elif sp == 2:
            fern()
        else:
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
