from math import *
import random as R, json, struct, io, sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter
import igl, urllib.request, hashlib

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "build"
OUT.mkdir(exist_ok=True)
names = [
    "bua-rung-non",
    "bua-rung-hoa",
    "bua-rung-qua",
    "chay-rung-non",
    "chay-rung-hoa",
    "chay-rung-qua",
    "de-non",
    "de-truong-thanh",
    "de-than-chac",
]
Y = np.array([0.0, 1.0, 0.0])


def unit(v):
    return v / (np.linalg.norm(v) + 1e-25)


def ray(a, y=0):
    return np.array([cos(a), y, sin(a)])


def color(rgb):
    return (np.array(rgb) / 255.0) ** 2.2


class Mesh:
    def __init__(self):
        self.verts = []
        self.idx = []

    def add(self, p, n, c, u=0, v=0):
        self.verts.append((*p, *n, *c, 1, u, v))

    def quad(self, a, b, c, d):
        self.idx.extend([a, b, c, a, c, d])


O = Y * 0


def cross(a, b):
    return np.array(
        (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
    )


def axis(t):
    a = unit(cross(t, Y if abs(t[1]) < 0.96 else ray(0)))
    return a, cross(t, a)


def tube(layer, ps, rs, n, cs, ell=1.0, cap=True, uv=False):
    m = meshes[layer]
    a = None
    start = len(m.verts)
    for j, (p, r, c) in enumerate(zip(ps, rs, cs)):
        v = unit(ps[min(j + 1, len(ps) - 1)] - ps[max(j - 1, 0)])
        if a is None:
            a, b = axis(v)
        else:
            a = unit(a - v * (a @ v))
            b = cross(v, a)
        for i in range(n + 1):
            t = 2 * pi * i / n
            normal = unit(a * cos(t) * ell + b * sin(t))
            offset = a * cos(t) + b * sin(t) * ell
            m.add(
                p + r * offset,
                normal,
                c,
                0.71 if layer == "CrownBlade" else i / n,
                (
                    0.837
                    if layer == "CrownBlade"
                    else (0.52 if uv else 0.008) + 0.465 * j / (len(ps) - 1)
                ),
            )
            if i and j:
                k = len(m.verts) - 1
                m.quad(k - n - 2, k - n - 1, k, k - 1)
    if cap:
        end = len(m.verts) - n - 1
        for j in range(1, n - 1):
            m.idx.extend([start, start + j + 1, start + j, end, end + j, end + j + 1])


def point(layer, p, q, r, c, end):
    m = meshes[layer]
    v = unit(q - p)
    a, b = axis(v)
    k = len(m.verts)
    for u in (a, -0.5 * a + 0.866025 * b, -0.5 * a - 0.866025 * b):
        m.add(p + r * u, unit(0.83 * u + v * 0.42), c)
    m.add(q, v, end)
    m.idx.extend([k, k + 1, k + 3, k + 1, k + 2, k + 3, k + 2, k, k + 3])


def orb(layer, p, d, r, h, c, n, bands, speck=0):
    m = meshes[layer]
    a, b = axis(d)
    k = len(m.verts)
    m.add(p - d * h, -d, c * 0.54)
    m.add(p + d * h, d, c * 1.09)
    for j in range(1, bands):
        t = pi * j / bands
        for i in range(n):
            s = 2 * pi * i / n
            v = a * cos(s) + b * sin(s)
            m.add(
                p - d * h * cos(t) + v * r * sin(t) * (1 + 0.042 * cos(t)),
                unit(v * sin(t) * h - d * cos(t) * r),
                c * (0.86 - 0.21 * cos(t) + speck * sin(2 * i + 3 * j)),
            )
            x = k + 2 + (j - 1) * n + i
            y = k + 2 + (j - 1) * n + (i + 1) % n
            if j > 1:
                m.quad(x - n, y - n, y, x)
            else:
                m.idx.extend([k, y, x])
            if j == bands - 1:
                m.idx.extend([k + 1, x, y])


def read(b):

    n = struct.unpack_from("<I", b, 12)[0]
    g = json.loads(b[20 : 20 + n])
    binary = b[28 + n :]

    def block(i):
        t = g["bufferViews"][i]
        x = t.get("byteOffset", 0)
        return binary[x : x + t["byteLength"]]

    def get(i):
        v = g["accessors"][i]
        return np.frombuffer(
            block(v["bufferView"]),
            {5126: "f", 5125: "I", 5123: "H", 5121: "B"}[v["componentType"]],
        ).reshape(v["count"], -1)

    return g, block, get


def ribpath(i, x):
    return 0.053 + spacing * i + (rise - 0.009 * i) * abs(x) ** power


def lamina(layer, p, f, L, c, key, hero=False, fold=0):
    rnd = R.Random(key * 17 + 113)
    v = rnd.uniform
    side = unit(cross(f, Y))
    up = unit(cross(side, f))
    half = L * v(*[(0.156, 0.198), (0.237, 0.301), (0.138, 0.186)][species])
    bow = v(0.042, 0.104)
    droop = v(0.075, 0.32)
    if species == 0:
        droop *= 0.58
        cupScale = 0.8
    elif species == 1:
        cupScale = 1.0
    else:
        cupScale = 1.14
    if fold:
        droop *= 0.27
    roll = v(-0.62, 0.62) if not hero else v(-0.18, 0.18)
    turn = v(-0.46, 0.46)
    bend = v(-0.11, 0.11)
    cup = cupScale * v(0.114, 0.31) + fold
    phase = v(0, 6.28)
    bite = key % 14 == 0 and not fold
    m = meshes[layer]

    def at(t, x):
        span = half * (
            0.001
            + sin(pi * t) ** [0.71, 0.61, 0.78][species]
            * [0.89 + 0.31 * t, 1.12 - 0.25 * t, 0.84 + 0.38 * t][species]
            * (1 - [0.21, 0.56, 0.32][species] * t**7)
        )
        if species == 2 and t > 0.44 and hero:
            span *= 1 + 0.044 * ((t * 29) % 1 - 0.5) * 2
        span *= 1 + 0.056 * x * sin(phase + 4 * t) + 0.019 * sin(19 * t + phase + 2 * x)
        if bite and x > 0.55:
            span *= 1 - 0.22 * exp(-(((t - 0.5) / 0.062) ** 2))
        r = roll + turn * t
        s = side * cos(r) + up * sin(r)
        n = up * cos(r) - side * sin(r)
        centre = p + L * (
            f * t + side * (bend * t * t) + up * (bow * sin(pi * t) - droop * t**2.6)
        )
        height = (
            cup * abs(x) ** 1.43
            + 0.038 * sin(19 * t + phase) * x * x
            + 0.024 * sin(38 * t - 4 * abs(x) + phase) * abs(x)
        )
        if hero:
            height += (
                [0.009, 0.023, 0.035][species]
                * abs(x)
                * cos(
                    (t - ribpath(0, x)) * 2 * pi / (spacing - 0.009 * abs(x) ** power)
                )
            )
        return centre + span * (x * s * (1 - 0.37 * fold) + height * n)

    rows = 78 if hero else 5 if lod == 0 else 3
    cols = 15 if hero else 3 if lod == 0 else 2
    grid = np.array(
        [
            [at(t, x) for x in np.linspace(-1, 1, cols)]
            for t in np.linspace(0, 1, rows + 1)
        ]
    )
    norm = np.cross(np.gradient(grid, axis=1), np.gradient(grid, axis=0))
    norm /= np.maximum(np.linalg.norm(norm, axis=2, keepdims=True), 1e-17)
    first = len(m.verts)
    for j in range(rows + 1):
        t = j / rows
        for i in range(cols):
            x = 2 * i / (cols - 1) - 1
            tint = c * (
                0.83
                + 0.25 * t
                + v(-0.033, 0.035)
                - 0.072 * x
                + 0.069 * sin(phase + t * 3.6)
            )
            if x == 0 and not hero:
                tint *= 1.126
            if bite and x > 0.58 and abs(t - 0.5) < 0.105:
                tint = 0.48 * tint + 0.29 * color((151, 87, 32))
            m.add(grid[j, i], norm[j, i], tint, 0.75 + 0.244 * x, 0.754 + 0.24 * t)
            if i and j:
                k = len(m.verts) - 1
                m.quad(k - cols - 1, k - cols, k, k - 1)
    if hero:
        vein = color((154, 167, 72))
        ts = np.linspace(0, 0.996, 31)
        tube(
            layer,
            [at(t, 0) + up * 0.000052 for t in ts],
            [L * (0.0061 - 0.0056 * t) for t in ts],
            6,
            [vein * (0.86 + 0.19 * t) for t in ts],
            cap=False,
        )
        for j in range(ribs):
            for k in [-1, 1]:
                ts = np.linspace(0, 1, 13)
                path = [at(ribpath(j, u), k * 0.963 * u) + up * 0.000092 for u in ts]
                tube(
                    layer,
                    path,
                    [L * (0.00149 - 0.00134 * u) for u in ts],
                    4,
                    [vein * (0.44 + 0.3 * (1 - u)) for u in ts],
                    cap=False,
                )
    return first


def specimen(p):
    # Actual terminal flush, shared by the tree view and the isolation view.
    f = unit(ray([0.055, -0.23, 0.19][tree], [0.13, 0.28, -0.03][tree]))

    def bud(t):
        return (
            p
            + [0.148, 0.228, 0.18][species] * t * f
            + Y * 0.008 * sin(4 * t)
            + ray(pi / 2) * 0.008 * sin(5 * t)
        )

    layer = "CrownBud"
    brown = color((115, 74, 42))
    olive = color((136, 150, 56))
    ts = np.linspace(0, 1, 31)
    tube(
        layer,
        [bud(t) for t in ts],
        [0.00332 - 0.00223 * t for t in ts],
        10,
        [brown * (1 - t) + olive * t for t in ts],
    )
    if species == 0:
        leaves = [
            (0.15, 2.12, 0.14, 0.087),
            (0.15, -1.81, 0.06, 0.094),
            (0.54, 1.57, 0.16, 0.092),
            (0.54, -1.18, 0.21, 0.092),
            (0.91, 0.91, 0.25, 0.075),
            (0.91, -0.68, 0.36, 0.072),
        ]
    else:
        leaves = [
            (0.08, 2.32, 0.14, 0.132),
            (0.29, -1.98, 0.10, 0.149),
            (0.51, 1.50, 0.22, 0.135),
            (0.73, -1.13, 0.17, 0.128),
            (0.94, 0.57, 0.44, 0.095),
        ]
    for j, (t, a, y, L) in enumerate(leaves):
        a += [0.055, -0.23, 0.19][tree] + 0.085 * sin(4 * j + tree)
        L *= 1 + 0.043 * cos(3 * tree + j)
        if species == 2:
            L *= 1.09
        d = unit(ray(a, y))
        base = bud(t)
        end = base + d * [0.011, 0.024, 0.014][species]
        r = 0.0038 - 0.0022 * t
        orb(layer, base, f, r, 0.00287, brown * 1.36, 10, 5)
        tube(
            layer,
            [base - f * 0.002, base - f * 0.0013],
            [r * 1.04, r],
            10,
            [brown * 0.51, brown * 1.19],
        )
        tube(
            layer,
            [base, (base + end) * 0.5 - Y * 0.0011, end],
            [0.00131, 0.00109, 0.00087],
            8,
            [brown, olive, olive * 1.12],
        )
        tint = [
            [
                (31, 83, 44),
                (35, 96, 51),
                (42, 110, 58),
                (61, 125, 49),
                (135, 161, 66),
                (179, 109, 51),
            ],
            [(48, 91, 38), (52, 107, 45), (79, 125, 40), (98, 141, 49), (157, 168, 64)],
            [(53, 92, 35), (67, 114, 44), (80, 125, 46), (138, 130, 45), (184, 90, 32)],
        ][species][j]
        lamina(
            "CrownBlade",
            end,
            d,
            L,
            color(tint),
            [916, 962, 1008][tree] + j + species * 17,
            True,
            [0.88, 0.52, 0.29][tree] if j == len(leaves) - 1 else 0.0,
        )
        point(layer, base, base + Y * 0.005 + f * 0.004, 0.00154, olive, brown)
    point(
        layer,
        bud(1),
        bud(1) + Y * 0.008 + f * 0.018,
        0.00238,
        color((173, 95, 34)),
        color((173, 63, 25)),
    )


shoots = []
leafmeta = {}


def stemlet(layer, path, radii, cols, sides):
    # UVs below the blade atlas mark the twig and petiole vertices.
    m = meshes[layer]
    start = len(m.verts)
    tube(layer, path, radii, sides, cols, cap=False)
    for i in range(start, len(m.verts)):
        m.verts[i] = (*m.verts[i][:10], 0.412, 0.184)
    return start


def flush(layer, key):
    rnd = R.Random(3881 + tree * 199 + key * 117)
    v = rnd.uniform
    bark = color((121, 88, 55))
    olive = color((126, 142, 50))
    brown = color((121, 97, 48))
    chroma = [
        (43, 97, 52),
        (53, 119, 49),
        (49, 105, 42),
        (69, 127, 51),
        (43, 107, 60),
        (61, 114, 41),
        (53, 128, 59),
        (40, 96, 51),
        (69, 136, 61),
        (52, 112, 42),
    ]
    tint = (
        color(chroma[key])
        * [(0.78, 0.93, 1.10), (1.26, 1.0, 0.76), (1.58, 1.02, 0.67)][species]
    )
    # Separate primary tips, with lateral extension and a mix of ascending and hanging shoots.
    height = [-0.23, 0.03, 0.15, 0.265, 0.41, 0.54, 0.69, 0.78, 0.88, 1.05][key]
    f = unit(ray(0, height))
    length = [[0.138, 0.224, 0.256], [0.177, 0.358, 0.417], [0.207, 0.303, 0.328]][
        species
    ][tree] * v(0.82, 1.13)
    side = ray(pi / 2)
    main = [
        f * t * length
        + Y * length * (0.085 * sin(t * pi) - 0.128 * t * t)
        + side * length * 0.044 * sin(t * 5)
        for t in np.linspace(0, 1, 12)
    ]
    stemlet(
        layer,
        main,
        np.linspace(0.0041, 0.00164, len(main)),
        [bark * (1 - u) + olive * u for u in np.linspace(0, 1, len(main))],
        4 if not lod else 3,
    )
    meta = []
    ends = []
    arms = [[5, 8, 8], [5, 8, 9], [5, 7, 7]][species][tree] - (1 if key % 3 == 0 else 0)
    for j in range(arms):
        base = main[round(1 + (len(main) - 2) * j / (arms - 1))]
        a = (j % 2 * 2 - 1) * v(0.97, 2.16) + v(-0.35, 0.35)
        d = unit(ray(a, v(-0.56, 0.94)) + 0.32 * f)
        if j == arms - 1:
            d = unit(f + Y * 0.16)
        reach = [[0.14, 0.21, 0.247], [0.165, 0.295, 0.334], [0.206, 0.255, 0.271]][
            species
        ][tree] * v(0.8, 1.17)
        axis0 = ray(a + pi / 2)
        arc = v(0.01, 0.25)
        bend = v(-0.21, 0.21)
        total = (
            (6 if not tree else 10)
            if species == 0
            else [5, 8, 9][tree] + rnd.randint(-1, 1)
        )
        curve = [
            base
            + reach
            * (d * t + axis0 * bend * t * t + Y * (0.077 * sin(t * pi) - arc * t * t))
            for t in np.linspace(0, 1, total + 1)
        ]
        wood0 = stemlet(
            layer,
            curve,
            np.linspace(0.00228, 0.00097, total + 1),
            [brown * (1 - t) + olive * t for t in np.linspace(0, 1, total + 1)],
            3,
        )
        phase = v(-0.77, 0.77)
        fresh = (j + key * 3) % 5 == 1
        for k in range(1, total + 1):
            node = k if species else (k + 1) // 2 * 2
            origin = curve[node]
            along = unit(origin - curve[node - 1])
            t = node / total
            ang = a + (1 if k % 2 else -1) * (1.24 + v(-0.28, 0.28)) + phase + 0.34 * t
            new = fresh and k >= total - 1
            L = v(*[(0.074, 0.095), (0.111, 0.147), (0.114, 0.167)][species]) * (
                0.73 if new else 1.0
            )
            pet = v(*[(0.009, 0.013), (0.017, 0.026), (0.009, 0.017)][species])
            # Choose the least crowded direction for each alternate blade.
            if not species:
                if k % 2:
                    lateral = unit(cross(along, Y))
                    tilt = (node // 2 % 2 - 0.5) * 1.68 + phase * 0.41
                    opposite = lateral * cos(tilt) + cross(lateral, along) * sin(tilt)
                facing = unit(opposite * (1 if k % 2 else -1) + along * 0.39 + Y * 0.12)
                end = origin + unit(facing + 0.1 * Y) * pet
                centre = end + facing * L * 0.48
            for trial in range(5 if species else 0):
                facing = unit(
                    ray(ang + trial * 0.614, v(-0.67, 0.57) + 0.39 * new) + 0.39 * along
                )
                end = origin + unit(facing + 0.21 * Y) * pet
                centre = end + facing * L * 0.48
                if (
                    not ends
                    or np.min(np.linalg.norm(np.array(ends) - centre, axis=1)) > 0.044
                ):
                    break
            ends.append(centre)
            shade = tint * v(0.78, 1.19) * (0.86 + 0.279 * t)
            if new:
                shade = color([(129, 156, 58), (153, 172, 58), (190, 99, 33)][species])
            elif rnd.random() < 0.016:
                shade = color(
                    rnd.choice([(151, 129, 48), (133, 88, 36), (156, 145, 56)])
                )
            pet0 = stemlet(
                layer,
                [origin, end],
                [0.00109, 0.00076],
                [olive * 0.72, olive * 1.24],
                3,
            )
            blade0 = lamina(
                layer,
                end,
                facing,
                L,
                shade,
                5379 + key * 179 + j * 23 + k,
                False,
                0.42 if new else 0,
            )
            meta.append((wood0 + 4 * node, pet0, blade0))
        if not lod:
            point(
                layer,
                curve[-1] - along * 0.0007,
                curve[-1] + along * 0.012,
                0.00174,
                brown,
                color((191, 85, 39)),
            )
    leafmeta[layer] = meta
    return len(meta)


def venation():
    v, u = np.mgrid[:512, :512] / 511
    x = abs(2 * u - 1)
    vein = (v - 0.053 - rise * x**power) / (spacing - 0.009 * x**power)
    cap = np.abs((vein + 0.5) % 1 - 0.5)
    rng = np.random.default_rng(species + 41)

    def noise(q):
        a = gaussian_filter(rng.normal(size=u.shape), q)
        return a / a.std()

    minor = np.abs(
        ((x + 0.022 * np.sin(vein * 4 + u * 2) + 0.009 * noise(9)) * 19 + 0.5) % 1 - 0.5
    )
    z = (
        216
        + 4 * noise(1)
        + 7 * noise(17)
        + 4 * np.sin(vein * 6)
        + 19 * np.exp(-((minor / 0.083) ** 2))
    )
    z += (50 - 23 * x) * np.exp(-((cap / 0.046) ** 2)) + 58 * np.exp(
        -((x / (0.041 - 0.026 * v)) ** 2)
    )
    f = io.BytesIO()
    Image.fromarray(
        np.vstack(
            (np.full((512, 512), 247, dtype="uint8"), z.clip(110, 255).astype("uint8"))
        )
    ).save(f, format="PNG")
    return f.getvalue()


def rebuild(b):
    g, block, get = read(b)
    parts = {m["name"]: m["primitives"][0] for m in g["meshes"]}

    def attr(name, key):
        return get(parts[name]["attributes"][key])

    wood = [k for k in ("Trunk", "Boughs", "Twigs") if k in parts]
    verts = []
    faces = []
    off = 0
    for k in wood:
        vv = attr(k, "POSITION")
        verts.append(vv)
        faces.append(off + get(parts[k]["indices"]).astype("int64").reshape(-1, 3))
        off += len(vv)
    verts = np.vstack(verts).astype(float)
    faces = np.vstack(faces)
    uv = attr("Leaves", "TEXCOORD_0")
    p = attr("Leaves", "POSITION")
    first = np.where(
        (uv[:, 0] > 0.50) & (uv[:, 0] < 0.55) & (uv[:, 1] > 0.73) & (uv[:, 1] < 0.76)
    )[0]
    ends = first + (2 if lod else 4)
    joints = ((p[first] + p[first + 1]) * 0.5).astype(float)
    vec = (p[ends] + p[ends + 1]) * 0.5 - joints
    index = np.linspace(
        0,
        len(first) - 1,
        min(
            len(first),
            [[185, 1120, 1290], [145, 814, 935], [172, 660, 625]][species][tree],
        ),
        dtype=int,
    )
    joints = joints[index]
    vec = vec[index]
    assert len(joints) > 60, (len(joints), uv[:8])
    distances, nearest, sockets = igl.point_mesh_squared_distance(joints, verts, faces)
    lengths = np.sqrt(distances)
    tip = np.argmax(joints @ np.array([0.33, 0.49, 0.76]))
    count = 0
    bark = color((115, 86, 57))
    for j in range(10):
        layer = "Foliage" + str(j)
        meshes[layer] = Mesh()
        positions[layer] = []
        flush(layer, j)
    for i, (q, d) in enumerate(zip(joints, vec)):
        a = atan2(d[2], d[0])
        v = R.Random(1425 + tree * 35 + i).uniform
        layer = "Foliage" + str(int(v(0, 10)))
        scale = v(0.946, 1.044)
        socket = sockets[i]
        length = lengths[i]
        if length < 0.001:
            q = socket
        else:
            u = unit(q - socket)
            thick = max(0.00375, 0.013 * length)
            bridge = [
                socket - u * 0.0014,
                socket + (q - socket) * 0.48 + Y * min(0.021, 0.098 * length),
                q + u * 0.0011,
            ]
            tube(
                "Bridge",
                bridge,
                [thick * 1.19, thick, 0.00351],
                4 if not lod else 3,
                [bark * 0.67, bark, bark * 1.2],
            )
        positions[layer].append(
            dict(
                translation=q.tolist(),
                rotation=[0.0, -sin(a / 2), 0.0, cos(a / 2)],
                scale=[scale] * 3,
            )
        )
        count += len(leafmeta[layer])
        if tip == i and not lod:
            specimen(q)
    for layer, joints0 in leafmeta.items():
        assert positions[layer]
        pts = np.array(meshes[layer].verts)[:, :3]
        for h, c, l in joints0:
            assert (
                np.linalg.norm(pts[h : h + 3].mean(0) - pts[c : c + 3].mean(0)) < 1e-6
            )
            assert (
                np.linalg.norm(
                    pts[c + 4 : c + 7].mean(0) - pts[l : l + (2 if lod else 3)].mean(0)
                )
                < 0.00015
            )
    print(name, len(joints), count, "max connector %.3f" % max(lengths), flush=True)
    buf = bytearray()
    views = []
    acc = []

    def view(data):
        views.append(dict(buffer=0, byteLength=len(data), byteOffset=len(buf)))
        buf.extend(data)
        buf.extend(bytes(-len(buf) % 4))
        return len(views) - 1

    def accessor(arr, typ, ctype, **kwargs):
        acc.append(
            dict(
                bufferView=view(arr.tobytes()),
                count=len(arr),
                componentType=ctype,
                type=typ,
                **kwargs
            )
        )
        return len(acc) - 1

    def copy(i):
        v = g["accessors"][i].copy()
        v["bufferView"] = view(block(v["bufferView"]))
        acc.append(v)
        return len(acc) - 1

    for img in g["images"]:
        img["bufferView"] = view(block(img["bufferView"]))
    for i, m in enumerate(g["meshes"]):
        if m["name"] == "Leaves":
            slot = i
            continue
        for prim in m["primitives"]:
            prim["indices"] = copy(prim["indices"])
            prim["attributes"] = {k: copy(v) for k, v in prim["attributes"].items()}
    g["textures"].append(dict(source=len(g["images"])))
    g["images"].append(dict(mimeType="image/png", bufferView=view(venation())))
    for layer, m in meshes.items():
        if not m.verts:
            continue
        a = np.array(m.verts, np.float32)
        n = len(a)
        pos = a[:, :3]
        normal = a[:, 3:6]
        col = (255 * a[:, 6:10]).round().clip(0, 255).astype("uint8")
        idx = np.array(m.idx, np.uint16 if n < 65536 else np.uint32)
        uv = a[:, 10:]
        assert np.isfinite(a).all() and idx.max() < n
        attrs = dict(
            POSITION=accessor(
                pos, "VEC3", 5126, min=pos.min(0).tolist(), max=pos.max(0).tolist()
            ),
            NORMAL=accessor(normal, "VEC3", 5126),
            COLOR_0=accessor(col, "VEC4", 5121, normalized=True),
        )
        pbr = dict(metallicFactor=0, roughnessFactor=0.84)
        if layer in leafmeta or layer == "CrownBlade":
            # Upper half of UV square reserved for stems. Blades use lower half.
            uv[:, 0] = (uv[:, 0] - 0.75) / 0.488 + 0.5
            uv[:, 1] = np.where(
                uv[:, 1] > 0.74, 0.51 + 0.48 * (uv[:, 1] - 0.754) / 0.24, 0.22
            )
            attrs["TEXCOORD_0"] = accessor(uv, "VEC2", 5126)
            pbr.update(
                roughnessFactor=[0.39, 0.62, 0.53][species],
                baseColorTexture={"index": len(g["textures"]) - 1},
            )
        mat = dict(name=layer, doubleSided=True, pbrMetallicRoughness=pbr)
        part = dict(
            name=layer,
            primitives=[
                dict(
                    attributes=attrs,
                    material=len(g["materials"]),
                    indices=accessor(idx, "SCALAR", 5123 if n < 65536 else 5125),
                )
            ],
        )
        if layer in leafmeta:
            part["extras"] = dict(leafJoints=leafmeta[layer])
        g["materials"].append(mat)
        if layer == "Bridge":
            g["meshes"][slot] = part
            for node in g["nodes"]:
                if node["mesh"] == slot:
                    node["name"] = layer
        else:
            mid = len(g["meshes"])
            g["meshes"].append(part)
            for number, trans in enumerate(positions.get(layer, [{}])):
                g["scenes"][0]["nodes"].append(len(g["nodes"]))
                g["nodes"].append(
                    dict(
                        mesh=mid,
                        name=layer + ("-%03d" % number if number else ""),
                        **trans
                    )
                )
    if not meshes["Bridge"].verts:
        # All roots landed directly on existing wood.
        for scene in g["scenes"]:
            scene["nodes"] = [
                i for i in scene["nodes"] if g["nodes"][i]["mesh"] != slot
            ]
        g["meshes"][slot] = g["meshes"][-1]
        for node in g["nodes"]:
            if node["mesh"] == len(g["meshes"]) - 1:
                node["mesh"] = slot
        g["meshes"].pop()
    g.update(accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))])
    g["asset"]["generator"] = "Bach Nong Chi | Foliage 3D"
    b = json.dumps(g, separators=(",", ":")).encode()
    b += b" " * (-len(b) % 4)
    return (
        struct.pack("<4sIII4s", b"glTF", 2, len(buf) + len(b) + 28, len(b), b"JSON")
        + b
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )


for i, label in enumerate(names):
    if len(sys.argv) > 1 and str(i) not in sys.argv:
        continue
    species, tree = divmod(i, 3)
    ribs = [14, 8, 11][species]
    spacing = 0.767 / (ribs - 1)
    rise = [0.153, 0.231, 0.202][species]
    power = [1.13, 1.43, 1.21][species]
    for lod in (0, 1):
        name = label + ("-lod1" if lod else "") + ".glb"
        source = ROOT / "base" / name
        if not source.exists():
            source.parent.mkdir(exist_ok=True)
            source.write_bytes(
                urllib.request.urlopen(
                    "https://raw.githubusercontent.com/holinhcz/bach-nong-chi/241ceec412267aadafbfc663e43d214588be0221/thu-vien-3d/tep/"
                    + name
                ).read()
            )
        meshes = {"Bridge": Mesh(), "CrownBlade": Mesh(), "CrownBud": Mesh()}
        positions = {}
        leafmeta = {}
        (OUT / name).write_bytes(rebuild(source.read_bytes()))
