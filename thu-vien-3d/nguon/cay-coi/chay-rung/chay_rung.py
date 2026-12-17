from math import *
import random as R, json, struct, io, sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = Path(__file__).resolve().parent / "build"
OUT.mkdir(exist_ok=True)
names = ["chay-rung-non", "chay-rung-hoa", "chay-rung-qua"]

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
        w = ((-A * dy + B * dx) / L + 0.007 * np.sin(t * 6)) / (0.242 * width)
        edge = (
            np.sin(np.pi * np.clip((t - 0.05) / 0.95, 0, 1)) ** 0.84
            * (0.97 - 0.23 * (t - 0.5))
            * (1 - 0.32 * t**5)
        )
        mask = (abs(w) < edge) | ((t > 0) & (t < 0.15) & (abs(w) < 0.035))
        rib = np.abs(((t - 0.135 * abs(w) - 0.075 * w * w) * 8 + 0.5) % 1 - 0.5)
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
    vein = (
        v
        - 0.011 * np.sin(x * 8)
        - 0.145 * x**1.42 * (1 - v * 0.44)
        + 0.014 * np.sin(v * 22)
    ) * 8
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
    cols = 2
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
            q = centre + side * x * w + n * x * 0.13 * w * sin(t * 5 + roll)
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
    half = L * v(0.211, 0.264)
    curl = v(0.14, 0.31)
    waver = v(-0.16, 0.16)
    m = meshes[layer]
    rows = 7 if layer == "Blade" else 27
    cols = 3 if layer == "Blade" else 11

    def at(t, x):
        width = half * (
            0.012
            + max(0, sin(t * pi)) ** 0.70
            * (1 - 0.38 * t**4)
            * (1 - 0.21 * (t - 0.5))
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
                    0.22 * abs(x) ** 1.7
                    + 0.15 * x * sin(4 * t + seed)
                    + 0.048 * sin(31 * t - 3 * abs(x))
                    + 0.022 * sin(50 * t - 8 * abs(x) + seed)
                    + 0.039 * sin(18 * x + seed) * t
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
                    0.93 + 0.14 * t + 0.056 * sin(j * 1.7) + 0.058 * x + 0.04 * v(-1, 1)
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
            [L * (0.008 - 0.007 * t) for t in ts],
            6,
            [vein * (0.75 + 0.21 * t) for t in ts],
            cap=False,
        )
        for j in range(7):
            for k in [-1, 1]:
                t = 0.057 + 0.109 * j + v(-0.025, 0.025)
                ts = np.linspace(0, 1, 7)
                path = [
                    at(t + (0.194 - 0.097 * t) * u**1.42, k * 0.962 * u) + up * 0.000125
                    for u in ts
                ]
                tube(
                    layer,
                    path,
                    [L * (0.0026 - 0.0024 * u) for u in ts],
                    3,
                    [vein * 0.45] * len(ts),
                    cap=False,
                )


def roughball(layer, c, axisY, r, h, shade, n, m, seed, isFruit):
    # Warped sections around a bent axis, including shallow grooves and speckled lenticels.
    a, b = axis(axisY)
    mesh = meshes[layer]
    start = len(mesh.verts)
    v = R.Random(seed).uniform
    lobes = [
        (j * 2 * pi / 5 + v(-0.35, 0.35), v(0.10, 0.26), v(-0.47, 0.47))
        for j in range(5)
    ]

    def surface(t, theta):
        k = sin(t)
        y = cos(t)
        z = theta
        if isFruit:
            furrows = sum(
                amp * exp(-11 * (1 - cos(z - angle + 0.26 * y)) - (y - lat) ** 2 * 2)
                for angle, amp, lat in lobes
            )
            f = (
                0.034 * sin(3 * z + y + seed)
                + 0.056 * cos(2 * z + y * 2)
                - furrows
                + 0.051 * sin(z * 5 + seed) * y
            )
            micro = (
                0.0057
                * sin(17 * z + t * 7 + sin(6 * z + t * 5))
                * sin(33 * t + 2 * sin(z * 4))
            )
            depth = (
                h
                * y
                * (
                    1 - 0.181 * exp(-14 * k * k)
                    if y < 0
                    else 1 - 0.053 * exp(-8 * k * k)
                )
            )
        else:
            f = 0.046 * sin(3 * z + y + seed) + 0.019 * cos(z * 6 - y * 2)
            micro = 0.009 * cos(14 * z) * sin(t * 18)
            depth = h * y
        return (
            c
            + axisY * depth
            + (a * cos(z) + b * sin(z))
            * (r * k * (1 + (0.041 if isFruit else 0.145) * y + k * (f + micro)))
            + a * (r * 0.102 * k * k)
        )

    mesh.add(surface(pi, 0), -axisY, shade * 0.66)
    mesh.add(surface(0, 0), axisY, shade * 1.05)
    for j in range(1, m):
        t = pi * (1 - j / m)
        for i in range(n):
            th = i * 2 * pi / n
            p = surface(t, th)
            norm = unit(
                cross(
                    surface(t, th + 0.002) - surface(t, th - 0.002),
                    surface(t - 0.002, th) - surface(t + 0.002, th),
                )
            )
            col = shade * (
                0.91
                + 0.073 * sin(3 * th + seed + t * 4)
                + 0.045 * cos(6 * th + t * 11)
                + v(-0.076, 0.075)
            )
            if isFruit:
                green = min(
                    0.94,
                    max(
                        0,
                        0.76
                        - 1.8 * j / m
                        + 0.23 * cos(th * 3 + 0.5 * t)
                        + v(-0.13, 0.13),
                    ),
                )
                col = col * (1 - green) + color((110, 136, 41)) * green
                if j / m < 0.18:
                    col *= 0.57 + 2.38 * j / m
                if j / m > 0.86:
                    col *= 1 - 0.42 * (j / m - 0.86) / 0.14
            mesh.add(p, norm, col)
            x = start + 2 + (j - 1) * n + i
            z = start + 2 + (j - 1) * n + (i + 1) % n
            if j == 1:
                mesh.idx.extend([start, z, x])
            else:
                mesh.quad(x - n, z - n, z, x)
            if j == m - 1:
                mesh.idx.extend([start + 1, x, z])
    return surface


def fruit(layer, p, w, r, seed, ripe):
    v = R.Random(seed).uniform
    hero = layer == "Detail"
    full = hero and not lod
    other = layer == "Specimen" and not lod
    shade = color(
        (159, 97, 41)
        if ripe > 1
        else (
            (239, 165, 35)
            if ripe > 0.72
            else (177, 165, 47) if ripe > 0.42 else (94, 131, 47)
        )
    )
    c = p + w * r * 0.822
    surface = roughball(
        layer,
        c,
        w,
        r,
        r * (0.84 if ripe > 1 else 0.97),
        shade,
        72 if full else 34 if other else 14 if not lod else 7,
        44 if full else 22 if other else 10 if not lod else 5,
        seed,
        True,
    )
    if layer == "Cluster" and not lod:
        orb(layer, surface(0, 0), w, r * 0.073, r * 0.032, color((130, 65, 27)), 7, 2)
    if full or other:
        A, B = axis(w)
        q = surface(0, 0)
        orb(layer, q, w, r * 0.055, r * 0.023, color((109, 64, 30)), 9, 3)
        for j in range(7):
            side = A * cos(j * 0.898) + B * sin(j * 0.898)
            point(
                layer,
                q + w * 0.00031,
                q + side * v(0.0013, 0.0028) - w * 0.00032,
                0.00051,
                color((99, 51, 23)),
                shade * 0.73,
            )
        for j in range(225 if full else 52):
            t = acos(v(-0.976, 0.991))
            a = v(0, 2 * pi)
            q = surface(t, a)
            d = unit(q - c)
            rad = v(0.00009, 0.00048)
            orb(
                layer, q, d, rad, rad * 0.25, color((116, 68, 27)) * v(0.35, 1.25), 4, 2
            )
        for j in range(10):
            q = surface(v(2.91, 3.08), j * 0.628)
            point(
                layer,
                p - w * 0.002,
                q - w * 0.00067,
                0.00131,
                color((89, 89, 30)),
                color((139, 114, 43)),
            )


def floretHead(layer, p, w, seed, male):
    v = R.Random(seed).uniform
    scale = 1 if male else 0.89
    radius = 0.00546 if male else 0.0051
    height = 0.00655 if male else 0.00495
    c = p + w * height * 0.94
    main = color((118, 121, 39) if male else (112, 148, 45))
    full = layer in ("Detail", "Specimen") and not lod
    surface = roughball(
        layer,
        c,
        w,
        radius,
        height,
        main,
        32 if full else 8,
        19 if full else 6,
        seed,
        False,
    )
    if not full:
        return
    N = 398 if male else 216
    for j in range(N):
        a = j * 2.39996 + v(-0.06, 0.06)
        t = acos(1 - 2 * (j + v(0.09, 0.94)) / N)
        q = surface(t, a)
        d = unit((q - c) + w * ((q - c) @ w) * ((radius / height) ** 2 - 1))
        A, B = axis(d)
        d = unit(d + A * v(-0.41, 0.41) + B * v(-0.29, 0.29))
        f = v(0.82, 1.24)
        age = cos(t) * 0.38 + 0.5 + 0.18 * sin(a * 4 + t * 6) + v(-0.18, 0.18)
        shade = (
            main * v(0.78, 1.37)
            if age < 0.35
            else color((169, 155, 73) if male else (137, 163, 57)) * v(0.67, 1.28)
        )
        orb(layer, q, d, 0.00069 * f, 0.00032 * f, shade, 7, 3)
        if male:
            for sign in [-1, 1]:
                l = sign * B * 0.00018
                orb(
                    layer,
                    q + l,
                    d,
                    0.000224 * f,
                    0.00047 * f,
                    shade * v(0.81, 1.22),
                    5,
                    2,
                )
            if age < 0.145:
                continue
            tip = q + d * (v(0.00078, 0.00137) if age < 0.83 else v(0.00049, 0.00091))
            point(
                layer, q, tip, 0.000139, color((149, 150, 61)), color((238, 219, 158))
            )
            col = color((215, 178, 72) if age < 0.83 else (152, 102, 40)) * v(
                0.86, 1.24
            )
            for sign in (-1, 1):
                orb(
                    layer,
                    tip + sign * A * 0.000107,
                    unit(d + 0.51 * B),
                    0.000134,
                    0.000196,
                    col,
                    5,
                    2,
                )
        else:
            tip = q + d * v(0.00058, 0.00112)
            point(layer, q, tip, 0.000136, shade, color((232, 217, 131)))
            orb(layer, tip, d, 0.000109, 0.000095, color((209, 181, 92)), 4, 2)


def specimen(p):
    stalk = color((118, 74, 42))
    f = unit(ray(0.1, 0.32))
    length = [0.169, 0.144, 0.178][tree]
    layer = "ShowStalk"

    def stem(t):
        return (
            p
            + f * length * t
            + Y * 0.009 * sin(5 * t)
            + ray(pi / 2) * 0.009 * sin(6 * t + tree) * t
        )

    ts = [0, 0.15, 0.32, 0.49, 0.68, 0.81, 1]
    tube(
        layer,
        [stem(t) for t in ts],
        [0.0028 - 0.0019 * t for t in ts],
        9,
        [stalk * (0.79 + 0.48 * t) for t in ts],
    )
    for j, (t, a, y) in enumerate(
        [(0.15, 2.92, 1.05), (0.49, -1.64, 0.34), (0.81, 0.76, 0.32), (1, -0.67, 2.29)]
    ):
        base = stem(t)
        d = unit(ray(a + 0.13 * tree, y))
        end = base + d * 0.0085
        orb(layer, base, f, 0.003 - 0.00112 * t, 0.0025, stalk * 1.31, 8, 4)
        tube(
            layer,
            [base, base + d * 0.004 + Y * 0.001, end],
            [0.0013, 0.00096, 0.00069],
            7,
            [stalk, color((148, 133, 64)), color((141, 156, 58))],
        )
        leaf3(
            end,
            d,
            [0.114, 0.097, 0.128, 0.068][j] * (1 + 0.062 * sin(17 * j + 12 * tree)),
            color([(50, 105, 44), (46, 92, 39), (79, 132, 53), (156, 142, 58)][j]),
            154 + 19 * tree + j,
            twist=[0.74, 0.11, -0.69, -0.34][j],
        )
        point(
            layer,
            base,
            base + Y * 0.004 + f * 0.004,
            0.0014,
            stalk,
            color((153, 80, 38)),
        )
    q = stem(1)
    for k in range(2):
        point(
            layer,
            q,
            q + Y * (0.015 - 0.005 * k) + f * (0.011 + 0.007 * k),
            0.0021,
            stalk,
            color((173, 82, 46)),
        )
    if tree == 0:
        return
    for j, t in enumerate([0.15, 0.81]):
        base = stem(t)
        d = unit(ray(1.93 if not j else 0.92, -1.51))
        L = (0.036 if not j else 0.031) if tree == 2 else 0.0087
        tip = base + d * L
        tube(
            "Specimen",
            [base, base + d * L * 0.36 + Y * L * 0.1, tip],
            [0.00183, 0.00126, 0.00162] if tree == 2 else [0.00092, 0.00074, 0.001],
            8,
            [stalk, color((121, 122, 50)), color((118, 128, 41))],
        )
        layer = "Specimen" if j else "Detail"
        if tree == 1:
            floretHead(layer, tip, d, 308 + j, not j)
        else:
            fruit(layer, tip, d, 0.0203 if j else 0.0316, 47 + j, 0.14 if j else 0.95)


def section():
    # Longitudinal cutaway, separate glTF scene for studying the pulp.
    m = meshes["Cut"]
    n = 80
    v = R.Random(70).uniform

    def edge(a):
        return 0.031 * (
            1
            + 0.055 * sin(3 * a)
            + 0.039 * sin(5 * a + 0.46)
            - 0.158 * exp(-14 * (1 - sin(a)))
            - 0.086 * exp(-23 * (1 + sin(a)))
        )

    def radial(a):
        return np.array([cos(a), sin(a) * 0.942, 0.0])

    Z = ray(pi / 2)

    def ring(i, r, z, normal, shade):
        k0 = len(m.verts)
        for j in range(n):
            a = j * 2 * pi / n
            w = radial(a)
            p = w * r * edge(a) + Z * z
            m.add(
                p,
                unit(Z * cos(normal) + w * sin(normal)),
                shade * (0.97 + 0.066 * sin(17 * a + r * 18) + v(-0.05, 0.05)),
            )
            if i:
                k = k0 + j
                l = k0 + (j + 1) % n
                m.quad(k - n, l - n, l, k)

    m.add(O, -Z, color((167, 118, 26)))
    for i, a in enumerate(np.linspace(0.064, pi / 2, 17)):
        ring(i, sin(a), -0.028 * cos(a), pi - a, color((204, 145, 37)))
    for j in range(n):
        m.idx.extend([0, (j + 1) % n + 1, j + 1])
    for i, (r, z, c) in enumerate(
        [
            (1, 0.00024, (220, 162, 46)),
            (0.947, 0.00048, (244, 189, 85)),
            (0.903, 0.00064, (242, 203, 139)),
            (0.854, 0.00076, (251, 173, 124)),
            (0.72, 0.001, (216, 93, 75)),
            (0.54, 0.0013, (206, 79, 73)),
            (0.32, 0.00148, (229, 114, 90)),
            (0.137, 0.00164, (244, 164, 132)),
            (0.043, 0.00156, (237, 177, 136)),
        ]
    ):
        ring(1, r, z, 0.48 if i == 0 else 0.061, color(c))
    k = len(m.verts)
    m.add(Z * 0.00159, Z, color((241, 183, 152)))
    for j in range(n):
        m.idx.extend([k - n + j, k - n + (j + 1) % n, k])
    for j in range(88):
        a = j * 2.4
        x = radial(a)
        p = x * v(0.004, 0.018) + Z * 0.00158
        point(
            "Cut",
            p,
            x * (edge(a) * v(0.76, 0.907)) + Z * 0.00084,
            v(0.00008, 0.00029),
            color((202, 81, 70)),
            color((232, 145, 114)),
        )
    for a, distance, turn, size in [
        (0.14, 0.014, 0.34, 0.95),
        (1.24, 0.011, 0.43, 0.69),
        (2.44, 0.015, -0.67, 0.92),
        (3.52, 0.013, 0.27, 0.81),
        (4.65, 0.014, -0.22, 1.06),
        (5.52, 0.016, -0.4, 0.56),
    ]:
        d = unit(radial(a + turn))
        p = radial(a) * distance + Z * 0.00127
        for z, r, h, col in [
            (0, 0.0065, 0.0092, (201, 83, 65)),
            (0.001, 0.0054, 0.0075, (251, 176, 123)),
            (0.002, 0.0048, 0.0068, (157, 78, 49)),
            (0.0028, 0.0044, 0.0063, (230, 186, 133)),
            (0.0032, 0.0037, 0.0056, (245, 223, 182)),
        ]:
            start = len(m.verts)
            orb("Cut", p + Z * z, d, r * size, h * size, color(col), 15, 9, 0.036)
            for t in range(start, len(m.verts)):
                b = list(m.verts[t])
                b[2] = (b[2] - p[2] - z) * 0.285 + p[2] + z
                b[3:6] = unit(np.array([b[3], b[4], b[5] / 0.285]))
                m.verts[t] = tuple(b)
    tube(
        "Cut",
        [Y * 0.021 - Z * 0.005, Y * 0.035 - Z * 0.008, Y * 0.046 - Z * 0.014],
        [0.0027, 0.00165, 0.00197],
        10,
        [color((95, 81, 24)), color((116, 120, 40)), color((153, 142, 62))],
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


boxLow = np.zeros((1200, 3))
boxHigh = boxLow.copy()
uCount = [0]
uVal = np.zeros(60000)
uDir = np.zeros((60000, 3))
uCenter = uDir.copy()
anchors = []


def organ(base, w, seed):
    m = meshes["Cluster"]
    start = len(m.verts)
    v = R.Random(711 * seed).uniform
    fruiting = tree == 2
    male = seed % 3 != 1
    length = v(0.031, 0.04) if fruiting else v(0.007, 0.010)
    tip = base + w * length
    r = 0.002 if fruiting else 0.001
    tube(
        "Cluster",
        [base, tip],
        [1.18 * r, 0.93 * r],
        4 if not lod else 3,
        [bark, color((123, 132, 53))],
        cap=False,
    )
    stage = v(0.16, 1) ** 0.64 if fruiting else (0.95 if male else 0.4)
    if fruiting:
        rad = 0.017 + 0.015 * stage
        if lod == 2:
            shade = color(
                (239, 168, 43)
                if stage > 0.7
                else (182, 170, 44) if stage > 0.42 else (93, 141, 49)
            )
            orb("Cluster", tip + w * rad * 0.83, w, rad, rad * 0.94, shade, 6, 3)
        else:
            fruit("Cluster", tip, w, rad, seed, stage)
    else:
        h = 0.0068 if male else 0.0052
        c = tip + w * h * 0.94
        tone = color((206, 181, 73) if male else (152, 166, 52))
        if lod:
            orb(
                "Cluster",
                c,
                w,
                0.0057,
                h,
                tone,
                6 if lod == 1 else 5,
                4 if lod == 1 else 2,
            )
        else:
            surf = roughball("Cluster", c, w, 0.00556, h, tone, 10, 7, seed, False)
            for j in range(29 if male else 17):
                q = surf(acos(1 - 2 * (j + 0.55) / (29 if male else 17)), j * 2.39996)
                d = unit(q - c)
                f = v(0.82, 1.17)
                point(
                    "Cluster",
                    q,
                    q + d * f * 0.00126,
                    0.00048,
                    tone * 0.83,
                    color((255, 219, 102) if male else (222, 218, 109)),
                )
                if male and j % 2:
                    orb(
                        "Cluster",
                        q + d * f * 0.00113,
                        d,
                        0.0004,
                        0.00031,
                        color((245, 194, 64)),
                        4,
                        2,
                    )
    anchors.append(
        [
            start,
            len(m.verts),
            *[round(float(x), 6) for x in base],
            *[round(float(x), 4) for x in w],
            round(stage, 3),
            0,
        ]
    )


def at_tip(p, a, L, seed, crown, twig_axis, twig_size):
    # Alternate leaf axils along a curved fertile branchlet.
    v = R.Random(seed).uniform
    out = unit(p - Y * p[1])
    d = unit(
        0.44 * ray(a, v(0.11, 1.2))
        + out * 0.94
        + 0.41 * twig_axis
        - Y * (0.65 if tree == 2 else 0.32)
    )
    L = max(L, 0.325)
    side = unit(cross(d, Y))
    ts = [0, 0.34, 0.59, 0.8, 1.0]
    curve = [
        p
        + L
        * (
            d * t
            + Y * (0.29 if tree == 2 else 0.14) * t * (1 - t)
            + side * 0.032 * sin(pi * t)
        )
        for t in ts
    ]
    r = max(0.0039, twig_size)
    rotation = stem(
        curve,
        [r * 1.11, r * 0.89, r * 0.76, r * 0.62, r * 0.51],
        4 if not lod else 3,
        seed,
    )
    nodes = p + (np.asarray(curve) - p) @ rotation.T
    side = rotation @ side
    d = rotation @ d
    tint = color(
        R.Random(seed).choice(
            [
                (54, 119, 56),
                (78, 128, 44),
                (56, 105, 48),
                (76, 118, 43),
                (62, 127, 61),
                (81, 140, 58),
            ]
        )
    ) * (0.78 + 0.33 * crown)
    for k in range(3 if lod < 2 else 2):
        V = side * (-1) ** k + Y * v(0.8, 1.46) + d * v(-0.73, 0.31)
        span = v(0.26, 0.397) * (1.12 if lod else 1.0)
        leafcard(
            nodes[k],
            V,
            span,
            span * 0.452,
            tint * v(0.85, 1.14),
            v(-0.61, 0.61),
            v(0.14, 0.34),
            True,
        )
    for k in range(2, 5):
        shoot = unit(side * (-1) ** k + Y * v(0.41, 1.27) + d * v(-0.53, 0.38))
        length = v(0.092, 0.144)
        shade = tint * v(0.87, 1.31)
        if lod:
            leafcard(
                nodes[k],
                shoot,
                length,
                length * 0.24,
                shade,
                v(-0.67, 0.67),
                0.22,
                False,
            )
        else:
            leaf3(nodes[k], shoot, length, shade, seed + k, "Blade", v(-0.62, 0.62))
    w = unit(
        out * 0.9 + 0.4 * d - Y * (2.3 if tree == 2 else 0.65) + side * v(-0.38, 0.38)
    )
    organ(nodes[-1], w, seed)
    if seed % 3 and lod < 2:
        organ(nodes[-2], unit(w - side * 0.6), seed + 47)


def spray(p, a, L, seed, crown, feature, twig_axis, twig_size, outer):
    if (
        tree
        and not feature
        and outer
        and R.Random(seed * 57).random() < (0.89 if outer == 2 else 0.39)
    ):
        at_tip(p, a, L, seed, crown, twig_axis, twig_size)
        return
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
    tint = (
        color(
            R.Random(seed).choice(
                [
                    (54, 119, 56),
                    (78, 128, 44),
                    (56, 105, 48),
                    (76, 118, 43),
                    (62, 127, 61),
                    (81, 140, 58),
                ]
            )
        )
        * (0.64 + 0.45 * crown)
        * v(0.82, 1.19)
    )
    size = [0.115, 0.169, 0.179][tree] * v(0.82, 1.17)
    if feature and not lod:
        specimen(Q)
    for k in range(int([v(3.6, 6.8), 3, 2][lod])):
        angle = a + 2.38 * k + v(-0.39, 0.39)
        V = ray(angle, v(-0.22, 1.32)) + d * 0.6
        span = size * v(1.89, 2.91) * [1, 1.2, 1.4][lod]
        origin = p + d * L * (0.12 + 0.161 * k if lod < 2 else 0.16)
        if lod == 2:
            origin = p
            span += 0.13
        leafcard(
            origin,
            V,
            span,
            span * v(0.41, 0.56),
            tint * v(0.76, 1.27),
            v(-1.24, 1.24),
            v(0.17, 0.47),
            True,
        )
    if not lod:
        for k in range(4 if seed % 4 else 5):
            ang = a + k * 2.4 + v(-0.22, 0.22)
            fresh = (seed % 5 == 1 or (not tree and seed % 3 == 1)) and k > 2
            V = ray(ang, v(-0.18, 1.09) + 0.49 * fresh) + d * 0.43
            col = (
                color((171, 166, 61) if k == 3 else (191, 130, 53))
                if fresh
                else tint * v(0.84, 1.21)
            )
            length = size * v(0.66, 1.04) * (0.76 if fresh else 1)
            leafcard(
                p + d * L * (0.38 + 0.155 * k),
                V,
                length,
                length * v(0.21, 0.285),
                col,
                v(-0.78, 0.78),
                v(0.13, 0.41),
                False,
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
    bark = color([(151, 128, 88), (151, 132, 111), (141, 124, 102)][i])
    radius = [0.055, 0.241, 0.34][i]
    scale = [0.44, 1, 1.06][i]
    # Individual centre lines give the sapling, high crown and old spreading fork their own structure.
    axes = [
        [
            [
                (0, -0.035, 0),
                (0.01, 0.29, 0.03),
                (-0.072, 0.91, 0.02),
                (0.017, 1.52, -0.03),
                (0.045, 2.04, 0.12),
                (0.162, 2.62, 0.034),
                (0.104, 3.2, -0.023),
            ]
        ],
        [
            [
                (0, -0.1, 0),
                (0.03, 0.35, 0.0),
                (-0.11, 1.45, -0.03),
                (-0.19, 2.63, 0.16),
                (0.04, 4.04, 0.14),
                (0.02, 5.46, 0.0),
                (-0.26, 6.42, -0.08),
                (-0.18, 7.68, 0.04),
                (0.29, 9.44, 0.25),
                (0.65, 10.78, 0.06),
            ]
        ],
        [
            [
                (0, -0.15, 0),
                (0.01, 0.46, 0.01),
                (-0.21, 1.08, 0.07),
                (-0.34, 1.79, 0.03),
                (-1.12, 2.8, 0.08),
                (-1.42, 3.93, -0.17),
                (-1.86, 4.8, -0.21),
                (-2.24, 6.01, 0.08),
            ],
            [
                (-0.304, 1.53, 0.023),
                (0.22, 2.32, 0.05),
                (1.06, 2.91, 0.06),
                (1.37, 3.95, 0.23),
                (1.82, 5.33, -0.05),
                (1.55, 6.68, 0.17),
            ],
            [
                (-0.25, 1.88, 0.09),
                (-0.08, 2.97, -0.76),
                (0.32, 4.04, -1.03),
                (0.13, 5.74, -0.82),
                (0.32, 6.98, -0.65),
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
        v = R.Random(746 + j + 99 * i).uniform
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
    n = [12, 25, 29][i]
    for j in range(n):
        v = R.Random(977 * i + j + 26).uniform
        sub = j % len(lines)
        line = lines[sub]
        level = j // len(lines)
        levels = (n - 1 - sub) // len(lines)
        t = (level + v(-0.22, 0.22) * (0 < level < levels)) / levels
        a = j * 2.39996 + v(-0.39, 0.39) + 1.1
        if i == 2:
            a = (
                (1.49 + v(-0.57, 0.57))
                if j in (8, 14, 17, 20, 23, 26)
                else [pi, 0.0, 4.71][sub] + v(-1.49, 1.49)
            )
        start = [0.26, 0.37, 0.349][i]
        at = round((len(line) - 1) * (start + (1 - start) * t))
        base = line[at]
        R0 = radii[sub][at]
        parent = unit(line[min(len(line) - 1, at + 1)] - line[at - 1])
        extent = [
            0.45 + 0.32 * sin(t * pi) - 0.38 * t,
            1.95 + 1.72 * sin(t * pi) - 1.62 * t * t,
            1.79 + 0.76 * sin(t * pi) - 1.12 * t**2,
        ][i] * v(0.83, 1.17)
        side = ray(a + pi / 2)
        rise = scale * v(0.52, 1.22)
        if i == 2 and j % 3 == 1:
            rise -= 0.46 * scale * (1 - t)
        delta = (
            ray(a) * extent
            + Y * rise
            + ray(0.32) * (0.42 if i == 1 else 0.05) * sin(pi * t)
        )
        # Begin by following the grain of the parent, then arc outward and up.
        r = min(
            R0 * (0.92 if at == len(line) - 1 else 0.599),
            [0.018, 0.094, 0.102][i] * (1 - 0.613 * t) * v(0.84, 1.12),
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
            seed = 701 + 401 * i + j * 71 + k * 9
            v = R.Random(seed).uniform
            q = branch[idx]
            ax = unit(q - branch[idx - 1])
            a2 = a + (-1) ** k * v(0.69, 1.64)
            way = unit(ray(a2, v(0.12, 0.96)) + 0.23 * ax)
            if k == count - 1:
                way = unit(way * 0.55 + ax)
            reach = scale * v(0.461, 0.945) * (0.74 + 0.27 * (1 - t))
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
                twig_axis = unit(shaft[node] - shaft[node - 1])
                twig_size = rad[node] * (0.86 if node == 10 else 0.548)
                spray(
                    shaft[node],
                    a2 + v(-1.96, 1.96),
                    scale * v(0.185, 0.53),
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
                lines[0][-1] + Y * 0.14 * j + ray(j * 1.2) * 0.01 * (j > 0)
                for j in range(6)
            ]
        )
        turn = stem(shoot, np.linspace(0.0058, 0.0019, 6), 6, 48)
        shoot = (shoot - shoot[0]) @ turn.T + shoot[0]
        for j in range(5):
            leafcard(
                shoot[j],
                ray(j * 2.4, 1.3 + j * 0.29),
                0.153 - j * 0.009,
                0.032,
                color((127 + j * 14, 158 - j * 6, 47)),
                j * 0.43,
                0.17,
                False,
            )
    fuse()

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
        if i == 2:
            for j in range(12):
                r = v(0.019, 0.031)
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
        asset={"version": "2.0", "generator": "Bach Nong Chi - Chay rung V4"},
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
