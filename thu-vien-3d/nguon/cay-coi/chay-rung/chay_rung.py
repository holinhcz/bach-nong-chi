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
        217
        + 12 * noise(30, 5)
        + 9 * noise(6, 1)
        + 8 * noise(0.4, 0.4)
        - 104 * fissure
        + 14 * np.sin(a)
    )
    wood += np.clip((noise(6, 4) * 0.75 + noise(1, 1) * 0.25 - 1) * 35, 0, 46)
    b = np.zeros((1024, 512, 4), "uint8")
    b[:512, :, :3] = wood.clip(66, 255)[:, :, None]
    b[:512, :, 3] = 255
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
    for i in range(10):
        t = 0.055 + i * 0.071
        tip = (
            (-1) ** i * (0.418 - 0.24 * t**3) * rng.uniform(0.74, 1.12),
            (0.02 + 0.32 * t + rng.uniform(-0.1, 0.085)),
        )
        mask, c = blade(A, B - t, tip, 1.03)
        place(256, 512, mask, c * (0.86 + 0.21 * t))
    place(256, 512, *blade(A, B - 0.68, (0.028, 0.306), 1.28))
    # Fine colour modulation across the lower right patch for solid leaf surfaces.
    extra = 215 + 6 * noise(3, 4) + 4 * noise(1, 1)
    b[768:, 256:, :3] = extra[:256, :256, None].clip(75, 255)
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
                i / n,
                (0.52 if uv else 0.008) + 0.465 * j / (len(ps) - 1),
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
            if layer == "Trunk":
                ridge += 0.21 * cos(z * 7 + 0.42 * h) * exp(-max(0, p[1]) * 1.73)
            shade = bark * (0.86 + 0.21 * sin(j * 0.65 + z * 4 + seed) + 0.87 * ridge)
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
    rows = 1 if lod or cluster else 2
    cols = 2 if lod or not cluster else 3
    for j in range(rows + 1):
        t = j / rows
        r = roll + 0.22 * t
        side = s * cos(r) + up * sin(r)
        centre = p + L * (d * t + Y * (0.35 * t * (1 - t) - arc * t * t))
        if layer == "Litter":
            centre[1] = 0.006 + 0.04 * L * sin(t * pi)
        n = unit(cross(side, d + Y * (0.35 * (1 - 2 * t) - 2 * arc * t)))
        for i in range(cols):
            u = i / (cols - 1)
            x = 2 * u - 1
            q = centre + side * x * w + n * (1 - abs(x)) * 0.16 * w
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
    rows = 28 if not lod else 8
    cols = 11 if not lod else 3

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
                    + 0.023 * sin(31 * t - 3 * abs(x))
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
                c * (0.8 + 0.16 * t + 0.056 * sin(j * 1.7) + 0.058 * x),
                0.62,
                0.86,
            )
            if j and h:
                z = len(m.verts) - 1
                m.quad(z - cols - 1, z - cols, z, z - 1)
    if not lod:
        vein = color((186, 186, 94))
        ts = np.linspace(0, 0.991, 24)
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
                ts = np.linspace(0, 1, 9)
                path = [
                    at(t + (0.194 - 0.097 * t) * u**1.42, k * 0.962 * u) + up * 0.000125
                    for u in ts
                ]
                tube(
                    layer,
                    path,
                    [L * (0.0026 - 0.0024 * u) for u in ts],
                    3,
                    [vein * 0.57] * len(ts),
                    cap=False,
                )


def roughball(layer, c, axisY, r, h, shade, n, m, seed, isFruit):
    # Warped sections around a bent axis, including shallow grooves and speckled lenticels.
    a, b = axis(axisY)
    mesh = meshes[layer]
    start = len(mesh.verts)

    def surface(t, theta):
        k = sin(t)
        y = cos(t)
        flutes = (
            0.059 * sin(theta * 4 + 0.73 * y + seed)
            + 0.029 * sin(theta * 7 - 2 * y)
            + 0.038 * cos(theta * 2 + 1.7 * y)
        )
        skin = (
            0.009
            * sin(26 * theta + t * 11 + 1.3 * cos(theta * 8 - t * 9))
            * sin(t * 42 + 1.6 * cos(5 * theta + t * 6))
            if isFruit
            else 0
        )
        radius = r * k * (1 + 0.072 * y + flutes * k + skin)
        return (
            c
            + axisY * h * y
            + (a * cos(theta) + b * sin(theta)) * radius
            + a * (r * 0.094 * k * k)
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
            hue = (
                0.91
                + 0.089 * sin(i * 4.2 + seed + j * 4)
                + 0.092 * cos(3 * th + j * 0.27)
            )
            col = shade * hue
            if isFruit and j < m * 0.46:
                col = col * ((0.44 + 0.56 * j / (m * 0.46))) + color(
                    (106, 132, 40)
                ) * 0.52 * (1 - j / (m * 0.46))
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
    shade = color(
        (213, 151, 39)
        if ripe > 0.72
        else (202, 173, 47) if ripe > 0.42 else (128, 153, 45)
    )
    c = p + w * r * 0.93
    surface = roughball(
        layer,
        c,
        w,
        r,
        r * 1.057,
        shade,
        88 if full else 28 if layer == "Specimen" and not lod else 10,
        52 if full else 17 if layer == "Specimen" and not lod else 7,
        seed,
        True,
    )
    orb(layer, c + w * 1.05 * r, w, 0.00182, 0.00086, color((117, 67, 24)), 7, 3)
    if full:
        for j in range(760):
            t = acos(v(-0.965, 0.976))
            a = v(0, 2 * pi)
            q = surface(t, a)
            d = unit(q - c)
            rad = v(0.00012, 0.00046)
            orb(layer, q, d, rad, rad * 0.34, shade * v(0.22, 1.04), 4, 2)
        for j in range(13):
            d = unit(surface(2.86, j * 2.4) - p + w * 0.005)
            point(
                layer,
                p - w * 0.0024,
                p + d * 0.009,
                0.00153,
                color((118, 114, 42)),
                color((169, 134, 55)),
            )


def floretHead(layer, p, w, seed, male):
    v = R.Random(seed).uniform
    scale = 1 if male else 0.89
    radius = 0.0068 if male else 0.0096
    height = 0.0169 if male else 0.0094
    c = p + w * height * 0.94
    main = color((174, 159, 60) if male else (112, 148, 45))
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
    N = 473 if male else 284
    for j in range(N):
        a = j * 2.39996 + v(-0.025, 0.025)
        t = acos(1 - 2 * (j + 0.5) / N)
        q = surface(t, a)
        d = unit((q - c) + w * ((q - c) @ w) * ((radius / height) ** 2 - 1))
        A, B = axis(d)
        scale = v(0.82, 1.17)
        orb(layer, q, d, 0.00083 * scale, 0.00064 * scale, main * v(0.84, 1.33), 5, 2)
        tip = q + d * v(0.00125, 0.00223)
        point(layer, q, tip, 0.00023, color((162, 151, 53)), color((251, 231, 165)))
        if male:
            for sign in (-1, 1):
                orb(
                    layer,
                    tip + sign * A * 0.000173,
                    A,
                    0.00021,
                    0.00024,
                    color((255, 205, 73)) * v(0.83, 1.2),
                    4,
                    2,
                )
        else:
            for sign in (-1, 1):
                point(
                    layer,
                    tip - d * 0.00056,
                    tip + A * sign * 0.00035,
                    0.000115,
                    color((193, 186, 102)),
                    color((244, 218, 129)),
                )


def specimen(p):
    stalk = color((134, 113, 55))
    f = unit(np.array([0.88, 0.43, 0.11]))
    q = p + f * 0.198
    layer = "ShowStalk"
    tube(
        layer,
        [p, p + f * 0.068 + Y * 0.004, p + f * 0.15, q],
        [0.0051, 0.0042, 0.0032, 0.0015],
        8,
        [stalk, stalk, stalk, color((125, 142, 51))],
        cap=True,
    )
    for j, (t, a, y) in enumerate(
        [(0.34, 2.38, 0.91), (0.76, 0.11, 0.47), (1, -0.82, 1.24)]
    ):
        base = p + f * 0.198 * t + (Y * 0.004 if t == 0.34 else O)
        d = unit(ray(a, y))
        end = base + d * 0.019
        tube(layer, [base, end], [0.0015, 0.00101], 6, [stalk, color((150, 163, 65))])
        leaf3(
            end,
            d,
            0.132 if j < 2 else 0.085,
            color([(64, 126, 52), (87, 142, 52), (161, 146, 53)][j]),
            101 + j,
            twist=[0.68, -0.55, 0.21][j],
        )
    point(layer, q, q + Y * 0.031 + f * 0.017, 0.0033, stalk, color((178, 89, 47)))
    if tree == 0:
        return
    for j, t in enumerate([0.34, 0.76]):
        base = p + f * 0.198 * t + (Y * 0.004 if t == 0.34 else O)
        d = unit(ray(1.763 if not j else 0.21, -1.33))
        tip = base + d * (0.043 if tree == 2 else 0.031)
        tube(
            "Specimen",
            [base, base + d * 0.012 + Y * 0.004, tip],
            [0.0026, 0.00194, 0.0021],
            7,
            [stalk, stalk, color((119, 134, 45))],
        )
        layer = "Specimen" if j else "Detail"
        if tree == 1:
            floretHead(layer, tip, d, 308 + j, not j)
        else:
            fruit(layer, tip, d, 0.0221 if j else 0.0304, 47 + j, 0.14 if j else 0.95)


def spray(p, a, L, seed, crown, feature=False):
    v = R.Random(seed).uniform
    d = unit(ray(a, v(0.13, 1.83)))
    Q = p + d * L
    if lod < 2:
        tube(
            "Twigs",
            [p, Q],
            [0.006, 0.0017],
            3,
            [bark * 0.72, color((139, 116, 53))],
            cap=False,
        )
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
    size = [0.151, 0.196, 0.205][tree]
    if feature:
        specimen(Q)
    for k in range([5, 3, 2][lod]):
        angle = a + 2.38 * k + v(-0.39, 0.39)
        V = ray(angle, v(-0.22, 1.32)) + d * 0.6
        span = size * v(1.76, 2.68) * [1, 1.21, 1.43][lod]
        origin = p + d * L * (0.16 + 0.19 * k if lod < 2 else 0.16)
        if lod == 2:
            origin = p
            span += 0.13
        leafcard(
            origin,
            V,
            span,
            span * 0.50,
            tint * v(0.81, 1.16),
            v(-1.24, 1.24),
            v(0.17, 0.47),
            True,
        )
    if not lod:
        for k in range(5):
            ang = a + k * 2.4 + v(-0.22, 0.22)
            fresh = seed % 7 == 1 and k > 2
            V = ray(ang, v(-0.18, 1.09) + 0.49 * fresh) + d * 0.43
            col = (
                color((171, 166, 61) if k == 3 else (191, 130, 53))
                if fresh
                else tint * v(0.84, 1.21)
            )
            length = size * v(0.69, 1.05)
            leafcard(
                p + d * L * (0.38 + 0.155 * k),
                V,
                length,
                length * v(0.21, 0.285),
                col,
                v(-0.78, 0.78),
                v(0.23, 0.55),
                False,
            )
    v = R.Random(seed * 5).uniform
    if tree and not feature and v(0, 1) < (0.19 if tree == 2 else 0.15) and not lod:
        w = unit(ray(a, -2.41))
        base = p + d * 0.67 * L
        q = base + w * 0.041
        tube(
            "Cluster",
            [base, q],
            [0.003, 0.002],
            4,
            [bark, color((116, 133, 41))],
            cap=False,
        )
        if tree == 2:
            fruit("Cluster", q, w, v(0.022, 0.032), seed, v(0.18, 1))
        else:
            floretHead("Cluster", q, w, seed, seed % 3 != 1)


def model(i):
    global tree, meshes, bark
    tree = i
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
            "Litter",
        ]
    }
    bark = color([(153, 127, 90), (139, 131, 114), (126, 117, 102)][i])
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
                (0.24, 8.64, 0.25),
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
    for j, pts in enumerate(axes):
        baseR = radius * [1, 0.68, 0.52][j]
        r = baseR * np.interp(
            np.linspace(0, 1, len(pts)),
            [0, 0.13, 0.39, 0.75, 1],
            [1.61 if not j else 1.06, 1.02, 0.79, 0.49, 0.063],
        )
        lines.append(
            wood("Trunk", pts, r, [24, 12, 7][lod], [51, 23, 12][lod], 401 + j)
        )
    for j in range(10):
        v = R.Random(746 + j).uniform
        a = j * 2 * pi / 10 + v(-0.124, 0.124)
        d = ray(a)
        s = ray(a + pi * 0.5)
        r = radius * v(0.31, 0.63)
        L = radius * v(3.4, 6.51)
        h = radius * v(1.26, 2.46)
        path = [
            Y * h + d * radius * 0.59,
            d * radius * 1.02 + Y * h * 0.51,
            d * L * 0.44 + Y * r * 0.49 + s * r * v(-0.5, 0.5),
            d * L * 0.77 + Y * r * 0.083 + s * r * v(-0.66, 0.66),
            d * L - Y * r * 0.22,
        ]
        wood(
            "Trunk",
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
    if not lod and i:
        for j in range(9):
            center = lines[0][2 + j]
            angle = 1.31 + j * 2.39
            q = center + ray(angle, 0.21) * radius * 1.02
            wood(
                "Trunk",
                [center, q, q + ray(angle, 0.42) * radius * 0.098],
                [radius * 0.24, radius * 0.16, radius * 0.112],
                9,
                5,
                17 + j,
            )
    n = [12, 22, 24][i]
    for j in range(n):
        v = R.Random(977 * i + j + 26).uniform
        sub = j % len(lines)
        line = lines[sub]
        t = j / (n - 1)
        a = j * 2.39996 + v(-0.38, 0.38) + 1.1
        if i == 2:
            a = [pi, 0.0, 4.71][sub] + v(-1.52, 1.52)
        start = [0.22, 0.31, 0.35][i]
        base = line[round((len(line) - 1) * (start + (0.996 - start) * t))]
        extent = [
            0.45 + 0.32 * sin(t * pi) - 0.38 * t,
            1.85 + 1.57 * sin(t * pi) - 1.69 * t * t,
            1.79 + 0.76 * sin(t * pi) - 1.12 * t**2,
        ][i] * v(0.81, 1.21)
        delta = ray(a) * extent + Y * scale * v(0.46, 1.05)
        side = ray(a + pi / 2)
        path = [
            base
            + delta * u
            + Y * scale * (0.19 * sin(2 * pi * u) + v(-0.068, 0.068))
            + side * scale * v(-0.23, 0.23)
            for u in (0.19, 0.41, 0.7, 0.86, 1.0)
        ]
        path = [base] + path
        r = [0.023, 0.104, 0.118][i] * (1 - 0.68 * t) * v(0.76, 1.19)
        branch = wood(
            "Boughs",
            path,
            [r * h for h in (1.39, 0.91, 0.73, 0.48, 0.24, 0.058)],
            [8, 5, 3][lod],
            [14, 8, 6][lod],
            j,
        )
        count = [4, 6, 6][i]
        for k in range(count):
            seed = 701 + 401 * i + j * 71 + k * 9
            v = R.Random(seed).uniform
            q = branch[round((0.25 + 0.75 * k / (count - 1)) * (len(branch) - 1))]
            a2 = a + (-1) ** k * v(0.46, 1.63)
            E = q + ray(a2, v(0.08, 1.16)) * scale * v(0.47, 0.986)
            M = (
                0.5 * (q + E)
                + Y * scale * v(-0.09, 0.13)
                + side * scale * v(-0.12, 0.12)
            )
            tube(
                "Twigs",
                [q, M, E],
                [0.027 * scale, 0.013 * scale, 0.0039],
                4 if not lod else 3,
                [bark * 0.76, bark, bark * 1.15],
                cap=False,
            )
            for h in range([3, 4, 4][i]):
                spray(
                    M if h == 0 else E,
                    a2 + v(-1.96, 1.96),
                    scale * v(0.24, 0.47),
                    seed + h,
                    t,
                    j == 0 and k == count - 1 and h == 2,
                )
    if not lod:
        v = R.Random(25 + i).uniform
        for j in range([31, 96, 121][i]):
            sz = v(0.091, 0.167)
            p = ray(j * 2.3999) * scale * v(0.18, 2.58) + Y * 0.007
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
                p = ray(v(0.23, 2.71)) * v(0.72, 2.9) + Y * r * 2.01
                fruit("Cluster", p, -Y, r, j, 0.96)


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
        if not m.verts:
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
        if layer in ("Trunk", "Roots", "Boughs", "Leaves", "Litter"):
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
        materials.append(mat)
    gltf = dict(
        asset={"version": "2.0", "generator": "Bach Nong Chi - Chay rung V1"},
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
