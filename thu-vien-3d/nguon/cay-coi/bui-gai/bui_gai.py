from math import *
import random as R, json, struct, io, sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = Path(__file__).resolve().parent / "build"
OUT.mkdir(exist_ok=True)
names = ["bui-gai-bo", "bui-gai-hoa", "bui-gai-qua"]

Y = np.array([0.0, 1.0, 0.0])


def unit(v):
    return v / (np.linalg.norm(v) + 1e-12)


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
    rng = np.random.default_rng(144)
    N = 512

    def noise(h, w):
        z = gaussian_filter(rng.normal(size=(N, N)), (h, w), mode="wrap")
        return z / z.std()

    y, x = np.mgrid[:N, :N] / N
    phase = x * 49 + 0.031 * noise(55, 6) + 0.016 * noise(12, 2)
    wood = (
        200
        + 22 * noise(24, 2)
        + 10 * noise(3, 1)
        + 6 * noise(0.4, 0.4)
        - 63 * np.exp(-8 * (1 + np.cos(phase * 2 * pi)))
        + 15 * np.sin(phase * 2 * pi)
    )
    # Curved secondary veins meet the midrib and merge into finer reticulation.
    u = np.abs(x - 0.5) * 2
    v = (y - 0.516 + 0.5) / 0.46
    ridge = v * 8 - 1.74 * u**1.23 + u * 0.4 * v + 0.025 * noise(6, 12)
    d = np.abs(ridge - np.round(ridge))
    leaf = (
        205
        + 14 * noise(8, 8)
        + 4 * noise(1, 0.9)
        + 4 * noise(1, 4)
        + 6 * np.cos(2 * pi * ridge)
    )
    leaf += 36 * np.exp(-((d / 0.047) ** 2)) * (1 - u * 0.64) + 53 * np.exp(
        -((u / 0.023) ** 2)
    )
    fine = abs(np.sin((v * 29 + u * 3 + noise(3, 8) * 0.12) * pi))
    leaf += 13 * np.exp(-((fine / 0.24) ** 2))
    leaf -= np.clip((noise(2, 2) - 2.04) * 33, 0, 60)
    pixels = np.round(np.vstack([wood, leaf]).clip(65, 255) / 4) * 4
    f = io.BytesIO()
    Image.fromarray(np.uint8(pixels.clip(65, 255))).save(f, format="PNG")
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


# All lengths are in metres. Each cane carries alternate pinnate leaves and reflexed prickles.
def leaf(layer, p, az, el, roll, L, w, c, seed, fallen=False):
    rng = R.Random(seed)
    v = rng.uniform
    d = ray(az)
    f = d * cos(el) + Y * sin(el)
    B = ray(az + pi / 2)
    s = B * cos(roll) + (Y * cos(el) - d * sin(el)) * sin(roll)
    normal = cross(s, f)
    m = meshes[layer]
    k0 = len(m.verts)
    arc = v(0.075, 0.18)
    bend = v(-0.14, 0.14)
    drop = v(0.13, 0.32)
    twist = v(-0.29, 0.29)
    if fallen:
        arc = 0.065
        drop = 0.036
    aged = v(0, 1) < 0.145
    rows = (
        ([24, 7, 4][lod] if layer == "ShowLeaf" else [18, 6, 3][lod])
        if not fallen
        else 10
    )
    width = 5 if layer == "ShowLeaf" and not lod else 3 if lod < 2 else 2
    grid = []
    colors = []
    for j in range(rows + 1):
        t = j / rows
        length = t * L
        corr = sin(16 * pi * t) * 0.012
        breadth = w * (0.024 + 0.97 * max(sin(pi * t), 0) ** 0.87 * (1.16 - 0.48 * t))
        if j == 0 or j == rows:
            breadth = w * 0.015
        for i in range(width):
            x = i * 2 / (width - 1) - 1
            tooth = (
                (0.093 if j % 2 else -0.065) * abs(x) ** 5
                if not lod and 0 < j < rows
                else 0
            )
            across = breadth * x * (1 + tooth + 0.034 * sin(t * 7 + seed) * x)
            bow = (arc * sin(pi * t) - drop * t**3) * L
            height = (
                bow
                + across * twist * t
                - breadth * abs(x) ** 1.1 * 0.22
                + corr * breadth * x * x
            )
            q = (
                p
                + f * (length + tooth * L * 0.123)
                + s * (across + bend * t**2 * L)
                + normal * height
            )
            if q[1] < 0.012:
                q[1] = 0.001 + 0.011 * exp((q[1] - 0.012) / 0.011)
            grid.append(q)
            tint = c * (0.73 + 0.32 * t + 0.065 * sin(j * 2 + seed))
            if aged and t > 0.83 and not fallen:
                tint = tint * (1 - t**13 * 0.72) + color((170, 106, 37)) * (
                    t**13 * 0.72
                )
            colors.append(tint)
    for j in range(rows + 1):
        for i in range(width):
            k = j * width + i
            du = grid[k + (i < width - 1)] - grid[k - (i > 0)]
            dv = grid[k + width * (j < rows)] - grid[k - width * (j > 0)]
            n = unit(cross(du, dv))
            m.add(
                grid[k],
                n,
                colors[k],
                0.008 + 0.984 * i / (width - 1),
                0.516 + 0.46 * j / rows,
            )
            if i and j:
                b = k0 + k
                m.quad(b - width - 1, b - width, b, b - 1)
    if layer == "ShowLeaf" and not lod:
        rib = [
            grid[j * width + width // 2] + normal * L * 0.002 for j in range(0, rows, 2)
        ]
        tube(
            layer,
            rib,
            [L * (0.008 - 0.0067 * t / len(rib)) for t in range(len(rib))],
            4,
            [color((187, 190, 94))] * len(rib),
            cap=False,
        )


def compound(p, az, lift, L, seed, age, hero=False):
    v = R.Random(seed).uniform
    side = ray(az + pi / 2)
    d = ray(az)
    f = unit(d + Y * lift)
    vein = color((145, 148, 58))
    r = 0.00118 * L / 0.136

    def stem(t):
        return p + L * (f * t + Y * 0.092 * sin(pi * t) + side * 0.049 * t * t)

    pairs = 1 if age > 0.93 or L < 0.079 else 3 if L > 0.145 and not hero else 2
    layer = "ShowLeaf" if hero else "Leaves"
    ts = [0, 0.28, 0.52, 0.76, 1] if not lod else [0, 0.5, 1]
    tube(
        "ShowStalk" if hero else "Petiole",
        [stem(t) for t in ts],
        [r * (1.2 - 0.7 * t) for t in ts],
        4 if not lod else 3,
        [vein * (0.72 + 0.34 * t) for t in ts],
        cap=False,
    )
    shade = np.array(
        R.Random(seed).choice(
            [(55, 121, 44), (62, 123, 48), (75, 130, 51), (65, 111, 38), (51, 108, 45)]
        )
    )
    if age > 0.80:
        shade = (
            shade * (1 - (age - 0.80) * 3.95)
            + np.array([167, 176, 56]) * (age - 0.80) * 3.95
        )
    if age < 0.28:
        shade = shade * 0.81
    if age > 0.88 and seed % 4 == 2:
        shade = shade * 0.41 + np.array([169, 78, 36]) * 0.59
    for j in range(pairs + 1):
        tip = j == pairs
        for sign in ([0] if tip else [-1, 1]):
            t = (
                1
                if tip
                else (0.22 + 0.77 * j / pairs if hero else 0.29 + 0.64 * j / pairs)
                + v(-0.033, 0.033)
            )
            size = (
                L
                * (0.79 if tip else (0.56 if hero else 0.61) + 0.094 * j / pairs)
                * v(0.88, 1.08)
            )
            a = az + sign * (1.31 - 0.45 * j / pairs) + v(-0.105, 0.105)
            el = (atan(lift) * 0.62 if tip else lift * 0.29) + v(-0.16, 0.23)
            roll = v(-0.39, 0.39) + sign * 0.14
            if lod == 2 and pairs > 1 and j == 0:
                continue
            leaf(
                layer,
                stem(t),
                a,
                el,
                roll,
                size,
                size * v(0.225, 0.295),
                color(shade) * v(0.86, 1.09),
                seed * 67 + j * 3 + sign,
            )
        if not lod and not tip:
            a = stem(t)
            point(
                "ShowStalk" if hero else "Petiole",
                a,
                a - Y * 0.0036 - f * 0.002,
                r * 0.63,
                color((155, 107, 48)),
                color((105, 44, 17)),
            )


def prickle(layer, p, u, d, r, L, red):
    b = p + d * r * 0.74
    tip = b + L * (d * 0.89 - u * 0.72)
    if lod:
        point(layer, b, tip, L * 0.24, red, color((108, 48, 25)))
        return
    ps = [b, b + L * (d * 0.46 - u * 0.025), b + L * (d * 0.77 - u * 0.29), tip]
    tube(
        layer,
        ps,
        [L * 0.32, L * 0.19, L * 0.106, L * 0.011],
        6,
        [red, red * 1.28, color((174, 88, 41)), color((242, 190, 112))],
        0.58,
        cap=False,
    )


def cane(layer, fn, r, seed, N, fresh=False):
    v = R.Random(seed).uniform
    brown = color((126, 72, 43)) if not fresh else color((162, 79, 43))
    olive = color((134, 142, 53))

    def radius(t):
        return r * (1.07 - 0.72 * t**1.42)

    steps = [N * 3, N * 2, N][lod]
    for j in range(steps):
        t = j / steps
        t1 = (j + 1) / steps
        if layer == "Hero" and 0.46 < t1 and t < 0.72:
            part = "Detail"
        else:
            part = "Trunk"
        if j == 0 or prev != part:
            ps = [fn(t)]
            rs = [radius(t)]
            cs = [brown * (1 - t) + olive * t]
        ps.append(fn(t1))
        rs.append(radius(t1) * (1 + 0.043 * sin(17 * t1)))
        cs.append((brown * (1 - t1) + olive * t1) * (0.85 + 0.25 * cos(13 * t1 + seed)))
        prev = part
        future = (
            "Detail"
            if layer == "Hero" and 0.46 < t1 + 1 / steps and t1 < 0.72
            else "Trunk"
        )
        if j == steps - 1 or part != future:
            tube(part, ps, rs, [9, 5, 3][lod], cs, cap=part == "Detail")
    if lod == 2:
        return
    for j in range(N * (3 if layer != "Branch" else 2)):
        t = 0.028 + 0.929 * (j + v(0.12, 0.93)) / (N * (3 if layer != "Branch" else 2))
        angle = j * 2.398 + seed + v(-0.51, 0.51)
        u = unit(fn(t + 0.002) - fn(t))
        a, b = axis(u)
        d = a * cos(angle) + b * sin(angle)
        L = v(1.53, 2.62) * r * (1.22 - 0.56 * t)
        if lod and j % 2:
            continue
        prickle(
            "Detail" if layer == "Hero" and 0.46 < t < 0.72 else "Thorns",
            fn(t),
            u,
            d,
            radius(t),
            L,
            color((147, 59, 34)) if t < 0.72 else color((154, 119, 51)),
        )


def perianth(layer, p, w, r, seed, bloom):
    a, b = axis(w)
    v = R.Random(seed).uniform
    m = meshes[layer]
    for j in range(10 if bloom else 5):
        sep = j < 5
        theta = j * 2 * pi / 5 + seed + (0.56 if not sep else 0)
        d = a * cos(theta) + b * sin(theta)
        s = cross(w, d)
        col = color((99, 131, 42) if sep else (255, 250, 226))
        full = layer == "Detail" and not lod
        rows = 11 if full else 5
        cols = 13 if full and not sep else 3
        span = v(0.82, 1.04) * (0.66 if sep else 1)
        tilt = v(0.13, 0.38)
        start = len(m.verts)
        for k in range(rows + 1):
            t = k / rows
            for h in range(cols):
                x = h * 2 / (cols - 1) - 1
                width = (
                    0.185 * (1 - t**1.55) + 0.011
                    if sep
                    else 0.425
                    * sin(pi * (0.018 + 0.939 * t)) ** 0.66
                    * (0.38 + 1.08 * t)
                )
                off = width * x
                y = (
                    -0.085 - 0.36 * t
                    if sep
                    else 0.04
                    + tilt * t
                    + 0.14 * x * x * t
                    + 0.08 * t * t
                    + 0.017 * sin(9 * x + j)
                    + 0.019 * cos(15 * x + j) * t * t
                )
                q = p + r * (
                    d
                    * (
                        0.032
                        + t * span
                        - 0.043 * x * x * t**2
                        + 0.015 * sin(13 * x + j) * t**4
                    )
                    + s * off
                    + w * y
                )
                normal = unit(
                    w + d * (0.41 if sep else -tilt - 0.12 * t) - s * 0.41 * x
                )
                c = (
                    col * (0.55 + 0.51 * t)
                    if sep
                    else col
                    * (0.72 + 0.27 * t + 0.051 * cos(h * 3.14 + j))
                    * np.array([1, 1, 0.86 + 0.14 * t])
                )
                m.add(q, normal, c)
                if k and h:
                    z = len(m.verts) - 1
                    m.quad(z - cols - 1, z - 1, z, z - cols)


def blossom(layer, p, w, seed, bud=False):
    v = R.Random(seed).uniform
    r = v(0.014, 0.019)
    a, b = axis(w)
    if bud:
        orb(layer, p, w, 0.0047, 0.0069, color((158, 169, 79)), 7, 4)
        if not lod:
            orb(layer, p + w * 0.0037, w, 0.0037, 0.0044, color((248, 233, 174)), 7, 4)
        return
    if lod:
        orb(layer, p, w, r, r * 0.25, color((252, 243, 213)), 6, 2)
        return
    perianth(layer, p, w, r, seed, True)
    honey = color((239, 169, 32))
    white = color((255, 235, 168))
    orb(layer, p + w * 0.0017, w, 0.0041, 0.0032, color((172, 179, 53)), 8, 4)
    full = layer == "Detail"
    for j in range(61 if full else 20):
        phi = j * 2.4
        d = a * cos(phi) + b * sin(phi)
        T = 0.0021 + 0.0021 * v(0, 1)
        h = p + d * T + w * 0.0023
        tip = h + d * v(0.0015, 0.0031) + w * v(0.0021, 0.0046)
        tube(layer, [h, tip], [0.00016, 0.000094], 3, [white, white], cap=False)
        orb(
            layer,
            tip,
            unit(tip - h),
            0.00038,
            0.00056,
            honey * v(0.83, 1.08),
            6 if full else 3,
            3 if full else 2,
        )
    if full:
        for j in range(39):
            phi = j * 2.4
            d = a * cos(phi) + b * sin(phi)
            tip = p + d * 0.0036 * sqrt(j / 39) + w * (0.0061 - 0.00143 * j / 39)
            point(
                layer,
                p + d * 0.0015 + w * 0.0033,
                tip,
                0.00024,
                color((110, 130, 24)),
                white,
            )
            orb(layer, tip, w, 0.00022, 0.00034, white, 4, 2)


def berry(layer, p, w, seed, ripe):
    v = R.Random(seed).uniform
    r = v(0.0092, 0.0114) * (1 if ripe > 0.5 else 0.83)
    a, b = axis(w)
    c = color(
        (177, 19, 32)
        if ripe > 0.91
        else (
            (224, 34, 28)
            if ripe > 0.72
            else (
                (237, 90, 33)
                if ripe > 0.43
                else (208, 163, 52) if ripe > 0.23 else (155, 175, 66)
            )
        )
    )
    if lod:
        orb(layer, p + w * r, w, r, r * 1.16, c, 6, 4, 0.14)
        return
    perianth(layer, p, w, 0.014, seed, False)
    orb(layer, p + w * r, w, r * 0.838, r * 1.056, c * 0.61, 9, 6)
    full = layer == "Detail"
    for band, N in enumerate([9, 12, 13, 12, 11, 8, 5, 1]):
        t = band / 7
        for j in range(N):
            theta = (
                (j + 0.46 * (band % 2)) * 2 * pi / N
                + 0.074 * v(-1, 1)
                + seed
                + band * 0.114
            )
            radial = a * cos(theta) + b * sin(theta)
            normal = unit(radial * cos(-0.65 + t * 2.221) + w * sin(-0.65 + t * 2.221))
            center = (
                p
                + w * r * (1 + 1.07 * sin(-0.65 + t * 2.221))
                + radial * r * 0.84 * cos(-0.65 + t * 2.221)
            )
            radius = r * v(0.213, 0.257)
            orb(
                layer,
                center,
                normal,
                radius,
                radius * 1.03,
                c * v(0.62, 1.19) * np.array([1, 1.26 - 0.51 * t, 1.1 - 0.21 * t]),
                11 if full else 6,
                6 if full else 3,
                0.02,
            )
            if full:
                q = center + normal * radius
                point(
                    layer,
                    q - normal * 0.00024,
                    q + normal * 0.00062 + w * 0.0003,
                    0.0001,
                    color((138, 82, 31)),
                    color((245, 198, 94)),
                )


def truss(origin, az, seed, hero):
    v = R.Random(seed).uniform
    d = ray(az)
    s = ray(az + pi / 2)
    stem = color((128, 140, 49))
    layer = "Specimen" if hero else "Cluster"
    offset = (d * 0.052 + Y * 0.069) if model_id == 1 else d * 0.066 - Y * 0.023
    fork = origin + offset * 0.63
    tube(
        layer,
        [origin, origin + offset * 0.27 + Y * 0.008, fork],
        [0.002, 0.00165, 0.00123],
        4,
        [stem * 0.6, stem, stem],
        cap=False,
    )
    for j in range(4 if hero else 3):
        angle = az + j * 2.399
        q = ray(angle)
        if model_id == 1:
            w = unit(q * 0.48 + Y * (0.75 if j else 0.57) + ray(pi / 2) * 0.36)
        else:
            w = unit(q * 0.24 - Y * 0.98 + ray(pi / 2) * 0.25)
        end = (
            fork
            + q * (0.039 if j else 0.061)
            + Y * ((0.033 if model_id == 1 else -0.019) + v(-0.015, 0.015))
        )
        if j == 3:
            end += Y * 0.037
        path = [
            curve(fork, fork + q * 0.023 + Y * 0.021, end - w * 0.026, end, t)
            for t in np.linspace(0, 1, 8 if not lod else 4)
        ]
        tube(
            layer,
            path,
            [
                0.00138 - 0.00064 * t + 0.00049 * t**6
                for t in np.linspace(0, 1, len(path))
            ],
            5 if not lod else 3,
            [stem] * len(path),
            cap=False,
        )
        pick = "Detail" if hero and not j else layer
        if model_id == 1:
            blossom(pick, end, w, seed + 47 * j, j == 3 or (not hero and j == 2))
        else:
            berry(
                pick,
                end,
                w,
                seed + 47 * j,
                [0.87, 0.62, 0.96, 0.18][j] if hero else [0.94, 0.77, 0.23][j],
            )


def shoot(P, az, length, height, bow, n, seed, side=False, hero=False, bear=False):
    rng = R.Random(seed)
    v = rng.uniform
    d = ray(az)
    s = ray(az + pi / 2)
    E = P + d * length + Y * height
    A = (
        P
        + d * length * (0.23 if side else 0.076)
        + Y * (height * 0.46 + bow)
        + s * length * v(-0.15, 0.15)
    )
    B = P + d * length * 0.53 + Y * (height * 0.97 + bow) + s * length * v(-0.32, 0.32)

    def line(t):
        return curve(P, A, B, E, t) + s * 0.012 * sin(11 * t + seed) * sin(pi * t)

    cane(
        "Hero" if hero and not model_id else "Branch" if side else "Main",
        line,
        0.0025 if side else 0.0044 if model_id == 0 else 0.0057,
        seed,
        n,
        side,
    )
    for j in range(n):
        t = 0.165 + 0.824 * (j + v(-0.11, 0.1)) / (n - 1)
        branch_az = az + j * 2.399 + seed * 0.916 + v(-0.37, 0.37)
        lift = v(0.06, 0.68) + (0.28 if t > 0.81 else 0.0)
        L = v(0.107, 0.161) * (1 - 0.29 * t**6) * (0.82 if side else 1)
        if model_id == 0:
            L *= 0.90
        if hero and not model_id and j == n // 2:
            branch_az = -0.41
            lift = 0.51
            L = 0.151
        compound(
            line(t),
            branch_az,
            lift,
            L,
            seed * 123 + j,
            t,
            hero and not model_id and j == n // 2,
        )
    if bear:
        truss(E, az, seed, hero)
    elif lod == 0:
        point(
            "Petiole",
            E,
            E + unit(E - B + Y * 0.093) * 0.031,
            0.003,
            color((99, 129, 43)),
            color((175, 90, 34)),
        )
    return line


def model(i):
    global meshes, model_id
    model_id = i
    meshes = {
        x: Mesh()
        for x in [
            "Trunk",
            "Roots",
            "Thorns",
            "Petiole",
            "Leaves",
            "ShowStalk",
            "ShowLeaf",
            "Specimen",
            "Cluster",
            "Detail",
            "Litter",
        ]
    }
    # azimuth, reach, terminal elevation, arch and number of leaf nodes
    sets = [
        [
            (1.07, 0.43, 0.13, 0.125, 8),
            (2.66, 0.55, 0.065, 0.16, 9),
            (3.47, 0.41, 0.11, 0.117, 7),
            (0.05, 0.58, 0.076, 0.089, 9),
            (4.89, 0.34, 0.184, 0.117, 6),
            (1.97, 0.21, 0.22, 0.108, 6),
        ],
        [
            (1.16, 0.347, 0.48, 0.063, 8),
            (2.89, 0.435, 0.37, 0.193, 9),
            (0.11, 0.517, 0.295, 0.132, 8),
            (4.93, 0.213, 0.695, 0.047, 10),
            (3.96, 0.31, 0.495, 0.15, 8),
            (2.04, 0.432, 0.197, 0.157, 7),
            (5.76, 0.29, 0.568, 0.041, 9),
            (0.65, 0.24, 0.234, 0.064, 6),
        ],
        [
            (1.23, 0.392, 0.403, 0.33, 9),
            (0.12, 0.72, 0.245, 0.46, 11),
            (2.93, 0.56, 0.245, 0.256, 10),
            (4.48, 0.394, 0.571, 0.312, 10),
            (5.79, 0.371, 0.76, 0.188, 11),
            (2.14, 0.451, 0.171, 0.218, 7),
            (3.67, 0.33, 0.344, 0.148, 7),
            (0.68, 0.457, 0.151, 0.098, 7),
        ],
    ]
    for j, (a, L, h, b, n) in enumerate(sets[i]):
        seed = 116 + 31 * j + 71 * i
        origin = ray(a) * (0.035 + 0.011 * (j % 4))
        line = shoot(
            origin,
            a,
            L,
            h,
            b,
            n,
            seed,
            hero=j == 0,
            bear=i > 0 and j in (0, 1, 2, 3, 6),
        )
        if i and j < 6:
            t = 0.55 + 0.088 * (j % 4)
            shoot(
                line(t),
                a + (-1) ** j * 1.14,
                0.166 + 0.062 * (j % 3),
                0.112 if i == 1 else 0.077,
                0.083,
                4,
                seed + 11,
                True,
                bear=(j in (1, 3, 4) if i == 1 else j in (1, 4)),
            )
        if j < 5:
            shoot(
                line(0.21),
                a + 1.28,
                0.208 if i == 0 else 0.255,
                0.045 + 0.029 * (j % 3),
                0.083,
                5,
                seed + 19,
                True,
            )
        if i == 2 and j in (0, 1, 3, 4):
            shoot(
                line(0.77),
                a - 0.96,
                0.184,
                0.049,
                0.063,
                5,
                seed + 64,
                True,
                bear=j in (1, 4),
            )
        if i == 0 and j in (1, 3):
            shoot(line(0.63), a + 0.66, 0.163, 0.084, 0.038, 4, seed + 11, True)
        if lod < 2:
            v = R.Random(seed).uniform
            for l in range(4):
                side = ray(a + v(-1.33, 1.34))
                wood = color((108, 66, 35))
                tube(
                    "Roots",
                    [
                        line(0.045),
                        origin + side * 0.016 + Y * 0.008,
                        origin + side * 0.042 + Y * 0.004,
                        origin + side * v(0.062, 0.12) - Y * 0.004,
                    ],
                    [0.0047, 0.004, 0.0022, 0.001],
                    4,
                    [wood * 0.71, wood, wood, wood * 0.73],
                    cap=False,
                )
    if not lod:
        v = R.Random(i + 92).uniform
        for j in range(24):
            a = v(0, 2 * pi)
            leaf(
                "Litter",
                ray(a) * v(0.071, 0.375) + Y * 0.005,
                a + v(-2, 2),
                0,
                v(-0.12, 0.12),
                v(0.036, 0.067),
                0.013,
                color((145, 89, 32)) * v(0.42, 1.16),
                69 + j,
                True,
            )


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
        if layer in (
            "Trunk",
            "Roots",
            "Leaves",
            "ShowLeaf",
            "ShowStalk",
            "Petiole",
            "Litter",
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
        materials.append(mat)
    gltf = dict(
        asset={"version": "2.0", "generator": "Bach Nong Chi - Bui gai V1"},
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
