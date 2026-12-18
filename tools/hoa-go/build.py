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


S, T, B, F, L, VN = "Trunk", "Twigs", "Blossoms", "Fruit", "Leaves", "Veins"
import fast_simplification as fs
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def ring(d, k, phase=0):
    u, v = frame(d)
    for i in range(k):
        a = phase + i * tau / k
        yield u * cos(a) + v * sin(a)


def ease(t):
    return t * t * (3 - 2 * t)


def smooth_path(controls, n):
    # Interpolating Hermite spline. Tangents follow neighbouring internodes.
    result = []
    for j in range(n + 1):
        w = j * (len(controls) - 1) / n
        i = min(int(w), len(controls) - 2)
        t = w - i
        a, b = controls[i : i + 2]
        u = (b - controls[i - 1]) * 0.5 if i else b - a
        v = (controls[i + 2] - a) * 0.5 if i + 2 < len(controls) else b - a
        result.append(mix(a, b, ease(t)) + t * (1 - t) * ((1 - t) * u - t * v))
    return result


class Limb:
    def __init__(self, path, radius, end, rank, parent=None, node=None, dead=False):
        self.p = path
        self.rank = rank
        self.dead = dead
        self.parent = parent
        self.node = node
        self.uid = len(branches)
        self.r = []
        n = len(path) - 1
        for j, q in enumerate(path):
            t = j / n
            v = mix(radius, end, 0.56 * t + 0.44 * ease(t))
            if rank == 0:
                v *= 1 + 0.465 * exp(-14 * t) + 0.112 * exp(-3 * t)
            elif rank > 0:
                v *= 1 + 0.056 * exp(-18 * t)
            self.r.append(v)
        if parent is not None and rank > 0:
            d = unit(path[1] - path[0])
            ratio = self.r[0] / parent.r[node]
            ang = math.degrees(math.acos(max(-1, min(1, d.dot(parent.tangent(node))))))
            assert ratio < 0.96 and ang < 89.99, (self.uid, ratio, ang)
            stats.append([rank, round(ratio, 4), round(ang, 2), int(dead)])
        branches.append(self)

    def tangent(self, i):
        return unit(self.p[min(i + 1, len(self.p) - 1)] - self.p[max(0, i - 1)])


def sweep(limb, raw):
    # Closed guide volumes, merged before export. No exposed caps at junctions.
    rank = limb.rank
    points = limb.p
    radii = limb.r
    if rank == 3 and not limb.dead:
        end = points[-1]
        axis = limb.tangent(len(points) - 1)
        r = radii[-1]
        points = points + [end + axis * r * 0.52, end + axis * r * 0.81]
        radii = radii + [r * 0.82, r * 0.32]
    k = 42 if rank == 0 else 18 if rank <= 1 else 12
    old = None
    start = len(raw.p)
    n = len(points) - 1
    for j, (center, r) in enumerate(zip(points, radii)):
        d = limb.tangent(min(j, len(limb.p) - 1))
        u = frame(d)[0] if old is None else unit(old - d * old.dot(d))
        v = d.cross(u)
        old = u
        for i in range(k):
            a = tau * i / k
            rough = 0.038 if not sp else [0.126, 0.078, 0.057, 0.027][max(0, rank)]
            ripple = (
                0.64 * sin(5 * a + j * 0.115 + limb.uid)
                + 0.36 * sin(8 * a - j * 0.16)
                + 0.17 * cos(17 * a + 0.096 * j)
            )
            distance = r * (1 + rough * ripple)
            if rank == 0:
                distance *= 1 + 0.184 * (0.5 + 0.5 * sin(7 * a + j * 0.21)) * exp(
                    -12 * j / n
                )
            raw.p.append(tuple(center + distance * (u * cos(a) + v * sin(a))))
    raw.join(start, len(points), k, True)
    for j in range(1, k - 1):
        p = start + n * k
        raw.f.extend([(start, start + j + 1, start + j), (p, p + j, p + j + 1)])


def weld(voxel):
    raw = Part()
    for b in branches:
        sweep(b, raw)
    m = bpy.data.meshes.new("Union")
    m.from_pydata(raw.p, [], raw.f)
    m.update()
    ob = bpy.data.objects.new("Union", m)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    m.remesh_voxel_size = voxel
    m.remesh_voxel_adaptivity = 0.0
    m.use_remesh_fix_poles = False
    m.use_remesh_preserve_volume = False
    bpy.ops.object.voxel_remesh()
    m = ob.data
    # Smooth the shoulder into the parent without erasing the distal tips.
    mod = ob.modifiers.new("Bark", "SMOOTH")
    mod.factor = 0.72
    mod.iterations = 3
    bpy.ops.object.modifier_apply(modifier=mod.name)
    m = ob.data
    p = np.empty(len(m.vertices) * 3, "f")
    m.vertices.foreach_get("co", p)
    m.calc_loop_triangles()
    f = np.empty(len(m.loop_triangles) * 3, np.int32)
    m.loop_triangles.foreach_get("vertices", f)
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.meshes.remove(m)
    return p.reshape(-1, 3), f.reshape(-1, 3)


def connected(p, f):
    f = f[np.all(np.diff(np.sort(f, axis=1), axis=1) > 0, axis=1)]
    graph = coo_matrix(
        (np.ones(f.size, dtype="B"), (f.ravel(), f[:, [1, 2, 0]].ravel())),
        shape=(len(p), len(p)),
    ).tocsr()
    count, idx = connected_components(graph, directed=False)
    if count == 1:
        return p, f
    keep = idx == np.bincount(idx).argmax()
    assert keep.sum() > 0.989 * len(p), (count, len(p) - keep.sum())
    return p[keep], (np.cumsum(keep, dtype=np.int32) - 1)[f[keep[f[:, 0]]]]


def simplify(p, f, target):
    if len(f) > target:
        p, f = fs.simplify(p, f, target_count=target, agg=6)
    return connected(p, f)


def bark(p, f, H):
    # Continuous colour and grooves on the unified surface. Project onto the local wood grain.
    centers = []
    attributes = []
    for limb in branches:
        age = limb.rank
        prev = None
        for i in range(len(limb.p) - 1):
            a, b = limb.p[i : i + 2]
            axis = unit(b - a)
            u = frame(axis)[0] if prev is None else unit(prev - axis * prev.dot(axis))
            prev = u
            steps = max(1, int((b - a).length / (H * 0.0032)))
            for j in range(steps):
                t = j / steps
                centers.append(tuple(mix(a, b, t)))
                attributes.append(
                    [
                        *axis,
                        *u,
                        (i + t) / (len(limb.p) - 1),
                        age,
                        limb.dead,
                        limb.uid,
                        mix(limb.r[i], limb.r[i + 1], t),
                    ]
                )
    c = np.asarray(centers)
    a = np.asarray(attributes)
    k = cKDTree(c).query(p)[1]
    ax = a[k, :3]
    u = a[k, 3:6]
    v = np.cross(ax, u)
    q = p - c[k]
    dot = lambda x, y: np.sum(x * y, axis=1)
    t, rank, dead, seed, r = a[k, 6:].T
    theta = np.arctan2(dot(q, v), dot(q, u))
    y = p[:, 1] / H
    x, z = p[:, 0] / H, p[:, 2] / H
    wood = col(["a39883", "75533d", "785d42", "7b6059"][sp])
    old = np.array(wood)[None, :]
    sprout = np.array(col(["92a354", "82602e", "799746", "917248"][sp]))
    new = np.where(
        (rank == 3) & (dead == 0), 0.23 + 0.67 * t, np.where(rank == 2, 0.18 * t, 0)
    )
    cc = old + (sprout - old) * new[:, None]
    grain = (
        theta * 15.0
        + 1.16 * np.sin(y * 24 + theta * 4)
        + 0.71 * np.sin(z * 152 + x * 66)
        + 0.31 * np.sin(y * 121)
    )
    crack = np.maximum(0, np.cos(grain)) ** 10
    ridge = np.sin(7 * theta + seed + 1.14 * np.sin(y * 21 + x * 16))
    fissure = 0.33 * ridge - 0.69 * crack + 0.18 * np.cos(2.3 * grain + theta)
    age = (
        np.clip(1.11 - 0.18 * rank, 0.35, 1.0)
        * (0.46 + 0.24 * stage)
        * (0.43 if sp == 0 else 1)
    )
    mottling = np.cos(93 * x + 7 * np.sin(y * 16)) * np.sin(196 * z - 79 * x + 37 * y)
    tint = (
        1.13
        - 0.209 * np.exp(-18 * np.maximum(0, y))
        + 0.072 * mottling
        + 0.37 * age * fissure
        - 0.12 * dead
    )
    # Shallow healed scars with broken rims, including staggered petiole marks on Plumeria.
    relief = age * fissure * 0.044
    for Lb, node, angle, scale in scars:
        a0 = Lb.p[node]
        w = Lb.r[node]
        mask = np.flatnonzero(np.sum((p - np.array(a0)) ** 2, axis=1) < (1.64 * w) ** 2)
        if not len(mask):
            continue
        tangent = Lb.tangent(node)
        u0, v0 = frame(tangent)
        out = np.array(u0 * cos(angle) + v0 * sin(angle))
        side = np.cross(np.array(tangent), out)
        d = p[mask] - np.array(a0)
        across = (d @ side) / (w * scale)
        along = (d @ np.array(tangent)) / (w * scale)
        if sp == 0 and Lb.rank == 3:
            along = 2.25 * along - 0.62 * across**2
        dist = np.sqrt(across**2 + along**2)
        halo = np.exp(-(((dist - 0.79) / 0.225) ** 2)) * (d @ out > 0)
        pit = np.exp(-((dist / 0.54) ** 2)) * (d @ out > 0)
        tint[mask] += 0.21 * halo - 0.36 * pit
        relief[mask] += 0.076 * halo - 0.084 * pit
    normal = np.zeros_like(p)
    tri = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    for j in range(3):
        np.add.at(normal, f[:, j], tri)
    normal /= np.maximum(np.linalg.norm(normal, axis=1)[:, None], 1.0e-12)
    p = p + normal * (r * relief)[:, None]
    cc *= tint[:, None]
    uv = np.stack(
        [
            0.249 + 0.167 * np.sin(1.7 * theta + y * 4 + x * 2),
            0.246 + 0.221 * np.sin(y * 5 + z * 1.8 + x * 1.1),
        ],
        axis=1,
    )
    return p, cc, uv


def make_skin(H, R, trunk):
    global skin, wood_info
    import time

    start = time.monotonic()
    smallest = min(min(limb.r) for limb in branches if limb.rank == 3)
    cell = H / (568 if sp == 0 else 861)
    print("Voxel", H, smallest, cell, len(branches), flush=True)
    p, f = weld(cell)
    print("union", len(f), round(time.monotonic() - start, 1), flush=True)
    budget = [82000, 147000, 173000][stage]
    p, f = simplify(p, f, budget)
    p, cc, uv = bark(p, f, H)
    # Distribute surface colour from the same continuous skin to both distance meshes.
    skin = [(p, f, cc, uv)]
    for scale in (0.42, 0.17):
        xyz, tri = simplify(p, f, int(budget * scale))
        ix = cKDTree(p).query(xyz)[1]
        skin.append((xyz, tri, cc[ix], uv[ix]))
    xyz = [b.p[-1] for b in branches if b.rank > 0]
    print(
        "wood",
        len(f),
        len(stats),
        len(xyz),
        round(time.monotonic() - start, 1),
        flush=True,
    )
    joint = next(b for b in branches if b.rank == 1)
    fork = next(b for b in branches if b.rank == 3 and b.node == len(b.parent.p) - 1)
    wood_info = dict(
        primarySites=len({b.node for b in branches if b.rank == 1}),
        measured=len(stats),
        rootCount=len([b for b in branches if b.rank < 0]),
        heightRef=H,
        counts=[len([b for b in branches if b.rank == i]) for i in (1, 2, 3)],
        maxRatio=max(a[1] for a in stats),
        maxAngle=max(a[2] for a in stats),
        joint=list(joint.p[0]),
        tip=list(fork.p[0]),
        root=list(trunk.p[3]),
        jointSpan=R * 8.4,
        tipSpan=fork.r[0] * 19,
        rootSpan=R * 7.8,
    )


def finish_skin(p, f, c, uv):
    # Decimation can fold two opposing triangles onto the same three vertices.
    # Cancel mirrored pairs and compact the indices before computing normals.
    _, ix, count = np.unique(
        np.sort(f, axis=1), axis=0, return_index=True, return_counts=True
    )
    f = f[np.sort(ix[count % 2 == 1])]
    graph = coo_matrix(
        (np.ones(f.size, dtype="B"), (f.ravel(), f[:, [1, 2, 0]].ravel())),
        shape=(len(p), len(p)),
    ).tocsr()
    _, idx = connected_components(graph, directed=False)
    keep = idx == np.bincount(idx).argmax()
    assert keep.sum() > 0.989 * len(p), (keep.sum(), len(p))
    f = (np.cumsum(keep, dtype=np.int32) - 1)[f[keep[f[:, 0]]]]
    return p[keep], f, c[keep], uv[keep]


def install_skin():
    p, f, c, uv = finish_skin(*skin[lod])
    m = M[S]
    m.p = p
    m.f = f
    m.c = c
    m.uv = uv
    meta["skeleton"] = wood_info
    if not lod:
        for name, key, az, el in [
            ("rootStudy", "root", 1.13, 0.335),
            ("jointStudy", "joint", 0.41, 0.17),
        ]:
            meta[name] = dict(
                ranges={S: [[0, len(f) * 3]]},
                az=az,
                el=el,
                point=[*wood_info[key], wood_info[key + "Span"]],
            )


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


def lateral(parent, node, rank, aim, span, ratio, taper, bow, sway, dead=False):
    q = parent.p[node]
    axis = parent.tangent(node)
    aim = unit(aim)
    # Bias continuations towards the parent tangent. A side bud starts on a wider arc.
    cont = node == len(parent.p) - 1
    side = unit(aim - axis * axis.dot(aim))
    theta = math.acos(max(-1, min(1, aim.dot(axis))))
    theta = min(theta * (0.89 if rank == 1 else 0.78), 0.55 if cont else 1.29)
    launch = unit(axis * cos(theta) + side * sin(theta))
    if not cont and theta < 0.55:
        launch = unit(axis * 0.777 + side * 0.64)
    side = unit(Y.cross(aim))
    r = parent.r[node] * ratio
    minima = [0, 0.0055, 0.00334, 0.00167]
    minimum = branches[0].p[-1].y * minima[rank] / [0.451, 0.563, 0.635, 0.609][sp]
    if not dead:
        r = min(parent.r[node] * 0.86, max(r, minimum * 1.16))
        taper = min(0.924, max(taper, minimum / r))
    # Project the launch section clear of the parent before drooping.
    direction = unit(launch * 0.43 + aim * 0.57)
    a0 = q + launch * span * 0.205
    a1 = a0 + span * (direction * 0.34 + side * sway * 0.68 + Y * bow * 0.37)
    a2 = a1 + span * (aim * 0.252 + side * sway * 0.32 + Y * bow * 0.5)
    a3 = a2 + span * (
        aim * 0.194
        - side * sway * 0.46
        + Y * (bow * 0.16 + ((0.065 if rank != 3 else 0.123) if not dead else 0))
    )
    path = smooth_path([q, a0, a1, a2, a3], [0, 24, 17, 15][rank])
    return Limb(path, r, r * taper, rank, parent, node, dead)


def grow():
    global branches, scars, stats
    branches = []
    scars = []
    stats = []
    H = [
        [1.29, 2.95, 3.95],
        [1.82, 3.92, 5.02],
        [2.36, 5.02, 6.14],
        [2.12, 4.65, 5.68],
    ][sp][stage]
    R = H * [0.046, 0.041, 0.0275, 0.029][sp] * [0.89, 1, 1.26][stage]
    Rng = random.Random(60218 + sp * 31 + stage * 803)
    Vary = Rng.uniform
    angle = Vary(0, tau)
    lean = rad(angle)
    side = Y.cross(lean)
    rise = [0.451, 0.563, 0.635, 0.609][sp] * H
    bend = [0.063, 0.099, 0.033, 0.056][sp] * [0.68, 0.94, 1.33][stage]
    axis = [
        Y * rise * t
        + H
        * bend
        * (
            lean * (0.68 * t * t + 0.41 * sin(6 * t) * t)
            + side * (0.24 * sin(t * 8) + t * Vary(-0.19, 0.16))
        )
        for t in [0, 0.092, 0.26, 0.46, 0.61, 0.8, 1]
    ]
    trunk = Limb(smooth_path(axis, 68), R, R * [0.514, 0.396, 0.333, 0.409][sp], 0)
    # Buttresses start at different heights. Root tips turn below grade.
    number = [4, 6, 7][stage] + (sp == 1)
    for j in range(number):
        a = angle + tau * (j + Vary(-0.24, 0.24)) / number
        e = rad(a)
        s = Y.cross(e)
        base = trunk.p[Rng.randint(2, 6)]
        extent = R * Vary(1.69, 3.26) * (1.38 if sp == 1 else 1)
        curve = Vary(-0.89, 0.94)
        controls = [
            base,
            base * 0.4 + e * R * 0.78 + Y * R * 0.14,
            e * extent * 0.58 + s * R * curve * 0.39 + Y * R * Vary(-0.092, 0.07),
            e * extent * 0.88 + s * R * curve - Y * R * 0.24,
            e * extent + s * R * curve * 0.66 - Y * R * 0.57,
        ]
        root = Limb(smooth_path(controls, 19), R * Vary(0.43, 0.75), R * 0.112, -1)
        if stage and Rng.random() < 0.56:
            p = root.p[10]
            h = unit(e + s * Vary(0.74, 1.51) * (-1) ** j)
            Limb(
                smooth_path(
                    [
                        p,
                        p + h * R * 0.51 - Y * R * 0.07,
                        p + h * R + e * R * 0.39 - Y * R * 0.24,
                        p + h * R * 1.22 - Y * R * 0.55,
                    ],
                    11,
                ),
                R * 0.219,
                R * 0.063,
                -1,
            )
    if stage:
        for j in range(2 + stage * 3):
            scars.append((trunk, Rng.randint(9, 53), Vary(0, tau), Vary(0.18, 0.43)))
    count = [[4, 6, 7], [5, 8, 9], [5, 9, 10], [4, 7, 9]][sp][stage]
    low = [29, 28, 32, 32][sp]
    jxs = [
        round(mix(low, 68, (j + Vary(-0.17, 0.17)) / (count - 1)))
        for j in range(count - 1)
    ] + [68]
    assert len(set(jxs)) == count
    index = 0
    for i, j0 in enumerate(jxs):
        fraction = i / (count - 1)
        top = i == count - 1
        a = angle + 2.4 * i + Vary(-0.38, 0.38)
        w = [0.416, 0.445, 0.374, 0.387][sp]
        length = H * w * Vary(0.78, 1.13) * (1 - 0.145 * fraction)
        aspect = [0.21, 0.116, 0.158, 0.266][sp] + fraction**2.15 * [
            0.56,
            0.82,
            0.97,
            0.81,
        ][sp]
        droop = Vary(-0.11, 0.046) if sp in (1, 2) else Vary(-0.067, 0.059)
        if top:
            length = H * [0.29, 0.266, 0.208, 0.261][sp]
        whole = lateral(
            trunk,
            j0,
            1,
            rad(a) + Y * aspect,
            length,
            Vary(0.51, 0.68) if not top else 0.856,
            Vary(0.572, 0.689),
            droop,
            Vary(-0.169, 0.165),
        )
        if stage == 2 and i % 3 == 0:
            side = lateral(
                whole,
                9,
                2,
                rad(a - 1.62) + Y * 0.18,
                length * 0.22,
                0.32,
                0.36,
                -0.16,
                0.077,
                True,
            )
            scars.append((whole, 10, a + 0.33, 0.31))
        forks = (
            Rng.randint(*([(2, 4), (3, 5), (3, 6), (3, 5)][sp]))
            if stage
            else Rng.randint(2, 3)
        )
        nodes = [
            round(mix(7, 21, (k + Vary(-0.18, 0.18)) / max(1, forks - 2)))
            for k in range(forks - 1)
        ] + [24]
        for l, node in enumerate(nodes):
            b = a + ((-1) ** l * Vary(0.72, 1.71) if node < 24 else Vary(-0.36, 0.45))
            slope = Vary(0.16, 0.74) + 0.18 * fraction
            if sp == 1 and fraction < 0.56:
                slope -= 0.35
            if sp == 0:
                slope -= 0.03
            extent = H * Vary(0.107, 0.216) * (1.06 if node == 24 else 0.96)
            fork = lateral(
                whole,
                node,
                2,
                rad(b) + Y * slope,
                extent,
                Vary(0.58, 0.754) if node != 24 else Vary(0.784, 0.86),
                Vary(0.59, 0.77),
                Vary(-0.137, 0.058) if sp in (1, 2) else Vary(-0.035, 0.111),
                Vary(-0.124, 0.139),
            )
            if stage and Rng.random() < 0.17:
                scars.append((whole, node - 1, b + 0.61, 0.28))
            n = Rng.randint(*[(2, 3), (3, 6), (2, 4), (2, 4)][sp])
            if not stage:
                n = min(n, 3)
            for z in range(n):
                index += 1
                k = (
                    17
                    if z == n - 1
                    else round(mix(6, 14, (z + Vary(-0.17, 0.17)) / max(1, n - 2)))
                )
                th = b + (
                    (1 if z % 2 else -1) * Vary(0.72, 1.75)
                    if k < 17
                    else Vary(-0.58, 0.58)
                )
                elev = Vary(0.17, 1.16)
                if sp == 0:
                    elev += 0.33
                if sp == 1 and fraction < 0.55:
                    elev -= 0.25
                ext = H * Vary(0.071, 0.146)
                if sp == 3:
                    ext *= Vary(0.51, 1.0)
                branch = lateral(
                    fork,
                    k,
                    3,
                    rad(th) + Y * elev,
                    ext,
                    Vary(0.656, 0.826) if k < 17 else Vary(0.777, 0.865),
                    Vary(0.701, 0.817) if sp == 0 else Vary(0.56, 0.704),
                    Vary(-0.121, 0.079) if sp != 0 else 0.09,
                    Vary(-0.11, 0.128),
                )
                if sp == 0:
                    for s in range(2, 9, 2):
                        scars.append((branch, s, th + s * 2.42, 0.64))
                if sp == 3 and stage == 1 and index % 3 == 0:
                    leaves = 0
                else:
                    leaves = Rng.randint(
                        *[(8, 12), (9, 14), (2, 4), (1, 2) if stage == 1 else (3, 5)][
                            sp
                        ]
                    )
                for m in range(leaves):
                    t = m / max(1, leaves - 1)
                    j = round(mix(5 if not sp else 2, 15, t))
                    q = branch.p[j]
                    d = branch.tangent(j)
                    heading = rad(th + m * 2.4 + Vary(-0.28, 0.28))
                    if abs(heading.dot(d)) > 0.55:
                        across = unit(Y.cross(d))
                        heading = unit(
                            across * (1 if across.dot(heading) > 0 else -1)
                            + heading * 0.24
                        )
                    leaf(
                        q,
                        heading,
                        t > 0.91 and index % 3 != 0,
                        t < 0.39 and stage == 2 and U(0, 1) < 0.162,
                    )
                if not stage and index % 4:
                    continue
                mode = (
                    0
                    if not stage or index % 11 == 3
                    else 2 if stage == 2 and index % [8, 4, 4, 4][sp] == 1 else 1
                )
                if sp == 1 and stage and index % 6 == 0:
                    continue
                if sp in (1, 2):
                    p = branch.p[13]
                    direction = unit(-Y + rad(th + 1.84) * 0.42)
                else:
                    p = branch.p[-1]
                    direction = unit(Y * 0.88 + rad(th) * 0.81)
                terminal(p, direction, index, mode)
    if not lod:
        make_skin(H, R, trunk)
    install_skin()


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
            count = 106 if sample else [26, 15, 8][lod]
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
        meta = dict(bloomCount=0, fruitCount=0, budCount=0, revision=2, lod=lod)
        name = names[sp] + "-" + ["non", "no", "gia"][stage]
        grow()

        for m in M.values():
            m.p = [(x, max(-0.009, y * 0.13) if y < 0 else y, z) for x, y, z in m.p]
        pos = np.concatenate([np.asarray(m.p) for m in M.values() if len(m.p)])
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
