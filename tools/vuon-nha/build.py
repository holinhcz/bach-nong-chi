"""Garden rosettes. Blender 4.3, metric, Y up."""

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
names = "khom la-dua nha-dam".split()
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
        if cell == 2:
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
        asset={"version": "2.0", "generator": "Nông Bách Chí · Vườn nhà"},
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


from mathutils.bvhtree import BVHTree
from functools import lru_cache


# Succulent epidermis. Pale islands follow broken transverse bands.
def skin():
    if sp != 2:
        return atlas()
    img = Image.open(io.BytesIO(atlas()))
    g = random.Random(134)
    for tile, count in [(1, 26), (2, 8)]:
        m = Image.new("L", (512, 512), 187)
        a = ImageDraw.Draw(m)
        for j in range(1350):
            x, y = g.randrange(512), g.randrange(512)
            a.line((x, y, x + 1, y + g.randint(1, 15)), g.randint(174, 205))
        for i in range(count):
            y = g.randint(48, 444)
            for j in range(g.randint(6, 19)):
                x = g.randint(44, 464)
                v = y + g.randint(-6, 6) + 13 * sin(x / 90)
                w = g.uniform(4, 18)
                h = w * g.uniform(0.18, 0.31)
                a.ellipse((x - w, v - h, x + w, v + h), g.randint(238, 255))
        img.paste(
            m.filter(ImageFilter.GaussianBlur(0.8)),
            ((tile % 2) * 512, (tile // 2) * 512),
        )
    b = io.BytesIO()
    img.save(b, format="PNG")
    return b.getvalue()


def orient(d, a):
    e = rad(a)
    return unit(e - d * e.dot(d))


@lru_cache(None)
def faces(n, k, closed):
    return [
        (
            (j * k + i, j * k + (i + 1) % k, j * k + i + k)
            if m == 0
            else (j * k + (i + 1) % k, j * k + (i + 1) % k + k, j * k + i + k)
        )
        for j in range(n - 1)
        for i in range(k if closed else k - 1)
        for m in range(2)
    ]


def geometry(spec, adjust, level):
    p, d, a, s, l, w, angle, fall, twist, lean, phase, tone, old, crown = spec
    da, dt, slim = adjust
    e = orient(d, a + da)
    v = d.cross(e)
    fleshy = sp == 2
    stepsN = ([36, 17, 9] if not crown else [18, 10, 6])[level]
    k = ([14, 8, 4] if fleshy else [12, 6, 4])[level]
    data = []
    cen = p + e * s * 0.67
    prev = None
    for t in steps(stepsN):
        ang = angle + dt * (0.22 + 0.78 * t) + fall * (0.32 * t + 0.68 * t**1.62)
        if sp == 1:
            ang += 0.22 * sin(phase + 4 * t) * t + 0.19 * sin(phase + 2.5) * sin(pi * t)
        if sp == 2:
            ang += (
                0.12 * sin(phase + 3.9 * t) * sin(pi * t)
                + (0.27 if old else 0.059) * t**4
            )
        h = unit(
            d * cos(ang)
            + e * sin(ang)
            + v * (lean * t + (0.08 if sp == 1 else 0.03) * sin(t * 6 + phase) * t)
        )
        if prev is not None:
            cen = cen + unit(prev + h) * (l / stepsN)
        prev = h
        across = unit(v - h * v.dot(h))
        normal = across.cross(h) * -1
        roll = twist * t**1.3 + 0.095 * t * sin(phase + t * 7)
        side = across * cos(roll) + normal * sin(roll)
        up = h.cross(side)
        if sp == 1:
            wid = (0.55 + 0.45 * (1 - exp(-t * 18))) * (1 - 0.998 * t**4.1) ** 0.82
        elif sp == 0:
            wid = (0.81 + 0.24 * (1 - exp(-t * 18))) * (1 - 0.999 * t**1.65) ** 0.98
        else:
            wid = (0.64 + 0.42 * (1 - exp(-t * 22))) * (
                1 - 0.994 * t ** (1.67 + 0.18 * sin(phase))
            ) ** (0.88 + 0.094 * cos(phase))
        width = (
            w * wid * (1 + 0.029 * sin(t * 17 + phase)) * (slim + (1 - slim) * 0.63 * t)
        )
        row = []
        for z in range(k * 2 if fleshy else k + 1):
            x = (z if z <= k else 2 * k - z) * 2 / k - 1
            if fleshy:
                y = (
                    0.214 * x * x
                    if z <= k
                    else 0.214 * x * x
                    - (0.845 - 0.24 * t) * sqrt(max(0, 1 - x * x)) ** 0.78
                )
            else:
                y = (0.38 if sp == 1 else 0.26) * (1 - 0.57 * t) * abs(
                    x
                ) ** 1.32 + 0.48 * exp(-15 * t) * x * x
                if sp == 1:
                    y += 0.036 * cos(3 * pi * x) + 0.04 * sin(t * 15 + phase) * x
                    if l < 0.277:
                        y += 0.48 * x * x * (1 - t)
                y += 0.039 * t * sin(21 * t + phase + x) * x * x
            row.append(cen + width * (side * x + up * y))
        data.append((row, side, h, up))
    return data, e, k


def fit_all(items):
    # Preserve each axil. Try nearby directions before reducing the width of a sheath.
    result = []
    taken = [[] for i in range(3)]
    guard = None
    if sp == 0 and stage:
        m = M[F if stage == 2 else B]
        guard = BVHTree.FromPolygons(m.p, m.f, all_triangles=True)
    for index, spec in enumerate(items):
        alts = [(0, 0, 1)]
        for f in (1, 0.88, 0.74, 0.59):
            for x, y in [
                (0, 0),
                (1, 0),
                (-1, 0),
                (0, 1),
                (0, -1),
                (2, -1),
                (-2, 1),
                (3, 1),
                (-3, -1),
                (1, 2),
                (-1, -2),
                (-4, 2),
                (4, -2),
                (6, 2),
                (-6, -2),
                (6, -4),
                (-3, -5),
                (0, -5),
                (9, -6),
                (-9, -6),
                (11, 1),
                (-11, 2),
                (16, -3),
                (-16, -1),
                (21, 0),
                (-21, -4),
            ]:
                alts.append((x * 0.061, y * 0.066, f))
        if sp and index >= 10:
            # Search the remaining open sectors for axillary shoots in crowded clumps.
            alts.extend(
                (0.20 * x, 0.098 * y, f)
                for f in [0.94, 0.73]
                for x in range(-15, 16)
                for y in [0, -3, 3, -6, 6]
            )
        best = 30000
        for adjust in alts:
            cost = 0
            trees = []
            for level in (2, 1, 0):
                prof, e, k = geometry(spec, adjust, level)
                rows = [x[0] for x in prof]
                if min(q.y for r in rows for q in r) < 0:
                    cost += 40000
                    break
                bvh = BVHTree.FromPolygons(
                    [p for row in rows for p in row],
                    faces(len(rows), len(rows[0]), sp == 2),
                    all_triangles=True,
                )
                trees.append((level, bvh))
                if guard is not None and not spec[-1]:
                    cost += len(bvh.overlap(guard))
                for other in taken[level]:
                    cost += len(bvh.overlap(other))
                    if cost >= best:
                        break
                if cost >= best:
                    break
            if cost < best:
                best = cost
                pick = adjust
                selected = trees
            if not cost:
                break
        if best == 30000:
            raise RuntimeError((spec, index))
        if best:
            print("Contact", index, best)
        for level, bvh in selected:
            taken[level].append(bvh)
        result.append(pick)
    return result


def renderleaf(spec, adjust):
    p, d, a, s, l, w, angle, fall, twist, lean, phase, tone, old, crown = spec
    data, e, k = geometry(spec, adjust, lod)
    n = len(data) - 1
    m = M[L]
    b = len(m.p)
    color = choose(
        [
            ["285444", "457f55", "699455", "b7bc5c"],
            ["114a37", "156a36", "44943a", "86b747", "bbd761"],
            ["29644f", "458e6c", "6fb887", "abce86"],
        ][sp],
        tone,
    )
    if crown:
        color = mix(color, col("5c9559"), 0.35)
    if old:
        color = mix(color, col("a58845"), 0.28 if sp != 2 else 0.14)
    if sp == 1:
        color = mix(color, col("b3c24e"), max(0, tone - 0.54) * 0.67)
    cell = 0 if sp != 2 else (1 if stage == 0 or l < 0.26 else 2)
    for j, (row, side, h, up) in enumerate(data):
        t = j / n
        for i, q in enumerate(row):
            x = (i if i <= k else 2 * k - i) / k
            edge = abs(x * 2 - 1)
            c = mix(col(["ccb887", "adbd64", "b3c583"][sp]), color, 1 - exp(-13 * t))
            c = c * (
                0.81
                + 0.24 * sin(pi * t * 0.93)
                + 0.055 * t
                + 0.046 * sin(9 * t + phase + 6 * x)
            )
            if sp != 2:
                if edge < 0.05:
                    c = mix(c, col("b1c684"), 0.32)
                if edge == 1:
                    c = mix(c, col("ddb877" if sp == 0 else "99be48"), 0.29)
                if sp == 0:
                    c = mix(c, col("a35a4e"), 0.28 * (edge**3) * t)
                if old:
                    c = mix(
                        c,
                        dry(0.41),
                        min(1, max(0, (t - 0.886 + 0.037 * sin(8 * x + phase)) * 9)),
                    )
                    if sp == 1:
                        c = mix(c, col("a58a31"), 0.39 * edge**4)
                if sp == 1:
                    c *= (
                        0.973
                        + 0.038 * cos(21 * x + phase)
                        + 0.012 * sin(26 * t + phase)
                    )
            else:
                c *= 0.98 + 0.14 * edge
                c = mix(c, col("a9cad0"), 0.084 + 0.064 * sin(phase + 3 * t))
                if old:
                    c = mix(
                        c,
                        col("a3533c"),
                        (0.18 * edge**3 + 0.73 * t**6) * (0.83 + 0.17 * sin(phase)),
                    )
                else:
                    c = mix(c, col("cc9063"), 0.34 * t**8)
                if i > k:
                    c *= 0.93
                if edge == 1:
                    c = mix(c, col("dbe5a6"), 0.64)
            m.point(
                q,
                c,
                ((cell % 2 + 0.05 + x * 0.9) * 0.5, (cell // 2 + 0.05 + t * 0.9) * 0.5),
            )
    width = len(data[0][0])
    m.join(b, n + 1, width, sp == 2)
    if sp == 2:
        for start, rev in [(b, True), (b + n * width, False)]:
            for j in range(1, width - 1):
                u = start + j
                m.f.append((start, u + 1, u) if rev else (start, u, u + 1))
    if sp == 1:
        if not lod:
            for j in [k // 2, k // 4, 3 * k // 4]:
                tube(
                    VN,
                    [r[j] + u * 0.00009 for r, _, _, u in data],
                    [w * 0.012 * (1 - 0.97 * t**3) for t in steps(n)],
                    mix(color, col("deec83"), 0.38 if j == k // 2 else 0.12),
                    4,
                )
    elif not crown and lod != 2:
        # Interpolate the actual outer edge of this LOD, including its twist.
        for sign in [-1, 1]:
            count = int(l / (0.013 if sp == 2 else 0.014))
            for i in range(1, count, 1 if not lod else 2):
                t = (i + 0.17 * sin(i * 3.7 + phase)) / count
                if sp == 2:
                    t = (
                        t**0.90
                        + 0.099 * sin(t * 4.12 + phase) * t * (1 - t)
                        + 0.084 * sign / count
                    )
                if t < 0.065 or t > 0.973:
                    continue
                u = int(t * n)
                r, side, h, up = data[u]
                ix = 0 if sign < 0 else k
                anchor = mix(r[ix], data[u + 1][0][ix], t * n - u)
                v = side * sign
                length = (
                    (0.0039 * (1 + 0.21 * cos(i * 2 + phase)) if sp == 2 else 0.0025)
                    * (0.78 + 0.25 * sin(i * 4.4) + 0.21 * sin(3 * t))
                    * min(1, w / 0.021)
                )
                cc = (
                    choose(
                        ["c48852", "d4bd7f", "eef2c7"],
                        0.72 + 0.25 * sin(i + phase) - 0.39 * old,
                    )
                    if sp == 2
                    else col("ac7554")
                )
                tube(
                    VN,
                    [
                        anchor - v * length * 0.17,
                        anchor + (v * 0.53 + h * 0.22) * length,
                        anchor + (v + h * 0.77 + up * 0.16) * length,
                    ],
                    [length * 0.42, length * 0.26, length * 0.029],
                    [mix(color, cc, 0.6), cc, cc * 0.87],
                    N(5, 3, 3),
                )
    return data


def rosette(p, d, r, height, count, size, seed, crown=False):
    g = random.Random(seed).uniform
    phi = g(0, tau)
    tube(
        T,
        [p, p + d * height * 0.36, p + d * height * 0.86, p + d * height],
        [r * 0.85, r, r * 0.86, r * 0.64],
        [col(c) for c in ("80643b", "98a15b", "a2bc54", "97b84c")],
        N(18, 10, 7),
    )
    if not crown:
        for j in range(6):
            q = orient(d, 2.4 * j + phi)
            h = p + q * r * 0.69 + d * height * j * 0.018
            shard(
                T,
                h,
                unit(d + q * 0.45),
                q,
                r * (1.43 + 0.34 * sin(j)),
                r * 0.75,
                (
                    ["947549", "ac9958", "7a943f"]
                    if sp != 2
                    else ["9a7350", "92ad67", "75a966"]
                ),
                0.17,
            )
    if sp == 1:
        # Rolled emerging spear, with an opening seam and a tapered edge.
        leaf = []
        for t in steps(N(28, 15, 7)):
            row = []
            h = orient(d, phi + 2 * t)
            for x in steps(N(18, 9, 5)):
                u = orient(d, phi + (5.97 - 2.52 * t) * x + 1.95 * t)
                q = (
                    p
                    + d * (height * 0.86 + size * 0.39 * t)
                    + h * 0.029 * t * t
                    + u * r * (0.36 + 0.18 * x) * (1 - 0.96 * t**3)
                )
                row.append(
                    (
                        q,
                        choose(["588938", "a7cd56", "c3db64", "96c642"], t)
                        * (0.8 + 0.23 * x),
                    )
                )
            leaf.append(row)
        strip(VN, leaf, 0)
    for i in range(count):
        f = i / (count - 1)
        a = phi + i * ([2.39996, 2 * pi / 3 + 0.123, 2.39996][sp]) + g(-0.06, 0.06)
        if sp == 0:
            l = size * (0.86 + 0.17 * sin(pi * f) - 0.53 * f**4) * g(0.91, 1.09)
            w = size * (0.038 if not crown else 0.067) * g(0.8, 1.1) * (1 - 0.39 * f**5)
            angle = 1.08 - 0.89 * f
            fall = 1.22 - 1.04 * f
            if crown:
                angle = 0.94 - 0.88 * f
                fall = 0.84 - 0.75 * f
            twist = g(-0.39, 0.39)
        elif sp == 1:
            l = size * (0.85 + 0.21 * sin(pi * f) - 0.42 * f**5) * g(0.93, 1.09)
            w = size * 0.043 * g(0.79, 1.08)
            angle = 0.72 - 0.65 * f
            fall = (2.25 - 1.89 * f**2) * (0.86 if size < 0.45 else 1)
            twist = g(-1.07, 1.07)
            fall *= 1 + 0.124 * cos(a * 2.1)
            if f > 0.90:
                w *= 0.70
            if i == count - 1:
                angle = 0.032
                fall = 0.19
                twist = 0.57
                w *= 0.65
        else:
            l = size * (0.85 + 0.18 * sin(f * pi) - 0.51 * f**5) * g(0.94, 1.07)
            w = size * 0.079 * (1 - 0.51 * f**3) * g(0.91, 1.09)
            angle = 1.13 - 1.06 * f
            fall = 0.75 - 0.74 * f
            twist = g(-0.53, 0.49)
            angle += 0.101 * sin(a * 4)
            l *= 1 + 0.067 * sin(a * 3.4)
        if crown and stage == 1:
            w *= 1.4
        if sp == 0 and not crown:
            l *= 0.975 + 0.039 * cos(3 * a)
            twist += 0.21 * sin(a * 2.17)
            if stage and f > 0.60:
                l *= 1 - 0.225 * (f - 0.60) / 0.40
                angle += 0.037
            w *= 1.11 - 0.12 * f
            if not stage:
                angle *= 0.91
        pos = p + d * height * (0.115 + 0.85 * f)
        items.append(
            (
                pos,
                d,
                a,
                r * (1 - 0.32 * f**3),
                l,
                w,
                angle + g(-0.061, 0.055),
                fall * g(0.84, 1.11),
                twist,
                g(-0.17, 0.17),
                g(0, 6),
                0.26 + 0.38 * f + g(-0.13, 0.14),
                i < 2 and stage != 0,
                crown,
            )
        )


def foliage():
    for i, (spec, adjust) in enumerate(zip(items, fits)):
        e = orient(spec[1], spec[2] + adjust[0])
        sight = Y * 0.66 + Y.cross(e)
        special = i == mainStudy
        before = {tag: len(M[tag].f) * 3 for tag in [L, VN]}
        with study("leafStudy", sight) if special else blank():
            data = renderleaf(spec, adjust)
        if special and sp == 2 and not lod:
            meta["grainStudy"] = dict(
                meta["leafStudy"], point=[*data[len(data) // 2][0][0], 0.047], el=1.25
            )
        if sp == 0 and stage == 2 and i == crownStart and not lod:
            crownOffset = before
        if sp == 2 and stage and i == pupStart and not lod:
            pupOffset = before
    meta["leafCount"] = len(items)
    if not lod:
        if sp == 0 and stage == 2:
            focus = meta["fruitStudy"]
            for tag, v in crownOffset.items():
                finish = len(M[tag].f) * 3
                if finish > v:
                    focus["ranges"][tag] = [[v, finish - v]]

        if sp == 2 and stage:
            focus = meta["nodeStudy"]
            for tag, v in pupOffset.items():
                finish = len(M[tag].f) * 3
                if finish > v:
                    focus["ranges"][tag] = [[v, finish - v]]
            focus["point"] = [0.02, 0.069, 0.02, 0.69 if stage == 1 else 0.54]
            focus["el"] = 0.55
            focus["az"] = 0.2


def shard(tag, p, d, e, l, w, c, arch=0.32):
    # Narrow bracts with a boat-shaped base and a fine hooked tip.
    side = unit(d.cross(e))
    rows = []
    k = N(6, 4, 2)
    for t in steps(N(10, 5, 3)):
        a = p + l * (d * t + e * (arch * t * t + 0.132 * sin(pi * t)))
        row = []
        for i in range(k + 1):
            x = i * 2 / k - 1
            b = w * (0.04 + 0.96 * (1 - t**1.55) ** 1.46)
            row.append(
                (
                    a + b * (side * x - e * (x * x * 0.31 + 0.12 * abs(x))),
                    choose(c, t) * (0.95 + 0.05 * cos(x * 8)),
                )
            )
        rows.append(row)
    strip(tag, rows, 3)


def spiral_cell(radius, rise):
    # Voronoi cell on the unrolled cylinder, in metres.
    polygon = [(-0.1, -0.1), (0.1, -0.1), (0.1, 0.1), (-0.1, 0.1)]
    for i in [5, -5, 8, -8, 13, -13, 21, -21, 34, -34]:
        x, y = math.remainder(i * 2.39996323, tau) * radius, i * rise

        def side(p):
            return p[0] * x + p[1] * y - 0.5 * (x * x + y * y)

        old = polygon
        polygon = []
        for p, q in zip(old, old[1:] + old[:1]):
            a, b = side(p), side(q)
            if a <= 0:
                polygon.append(p)
            if (a < 0) != (b < 0):
                polygon.append(tuple(mix(v, w, a / (a - b)) for v, w in zip(p, q)))
    return polygon


def purple(p, d, h, scale):
    for j in range(3):
        v = plane(d, j * tau / 3)
        shard(
            B,
            p,
            d,
            v,
            0.022 * scale,
            0.0042 * scale,
            ["f1e2f6", "ad7fde", "734ab3", "af83fe"],
            0.295,
        )
        if lod < 2:
            for m in [-1, 1]:
                r = p + (v * 0.0015 + d.cross(v) * 0.00077 * m) * scale
                q = r + (d * 0.018 + v * 0.0013) * scale
                tube(B, [r, q], 0.00031 * scale, col("ead4ff"), 4)
                ball(B, q, d, 0.0015 * scale, 0.00054 * scale, col("efba4a"), 6, 4)
    tube(B, [p, p + d * 0.022 * scale], 0.00042 * scale, col("e8d4ff"), 5)


def pineapple():
    ripe = stage == 2
    length = 0.242 if ripe else 0.145
    radius = 0.079 if ripe else 0.059
    scale = radius / 0.073
    axis = unit(Y + rad(0.88) * (0.101 if ripe else 0.053))
    base = Y * 0.182
    foot = base + axis * (0.371 if ripe else 0.355)
    with study("nodeStudy", rad(0.32) + Y * 0.22):
        tube(
            T,
            [base, base + axis * 0.12, foot - axis * 0.062, foot + axis * 0.018],
            [0.023, 0.019, 0.015, 0.023],
            [col("638044"), col("99a858"), col("b3ac56"), col("929447")],
            N(18, 10, 6),
        )
        for j in range(12):
            e = orient(axis, 2.4 * j)
            p = mix(base, foot, 0.29 + j * 0.059) + e * 0.013
            shard(
                T,
                p,
                unit(axis + e * (0.54 + 0.24 * sin(j))),
                e,
                0.17 - j * 0.006,
                0.023,
                ["708245", "668847", "9aaf53"],
                0.32,
            )
        global collarStart
        collarStart = len(M[T].f) * 3
        tube(
            T,
            [foot - axis * 0.048, foot - axis * 0.031, foot + axis * 0.012],
            [0.014, 0.021, 0.035],
            [col("899747"), col("999d37"), col("bfa342")],
            N(21, 11, 7),
        )
        for j in range(14):
            e = orient(axis, j * 2.4)
            p = foot - axis * (0.042 - j * 0.0025) + e * 0.012
            shard(
                T,
                p,
                unit(axis * (0.23 + 0.21 * sin(j * 4)) + e),
                e,
                U(0.046, 0.078) if ripe else U(0.083, 0.115),
                U(0.015, 0.024),
                (
                    ["c9ad58", "94a33a", "67853d", "7d8143"]
                    if ripe
                    else ["a55344", "dd455c", "e86e76", "ce6551"]
                ),
                0.2,
            )
    count = 122 if ripe else 92
    rise = length / count
    stretch = 1.63
    poly = [(x, y / stretch) for x, y in spiral_cell(radius, rise * stretch)]
    if lod == 0:
        poly = [
            (mix(x, poly[(i + 1) % 6][0], u), mix(y, poly[(i + 1) % 6][1], u))
            for i, (x, y) in enumerate(poly)
            for u in [0.11, 0.49, 0.89]
        ]

    def profile(t):
        return (
            radius
            * (0.34 + 0.676 * (1 - (min(1, abs(t * 2 - 1))) ** 3.55) ** 0.5)
            * (1.056 - 0.125 * t)
        )

    def here(a, t, z=0):
        v = t
        if t < 0.072:
            v = 0.072 * exp((t - 0.072) / 0.072)
        if t > 0.928:
            v = 1 - 0.072 * exp((0.928 - t) / 0.072)
        # Smoothly distort the entire surface so neighboring eyes share the same seams.
        a1 = a + 0.019 * sin(6 * a + 17 * v) + 0.014 * cos(4 * a - 29 * v)
        v += 0.011 * sin(5 * a + 19 * v) * sin(pi * v) + 0.007 * cos(8 * a - 12 * v)
        return (
            foot
            + axis * (v * length)
            + orient(axis, a1) * (profile(v) * (1 + 0.009 * cos(6 * a + 12 * v)) + z)
        )

    def color(t):
        return choose(
            (
                ["ce651b", "ed8820", "fcae21", "ffca3c", "ebc13b", "b6ab38", "82913e"]
                if ripe
                else ["a34846", "b44154", "e9697b", "ec8389", "be546b"]
            ),
            t,
        )

    with study("fruitStudy", rad(1.16) + Y * 0.16) if ripe else blank():
        levels = steps(N(44, 24, 15))
        tube(
            F if ripe else B,
            [foot + axis * (length * t) for t in levels],
            [profile(t) * 0.991 for t in levels],
            [color(t) * 0.66 for t in levels],
            N(44, 26, 17),
        )
        for j in range(count):
            t = (j + 0.5) / count
            a = j * 2.39996323
            e = orient(axis, a)
            c = color(max(0, t + U(-0.13, 0.04))) * U(0.88, 1.12)
            growth = t + 0.056 * sin(j * 5.1) + 0.032 * cos(j * 2.37)
            openFlower = not ripe and (0.275 < growth < 0.646 or j == 42) and j != 62
            if ripe:
                c = mix(
                    c,
                    choose(["bf651b", "f6c24d", "9ea02b"], t),
                    0.12 + 0.1 * cos(4 * a + t * 8),
                )
            relief = 0.94 + 0.21 * sin(4 * a + j * 0.06) + 0.073 * cos(j * 11)
            tag = F if ripe else B
            with (
                study("grainStudy", e + axis * 0.24)
                if ripe and j == 46
                else (
                    study("floretStudy", e + axis * 0.78 + axis.cross(e) * 0.6)
                    if openFlower and j == 42
                    else blank()
                )
            ):
                m = M[tag]
                b = len(m.p)
                rings = [
                    (1.016, -0.0033, 0.54),
                    (0.922, 0.001, 0.81),
                    (0.767, 0.0043, 1.02),
                    (0.584, 0.0066, 1.1),
                    (0.34, 0.0068, 0.81),
                    (0.161, 0.0058, 0.64),
                ]
                if lod == 1:
                    rings = rings[::2]
                if lod == 2:
                    rings = rings[::2][:2]
                for ri, (u, dz, f) in enumerate(rings):
                    for i, (x, y) in enumerate(poly):
                        v = t + u * y / length
                        shade = c * f * (0.96 + 0.057 * cos(i * 2 + j))
                        if ripe and ri == 1:
                            shade = mix(
                                shade,
                                choose(["9e5c26", "b39029", "818334"], t),
                                0.26 + 0.14 * cos(j),
                            )
                        bump = 1 + 0.143 * sin(j * 9 + i * 5.24 + ri) * sin(u * pi)
                        m.point(
                            here(
                                a + bump * u * x / radius,
                                v,
                                (
                                    dz * (relief if dz > 0 else 1)
                                    + 0.00081 * cos(i * 3.72 + 2 * j) * sin(pi * u)
                                )
                                * scale,
                            ),
                            shade,
                        )
                k = len(poly)
                m.join(b, len(rings), k, True)
                index = len(m.p)
                m.point(here(a, t, 0.0056 * scale * relief), c * 0.53)
                for i in range(k):
                    u = b + (len(rings) - 1) * k
                    m.f.append((u + i, u + (i + 1) % k, index))
                tip = here(a, t, 0.0052 * scale * relief)
                if lod < 2:
                    shard(
                        tag,
                        here(a, t - 0.039, 0.0025 * scale),
                        unit(
                            e * (0.29 + 0.12 * sin(j))
                            + axis
                            + axis.cross(e) * 0.13 * sin(j)
                        ),
                        e,
                        (
                            (0.0115 + 0.0025 * sin(j * 2)) * scale
                            if ripe
                            else 0.021 * scale
                        ),
                        0.0075 * scale,
                        (
                            ["ae7221", "c49843", "696234"]
                            if ripe
                            else ["c83f4f", "f38592", "f8c6ac"]
                        ),
                        0.54,
                    )
                    if not lod:
                        for side in [-1, 1]:
                            h = axis.cross(e) * side
                            shard(
                                tag,
                                tip,
                                unit(e * (0.48 + 0.13 * sin(j)) + h + axis * 0.27),
                                e,
                                (0.008 + 0.0015 * cos(j)) * scale,
                                0.0041 * scale,
                                (
                                    ["865024", "deb04e", "ae702e"]
                                    if ripe
                                    else ["ae4457", "e88887", "9b3b55"]
                                ),
                                0.08,
                            )
                if openFlower:
                    with (
                        study("floretStudy", e + axis * 0.84 + axis.cross(e) * 0.87)
                        if j == 42
                        else blank()
                    ):
                        purple(
                            tip,
                            unit(e * 0.93 + axis * (0.24 + 0.48 * growth)),
                            e,
                            U(0.89, 1.16) * (1 - 0.42 * max(0, growth - 0.49) / 0.19),
                        )
                    meta["bloomCount"] += 1
                elif not ripe and growth < 0.275 and j != 62:
                    # Faded corollas remain folded against the lower bracts.
                    for k in range(3):
                        v = unit(
                            e * 0.72
                            - axis * (0.15 + 0.16 * sin(j))
                            + axis.cross(e) * 0.22 * (k - 1)
                        )
                        shard(
                            B,
                            tip,
                            v,
                            axis,
                            0.006 + 0.006 * growth / 0.28,
                            0.00176,
                            ["ba7677", "995173", "864762", "a37566"],
                            0.23,
                        )
                elif not ripe:
                    with (
                        study("budStudy", e + Y + e.cross(axis)) if j == 62 else blank()
                    ):
                        h = unit(e * 0.6 + axis)
                        ball(
                            B,
                            tip + h * 0.005,
                            h,
                            0.008,
                            0.0035,
                            choose(["8749b3", "d980ae", "f99e9b"], (t - 0.61) * 2.6),
                            8,
                            6,
                            0.08,
                        )
                    meta["budCount"] += 1
    if ripe:
        meta["fruitCount"] = 1
    meta["eyes"] = count
    top = foot + axis * (length * 0.981)
    global crownStart
    crownStart = len(items)
    for j in range(15):
        e = orient(axis, j * 2.399)
        p = top + axis * (0.00058 * j) + e * radius * 0.261
        shard(
            T,
            p,
            unit(axis * (0.71 + 0.34 * cos(j * 1.46)) + e),
            e,
            (0.025 + 0.008 * sin(j * 5.24)) * (1 if ripe else 0.7),
            0.012,
            ["6d883d", "7c9e43", "639249"],
            0.32,
        )

    rosette(
        top,
        axis,
        radius * 0.345,
        length * 0.174,
        21 if ripe else 14,
        0.151 if ripe else 0.075,
        879,
        True,
    )

    if ripe and not lod:
        meta["fruitStudy"]["ranges"][T] = [[collarStart, 3 * len(M[T].f) - collarStart]]
        meta["fruitStudy"]["point"] = [*(foot + axis * 0.171), 0.507]
        meta["fruitOrigin"] = list(foot)
        meta["fruitAxis"] = list(axis)


def aloe_flower(p, e, f, opened, s):
    # Short stalk above the subtending bract. Floral tubes curve down as the buds age.
    v = Y.cross(e)
    faded = f < 0.143
    aperture = min(1, max(0, (0.698 - f) / 0.177))
    a = 2.96 - 2.61 * f**1.95 + 0.077 * sin(91 * f)
    if faded:
        a = 2.95 - 0.078 * sin(96 * f)
    q = p + (e * 0.011 + Y * 0.003) * s
    tube(B, [p, q], [0.0011, 0.00091], col("ac9a43"), N(7, 5, 3))
    shard(
        B,
        p - Y * 0.002,
        unit(Y + e * 0.66),
        e,
        0.0084,
        0.0026,
        ["a78533", "e4b444", "e5c579"],
    )
    length = 0.031 * s * ((0.68 if faded else 1) if opened else 1.07 - f**5 * 0.75)
    r = 0.00378 * s * (1 - 0.46 * f**6) * (0.75 if faded else 1)

    def location(t):
        b = a - 0.32 * (1 - t)
        return q + length * t * (e * sin(b) - Y * (-cos(b)))

    k = N(24, 12, 6)
    m = M[B]
    start = len(m.p)
    times = steps(N(12, 7, 4))
    for t in times:
        d = unit(location(t + 0.001) - location(t - 0.001))
        u = d.cross(v)
        for j in range(k):
            theta = j * tau / k
            z = cos(theta * 6)
            lobe = 0.5 + 0.5 * z
            off = v * cos(theta) + u * sin(theta)
            radius = r * (0.51 + 0.53 * (1 - exp(-12 * t)) - 0.17 * t**2 + 0.055 * z)
            if opened:
                radius *= 1 + 0.43 * t**8 * lobe * aperture
                if faded:
                    radius *= 1 - 0.44 * t + 0.245 * cos(8 * theta + 11 * t) * t
                elif aperture < 1:
                    radius *= 1 - 0.81 * t**7 * (1 - aperture)
                pt = location(t) + off * radius + d * 0.002 * t**8 * lobe
                c = choose(["d88324", "efa31f", "ffcc35", "ffdf58", "ffe88a"], t)
                if faded:
                    c = choose(["9f8644", "c99f44", "c98a31", "985435"], t)
                elif aperture < 1:
                    c = mix(c, col("ef942e"), 0.47 * (1 - aperture))
            else:
                pt = location(t) + off * radius * (1 - 0.94 * t**8)
                c = choose(["cab536", "e99b28", "f5a347", "df8451", "b9b748"], t)
            m.point(pt, c * (0.94 + 0.06 * z))
    m.join(start, len(times), k, True)
    d = unit(location(1) - location(0.95))
    ball(B, q, d, r * 0.51, r * 0.62, col("c7a243"), N(8, 5, 4), N(5, 4, 3))
    if opened and lod != 2 and not faded and aperture > 0.46:
        tube(
            B,
            [location(0.82), location(0.947)],
            [r * 0.80, r * 0.79],
            col("b4781b"),
            N(12, 7, 4),
        )
        for i in range(6):
            off = plane(d, tau * i / 6)
            h = location(1) + d * (0.003 + 0.0012 * cos(3 * i)) + off * 0.0018
            tube(
                B,
                [location(0.92) + off * 0.0011, h],
                0.00019,
                col("ffe8a4"),
                N(4, 3, 3),
            )
            ball(B, h, unit(d + 0.63 * off), 0.00092, 0.00041, col("c26a27"), 6, 4)
        tube(B, [location(0.94), location(1) + d * 0.006], 0.00026, col("e3d075"), 5)


def aloe_spike():
    h = rad(1.97)

    def at(t):
        return Y * (0.125 + 0.848 * t) + h * (0.125 * t + 0.041 * sin(t * 4.24))

    t = steps(N(44, 23, 13))
    tube(
        T,
        [at(u) for u in t],
        [0.0097 - 0.0045 * u - 0.004 * u**13 for u in t],
        [choose(["799454", "9dae58", "97a94d", "bdaf4c"], u) for u in t],
        N(17, 9, 6),
    )
    for i in range(7):
        e = rad(i * 2.4)
        shard(
            T,
            at(0.08 + i * 0.087) + e * 0.006,
            unit(Y + e * 0.19),
            e,
            0.049 - i * 0.005,
            0.008 - i * 0.00065,
            ["839345", "acaa4e", "c9a474"],
        )
    for i in range(83):
        f = min(1, max(0, i / 82 + 0.035 * sin(i * 2.11)))
        e = rad(i * 2.39996 + 0.56)
        p = at(0.704 + 0.296 * (i + 0.14 * sin(i)) / 82)
        with (
            study("floretStudy", e * 0.71 + e.cross(Y) - Y * 0.17)
            if i == 30
            else study("budStudy", e + e.cross(Y) * 1.3) if i == 68 else blank()
        ):
            aloe_flower(p, e, f, f < 0.68, U(0.89, 1.09))
        if f < 0.143:
            meta["spentCount"] = meta.get("spentCount", 0) + 1
        else:
            meta["bloomCount" if f < 0.68 else "budCount"] += 1


def plant():
    global mainStudy, pupStart
    zero = Y * 0
    mainStudy = 4
    with study("rootStudy", rad(0.8) + Y * 0.23):
        roots(
            zero, [0.27, 0.22, 0.16][sp] * (0.72 if not stage else 1), [34, 23, 19][sp]
        )
    seed = 171 + stage * 67 + 31 * sp
    if sp == 0:
        r = [0.029, 0.042, 0.043][stage]
        rosette(
            zero,
            Y,
            r,
            [0.121, 0.207, 0.215][stage],
            [27, 43, 49][stage],
            [0.479, 0.645, 0.673][stage],
            seed,
        )
        if stage:
            pineapple()
        else:
            with study("nodeStudy", rad(0.68) + Y * 0.26):
                tube(
                    T,
                    [Y * 0.012, Y * 0.028, Y * 0.052],
                    [0.029, 0.032, 0.028],
                    col("99a05e"),
                )
                roots(Y * 0.015, 0.081, 6)
    elif sp == 1:
        height = [0.066, 0.127, 0.352][stage]
        r = [0.016, 0.025, 0.031][stage]
        e = rad([0.83, 2.7, 0.46][stage])

        def trunk(t):
            return Y * (t * height) + e * (height * (0.24 * t * t + 0.074 * sin(5 * t)))

        with study("nodeStudy", rad(1.38) + Y * 0.16):
            steps1 = steps([6, 10, 21][stage])
            tube(
                T,
                [trunk(t) for t in steps1],
                [r * (0.96 + 0.08 * t + 0.06 * cos(t * 6)) for t in steps1],
                [choose(["714533", "836440", "a38e59", "8aab57"], t) for t in steps1],
                N(25, 13, 7),
            )
            # Overlapping old sheath scars spiral partway around the cane.
            for i, t in enumerate(steps1[1:-1]):
                t += 0.013 * sin(4.78 * i)
                v = trunk(t)
                d = unit(trunk(t + 0.01) - trunk(t - 0.01))
                orient0 = i * 2.17
                w = r * (0.97 + 0.08 * t + 0.06 * cos(t * 6))
                rows = []
                for u in steps(N(6, 4, 2)):
                    row = []
                    for f in steps(N(24, 12, 6)):
                        a = orient0 + (f - 0.5) * (3.44 + 0.81 * cos(i * 3))
                        h = orient(d, a)
                        fade = sin(pi * f) ** 0.55
                        z = (
                            0.25 * (u - 0.65)
                            + 0.23 * (1 - fade)
                            + 0.038 * sin(6 * a + i)
                            + 0.12 * f
                        ) * w
                        q = (
                            v
                            + d * z
                            + h
                            * w
                            * (
                                0.86
                                + fade
                                * (0.15 + 0.135 * sin(pi * u) + 0.035 * sin(i + 3 * a))
                            )
                        )
                        row.append(
                            (
                                q,
                                choose(["6c4329", "a37542", "c5ab79", "7c6545"], u)
                                * (0.85 + 0.18 * t + 0.06 * sin(a * 11)),
                            )
                        )
                    rows.append(row)
                strip(T, rows, 0)
                if i % 3 != 1:
                    h = orient(d, orient0)
                    shard(
                        T,
                        v + h * r * 0.86,
                        unit(d + h * 0.36),
                        h,
                        r * (0.92 + 0.47 * cos(i * 7)),
                        r * 0.51,
                        ["83582e", "ac8250", "c29e60"],
                        0.3,
                    )
                    if not lod:
                        for n in range(5):
                            u = orient(d, orient0 + n * 0.135)
                            start1 = v + u * w * 0.94
                            cord(
                                T,
                                start1,
                                start1
                                + (u * 0.62 + d * (0.37 + 0.56 * sin(i + n))) * r,
                                u * 0.002,
                                0.00084,
                                0.00015,
                                col("b88b50"),
                                6,
                                4,
                            )
            if stage:
                for i in range(4 + stage * 2):
                    h = rad(i * 2.39 + 0.5)
                    p = trunk((0.19 + 0.061 * i) if stage == 1 else (0.07 + i * 0.037))
                    q = h * (0.066 + i * 0.006)
                    cord(T, p, q, -Y * 0.012 + h * 0.011, 0.0068, 0.0035, col("956744"))
                    cord(
                        R,
                        q,
                        q + h * 0.036 - Y * 0.042,
                        h * 0.007,
                        0.0037,
                        0.0003,
                        col("a97848"),
                    )
        rosette(
            trunk(0.987),
            unit(Y + e * 0.18),
            r * 1.14,
            [0.151, 0.204, 0.256][stage],
            [16, 24, 28][stage],
            [0.46, 0.622, 0.742][stage],
            seed,
        )
        for i in range([0, 2, 4][stage]):
            h = rad([0.05, 2.67, 4.28, 1.4][i] + 0.27 * stage)
            q = h * [0.117, 0.129, 0.121, 0.152][i] + Y * (0.085 + 0.034 * i)
            p = trunk(0.086 + i * 0.047)
            # Incoming and outgoing tangents meet at the axil with a continuous arc.
            goal = unit(Y + h * (0.44 + 0.04 * i))
            c1 = p + h * 0.062 + Y * 0.014
            c2 = q - goal * 0.049
            ts = steps(N(16, 9, 5))

            def curve(t):
                return (
                    p * (1 - t) ** 3
                    + c1 * 3 * t * (1 - t) ** 2
                    + c2 * 3 * t * t * (1 - t)
                    + q * t**3
                )

            tube(
                T,
                [curve(t) for t in ts],
                [0.016 + 0.0025 * cos(t * tau) + 0.001 * t for t in ts],
                [choose(["97774c", "a5a04e", "92a54d", "87a64c"], t) for t in ts],
                N(14, 8, 5),
            )
            for j in range(4):
                u = j * 0.19 + 0.195
                tangent = unit(curve(u + 0.02) - curve(u - 0.02))
                b = orient(tangent, j * 2.4 + i)
                shard(
                    T,
                    curve(u) + b * 0.011,
                    unit(tangent + b * 0.31),
                    b,
                    0.035,
                    0.015,
                    ["806133", "b39555", "b5ab65"],
                    0.43,
                )
            rosette(
                q,
                unit(Y + h * (0.44 + 0.04 * i)),
                0.019,
                0.164,
                [12, 11, 10, 8][i],
                [0.432, 0.39, 0.32, 0.289][i],
                seed + i + 9,
            )
    else:
        size = [0.217, 0.412, 0.472][stage]
        rosette(
            zero,
            Y,
            [0.023, 0.043, 0.047][stage],
            [0.084, 0.14, 0.168][stage],
            [10, 17, 20][stage],
            size,
            seed,
        )
        if stage:
            pupStart = len(items)
            with study("nodeStudy", Y * 0.42 + rad(1)):
                for i in range(3 if stage == 1 else 1):
                    e = rad([0.84, 3.24, 5.39][i])
                    q = e * [0.153, 0.136, 0.168][i]
                    cord(R, zero, q, -Y * 0.037, 0.011, 0.007, col("ab8658"))
                    roots(q, 0.093, 9)
                    rosette(
                        q,
                        unit(Y + e * 0.37),
                        0.018,
                        0.088,
                        [9, 7, 7][i],
                        [0.175, 0.125, 0.142][i],
                        seed + i + 49,
                    )
            if stage == 2:
                aloe_spike()
    meta["nodeCount"] = int("nodeStudy" in meta)


def run(s, age):
    global lod, meta, M, stage, sp, U, tex, items, fits
    stage = age
    sp = s
    tex = skin()
    for lod in range(3):
        M = defaultdict(Part)
        items = []
        U = random.Random(7219 + sp * 37 + stage * 5).uniform
        meta = dict(bloomCount=0, fruitCount=0, budCount=0, revision=2, lod=lod)
        plant()
        if lod == 0:
            fits = fit_all(items)
            first = items
        assert items == first
        foliage()
        name = names[sp] + "-" + ["non", "no", "gia"][stage]
        pos = np.concatenate([np.asarray(m.p) for m in M.values() if m.p])
        meta.update(
            height=float(pos[:, 1].max()),
            depth=float(-pos[:, 1].min()),
            span=float(np.ptp(pos, axis=0).max()),
            ground=float(
                np.linalg.norm(
                    pos[pos[:, 1] < 0.08 * pos[:, 1].max()][:, [0, 2]], axis=1
                ).max()
            ),
        )
        print(name, meta["height"], "leaf minimum", min(v[1] for v in M[L].p))
        save(OUT / (name + ("" if not lod else "-lod" + str(lod)) + ".glb"))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for key in sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else names:
        for i in range(3):
            run(names.index(key), i)
