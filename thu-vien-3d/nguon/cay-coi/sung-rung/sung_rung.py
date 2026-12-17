from math import *
import random as R, json, struct, io, sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = Path(__file__).resolve().parent / "build"
OUT.mkdir(exist_ok=True)
names = ["sung-rung-non", "sung-rung-xanh", "sung-rung-chin"]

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


def atlas():
    rng = np.random.default_rng(793)
    N = 512

    def noise(h, w):
        z = gaussian_filter(rng.normal(size=(N, N)), (h, w), mode="wrap")
        return z / z.std()

    y, x = np.mgrid[:N, :N] / N
    a = (
        2
        * pi
        * (x * 42 + 0.31 * noise(54, 9) + 0.069 * noise(8, 3) + 0.011 * noise(2, 1))
    )
    fissure = np.exp(-6.2 * (1 + np.cos(a))) * np.clip(
        0.58 + 0.36 * noise(35, 5), 0.0, 1.0
    )
    wood = (
        210
        + 17 * noise(30, 5)
        + 9 * noise(6, 1)
        + 8 * noise(0.4, 0.4)
        - 57 * fissure
        + 14 * np.sin(a)
    )
    wood += np.clip((noise(6, 4) * 0.75 + noise(1, 1) * 0.25 - 1) * 35, 0, 46)
    b = np.zeros((1024, 512, 4), "uint8")
    b[:512, :, :3] = wood.clip(66, 255)[:, :, None]
    b[:512, :, 3] = 255
    moss = np.clip(
        0.62 * noise(13, 9) + 0.32 * noise(3, 3) + 0.21 * noise(0.6, 0.6) - 0.87, 0, 1
    )[:, :, None]
    b[:512, :, :3] = (b[:512, :, :3] * (1 - moss) + moss * [189, 201, 167]).clip(0, 255)
    b[512:, :, :3] = 211

    def blade(A, B, tip, width=1):
        dx, dy = tip
        L = dx * dx + dy * dy
        t = (A * dx + B * dy) / L
        w = ((-A * dy + B * dx) / L + 0.007 * np.sin(t * 6)) / (0.195 * width)
        edge = (
            np.sin(np.pi * np.clip((t - 0.05) / 0.95, 0, 1)) ** 0.84
            * (0.96 + 0.14 * (t - 0.5))
            * (1 - 0.22 * t**6)
        )
        mask = (abs(w) < edge) | ((t > 0) & (t < 0.15) & (abs(w) < 0.035))
        rib = np.abs(((t - 0.163 * abs(w) - 0.068 * w * w) * 6 + 0.5) % 1 - 0.5)
        c = 205 + 22 * t + 9 * np.cos(3.3 * w) + 12 * (w > 0)
        c += 49 * np.exp(-((rib / 0.067) ** 2)) * (1 - 0.56 * abs(w)) + 62 * np.exp(
            -((w / (0.026 + 0.021 * (1 - t))) ** 2)
        )
        c += 3 * rng.normal(size=c.shape) + 5 * np.cos(t * 74 - abs(w) * 22)
        damage = ((A - 0.111) ** 2 + (B - 0.513) ** 2 < 0.00077) | (
            (A + 0.127) ** 2 + (B - 0.432) ** 2 < 0.00038
        )
        mask &= ~(damage & (abs(w) > 0.53))
        return mask, c

    def place(x0, y0, mask, v):
        h, w = mask.shape
        block = b[y0 : y0 + h, x0 : x0 + w]
        block[mask, :3] = np.clip(v[mask, None], 64, 255)
        block[mask, 3] = 255

    X = (x - 0.25) * 2
    T = 1 - y
    place(0, 512, *blade(X[:, :256], T[:, :256], (0, 1), 1.92))
    # Alternate leaf sprays for distant views, all attached to the centre stalk
    B, A = np.mgrid[:256, :256] / 255
    A -= 0.5
    B = 1 - B
    mask = (abs(A) < 0.009) & (B < 0.87)
    place(256, 512, mask, 180 + 0 * A)
    for i in range(9):
        t = 0.044 + i * 0.081
        tip = (
            (-1) ** i * (0.403 - 0.22 * t**3) * rng.uniform(0.64, 1.1),
            (0.09 + 0.20 * t + rng.uniform(-0.115, 0.11)),
        )
        mask, c = blade(A, B - t, tip, 1.03)
        place(256, 512, mask, c * (0.86 + 0.21 * t))
    place(256, 512, *blade(A, B - 0.68, (0.033, 0.305), 1.06))
    # Fine venation, mapped separately onto both halves of the specimen leaf
    v, u = np.mgrid[:256, :256] / 255
    x = abs(2 * u - 1)
    vein = (v - 0.059 - 0.233 * x**1.37) / (0.139 - 0.017 * x**1.37)
    cap = np.abs((vein + 0.5) % 1 - 0.5)
    fine = 0.011 * noise(6, 6)[:256, :256] + 0.0026 * noise(1, 1)[:256, :256]
    minor = np.abs(((x + 0.038 * np.sin(vein * 4 + u * 2) + fine) * 14 + 0.5) % 1 - 0.5)
    z = (
        199
        + 5 * noise(1, 2)[:256, :256]
        + 10 * noise(11, 11)[:256, :256]
        + 6 * np.sin(vein * 6)
        + 29 * np.exp(-((minor / 0.091) ** 2))
    )
    z += (63 - 21 * x) * np.exp(-((cap / 0.045) ** 2)) + 74 * np.exp(
        -((x / (0.041 - 0.026 * v)) ** 2)
    )
    b[768:, 256:, :3] = z.clip(110, 255)[:, :, None]
    b[768:, 256:, 3] = 255
    im = Image.fromarray(b)
    f = io.BytesIO()
    im.quantize(
        colors=96, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE
    ).save(f, format="PNG")
    return f.getvalue()


texture = atlas()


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
                0.71 if layer == "ShowLeaf" else i / n,
                (
                    0.837
                    if layer == "ShowLeaf"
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


def curve(p, a, b, q, t):
    u = 1 - t
    return p * u**3 + 3 * a * u * u * t + 3 * b * t * t * u + q * t**3


from scipy.interpolate import CubicSpline

U = R.uniform


def smooth(ps, M):
    p = np.asarray(ps)
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return CubicSpline(u, p, bc_type="natural")(np.linspace(0, u[-1], M))


def wood(layer, pts, rs, sides, n, seed):
    line = smooth(pts, n)
    radii = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rs)), rs)
    m = meshes[layer]
    a = None
    h = 0
    for j, (p, r) in enumerate(zip(line, radii)):
        d = unit(line[min(n - 1, j + 1)] - line[max(0, j - 1)])
        if a is None:
            a, b = axis(d)
        else:
            h += np.linalg.norm(p - line[j - 1])
            a = unit(a - d * (a @ d))
            b = cross(d, a)
        for i in range(sides + 1):
            z = 2 * pi * i / sides
            w = a * cos(z) + b * sin(z)
            ridge = (
                0.051 * sin(z * 6 + h + 0.8 * seed)
                + 0.023 * sin(z * 13 - h * 4)
                + 0.026 * cos(z * 3 + seed)
            )
            if layer == "Trunk" and tree:
                ridge += 0.035 * sin(z * 9 + p[1] * 2.41 + seed) + 0.03 * sin(
                    z * 4 - p[1] * 3.12
                )
            if layer == "Trunk":
                ridge += 0.21 * cos(z * 7 + 0.42 * h) * exp(-max(0, p[1]) * 1.73)
            shade = bark * (0.86 + 0.21 * sin(j * 0.65 + z * 4 + seed) + 0.87 * ridge)
            if tree and layer == "Trunk" and cos(5 * z + seed + sin(j)) > 0.8:
                shade = shade * 0.83 + color((138, 154, 119)) * 0.21
            if p[1] < 0.46:
                shade = shade * 0.8 + color((76, 85, 38)) * 0.17
            # Flatten the sides and extend the dorsal ridge of the main buttresses.
            side = unit(cross(d, Y))
            up = unit(cross(side, d))
            lift = (
                (1.18 + 0.99 * exp(-(((j / (n - 1) - 0.28) / 0.215) ** 2)))
                if seed % 4 != 1
                else 1.0
            )
            if n < 7 and lod == 0:
                lift = 1.0
            w2 = side * (w @ side) * 0.79 + up * (w @ up) * lift
            normal = unit(side * (w @ side) / 0.79 + up * (w @ up) / lift)
            m.add(
                p + w2 * r * (1 + ridge),
                normal,
                shade,
                i / sides,
                0.014 + 0.463 * j / (n - 1),
            )
            if i and j:
                k = len(m.verts) - 1
                m.quad(k - sides - 2, k - sides - 1, k, k - 1)
    k = len(m.verts) - 1 - sides
    for j in range(1, sides - 1):
        m.idx.extend([k, k + j, k + j + 1])
    return line


def leafcard(p, d, L, w, c, roll, arc, cluster, layer="Leaves"):
    d = unit(d)
    s = unit(cross(d, Y))
    up = cross(s, d)
    left, right, top, bot = (
        (0.505, 0.995, 0.505, 0.745) if cluster else (0.002, 0.498, 0.502, 0.998)
    )
    m = meshes[layer]
    rows = 1 if lod else 2
    cols = 3 if not cluster and layer == "Leaves" and not lod else 2
    for j in range(rows + 1):
        t = j / rows
        r = roll + 0.22 * t
        side = s * cos(r) + up * sin(r)
        centre = p + L * (d * t + Y * (0.54 * t * (1 - t) - arc * t * t))
        if layer == "Litter":
            centre[1] = 0.006 + 0.04 * L * sin(t * pi)
        n = unit(cross(side, d + Y * (0.54 * (1 - 2 * t) - 2 * arc * t)))
        for i in range(cols):
            u = i / (cols - 1)
            x = 2 * u - 1
            q = (
                centre
                + side * x * w
                + n * w * (x * 0.08 * sin(t * 5 + roll) + 0.26 * x * x * sin(t * pi))
            )
            if layer == "Litter":
                q[1] = max(q[1], 0.003)
            m.add(
                q,
                unit(n + Y * 0.42 + side * x * 0.22),
                c * (0.73 + 0.34 * t + 0.061 * x),
                left + (right - left) * u,
                bot + (top - bot) * t,
            )
            if j and i:
                k = len(m.verts) - 1
                m.quad(k - cols - 1, k - cols, k, k - 1)


# Venation follows the blade's own coordinates, so that every secondary vein
# curves away from the midrib as the blade twists or folds.
def ribpath(i, x):
    return 0.059 + 0.139 * i + (0.233 - 0.017 * i) * abs(x) ** 1.37


def lamina(layer, p, f, L, c, key, hero=False, fold=0):
    rnd = R.Random(key * 17 + 113)
    v = rnd.uniform
    side = unit(cross(f, Y))
    up = unit(cross(side, f))
    half = L * v(0.18, 0.235) if hero else L * v(0.203, 0.25)
    bow = v(0.042, 0.104)
    droop = v(0.075, 0.32)
    if fold:
        droop *= 0.27
    roll = v(-0.62, 0.62) if not hero else v(-0.18, 0.18)
    turn = v(-0.46, 0.46)
    bend = v(-0.11, 0.11)
    cup = v(0.114, 0.31) + fold
    phase = v(0, 6.28)
    bite = key % 14 == 0 and not fold
    m = meshes[layer]

    def at(t, x):
        span = half * (
            0.011 + sin(pi * t) ** 0.68 * (0.93 + 0.20 * t) * (1 - 0.46 * t**7)
        )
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
            height += 0.02 * abs(x) * cos((t - 0.206 * abs(x) ** 1.37) * 45)
        return centre + span * (x * s * (1 - 0.37 * fold) + height * n)

    rows = 42 if hero else 5 if lod == 0 else 3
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
        for j in range(6):
            for k in [-1, 1]:
                ts = np.linspace(0, 1, 13)
                path = [at(ribpath(j, u), k * 0.963 * u) + up * 0.000092 for u in ts]
                tube(
                    layer,
                    path,
                    [L * (0.00178 - 0.00164 * u) for u in ts],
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
            + 0.216 * t * f
            + Y * 0.008 * sin(4 * t)
            + ray(pi / 2) * 0.008 * sin(5 * t)
        )

    layer = "ShowStalk"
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
    for j, (t, a, y, L) in enumerate(
        [
            (0.133, 2.29, 0.08, 0.128),
            (0.333, -1.88, 0.10, 0.134),
            (0.567, 1.23, 0.17, 0.122),
            (0.767, -0.77, 0.29, 0.105),
            (0.93, 0.47, 0.64, 0.066),
        ]
    ):
        if tree == 1:
            a = [2.53, -1.59, 1.49, -0.96, 0.25][j]
            L = [0.121, 0.137, 0.139, 0.121, 0.086][j]
        if tree == 2:
            a = [2.04, -2.13, 1.19, -0.39, 0.81][j]
            L = [0.128, 0.138, 0.129, 0.116, 0.098][j]
        d = unit(ray(a, y))
        base = bud(t)
        end = base + d * [0.027, 0.026, 0.024, 0.023, 0.017][j]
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
            [base, base + d * 0.011 - Y * 0.0015, end],
            [0.00131, 0.00109, 0.00087],
            8,
            [brown, olive, olive * 1.12],
        )
        tint = [
            (43, 96, 48),
            (48, 113, 50),
            (72, 139, 55),
            (128, 159, 54),
            (184, 113, 50),
        ][j]
        if tree == 1:
            tint = [
                (54, 104, 53),
                (39, 96, 48),
                (61, 121, 48),
                (105, 145, 49),
                (151, 158, 53),
            ][j]
        if tree == 2:
            tint = [
                (160, 126, 44),
                (55, 101, 50),
                (40, 98, 48),
                (68, 123, 49),
                (117, 144, 51),
            ][j]
        lamina(
            "ShowLeaf",
            end,
            d,
            L,
            color(tint),
            [916, 962, 1008][tree] + j,
            True,
            [0.88, 0.52, 0.29][tree] if j == 4 else 0.0,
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


def spray(p, a, L, seed, crown, feature, twig_axis, twig_size):
    v = R.Random(seed).uniform
    d = unit(ray(a, v(0.14, 1.56)) + 0.44 * twig_axis)
    Q = p + d * L
    if lod < 2:
        turn = stem(
            [p, Q],
            [max(0.00155, twig_size), min(0.00145, twig_size * 0.55)],
            4 if not lod else 3,
            seed,
        )
        d = turn @ d
        Q = p + d * L
    shoots.append((p, d, L, seed, crown))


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
    tint = color(chroma[key])
    # Separate primary tips, with lateral extension and a mix of ascending and hanging shoots.
    height = [-0.23, 0.03, 0.15, 0.265, 0.41, 0.54, 0.69, 0.78, 0.88, 1.05][key]
    f = unit(ray(0, height))
    length = [0.193, 0.393, 0.485][tree] * v(0.82, 1.13)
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
    arms = [5, 9, 11][tree] - (1 if key % 3 == 0 else 0)
    for j in range(arms):
        base = main[round(1 + (len(main) - 2) * j / (arms - 1))]
        a = (j % 2 * 2 - 1) * v(0.97, 2.16) + v(-0.35, 0.35)
        d = unit(ray(a, v(-0.56, 0.94)) + 0.32 * f)
        if j == arms - 1:
            d = unit(f + Y * 0.16)
        reach = [0.178, 0.323, 0.411][tree] * v(0.8, 1.17)
        axis0 = ray(a + pi / 2)
        arc = v(0.01, 0.25)
        bend = v(-0.21, 0.21)
        total = [6, 10, 11][tree] + rnd.randint(-1, 1)
        curve = [
            base
            + reach
            * (d * t + axis0 * bend * t * t + Y * (0.077 * sin(t * pi) - arc * t * t))
            for t in np.linspace(0, 1, total + 1)
        ]
        if lod == 2:
            leafcard(
                base,
                unit(curve[-1] - base),
                reach + 0.135,
                (reach + 0.135) * 0.354,
                tint * v(0.79, 1.28),
                v(-0.91, 0.92),
                0.19,
                True,
                layer,
            )
            continue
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
            origin = curve[k]
            along = unit(origin - curve[k - 1])
            t = k / total
            ang = a + (1 if k % 2 else -1) * (1.24 + v(-0.28, 0.28)) + phase + 0.34 * t
            new = fresh and k >= total - 1
            L = v(0.114, 0.141) * (0.73 if new else 1.0)
            pet = v(0.0218, 0.0289)
            # Choose the least crowded direction for each alternate blade.
            for trial in range(5):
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
                shade = color((148, 166, 57) if k < total else (160, 111, 49))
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
            meta.append((wood0 + 4 * k, pet0, blade0))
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


def crown():
    import igl

    verts = np.asarray(meshes["Trunk"].verts, dtype="float64")[:, :3].copy()
    faces = np.asarray(meshes["Trunk"].idx, dtype="int64").reshape(-1, 3)
    joints = np.array([p + 0.69 * d * L for p, d, L, seed, h in shoots])
    distances, nearest, sockets = igl.point_mesh_squared_distance(joints, verts, faces)
    lengths = np.sqrt(distances)
    tip = np.argmax(joints @ np.array([0.33, 0.49, 0.76]))
    count = 0
    for j in range(10):
        layer = "Leaves" + (str(j) if j else "")
        meshes[layer] = Mesh()
        positions[layer] = []
        flush(layer, j)
    for i, (p, d, L, seed, h) in enumerate(shoots):
        a = atan2(d[2], d[0])
        v = R.Random(1425 + seed * 35 + i).uniform
        key = int(np.clip(round(2.05 + d[1] * 6.76 + v(-2.45, 2.45)), 0, 9))
        layer = "Leaves" + (str(key) if key else "")
        scale = v(0.946, 1.044)
        socket = sockets[i]
        q = joints[i]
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
                "Twigs",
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
    for layer in list(leafmeta):
        if not positions[layer]:
            del positions[layer], meshes[layer], leafmeta[layer]
    print("foliage", tree, lod, len(shoots), count, file=sys.stderr)


sitesInfo = []


def syconium(layer, p, d, r, seed, stage):
    v = R.Random(seed * 179).uniform
    feature = layer == "Detail"
    close = layer in ["Specimen", "Detail"]
    shade = figshade(stage)
    shade *= v(0.88, 1.11)
    A, B = axis(d)

    def surf(t, a):
        x = sin(t)
        h = cos(t)
        w = A * cos(a) + B * sin(a)
        taper = 1 + 0.18 * h - 0.44 * max(0, -h) ** 2.7
        z = (
            x
            * taper
            * (1 + (0.153 if stage > 1 else 0.008) * sin(9 * a + t + seed))
            * (
                1
                + 0.021 * cos(a * 3 + t + seed)
                + 0.011 * sin(5 * a + t * 3)
                + 0.012 * sin(8 * a + seed) * (1 - h)
            )
        )
        return p + r * (
            w * z
            + A * (0.058 * x * x)
            + d * (1.225 * (1 + h) - 0.134 * exp(-44 * t * t))
        )

    m = meshes[layer]
    start = len(m.verts)
    n, bands = (
        (56, 39) if feature else (18, 13) if close else [(9, 6), (6, 4), (4, 2)][lod]
    )
    m.add(p, -d, shade * 0.61)
    m.add(surf(0, 0), d, color((86, 49, 21)))
    for j in range(1, bands):
        t = pi * (1 - j / bands)
        for i in range(n):
            a = i * 2 * pi / n
            h = cos(t)
            q = surf(t, a)
            normal = unit(
                cross(
                    surf(t, a + 0.002) - surf(t, a - 0.002),
                    surf(t - 0.002, a) - surf(t + 0.002, a),
                )
            )
            g = clip01(
                0.38 - 0.58 * h + 0.1 * sin(4 * a + t) + 0.06 * sin(9 * a + t * 3)
            )
            pigment = shade * (
                0.91
                + 0.076 * sin(4 * a + seed + t)
                + 0.052 * sin(t * 4 + a * 7)
                + v(-0.069, 0.048)
            )
            blush = color((177, 119, 40) if stage > 0.55 else (138, 168, 53))
            c = pigment * (1 - 0.41 * g) + blush * 0.41 * g
            if t < 0.18:
                c *= 0.68
            m.add(q, normal, c)
            k = start + 2 + (j - 1) * n + i
            z = start + 2 + (j - 1) * n + (i + 1) % n
            if j == 1:
                m.idx.extend([start, z, k])
            else:
                m.quad(k - n, z - n, z, k)
            if j == bands - 1:
                m.idx.extend([start + 1, k, z])
    if not lod and layer != "Fallen":
        # Flattened ostiole surrounded by overlapping bracts.
        tip = surf(0, 0)
        orb(
            layer,
            tip + d * 0.042 * r,
            d,
            0.105 * r,
            0.061 * r,
            color((77, 36, 18)),
            10 if close else 6,
            3 if close else 2,
        )
        if close:
            if feature:
                # Fine sparse hairs on the epidermis.
                for k in range(430 if tree == 1 else 155):
                    t = acos(v(-0.93, 0.92))
                    a = v(0, 2 * pi)
                    loc = surf(t, a)
                    normal = unit(loc - p - d * r * 1.3)
                    point(
                        layer,
                        loc - normal * 0.000025,
                        loc + normal * v(0.000057, 0.000145) + A * 0.000043,
                        0.000022,
                        shade,
                        color((216, 201, 143)),
                    )
            for k in range(8):
                a = k * pi * 0.25
                u = A * cos(a) + B * sin(a)
                orb(
                    layer,
                    tip + d * r * 0.101 + u * r * 0.114,
                    unit(u + d * 0.65),
                    r * 0.051,
                    r * 0.084,
                    color((134, 65, 32) if stage > 0.5 else (119, 110, 43))
                    * v(0.76, 1.22),
                    6,
                    3,
                )
            for k in range(3):
                a = k * 2.094 + seed
                u = A * cos(a) + B * sin(a)
                point(
                    layer,
                    p - d * 0.001,
                    p + u * r * 0.37 + d * r * 0.253,
                    r * 0.105,
                    color((77, 92, 34)),
                    color((160, 113, 46)),
                )
            for k in range(390 if feature else 21):
                q = surf(acos(v(-0.92, 0.96)), v(0, 2 * pi))
                out = unit(q - p - d * r * 1.32)
                sz = r * v(0.003, 0.0119)
                orb(
                    layer,
                    q,
                    out,
                    sz,
                    sz * 0.27,
                    color((237, 188, 113) if stage > 0.5 else (175, 191, 101))
                    * v(0.63, 1.04),
                    4,
                    2,
                )


def clip01(a):
    return max(0.0, min(1.0, a))


positions = {}
layout = []


def truss(layer, base, w, key, hero=False):
    # Build one woody infructescence. Share its mesh at multiple bark sockets by node transforms.
    v = R.Random(18632 + key * 433 + tree * 92).uniform
    S = unit(cross(Y, w))
    occupied = []
    old = color((112, 71, 42))
    young = color((131, 137, 52))
    ripe = (
        [0.22, 0.25, 0.12, 0.28, 0.32, 0.20, 0.17, 0.27, 0.18, 0.37, 0.12, 0.33]
        if tree == 1
        else [0.84, 0.78, 0.92, 0.62, 0.26, 0.88, 0.74, 0.37, 0.81, 0.98, 0.60, 0.91]
    )[key]
    end = base + w * v(0.032, 0.051) - Y * 0.009
    count = 0
    tube(
        layer,
        [base - w * 0.022, base + w * 0.009, end],
        [0.019, 0.016, 0.009],
        10 if not lod else 4,
        [old * 0.57, old, old * 1.32],
    )
    orb(
        layer,
        base + w * 0.006,
        w,
        0.026,
        0.016,
        color((118, 83, 54)),
        11 if not lod else 5,
        5 if not lod else 2,
        0.12,
    )
    if lod:
        for _ in range(6):
            v(0.62, 1.16)
    else:
        for a in range(6):
            u = unit(S * cos(a) + Y * sin(a))
            p = base + w * 0.014 + u * 0.017
            orb(layer, p, unit(w + u * 0.71), 0.0063, 0.008, old * v(0.62, 1.16), 6, 3)
            orb(layer, p + w * 0.006, w, 0.0042, 0.002, old * 0.39, 6, 2)
    arms = [9, 5, 7, 4, 6, 8, 5, 4, 8, 7, 6, 9][key]
    length = v(0.81, 1.32)
    for j in range(arms):
        theta = 2.39996 * j + v(-0.27, 0.27) + key * 0.67
        toward = unit(S * cos(theta) + Y * sin(theta))
        reach = v(0.036, 0.062)
        tip = end + toward * reach + w * v(0.031, 0.078) - Y * v(0.036, 0.091) * length
        if j == 0:
            tip = end + w * 0.079 - Y * 0.051 - S * 0.011
        if j == 2:
            tip = end + w * 0.032 - Y * 0.118 + S * 0.025
        if j == 4:
            tip = end + w * 0.055 - Y * 0.011 - S * 0.04
        elbow = 0.58 * end + 0.42 * tip + toward * v(0.007, 0.021) + Y * 0.009
        spine = smooth([end, elbow, tip], 9)
        sel = [[0, 1, 2, 3, 4, 5, 6, 7, 8], [0, 2, 4, 6, 8], [0, 4, 8]][lod]
        tube(
            layer,
            spine[sel],
            np.linspace(0.0046, 0.0016, len(sel)),
            [6, 4, 3][lod],
            [old * (1 - u) + young * u for u in np.linspace(0, 1, len(sel))],
            cap=False,
        )
        for z in range(int(v(5.7, 8.7))):
            node = spine[[8, 6, 4, 7, 5, 3, 2, 8][z]]
            seed = 2881 + key * 1039 + j * 51 + z
            rv = R.Random(seed)
            stage = clip01(ripe + rv.uniform(-0.194, 0.116))
            if tree == 1:
                stage = min(0.41, stage)
            focus = hero and j == 0 and z == 0
            dry = seed % 39 == 0 and tree == 2 and not focus
            radius = rv.uniform(0.0083, 0.0125) * (0.88 + 0.12 * stage)
            if focus:
                radius = 0.0122
                stage = ripe
            if dry:
                radius *= 0.73
                stage = 1.25
            for attempt in range(36):
                ang = rv.uniform(-pi, pi)
                d = unit(w * rv.uniform(-0.8, 1) + S * sin(ang) + Y * (cos(ang) - 0.31))
                if focus and not attempt:
                    d = unit(w - Y * 0.81)
                q = node + d * rv.uniform(0.0088, 0.0136)
                center = q + d * 1.32 * radius
                if (center - base) @ w < 0.022:
                    continue
                if all(
                    (center - pt) @ (center - pt) > 1.074 * (radius + r) ** 2
                    for pt, r in occupied
                ):
                    break
            else:
                continue
            occupied.append((center, radius))
            count += 1
            if lod == 2:
                point(layer, node, q + d * 0.003, 0.00195, old, young)
                orb(layer, center, d, radius, 1.18 * radius, figshade(stage), 4, 2)
                continue
            if lod or not hero:
                tube(
                    layer,
                    [node, q],
                    [0.00151, 0.00115],
                    3,
                    [young * 0.72, young],
                    cap=False,
                )
            else:
                orb(layer, node, d, 0.0035, 0.003, old, 5, 3)
                tube(
                    layer,
                    [node, 0.48 * node + 0.52 * q + Y * 0.00078, q],
                    [0.00147, 0.00111, 0.00123],
                    6,
                    [young * 0.57, young * 0.76, young],
                    cap=False,
                )
            syconium("Detail" if focus else layer, q, d, radius, seed, stage)
    return count


def figshade(s):
    return color(
        (85, 51, 31)
        if s > 1
        else (
            (69, 121, 37)
            if s < 0.16
            else (
                (111, 144, 41)
                if s < 0.30
                else (
                    (145, 159, 54)
                    if s < 0.42
                    else (
                        (198, 143, 44)
                        if s < 0.57
                        else (
                            (211, 87, 29)
                            if s < 0.76
                            else (179, 48, 31) if s < 0.95 else (118, 33, 32)
                        )
                    )
                )
            )
        )
    )


def trunk_figs(lines, radii):
    # Intersect horizontal rays with the actual bark mesh. Cull faces outside each horizontal slice.
    xyz = np.asarray(meshes["Trunk"].verts)[:, :3]
    tri = xyz[np.asarray(meshes["Trunk"].idx).reshape(-1, 3)]
    lo = tri[:, :, 1].min(1)
    hi = tri[:, :, 1].max(1)

    def root(p, w):
        a, b, c = tri[(lo <= p[1]) & (hi >= p[1])].transpose(1, 0, 2)
        e = b - a
        g = c - a
        h = np.cross(w, g)
        den = (e * h).sum(1)
        den[abs(den) < 1.0e-15] = 1.0e-15
        rel = p - a
        t = np.cross(rel, e)
        u = (rel * h).sum(1) / den
        v = (t * w).sum(1) / den
        dist = (t * g).sum(1) / den
        valid = (u >= 0) & (v >= 0) & (u + v <= 1) & (dist > 0)
        if not valid.any():
            return None
        return p + w * dist[valid].min()

    counts = {}
    for key in range(1, 12):
        name = "Cluster" if key == 1 else "Cluster" + str(key)
        meshes[name] = Mesh()
        positions[name] = []
        counts[key] = truss(name, O, ray(0), key)
    target = 84 if tree == 1 else 158
    record = []
    front = []
    rand = R.Random(21849 + tree * 959)
    v = rand.uniform

    def place(k, y, angle, key, scale):
        line = lines[k]
        p = np.array([np.interp(y, line[:, 1], x) for x in line.T])
        w = ray(angle)
        base = root(p, w)
        if base is None:
            return False
        centre = base + scale * (w * 0.098 - Y * 0.074)
        if (
            not lod
            and record
            and (
                np.linalg.norm(np.array(record) - base, axis=1).min() < 0.123
                or np.linalg.norm(np.array(front) - centre, axis=1).min() < 0.14
            )
        ):
            return False
        if not record:
            number = truss("Specimen", base, w, 0, True)
        else:
            name = "Cluster" if key == 1 else "Cluster" + str(key)
            number = counts[key]
            positions[name].append(
                dict(
                    translation=base.tolist(),
                    rotation=[0.0, -sin(angle * 0.5), 0.0, cos(angle * 0.5)],
                    scale=[scale] * 3,
                )
            )
        if not lod:
            layout.append((k, y, angle, key, scale))
        record.append(base)
        front.append(centre)
        sitesInfo.append([0, 0, *centre.tolist(), *w.tolist(), number, key])
        return True

    # Irregular colonies follow old spurs, with clear stretches of bark between them.
    anchors = (
        [
            (1.44, 1.21),
            (2.16, 2.53),
            (2.85, 0.42),
            (1.08, 3.89),
            (1.77, 5.34),
            (3.3, 1.85),
            (2.33, 4.1),
            (1.17, 0.01),
        ]
        if tree == 1
        else [
            (1.58, 1.21),
            (2.54, 2.26),
            (2.02, 0.13),
            (1.17, 3.72),
            (2.66, 5.48),
            (3.41, 1.48),
            (1.81, 4.65),
            (1.12, 2.42),
        ]
    )
    if lod:
        for args in layout:
            if not place(*args):
                raise ValueError(args)
    else:
        layout.clear()
        for j, (y, a) in enumerate(anchors):
            place(0, y, a, [0, 5, 3, 8, 4, 2, 7, 11][j], 1.0)
        zones = [(0, y, a) for y, a in anchors]
        for k, line in enumerate(lines):
            for j in range(9 if not k else 5):
                zones.append(
                    (
                        k,
                        v(0.84 if not k else line[0, 1] + 0.54, line[-1, 1] * 0.73),
                        v(0, 2 * pi),
                    )
                )
        for it in range(2300):
            if len(record) >= target:
                break
            lower = len(record) < (0.63 * target)
            k, y, a = rand.choice(zones[:8] if lower else zones[8:])
            y += v(-0.51, 0.51)
            a += v(-0.84, 0.84)
            if y < (0.58 if tree == 1 else 0.89) or y < lines[k][0, 1] + 0.34:
                continue
            key = rand.randint(1, 11)
            if tree == 2 and key in (3, 4, 7) and rand.random() > 0.32:
                key = rand.choice([5, 8, 11, 9])
            place(k, y, a, key, v(0.87, 1.025))
    assert len(record) == target
    if not lod:
        # Raised bark lips and recessed centres where short limbs were shed.
        for k, line in enumerate(lines):
            for h in range(7):
                height = (
                    (1.21 if not k else line[0, 1] + 0.61) + h * 0.69 + v(-0.18, 0.18)
                )
                angle = 2.4 * h + 1.06 + k
                p = np.array([np.interp(height, line[:, 1], x) for x in line.T])
                w = ray(angle)
                socket = root(p, w)
                if (
                    socket is None
                    or np.linalg.norm(np.array(record) - socket, axis=1).min() < 0.114
                ):
                    continue
                m = meshes["Boughs"]
                side = unit(cross(Y, w))
                size = v(0.021, 0.052)
                for j, (r, depth, shade) in enumerate(
                    [
                        (1.35, -0.76, 0.68),
                        (1.04, 0.21, 0.81),
                        (0.82, 0.37, 1.22),
                        (0.65, 0.27, 0.79),
                        (0.51, 0.17, 0.42),
                        (0.34, 0.15, 0.39),
                        (0.23, 0.18, 0.68),
                        (0.017, 0.22, 0.47),
                    ]
                ):
                    for i in range(19):
                        a = i * pi / 9
                        u = Y * sin(a) + side * cos(a)
                        q = socket + size * (
                            r
                            * (1 + 0.1 * sin(a * 3 + height))
                            * (1.28 * Y * sin(a) + side * cos(a))
                            + w * (depth + 0.055 * sin(a * 4))
                        )
                        m.add(
                            q,
                            unit(w + u * (1 if j < 2 else -0.45)),
                            bark * shade,
                            i / 18,
                            0.04 + j * 0.029,
                        )
                        if j and i:
                            ix = len(m.verts) - 1
                            m.quad(ix - 20, ix - 19, ix, ix - 1)
                ix = len(m.verts) - 19
                for t in range(1, 17):
                    m.idx.extend([ix, ix + t, ix + t + 1])
        for j in range(12 if tree == 1 else 52):
            w = ray(v(0, 6.28))
            p = w * v(1.06, 3.33) + Y * 0.011
            syconium(
                "Fallen",
                p,
                ray(v(0, 6.28)),
                v(0.0078, 0.011),
                9316 + j,
                v(0.76, 1.36) if tree == 2 else v(0.08, 0.39),
            )
            orb("Fallen", p - Y * 0.008, Y, 0.014, 0.0016, color((65, 47, 26)), 7, 2)
    print(
        "trusses",
        tree,
        lod,
        len(record),
        sum(p[8] for p in sitesInfo),
        [p[8] for p in sitesInfo[:12]],
        file=sys.stderr,
    )


def section():
    # A longitudinal half syconium, with an inward-facing floral lining.
    m = meshes["Cut"]
    Z = ray(pi / 2)
    v = R.Random(6511).uniform
    wall = color((137, 162, 66) if tree == 1 else (197, 57, 26))

    def at(t, a, inner=False):
        x = sin(t)
        h = cos(t)
        wide = x * (1 + 0.18 * h - 0.44 * max(0, -h) ** 2.7)
        if inner:
            wide *= 0.782
        radius = 0.012 * wide * (1 + 0.02 * sin(3 * a + 2 * t) + 0.017 * cos(5 * a + t))
        height = 0.01443 * h * (0.786 if inner else 1.0)
        return np.array([cos(a) * radius + 0.00062 * x * x, -height, -sin(a) * radius])

    rows = 32
    cols = 36
    outer = color((248, 215, 154))
    rose = color((198, 120, 83) if tree == 1 else (169, 53, 46))
    for inner in [False, True]:
        for i in range(rows + 1):
            t = 0.096 + (pi - 0.18) * i / rows
            for j in range(cols + 1):
                a = j * pi / cols
                normal = unit(
                    cross(
                        at(t + 0.001, a, inner) - at(t - 0.001, a, inner),
                        at(t, a + 0.001, inner) - at(t, a - 0.001, inner),
                    )
                )
                if not inner:
                    normal = -normal
                m.add(
                    at(t, a, inner), normal, (rose if inner else wall) * v(0.78, 1.095)
                )
                if i and j:
                    k = len(m.verts) - 1
                    m.quad(k - cols - 2, k - cols - 1, k, k - 1)
    for side in (0, pi):
        for i in range(65):
            t = 0.096 + (pi - 0.18) * i / 64
            A = at(t, side)
            B = at(t, side, True)
            for j, (u, tint) in enumerate(
                [
                    (0, wall),
                    (0.096, wall * 1.16),
                    (0.164, outer * 0.81),
                    (0.42, outer),
                    (0.77, outer * 0.92),
                    (0.97, rose * 1.46),
                    (1, rose),
                ]
            ):
                m.add(
                    A * (1 - u) + B * u + Z * 0.00014 * sin(pi * u),
                    Z,
                    tint * v(0.84, 1.14),
                )
                if i and j:
                    k = len(m.verts) - 1
                    m.quad(k - 8, k - 7, k, k - 1)
    # Pore lined by bracts. Staminate flowers concentrate around the ostiole.
    for sign in (-1, 1):
        for n in range(6):
            q = np.array([0.00132 * sign, -0.01432 + 0.00042 * n, -0.00028])
            point(
                "Cut",
                q,
                q + Y * 0.00057 - ray(0) * 0.00116 * sign,
                0.000419,
                color((142, 69, 32)),
                color((202, 126, 51)),
            )
    orb("Cut", Y * 0.01186, Z, 0.00187, 0.00037, outer, 12, 5)
    for j in range(15):
        q = at(0.119 + j * 0.029, pi * (0.05 + 0.9 * (j % 2)), True)
        point("Cut", q, q * 0.36 - Y * 0.0085, 0.00041, rose * 0.91, outer * 0.78)
    for j in range(358 if tree == 1 else 415):
        t = acos(v(-0.98, 0.956))
        a = 0.04 + (pi - 0.08) * ((j * 0.618034) % 1)
        a += v(-0.029, 0.029)
        q = at(t, a, True)
        w = unit(
            -q * 0.8 - Y * 0.0014 + Z * 0.00044 + ray(4.0 * a, v(-0.91, 0.92)) * 0.0017
        )
        male = t < 0.66
        bloom = color(
            (229, 181, 81)
            if male
            else ((238, 202, 119) if tree == 1 else (232, 132, 91))
        )
        length = v(0.00082, 0.0017) if male else v(0.00155, 0.0029)
        tip = q + w * length
        tube("Cut", [q, tip], [0.00017, 0.000092], 3, [rose, outer], cap=False)
        orb(
            "Cut",
            q + w * length * 0.54,
            w,
            0.00043,
            v(0.00049, 0.00088),
            bloom * v(0.53, 1.2),
            5,
            3,
        )
        if male:
            for sign in [-1, 1]:
                orb(
                    "Cut",
                    tip + ray(a) * sign * 0.00018,
                    w,
                    0.00018,
                    0.00026,
                    color((250, 204, 97)),
                    5,
                    2,
                )
        else:
            if tree == 1:
                point("Cut", tip, tip + w * 0.00042, 0.00014, outer, rose * 1.32)
            else:
                orb(
                    "Cut",
                    tip,
                    w,
                    0.00029,
                    0.00036,
                    color((228, 169, 93)) * v(0.64, 1.15),
                    5,
                    3,
                )
    tube(
        "Cut",
        [Y * 0.013, Y * 0.016, Y * 0.0215 + ray(0.21) * 0.003],
        [0.00183, 0.00108, 0.00131],
        10,
        [wall, color((117, 123, 39)), color((134, 107, 53))],
    )


import manifold3d as solid
import pymeshlab as ml
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components


def normalize(a):
    return a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1.0e-19)


def stem(points, widths, sides, seed, kind=1):
    # Rotation-minimizing frames: the same longitudinal ridges run through each bend.
    P = np.asarray(points, dtype=float)
    D = normalize(np.gradient(P, axis=0))
    a, b = axis(D[0])
    basis = []
    for d in D:
        a = unit(a - d * (a @ d))
        basis.append([a, cross(d, a)])
    phi = np.arange(sides) * 2 * pi / sides + 0.49 * seed
    W = np.stack((np.cos(phi), np.sin(phi)), axis=1) @ np.asarray(basis)
    h = np.linspace(0, 1, len(P))[:, None]
    ridges = (
        1.0
        + (0.033 if kind == 0 else 0.018) * np.sin(5 * phi + 0.5 * seed + h * 4)
        + 0.017 * np.cos(3 * phi + h * 2.3 + seed)
    )
    if kind == 0:
        ridges += 0.022 * np.sin(11 * phi - h * 8) + 0.19 * np.cos(
            7 * phi + 1.6 * h
        ) * np.exp(-np.maximum(0, P[:, 1:2]) * 1.93)
    X = (P[:, None] + W * (ridges * np.array(widths)[:, None])[:, :, None]).reshape(
        -1, 3
    )
    # Both ends are closed before union, including the narrow side of each fork.
    X = np.vstack((X, P[0] - D[0] * widths[0] * 0.3, P[-1] + D[-1] * widths[-1] * 0.62))
    key = (len(P), sides)
    if key not in indices:
        a = np.arange((len(P) - 1) * sides)
        b = a + 1 - sides * ((a + 1) % sides == 0)
        c = np.arange(sides)
        d = (c + 1) % sides
        k = len(P) * sides
        indices[key] = np.ascontiguousarray(
            np.vstack(
                [
                    np.c_[a, b, b + sides],
                    np.c_[a, b + sides, a + sides],
                    np.c_[c * 0 + k, d, c],
                    np.c_[c * 0 + k + 1, c + k - sides, d + k - sides],
                ]
            ),
            np.uint64,
        )
    # Each new shoot must meet the existing structure in exactly one contiguous patch.
    # Steer it around unrelated limbs instead of welding two distant twigs into a loop.
    from scipy.spatial.transform import Rotation

    count = len(woodparts)
    for trial in range(60):
        mat = (
            np.eye(3)
            if trial == 0
            else Rotation.from_rotvec(
                unit(ray(2.4 * trial + seed, sin(trial * 1.754)))
                * min(1.66, 0.067 * (trial**0.86))
            ).as_matrix()
        )
        pts = (X - P[0]) @ mat.T + P[0]
        item = solid.Manifold(solid.Mesh64(np.ascontiguousarray(pts), indices[key]))
        lo = pts.min(0)
        hi = pts.max(0)
        overlaps = np.flatnonzero(
            ((boxLow[:count] < hi) & (boxHigh[:count] > lo)).all(axis=1)
        )
        contacts = []
        valid = True
        for j in overlaps:
            patch = item ^ woodparts[j]
            if not patch.is_empty():
                if len(patch.decompose()) != 1:
                    valid = False
                    break
                contacts.append(patch)
        if count and not contacts:
            valid = False
        if valid and len(contacts) > 1:
            join = solid.Manifold.batch_boolean(contacts, solid.OpType.Add)
            valid = len(join.decompose()) == 1 and join.genus() == 0
        if valid or kind == 0:
            break
    else:
        print("no open direction", tree, lod, count, file=sys.stderr)
    boxLow[count] = lo
    boxHigh[count] = hi
    woodparts.append(item)
    centers = (P - P[0]) @ mat.T + P[0]
    # Project the grain across the branch, never along its length.
    from scipy.spatial import cKDTree

    if not count:
        rootu = 0.0
    else:
        ix = np.argmin(np.sum((uCenter[: uCount[0]] - centers[0]) ** 2, axis=1))
        rootu = uVal[ix] + (centers[0] - uCenter[ix]) @ uDir[ix]
    U = np.array(basis)[:, 0] @ mat.T
    k = uCount[0]
    for a0, b0, s0, s1 in zip(centers[:-1], centers[1:], U[:-1], U[1:]):
        t = np.arange(max(1, ceil(np.linalg.norm(b0 - a0) / 0.03)))[:, None]
        t = t / len(t)
        n = len(t)
        uCenter[k : k + n] = a0 + (b0 - a0) * t
        uVal[k : k + n] = rootu
        uDir[k : k + n] = s0 + (s1 - s0) * t
        k += n
    uCount[0] = k
    return mat


def fuse():
    # Suppress all internal end caps and any overlapping surfaces at branch sockets.
    union = solid.Manifold.batch_boolean(woodparts, solid.OpType.Add)
    assert union.status() == solid.Error.NoError, union.status()
    scale = 0.39 if tree == 0 else 1.0
    print(
        "raw",
        tree,
        lod,
        len(union.decompose()),
        union.num_tri(),
        union.genus(),
        file=sys.stderr,
    )
    union = union.as_original().simplify(scale * 0.000027)
    pieces = union.decompose()
    if len(pieces) > 1:
        pieces.sort(key=lambda x: -x.volume())
        for scrap in pieces[1:]:
            assert abs(scrap.volume()) < 1.0e-7, (
                tree,
                lod,
                len(pieces),
                scrap.volume(),
            )
        union = pieces[0]
    m = union.to_mesh64()
    X = np.array(m.vert_properties[:, :3], dtype=np.float64)
    F = np.array(m.tri_verts, dtype=np.int32)
    import igl

    target = [[10200, 5100, 2150], [33800, 15700, 6490], [41000, 21000, 8650]][tree][
        lod
    ]
    X, F, _, _ = igl.qslim(X, F, target, True)
    origin = X.copy()

    def graph():
        a = F.flatten()
        b = F[:, [1, 2, 0]].flatten()
        adj = csr_matrix((np.ones(len(a)), (a, b)), shape=(len(X), len(X)))
        assert connected_components(adj, directed=False)[0] == 1
        assert (adj != adj.T).nnz == 0 and adj.max() == 1
        return a, b, adj

    a, b, adj = graph()
    # Smooth the collar and bark ridge locally, limiting shrinkage on young twigs.
    lengths = np.linalg.norm(X[a] - X[b], axis=1)
    step = np.full(len(X), 1.0e3)
    np.minimum.at(step, a, lengths)
    w = 1.0 / np.maximum(lengths, scale * 0.00018)
    M = csr_matrix((w, (a, b)), shape=adj.shape)
    S = M.sum(axis=1).A
    for lam in [0.55, 0.44, 0.34, -0.27, 0.33]:
        delta = M @ X / S - X
        dist = np.linalg.norm(delta, axis=1)
        X += (
            lam
            * delta
            * np.minimum(1.0, 0.58 * step / np.maximum(dist, 1e-10))[:, None]
        )
    # Keep the initial position in a narrow gap where fairing might bridge the two sides.
    for it in range(18):
        X = X.astype("f4").astype(float)
        ms = ml.MeshSet()
        ms.add_mesh(ml.Mesh(X, F))
        ms.compute_selection_by_self_intersections_per_face()
        bad = ms.current_mesh().face_selection_array()
        if not bad.any():
            break
        ix = np.unique(F[bad])
        X[ix] = origin[ix]
    assert not bad.any()
    A, B, C = X[F].transpose(1, 0, 2)
    N = normalize(np.cross(B - A, C - A))
    normals = np.zeros_like(X)
    for i in range(3):
        delta = X[F[:, (i + 1) % 3]] - X[F[:, i]]
        prev = X[F[:, (i - 1) % 3]] - X[F[:, i]]
        angles = np.arccos((normalize(delta) * normalize(prev)).sum(1).clip(-1, 1))
        np.add.at(normals, F[:, i], N * angles[:, None])
    normals = normalize(normals)
    x, y, z = X.T
    tone = (
        0.94
        + 0.104 * np.sin(18 * x + 3 * y + 7 * z)
        + 0.083 * np.sin(11 * z + 18 * x + 1.3 * y)
        + 0.046 * np.cos(30 * z - 7 * y)
    )
    damp = np.maximum(0, 1 - y / 0.73).clip(0, 1)
    rgb = bark * (tone * (1 - 0.34 * damp))[:, None] + color((68, 91, 39)) * (
        0.46 * damp[:, None]
    )
    # Continuous coordinates across the welds. The first half of the atlas is bark.
    uv = np.c_[
        0.86 * x + 0.61 * z + 0.086 * np.sin(1.9 * y + 2 * z),
        0.25 + 0.222 * np.sin(y * 1.07 - 0.46 * z - 0.19 * x),
    ]
    from scipy.spatial import cKDTree

    d, ix = cKDTree(uCenter[: uCount[0]]).query(X, k=4)
    weights = 1.0 / (d + 0.002) ** 3
    grain = uVal[ix] + np.sum((X[:, None] - uCenter[ix]) * uDir[ix], axis=2)
    uv[:, 0] = 0.86 * (grain * weights).sum(1) / weights.sum(1)
    part = meshes["Trunk"]
    part.verts = np.c_[X, normals, rgb, np.ones(len(X)), uv]
    part.idx = F.flatten().tolist()
    assert np.min(np.linalg.norm(np.cross(B - A, C - A), axis=1)) > 1e-11
    print("joints", tree, lod, len(woodparts), len(F), flush=True, file=sys.stderr)


indices = {}
woodparts = []


boxLow = np.zeros((1600, 3))
boxHigh = boxLow.copy()
uCount = [0]
uVal = np.zeros(115000)
uDir = np.zeros((115000, 3))
uCenter = uDir.copy()


def model(i):
    global tree, meshes, bark
    tree = i
    sitesInfo.clear()
    positions.clear()
    shoots.clear()
    leafmeta.clear()
    meshes = {
        k: Mesh()
        for k in [
            "Trunk",
            "Roots",
            "Boughs",
            "Twigs",
            "Leaves",
            "ShowLeaf",
            "ShowStalk",
            "Detail",
            "Specimen",
            "Cluster",
            "Fallen",
            "Litter",
        ]
    }
    bark = color([(143, 124, 94), (137, 122, 106), (118, 109, 94)][i])
    radius = [0.063, 0.259, 0.449][i]
    scale = [0.474, 1.18, 1.56][i]
    axes = [
        [
            [
                (0, -0.03, 0),
                (0.012, 0.33, 0),
                (0.091, 0.79, 0.032),
                (0.058, 1.28, -0.05),
                (-0.11, 2.12, 0.01),
                (-0.16, 2.71, 0.146),
                (-0.094, 3.13, 0.117),
            ]
        ],
        [
            [
                (0, -0.12, 0),
                (-0.04, 0.63, 0.03),
                (-0.018, 1.57, -0.02),
                (0.089, 2.78, 0.11),
                (0.27, 3.71, 0.089),
                (0.615, 4.94, -0.05),
                (0.793, 6.1, -0.26),
                (0.708, 7.2, -0.133),
                (0.34, 8.4, 0.14),
                (0.08, 9.38, 0.34),
            ],
            [
                (0.18, 3.49, 0.1),
                (-0.38, 4.31, 0.32),
                (-0.96, 4.89, 0.53),
                (-1.52, 5.75, 0.66),
                (-1.79, 6.7, 0.44),
                (-2.18, 7.75, 0.17),
            ],
        ],
        [
            [
                (0, -0.18, 0),
                (0.083, 0.62, -0.03),
                (0.236, 1.74, 0.14),
                (0.18, 2.72, 0.25),
                (-0.023, 3.91, 0.15),
                (-0.604, 5.13, 0.24),
                (-1.18, 6.19, 0.4),
                (-1.6, 7.51, 0.36),
                (-2.6, 8.94, 0.07),
                (-3.36, 9.89, 0.42),
                (-3.81, 10.89, 0.2),
            ],
            [
                (0.196, 2.56, 0.244),
                (0.807, 3.68, 0.62),
                (1.97, 4.51, 0.66),
                (2.94, 5.12, 0.48),
                (3.61, 6.2, 0.21),
                (3.94, 7.56, -0.21),
                (4.84, 8.72, -0.31),
                (5.24, 9.93, -0.16),
            ],
            [
                (0.062, 3.48, 0.21),
                (0.14, 4.95, -0.52),
                (0.78, 6.38, -1.49),
                (1.24, 7.94, -1.947),
                (0.89, 9.41, -2.11),
                (0.26, 10.63, -2.37),
                (0.41, 12.57, -2.17),
            ],
        ],
    ][i]
    lines = []
    radii = []
    woodparts.clear()
    uCount[0] = 0
    for j, pts in enumerate(axes):
        if j:
            # Use an actual centre of the parent instead of a point offset from the stem.
            pts = [
                lines[0][np.argmin(np.linalg.norm(lines[0] - pts[0], axis=1))]
            ] + pts[1:]
        curve0 = smooth(pts, [79, 79, 79][lod])
        knots = [0, 0.08, 0.23, 0.36, 0.49, 0.69, 0.91, 1.0]
        sizes = (
            [1.93, 1.19, 0.946, 0.831, 0.686, 0.56, 0.337, 0.121]
            if not j
            else [1.21, 1.03, 0.866, 0.697, 0.58, 0.449, 0.27, 0.142]
        )
        rr = (
            radius
            * [1, 0.692, 0.604][j]
            * np.interp(np.linspace(0, 1, len(curve0)), knots, sizes)
        )
        if i == 2 and j == 0:
            rr *= 1 + 0.203 * np.exp(-(((curve0[:, 1] - 2.77) / 0.87) ** 2))
        lines.append(curve0)
        radii.append(rr)
        stem(curve0, rr, [22, 13, 9][lod], 401 + j, 0)

    for j in range([7, 10, 13][i]):
        v = R.Random(135 + j + 99 * i).uniform
        a = j * 2 * pi / [7, 10, 13][i] + v(-0.27, 0.27)
        d = ray(a)
        s = ray(a + pi * 0.5)
        r = radius * v(0.23, 0.58) * (0.62 if not i else 1)
        L = radius * v(3.35, 8.18) * (0.59 if not i else 1)
        h = radius * v(1.65, 4.32)
        path = [
            Y * h + d * radius * 0.48,
            d * radius * 1.02 + Y * h * 0.51,
            d * L * 0.44 + Y * r * 0.58 + s * r * v(-0.5, 0.5),
            d * L * 0.77 + Y * r * v(-0.31, 0.02) + s * r * v(-1.72, 1.72),
            d * L - Y * r * 0.22,
        ]
        wood(
            "Roots",
            path,
            [r * 0.61, r, r * 0.64, r * 0.26, 0.004],
            [15, 8, 5][lod],
            [19, 8, 5][lod],
            j,
        )
        if lod < 2:
            for k in (2, 3):
                q = path[k]
                arm = ray(a + (-1) ** k * v(0.69, 1.44))
                wood(
                    "Roots",
                    [
                        q,
                        q + arm * r * 1.39 - Y * q[1] * 0.78,
                        q + arm * r * 2.83 + d * 0.12 - Y * (q[1] + 0.017),
                    ],
                    [r * 0.48, r * 0.21, 0.003],
                    5,
                    6,
                    j + 7,
                )
    # Independent growth directions and staggered laterals, with a dominant extension.
    n = [15, 30, 36][i]
    for j in range(n):
        v = R.Random(2291 * i + j + 124).uniform
        sub = j % len(lines)
        line = lines[sub]
        level = j // len(lines)
        levels = (n - 1 - sub) // len(lines)
        t = (level + v(-0.22, 0.22) * (0 < level < levels)) / levels
        a = j * 2.39996 + v(-0.44, 0.44) + 0.375
        if i == 1:
            a = [0.08, 3.24][sub] + v(-1.68, 1.68)
        if i == 2:
            a = (
                (1.48 + v(-0.96, 0.96))
                if j in (11, 17, 23, 29, 32)
                else [pi, 0.0, 4.71][sub] + v(-1.49, 1.49)
            )
        start = [0.211, 0.294, 0.39][i]
        at = round((len(line) - 1) * (start + (1 - start) * t))
        base = line[at]
        R0 = radii[sub][at]
        parent = unit(line[min(len(line) - 1, at + 1)] - line[at - 1])
        extent = [
            0.641 + 0.26 * sin(t * pi) - 0.52 * t,
            2.12 + 1.5 * sin(t * pi) - 1.48 * t**2,
            3.37 + 1.33 * sin(t * pi) - 2.47 * t * t,
        ][i] * v(0.83, 1.17)
        side = ray(a + pi / 2)
        rise = scale * v(0.42, 1.26) + 0.29 * t
        if i == 2 and j % 3 == 1:
            rise -= 0.59 * scale * (1 - t)
        delta = (
            ray(a) * extent
            + Y * rise
            + ray(0.32) * (0.42 if i == 1 else 0.05) * sin(pi * t)
        )
        # Begin by following the grain of the parent, then arc outward and up.
        r = min(
            R0 * (0.92 if at == len(line) - 1 else 0.599),
            [0.022, 0.09, 0.151][i] * (1 - 0.613 * t) * v(0.84, 1.12),
        )
        t0 = unit(delta + parent * (0.26 * extent) + Y * 0.16 * scale)
        if at == len(line) - 1:
            t0 = unit(t0 + parent * 1.31)
        dist = np.linalg.norm(delta)
        out = base + t0 * min(0.296 * dist, 1.95 * R0)
        path = [base, out]
        for u in (0.397, 0.67, 0.86, 1.0):
            path.append(
                base
                + delta * u
                + Y * scale * (0.094 * sin(2 * pi * u) + v(-0.041, 0.041))
                + side * min(scale, extent) * v(-0.109, 0.109)
            )
        branch = smooth(path, 32)
        along = np.linspace(0, 1, len(branch))
        # A continuous collar supported underneath the limb, no extra sleeve.
        lengths = np.r_[0, np.cumsum(np.linalg.norm(np.diff(branch, axis=0), axis=1))]
        wr = r * np.interp(
            along,
            [0, 0.19, 0.41, 0.66, 0.84, 1],
            [1, 0.908, 0.765, 0.559, 0.396, 0.192],
        )
        flare = np.exp(-(((lengths - R0 * 0.79) / (r * 1.26)) ** 2))
        wr *= 1 + (0.1 if t == 1 else 0.47) * flare
        branch -= Y[None, :] * (flare * r * 0.22)[:, None]
        count = [4, 6, 6][i] - (j % 3 == 1) + (j % 5 == 1)
        sites = np.rint(np.linspace(7, 31, count)).astype(int)
        use = np.unique(np.r_[np.arange(0, 32, [1, 2, 4][lod]), sites])
        turn = stem(branch[use], wr[use], [11, 7, 5][lod], 17 + j)
        branch = (branch - branch[0]) @ turn.T + branch[0]
        for k, idx in enumerate(sites):
            seed = 1721 + 935 * i + j * 93 + k * 9
            v = R.Random(seed).uniform
            q = branch[idx]
            ax = unit(q - branch[idx - 1])
            a2 = a + (-1) ** k * v(0.69, 1.64)
            way = unit(ray(a2, v(-0.12, 1.11)) + 0.23 * ax)
            if tree and j % 5 == 2 and k == 2:
                way = unit(way - Y * 1.12)
            if k == count - 1:
                way = unit(way * 0.55 + ax)
            reach = scale * v(0.59, 1.117) * (0.74 + 0.27 * (1 - t))
            E = q + way * reach + Y * 0.169 * reach
            M = (
                0.53 * q
                + 0.47 * E
                + Y * reach * v(-0.117, 0.03)
                + side * reach * v(-0.098, 0.098)
            )
            first = (
                q + unit(way + ax * (0.61 if k < count - 1 else 1.19)) * reach * 0.167
            )
            shaft = smooth([q, first, M, E], 11)
            width = min(0.026 * scale, wr[idx] * (0.81 if k == count - 1 else 0.464))
            rad = width * np.array(
                [
                    1.18,
                    1.02,
                    0.899,
                    0.802,
                    0.716,
                    0.613,
                    0.524,
                    0.46,
                    0.364,
                    0.246,
                    0.164,
                ]
            )
            total = (
                [3, 4, 4][i]
                + (seed % 4 == 0)
                - (seed % 5 == 0)
                - (lod == 2 and seed % 2 == 0)
            )
            nodes = np.rint(np.linspace(4, 10, total)).astype(int)
            keep = np.unique(np.r_[np.arange(0, 11, [2, 4, 7][lod]), nodes])
            turn = stem(shaft[keep], rad[keep], [7, 5, 4][lod], seed)
            shaft = (shaft - q) @ turn.T + q
            for h, node in enumerate(nodes):
                if (seed * 19 + h) % 31 == 0 and not (not tree and j == 0):
                    continue
                twig_axis = unit(shaft[node] - shaft[node - 1])
                twig_size = rad[node] * (0.86 if node == 10 else 0.548)
                spray(
                    shaft[node],
                    a2 + v(-1.96, 1.96),
                    scale * v(0.23, 0.478),
                    seed + h,
                    t,
                    j == 0 and k == count - 1 and h == 2,
                    twig_axis,
                    twig_size,
                )
    if not i:
        shoot = np.array(
            [
                lines[0][-1] + Y * 0.14 * j + ray(j * 1.2) * 0.01 * (j > 0)
                for j in range(6)
            ]
        )
        turn = stem(shoot, np.linspace(0.0058, 0.0019, 6), 6, 48)
        shoot = (shoot - shoot[0]) @ turn.T + shoot[0]
        shoots.append((shoot[3], unit(shoot[5] - shoot[3]), 0.246, 232, 1))
    fuse()
    crown()
    if not lod:
        v = R.Random(25 + i).uniform
        for j in range([31, 96, 121][i]):
            sz = v(0.091, 0.167)
            p = (
                ray(
                    j * 2.3999
                    if j % 3 == 1
                    else [1.2, 3.7, 5.2][j % 3] + v(-0.55, 0.55)
                )
                * scale
                * v(0.21, 2.19)
                + Y * 0.007
            )
            leafcard(
                p,
                ray(v(0, 6.28)),
                sz,
                sz * 0.28,
                color((128, 79, 28) if j % 2 else (153, 114, 48)) * v(0.62, 1.19),
                0,
                0,
                False,
                "Litter",
            )
    if i:
        trunk_figs(lines, radii)
        if not lod:
            meshes["Cut"] = Mesh()
            section()


def export(name):
    buf = bytearray()
    views = []
    acc = []
    parts = []
    materials = []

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
                **kwargs,
            )
        )
        return len(acc) - 1

    png = view(texture)
    for layer, m in meshes.items():
        if not len(m.verts):
            continue
        a = np.array(m.verts, np.float32)
        n = len(a)
        pos = a[:, :3]
        normal = a[:, 3:6]
        col = (255 * a[:, 6:10]).round().clip(0, 255).astype("uint8")
        idx = np.array(m.idx, np.uint16 if n < 65536 else np.uint32)
        uv = a[:, 10:]
        attrs = dict(
            POSITION=accessor(
                pos, "VEC3", 5126, min=pos.min(0).tolist(), max=pos.max(0).tolist()
            ),
            NORMAL=accessor(normal, "VEC3", 5126),
            COLOR_0=accessor(col, "VEC4", 5121, normalized=True),
        )
        pbr = dict(
            metallicFactor=0,
            roughnessFactor=(
                0.56 if layer.startswith("Leaves") or layer == "ShowLeaf" else 0.86
            ),
        )
        mat = dict(name=layer, doubleSided=True, pbrMetallicRoughness=pbr)
        if (layer.startswith("Leaves") and lod == 2) or layer == "Litter":
            mat.update(alphaMode="MASK", alphaCutoff=0.34)
        if layer.startswith("Leaves") or layer in (
            "Trunk",
            "Roots",
            "Boughs",
            "Litter",
            "ShowLeaf",
        ):
            attrs["TEXCOORD_0"] = accessor(uv, "VEC2", 5126)
            pbr["baseColorTexture"] = {"index": 0}
        if layer.startswith("Cluster") or layer in ("Specimen", "Detail", "Fallen"):
            pbr["roughnessFactor"] = 0.67
        parts.append(
            dict(
                name=layer,
                primitives=[
                    dict(
                        attributes=attrs,
                        material=len(materials),
                        indices=accessor(idx, "SCALAR", 5123 if n < 65536 else 5125),
                    )
                ],
            )
        )
        if layer.startswith("Leaves"):
            parts[-1]["extras"] = dict(leafJoints=leafmeta[layer], far=lod == 2)
        if layer == "Cluster":
            parts[-1]["extras"] = dict(sites=sitesInfo)
        materials.append(mat)
    gltf = dict(
        asset={"version": "2.0", "generator": "Bach Nong Chi - Sung rung V3"},
        scene=0,
        scenes=[dict(nodes=list(range(len(parts))))],
        nodes=[dict(mesh=i, name=m["name"]) for i, m in enumerate(parts)],
        meshes=parts,
        accessors=acc,
        bufferViews=views,
        buffers=[dict(byteLength=len(buf))],
        materials=materials,
        textures=[{"source": 0}],
        images=[dict(mimeType="image/png", bufferView=png)],
    )
    nodes = []
    for i, m in enumerate(parts):
        for number, trans in enumerate(positions.get(m["name"], [{}])):
            nodes.append(
                dict(
                    mesh=i,
                    name=m["name"] + ("-%03d" % number if number else ""),
                    **trans,
                )
            )
    gltf["nodes"] = nodes
    gltf["scenes"][0]["nodes"] = list(range(len(nodes)))
    if "Cut" in meshes:
        gltf["scenes"][0]["nodes"].pop()
        gltf["scenes"].append(
            dict(name="Longitudinal section (illustration)", nodes=[len(nodes) - 1])
        )
    b = json.dumps(gltf, separators=(",", ":")).encode()
    b += b" " * (-len(b) % 4)
    glb = (
        struct.pack("<4sIII4s", b"glTF", 2, len(buf) + len(b) + 28, len(b), b"JSON")
        + b
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )
    (OUT / (name + ".glb")).write_bytes(glb)
    print(
        name,
        len(glb),
        sum(len(meshes[parts[node["mesh"]]["name"]].idx) // 3 for node in nodes),
        flush=True,
    )


for i, name in enumerate(names):
    if len(sys.argv) > 1 and str(i) not in sys.argv:
        continue
    for lod in (0, 1, 2):
        if "near" in sys.argv and lod:
            continue
        model(i)
        export(name + (f"-lod{lod}" if lod else ""))
