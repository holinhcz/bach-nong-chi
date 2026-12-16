from math import *
import random as R, json, struct, io, sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = Path(__file__).resolve().parent / "build"
OUT.mkdir(exist_ok=True)
names = ["ke-rung-non", "ke-rung-hoa", "ke-rung-qua"]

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
    vein = np.abs(x * 5 % 1 - 0.5)
    leaf = (
        212
        + 9 * noise(87, 0.7)
        + 4 * noise(1, 0.4)
        + 8 * noise(26, 5)
        + 6 * np.cos(25 * y + x * 6.1)
    )
    leaf += (
        17 * np.exp(-(((vein - 0.26) / 0.037) ** 2))
        + 28 * np.exp(-(((x - 0.5) / 0.032) ** 2))
        + 33 * np.exp(-(((np.minimum(x, 1 - x)) / 0.03) ** 2))
    )
    leaf -= np.clip(13 * (noise(3, 2) - 1), 0, 37)
    leaf -= np.clip(57 * (noise(1.75, 1.2) - 2.26), 0, 97)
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


def fan(layer, p, az, el, span, angle, green, seed, dry=0, young=False, roll=0):
    rng = R.Random(seed)
    u = rng.uniform
    m = meshes[layer]
    d = ray(az)
    f = d * cos(el) + Y * sin(el)
    side = ray(az + pi / 2) * cos(roll) + (Y * cos(el) - d * sin(el)) * sin(roll)
    up = unit(cross(side, f))
    count = (
        3
        if angle < 0.6
        else rng.choice([7, 8, 9]) if young else rng.choice([12, 13, 15, 16])
    )
    weights = [u(0.7, 1.16) for j in range(count)]
    weights[count // 2] *= 1.32
    if young:
        weights[count // 2] *= 1.45
    total = sum(weights)
    start = -angle * 0.5
    curl = u(0.09, 0.295) + dry * 0.27
    torque = u(-0.25, 0.25)
    # Each segment fans out into individually folded ribs, with irregular clefts at the tips.
    for j, w in enumerate(weights):
        v = R.Random(seed * 331 + 17 * j).uniform
        step = angle * w / total
        mid = start + step * 0.5
        end = start + step
        length = span * (1 - 0.19 * abs(mid / (angle * 0.5)) ** 1.65) * v(0.894, 1.054)
        gap = (v(0.045, 0.175) + 0.23 * dry) if angle > 0.6 else 0.006
        full = max(2, round(step * 8.3))
        pleats = [full, max(2, round(full * 0.53)), 1][lod]
        strips = 2 * pleats
        rows = (
            [0.006, 0.085, 0.24, 0.46, 0.68, 0.83, 0.93, 1],
            [0.006, 0.28, 0.61, 0.84, 1],
            [0.006, 0.52, 1],
        )[lod]
        tilt = v(-0.085, 0.105)
        bend = v(-0.18, 0.165)
        tint = v(0.87, 1.13)
        aged = dry or v(0, 1) < 0.16
        skew = v(-0.048, 0.048)
        tear = v(0, 1) < (0.48 if dry else 0.17)
        cut = 1 + 2 * int(v(0, pleats))
        depth = v(0.13, 0.39)
        tips = [
            1
            + skew * (i / strips - 0.5)
            + v(-0.008, 0.008)
            - (v(0.007, 0.044) if i % 2 else 0)
            for i in range(strips + 1)
        ]
        if tear:
            tips[cut] = 1 - depth
        if dry:
            dv = R.Random(seed + 61 * j).uniform
            length *= dv(0.68, 1.18)
            tilt *= 2.8
            bend *= 1.78
            tips[cut] = dv(0.54, 0.82)
        xy = []
        co = []
        for row, t in enumerate(rows):
            for i in range(strips + 1):
                z = i / strips
                theta = (
                    mid
                    + (z - 0.5) * step * (1 - gap * t**0.71)
                    + torque * t * 0.34
                    + tilt * t * 0.42
                )
                k = t * (1 + (tips[i] - 1) * t**5)
                spoke = f * cos(theta) + side * sin(theta)
                ridge = 1 if i % 2 else -1
                amp = step / pleats * (0.199 if not lod else 0.14) * ridge
                arch = (0.105 + 0.046 * sin(mid * 3) + tilt * 0.64) * sin(k * pi * 0.87)
                fold = (
                    0.115 * (1 - cos(theta)) * k
                    + 0.061 * k * sin(3 * theta + seed)
                    + 0.155 * (z - 0.5) * sin(seed + mid * 3) * k * k
                )
                pt = p + length * (
                    spoke * (k - 0.035 * k**3 - 0.04 * (z - 0.5) ** 2 * k**4)
                    + up * (fold + amp * k**0.78 + arch)
                    + side * bend * k * k * 0.45
                    - Y * (curl + bend * 0.5) * k**3
                )
                if pt[1] < 0.045:
                    pt[1] = 0.009 + 0.036 * exp((pt[1] - 0.045) / 0.036)
                xy.append(pt)
                col = (
                    green
                    * tint
                    * (0.7 + 0.29 * k + 0.095 * ridge + 0.02 * sin(i * 3.5))
                )
                if aged or (tear and abs(i - cut) < 2):
                    wear = (0.34 + 0.56 * sin(2.65 * i + j) ** 2) * t**18
                    col = col * (1 - wear) + color((167, 112, 49)) * wear
                if not dry:
                    col = col + color((86, 88, 20)) * (1 - k) ** 6
                co.append((col, i * 0.5 + 2 * j + 0.041 * seed % 1, 0.516 + 0.46 * t))
        a = len(m.verts)
        width = strips + 1
        for r in range(len(rows)):
            for i in range(width):
                at = r * width + i
                tangent = xy[at + (i < strips)] - xy[at - (i > 0)]
                outward = (
                    xy[at + width * (r < len(rows) - 1)] - xy[at - width * (r > 0)]
                )
                normal = unit(cross(tangent, outward) + 1.0e-14 * up)
                radial = unit(f * cos(mid) + side * sin(mid))
                normal = unit(normal + cross(up, radial) * (0.12 if i % 2 else -0.12))
                m.add(xy[at], normal, *co[at])
                if i and r:
                    b = a + at
                    m.quad(b - width - 1, b - width, b, b - 1)
        start = end


def petiole(p, az, el, L, shade, scale, layer, old, seed):
    d = ray(az)
    crosswise = ray(az + pi / 2)
    rng = R.Random(seed).uniform
    start = p
    end = p + L * (d * cos(el) + Y * sin(el))
    A = start + L * (Y * (0.46 + 0.12 * sin(el)) + d * (0.11 + 0.22 * cos(el)))
    B = end + L * (
        -d * 0.29 + Y * (0.18 - 0.44 * sin(el)) + crosswise * rng(-0.068, 0.068)
    )
    r = scale * 0.0115
    ts = np.linspace(0, 1, [15, 8, 4][lod])
    c0 = color((99, 65, 31)) if old else color((108, 114, 41))
    path = [curve(p, A, B, end, t) for t in ts]
    tube(
        layer,
        path,
        [r * (1.58 - 0.98 * t + 0.54 * exp(-t * 13) + 0.39 * t**21) for t in ts],
        [9, 6, 4][lod],
        [c0 * (1 - t) + shade * t for t in ts],
        0.75,
        uv=True,
    )
    if not lod:
        for j in range(19):
            for side in (-1, 1):
                t = 0.048 + 0.034 * j + rng(-0.012, 0.012)
                q = curve(p, A, B, end, t)
                base = q + crosswise * r * side * (1.01 - 0.54 * t)
                vec = unit(curve(p, A, B, end, t + 0.01) - q)
                point(
                    layer,
                    base,
                    base + r * rng(0.81, 1.63) * (side * crosswise - vec * 0.66),
                    r * 0.36,
                    color((143, 113, 46)),
                    color((72, 42, 19)),
                )
    return end


def stem(P, h, lean, dia, seed):
    v = R.Random(seed).uniform
    wood = color((126, 92, 61))
    ash = color((188, 157, 103))

    def center(t):
        return (
            P
            + Y * h * t
            + lean * (1.39 * t - 0.39 * t * t)
            + ray(seed) * sin(t * pi) * 0.032 * h
        )

    def radius(t):
        return dia * (
            1 + 0.65 * exp(-max(0, t) * 14) + 0.44 * t**8 + 0.031 * sin(t * 13)
        )

    rings = max(4, round(h / 0.054))
    ps = []
    rs = []
    cs = []
    for j in range(rings):
        for dt, f, c in (
            [(0, 1, 0.76), (0.17, 1.077, 1.54), (0.31, 1, 0.82), (0.78, 0.98, 0.82)]
            if lod == 0
            else [(0, 1, 0.76), (0.31, 1.03, 1)] if lod == 1 else [(0, 1, 0.85)]
        ):
            t = (j + dt) / rings
            if lod == 2 and j % 3:
                continue
            ps.append(center(t))
            rs.append(radius(t) * f)
            col = (ash * 0.35 + wood * 0.65) * c * (0.83 + 0.13 * sin(4 * j))
            cs.append(col * 0.65 + color((84, 90, 34)) * 0.35 if t < 0.15 else col)
    ps.append(center(1.0))
    rs.append(dia)
    cs.append(wood)
    tube("Trunk", ps, rs, [17, 10, 6][lod], cs)
    # Old petiole bases, their dry fibres, and fresh overlapping sheaths.
    for j in range([26, 12, 4][lod] if h > 0.52 else [13, 6, 3][lod]):
        a = j * 2.39996 + seed
        direction = ray(a)
        s = ray(a + 1.571)
        t = max(
            0.038,
            1
            - (j + 1)
            / ([27, 13, 5][lod] if h > 0.52 else [14, 7, 4][lod])
            * min(0.92, 0.83 / h),
        )
        b = center(t)
        r = radius(t)
        l = v(1.45, 3.15) * dia
        col = R.Random(j + seed).choice(
            [color((116, 69, 31)), color((147, 103, 58)), color((84, 60, 36))]
        )
        if j <= 3:
            col = color((116, 117, 43))
        curve1 = [
            b + direction * r * 0.55,
            b + direction * r * 1.02 + Y * l * 0.56,
            b + direction * r * 1.44 + Y * l + s * 0.23 * r,
        ]
        tube(
            "Trunk",
            curve1,
            [0.73 * r, 0.61 * r, 0.26 * r],
            [8, 5, 3][lod],
            [col * 0.6, col, col * 1.32],
            0.45,
        )
        if not lod:
            for k in range(5):
                # Crossed strands follow the sheath before breaking away from the trunk.
                q = curve1[1] + s * v(-0.48, 0.48) * r
                e = direction * v(0.24, 0.78) * r + s * v(-0.87, 0.87) * r
                cord = [
                    q,
                    q + e * 0.45 + Y * v(0.18, 0.62) * l,
                    q + e - Y * v(0.12, 1.13) * l,
                ]
                tube(
                    "Fibres",
                    cord,
                    [0.00163, 0.001, 0.00023],
                    3,
                    [col * 0.83, col * 1.35, ash * 0.74],
                    cap=False,
                )
    if lod < 2:
        for j in range([18, 6][lod]):
            a = j * 2.4
            d = ray(a)
            r = dia * v(0.085, 0.22)
            l = dia * v(2.21, 4.9)
            offset = ray(a + 1.57) * v(-0.023, 0.023)
            path = [
                P + Y * dia * v(0.93, 1.76),
                P + d * dia * 1.14 + Y * dia * 0.62,
                P + d * l * 0.68 + Y * 0.008 + offset,
                P + d * l * 0.9 + Y * 0.003 + offset * 0.46,
                P + d * l - Y * 0.009,
            ]
            tube(
                "Roots",
                path,
                [r, r * 0.87, r * 0.65, r * 0.43, r * 0.23],
                4,
                [wood * 0.61, wood, wood * 0.68, ash * 0.5, wood * 0.45],
            )
    return center(1)


def flower(layer, p, w, r, phase):
    a, b = axis(w)
    cream = color((255, 239, 189))
    if phase < 0 or lod:
        orb(
            layer,
            p,
            w,
            r * 0.67,
            r * 1.04,
            color((212, 211, 143)) if phase < 0 else cream,
            (9 if layer == "Detail" else 5) if not lod else 3,
            (6 if layer == "Detail" else 3) if not lod else 2,
        )
        return
    honey = color((239, 175, 51))
    old = phase > 1
    if old:
        cream = color((193, 145, 72))
    orb(
        layer,
        p,
        w,
        r * 0.55,
        r * 0.62,
        honey,
        8 if layer == "Detail" else 5,
        4 if layer == "Detail" else 2,
    )
    if layer == "Detail":
        orb(layer, p + w * r * 0.76, w, r * 0.22, r * 0.31, color((228, 199, 95)), 8, 4)
    m = meshes[layer]
    # Three short outer tepals, three cupped inner petals, filaments and anthers.
    for j in range(6):
        theta = j * pi / 3
        u = a * cos(theta) + b * sin(theta)
        s = cross(w, u)
        L = r * (1.19 if j % 2 else 0.76)
        opening = 0.66 + 0.34 * phase
        k = len(m.verts)
        if layer == "Detail":
            for ring, (x, y, width) in enumerate(
                [
                    (0.04, -0.21, 0.1),
                    (0.48, 0.11, 0.44),
                    (0.84, 0.31, 0.39),
                    (1.04, 0.53, 0.27),
                    (1.11, 0.63, 0.06),
                ]
            ):
                for offset in [-1, 0, 1]:
                    q = p + L * (
                        x * opening * u
                        + (y + (1 - opening) * x + 0.12 * abs(offset)) * w
                        + width * offset * s
                    )
                    m.add(
                        q,
                        unit(w - u * (0.91 - 0.6 * x) - s * offset * 0.4),
                        cream * (0.63 + 0.36 * x),
                    )
                    if ring and offset != -1:
                        idx = len(m.verts) - 1
                        m.quad(idx - 4, idx - 1, idx, idx - 3)
        else:
            for x, y, z in [
                (0, -0.33, 0),
                (0.46, 0.15, -0.46),
                (0.46, 0.15, 0.46),
                (0.96, 0.6, -0.29),
                (0.96, 0.6, 0.29),
                (1.08, 0.71, 0),
            ]:
                q = p + L * (x * opening * u + (y + (1 - opening) * x) * w + z * s)
                m.add(
                    q,
                    unit(w - u * (0.95 - 0.65 * x) - s * z * 0.71),
                    cream * (0.65 + 0.39 * x),
                )
            for i in [0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4]:
                m.idx.append(k + i)
        if not old:
            tip = p + (w * (1.12 + 0.11 * cos(j * 3)) + u * 0.55) * r
            point(layer, p + u * r * 0.19, tip, r * 0.096, cream, honey)
            orb(
                layer,
                tip,
                w,
                r * 0.137,
                r * 0.184,
                honey,
                6 if layer == "Detail" else 3,
                4 if layer == "Detail" else 2,
            )


def inflorescence(origin, az, length, fruit, seed, hero):
    layer = "Specimen" if hero else "Cluster"
    v = R.Random(seed).uniform
    d = ray(az)
    s = ray(az + pi / 2)
    bark = color((140, 104, 34)) if fruit else color((124, 148, 59))
    ochre = color((187, 126, 47)) if fruit else color((194, 193, 112))
    A = origin + length * (d * 0.36 + Y * (0.46 if fruit else 0.8))
    B = origin + length * (d * 0.95 + Y * (0.09 if fruit else 1.03) - s * 0.16)
    end = origin + length * (d + Y * (-0.62 if fruit else 0.89) + s * 0.21)

    def rach(t):
        return curve(origin, A, B, end, t)

    ts = np.linspace(0, 1, [26, 14, 8][lod])
    tube(
        layer,
        [rach(t) for t in ts],
        [0.0096 * (1 - 0.91 * t) for t in ts],
        [8, 5, 3][lod],
        [bark * (1 - t) + ochre * t for t in ts],
    )
    n = (12 if hero else 8) if fruit else (13 if hero else 9)
    for j in range(n):
        layer = ("Detail" if j == 5 and not lod else "Specimen") if hero else "Cluster"
        t = 0.37 + 0.61 * j / (n - 1) + v(-0.011, 0.011)
        p = rach(t)
        if lod < 2:
            point(
                "Specimen" if hero else layer,
                p,
                p + unit(rach(t + 0.012) - p) * 0.049 + s * 0.016 * (-1) ** j,
                0.007 * (1 - t) + 0.001,
                bark,
                color((167, 118, 41)),
            )
        a = j * 2.3999 + seed + v(-0.34, 0.34)
        out = ray(a)
        side = ray(a + pi / 2)
        L = v(0.164, 0.239) * (1.36 - 0.69 * t) * (1 if hero else 0.89)
        R1 = p + L * (out * 0.48 + Y * (-0.11 if fruit else 0.04))
        R2 = p + L * (out * 0.78 + Y * (-0.52 if fruit else 0.43))
        R3 = p + L * (
            out * 0.81
            + Y * (v(-1.11, -0.84) if fruit else v(0.29, 0.72))
            + s * v(-0.18, 0.19)
        )

        def arm(k):
            return curve(p, R1, R2, R3, k)

        def branch(fn, r, count):
            ts = np.linspace(0, 1, count)
            tube(
                layer,
                [fn(x) for x in ts],
                [r * (1 - 0.76 * x) for x in ts],
                [5, 3, 3][lod],
                [ochre * (0.79 + 0.31 * x) for x in ts],
                cap=False,
            )

        branch(arm, 0.0034, [15, 5, 4][lod])
        if not fruit and not lod:
            flower(layer, arm(1), unit(arm(1) - arm(0.97)), 0.0032, -1)
        if lod == 2:
            for k in (0.31, 0.61, 0.89):
                orb(
                    layer,
                    arm(k),
                    Y,
                    0.011,
                    0.023,
                    color((207, 84, 24)) if fruit else color((241, 224, 165)),
                    3,
                    2,
                )
            continue
        ripe = 0.82 - 0.53 * t + 0.34 * sin(a) + v(-0.14, 0.14)
        for l in range(5 if hero else 3):
            v2 = R.Random(seed * 121 + j * 71 + l).uniform
            t2 = ((0.145, 0.34, 0.56, 0.725, 0.883) if hero else (0.27, 0.58, 0.86))[
                l
            ] + v2(-0.04, 0.04)
            q = arm(t2)
            D = unit(side * (-1) ** l + out * v2(0.28, 1.14))
            g = v2(0.071, 0.112) * (1.26 - 0.46 * t)
            F = q + g * (D * 0.52 + Y * (-0.13 if fruit else 0.29))
            G = q + g * (D * 0.71 + Y * (-0.56 if fruit else 0.55))
            H = q + g * (D * 0.78 + Y * (-1.06 if fruit else v2(0.34, 0.96)))

            def sprig(k):
                return curve(q, F, G, H, k)

            branch(sprig, 0.00153, [6, 3][lod])
            N = round(g * (155 if fruit else 153))
            for i in range(N):
                k = (i + v2(0.26, 0.9)) / N
                u = unit(sprig(k + 0.01) - sprig(k))
                left, right = axis(u)
                phi = i * 2.4 + a
                base = sprig(k)
                size = v2(0.00536, 0.00652) if fruit else v2(0.00304, 0.00408)
                tone = ripe + v2(-0.081, 0.081) - 0.14 * k + 0.04 * l
                phase = v2(-0.12, 1.29) - 0.8 * k**4 - 0.2 * t
                if hero and j == 5:
                    tone = 0.51 + 0.094 * l - 0.25 * k + 0.15 * sin(i * 1.92 + l)
                    if k < 0.72:
                        phase = max(phase, 0.33 + 0.51 * sin(i + j) ** 2)
                if lod and i % 3:
                    continue
                # Try alternate pedicel angles and radial offsets before discarding a crowded fruit.
                for attempt in range(7):
                    angle = phi + attempt * 2.37
                    direction = unit(
                        left * cos(angle)
                        + right * sin(angle)
                        + u * 0.29
                        - Y * (0.31 if fruit else -0.09)
                    )
                    centre = base + size * direction * (
                        (1.66 + 0.084 * attempt) if fruit else 1.53
                    )
                    if not fruit or free(centre, size):
                        break
                else:
                    continue
                if fruit:
                    berries.append((centre, size))
                if lod == 0:
                    tube(
                        layer,
                        [base, centre],
                        [0.00084, 0.00052],
                        3,
                        [ochre, bark],
                        cap=False,
                    )
                else:
                    point(layer, base, centre, 0.0013, ochre, bark)
                if not fruit:
                    flower(layer, centre, direction, size, phase)
                    continue
                palette = [
                    (109, 134, 51),
                    (189, 157, 37),
                    (222, 117, 27),
                    (208, 70, 23),
                    (185, 47, 19),
                    (138, 36, 18),
                ]
                index = max(0, min(5, int(tone * 6.1)))
                c = color(palette[index]) * (0.94 + 0.11 * sin(j + i + l))
                orb(
                    layer,
                    centre,
                    direction,
                    size,
                    size * 1.012,
                    c,
                    (16 if layer == "Detail" else 8) if not lod else 4,
                    (10 if layer == "Detail" else 5) if not lod else 2,
                    0.04,
                )
                if not lod:
                    orb(
                        layer,
                        centre + direction * size,
                        direction,
                        size * 0.11,
                        size * 0.057,
                        color((82, 41, 24)),
                        4,
                        2,
                    )
                    for o in range(3):
                        e = left * cos(angle + o * 2.094) + right * sin(
                            angle + o * 2.094
                        )
                        point(
                            layer,
                            centre - direction * size * 1.09,
                            centre - direction * size * 0.82 + e * size * 0.71,
                            size * 0.28,
                            color((108, 61, 18)),
                            ochre,
                        )


def free(p, r):
    # Reserve a sphere around every fruit including the style scar.
    for q, s in berries:
        if (
            abs(p[1] - q[1]) < 0.015
            and abs(p[0] - q[0]) < 0.015
            and np.linalg.norm(p - q) < 1.08 * (s + r)
        ):
            return False
    return True


def palm(base, h, lean, dia, scale, n, seed, style, main=False):
    crown = stem(base, h, lean, dia, seed)
    # Golden-angle phyllotaxis, opening spear, and older outward arching fans.
    for i in range(n):
        rand = R.Random(seed + i * 113)
        v = rand.uniform
        az = seed * 0.37 + i * 2.39996 + v(-0.17, 0.17)
        t = i / (n - 1)
        el = 1.28 - 1.61 * t + v(-0.13, 0.13)
        if style == 0:
            el += 0.64 * t
            az += 0.52 * sin(az + 0.2)
        elif not main:
            el += (0.66 if h < 0.5 else 0.27) * t
        if main and style and abs(sin(az) - 1) < 0.23 and t > 0.58:
            el += 0.27
        L = (
            scale
            * v(0.77, 1.095)
            * (1 - 0.18 * t)
            * (1 - 0.22 * cos(az) if style == 0 else 1)
        )
        Rleaf = scale * v(0.385, 0.509)
        if style == 0:
            Rleaf *= 1.26
        else:
            Rleaf *= 1.18
        shade = color((153, 176, 57) if i <= 1 else (98, 137, 47))
        root = crown - Y * dia * (0.36 + t * 1.72) + ray(az) * dia * 0.26
        layer = "Petiole"
        hero = main and style == 0 and i == 2
        if hero:
            layer = "ShowStalk"
        p = petiole(root, az, el, L, shade, scale, layer, False, seed + i)
        c = rand.choice(
            [(55, 119, 50), (55, 122, 61), (75, 136, 48), (55, 111, 45), (87, 133, 39)]
        )
        if i == 0:
            c = (155, 185, 62)
        if i == 1:
            c = (115, 159, 48)
        if i == n - 1:
            c = (121, 128, 36)
        green = color(c) * (1.02 - 0.16 * t)
        angle = v(4.39, 5.46) if style != 0 else v(3.46, 4.63)
        if i == 0:
            angle *= 0.57
        slant = v(-0.39, 0.39)
        fan(
            "ShowLeaf" if hero else "Leaves",
            p,
            az,
            el + v(-0.19, 0.3),
            Rleaf,
            angle,
            green,
            seed * 93 + i,
            young=(style == 0),
            roll=slant,
        )
    # Spear emerging through the soft green inner sheath.
    tip = crown + Y * scale * 0.92 + ray(seed) * scale * 0.18
    tube(
        "Petiole",
        [crown - Y * 0.045, crown + Y * scale * 0.4, tip],
        [scale * 0.019, scale * 0.012, scale * 0.002],
        6,
        [color((123, 147, 44)), color((172, 190, 53)), color((189, 198, 60))],
        uv=True,
    )
    fan(
        "Leaves",
        tip - Y * scale * 0.18,
        seed,
        1.36,
        scale * 0.44,
        0.36,
        color((182, 197, 68)),
        seed,
        young=True,
    )
    if main and style > 0:
        for j, a in enumerate(([0.77, 3.45] if style == 1 else [1.65, -0.32])):
            inflorescence(
                crown - Y * 0.054,
                a,
                ((1.42 if style == 1 else 1.17) if j == 0 else 0.93) * scale,
                style == 2,
                seed + 7 * j,
                j == 0,
            )
    if h > 0.72:
        for j in range(2 if main else 1):
            a = seed * 0.78 + j * 2.05
            q = petiole(
                crown - Y * dia * 2.42,
                a,
                -0.66 - 0.31 * j,
                (0.55 - 0.14 * j) * scale,
                color((153, 108, 44)),
                scale * 0.76,
                "Petiole",
                True,
                seed + j,
            )
            fan(
                "Leaves",
                q,
                a,
                -1.28,
                0.43 * scale,
                1.11 + 0.42 * j + 0.25 * cos(seed),
                color((146, 99, 48)),
                seed * 9 + j,
                1,
                True,
                0.43 * sin(seed + j),
            )


def model(i):
    global meshes, berries
    berries = []
    meshes = {
        x: Mesh()
        for x in [
            "Trunk",
            "Roots",
            "Fibres",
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
    if i == 0:
        palm(O, 0.125, ray(0.7) * 0.041, 0.023, 0.644, 10, 17, i, True)
    if i == 1:
        palm(O, 1.34, ray(2.65) * 0.16, 0.029, 1.01, 15, 31, i, True)
    if i == 2:
        palm(
            np.array([0.089, 0.0, 0.051]),
            1.65,
            ray(0.19) * 0.47,
            0.031,
            1.015,
            14,
            38,
            i,
            True,
        )
        palm(
            np.array([-0.154, 0.0, 0.107]),
            1.12,
            ray(3.33) * 0.42,
            0.027,
            0.852,
            10,
            19,
            i,
        )
        palm(
            np.array([0.11, 0.0, -0.145]), 0.69, ray(5.2) * 0.34, 0.026, 0.71, 7, 61, i
        )
        palm(
            np.array([-0.09, 0.0, -0.121]),
            1.41,
            ray(4.32) * 0.39,
            0.028,
            0.81,
            9,
            26,
            i,
        )
        palm(
            np.array([-0.047, 0.0, 0.222]),
            0.275,
            ray(1.93) * 0.19,
            0.019,
            0.505,
            6,
            93,
            i,
        )
        palm(
            np.array([0.23, 0.0, 0.193]),
            0.146,
            ray(0.54) * 0.103,
            0.015,
            0.376,
            5,
            13,
            i,
        )
    if berries:
        print(
            "Fruit",
            len(berries),
            "diameter mm",
            np.round(np.percentile([r * 2000 for p, r in berries], [0, 50, 100]), 2),
        )
    if not lod:
        v = R.Random(178).uniform
        for j in range([15, 27, 39][i]):
            a = j * 2.4
            p = ray(a) * v(0.09, [0.34, 0.5, 0.69][i]) + Y * 0.007
            d = ray(a + v(-1.1, 1.1))
            length = v(0.041, 0.18)
            dark = color((98, 60, 29))
            straw = color((172, 120, 59))
            side = cross(d, Y) * v(-0.036, 0.041)
            tube(
                "Litter",
                [
                    p,
                    p + d * length * 0.38 + Y * v(-0.003, 0.004),
                    p + d * length * 0.71 + side * 0.5,
                    p + d * length + side + Y * v(-0.005, 0.009),
                ],
                [0.0017, 0.006, 0.007, 0.0008],
                3,
                [dark, straw * v(0.48, 0.9), straw * 0.84, dark],
                0.22,
            )
        if i == 2:
            for j in range(13):
                r = v(0.0043, 0.0064)
                height = r * v(0.56, 0.94)
                orb(
                    "Litter",
                    np.array([v(0.14, 0.85), height, v(0.34, 0.89)]),
                    Y,
                    r,
                    height,
                    color((141, 50, 16) if j % 3 else (88, 41, 19)),
                    8,
                    4,
                    0.18,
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
        if layer in ("Trunk", "Roots", "Leaves", "ShowLeaf", "ShowStalk", "Petiole"):
            attrs["TEXCOORD_0"] = accessor(uv, "VEC2", 5126)
            pbr["baseColorTexture"] = {"index": 0}
        if layer in ("Specimen", "Cluster", "Detail"):
            pbr["roughnessFactor"] = 0.64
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
        asset={"version": "2.0", "generator": "Bach Nong Chi - Ke rung V2"},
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
