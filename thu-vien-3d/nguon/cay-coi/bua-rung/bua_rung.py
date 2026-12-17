from math import *
import random as R, json, struct, io, sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = Path(__file__).resolve().parent / "build"
OUT.mkdir(exist_ok=True)
names = ["bua-rung-non", "bua-rung-hoa", "bua-rung-qua"]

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
    rng = np.random.default_rng(228)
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
        - 121 * fissure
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
        w = ((-A * dy + B * dx) / L + 0.007 * np.sin(t * 6)) / (0.179 * width)
        edge = (
            np.sin(np.pi * np.clip((t - 0.05) / 0.95, 0, 1)) ** 0.84
            * (0.95 + 0.29 * (t - 0.5))
            * (1 - 0.18 * t**7)
        )
        mask = (abs(w) < edge) | ((t > 0) & (t < 0.15) & (abs(w) < 0.035))
        rib = np.abs(((t - 0.135 * abs(w) - 0.075 * w * w) * 13 + 0.5) % 1 - 0.5)
        c = 205 + 22 * t + 9 * np.cos(3.3 * w) + 12 * (w > 0)
        c += 49 * np.exp(-((rib / 0.067) ** 2)) * (1 - 0.56 * abs(w)) + 62 * np.exp(
            -((w / (0.026 + 0.021 * (1 - t))) ** 2)
        )
        c += 3 * rng.normal(size=c.shape) + 5 * np.cos(t * 74 - abs(w) * 22)
        return mask, c

    def place(x0, y0, mask, v):
        h, w = mask.shape
        block = b[y0 : y0 + h, x0 : x0 + w]
        block[mask, :3] = np.clip(v[mask, None], 64, 255)
        block[mask, 3] = 255

    X = (x - 0.25) * 2
    T = 1 - y
    place(0, 512, *blade(X[:, :256], T[:, :256], (0, 1), 1.92))
    # Paired leaf sprays for distant views, all attached to the centre stalk
    B, A = np.mgrid[:256, :256] / 255
    A -= 0.5
    B = 1 - B
    mask = (abs(A) < 0.009) & (B < 0.87)
    place(256, 512, mask, 180 + 0 * A)
    for i in range(10):
        t = 0.059 + (i // 2) * 0.149
        tip = (
            (-1) ** i * (0.409 - 0.19 * t**3) * rng.uniform(0.79, 1.06),
            (0.056 + 0.221 * t + rng.uniform(-0.073, 0.08)),
        )
        mask, c = blade(A, B - t, tip, 1.03)
        place(256, 512, mask, c * (0.86 + 0.21 * t))
    place(256, 512, *blade(A, B - 0.68, (0.033, 0.305), 1.06))
    # Fine venation, mapped separately onto both halves of the specimen leaf
    v, u = np.mgrid[:256, :256] / 255
    x = abs(2 * u - 1)
    vein = (
        v
        - 0.011 * np.sin(x * 8)
        - 0.116 * x**1.55 * (1 - v * 0.41)
        + 0.004 * np.sin(v * 25)
    ) * 14
    cap = np.abs((vein + 0.5) % 1 - 0.5)
    minor = np.abs(
        ((x + 0.048 * np.sin(vein * 4) + 0.003 * noise(1, 1)[:256, :256]) * 24 + 0.5)
        % 1
        - 0.5
    )
    z = (
        211
        + 4 * noise(1, 2)[:256, :256]
        + 10 * noise(11, 11)[:256, :256]
        + 6 * np.sin(vein * 6)
        + 23 * np.exp(-((minor / 0.10) ** 2))
    )
    z += 42 * np.exp(-((cap / 0.054) ** 2)) + 55 * np.exp(-((x / 0.021) ** 2))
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
            m.add(
                p + w * r * (1 + ridge),
                unit(w + d * 0.049),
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
                + n * w * (x * 0.09 * sin(t * 5 + roll) + 0.27 * x * x * sin(t * pi))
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


def leaf3(p, d, L, c, seed, layer="ShowLeaf", twist=0):
    # Elliptic blades with asymmetric shoulders and a short acuminate point.
    v = R.Random(seed).uniform
    f = unit(d)
    s = unit(cross(f, Y))
    up = cross(s, f)
    side = s * cos(twist) + up * sin(twist)
    up = cross(side, f)
    half = L * v(0.153, 0.186)
    curl = v(0.139, 0.255)
    waver = v(-0.098, 0.098)
    m = meshes[layer]
    rows = 6 if layer == "Blade" else 27
    cols = 3 if layer == "Blade" else 11

    def at(t, x):
        width = half * (
            0.012
            + max(0, sin(t * pi)) ** 0.638
            * (1 - 0.19 * t**7)
            * (0.9 + 0.37 * (t - 0.5))
            * (1 + 0.025 * sin(t * 23 + x))
        )
        return (
            p
            + f * t * L
            + side * (width * x + waver * t * t * L)
            + up
            * (
                L * (0.086 * sin(t * pi) - curl * t**3)
                + width
                * (
                    0.13 * abs(x) ** 1.4
                    - 0.21 * abs(x) ** 8
                    + 0.069 * x * sin(4 * t + seed)
                    + 0.021 * sin(31 * t - 3 * abs(x))
                    + 0.016 * sin(16 * x + seed) * t
                )
            )
        )

    for j in range(rows + 1):
        t = j / rows
        for h in range(cols):
            x = h * 2 / (cols - 1) - 1
            n = unit(
                cross(
                    at(t, x + 0.02) - at(t, x - 0.02),
                    at(t + 0.001, x) - at(t - 0.001, x),
                )
            )
            m.add(
                at(t, x),
                n,
                c
                * (
                    0.99 + 0.14 * t + 0.021 * sin(j * 1.7) + 0.058 * x + 0.04 * v(-1, 1)
                ),
                0.75 + 0.242 * x,
                0.754 + 0.24 * t,
            )
            if j and h:
                z = len(m.verts) - 1
                m.quad(z - cols - 1, z - cols, z, z - 1)
    if layer == "ShowLeaf":
        vein = color((157, 169, 81))
        ts = np.linspace(0, 0.991, 17)
        tube(
            layer,
            [at(t, 0) for t in ts],
            [L * (0.0062 - 0.0055 * t) for t in ts],
            6,
            [vein * (0.75 + 0.21 * t) for t in ts],
            cap=False,
        )
        for j in range(13):
            for k in [-1, 1]:
                t = 0.049 + 0.066 * j + v(-0.007, 0.007)
                ts = np.linspace(0, 1, 7)
                path = [
                    at(t + (0.123 - 0.047 * t) * u**1.55, k * 0.962 * u) + up * 0.000125
                    for u in ts
                ]
                tube(
                    layer,
                    path,
                    [L * (0.00166 - 0.0014 * u) for u in ts],
                    3,
                    [vein * 0.338] * len(ts),
                    cap=False,
                )


def petal(layer, q, N, D, L, w, depth, tint, seed, sepal=False):
    # A curved basal claw widening to a broad cupped limb with a rolled margin.
    d = unit(D - N * (D @ N))
    s = cross(N, d)
    rows, cols = (26, 17) if not sepal else (12, 9)
    m = meshes[layer]

    def pos(t, x):
        y = (
            w
            * (0.052 + 0.956 * max(0, sin(pi * t)) ** 0.53 * (0.66 + 0.62 * t))
            * (1 + 0.046 * x * cos(t * 7 + seed))
        )
        arch = depth * (0.61 * sin(pi * t) + 0.4 * t + 0.52 * t * t * t)
        return (
            q
            + d * (t * L + 0.013 * L * sin(t * 6 + seed) * x)
            + s * (x * y + L * 0.046 * t * sin(seed))
            + N
            * (
                arch
                + y
                * (
                    0.224 * x * x
                    + 0.097 * x * sin(t * 6 + seed)
                    + 0.008 * sin(t * 6 + 12 * x)
                )
            )
        )

    for j in range(rows + 1):
        t = 0.5 - 0.5 * cos(pi * j / rows)
        for k in range(cols):
            x = 2 * k / (cols - 1) - 1
            n = unit(
                cross(
                    pos(t + 0.001, x) - pos(t - 0.001, x),
                    pos(t, x + 0.001) - pos(t, x - 0.001),
                )
            )
            shade = tint * (
                0.57
                + 0.407 * t
                + 0.13 * x**2
                + 0.061 * cos(x * 17 + seed)
                + 0.035 * sin(x * 33 + t * 4 + seed)
            )
            if not sepal:
                shade += color((184, 142, 62)) * 0.26 * t**2
            m.add(pos(t, x), n, shade)
            if j and k:
                u = len(m.verts) - 1
                m.quad(u - cols - 1, u - 1, u, u - cols)


def calyx(layer, q, W, r, seed):
    a, b = axis(W)
    for j in range(4):
        t = 0.55 + seed * 0.3 + pi * 0.5 * j
        d = cos(t) * a + sin(t) * b
        petal(
            layer,
            q - W * 0.00145,
            W,
            d,
            r * (1 + 0.04 * sin(seed + j)),
            r * 0.53,
            r * (0.236 + 0.052 * (j % 2)),
            color((78 + 7 * j, 110 + 4 * j, 37)),
            seed + j,
            True,
        )


def bloom(layer, q, W, seed, bud=False):
    v = R.Random(seed).uniform
    a, b = axis(W)
    if layer == "Cluster":
        orb(layer, q, W, 0.0038, 0.0024, color((78, 112, 44)), 6, 2)
        orb(layer, q + W * 0.0028, W, 0.0064, 0.0029, color((243, 182, 45)), 6, 3)
        return
    if bud:
        orb(layer, q + W * 0.0026, W, 0.0038, 0.0043, color((193, 159, 43)), 12, 8)
        calyx(layer, q, W, 0.0045, seed)
        return
    calyx(layer, q, W, 0.0048, seed)
    c = q + W * 0.001
    for j in range(4):
        t = j * pi * 0.5 + 0.71 + v(-0.083, 0.083)
        d = a * cos(t) + b * sin(t)
        petal(
            layer,
            c + W * 0.00029 * (j % 2),
            W,
            d,
            v(0.0081, 0.00896),
            v(0.00419, 0.00465),
            v(0.00106, 0.00255),
            color((246, 148 + 10 * j, 38 + 6 * j)),
            j * 13 + 21,
        )
    orb(layer, c + W * 0.0016, W, 0.0033, 0.00235, color((177, 87, 12)), 22, 9)
    for j in range(96):
        r = sqrt((j + 0.45) / 96)
        t = j * 2.39996 + v(-0.1, 0.1)
        d = a * cos(t) + b * sin(t)
        side = cross(W, d)
        start = c + W * 0.0014 + d * (r * 0.0026)
        tip = (
            c + W * (0.00523 - r * r * 0.00226 + v(-0.0002, 0.00024)) + d * r * 0.00346
        )
        axis1 = unit(tip - start)
        tube(
            layer,
            [start, tip],
            [0.000185, 0.000115],
            4,
            [color((189, 103, 18)), color((255, 204, 98))],
            cap=False,
        )
        for sign in (-1, 1):
            orb(
                layer,
                tip + side * sign * 0.000149,
                unit(axis1 + d * 0.64),
                0.000179,
                0.000337,
                color((247, 181, 52)) * v(0.72, 1.19),
                5,
                4,
            )


def stigma(layer, p, W, r, seed):
    a, b = axis(W)
    orb(layer, p, W, 0.156 * r, 0.064 * r, color((106, 55, 23)), 19, 6)
    for j in range(9):
        z = 2 * pi * j / 9 + 0.2
        direction = cos(z) * a + sin(z) * b
        orb(
            layer,
            p + direction * r * 0.119 + W * 0.03 * r,
            unit(direction - W * 0.219),
            0.041 * r,
            0.094 * r,
            color((124, 67, 26)) * (1 + 0.18 * sin(j * 2)),
            7,
            4,
        )
    orb(layer, p + W * r * 0.071, W, 0.035 * r, 0.017 * r, color((69, 43, 15)), 8, 4)


def fruit(layer, p, w, r, seed, ripe):
    v = R.Random(seed).uniform
    detail = layer in ["Detail", "Specimen"]
    A, B = axis(w)
    c = p + w * r * 0.978
    n, m = (58, 39) if layer == "Detail" else (35, 24) if detail else (14, 9)
    col = color(
        (244, 174, 31)
        if ripe > 0.65
        else (188, 172, 46) if ripe > 0.45 else (94, 134, 47)
    )
    if ripe > 1:
        col = color((163, 100, 30))

    def surface(t, z):
        k = sin(t)
        y = cos(t)
        shape = (
            0.017 * cos(3 * z + t + seed)
            + 0.01 * sin(z * 4 - seed + 2 * t)
            + 0.008 * cos(9 * z + t * 0.52)
        )
        D = A * cos(z) + B * sin(z)
        return (
            c
            + w * r * y * (1.083 - 0.133 * exp(-12 * k * k))
            + r * k * (1 + 0.042 * y + shape * k) * D
            + A * r * 0.035 * k * k
        )

    mesh = meshes[layer]
    start = len(mesh.verts)
    mesh.add(surface(pi, 0), -w, col * 0.45)
    mesh.add(surface(0, 0), w, col * 0.64)
    for j in range(1, m):
        t = pi * (1 - j / m)
        for i in range(n):
            z = 2 * pi * i / n
            normal = unit(
                cross(
                    surface(t, z + 0.002) - surface(t, z - 0.002),
                    surface(t - 0.002, z) - surface(t + 0.002, z),
                )
            )
            h = j / m
            shade = col * (
                0.9
                + 0.069 * sin(z * 3 + t * 1.8)
                + 0.044 * cos(z * 9 + 0.35 * t)
                + v(-0.034, 0.034)
            )
            blend = min(
                0.8,
                max(
                    0,
                    0.64
                    - 1.11 * h
                    + 0.115 * sin(4 * z + 3 * t)
                    + 0.112 * cos(3 * z + seed)
                    + v(-0.047, 0.047),
                ),
            )
            shade = shade * (1 - blend) + color((122, 142, 39)) * blend
            shade *= 0.69 + 0.31 * sin(t) ** 0.45
            mesh.add(surface(t, z), normal, shade)
            x = start + 2 + (j - 1) * n + i
            y = start + 2 + (j - 1) * n + (i + 1) % n
            if j == 1:
                mesh.idx.extend([start, y, x])
            else:
                mesh.quad(x - n, y - n, y, x)
            if j == m - 1:
                mesh.idx.extend([start + 1, x, y])
    if not detail:
        return
    calyx(layer, p - w * 0.00055, w, r * 0.57, seed)
    stigma(layer, surface(0, 0), w, r, seed)
    for k in range(108 if layer == "Detail" else 43):
        q = surface(acos(v(-0.957, 0.93)), v(0, 2 * pi))
        d = unit(q - c)
        rad = v(0.000059, 0.000176)
        orb(layer, q, d, rad, rad * 0.31, color((116, 76, 27)) * v(0.62, 1.29), 4, 2)


def specimen(p):
    # Pairs of opposite leaves and short pedicels attached at true nodes.
    layer = "ShowStalk"
    bark1 = color((112, 98, 49))
    green = color((116, 135, 47))
    f = unit(ray(-0.03, 0.24))
    length = [0.122, 0.107, 0.133][tree]

    def at(t):
        return (
            p
            + f * length * t
            + Y * 0.0047 * sin(5 * t)
            + ray(pi / 2) * 0.004 * sin(6 * t) * t
        )

    ts = np.linspace(0, 1, 11)
    tube(
        layer,
        [at(t) for t in ts],
        [0.00243 - 0.00135 * t for t in ts],
        9,
        [bark1 * (1 - t) + green * t for t in ts],
    )
    for j, t in enumerate([0.2, 0.6, 0.9]):
        base = at(t)
        r = 0.00266 - t * 0.00128
        orb(layer, base, f, r, 0.0022, bark1 * 1.21, 9, 5)
        tube(
            layer,
            [base - f * 0.00145, base - f * 0.00108],
            [r * 0.98, r],
            9,
            [bark1 * 0.52, bark1 * 0.79],
        )
        for k in (0, 1):
            angle = [2.37, -1.025, 2.78][j] + k * pi + 0.06 * tree
            d = unit(ray(angle, [0.53, 0.48, 0.97][j] + 0.135 * k) + f * 0.36)
            end = base + d * 0.0095
            tube(
                layer,
                [base, base + d * 0.004 + Y * 0.001, end],
                [0.0011, 0.0009, 0.00072],
                6,
                [bark1, green, green * 1.27],
            )
            L = [0.088, 0.076, 0.047][j] * (1 + 0.08 * cos(10 * j + tree * 3 + k))
            shade = color([(33, 88, 52), (48, 110, 54), (129, 155, 55)][j])
            leaf3(
                end,
                d,
                L,
                shade * (1 + 0.105 * k),
                219 + 31 * tree + 13 * j + k,
                twist=[[0.39, -0.58], [0.25, -0.52], [0.61, -0.03]][j][k],
            )
    for k in (-1, 1):
        point(
            layer,
            at(1),
            at(1) + f * 0.012 + Y * (0.014 + k * 0.004),
            0.00166,
            green,
            color((177, 105, 34)),
        )
    if tree == 0:
        return
    if tree == 1:
        for j, (x, y, z) in enumerate(
            [(0.07, 0.31, 1), (-0.64, -1, 0.01), (0.92, -0.88, -0.36)]
        ):
            w = unit(np.array([x, y, z]))
            base = at(0.2)
            tip = base + w * 0.0068
            key = "Specimen" if j else "Detail"
            tube("Specimen", [base, tip], [0.00089, 0.00071], 7, [green, bark1])
            bloom(key, tip, w, 372 + j, j != 0)
    else:
        for j, t in enumerate([0.2, 0.9]):
            base = at(t)
            w = unit(ray(2.16 if not j else 0.48, -1.79 if not j else -1.68))
            tip = base + w * 0.0069
            tube("Specimen", [base, tip], [0.00144, 0.00154], 8, [bark1, green])
            fruit(
                "Specimen" if j else "Detail",
                tip,
                w,
                0.01183 if j else 0.01679,
                57 + j,
                0.15 if j else 0.98,
            )


def section():
    # Illustrative longitudinal slice, in a separate glTF scene.
    layer = "Cut"
    part = meshes[layer]
    n = 72
    Z = ray(pi / 2)
    v = R.Random(212).uniform

    def ray2(a):
        return np.array([cos(a), sin(a) * 1.062, 0.0])

    def ring(j, r, z, k, c):
        start = len(part.verts)
        for l in range(n):
            t = l * 2 * pi / n
            u = ray2(t)
            scale = (
                1
                + 0.022 * sin(3 * t + 1)
                + 0.018 * cos(5 * t)
                - 0.097 * exp(-15 * (1 - abs(sin(t))))
            )
            part.add(
                u * scale * r + Z * z,
                unit(u * sin(k) + Z * cos(k)),
                color(c) * v(0.89, 1.07),
            )
            if j:
                a = start + l
                b = start + (l + 1) % n
                part.quad(a - n, b - n, b, a)

    part.add(-Z * 0.01685, -Z, color((212, 144, 42)))
    for j, t in enumerate(np.linspace(0.08, pi / 2, 16)):
        ring(j, 0.0168 * sin(t), -0.01685 * cos(t), pi - t, (218, 153, 27))
    for j in range(n):
        part.idx.extend([0, 1 + (j + 1) % n, 1 + j])
    for rr, z, c in [
        (0.01678, 0.0002, (228, 163, 30)),
        (0.0161, 0.0003, (240, 181, 45)),
        (0.0147, 0.0004, (248, 209, 96)),
        (0.0131, 0.00052, (243, 209, 121)),
        (0.0126, 0.00041, (222, 177, 62)),
        (0.012, 0.00045, (230, 212, 139)),
        (0.0103, 0.00079, (245, 236, 188)),
        (0.008, 0.0011, (249, 241, 202)),
        (0.004, 0.0012, (239, 227, 162)),
        (0.00054, 0.0012, (242, 230, 178)),
    ]:
        ring(1, rr, z, 0.031, c)
    center = len(part.verts)
    part.add(Z * 0.0011, Z, color((249, 230, 176)))
    for j in range(n):
        part.idx.extend([center - n + j, center - n + (j + 1) % n, center])
    for j in range(54):
        d = ray2(j * 2.4)
        point(
            layer,
            d * 0.0128 + Z * 0.00055,
            d * v(0.014, 0.0159) + Z * 0.00038,
            v(0.000082, 0.000186),
            color((218, 152, 41)),
            color((245, 195, 72)),
        )
    for j in range(8):
        a = j * pi / 4 + 0.22
        d = ray2(a)
        start = len(part.verts)
        orb(
            layer,
            d * 0.0072 + Z * 0.00083,
            unit(d),
            0.00305,
            0.00449,
            color((243, 234, 188)),
            14,
            8,
            0.035,
        )
        for k in range(start, len(part.verts)):
            b = list(part.verts[k])
            b[2] = 0.00084 + (b[2] - 0.00083) * 0.34
            b[3:6] = unit(np.array([b[3], b[4], b[5] / 0.34]))
            part.verts[k] = tuple(b)
    for k, (r, h, shade) in enumerate(
        [
            (0.00557, 0.00868, (231, 213, 155)),
            (0.00491, 0.00792, (157, 100, 48)),
            (0.00448, 0.00753, (194, 138, 77)),
            (0.00394, 0.00687, (228, 188, 123)),
            (0.00342, 0.00628, (251, 226, 166)),
        ]
    ):
        start = len(part.verts)
        orb(
            layer,
            np.array([-0.001, 0.00044, 0.00164 + 0.00033 * k]),
            unit(np.array([0.23, 1, 0])),
            r,
            h,
            color(shade),
            24,
            14,
            0.024,
        )
        for j in range(start, len(part.verts)):
            b = list(part.verts[j])
            b[2] = 0.00164 + 0.00033 * k + (b[2] - 0.00164 - 0.00033 * k) * 0.17
            b[3:6] = unit(np.array([b[3], b[4], b[5] / 0.17]))
            part.verts[j] = tuple(b)
    tube(
        layer,
        [Y * 0.014 - Z * 0.001, Y * 0.019 - Z * 0.002, Y * 0.022 - Z * 0.003],
        [0.00223, 0.0014, 0.00173],
        9,
        [color((95, 102, 41)), color((112, 129, 48)), color((88, 95, 36))],
    )
    for sign in (-1, 1):
        petal(
            layer,
            Y * 0.0167 - Z * 0.0013,
            -Y,
            ray(0) * sign,
            0.0093,
            0.0035,
            0.0031,
            color((82, 111, 45)),
            11 + sign,
            True,
        )
    stigma(layer, -Y * 0.0164 - Z * 0.0015, -Y, 0.0167, 13)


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
        ridges += 0.022 * np.sin(11 * phi - h * 8) + 0.16 * np.cos(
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

    target = [[10200, 5100, 2150], [29000, 14500, 5650], [33700, 16800, 6910]][tree][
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
    assert not bad.any(), (tree, lod, int(bad.sum()))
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


boxLow = np.zeros((1200, 3))
boxHigh = boxLow.copy()
uCount = [0]
uVal = np.zeros(60000)
uDir = np.zeros((60000, 3))
uCenter = uDir.copy()
anchors = []


# All distances are in metres. Each organ shares a node with its petiole.
def rosette(q, w, r, col, n, cupping, phase):
    m = meshes["Cluster"]
    a, b = axis(w)
    for k in range(n):
        angle = phase + 2 * pi * k / n
        d = a * cos(angle) + b * sin(angle)
        u = cross(w, d)
        i = len(m.verts)
        edge = (
            [
                (0, 0),
                (0.33, -0.34),
                (0.64, -0.46),
                (0.85, -0.401),
                (0.96, -0.246),
                (1, 0),
                (0.96, 0.246),
                (0.85, 0.401),
                (0.64, 0.46),
                (0.33, 0.34),
            ]
            if n == 4 and r > 0.0057
            else [
                (0, 0),
                (0.41, -0.44),
                (0.84, -0.39),
                (1, 0),
                (0.84, 0.39),
                (0.41, 0.44),
            ]
        )
        for t, h in edge + [(0.61, 0)]:
            s = cupping * (0.68 * t * t + 0.22 * t) + 0.32 * h * h
            m.add(
                q + r * (d * t + u * h + w * s),
                unit(w - d * t * cupping - u * h * 0.65),
                col * (0.63 + 0.43 * t + 0.12 * h),
            )
        for j in range(len(edge)):
            m.idx.extend([i + len(edge), i + j, i + (j + 1) % len(edge)])


def organ(base, w, seed, phase, stage, small=False):
    layer = "Cluster"
    m = meshes[layer]
    v = R.Random(seed).uniform
    idx = len(m.verts)
    q = base + w * (0.0069 if tree == 2 else 0.0053)
    green = color((87, 121, 42))
    if lod < 2:
        tube(
            layer,
            [base, q],
            [0.00139, 0.00117],
            4 if not lod else 3,
            [color((101, 95, 42)), green],
            cap=False,
        )
    if tree == 1:
        C = color((255, v(157, 197), v(21, 53)))
        if small:
            orb(layer, q + w * 0.002, w, 0.0034, 0.0042, C * 0.81, 6, 3)
            rosette(q, w, 0.00384, green, 4, 1.17, phase)
        elif lod == 2:
            orb(layer, base + w * 0.006, w, 0.0088, 0.0044, C, 5, 2)
        else:
            opened = 0.94 if stage > 0.31 else 0.68
            if not lod:
                rosette(q - w * 0.001, w, 0.0046, green, 4, 0.31, phase + 0.73)
            rosette(q, w, 0.00895 * opened, C, 4, 0.28 if stage > 0.31 else 0.95, phase)
            orb(layer, q + w * 0.0021, w, 0.00303, 0.00185, color((221, 107, 19)), 7, 3)
            if not lod:
                for j in range(15):
                    a, b = axis(w)
                    t = phase + j * 2.39996
                    r = 0.00292 * sqrt((j + 0.4) / 15)
                    d = a * cos(t) + b * sin(t)
                    tip = q + w * (0.0048 - r * 0.48) + d * r
                    orb(
                        layer,
                        tip,
                        unit(w + 0.27 * d),
                        0.00062,
                        0.00074,
                        color((255, v(181, 225), 67)),
                        4,
                        2,
                    )
    else:
        r = 0.0106 + 0.0066 * min(1, stage + 0.03)
        c = q + w * r * 0.963
        if not lod:
            fruit(layer, q, w, r, seed, stage)
            rosette(q - w * 0.0005, w, r * 0.595, green, 4, 0.5, phase)
            end = c + w * r * 0.976
            orb(layer, end, w, 0.155 * r, 0.057 * r, color((110, 61, 25)), 7, 2)
            rosette(
                end + w * r * 0.032, w, r * 0.178, color((132, 63, 18)), 9, -0.21, phase
            )
        else:
            if lod == 1:
                rosette(q, w, r * 0.5, green, 4, 0.6, phase)
            C = color(
                (242, 165, 29)
                if stage > 0.65
                else (189, 180, 42) if stage > 0.35 else (116, 153, 48)
            )
            orb(
                layer, c, w, r, 1.026 * r, C, 7 if lod == 1 else 5, 4 if lod == 1 else 2
            )
    anchors.append(
        [
            idx,
            len(m.verts),
            *[round(float(x), 6) for x in base],
            *[round(float(x), 4) for x in w],
            round(stage, 3),
            int(small),
        ]
    )


def spray(p, a, L, seed, crown, feature, twig_axis, twig_size, outside):
    v = R.Random(seed).uniform
    outward = unit(p - Y * p[1])
    bearing = (
        tree
        and not feature
        and outside
        and R.Random(927 * seed).random() < (0.83 if outside == 2 else 0.42)
    )
    d = unit(ray(a, v(-0.28, 1.23)) + 0.44 * twig_axis)
    if bearing:
        d = unit(
            0.47 * d
            + outward * 0.94
            + 0.49 * twig_axis
            - Y * (0.78 if tree == 2 else 0.46)
        )
        L = max(0.265, L * 1.105)
    bend = (0.28 if tree == 2 else 0.127) if bearing else 0.075

    def path(t):
        return p + L * (
            d * t + Y * (bend * t * (1 - t)) + ray(a + 1.57) * 0.037 * sin(t * pi)
        )

    ts = [0, 0.41, 0.75, 1.0] if bearing else [0, 0.57, 1.0] if not lod else [0, 1]
    if lod < 2 or bearing:
        rr = max(0.00365 if bearing else 0.00155, twig_size)
        turn = stem(
            [path(t) for t in ts],
            [rr * (1 - 0.55 * t) * (1 + 0.22 * exp(-t * 16)) for t in ts],
            4 if not lod else 3,
            seed,
        )
        origin = lambda t: p + turn @ (path(t) - p)
        d2 = turn @ d
    else:
        origin = path
        d2 = d
    Q = origin(1)
    tint = (
        color(
            R.Random(seed).choice(
                [
                    (43, 111, 59),
                    (54, 121, 53),
                    (44, 96, 60),
                    (62, 110, 52),
                    (41, 104, 56),
                    (67, 137, 66),
                ]
            )
        )
        * (0.68 + 0.46 * crown)
        * v(0.86, 1.16)
    )
    size = [0.109, 0.141, 0.14][tree] * v(0.88, 1.1)
    if feature and not lod:
        specimen(Q)
    count = ([2, 1, 1] if bearing or feature else [v(4, 6.5), 3, 2])[lod]
    for k in range(int(count)):
        angle = a + 1.57 * (k // 2) + pi * (k % 2) + v(-0.25, 0.25)
        V = ray(angle, v(0.01, 1.16)) + d2 * 0.56
        span = size * v(1.97, 2.65) * [1, 1.15, 1.33][lod]
        node = origin(0.07 + 0.27 * (k // 2)) if lod < 2 or bearing else p
        if bearing or feature:
            V = unit(cross(d2, Y)) * (-1) ** k + Y * 0.91 - d2 * 0.55
            span *= 0.91
        elif lod == 2:
            span += 0.103
        leafcard(
            node,
            V,
            span,
            span * v(0.39, 0.505),
            tint * v(0.81, 1.21),
            v(-0.91, 0.91),
            v(0.16, 0.39),
            True,
        )
    if bearing:
        side = unit(cross(d2, Y))
        for k in range(2 if lod < 2 else 1):
            v2 = R.Random(seed * 7 + k).uniform
            direct = side * (-1) ** k + Y * v2(0.86, 1.55) + d2 * 0.36
            length = size * v2(1.28, 1.89)
            leafcard(
                origin(0.41 if not k else 0.75),
                direct,
                length,
                length * 0.45,
                tint * 1.15,
                v2(-0.48, 0.48),
                0.13,
                True,
            )
    if not lod or bearing:
        side = unit(cross(d2, Y))
        for k in range(4 if lod < 2 else 2):
            fresh = (seed % 4 == 1 or (not tree and seed % 3 == 1)) and k >= 2
            V = (
                side * (-1) ** k
                + Y * v(0.35, 1.07)
                + (0.24 * d2 if k < 2 else -0.48 * d2)
            )
            if not bearing:
                V = (
                    ray(
                        a + pi * (k % 2) + 1.57 * (k // 2), v(0.04, 1.09) + 0.49 * fresh
                    )
                    + d2 * 0.66
                )
            col = (
                color((153, 172, 65) if k == 3 else (171, 143, 52))
                if fresh
                else tint * v(0.84, 1.21)
            )
            length = size * v(0.5, 0.735) * (0.76 if fresh else 1)
            t = (0.75 if bearing else 0.57) if k < 2 else 1
            width = length * v(0.155, 0.198)
            roll = v(-0.65, 0.65)
            arc = v(0.17, 0.43)
            if not lod and bearing and k >= 2:
                leaf3(origin(t), V, length, col, seed + k, "Blade", roll)
            else:
                leafcard(origin(t), V, length, width, col, roll, arc, False)
    if bearing:
        phase = v(0, 6.28)
        direction = unit(0.72 * outward + 0.37 * d2 - Y * (1.73 if tree == 2 else 0.37))
        side = unit(cross(direction, Y))
        stage = v(0.07, 1) if tree == 1 else v(0.13, 1) ** 0.68
        organ(Q, direction, seed, phase, stage)
        if tree == 1 and lod == 0 and seed % 4:
            organ(
                Q,
                unit(direction * 0.19 + side * (-1) ** seed),
                seed + 21,
                phase - 0.45,
                0.09,
                True,
            )
        if seed % 3 and lod < 2:
            organ(
                origin(0.75),
                unit(direction + 0.68 * side * (-1) ** seed),
                seed + 32,
                phase + 0.32,
                v(0.14, 0.89),
            )


def model(i):
    global tree, meshes, bark
    tree = i
    anchors.clear()
    meshes = {
        k: Mesh()
        for k in [
            "Trunk",
            "Roots",
            "Boughs",
            "Twigs",
            "Leaves",
            "Blade",
            "ShowLeaf",
            "ShowStalk",
            "Detail",
            "Specimen",
            "Cluster",
            "Litter",
        ]
    }
    bark = color([(121, 110, 87), (120, 111, 96), (114, 104, 89)][i])
    radius = [0.039, 0.154, 0.177][i]
    scale = [0.345, 0.851, 0.853][i]
    axes = [
        [
            [
                (0, -0.024, 0),
                (-0.017, 0.263, 0.02),
                (0.032, 0.82, 0.041),
                (0.069, 1.18, -0.059),
                (0.141, 1.78, 0.05),
                (0.156, 2.31, 0.028),
            ]
        ],
        [
            [
                (0, -0.065, 0),
                (-0.052, 0.39, 0.02),
                (0.076, 1.31, 0.07),
                (0.165, 2.84, 0.033),
                (0.047, 4.17, -0.051),
                (0.106, 5.06, -0.114),
                (0.064, 6.29, 0.012),
                (0.216, 7.52, 0.15),
                (0.19, 8.62, 0.089),
            ]
        ],
        [
            [
                (0, -0.083, 0),
                (-0.05, 0.47, 0),
                (0.065, 0.94, 0.033),
                (0.34, 1.59, 0.088),
                (0.54, 2.36, 0.235),
                (0.81, 2.97, 0.06),
                (1.26, 4.33, -0.165),
                (1.36, 5.72, 0.132),
                (1.26, 6.61, 0.05),
            ],
            [
                (0.31, 1.53, 0.07),
                (-0.12, 2.14, 0.153),
                (-0.56, 2.7, 0.24),
                (-1.02, 3.73, 0.31),
                (-1.47, 4.47, 0.31),
                (-1.89, 5.17, 0.394),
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
            [1.55, 1.126, 0.947, 0.818, 0.682, 0.494, 0.27, 0.126]
            if not j
            else [1.21, 1.03, 0.866, 0.697, 0.58, 0.449, 0.27, 0.142]
        )
        rr = (
            radius
            * [1, 0.715, 0.574][j]
            * np.interp(np.linspace(0, 1, len(curve0)), knots, sizes)
        )
        if i == 2 and j == 0:
            rr *= 1 + 0.159 * np.exp(-(((curve0[:, 1] - 1.52) / 0.45) ** 2))
        lines.append(curve0)
        radii.append(rr)
        stem(curve0, rr, [22, 13, 9][lod], 401 + j, 0)

    for j in range([6, 9, 11][i]):
        v = R.Random(1046 + j + 99 * i).uniform
        a = j * 2 * pi / [6, 9, 11][i] + v(-0.27, 0.27)
        d = ray(a)
        s = ray(a + pi * 0.5)
        r = radius * v(0.21, 0.67) * (0.62 if not i else 1)
        L = radius * v(2.7, 7.38) * (0.59 if not i else 1)
        h = radius * v(1.26, 2.46)
        path = [
            Y * h + d * radius * 0.59,
            d * radius * 1.02 + Y * h * 0.51,
            d * L * 0.44 + Y * r * 0.49 + s * r * v(-0.5, 0.5),
            d * L * 0.77 + Y * r * v(-0.29, 0.15) + s * r * v(-1.19, 1.19),
            d * L - Y * r * 0.22,
        ]
        wood(
            "Roots",
            path,
            [r * 0.72, r, r * 0.71, r * 0.28, 0.004],
            [10, 6, 3][lod],
            [12, 6, 4][lod],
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
    n = [14, 28, 30][i]
    for j in range(n):
        v = R.Random(1511 * i + j + 193 + 19 * (i == 2)).uniform
        sub = j % len(lines)
        line = lines[sub]
        level = j // len(lines)
        levels = (n - 1 - sub) // len(lines)
        t = (level + v(-0.22, 0.22) * (0 < level < levels)) / levels
        a = (j // 2) * 1.702 + pi * (j % 2) + v(-0.32, 0.32) + 0.35
        if i == 2:
            a = (
                [pi - 0.237, 0.041][sub]
                if j in [12, 19, 24, 27]
                else [0, pi][sub] + sin(j * 1.117) * 1.692 + v(-0.279, 0.279)
            )
        start = [0.182, 0.29, 0.323][i]
        at = round((len(line) - 1) * (start + (1 - start) * t))
        base = line[at]
        R0 = radii[sub][at]
        parent = unit(line[min(len(line) - 1, at + 1)] - line[at - 1])
        extent = [
            0.62 + 0.125 * sin(t * pi) - 0.51 * t,
            1.93 + 0.93 * sin(t * pi) - 1.71 * t**1.42,
            1.74 + 0.75 * sin(t * pi) - 1.32 * t * t,
        ][i] * v(0.83, 1.17)
        side = ray(a + pi / 2)
        rise = scale * v(0.126, 0.817) + 0.31 * t
        if i == 2 and j % 3 == 1:
            rise -= 0.47 * scale * (1 - t)
        delta = (
            ray(a) * extent
            + Y * rise
            + ray(0.32) * (0.18 if i == 1 else 0.054) * sin(pi * t)
        )
        # Begin by following the grain of the parent, then arc outward and up.
        r = min(
            R0 * (0.92 if at == len(line) - 1 else 0.599),
            [0.0148, 0.065, 0.078][i] * (1 - 0.613 * t) * v(0.84, 1.12),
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
        wr *= 1 + (0.1 if t == 1 else 0.335) * flare
        branch -= Y[None, :] * (flare * r * 0.161)[:, None]
        count = [4, 6, 6][i] - (j % 3 == 1) + (j % 5 == 1)
        sites = np.rint(np.linspace(7, 31, count)).astype(int)
        use = np.unique(np.r_[np.arange(0, 32, [1, 2, 4][lod]), sites])
        turn = stem(branch[use], wr[use], [11, 7, 5][lod], 17 + j)
        branch = (branch - branch[0]) @ turn.T + branch[0]
        for k, idx in enumerate(sites):
            seed = 1551 + 617 * i + j * 109 + k * 9
            v = R.Random(seed).uniform
            q = branch[idx]
            ax = unit(q - branch[idx - 1])
            a2 = a + (-1) ** k * v(0.69, 1.64)
            way = unit(ray(a2, v(0.06, 1.08)) + 0.23 * ax)
            if k == count - 1:
                way = unit(way * 0.55 + ax)
            reach = scale * v(0.398, 0.946) * (0.74 + 0.27 * (1 - t))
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
            if i == 2:
                E -= Y * reach * (0.16 + 0.27 * (k == count - 1))
                M -= Y * reach * 0.027
            shaft = smooth([q, first, M, E], 11)
            width = min(0.026 * scale, wr[idx] * (0.81 if k == count - 1 else 0.464))
            rad = (
                width
                * np.array(
                    [
                        1.28,
                        1.08,
                        0.929,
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
                * (1 + 0.043 * np.sin(np.arange(11) * 1.42 + seed))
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
                twig_axis = unit(shaft[node] - shaft[node - 1])
                twig_size = rad[node] * (0.86 if node == 10 else 0.548)
                spray(
                    shaft[node],
                    a2 + v(-1.96, 1.96),
                    scale * v(0.177, 0.396),
                    seed + h,
                    t,
                    j == 0 and k == count - 1 and h == 2,
                    twig_axis,
                    twig_size,
                    2 if h == total - 1 else 1 if h == total - 2 else 0,
                )
    if not i:
        shoot = np.array(
            [
                lines[0][-1] + Y * 0.092 * j + ray(j * 1.2) * 0.01 * (j > 0)
                for j in range(6)
            ]
        )
        turn = stem(shoot, np.linspace(0.0058, 0.0019, 6), 6, 48)
        shoot = (shoot - shoot[0]) @ turn.T + shoot[0]
        for j in range(5):
            leafcard(
                shoot[j],
                ray(j * 2.4, 1.3 + j * 0.29),
                0.104 - j * 0.007,
                0.017,
                color((127 + j * 14, 158 - j * 6, 47)),
                j * 0.43,
                0.17,
                False,
            )
    fuse()

    if not lod:
        v = R.Random(25 + i).uniform
        for j in range([21, 67, 104][i]):
            sz = v(0.067, 0.105)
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
                sz * 0.18,
                color((128, 79, 28) if j % 2 else (153, 114, 48)) * v(0.62, 1.19),
                0,
                0,
                False,
                "Litter",
            )
        if i == 2:
            for j in range(12):
                r = v(0.012, 0.017)
                p = ray(v(-1.66, 3.49)) * v(0.85, 2.74) + Y * r * 1.61
                fruit("Cluster", p, -Y, r, j, 1.23 if j % 3 else 0.95)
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
            roughnessFactor=0.56 if layer in ("Leaves", "ShowLeaf") else 0.86,
        )
        mat = dict(name=layer, doubleSided=True, pbrMetallicRoughness=pbr)
        if layer in ("Leaves", "Litter"):
            mat.update(alphaMode="MASK", alphaCutoff=0.34)
        if layer in (
            "Trunk",
            "Roots",
            "Boughs",
            "Leaves",
            "Litter",
            "Blade",
            "ShowLeaf",
        ):
            attrs["TEXCOORD_0"] = accessor(uv, "VEC2", 5126)
            pbr["baseColorTexture"] = {"index": 0}
        if layer in ("Specimen", "Cluster", "Detail"):
            pbr["roughnessFactor"] = 0.52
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
        if layer == "Cluster":
            parts[-1]["extras"] = dict(sites=anchors)
        materials.append(mat)
    gltf = dict(
        asset={"version": "2.0", "generator": "Bach Nong Chi - Bua rung V2"},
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
    if "Cut" in meshes:
        gltf["scenes"][0]["nodes"].pop()
        gltf["scenes"].append(
            dict(name="Longitudinal section (illustration)", nodes=[len(parts) - 1])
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
    print(name, len(glb), sum(len(m.idx) // 3 for m in meshes.values()), flush=True)


for i, name in enumerate(names):
    if len(sys.argv) > 1 and str(i) not in sys.argv:
        continue
    for lod in (0, 1, 2):
        if "near" in sys.argv and lod:
            continue
        model(i)
        export(name + (f"-lod{lod}" if lod else ""))
