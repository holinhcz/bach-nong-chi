"""Kitchen garden. Blender 4.3, metric, Y up."""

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
names = "sa-chanh gung nghe ot-hiem tia-to la-lot dau-biec".split()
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
        asset={"version": "2.0", "generator": "Nông Bách Chí · Vườn gia vị"},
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

Z = V((0, 0, 1))
CANE = "Trunk"


def request(p, angle, length, width, pitch, down, tint, roll=0, old=False, tip=False):
    # The same leaf proposal is solved once for all simplifications.
    leaves.append(
        (
            p,
            angle,
            length,
            width,
            pitch,
            down,
            tint,
            roll,
            old,
            tip,
            geo(-0.19, 0.19),
            geo(0, tau),
        )
    )


def plan(spec, corr, level):
    p, a, length, w, pitch, down, tint, roll, old, tip, bend, phase = spec
    shift, lift, scale, slender = corr
    length *= scale
    w *= slender
    n = (
        [40, 19, 10]
        if sp == 0
        else [56, 28, 14] if sp == 4 else [30, 14, 8] if sp in (2, 5) else [20, 10, 6]
    )[level]
    k = ([6, 4, 2] if sp == 0 else [16, 8, 6] if sp in [2, 4, 5] else [10, 6, 4])[level]
    rows = []
    pos = p.copy()
    prev = None
    for i, t in enumerate(steps(n)):
        theta = a + shift + bend * t + 0.035 * sin(t * 6 + phase)
        b = (
            pitch
            + lift
            - down * (t * 0.37 + 0.63 * t ** (1.92 if sp == 0 else 1.42))
            + 0.07 * sin(phase + 5 * t)
        )
        e = rad(theta)
        d = e * cos(b) + Y * sin(b)
        if prev != None:
            pos = pos + unit(d + prev) * (length / n)
        prev = d
        side = Y.cross(e)
        up = d.cross(side)
        rot = roll * (0.27 + 0.73 * t) + 0.11 * t * sin(8 * t + phase)
        across = side * cos(rot) + up * sin(rot)
        norm = d.cross(across)
        row = []
        if sp == 0:
            width = (0.58 + 0.44 * (1 - exp(-16 * t))) * (1 - 0.998 * t**3.3)
        elif sp in [1, 2]:
            width = (
                0.089 * (1 - t)
                + 0.012
                + 0.948 * sin(pi * t ** (0.96 if sp == 2 else 1.11)) ** 0.77
            )
        elif sp == 3:
            width = 0.012 + sin(pi * t**0.85) ** 0.91 * (1.04 - 0.33 * t)
        elif sp == 4:
            width = 0.016 + 1.01 * sin(pi * t**0.70) ** 0.76
        elif sp == 5:
            width = 0.013 + 1.02 * sin(pi * t**0.684) ** 0.65
        else:
            width = 0.021 + sin(pi * t**1.03) ** 0.74
        for j in range(k + 1):
            x = 2 * j / k - 1
            edge = abs(x)
            y = (0.11 + 0.08 * cos(phase + t * 5)) * edge**1.5 + 0.041 * edge * sin(
                t * 10 + phase + 2 * x
            )
            if sp == 0:
                y += 0.44 * edge * (1 - t) + 0.38 * x * x * exp(-16 * t)
            if sp == 2:
                y += 0.053 * sin(32 * t - 2 * edge) * edge - 0.09 * t * x * x
            width2 = width
            if sp == 4:
                teeth = ((i + (j == 0)) % 2) * (0.089 if level == 0 else 0.095)
                width2 *= 1 - teeth * edge**4
                y += (
                    0.069 * sin(46 * t - 7 * edge) * sin(edge * pi)
                    + 0.055 * cos(t * 26 + phase) * x * x
                )
            if sp == 5:
                y -= 0.178 * edge**2 + 0.026 * cos(17 * t + 3 * x)
            if sp == 6:
                y += 0.09 * edge
            if tip:
                y += 0.72 * (1 - t) * x * x
            offset = 0
            if sp in (4, 5):
                offset = (
                    -(0.57 if sp == 5 else 0.17)
                    * length
                    * (sin(pi * t) ** 0.58)
                    * (1 - t) ** 4
                    * edge**1.3
                )
            row.append(
                pos + across * w * x * width2 + norm * w * y * width2 + d * offset
            )
        rows.append((row, norm))
    return rows


@lru_cache(None)
def tris(n, k):
    return [
        (s, s + 1, s + k) if z == 0 else (s + 1, s + 1 + k, s + k)
        for j in range(n - 1)
        for i in range(k - 1)
        for s in [j * k + i]
        for z in (0, 1)
    ]


def solve():
    # Bound each candidate by the soil plane and earlier blades at all three resolutions.

    guard = [
        BVHTree.FromPolygons(M[tag].p, M[tag].f, all_triangles=True)
        for tag in [F, B, CANE]
        if tag in M and M[tag].f
    ]
    choices = []
    for length, width in [(1, 1), (0.93, 0.89), (0.8, 0.83), (0.64, 0.74)]:
        for yaw, pitch in [
            (0, 0),
            (0, 1),
            (0, -1),
            (1, 0),
            (-1, 0),
            (1, 1),
            (-1, 1),
            (-1, -1),
            (1, -1),
            (0, 2),
            (0, -2),
            (2, 1),
            (-2, 1),
            (2, -1),
            (-2, -1),
            (3, 0),
            (-3, 0),
            (0, 4),
            (3, 3),
            (-3, 3),
            (3, -3),
            (-3, -3),
            (5, 2),
            (-5, 2),
            (6, -3),
            (-6, -3),
            (9, 3),
            (-9, 3),
            (0, 6),
            (11, -2),
            (-11, -2),
        ]:
            choices.append((yaw * 0.137, pitch * 0.129, length, width))
    for j in range(87):
        choices.append(
            (
                j * 2.39996,
                0.11 * sin(3 * j) - 0.65 + 0.13 * (j % 10),
                (0.91, 0.79, 0.675, 0.57)[j % 4],
                0.71,
            )
        )
    cache = {}

    def evaluate(i, n):
        if (i, n) in cache:
            return cache[i, n]
        item = leaves[i]
        opt = choices[n]
        if not -0.98 < item[4] + opt[1] < 1.565:
            return None
        trees = []
        for lev in [2, 1, 0]:
            rows = plan(item, opt, lev)
            pts = [v for row, norm in rows for v in row]
            if min(v.y for v in pts) < 0.00018:
                cache[i, n] = None
                return None
            trees.append(
                BVHTree.FromPolygons(
                    pts, tris(len(rows), len(rows[0][0])), all_triangles=True
                )
            )
        cache[i, n] = trees
        return trees

    chosen = {}
    candidates = {}
    penalty = defaultdict(int)
    queue = list(range(len(leaves)))[::-1]
    for loops in range(len(queue) * 6):
        if not queue:
            break
        i = queue.pop()
        best = 1e9
        for n in range(len(choices)):
            new = evaluate(i, n)
            if not new:
                continue
            organ = any(new[0].overlap(body) or new[-1].overlap(body) for body in guard)
            conflicts = []
            for j, prev in chosen.items():
                if any(t.overlap(o) for t, o in zip(new, prev)):
                    conflicts.append(j)
                    if len(conflicts) > best:
                        break
            cost = (100 if organ else 0) + sum(1 + penalty[j] for j in conflicts)
            if cost < best:
                best = cost
                entry = (n, conflicts)
                if not cost:
                    break
        assert best < 1e9, (i, "below grade")
        n, bad = entry
        penalty[i] += 2
        for j in bad:
            del chosen[j]
            queue.append(j)
        candidates[i] = n
        chosen[i] = evaluate(i, n)
    if queue:
        raise ValueError(("unresolved blade", queue))
    print("Placement", len(leaves), len(cache), loops, flush=True)
    return [choices[candidates[i]] for i in range(len(leaves))]


def drawleaf(spec, fit):
    rows = plan(spec, fit, lod)
    p, a, length, width, pitch, down, tint, roll, old, tip, bend, phase = spec
    n = len(rows) - 1
    k = len(rows[0][0]) - 1
    palette = [
        ["345328", "477625", "759935", "a1b744"],
        ["205230", "3d8638", "79aa3c", "b1c454"],
        ["12472d", "28793a", "5b9c3d", "9fba43"],
        ["10402c", "257138", "568e30", "a6c759"],
        ["423746", "535032", "5f7934", "8b993e"],
        ["13432a", "24703c", "518f35", "91b947"],
        ["164d32", "387d3f", "609c3d", "abc66c"],
    ][sp]
    tone = choose(palette, tint)
    if old:
        tone = mix(tone, dry(0.33), 0.41)
    if tip:
        tone = mix(tone, col("b3d65b"), 0.38)
    grid = []
    for i, (row, normal) in enumerate(rows):
        t = i / n
        line = []
        for j, q in enumerate(row):
            x = 2 * j / k - 1
            c = tone * (
                0.86
                + 0.21 * sin(pi * t)
                + 0.058 * cos(5 * x + phase)
                + 0.03 * sin(11 * t + phase)
            )
            if sp == 4:
                c = mix(
                    c, col("863259"), 0.145 + 0.215 * abs(x) ** 3 + 0.18 * sin(phase)
                )
            if old:
                c = mix(
                    c,
                    dry(0.5),
                    min(1, max(0, (t - 0.73 + 0.045 * sin(x * 5 + phase)) * 4)),
                )
            if j == k // 2:
                c = mix(c, col("acbd75" if sp != 4 else "ad7783"), 0.32)
            if sp == 0:
                c = mix(c, col("ccd88e"), 0.45 * exp(-11 * t))
            line.append((q, c))
        grid.append(line)
    strip(L, grid, 0 if sp == 0 else 1 if sp == 5 else 2)
    if sp == 4:
        # Separate purple underside, only fractions of a millimetre below the green surface.
        strip(
            VN,
            [
                [
                    (
                        v - normal * (0.00013 + 0.00024 * sin(pi * j / k)),
                        mix(c, col("742859"), 0.76),
                    )
                    for j, (v, c) in enumerate(line[::-1])
                ]
                for line, (_, normal) in zip(grid, rows)
            ],
            2,
        )
    if lod == 2:
        return
    rib = min(0.00165, width * (0.032 if sp != 0 else 0.047))
    cc = mix(tone, col("bbd583" if sp != 4 else "bf849d"), 0.57)
    tube(
        VN,
        [r[k // 2] + u * rib * 0.16 for r, u in rows],
        [rib * (1 - 0.97 * t) for t in steps(n)],
        cc,
        N(6, 4, 3),
    )
    if lod or sp == 0:
        return

    def point(t, x):
        z = min(n - 0.0001, max(0, n * t))
        i = int(z)
        v = max(0, min(k - 0.001, (x + 1) * 0.5 * k))
        j = int(v)

        def get(b):
            return mix(rows[b][0][j], rows[b][0][j + 1], v - j)

        return mix(get(i), get(i + 1), z - i)

    for sign in [-1, 1]:
        count = [0, 10, 21, 6, 7, 4, 6][sp]
        for i in range(count):
            b = (0.027 + i * 0.037) if sp == 5 else (0.047 + i * 0.83 / count)
            run = (0.165 + i * 0.178 if sp == 5 else 0.118 if sp < 3 else 0.187) * (
                1 - b * 0.6
            )
            levels = steps(12 if sp == 5 else 7)
            pts = [
                point(
                    b + run * t**1.18,
                    sign * t * (0.91 if sp != 5 else 0.946 - i * 0.026),
                )
                for t in levels
            ]
            tube(
                VN,
                pts,
                [rib * (0.61 if sp == 5 else 0.362) * (1 - 0.9 * t) for t in levels],
                mix(tone, cc, 0.77),
                4,
            )


def blades():
    for i, (leaf, fit) in enumerate(zip(leaves, fits)):
        with (
            study("leafStudy", unit(Y + rad(leaf[1] + pi / 2) * 0.68))
            if i == pickLeaf
            else blank()
        ):
            drawleaf(leaf, fit)
    meta["leafCount"] = len(leaves)


def petal(tag, p, d, h, l, w, sweep, colors, shape=0.69, sag=0.0):
    # Cupped petal or scale grown from a narrow attachment.
    v = unit(d.cross(h))
    rows = []
    fine = sp != 4 or l > 0.01
    for t in steps(N(14, 8, 4) if fine else N(6, 4, 3)):
        center = p + l * (
            d * (t - sag * t**4) + h * (sweep * t**1.73 + 0.09 * sin(pi * t))
        )
        wid = w * (0.016 + sin(pi * t**1.46) ** shape)
        rows.append(
            [
                (
                    center
                    + wid * (v * x + h * (0.18 * x * x + 0.046 * cos(8 * x + 6 * t))),
                    choose(colors, t) * (0.948 + 0.052 * cos(6 * x + 4 * t)),
                )
                for x in [2 * f - 1 for f in steps(N(10, 6, 4) if fine else N(5, 3, 2))]
            ]
        )
    strip(tag, rows, 3)


def sleeve(p, d, h, r, l, colors):
    v = unit(d.cross(h))
    u = v.cross(d)
    rows = []
    for t in steps(N(12, 7, 4)):
        row = []
        for f in steps(N(14, 8, 4)):
            a = (f - 0.5) * (5.35 - 4.9 * t**1.4) + 0.17 * t
            pos = (
                p
                + d * l * t
                + (u * cos(a) + v * sin(a))
                * r
                * (0.79 + 0.322 * sin(3.45 * t) + 0.41 * t * t)
            )
            row.append((pos, choose(colors, t) * (0.956 + 0.044 * cos(f * 13))))
        rows.append(row)
    strip(T, rows, 0)


def node(p, d, r, c):
    ball(T, p, d, r * 0.93, r * 1.17, c, N(10, 6, 4), N(6, 4, 3))


def lemongrass():
    global pickLeaf
    n = [4, 12, 19][stage]
    shoots = []
    for i in range(n):
        a = i * 2.4 + geo(-0.24, 0.24)
        f = sqrt(i / n)
        size = geo(0.8, 1.13) * (1 - 0.23 * f) * [0.68, 1, 1.13][stage]
        p = rad(a) * 0.025 * sqrt(i)
        shoots.append((a, f, p, size))
    with study("rootStudy", Z + Y * 0.25):
        for i, (a, f, p, size) in enumerate(shoots):
            if i:
                cord(
                    R,
                    Y * (-0.012),
                    p - Y * 0.004,
                    -Y * 0.018,
                    0.0065,
                    0.01,
                    col("b68f5d"),
                )
            roots(p - Y * 0.003, 0.16 * size, 10)
    for i, (a, f, p, size) in enumerate(shoots):
        d = unit(Y + rad(a) * (0.17 + 0.59 * f * f))
        h = size * geo(0.144, 0.209)
        r = size * 0.0123
        with study("nodeStudy", Z + 0.25 * Y) if i == 2 else blank():
            tube(
                T,
                [p + d * (h * t) for t in [0, 0.08, 0.22, 0.57, 0.84, 1]],
                [r * z for z in [1, 1.28, 1.18, 0.87, 0.65, 0.14]],
                [
                    col(c)
                    for c in [
                        "b28c65",
                        "e7d5ae",
                        "eeddda",
                        "b9cb7b",
                        "729d4b",
                        "bace68",
                    ]
                ],
                N(16, 9, 5),
            )
            for j in range(4):
                sleeve(
                    p + d * h * (0.016 + 0.122 * j),
                    d,
                    rad(a + j * 2.72),
                    r * (1.52 - 0.17 * j),
                    h * (0.45 + 0.05 * j),
                    (
                        ["caab83", "d5a1a1", "dcdbb3", "9dac66"]
                        if j < 2
                        else ["e6daaf", "d1d29e", "84a450"]
                    ),
                )
            if stage == 2 and i % 3 != 1:
                petal(
                    T,
                    p + rad(a) * r,
                    unit(d * 0.64 + rad(a)),
                    Y,
                    size * 0.125,
                    r * 0.68,
                    -0.53,
                    ["b7904a", "dab979", "925435"],
                )
        if i == 1:
            pickLeaf = len(leaves) + 2
        for j in range(5 if i % 3 else 6):
            t = j / (4 if i % 3 else 5)
            z = p + d * h * (0.22 + 0.757 * t)
            angle = a + j * 2.924 + geo(-0.29, 0.29)
            length = size * geo(0.54, 0.83) * (1 - 0.38 * t**4)
            request(
                z,
                angle,
                length,
                0.0088 * size * geo(0.8, 1.17),
                0.9 + 0.51 * t - 0.27 * f,
                1.97 * (1 - t**1.45) + 0.29 + geo(-0.11, 0.12),
                geo(0.26, 0.69) + t * 0.23,
                geo(-0.9, 0.9),
                stage == 2 and f > 0.61 and j == 0,
                t > 0.94,
            )
    meta["nodeCount"] = n


def finger(p, d, length, w, seed):
    # A chain of swollen internodes with recessed rings and scale scars.
    g = random.Random(seed).uniform
    turmeric = sp == 2
    side = unit(d.cross(Y)) if abs(d.y) < 0.95 else X
    bend = side * g(-0.115, 0.124) * length + Y * g(-0.005, 0.005)

    def at(t):
        return bow(p, p + d * length, bend, t)

    rings = 5 if turmeric else 3
    ts = steps(N(42, 23, 11))
    base = choose(
        ["a45122", "d98530", "de913f"] if turmeric else ["9d602e", "c58d52", "e2b572"],
        g(0.15, 0.85),
    )

    def width(t):
        pulse = abs(sin(t * pi * rings + 0.21)) ** 0.52
        return (
            w * (0.74 + 0.25 * pulse + 0.054 * cos(t * 11)) * (1 - 0.98 * t**8) ** 0.49
        )

    tube(
        R,
        [at(t) for t in ts],
        [width(t) for t in ts],
        [
            base * (0.91 + 0.10 * sin(t * 11) + 0.11 * abs(sin(t * pi * rings)))
            for t in ts
        ],
        N(18, 10, 6),
    )
    for j in range(1, rings):
        t = (j - 0.08) / rings
        center = at(t)
        h = unit(at(t + 0.02) - at(t - 0.02))
        if lod < 2:
            tube(
                R,
                [center - h * 0.0015, center, center + h * 0.0013],
                [width(t) * 0.98, width(t) * 1.13, width(t) * 0.974],
                [base * 0.61, base * 1.13, base * 0.82],
                N(16, 9, 5),
            )
        if j % 2 == 0:
            v = unit(Y * 0.82 + side * (0.45 if j % 4 else -0.45))
            ball(
                R,
                center + v * width(t) * 0.87,
                v,
                w * 0.276,
                w * 0.196,
                col("dda355" if turmeric else "cb8261"),
                N(10, 6, 4),
                N(6, 4, 3),
            )
    roots(at(0.47) - Y * w * 0.47, 0.091, 4)
    return at(0.72)


def spice_spike(p, d, scale):
    turmeric = sp == 2
    length = (0.163 if turmeric else 0.088) * scale
    width = (0.019 if turmeric else 0.014) * scale
    count = 37 if turmeric else 35
    with study("grainStudy", Z + X * 0.34 + Y * 0.16):
        tube(
            B,
            [p, p + d * length * 0.6, p + d * length],
            [width * 0.61, width * 0.83, width * 0.15],
            col("99ad4b"),
        )
        for i in range(count):
            t = i / count
            v = rad(i * 2.4 + 0.31)
            v = unit(v - d * d.dot(v))
            a = p + d * (length * t) + v * (width * (0.43 - 0.29 * t**3))
            size = scale * (0.8 + 0.25 * sin(t * pi) - 0.29 * t**5)
            if turmeric:
                colors = (
                    ["a8bb69", "e2edba", "fff0e8", "ee9abc"]
                    if t > 0.61
                    else ["6b973d", "94c05a", "d0dd88", "d3d576"]
                )
            else:
                colors = ["497537", "789941", "adbb59", "c89448"]
            petal(
                B,
                a,
                d,
                v,
                (0.066 if turmeric else 0.028) * size,
                (0.022 if turmeric else 0.014) * size,
                0.57 + 0.38 * sin(t * pi),
                colors,
                0.46,
                0.18,
            )
            if i in ([4, 9, 14, 17, 22] if turmeric else [6, 11, 14]):
                q = a + d * 0.014 * size
                with study("floretStudy", v + Y * 0.23):
                    u = unit(v + d * 0.65)
                    lip = q + u * (0.033 if turmeric else 0.019) * size
                    tube(B, [q, lip], [0.0027, 0.0033], col("ffe19c"))
                    for j in range(3):
                        h = plane(u, j * 2.0944)
                        petal(
                            B,
                            lip,
                            u,
                            h,
                            0.015 * size,
                            0.0046 * size,
                            0.54,
                            ["ebbc42", "ffe499", "fff8ba"],
                        )
                    petal(
                        B,
                        lip,
                        u,
                        -d,
                        0.018 * size,
                        0.009 * size,
                        0.64,
                        (
                            ["fdda4c", "f7ab24", "ffe16c"]
                            if turmeric
                            else ["e7bc64", "a72b49", "711a36", "b33c4d"]
                        ),
                        0.55,
                        0.12,
                    )
                    ball(B, lip + u * 0.007, d, 0.0037, 0.0018, col("d8812a"))
                meta["bloomCount"] += 1
    meta["spikeCount"] += 1


def ginger():
    global pickLeaf
    turmeric = sp == 2
    n = [1, 3, 4][stage] if turmeric else [2, 5, 7][stage]
    shoots = []
    center = -Y * 0.058
    with study("rootStudy", Z + 0.71 * Y):
        if turmeric:
            ball(
                R,
                center,
                Y,
                0.04,
                0.032,
                col("ca772a"),
                N(22, 11, 6),
                N(14, 8, 4),
                0.078,
            )
        else:
            finger(center - X * 0.044, X, 0.103, 0.021, 93)
        for i in range(n + stage + 1):
            a = 2.39996 * i + geo(-0.12, 0.1)
            v = rad(a)
            q = finger(
                center,
                v,
                geo(0.080, 0.129),
                geo(0.013, 0.018) if turmeric else geo(0.016, 0.024),
                i + 119,
            )
            if i < n:
                if stage and i % 2 == 0:
                    q = finger(
                        q,
                        unit(v + Y.cross(v) * geo(-0.88, 0.88)),
                        geo(0.047, 0.091),
                        geo(0.010, 0.016),
                        i + 219,
                    )
                top = V((q.x, 0, q.z))
                shoots.append((a, top))
                cord(
                    R,
                    q,
                    top,
                    v * 0.004,
                    0.010,
                    0.009,
                    col("d89746" if turmeric else "c59563"),
                )
            else:
                tip = q + Y * 0.018
                ball(R, tip, Y, 0.012, 0.005, col("db8e59" if turmeric else "e2aa88"))
        if stage == 2 and not turmeric:
            base = Z * 0.138
            cord(R, center, base, -Y * 0.023, 0.013, 0.009, col("bc8b53"))
        roots(center, 0.154, 12)
        # Overlapping sheath bases continue past the soil line in the isolated view.
        for a, top in shoots:
            h = rad(a)
            for j in range(3):
                direction = unit(Y + h * (0.11 + 0.07 * j))
                sleeve(
                    top - Y * 0.014,
                    direction,
                    rad(a + 2.1 * j),
                    0.013 if not turmeric else 0.021,
                    0.036 + 0.009 * j,
                    ["99512c", "d0954f", "ceba88", "95aa4f"],
                )
        if stage == 2 and not turmeric:
            sleeve(base - Y * 0.014, Y, Z, 0.01, 0.036, ["92502d", "b08c67", "92b052"])
    for i, (a, p) in enumerate(shoots):
        d = unit(Y + rad(a) * (0.073 if i == 0 else geo(0.17, 0.46)))
        height = (
            ([0.115, 0.224, 0.254] if turmeric else [0.274, 0.618, 0.74])[stage]
            * geo(0.78, 1.09)
            * (1 - 0.35 * (i / n) ** 2)
        )
        r = (0.018 if turmeric else 0.0085) * (1 - 0.21 * i / n)
        axis = rad(a) * geo(0.017, 0.047)

        def at(t):
            return p + height * t * d + axis * t**2

        levels = steps(N(28, 14, 7))
        with study("nodeStudy", Z + X * 0.44 + Y * 0.14) if i == 0 else blank():
            tube(
                T,
                [at(t) for t in levels],
                [r * (1.14 - 0.92 * t**1.5) for t in levels],
                [
                    choose(["c19468", "abc576", "6c9944", "7caa45"], min(1, t * 2))
                    for t in levels
                ],
                N(14, 8, 5),
            )
            number = ([4, 7, 8] if turmeric else [7, 13, 16])[stage] - i % 3
            for j in range(number):
                f = j / (number - 1)
                t = 0.136 + 0.855 * f
                v = (
                    a
                    + j * pi
                    + (0.51 if turmeric else 0.15) * sin(j * 1.87)
                    + geo(-0.125, 0.125)
                )
                e = rad(v)
                joint = at(t)
                sleeve(
                    at(max(0.0, t - 1.17 / number)),
                    d,
                    e,
                    r * (1.46 - 0.73 * t),
                    height * 1.31 / number,
                    (
                        ["718740", "a2b055", "abbd66"]
                        if j
                        else ["946339", "caab77", "bcb875"]
                    ),
                )
                if turmeric:
                    stem = (0.089 + 0.14 * f) * [0.6, 1, 1][stage]
                    end = joint + unit(d + e * (1.22 - 0.92 * f)) * stem
                    cord(T, joint, end, e * 0.011, r * 0.39, r * 0.24, col("79a344"))
                    node(end, unit(end - joint), r * 0.255, col("7f9c3c"))
                else:
                    end = joint
                if i == 0 and j == 2:
                    pickLeaf = len(leaves)
                size = (
                    geo(0.89, 1.11)
                    * (0.76 + 0.26 * sin(f * 2.98) - 0.29 * f**6)
                    * [0.64, 0.96, 1][stage]
                )
                request(
                    end,
                    v,
                    (0.49 if turmeric else 0.249) * size,
                    (0.085 if turmeric else 0.0179) * size,
                    0.43 + f * 0.88 + geo(-0.23, 0.13),
                    1.29 - 1.08 * f + geo(-0.16, 0.22),
                    geo(0.2, 0.47) + 0.31 * f,
                    geo(-0.52, 0.52),
                    stage == 2 and j == 0 and i % 2 == 0,
                    j == number - 1,
                )
        if stage == 2 and turmeric and i == 0:
            spike = at(0.58) + Y * 0.22 + Z * 0.111
            cord(T, at(0.58), spike, Z * 0.012, 0.009, 0.007, col("8eb952"))
            spice_spike(spike, unit(Y + Z * 0.11), 1.05)
        meta["nodeCount"] += number
    if stage == 2 and not turmeric:
        tip = base + Y * 0.151 + Z * 0.029
        cord(T, base, tip, Z * 0.008, 0.009, 0.0068, col("85a246"))
        for j in range(6):
            sleeve(
                mix(base, tip, j * 0.139),
                unit(tip - base),
                rad(j * 2.4),
                0.0094,
                0.039,
                ["78623f", "93a053", "bcc16e"],
            )
        spice_spike(tip, unit(Y + 0.13 * Z), 1.09)


def smallleaf(p, a, l, tilt, tone=0.46, sen=False):
    e = rad(a)
    r = l * [0, 0, 0, 0.016, 0.020, 0.028, 0.019][sp]
    q = p + l * (e * [0, 0, 0, 0.30, 0.32, 0.45, 0.18][sp] + Y * tilt)
    cord(
        T,
        p,
        q,
        -Y * 0.042 * l + e * 0.046 * l,
        r,
        r * 0.6,
        col("844059" if sp == 4 else "679137"),
        N(7, 4, 2),
    )
    node(q, unit(q - p), r * 0.74, col("884255" if sp == 4 else "63913b"))
    request(
        q,
        a,
        l,
        l * [0, 0, 0, 0.239, 0.395, 0.485, 0.285][sp] * geo(0.91, 1.06),
        geo(0.04, 0.49) + tilt,
        geo(0.43, 1.04),
        tone,
        geo(-0.42, 0.42),
        sen,
    )


def cayenne(p, a, kind):
    # Fruit stalks turn upward, flower stalks bend outward and down.
    v = rad(a)
    if kind == "fruit":
        d = unit(Y + v * geo(0.12, 0.71))
        q = p + v * geo(0.018, 0.033) + Y * geo(0.026, 0.042)
        size = geo(0.038, 0.062) if stage == 2 else geo(0.023, 0.047)
        hue = geo(0, 1)
        paint = (
            ["5c0910", "bd1912", "ed3121", "e93719", "a8140e"]
            if hue > 0.42 and stage == 2
            else (
                ["98380e", "ea5912", "ff8514", "ea7717"]
                if hue > 0.28 and stage == 2
                else ["165228", "488524", "6ca226", "589731"]
            )
        )
        with (
            study("fruitStudy", unit(v + Y.cross(v) * 1.2 + Y * 0.27))
            if (stage == 1 or hue > 0.42)
            else blank()
        ):
            cord(T, p, q, v * 0.007 - Y * 0.004, 0.00158, 0.00181, col("698333"))
            ball(F, q, d, 0.0034, 0.0054, col("457828"), 10, 6, 0.118)
            ts = steps(N(24, 12, 7))
            bend = Y.cross(v) * geo(-0.0057, 0.0057) + v * 0.0028
            pts = [
                q + d * (size * t) + bend * t * t + v * 0.0015 * sin(4 * t) for t in ts
            ]
            tube(
                F,
                pts,
                [
                    0.0055
                    * (0.79 + 0.31 * sin(pi * t**0.55))
                    * (1 - 0.998 * t**1.44) ** 0.64
                    for t in ts
                ],
                [choose(paint, t) for t in ts],
                N(14, 8, 5),
            )
            for j in range(5):
                h = plane(d, j * tau / 5)
                petal(
                    F,
                    q + h * 0.003,
                    d,
                    h,
                    0.0078,
                    0.0023,
                    0.27,
                    ["3d6b1d", "629230", "a0a546"],
                )
        meta["fruitCount"] += 1
    else:
        d = unit(v - Y * 0.76)
        q = p + v * geo(0.021, 0.039) + Y * geo(-0.015, 0.005)
        with study(
            "budStudy" if kind == "bud" else "floretStudy",
            d + Y * 0.21 + Y.cross(v) * 0.42,
        ):
            cord(T, p, q, Y * 0.012, 0.00112, 0.00083, col("699139"))
            ball(B, q, d, 0.0025, 0.0033, col("4c771d"))
            if kind == "bud":
                ball(B, q + d * 0.003, d, 0.0043, 0.0029, col("e5ebbd"), 10, 7, 0.075)
            for j in range(5):
                h = plane(d, j * tau / 5)
                petal(B, q, d, h, 0.0043, 0.0016, 0.63, ["406322", "74a03f"])
                if kind != "bud":
                    petal(
                        B,
                        q + d * 0.001,
                        h,
                        d,
                        0.011,
                        0.0043,
                        0.28,
                        ["acd05d", "ffffd1", "faf9ed", "fffef2"],
                        0.95,
                    )
                    tip = q + d * 0.0067 + h * 0.0021
                    tube(B, [q, tip], 0.00026, col("d8cf84"), 5)
                    ball(B, tip, d, 0.0017, 0.00066, col("776c94"))
            if kind != "bud":
                tube(B, [q, q + d * 0.0092], 0.00038, col("b7cf69"))
                ball(B, q + d * 0.0092, d, 0.00054, 0.00066, col("9bb856"))
        meta["budCount" if kind == "bud" else "bloomCount"] += 1


def chilli():
    global pickLeaf
    with study("rootStudy", Z + Y * 0.3):
        cord(R, Y * 0.002, -Y * 0.207, X * 0.012, 0.008, 0.00055, col("bf9058"))
        roots(Y * (-0.013), 0.205, 24)
    main = Y * [0.111, 0.152, 0.173][stage] + X * 0.012
    with study("nodeStudy", Z + Y * 0.11):
        cord(
            T,
            Y * 0,
            main,
            -X * 0.009,
            0.004 if not stage else 0.010,
            0.003 if not stage else 0.0059,
            col("789137" if stage == 0 else "827044"),
        )
        node(main, Y, 0.003 if not stage else 0.006, col("699138"))
        if stage:
            for a in [0.38, 3.51]:
                q = main + rad(a) * 0.074 + Y * 0.077
                cord(T, main, q, rad(a) * 0.011, 0.0044, 0.00351, col("647d2d"))
        else:
            for a in [0.38, 3.51]:
                q = main + rad(a) * 0.006 + Y * 0.022
                petal(
                    T,
                    main,
                    Y,
                    rad(a),
                    0.025,
                    0.0045,
                    0.47,
                    ["417027", "7aac39", "adca54"],
                )
    meta["nodeCount"] = 1
    for i in range(7 if stage == 0 else 5):
        u = 0.24 + 0.094 * i
        p = bow(Y * 0, main, -X * 0.009, u)
        smallleaf(p, i * 2.4, 0.061 if not stage else 0.104, 0.15, geo(0.33, 0.67))
    pickLeaf = 2
    if not stage:
        return
    counter = 0

    def fork(p, a, depth):
        nonlocal counter
        counter += 1
        j = counter
        h = rad(a)
        order = [0.112, 0.092, 0.075, 0.054, 0.037][depth] * geo(0.81, 1.17)
        d = unit(Y * geo(0.7, 1.58) + h)
        q = p + d * order
        r = [0.0035, 0.00256, 0.00186, 0.00134, 0.00104][depth]
        cord(
            T,
            p,
            q,
            h * 0.009 - Y * 0.005,
            r,
            r * 0.76,
            col("618433" if depth < 2 else "779a39"),
        )
        node(q, d, r * 0.79, col("769138"))
        for m in range(3 if depth < 2 else 2 if depth == 2 else 1):
            b = 0.18 + 0.4 * m if depth < 2 else 0.49 + 0.48 * m
            smallleaf(
                bow(p, q, h * 0.009 - Y * 0.005, b),
                a + (0.96, -1.21, 2.6)[m] + geo(-0.63, 0.6),
                geo(0.077, 0.113) * (1 - 0.089 * depth),
                geo(-0.06, 0.31),
                geo(0.25, 0.68),
            )
        if depth >= 1:
            ripe = (
                stage == 2
                and (depth < 3 or j % 7 not in [1, 2])
                or stage == 1
                and j % 4 == 0
            )
            cayenne(
                q,
                a + geo(-0.79, 0.73),
                "fruit" if ripe else "bud" if j % 3 == 1 else "bloom",
            )
        if depth < (3 if stage == 1 else 4):
            for sign in [-1, 1]:
                if depth == 3 and sign == 1 and j % 3 == 0:
                    continue
                fork(q, a + sign * geo(0.69, 1.4), depth + 1)
        else:
            smallleaf(q, a + 2.87, 0.044, 0.35, geo(0.48, 0.79))

    for a in [0.38, 3.51]:
        fork(main + rad(a) * 0.074 + Y * 0.077, a, 0)
    for k in range(3):
        a = 1.46 + 2.21 * k
        spot = bow(Y * 0, main, -X * 0.009, 0.44 + 0.164 * k)
        end = spot + rad(a) * 0.081 + Y * 0.062
        cord(T, spot, end, rad(a) * 0.016, 0.0039, 0.0026, col("627d33"))
        smallleaf(mix(spot, end, 0.52) + rad(a) * 0.016, a + 0.71, 0.087, 0.15, 0.47)
        fork(end, a, 2 if stage == 1 else 3)


def inflorescence(p, d, scale):
    # Opposite whorls, two-lipped flowers and green calyces on a slender axis.
    with study("grainStudy", Z + Y * 0.15):
        end = p + d * 0.118 * scale
        cord(T, p, end, Z * 0.004, 0.00172, 0.00054, col("894258"))
        for i in range(12):
            t = (i + 0.2 + 0.136 * sin(i * 3.9)) / 11.4
            q = bow(p, end, Z * 0.004, t)
            for j in range(2 if i > 8 else 4):
                v = plane(d, i * 1.57 + pi * (j % 2) + 0.79 * (j // 2))
                axis = unit(v * (0.92 + 0.16 * cos(j * 5 + i)) + d * (0.37 + t))
                b = q + axis * 0.0058 * scale
                with (
                    study("floretStudy", axis + Y.cross(v) * 0.47)
                    if i == 4 and j == 1
                    else blank()
                ):
                    ball(
                        B,
                        mix(q, b, 0.53),
                        axis,
                        0.004 * scale,
                        0.00217 * scale,
                        col("865867"),
                        7,
                        5,
                        0.09,
                    )
                    for k in range(3):
                        petal(
                            B,
                            q,
                            axis,
                            plane(axis, k * 2.09),
                            0.0074 * scale,
                            0.0016 * scale,
                            0.32,
                            ["682e4a", "975a72", "879344"],
                        )
                    if i < 2:
                        continue
                    if i >= 9:
                        with study("budStudy", axis + Y.cross(v)):
                            ball(B, b, axis, 0.0029, 0.0016, col("d7a7d6"))
                        meta["budCount"] += 1
                        continue
                    for k in range(5):
                        h = plane(axis, k * tau / 5)
                        petal(
                            B,
                            b - axis * 0.002,
                            axis,
                            h,
                            (0.0069 if k else 0.0081) * scale,
                            0.00196 * scale,
                            0.47,
                            ["ac6398", "db9ccc", "f7e4f8"],
                            0.52,
                        )
                    for h in [-1, 1]:
                        m = b + axis * 0.005 + unit(axis.cross(d)) * h * 0.00088
                        tube(B, [b, m], 0.000146, col("eedcf5"), 4)
                        ball(B, m, axis, 0.00046, 0.00034, col("c59858"), 6, 4)
                    meta["bloomCount"] += 1
    meta["spikeCount"] += 1


def perilla():
    global pickLeaf
    with study("rootStudy", Z + Y * 0.21):
        roots(Y * 0, 0.167, 19)
    H = [0.128, 0.448, 0.633][stage]

    def stem(p, d, l, n, angle, main=False):
        r = 0.0058 if main else 0.0033
        end = p + d * l
        bend = rad(angle) * 0.028 * l
        levels = steps(12)
        tube(
            T,
            [bow(p, end, bend, t) for t in levels],
            [r * (1 - 0.75 * t) for t in levels],
            [choose(["572239", "783650", "934e60"], t) for t in levels],
            4,
        )
        for i in range(n):
            t = (i + 1) / n
            q = bow(p, end, bend, t)
            with study("nodeStudy", Z + Y * 0.22) if main and i == 1 else blank():
                node(q, d, r * (1 - 0.74 * t), col("814058"))
                for j in range(2):
                    a = angle + pi * 0.5 * i + j * pi + 0.095 * sin(3 * i)
                    size = (
                        (0.127 if main else 0.094)
                        * (1 - 0.53 * t**3)
                        * geo(0.87, 1.12)
                        * (0.55 if not stage else 1)
                    )
                    smallleaf(
                        q,
                        a,
                        size,
                        geo(0.02, 0.26),
                        geo(0.14, 0.71) if i < n - 1 else 0.77,
                    )
                meta["nodeCount"] += 1
        if stage == 2:
            inflorescence(end, d, 1.07 if main else geo(0.64, 1))
        else:
            petal(T, end, d, rad(angle), 0.021, 0.006, 0.43, ["582444", "ae546e"])

    stem(Y * 0, Y, H, [4, 7, 9][stage], 0.31, True)
    pickLeaf = 2
    if stage:
        for j in range([0, 6, 8][stage]):
            i = 1 + j // 2
            t = (i + 1) / (7 if stage == 1 else 9)
            a = 0.31 + pi * 0.5 * i + (j % 2) * pi + 0.095 * sin(3 * i)
            origin = bow(Y * 0, Y * H, rad(0.31) * 0.028 * H, t)
            stem(
                origin,
                unit(rad(a) * 0.82 + Y),
                H * geo(0.42, 0.58),
                [0, 4, 5][stage],
                a + 1.4,
            )


def betel():
    global pickLeaf
    num = [1, 4, 6][stage]
    runs = []
    for i in range(num):
        a = i * tau / num + 0.26 + geo(-0.19, 0.19)
        pts = [Y * 0.009]
        for j in range([4, 5, 6][stage]):
            a += geo(-0.38, 0.38)
            q = pts[-1] + rad(a) * geo(0.058, 0.104)
            q.y = (
                0.008
                + 0.012 * abs(sin(j * 3.76 + i))
                + 0.143 * (j / ([4, 5, 6][stage] - 1)) ** 4
            )
            pts.append(q)
        runs.append(pts)
    with study("rootStudy", Z + 0.8 * Y):
        for line in runs:
            for q in line[:-2]:
                roots(q, 0.085, 6)
    for i, pts in enumerate(runs):
        for j, (p, q) in enumerate(zip(pts, pts[1:])):
            d = unit(q - p)
            a = math.atan2(d.z, d.x)
            with study("nodeStudy", Y * 0.51 + Z) if i == 0 and j == 1 else blank():
                cord(T, p, q, Y * 0.005, 0.0045, 0.0037, col("50793c"))
                node(q, d, 0.0042, col("578e43"))
                if i == 0 and j == 1:
                    roots(q, 0.044, 4)
            side = a + (-1 if j % 2 else 1) * 1.24
            smallleaf(
                q,
                side,
                geo(0.115, 0.149) if stage else geo(0.077, 0.11),
                geo(0.61, 0.94),
                geo(0.26, 0.64),
            )
            if stage == 2 and j >= len(pts) - 3:
                axis = unit(Y + rad(side + pi) * 0.71)
                base = q + axis * 0.025
                with study("floretStudy", Y * 0.11 + Z):
                    cord(
                        T,
                        q,
                        base,
                        rad(side + pi) * 0.004,
                        0.00142,
                        0.0014,
                        col("70a54b"),
                    )
                    cord(
                        B,
                        base,
                        base + axis * 0.052,
                        Y * 0.002,
                        0.0025,
                        0.0017,
                        col("c0cb70"),
                    )
                    for m in range(98 if lod == 0 else 31):
                        t = m / (98 if lod == 0 else 31)
                        v = plane(axis, 2.4 * m)
                        pt = bow(base, base + axis * 0.052, Y * 0.002, t)
                        ball(
                            B,
                            pt + v * (0.0021 - 0.0006 * t),
                            axis,
                            0.00143,
                            0.00072,
                            choose(["aab856", "ece483", "bac573"], t),
                            5,
                            3,
                        )
                meta["bloomCount"] += 1
            meta["nodeCount"] += 1
    pickLeaf = 1


def butterfly(p, a, mode):
    e = rad(a)
    v = Y.cross(e)
    heading = unit(e + Y * 0.34)
    q = p + e * 0.042 + Y * 0.014
    with study(
        ["budStudy", "floretStudy", "fruitStudy"][mode],
        (e + Y * 0.35 + v * 0.14 if mode < 2 else v + e * 0.34),
    ):
        cord(T, p, q, Y * 0.009, 0.0016, 0.00124, col("629347"))
        d = unit(e * 0.67 - Y * 0.89) if mode == 2 else heading
        for j in range(5):
            petal(
                T,
                q,
                d,
                plane(d, j * 2.4),
                0.012,
                0.004,
                0.35,
                ["336238", "5e8d30", "9fab46"],
            )
        if mode == 0:
            ball(
                B,
                q + d * 0.014,
                d,
                0.015,
                0.0054,
                col("593bc9"),
                N(17, 9, 5),
                N(10, 6, 4),
                0.084,
            )
            petal(B, q, d, Y, 0.026, 0.006, 0.19, ["d3d1eb", "584ccb", "3229b6"])
            meta["budCount"] += 1
        elif mode == 1:
            # Broad, folded standard. The ivory throat spreads into fine rays.
            rows = []
            fac = geo(1.02, 1.22)
            for t in steps(N(28, 15, 8)):
                row = []
                for u in steps(N(32, 16, 8)):
                    x = u * 2 - 1
                    w = 0.0245 * (0.044 + sin(pi * t**1.39) ** 0.398)
                    folds = (
                        0.0023 * cos(x * 14 + 1.8 * t) * sin(t * pi)
                        + 0.0011 * sin(x * 26 + t) * t
                    )
                    pos = q + fac * (
                        e * (0.025 * sin(t * 2.52) + folds + w * 0.21 * x * x)
                        + Y
                        * (
                            0.044 * t
                            - 0.0013 * t**5 * cos(x * 5)
                            - 0.009 * x * x * sin(t * pi)
                        )
                        + v * w * x
                    )
                    ray = 0.052 * cos(24 * x + 1.38 * t) + 0.029 * cos(44 * x + 1.3 * t)
                    cc = choose(
                        [
                            "dbcd42",
                            "fff1b8",
                            "fffce0",
                            "7681eb",
                            "424fea",
                            "2a32bd",
                            "291899",
                            "5948e8",
                        ],
                        t + 0.46 * abs(x) * (0.61 - t) + ray * (1 - t),
                    )
                    row.append((pos, cc * (0.91 + 0.09 * cos(19 * x + 0.41 * t))))
                rows.append(row)
            strip(B, rows, 3)
            for sign in [1, -1]:
                petal(
                    B,
                    q,
                    e,
                    unit(v * sign - Y * 0.4),
                    0.034 * fac,
                    0.009 * fac,
                    0.31,
                    ["d4de83", "e9e6ee", "6960db", "33229d"],
                    0.57,
                    0.028,
                )
                petal(
                    B,
                    q + e * 0.004,
                    e,
                    unit(-Y + v * sign * 0.36),
                    0.027 * fac,
                    0.0063,
                    0.38,
                    ["eee577", "9fa2fa", "3926b1"],
                )
            ball(B, q + e * 0.022, e, 0.006, 0.003, col("f7f4af"))
            meta["bloomCount"] += 1
        else:
            l = geo(0.083, 0.127)
            pale = geo(0, 1) > 0.66
            c = (
                ["8a632a", "c0a05a", "b98c45", "926635"]
                if pale
                else ["447827", "8fb441", "68a030", "558433"]
            )
            v = unit(e.cross(Y) + Y * 0.02)
            side = d.cross(v)
            rows = []
            edges = [[], []]
            seeds = int(l * 72)
            for t in steps(N(54, 24, 12)):
                center = q + d * l * t - e * (l * 0.27 * t * t)
                w = 0.0058 * (0.017 + sin(pi * t) ** 0.36)
                for i in [0, 1]:
                    edges[i].append(center + side * w * (i * 2 - 1))
                row = []
                for f in steps(N(18, 10, 6)):
                    x = tau * f
                    z = 0.26 + 0.31 * abs(sin(pi * t * seeds)) ** 1.57
                    row.append(
                        (
                            center + w * (side * cos(x) + v * sin(x) * z),
                            choose(c, t) * (0.92 + 0.08 * cos(2 * x)),
                        )
                    )
                rows.append(row)
            strip(F, rows, 0)
            for edge in edges:
                tube(F, edge, 0.00041, choose(c, 0.43), N(5, 4, 3))
            meta["fruitCount"] += 1


def compound(p, a, scale):
    h = rad(a)
    q = p + unit(h + Y * geo(0.22, 0.72)) * 0.136 * scale
    arch = Y * geo(0.008, 0.024)
    cord(T, p, q, arch, 0.0018 * scale, 0.0007 * scale, col("669438"), N(18, 9, 5))
    for j in range(2 if scale < 0.86 else 3):
        spot = bow(p, q, arch, 0.245 + j * 0.249)
        for sign in [-1, 1]:
            b = a + sign * (1.31 - 0.063 * j)
            end = spot + rad(b) * 0.006 * scale
            tube(T, [spot, end], 0.00071 * scale, col("749040"))
            node(end, rad(b), 0.00082 * scale, col("739041"))
            request(
                end,
                b,
                scale * geo(0.056, 0.078),
                0.022 * scale,
                0.112 + 0.089 * j,
                0.59,
                geo(0.32, 0.69),
                geo(-0.42, 0.42),
            )
    node(q, unit(q - p), 0.00088 * scale, col("739041"))
    request(
        q,
        a,
        scale * 0.071,
        scale * 0.024,
        0.28,
        0.71,
        geo(0.39, 0.68),
        geo(-0.35, 0.32),
    )


def pea():
    height = [0.341, 0.889, 0.996][stage]
    turns = [1.4, 3.62, 3.95][stage]

    def pole(u):
        return Y * (height + 0.085) * u + X * (0.095 * u)

    lev = steps(12)
    tube(
        CANE,
        [pole(t) for t in lev],
        [0.012 - 0.0016 * t for t in lev],
        [choose(["917245", "bea165", "a59057", "ccb883"], t) for t in lev],
        N(15, 9, 5),
    )
    for j in range(1, round(height / 0.245) + 1):
        p = pole(j * 0.206 / (height + 0.085))
        tube(
            CANE,
            [p - Y * 0.005, p - Y * 0.002, p + Y * 0.003, p + Y * 0.007],
            [0.0117, 0.013, 0.0126, 0.0115],
            col("a2834d"),
            N(13, 8, 5),
        )
    with study("rootStudy", Y * 0.29 + Z):
        roots(X * 0.04, 0.183, 18)

    def wrap(t):
        return (
            pole(t * height / (height + 0.085))
            + rad(1.11 + t * tau * turns) * (0.0143 + 0.00047 * sin(t * 9))
            + X * (0.034 * exp(-99 * t))
        )

    n = [6, 14, 16][stage]
    for j in range(n):
        with study("nodeStudy", Z + Y * 0.27) if j == 2 else blank():
            u = [(j + t) / n for t in steps(N(26, 13, 8))]
            tube(
                T,
                [wrap(t) for t in u],
                [0.00305 - 0.00162 * t for t in u],
                [choose(["72643b", "42742d", "608a2c", "99b23c"], t) for t in u],
                N(9, 6, 4),
            )
            node(wrap(u[-1]), Y, 0.00246, col("7b9b36"))
        meta["nodeCount"] += 1
        a = u[-1] * tau * turns + 1.11
        pt = wrap(u[-1])
        scale = geo(0.88, 1.21) * (0.74 if not stage else 1)
        compound(pt, a + 0.18, scale)
        if stage and j > 0:
            tip = pt + rad(a) * geo(0.079, 0.198) + Y * geo(0.045, 0.112)
            arch = Y * 0.028
            cord(T, pt, tip, arch, 0.002, 0.0011, col("548532"))
            compound(tip, a - 0.25, geo(0.85, 1.18))
            if j % 3 or stage == 2:
                compound(bow(pt, tip, arch, 0.46), a + 1.21, geo(0.65, 0.88))
            mode = 0 if j in [3, n - 1] else (2 if stage == 2 and j < n - 3 else 1)
            butterfly(tip, a, mode)
            if j % 2 == 1:
                butterfly(bow(pt, tip, arch, 0.73), a + 1.15, 0 if j % 3 == 1 else mode)
    if stage:
        # Secondary stems emerge at existing nodes and lean back to the support.
        for j in [2, 6, 9]:
            attach = wrap(j / n)
            a = 1.11 + (j / n) * tau * turns + 1.43
            h = rad(a)
            last = attach
            for l in range(4):
                u = (l + 1) / 4
                end = attach + h * 0.178 * sin(2.61 * u) + Y * (u * 0.304)
                cord(T, last, end, h * 0.009, 0.00161, 0.00136, col("609337"))
                compound(end, a + 1.42 * (-1) ** l, geo(0.83, 1.03))
                if l == 1:
                    butterfly(end, a + 0.39, 1 if stage == 1 or j == 2 else 2)
                last = end
            petal(T, last, Y, h, 0.024, 0.004, 0.33, ["639732", "b3c84f"])
    apex = wrap(1)
    cord(
        T,
        apex,
        apex + Y * 0.084 + X * 0.036,
        Z * 0.038,
        0.00147,
        0.00033,
        col("99bc58"),
    )
    petal(
        T, apex + Y * 0.084 + X * 0.036, Y, X, 0.016, 0.003, 0.34, ["78a434", "a4cf67"]
    )


def run(key, age):
    global sp, stage, U, geo, meta, lod, M, leaves, fits, tex, pickLeaf
    sp = names.index(key)
    stage = age
    tex = atlas()
    for lod in range(3):
        M = defaultdict(Part)
        leaves = []
        pickLeaf = 1
        U = random.Random(4993 + sp * 43 + age * 5).uniform
        geo = random.Random(5551 + sp * 47 + age * 67).uniform
        meta = dict(
            revision=1,
            lod=lod,
            bloomCount=0,
            fruitCount=0,
            budCount=0,
            nodeCount=0,
            spikeCount=0,
        )
        if sp == 0:
            lemongrass()
        elif sp <= 2:
            ginger()
        elif sp == 3:
            chilli()
        elif sp == 4:
            perilla()
        elif sp == 5:
            betel()
        else:
            pea()
        if not lod:
            initial = leaves
            fits = solve()
        assert initial == leaves
        blades()
        if not lod:
            for field, tag in [
                ("nodeCount", "nodeStudy"),
                ("bloomCount", "floretStudy"),
                ("fruitCount", "fruitStudy"),
                ("spikeCount", "grainStudy"),
                ("budCount", "budStudy"),
            ]:
                assert bool(meta[field]) == (tag in meta), (key, tag)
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
        name = key + "-" + ["non", "no", "gia"][stage]
        save(OUT / (name + ("" if not lod else "-lod" + str(lod)) + ".glb"))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for key in sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else names:
        for age in range(3):
            run(key, age)
