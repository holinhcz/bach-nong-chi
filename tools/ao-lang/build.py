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
    twist = U(-0.26, 0.26)
    rows = []
    k = N(12, 6, 4)
    for t in steps(N(20, 10, 6)):
        a = spread * t + arch * sin(pi * t)
        rise = (
            sqrt(max(0.034, 1 - spread**2)) * t
            - 0.36 * arch * t * t
            - 0.084 * spread**4 * t**5
        )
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


from mathutils.bvhtree import BVHTree
from functools import lru_cache


@lru_cache(None)
def gridfaces(rows, k):
    out = []
    for i in range(rows - 1):
        for j in range(k - 1):
            a = i * k + j
            out.extend([(a, a + 1, a + k), (a + 1, a + k + 1, a + k)])
    return out


def blade_fit(profile, levels, options):
    if planning:
        proposals.append((profile, levels))
        return profile((0, 0, 1))
    return profile(next(choices))


def options():
    yield 0.0, 0.0, 1.0
    for j in range(36):
        yield (-1) ** j * (0.155 + 0.147 * (j // 4)), (0.16, -0.19, 0.05, 0.32)[
            j % 4
        ], 0.98 - 0.063 * (j // 9)
    for j in range(65):
        yield j * 2.39996, (0.37, -0.436, -0.267, 0.087, -0.65)[j % 5], (
            0.91,
            0.74,
            0.603,
        )[j % 3]
    for j in range(32):
        yield j * 2.39, -0.09 * j % 1 - 0.66, 0.423


def solve(proposals):
    # Try each blade against the whole tuft in all meshes. Revisit blades
    # that block later shoots. Keep one shared placement per blade across LODs.
    opts = list(options())
    cache = {}

    def evaluate(i, n):
        if (i, n) in cache:
            return cache[i, n]
        profile, levels = proposals[i]
        f = profile(opts[n])
        trees = []
        for ts, k in levels:
            pts = [f(t, 2 * j / k - 1) for t in ts for j in range(k + 1)]
            if min(p.y for p in pts) < -0.00012:
                cache[i, n] = None
                return None
            trees.append(
                BVHTree.FromPolygons(pts, gridfaces(len(ts), k + 1), all_triangles=True)
            )
        cache[i, n] = trees
        return trees

    chosen = {}
    candidates = {}
    penalty = defaultdict(int)
    queue = list(range(len(proposals)))[::-1]
    for loops in range(len(queue) * 6):
        if not queue:
            break
        i = queue.pop()
        best = 1e9
        for n in range(len(opts)):
            new = evaluate(i, n)
            if not new:
                continue
            conflicts = []
            for j, prev in chosen.items():
                if any(t.overlap(o) for t, o in zip(new, prev)):
                    conflicts.append(j)
                    if len(conflicts) > best:
                        break
            cost = sum(1 + penalty[j] for j in conflicts)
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
    print("Placement", len(proposals), len(cache), loops, flush=True)
    return [opts[candidates[i]] for i in range(len(proposals))]


def stalk_path(start, end, bend, pod, offset, t):
    a, b = offset
    return (
        bow(start, end, bend, t)
        + (Y * 0.107 * sin(pi * t) * t**0.49 if pod else Y * 0)
        + a * (4 * t * (1 - t))
        + b * (4 * t * (1 - t) * (2 * t - 1))
    )


def route_stalks(sets, paths):
    # Test each stalk against other blades at all levels. Earlier curvature
    # steers the stalk clear of floating pads while late curvature clears high leaves.
    alltrees = []
    for leaves in sets:
        alltrees.append(
            [
                BVHTree.FromPolygons(coords, gridfaces(n, k), all_triangles=True)
                for coords, n, k in leaves
            ]
        )
    result = []
    for idx, (p, q, bend, pod, r) in enumerate(paths):
        rng = random.Random(702 + idx + stage * 14)

        def options():
            zero = Y * 0
            yield zero, zero
            for j in range(550):
                a = rad(j * 2.4) * (0.021 + 0.002 * min(j, 113))
                b = rad(rng.uniform(0, tau)) * rng.uniform(0.0, 0.11 + 0.00031 * j)
                yield a, b

        for opt in options():
            ok = True
            for lam, trees in enumerate(alltrees):
                n = [26, 15, 9][lam]
                axis = [stalk_path(p, q, bend, pod, opt, t) for t in steps(n)]
                for i, tree in enumerate(trees):
                    if i == idx:
                        continue
                    for j, v in enumerate(axis):
                        lim = 1.34 * r
                        if tree.find_nearest(v, lim)[0] is not None:
                            ok = False
                            break
                        if j:
                            diff = axis[j - 1] - v
                            if tree.ray_cast(v, diff, diff.length)[0] is not None:
                                ok = False
                                break
                    if not ok:
                        break
                if not ok:
                    break
            if ok:
                break
        if not ok:
            raise ValueError(("stalk blocked", idx))
        result.append(opt)
    return result


def pad(p, d, a, r, floating, age):
    u = unit(rad(a) - d * d.dot(rad(a)))
    v = d.cross(u)
    phase = U(0, tau)
    n = int(U(15, 20)) if not sp else int(U(12, 16))
    gap = U(0.107, 0.31)
    teeth = int(U(36, 62))
    tones = (
        ["26574e", "347369", "5b976b", "86b556"]
        if not sp
        else ["103931", "155435", "347234", "648c34"]
    )
    if age:
        tones = ["73512c", "968131", "b7a042", "dac653"]

    def at(t, w):
        th = (gap + w * (tau - 2 * gap)) if sp else tau * w
        h = u * cos(th) + v * sin(th)
        ring = 0.027 * sin(5 * th + phase) + 0.057 * sin(3 * th + 2 * phase)
        serr = 0.024 * ((teeth * w) % 1) ** 1.4 if sp else 0.0
        x = t * (1 + ring + serr + (0.064 * cos(th) if sp else -0.052 * sin(th)))
        wave = (
            0.079 * sin(4 * th + phase)
            + 0.053 * sin(7 * th)
            + 0.02 * sin(16 * th + phase)
        )
        z = (
            0.04 * t**7 + wave * 0.124 * t**4
            if floating
            else 0.046 * t + 0.246 * t * t + wave * t**3
        )
        z -= (0.004 if floating else 0.014) * cos(tau * n * w) * sin(t * pi)
        return p + r * (x * h + z * d)

    with study("leafStudy", unit(d + 0.56 * rad(a + 1))):
        rows = []
        k = N(224, 112, 56) if sp else N(160, 80, 48)
        for x in steps(N(19, 11, 6)):
            t = 0.008 + 0.992 * x
            row = []
            for j in range(k + 1):
                w = j / k
                mottled = sin(phase + w * tau * 12 + 3 * sin(t * 8)) * cos(
                    t * 21 + cos(phase + w * tau * 9) * 3
                )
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
                if age:
                    cc = mix(cc, col("795230"), 0.46 * max(0, mottled) + 0.24 * t**4)
                if t > 0.999:
                    cc = mix(cc, col("d6b957" if not sp else "9c6043"), 0.44)
                row.append((at(t, w), cc))
            rows.append(row)
        strip(L, rows, 0)
        if planning:
            plannedPads.append(
                ([point for row in rows for point, c in row], len(rows), len(rows[0]))
            )
        ball(L, p, d, r * 0.014, r * 0.048, col("b4c058" if not sp else "73943d"))
        for j in range(n):
            w = (j + 0.123 * sin(6.5 * j + phase)) / n if j else 0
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
                            at(
                                t + x * 0.128,
                                w + side * x * (0.38 + 0.09 * cos(j * 2 + i)) / n,
                            )
                            + d * r * 0.001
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
    # The receptacle is one surface. Model the hollows in the disk itself.
    tag = F if old else B
    seed = random.Random(735 + meta["fruitCount"] * 49 + meta["bloomCount"] * 103)
    r = scale * (seed.uniform(0.042, 0.053) if old else 0.0178)
    h = r * seed.uniform(0.82, 1.02)
    ripe = old and meta["fruitCount"] == 2
    colors = (
        ["644329", "92512d", "a27d39"]
        if ripe
        else ["668429", "818f36", "bbba49"] if old else ["df8711", "ffb51b", "ffdd48"]
    )
    k = N(120, 64, 32)
    nr = N(48, 25, 13)
    axis_body(
        tag, p, d, h, r, [0.115, 0.351, 0.53, 0.68, 0.816, 0.913, 0.984, 1], colors, k
    )
    top = p + d * h
    holes = []
    count = seed.randrange(16, 23)
    for j in range(count):
        a = j * 2.39996 + seed.uniform(-0.065, 0.065)
        t = 0.784 * sqrt((j + 0.19) / count)
        holes.append(
            (t * cos(a), t * sin(a), seed.uniform(0.113, 0.158), seed.random())
        )
    u, v = frame(d)
    rows = []
    for t in steps(nr):
        t = 1 - t * 0.999
        row = []
        for i in range(k + 1):
            a = tau * i / k
            x = t * cos(a)
            z = t * sin(a)
            dist = min(((x - x0) ** 2 + (z - z0) ** 2) / w**2 for x0, z0, w, l in holes)
            pit = exp(-1.39 * dist**2)
            lip = exp(-(((dist - 1.14) / 0.39) ** 2))
            w = (1 - t**6) * (
                0.043
                + 0.018 * x
                + 0.017 * sin(a * 5 + t * 6) * t
                + 0.021 * lip
                - 0.187 * pit
            )
            cc = col(colors[-1]) * (
                1
                - 0.63 * pit
                + 0.085 * lip
                + 0.047 * sin(26 * x + 13 * z)
                + 0.023 * sin(50 * z)
            )
            row.append((top + (u * x + v * z + d * w) * r, cc))
        rows.append(row)
    strip(tag, rows, 0)
    for x, z, w, amount in holes:
        if ripe and amount < 0.38:
            continue
        pt = top + r * (u * x + v * z + d * (0.015 * x - 0.086 + 0.086 * amount))
        hue = (
            choose(
                (
                    ["4e3320", "765329", "957339"]
                    if ripe
                    else ["687223", "98a834", "c6c856"]
                ),
                amount,
            )
            if old
            else col("f1b822")
        )
        tilt = unit(d + u * 0.16 * x + v * 0.115 * z)
        ball(
            tag,
            pt,
            tilt,
            r * 0.11,
            r * w * (0.636 + 0.18 * amount),
            hue,
            N(13, 7, 5),
            N(9, 5, 3),
        )
        ball(
            tag,
            pt + tilt * r * 0.108,
            tilt,
            r * 0.008,
            r * 0.016,
            col("654322" if old else "9b600d"),
            N(6, 4, 3),
            N(4, 3, 2),
        )


def lilyberry(p, d, r):
    # Seeds ripen under water. The persistent stigma is a low fluted disc.
    u, v = frame(d)
    k = N(64, 32, 16)
    s = 11 + meta["fruitCount"] * 2
    rows = []
    for t in steps(N(24, 13, 8)):
        row = []
        for a in steps(k):
            a *= tau
            h = u * cos(a) + v * sin(a)
            width = (0.083 + 0.874 * sin(pi * t**1.16) ** 0.61 + 0.326 * t**7) * (
                1 + 0.021 * sin(a * s)
            )
            c = choose(["646633", "748840", "647734", "a4874b"], t) * (
                0.94 + 0.071 * cos(a * s + 2 * t)
            )
            row.append((p + r * (h * width + d * 2.23 * t), c))
        rows.append(row)
    strip(F, rows, 0)
    q = p + d * r * 2.23
    ball(F, q, d, r * 0.066, r * 0.425, col("96743b"), k, N(8, 5, 3))
    for j in range(s):
        h = plane(d, tau * j / s)
        cord(
            F,
            q + d * r * 0.058 + h * r * 0.032,
            q + h * r * 0.41,
            h * 0.0001,
            r * 0.029,
            r * 0.014,
            col("c8a455"),
            N(4, 3, 2),
            N(5, 4, 3),
        )
    for j in range(4):
        h = plane(d, j * pi * 0.5)
        petal(
            p,
            d,
            h,
            r * 1.42,
            r * 0.385,
            0.77,
            0.165,
            ["59572d", "78512e", "8c692d"],
            0.34,
            0.78,
            F,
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
        opened = U(0.74, 0.92) if meta["bloomCount"] > 1 else U(0.95, 1.0)
        for k, n in enumerate([4, 11, 9, 7] if sp else [4, 8, 7, 5]):
            for j in range(n):
                h = plane(d, tau * (j + U(-0.128, 0.128)) / n + 1.722 * k)
                spread = min(
                    0.998, [0.991, 0.94, 0.768, 0.527][k] * opened + U(-0.074, 0.063)
                )
                size = [0.081, 0.112, 0.102, 0.084][k] * U(0.89, 1.11)
                petal(
                    p + d * s * (k - 1) * 0.003,
                    d,
                    h,
                    s * size,
                    s * size * (U(0.14, 0.197) if sp else U(0.311, 0.409)),
                    spread,
                    U(0.028, 0.133),
                    c if k else sep,
                    U(0.18, 0.39),
                    U(0.88, 1.27) if sp else U(0.54, 0.79),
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
    # Positions in centimetres. Submerged shoots on a runner or a short crown.
    with study("rootStudy", unit(rad(1.12) + Y * 0.46)):
        joints = []
        if sp:
            base = -Y * 0.203
            for i in range(3):
                p = base + rad(i * 2.39) * 0.026 * i
                if i:
                    cord(R, base, p, -Y * 0.019, 0.005, 0.003, col("60422a"))
                ball(
                    R,
                    p,
                    Y,
                    0.033 - i * 0.006,
                    0.025 - i * 0.004,
                    col("68462a"),
                    N(18, 10, 6),
                    N(13, 8, 4),
                    0.042,
                )
                roots(p, 0.063, 10 - i * 2)
                for j in range(7):
                    e = rad(j * 2.43 + i)
                    cord(
                        R,
                        p + Y * 0.009,
                        p + e * 0.016 + Y * U(0.021, 0.041),
                        e * 0.012,
                        0.0036,
                        0.00066,
                        col("8a503c"),
                        6,
                    )
                joints.append(p + Y * 0.021)
        else:
            for i in range(5):
                p = V(
                    (
                        (i - 2) * 0.093,
                        -0.255 + 0.008 * cos(i * 3),
                        0.032 * sin(i * 1.74),
                    )
                )
                if i:
                    q = joints[-1]
                    u = U(0.009, 0.021)
                    tube(
                        R,
                        [bow(q, p, -Y * 0.005, t) for t in steps(12)],
                        [0.006 + u * sin(t * pi) ** 0.65 for t in steps(12)],
                        col("ccb47a"),
                        N(14, 8, 4),
                    )
                joints.append(p)
                ball(R, p, X, 0.009, 0.011, col("95613e"))
                roots(p, 0.066, 5 + i % 3)
                e = rad(i * 4.1)
                cord(
                    R,
                    p,
                    p + e * 0.024 + Y * 0.022,
                    Y * 0.006,
                    0.006,
                    0.00065,
                    col("c68c57"),
                    6,
                )

    def stalk(q, e, r, pod=False):
        j = min(
            range(len(joints)), key=lambda j: (joints[j] - q).length + U(-0.058, 0.058)
        )
        p = joints[j]
        side = Y.cross(e)
        p = p + e * U(0.001, 0.005)
        bend = e * U(-0.032, 0.025) + side * U(-0.042, 0.046)
        if planning:
            plannedStalks.append((p, q, bend, pod, r))
        offset = (Y * 0, Y * 0) if planning else next(routes)

        def f(t):
            return stalk_path(p, q, bend, pod, offset, t)

        ts = steps(N(26, 15, 9))
        tube(
            T,
            [f(t) for t in ts],
            [r * (1.14 - 0.22 * t + 0.16 * exp(-30 * (1 - t))) for t in ts],
            [
                choose(
                    (
                        ["703635", "944f3b", "ba704d"]
                        if sp
                        else ["7f7233", "719235", "9eae44"]
                    ),
                    t,
                )
                for t in ts
            ],
            N(13, 8, 5),
        )
        if not sp and not lod:
            for i in range(5, 26):
                t = i / 26
                d = unit(f(t) - f(t - 0.02))
                h = plane(d, i * 2.4)
                filament(
                    T,
                    f(t) + h * r * 0.77,
                    f(t) + h * r * (1.51 + 0.24 * sin(i)) - d * r * 0.49,
                    r * 0.36,
                    col("887433"),
                )
        return unit(q - f(0.986))

    # Open water lanes, older floating leaves outside and taller emergent leaves towards the back.
    lotus = [
        [
            (-21, -10, 0, 14),
            (9, -18, 0, 13),
            (23, 9, 0, 14),
            (-7, 20, 0, 13),
            (-13, -13, 22, 14),
            (18, -6, 14, 9),
        ],
        [
            (-38, -4, 0, 17),
            (2, -27, 0, 19),
            (36, 2, 0, 18),
            (-12, 28, 0, 15),
            (-30, -20, 39, 18),
            (14, -24, 49, 20),
            (33, 10, 24, 14),
            (-15, 19, 21, 15),
            (-48, 13, 20, 12),
        ],
        [
            (-36, -18, 0, 19),
            (10, -28, 0, 17),
            (43, -6, 0, 15),
            (19, 22, 0, 16),
            (-21, 23, 0, 19),
            (-36, -12, 34, 19),
            (6, -17, 44, 18),
            (39, 6, 27, 15),
            (-16, 20, 19, 13),
            (-9, -44, 27, 13),
        ],
    ]
    lily = [
        [
            (-15, -8, 0, 10),
            (9, -19, 0, 11),
            (19, 4, 0, 10),
            (-6, 15, 0, 11),
            (-28, 11, 0, 8),
        ],
        [
            (-29, -9, 0, 13),
            (-5, -24, 0, 12),
            (21, -20, 0, 11),
            (32, 6, 0, 13),
            (10, 23, 0, 11),
            (-16, 13, 0, 10),
            (-34, 26, 0, 9),
            (-2, -1, 0, 8),
        ],
        [
            (-28, -18, 0, 13),
            (3, -22, 0, 12),
            (33, -18, 0, 13),
            (29, 11, 0, 12),
            (6, 24, 0, 10),
            (-20, 17, 0, 13),
            (-43, 4, 0, 9),
            (-14, -3, 0, 7),
            (10, 0, 0, 8),
        ],
    ]
    layout = (lily if sp else lotus)[stage]
    meta["pads"] = len(layout)
    for j, (x, z, y, r) in enumerate(layout):
        a = math.atan2(z, x)
        e = rad(a)
        floating = y == 0
        q = V((x * 0.01, y * 0.01 if y else U(0.00076, 0.0024), z * 0.01))
        d = Y if floating else unit(Y + rad(a + U(-1.3, 1.3)) * U(0.14, 0.674))
        stalk(q, e, 0.0039 if sp else 0.0058)
        pad(q, d, a + pi + U(-0.49, 0.49), r * 0.01, floating, stage == 2 and j == 0)
    if not sp:
        # The young lotus blade emerges tightly involute.
        q = V((0.04, 0.12, 0.063))
        stalk(q, X, 0.004)
        d = unit(Y + X * 0.29)
        for sign in (-1, 1):
            rows = []
            for t in steps(N(24, 13, 8)):
                w = 0.0012 + 0.013 * sin(t * pi) ** 0.64
                rows.append(
                    [
                        (
                            q
                            + d * (0.175 * t - 0.012)
                            + X * sign * w * (1 - cos(6.9 * k))
                            + rad(pi / 2) * w * sin(6.9 * k),
                            green(0.17 + 0.46 * t + 0.18 * k),
                        )
                        for k in steps(N(16, 8, 4))
                    ]
                )
            strip(VN, rows, 0)
    for i in range([1, 3, 4][stage]):
        x, z = [(0.052, 0.072), (-0.153, -0.051), (0.123, -0.092), (-0.086, 0.104)][i]
        if sp:
            x, z = [(0.06, 0.083), (-0.11, -0.094), (0.127, -0.066), (-0.024, 0.115)][i]
        e = unit(V((x, 0, z)))
        pod = stage == 2 and i in [0, 2]
        bud = not stage or i == 1
        h = ([0.137, 0.076, 0.103, 0.093] if sp else [0.609, 0.446, 0.71, 0.538])[i]
        if not stage:
            h *= 0.72
        if pod and sp:
            h = -0.059 if i == 0 else -0.115
        q = V((x, h, z))
        d = unit(Y + rad(1.31 + i * 1.74) * (0.93 if pod else U(0.15, 0.38)))
        tip = stalk(q, e, 0.0045 if sp else 0.0061, pod and sp)
        if pod:
            if sp:
                d = tip
            with study("fruitStudy", unit(d * 0.77 + rad(0.64))):
                meta["fruitCount"] += 1
                if sp:
                    lilyberry(q, d, 0.018 + 0.002 * i)
                else:
                    receptacle(q, d, 1, True)
        else:
            bloom(q, d, (0.685 if sp else 1.0) * U(0.91, 1.14), bud)


def waterleaf(p, e, age, senescent):
    angle = math.atan2(e.z, e.x)
    elev = U(0.62, 1.16)
    d = unit(e + Y * elev)
    side = unit(Y.cross(d))
    up = d.cross(side)
    size = U(0.051, 0.091) * (0.72 if age > 0.77 else 1)
    q = p + d * size * 0.225
    c = choose(
        ["18492b", "307337", "65a030", "b4c640"], 0.21 + age * 0.61 + U(-0.1, 0.13)
    )
    if senescent:
        c = mix(c, col("bd6b21"), 0.69)
    with study("leafStudy", unit(up + Y * 0.62 + side * 0.14)):
        tube(T, [p, q + d * 0.0012], [0.00135, 0.00088], col("8da238"))
        skew = U(-0.16, 0.16)
        curl = U(0.19, 0.56)

        def shape(option):
            a, r, k = option
            axis = unit(rad(angle + a) + Y * (elev + r))
            side = unit(Y.cross(axis))
            up = axis.cross(side)

            def at(t, x):
                w = 0.009 + sin(pi * t**1.33) ** 0.655
                return q + size * k * (
                    t * axis
                    + side * (0.209 * w * x + 0.045 * sin(pi * t))
                    + up
                    * (
                        0.053 * w * x * x
                        + skew * x * w * 0.37
                        - curl * t * t
                        + 0.009 * sin(18 * t) * x * x
                    )
                )

            return at

        at = blade_fit(
            shape, [(steps(22), 6), (steps(11), 4), (steps(6), 2)], options()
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
    l = [0.014, 0.019, 0.036][kind] * U(0.78, 1.18)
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
                0.989 if kind == 1 else U(0.31, 0.81),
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
                            mix(q, p, t) + h * 0.00291 * (0.552 + 0.469 * sin(t * 2.38))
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
    meta.update(nodeCount=0, floats=0, emergent=0, rootSites=[])

    def runner(p, a, n, length, sidebranch=False):
        phase = U(0, tau)
        # The fork is owned only by the parent. Each daughter begins with an internode.
        for j in range(1, n + 1):
            t = j / n
            ang = a + sin(phase + t * 5.115) * 0.64
            e = rad(ang)
            h = unit(Y.cross(e) * (-1) ** j + e * 0.19)
            q = (
                p
                + e * length * U(0.81, 1.17)
                + Y
                * (U(-0.0048, -0.0027) + 0.022 * max(0, (t - 0.774) / 0.226) ** 2 - p.y)
            )
            with (
                study("nodeStudy", unit(Y * 0.66 + h * 0.47 + e)) if j == 2 else blank()
            ):
                r = 0.0045 - 0.0024 * t
                cord(
                    T,
                    p,
                    q,
                    Y * U(0.0007, 0.0041) + h * 0.002,
                    r * 1.09,
                    r,
                    choose(["8e3927", "b37431", "84ac36"], t),
                    N(10, 6, 3),
                )
                p = q
                ball(T, p, e, r * 1.22, r * 1.16, col("987335"))
                meta["nodeCount"] += 1
                if t < 0.8:
                    with study("rootStudy", unit(e + Y * 0.36)):
                        meta["rootSites"].append(list(p))
                        roots(p, U(0.034, 0.064), int(U(3, 10)))
                        num = int(U(2, 6))
                        for k in range(num):
                            theta = tau * k / num + ang + 0.347
                            v = rad(theta)
                            tip = p + v * U(0.007, 0.016)
                            tip.y = U(0.0012, 0.0061)
                            ts = steps(N(11, 7, 4))
                            size = U(0.0022, 0.00399)
                            tube(
                                R,
                                [bow(p, tip, v * 0.0025 - Y * 0.001, t) for t in ts],
                                [
                                    size * (0.045 + 0.94 * sin(pi * t**1.28) ** 0.54)
                                    for t in ts
                                ],
                                [
                                    mix(col("b49965"), col("fff4dc"), min(1, t * 2.18))
                                    for t in ts
                                ],
                                N(11, 7, 4),
                            )
                            meta["floats"] += 1
                            meta["emergent"] += int(tip.y > 0 and tip.y > p.y)
                waterleaf(p, h, t, stage == 2 and t < 0.31 and j % 2 == 1)
                if j == n:
                    bud = unit(e + Y * 1.66 - h * 0.47)
                    ball(
                        T,
                        p + bud * 0.006,
                        bud,
                        0.008,
                        0.0017,
                        green(0.71),
                        N(10, 7, 4),
                        N(7, 5, 3),
                    )
                elif j > 1 and (j == n - 1 or stage and (j % 3 or not sidebranch)):
                    kind = (
                        0
                        if j == n - 1 or not stage
                        else 2 if stage == 2 and t < 0.69 else 1
                    )
                    d = unit(Y * 1.49 + e * 0.23 + h * 0.71)
                    q = p + d * U(0.026, 0.047)
                    cord(
                        T, p, q, h * 0.002, 0.00129, 0.00102, col("939438"), N(7, 4, 2)
                    )
                    waterbloom(q, d, kind)
            if not sidebranch and stage and j in [2, 5] and j < n - 2:
                runner(p, a + (-1) ** (j + 1) * 1.22, 3 + stage, 0.049, True)

    zero = -Y * 0.006
    runner(zero, 0.213, [5, 8, 10][stage], 0.055)
    runner(zero, 3.53, [3, 6, 7][stage], 0.049, True)
    if stage:
        runner(zero, -1.57, 5 + stage, 0.051, True)
    assert len(set(map(tuple, meta["rootSites"]))) == len(meta["rootSites"])
    assert meta["floats"] == meta["emergent"]


def grassleaf(p, e, axis, size, width, tone, lean, fall, detail=False, rolled=False):
    angle = math.atan2(e.z, e.x)
    phase = U(0, tau)
    twist = U(-0.97, 0.97)
    swing = U(-0.16, 0.16)

    def shape(item):
        turn, lift, factor = item
        h = rad(angle + turn)
        h = unit(h - axis * axis.dot(h))
        side = unit(axis.cross(h))
        a0 = max(0.137, lean - lift)
        drop = max(0.16, fall - lift * 0.46)

        def at(t, x):
            a = a0 + t * drop
            center = p + size * factor * (
                (axis * (sin(a) - sin(a0)) + h * (cos(a0) - cos(a))) / drop
                + side * swing * t * t
            )
            tangent = unit(axis * cos(a) + h * sin(a) + side * 2 * swing * t)
            across = unit(side - tangent * tangent.dot(side))
            up = tangent.cross(across)
            rot = twist * t + 0.086 * sin(phase + t * 8)
            u = across * cos(rot) + up * sin(rot)
            v = up * cos(rot) - across * sin(rot)
            profile = (
                (0.7 + 0.30 * sin(t * pi) ** 0.63) * (1 - t**12) ** 0.4
                if sp == 4
                else (0.776 + 0.33 * sin(pi * t)) * (1 - t**1.63) ** 0.93
            )
            w = (
                width
                * sqrt(factor)
                * (0.006 + profile)
                * (0.037 + 0.963 * (1 - exp(-t * 12)))
            )
            fold = 0.33 if sp != 5 else 0.62
            z = (
                fold * abs(x)
                + 0.165 * x * x
                + 0.079 * x * sin(t * 18 + phase)
                + 0.049 * sin(t * 43) * x * x
            )
            wrap = 0.81 - 0.43 * t if rolled else 0.81 * exp(-t * 14)
            return center + w * (
                u * mix(x, 0.38 * sin(x * 2.64), wrap)
                + v * mix(z, 0.38 * (1 - cos(x * 2.64)), wrap)
            )

        return at

    def ts(n):
        return (
            [t * 0.93 for t in steps(n)] + [0.981, 0.997, 1.0] if sp == 4 else steps(n)
        )

    levels = [(ts(26), 8), (ts(13), 4), (ts(7), 2)]
    at = blade_fit(shape, levels, options())
    c = choose(["123825", "245931", "548735", "85ae39", "bed064"], tone)
    if sp == 5:
        c = mix(c, col("104a35"), 0.19)
    old = stage == 2 and U(0, 1) < 0.23 and not rolled
    if old:
        c = mix(c, col("be8b38"), 0.51)
    rib = mix(c, col("e7ea98"), 0.53)
    with (
        study("leafStudy", unit(Y * 0.87 + Y.cross(e) * 0.55 - e * 0.63))
        if detail
        else blank()
    ):
        rows = []
        ts0, k = levels[lod]
        for t in ts0:
            cc = mix(
                c, dry(0.78), max(0, t - 0.68) * 2.77 if old else max(0, t - 0.95) * 4
            )
            row = []
            for v in steps(k):
                x = 2 * v - 1
                tip = at(t, x)
                row.append(
                    (
                        tip,
                        mix(cc, rib, 0.68 if x == 0 else 0.11 * abs(x))
                        * (0.802 + 0.236 * t + 0.05 * cos(t * 18 + x + phase)),
                    )
                )
            rows.append(row)
        strip(L, rows, 0)
        if not lod:
            for x in [-0.74, 0.74]:
                strip(
                    VN,
                    [
                        [(at(t, x + dx), mix(c, rib, 0.27)) for dx in [-0.013, 0.013]]
                        for t in ts0
                    ],
                    0,
                )
    return at


def sheath(p, d, e, l, r, tint):
    # A wrapped blade base with free overlapping margins. The upper collar flares
    # toward the leaf. Lower portions merge into the culm.
    h = unit(e - d * d.dot(e))
    v = d.cross(h)
    rows = []
    for t in steps(N(10, 5, 3)):
        row = []
        for s in steps(N(13, 7, 4)):
            a = (2 * s - 1) * (3.28 - 0.71 * t * t)
            w = r * (0.885 + 0.322 * t + 0.14 * sin(pi * t))
            axis = p + d * l * (t - 0.84)
            pt = axis + w * (
                h * (cos(a) + 0.33 * t * t) + v * sin(a) * (0.66 if sp == 3 else 0.84)
            )
            row.append((pt, green(tint + 0.18 * t + 0.14 * abs(2 * s - 1) ** 7)))
        rows.append(row)
    strip(T, rows, 0)
    if sp in (3, 4) and not lod:
        for i in range(8):
            s = rows[-1][2 + i][0]
            filament(T, s, s + d * 0.00193 + h * 0.00067, 0.000077, col("efda9f"))


def glume(p, d, side, l, w, c, tag, awn=0):
    meta["glumes"] += 1
    # All florets use the same folded hulls, keel and grain, regardless of camera.
    side = unit(side - d * d.dot(side))
    normal = d.cross(side)
    k = N(6, 2, 2)
    n = N(7, 3, 2)
    drift = sin(p.x * 1824 + d.z * 57 + p.y * 1398)
    l *= 1 + 0.119 * drift
    for sign in [-1, 1]:
        rows = []
        for t in steps(n):
            curve = 0.019 + sin(pi * t**0.897) ** 0.71
            row = []
            for j in range(k + 1):
                x = j * 2 / k - 1
                depth = (1 - 0.981 * abs(x) ** 1.63 + 0.064 * cos(x * pi * 3)) * curve
                pt = (
                    p
                    + d * t * l * (0.913 + 0.087 * sign)
                    + w
                    * (side * x * curve + normal * (sign * depth * 0.667 + 0.21 * t))
                )
                cc = mix(
                    c,
                    dry(0.94),
                    0.12
                    + 0.23 * t * t
                    + 0.22 * abs(x) ** 6
                    + 0.097 * cos(x * tau) ** 4,
                )
                row.append((pt, cc * (0.74 + 0.35 * t + 0.046 * drift)))
            rows.append(row)
        strip(tag, rows, 0)
    if not lod:
        ball(
            tag, p + d * l * 0.527, d, l * 0.396, w * 0.58, mix(c, dry(0.8), 0.35), 5, 3
        )
        if tag == B and drift > 0.553:
            for j in range(2):
                h = side * (-1) ** j + normal * 0.3
                tip = p + d * l * (0.65 + 0.165 * j) + h * w * 1.44
                filament(tag, p + d * 0.48 * l, tip, w * 0.085, col("efce81"))
                ball(
                    tag,
                    tip,
                    unit(h + d * 0.51),
                    l * 0.111,
                    w * 0.159,
                    col("e4ac29"),
                    6,
                    4,
                )
    if awn and lod != 2:
        base = p + d * l * 0.882 + normal * w * 0.494
        cord(
            tag,
            base,
            base + unit(d + normal * 0.219) * awn,
            normal * w * 0.32,
            w * 0.09,
            w * 0.011,
            mix(c, dry(0.94), 0.48),
            N(4, 2, 2),
            N(4, 3, 3),
        )


def spike(p, e, length, ripe, idx):
    tag = F if ripe else B
    side = unit(Y.cross(e))
    up = unit(e.cross(side))
    bend = length * (-Y * U(0.016, 0.091) + side * U(-0.061, 0.062))

    def at(t):
        return p + length * t * e + bend * t * t

    r = [0.00078, 0.00038, 0.00047][sp - 3]
    tint = dry(0.53) if ripe else green(0.54)
    tube(
        tag,
        [at(t) for t in steps(N(13, 7, 4))],
        [r * (1 - 0.83 * t) for t in steps(N(13, 7, 4))],
        tint,
        N(6, 4, 3),
    )
    count = max(7, int(length * U(0.85, 1.09) / [0.00255, 0.00258, 0.00174][sp - 3]))
    for j in range(count):
        t = (j + U(0.12, 0.69)) / count * 0.97
        a = at(t)
        h = unit(e + bend * 2 * t / length)
        s = (-1) ** j
        tone = U(0.18, 0.72) + t * 0.21
        color = choose(
            ["794429", "a57438", "e5bf6d"] if ripe else ["51712a", "90a643", "c9d270"],
            tone,
        )
        with (
            study("grainStudy", unit(up * 0.74 + side * 0.42 - h * 0.25))
            if j == count // 2
            else blank()
        ):
            if sp == 3:
                v = unit(
                    h * U(0.69, 0.92) + side * s * U(0.25, 0.56) - up * U(0.48, 0.87)
                )
                m = int(U(2.48, 4.63))
                for k in range(m if lod == 0 else N(m, 2, 1)):
                    q = a + v * 0.00079 * k
                    glume(
                        q,
                        unit(v + side * s * 0.21 * (-1) ** k),
                        side,
                        N(0.00249, 0.00342, 0.0042),
                        0.00091,
                        color,
                        tag,
                    )
            elif sp == 4:
                glume(
                    a,
                    unit(h + side * s * U(0.225, 0.372) - up * 0.31),
                    side,
                    0.00348,
                    0.00078,
                    color,
                    tag,
                )
            else:
                color = choose(
                    (
                        ["542237", "883325", "b55d31", "c69b57"]
                        if not ripe
                        else ["4b251c", "724129", "b8783a"]
                    ),
                    tone,
                )
                glume(
                    a,
                    unit(h + side * s * U(0.37, 0.71)),
                    side,
                    0.00327,
                    0.00116,
                    color,
                    tag,
                )


def panicle(p, d, length, ripe, seed):
    tag = F if ripe else B
    h = rad(seed + U(-0.52, 0.52))
    load = U(0.49, 0.87) if ripe else U(0.18, 0.38)

    def at(t):
        return p + length * (
            d * t
            + h * t * t * (load + 0.082)
            - Y * t**3 * load * 0.82
            + Y.cross(h) * sin(t * 4) * 0.063
        )

    ng = N(19, 12, 6)
    tube(
        tag,
        [at(t) for t in steps(ng)],
        [0.00148 * (1 - 0.855 * t) for t in steps(ng)],
        dry(0.47) if ripe else green(0.42),
        N(8, 5, 3),
    )
    n = int(U(11.6, 19.6))
    meta["panicles"].append(n)
    for j in range(n):
        t = (j + U(0.0, 0.55)) / n
        i = int(ng * t)
        q = mix(at(i / ng), at((i + 1) / ng), ng * t - i)
        a = unit(at((i + 1) / ng) - at(i / ng))
        b = plane(a, seed + j * 2.4 + U(-0.59, 0.58))
        v = unit(a * (0.66 + 0.56 * t) + b * U(0.24, 0.68) - Y * load * 0.23)
        s = unit(v.cross(b))
        l = length * (0.427 - 0.289 * t) * U(0.64, 1.19)
        count = max(4, int(l / U(0.00222, 0.00324)))
        bend = l * (b * 0.047 - Y * load * 0.137)
        cord(
            tag,
            q,
            q + v * l,
            bend,
            0.00075,
            0.00025,
            green(0.48) if not ripe else dry(0.62),
            8,
        )
        for k in range(count):
            x = (k + U(0.23, 0.71)) / count
            base = bow(q, q + v * l, bend, x)
            with (
                study("grainStudy", unit(b * 0.77 + s * 0.37))
                if k == count // 2
                else blank()
            ):
                for z in range(1 + int(U(0, 1) < 0.75) + int(U(0, 1) < 0.19)):
                    e = unit(
                        v + s * (-1) ** (k + z) * U(0.19, 0.67) + b * U(-0.22, 0.46)
                    )
                    color = choose(
                        (
                            ["6b3828", "a76d30", "d9af5c"]
                            if ripe
                            else ["5f2145", "95485a", "6b862e", "97ba48"]
                        ),
                        U(0.12, 0.81) + 0.117 * sin(j * 1.3),
                    )
                    glume(
                        base,
                        e,
                        s,
                        U(0.0041, 0.0058),
                        U(0.0011, 0.00176),
                        color,
                        tag,
                        U(0.002, 0.009) if U(0, 1) < 0.53 else 0,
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
            panicle(p, d, 0.151 * sz, ripe, number * 2.69)
            return
        n = (
            int(U(4.6, 7.9))
            if sp == 3
            else 2 + int(U(0, 1) < 0.38) if sp == 4 else int(U(4.3, 7.7))
        )
        meta["panicles"].append(n)
        for j in range(n):
            a = number * 2.41 + tau * j / n + U(-0.35, 0.35)
            e = rad(a)
            q = p
            if sp == 5:
                if j < 3:
                    grassleaf(
                        p - d * (0.0028 + j * 0.0033),
                        rad(tau * j / 3 + number),
                        d,
                        sz * [0.12, 0.091, 0.058][j],
                        0.0031,
                        0.435,
                        0.74,
                        0.84,
                    )
                if j:
                    q = p + unit(e + Y * U(0.51, 1.93)) * U(0.026, 0.068) * sz
                    cord(tag, p, q, e * 0.002, 0.00053, 0.00031, green(0.39), 5)
                for k in range(int(U(3.7, 8.31))):
                    v = unit(rad(k * 2.40 + a) + Y * U(0.18, 1.39))
                    spike(q, v, U(0.011, 0.024) * sz, ripe, k)
            else:
                if j == n - 1 and (sp == 3 or n == 3):
                    q = p - d * U(0.008, 0.019)
                v = unit(e + Y * (U(0.47, 1.5) if sp == 3 else U(1.07, 1.87)))
                spike(q, v, U(0.055, 0.088) * sz, ripe, j)


def spreading(origin, size):
    # Generate independent lateral runners, ramified only at rooted nodes.
    sites = []

    def path(p, a, count, depth):
        for j in range(count):
            a += U(-0.635, 0.635)
            e = rad(a)
            q = p + size * e * U(0.028, 0.06)
            rooted = j == 0 or j < count - 1 and U(0, 1) < 0.78
            q.y = U(0.0001, 0.0015) if rooted else U(0.002, 0.008)
            with study("nodeStudy", unit(rad(a + 1.56) + Y * 0.67)):
                cord(
                    T,
                    p,
                    q,
                    Y * U(0.001, 0.006) + Y.cross(e) * 0.003,
                    0.00183,
                    0.00146,
                    col("99773d") if stage == 2 else green(0.38),
                    N(8, 5, 3),
                )
                ball(T, q, e, 0.0036, 0.00233, col("9a803a"))
                if rooted:
                    roots(q, U(0.018, 0.046), int(U(3, 9)))
                meta["nodeCount"] += 1
            sites.append((q, a))
            if (
                depth == 0
                and stage
                and rooted
                and j != count - 1
                and (j == 1 or U(0, 1) < 0.4)
            ):
                path(q, a + (-1) ** j * U(0.77, 1.53), int(U(2.1, 4.6)), 1)
            p = q

    for i, a in enumerate([0.64, 3.07, -1.31, 1.95, -0.38][: stage + 3]):
        path(origin, a, [3, 5, 6][stage] - (i % 3), 0)
    return sites


def underground(origin, size):
    sites = [(origin, U(0, tau))]
    with study("rootStudy", unit(Y * 0.67 + rad(0.8))):
        roots(origin, 0.063, 12)
        for j in range([2, 4, 5][stage]):
            a = j * 2.4 + U(-0.48, 0.42)
            q = origin
            count = int(U(1, 2.3 + stage))
            for k in range(count):
                a += U(-0.76, 0.76)
                e = rad(a)
                end = q + e * U(0.025, 0.072) - Y * U(0.009, 0.026)
                u = unit(end - q)
                cord(
                    R, q, end, -Y * 0.007, 0.00124, 0.00108, col("88633b"), N(10, 6, 3)
                )
                if k == count - 1 or U(0, 1) < 0.67:
                    r = U(0.0031, 0.00694)
                    l = U(0.0075, 0.015)
                    c = choose(
                        ["402218", "7f4630", "ab7c45"], U(0.01, 0.96) if stage else 0.88
                    )
                    ball(R, end, u, l, r, c, N(12, 8, 5), N(10, 6, 4), 0.12)
                    for f in [-0.53, -0.08, 0.44]:
                        ball(
                            R,
                            end + u * l * f,
                            u,
                            l * 0.08,
                            r * sqrt(1 - f * f) * 1.037,
                            c * 0.77,
                        )
                roots(end, U(0.018, 0.038), int(U(2, 7)))
                if k == count - 1 or U(0, 1) < 0.36:
                    tip = end + e * U(0.002, 0.026)
                    tip.y = 0.00046
                    cord(R, end, tip, e * 0.005, 0.00159, 0.0038, col("ab764b"))
                    sites.append((tip, a + U(-1.0, 1.0)))
                q = end
    return sites


def field():
    origin = Y * 0.00048
    size = [0.687, 1.0, 1.084][stage]
    meta.update(nodeCount=0, tillers=[], panicles=[], glumes=0)
    if sp == 5:
        sites = underground(origin, size)
    else:
        with study("rootStudy", unit(rad(1.03) + Y * 0.31)):
            roots(origin, [0.079, 0.049, 0, 0.115][sp - 3], 21)
        if sp == 4:
            sites = spreading(origin, size)
        else:
            sites = []
            for j in range(([7, 13, 16] if sp == 3 else [6, 12, 14])[stage]):
                a = j * 2.398 + U(-0.27, 0.27)
                p = rad(a) * (0.004 + 0.0021 * j + U(0.0, 0.006)) * size + Y * 0.0026
                cord(R, origin, p, -Y * 0.005, 0.0027, 0.00182, col("916834"), 5)
                roots(p, 0.027, int(U(3, 6)))
                sites.append((p, a))
    order = list(range(len(sites)))
    random.Random(1398 + stage * 35 + sp).shuffle(order)
    bearing = (
        order[: min(len(sites) - 1, ([5, 4, 4, 5][sp - 3] + stage - 1))]
        if stage
        else []
    )
    for j, (p, a) in enumerate(sites):
        e = rad(a)
        side = Y.cross(e)
        flowering = j in bearing
        old = stage == 2 and j != bearing[-1]
        h = [0.319, 0.193, 0.346, 0.726][sp - 3] * size * U(0.78, 1.2)
        if not flowering:
            h *= U(0.116, 0.225) if sp != 5 else 0.113
        slant = U(0.141, 0.59) if sp != 5 else U(0.125, 0.49)
        axis = unit(Y + e * slant)
        re = [0.00243, 0.00146, 0.00213, 0.00382][sp - 3] * size * U(0.83, 1.18)

        def at(t):
            return p + h * (
                axis * t + side * 0.041 * sin(pi * t) + e * 0.114 * sin(pi * t) * t
            )

        d = unit(at(1) - at(0.95))
        top = at(1)
        count = int(U(4, 7.63)) if sp != 4 else int(U(3, 5.8))
        if sp == 5:
            count = int(U(5, 8.4))
        if not flowering:
            count = max(3, count - 1)
        tipfrac = min(0.82, 1 - 0.022 / h) if flowering else 0.835
        levels = sorted(
            (0.077 + (k + U(-0.139, 0.139)) * ((tipfrac - 0.123) / max(1, count - 1)))
            for k in range(count)
        )
        if sp == 5:
            levels = [(0.0031 + 0.0036 * k) / h for k in range(count)]
        levels = [min(0.823, t) for t in levels]
        ts = sorted(set([0] + levels + [t / 12 for t in range(1, 11)]))
        path = [at(t) for t in ts] + [top - d * min(0.021, h * 0.103), top]
        stemStart = len(M[T].f)
        tube(
            T,
            path,
            [re * mix(1, 0.445, t) for t in ts + [0.91, 1]],
            green(U(0.32, 0.59)),
            3 if sp == 5 else N(9, 6, 4),
        )
        meta["tillers"].append([list(top), count, "head" if flowering else "rolled"])
        ball(T, p, Y, re * 2.31, re * 1.23, col("846235") if sp == 5 else green(0.18))
        for k, t in enumerate(levels):
            pt = at(t)
            dir0 = unit(at(t + 0.01) - at(t - 0.01))
            az = a + pi * k * (2 / 3 if sp == 5 else 1) + U(-0.26, 0.26)
            ll = (
                [0.178, 0.098, 0.239, 0.324][sp - 3]
                * size
                * U(0.67, 1.25)
                * (1 - 0.23 * k / count)
            )
            if flowering and k == count - 1 and sp == 6:
                ll *= 0.62
            w = [0.0054, 0.008, 0.0042, 0.0098][sp - 3] * U(0.76, 1.18)
            if sp != 5:
                with (
                    study("nodeStudy", unit(rad(az + 0.94) + Y * 0.17))
                    if j == 0 and k == 2 and sp != 4
                    else blank()
                ):
                    sheath(
                        pt,
                        dir0,
                        rad(az),
                        min(0.032, h * 0.166),
                        re * (1 - 0.53 * t),
                        U(0.24, 0.43),
                    )
                    meta["nodeCount"] += 1
            bladeStart = len(M[L].f)
            grassleaf(
                pt,
                rad(az),
                dir0,
                ll,
                w,
                U(0.18, 0.65) + 0.116 * k / count,
                U(0.27, 0.82) * (1 - 0.52 * k / count),
                U(0.54, 1.85) * (1 - 0.51 * k / count),
                j == 0 and k == 2,
            )
            if not lod and j == 0 and k == 2 and sp != 5:
                sample = meta["nodeStudy"]
                sample["ranges"][T] = [[stemStart * 3, (len(M[T].f) - stemStart) * 3]]
                sample["ranges"][L] = [[bladeStart * 3, (len(M[L].f) - bladeStart) * 3]]
                sample["point"] = [*pt, 0.037 if sp != 4 else 0.043]
                sample["az"] = pi / 2 - az + 1.26
                sample["el"] = 0.22
        if flowering:
            head(top, d, old, j, size * U(0.86, 1.14))
        else:
            # Close a vegetative culm inside the tapered rolled central blade.
            q = top - d * min(0.0018, h * 0.029)
            ball(T, q, d, re * 0.829, re * 0.551, green(0.52))
            grassleaf(
                q,
                rad(a + 2.14),
                d,
                [0.101, 0.06, 0.155, 0.176][sp - 3] * size * U(0.68, 1.28),
                re * 1.6,
                0.683,
                0.093,
                U(0.25, 0.78),
                False,
                True,
            )


def run(s, age):
    global lod, meta, M, stage, sp, U, tex
    global fits, choices, planning, proposals, plannedPads, plannedStalks, routes
    fits = []
    sets = []
    plan = []
    stage = age
    sp = s
    tex = atlas()
    proposals = []
    for passnum in ([-3, -2, -1, 0, 1, 2] if sp < 2 else [-1, 0, 1, 2]):
        planning = passnum < 0
        lod = passnum % 3
        plannedPads = []
        plannedStalks = []
        routes = iter(plan)
        choices = iter(fits)
        M = defaultdict(Part)
        U = random.Random(57231 + sp * 73 + stage * 241).uniform
        meta = dict(bloomCount=0, fruitCount=0, budCount=0, revision=2, lod=lod)
        name = names[sp] + "-" + ["non", "no", "gia"][stage]
        if sp < 2:
            pond()
        elif sp == 2:
            creeper()
        else:
            field()
        if planning:
            if sp < 2:
                sets.append(plannedPads)
                if passnum == -1:
                    plan = route_stalks(sets, plannedStalks)
            fits = solve(proposals) if proposals else []
            continue
        assert next(choices, None) is None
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
