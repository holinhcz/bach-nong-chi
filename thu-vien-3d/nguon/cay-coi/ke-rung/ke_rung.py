from math import *
import random as R
import json, struct, io, sys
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
    count = rng.choice([7, 8, 9]) if young else rng.choice([10, 11, 12, 13])
    weights = [u(0.7, 1.16) for j in range(count)]
    weights[count // 2] *= 1.32
    if young:
        weights[count // 2] *= 1.45
    total = sum(weights)
    start = -angle * 0.5
    curl = u(0.15, 0.34) + dry * 0.24
    torque = u(-0.12, 0.12)
    # Each segment fans out into individually folded ribs, with irregular clefts at the tips.
    for j, w in enumerate(weights):
        v = R.Random(seed * 331 + 17 * j).uniform
        step = angle * w / total
        mid = start + step * 0.5
        end = start + step
        length = span * (1 - 0.28 * abs(mid / (angle * 0.5)) ** 1.65) * v(0.95, 1.03)
        gap = v(0.03, 0.117) + 0.05 * dry
        full = max(2, round(step * 10.4))
        pleats = [full, max(2, round(full * 0.53)), 1][lod]
        strips = 2 * pleats
        rows = (
            [0.006, 0.085, 0.24, 0.46, 0.68, 0.83, 0.93, 1],
            [0.006, 0.28, 0.61, 0.84, 1],
            [0.006, 0.52, 1],
        )[lod]
        tilt = v(-0.06, 0.075)
        bend = v(-0.14, 0.115)
        tint = v(0.84, 1.12)
        aged = dry or v(0, 1) < 0.09
        tips = [
            v(0.95, 1.024) if i % 2 == 0 else v(0.875, 0.977) for i in range(strips + 1)
        ]
        if dry or v(0, 1) < 0.19:
            tips[int(v(0, pleats)) * 2 + 1] = v(0.66, 0.86)
        xy = []
        co = []
        for row, t in enumerate(rows):
            for i in range(strips + 1):
                z = i / strips
                theta = (
                    mid
                    + (z - 0.5) * step * (1 - gap * t**0.71)
                    + torque * t * 0.27
                    + tilt * t * 0.27
                )
                k = t * (1 + (tips[i] - 1) * t**5)
                spoke = f * cos(theta) + side * sin(theta)
                ridge = 1 if i % 2 else -1
                amp = step / pleats * (0.177 if not lod else 0.106) * ridge
                arch = (0.185 + 0.07 * sin(mid * 3) + tilt) * sin(k * pi * 0.9)
                fold = 0.21 * (1 - cos(theta)) * k + 0.039 * k * sin(3 * theta + seed)
                pt = p + length * (
                    spoke * (k - 0.057 * k**3)
                    + up * (fold + amp * k**0.78 + arch)
                    + side * bend * k * k * 0.45
                    - Y * (curl + bend * 0.5) * k**3
                )
                xy.append(pt)
                col = (
                    green
                    * tint
                    * (0.7 + 0.29 * k + 0.095 * ridge + 0.02 * sin(i * 3.5))
                )
                if aged and t > 0.91:
                    col = col * (1 - 0.49 * t**7) + color((172, 114, 46)) * 0.49 * t**7
                if not dry:
                    col = col + color((86, 88, 20)) * (1 - k) ** 6
                co.append((col, i * 0.5, 0.516 + 0.46 * t))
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
    r = scale * 0.016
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
        for j in range(15):
            for side in (-1, 1):
                t = 0.065 + 0.035 * j + rng(-0.014, 0.014)
                q = curve(p, A, B, end, t)
                base = q + crosswise * r * side * (1.01 - 0.54 * t)
                vec = unit(curve(p, A, B, end, t + 0.01) - q)
                point(
                    layer,
                    base,
                    base + r * rng(0.61, 1.19) * (side * crosswise - vec * 0.59),
                    r * 0.25,
                    color((143, 113, 46)),
                    color((72, 42, 19)),
                )
    return end


def stem(P, h, lean, dia, seed):
    v = R.Random(seed).uniform
    wood = color((118, 80, 46))
    ash = color((144, 117, 77))

    def center(t):
        return (
            P
            + Y * h * t
            + lean * (1.39 * t - 0.39 * t * t)
            + ray(seed) * sin(t * pi) * 0.057 * h
        )

    def radius(t):
        return dia * (
            1 + 0.64 * exp(-max(0, t) * 11) + 0.36 * t**6 + 0.045 * sin(t * 13)
        )

    rings = max(4, round(h / 0.071))
    ps = []
    rs = []
    cs = []
    for j in range(rings):
        for dt, f, c in (
            [(0, 1, 0.76), (0.17, 1.046, 1.28), (0.31, 1, 0.93), (0.78, 0.98, 0.82)]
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
    for j in range([19, 11, 4][lod]):
        a = j * 2.39996 + seed
        direction = ray(a)
        s = ray(a + 1.571)
        t = max(0.038, 1 - (j + 1) / ([20, 12, 5][lod]) * min(0.95, 0.63 / h))
        b = center(t)
        r = radius(t)
        l = v(0.88, 1.65) * dia
        col = R.Random(j + seed).choice(
            [color((116, 69, 31)), color((147, 103, 58)), color((84, 60, 36))]
        )
        if j <= 3:
            col = color((116, 117, 43))
        curve1 = [
            b + direction * r * 0.55,
            b + direction * r * 0.92 + Y * l * 0.56,
            b + direction * r * 1.38 + Y * l,
        ]
        tube(
            "Trunk",
            curve1,
            [0.58 * r, 0.5 * r, 0.29 * r],
            [8, 5, 3][lod],
            [col * 0.6, col, col * 1.32],
            0.45,
        )
        if not lod:
            for k in range(4):
                q = curve1[1] + s * v(-0.43, 0.43) * r
                tube(
                    "Fibres",
                    [
                        q,
                        q + direction * 0.4 * r + Y * v(0.12, 0.64) * l,
                        q
                        + direction * v(0.5, 1.14) * r
                        + s * v(-0.3, 0.34) * r
                        - Y * v(-0.32, 1.38) * l,
                    ],
                    [0.0028, 0.0016, 0.00033],
                    3,
                    [col, col * 1.25, ash],
                    cap=False,
                )
    if lod < 2:
        for j in range([23, 9][lod]):
            a = j * 2.4
            d = ray(a)
            r = dia * v(0.12, 0.275)
            l = dia * v(1.54, 2.81)
            tube(
                "Roots",
                [
                    P + Y * dia * v(0.93, 1.76),
                    P + d * dia * 1.14 + Y * dia * 0.61,
                    P + d * l * 0.93 + Y * 0.008,
                    P + d * l + ray(a + 0.98) * 0.032 - Y * 0.018,
                ],
                [r, r * 0.82, r * 0.55, r * 0.18],
                5,
                [wood * 0.71, wood, wood * 0.68, ash * 0.5],
            )
    return center(1)


def floret(layer, p, v, r, open_bud):
    a, b = axis(v)
    cream = color((255, 238, 179))
    if not open_bud or lod:
        orb(
            layer,
            p,
            v,
            r * 0.74,
            r,
            cream if open_bud else color((211, 205, 128)),
            5 if not lod else 3,
            3 if not lod else 2,
        )
        return
    gold = color((245, 179, 42))
    orb(layer, p, v, r * 0.53, r * 0.66, color((213, 169, 65)), 6, 3)
    m = meshes[layer]
    for j in range(6):
        theta = j * pi / 3
        u = a * cos(theta) + b * sin(theta)
        s = cross(v, u)
        l = r * (1.32 if j % 2 else 1.12)
        start = len(m.verts)
        for k, (x, y, w) in enumerate(
            [
                (0.18, -0.36, 0.1),
                (0.71, 0.25, 0.39),
                (0.96, 0.53, 0.27),
                (1.08, 0.63, 0.04),
            ]
        ):
            for side in [-1, 0, 1]:
                q = p + l * (x * u + (y + 0.084 * abs(side)) * v + side * w * s)
                m.add(
                    q,
                    unit(v - u * (0.92 - 0.2 * k) - side * s * 0.34),
                    cream * (0.57 + k * 0.16),
                    0,
                    0,
                )
                if k and side != -1:
                    end = len(m.verts) - 1
                    m.quad(end - 4, end - 1, end, end - 3)
        tip = p + (v * 1.08 + u * 0.54) * r
        tube(layer, [p, tip], [0.00059, 0.00027], 3, [gold, cream], cap=False)
        orb(layer, tip, v, 0.0011, 0.00133, gold, 4, 2)


def inflorescence(origin, az, length, fruit, seed, hero):
    layer = "Specimen" if hero else "Cluster"
    v = R.Random(seed).uniform
    d = ray(az)
    s = ray(az + pi / 2)
    bark = color((137, 99, 35)) if fruit else color((120, 148, 52))
    ochre = color((198, 118, 35)) if fruit else color((192, 188, 87))
    A = origin + length * (d * 0.37 + Y * (0.35 if fruit else 0.48))
    B = origin + length * (d * 0.92 + Y * (0.29 if fruit else 0.41) - s * 0.14)
    end = origin + length * (d + Y * (-0.35 if fruit else -0.236) + s * 0.16)

    def rach(t):
        return curve(origin, A, B, end, t)

    ts = np.linspace(0, 1, [23, 11, 6][lod])
    tube(
        layer,
        [rach(t) for t in ts],
        [0.013 * (1 - 0.89 * t) for t in ts],
        [9, 5, 3][lod],
        [bark * (1 - t) + ochre * t for t in ts],
    )
    # Narrow tapering papery bracts at the joints of the branching rachis.
    n = 8 if fruit else 13
    for j in range(n):
        t = (0.39 if fruit else 0.34) + (0.56 if fruit else 0.63) * j / (n - 1)
        p = rach(t)
        if lod < 2:
            point(
                layer,
                p,
                p + unit(rach(t + 0.012) - p) * 0.084 + s * 0.021 * (-1) ** j,
                0.009 * (1 - t) + 0.002,
                bark,
                color((171, 124, 44)),
            )
        a = j * 2.3999 + seed
        out = ray(a)
        L = v(0.174, 0.276) * (1.25 - 0.67 * t)
        R1 = p + L * (out * 0.49 + Y * (0.19 if not fruit else -0.035))
        R2 = p + L * (out * 0.8 + Y * (0.13 if not fruit else -0.54))
        R3 = p + L * (out * 0.86 + Y * (v(-0.18, 0.25) if not fruit else -1.1))

        def arm(k):
            return curve(p, R1, R2, R3, k)

        ts = np.linspace(0, 1, [9, 5, 3][lod])
        tube(
            layer,
            [arm(k) for k in ts],
            [0.0039 * (1 - 0.72 * k) for k in ts],
            [5, 3, 3][lod],
            [ochre * (0.83 + 0.24 * k) for k in ts],
            cap=False,
        )
        for i in range([11, 9, 5][lod] if fruit else [15, 10, 5][lod]):
            N = [11, 9, 5][lod] if fruit else [15, 10, 5][lod]
            k = 0.15 + 0.83 * (i + v(0.02, 0.74)) / N
            u = unit(arm(k + 0.01) - arm(k))
            left, right = axis(u)
            phi = i * 2.4 + a
            direction = unit(
                left * cos(phi)
                + right * sin(phi)
                + u * 0.34
                - Y * (0.32 if fruit else -0.14)
            )
            scale = v(0.84, 1.13)
            r = (0.0173 if fruit else 0.0113) * scale
            base = arm(k)
            q = base + r * direction * (1.36 if fruit else 1.52)
            if lod == 2:
                orb(
                    layer,
                    base + direction * 0.53 * r,
                    direction,
                    r * 1.34,
                    r * 1.48,
                    color((231, 73, 24)) if fruit else color((252, 231, 157)),
                    3,
                    2,
                )
                continue
            tube(layer, [base, q], [0.0022, 0.0012], 3, [ochre, bark], cap=False)
            if fruit:
                # Ripeness varies by raceme. The calyx cups the pedicel end.
                val = 0.36 + 0.41 * sin(a) + v(-0.11, 0.23) - k * 0.13
                c = color(
                    (129, 155, 51)
                    if val < 0.02
                    else (
                        (239, 151, 23)
                        if val < 0.24
                        else (229, 71, 16) if val < 0.51 else (190, 30, 13)
                    )
                )
                orb(
                    layer,
                    q,
                    direction,
                    r,
                    r * 1.08,
                    c,
                    [11, 6][lod],
                    [7, 4][lod],
                    0.046,
                )
                if not lod:
                    orb(
                        layer,
                        q + direction * r * 1.065,
                        direction,
                        r * 0.11,
                        r * 0.072,
                        color((92, 53, 24)),
                        5,
                        3,
                    )
                    for o in range(3):
                        e = left * cos(phi + o * 2.094) + right * sin(phi + o * 2.094)
                        point(
                            layer,
                            q - direction * r * 1.13,
                            q - direction * r * 0.72 + e * r * 0.8,
                            r * 0.31,
                            color((103, 52, 19)),
                            ochre,
                        )
            else:
                floret(layer, q, direction, r, v(0, 1) > 0.23 and k < 0.95)


def palm(base, h, lean, dia, scale, n, seed, style, main=False):
    crown = stem(base, h, lean, dia, seed)
    # Golden-angle phyllotaxis, opening spear, and older outward arching fans.
    for i in range(n):
        rand = R.Random(seed + i * 113)
        v = rand.uniform
        az = seed * 0.37 + i * 2.39996 + v(-0.17, 0.17)
        t = i / (n - 1)
        el = 1.33 - 1.55 * t + v(-0.11, 0.11)
        if style == 0:
            el += 0.61 * t
        elif not main:
            el += 0.24 * t
        if main and style and abs(sin(az) - 1) < 0.23 and t > 0.58:
            el += 0.27
        L = scale * v(0.74, 0.97) * (1 - 0.21 * t)
        Rleaf = scale * v(0.415, 0.582)
        if style == 0:
            Rleaf *= 1.23
        else:
            Rleaf *= 1.18
        shade = color((153, 176, 57) if i <= 1 else (98, 137, 47))
        root = crown - Y * dia * (0.51 + t * 1.05) + ray(az) * dia * 0.32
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
        angle = v(3.48, 4.25) if style != 0 else v(3.10, 3.81)
        if i == 0:
            angle *= 0.73
        slant = v(-0.27, 0.27)
        fan(
            "ShowLeaf" if hero else "Leaves",
            p,
            az,
            el + v(-0.23, 0.21),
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
        1.31,
        scale * 0.37,
        0.23,
        color((182, 197, 68)),
        seed,
        young=True,
    )
    if main and style > 0:
        for j, a in enumerate(([0.95, 3.4] if style == 1 else [1.83, -0.59])):
            inflorescence(
                crown - Y * 0.12,
                a,
                ((1.27 if style == 1 else 1.03) if j == 0 else 0.89) * scale,
                style == 2,
                seed + 7 * j,
                j == 0,
            )
        for j in range(1 if style == 1 else 2):
            a = 3.98 + j * 2.93
            q = petiole(
                crown - Y * dia * 1.64,
                a,
                -0.72,
                0.52 * scale,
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
                -1.19,
                0.37 * scale,
                2.22,
                color((148, 101, 45)),
                seed * 9 + j,
                1,
                True,
                0.12,
            )


def model(i):
    global meshes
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
            "Litter",
        ]
    }
    if i == 0:
        palm(O, 0.15, ray(0.7) * 0.034, 0.057, 0.664, 11, 17, i, True)
    if i == 1:
        palm(O, 1.19, ray(2.65) * 0.115, 0.098, 1.01, 17, 31, i, True)
    if i == 2:
        palm(O, 1.56, ray(0.19) * 0.64, 0.103, 1.015, 15, 38, i, True)
        palm(
            np.array([-0.195, 0.0, 0.027]),
            0.82,
            ray(3.33) * 0.42,
            0.072,
            0.815,
            9,
            19,
            i,
        )
        palm(
            np.array([0.13, 0.0, -0.125]), 0.37, ray(5.2) * 0.34, 0.054, 0.646, 7, 61, i
        )
    if not lod:
        v = R.Random(178).uniform
        for j in range([15, 27, 39][i]):
            a = j * 2.4
            p = ray(a) * v(0.09, [0.34, 0.5, 0.69][i]) + Y * 0.007
            d = ray(a + v(-1.1, 1.1))
            tube(
                "Litter",
                [p, p + d * 0.045 + Y * 0.003, p + d * 0.12],
                [0.0017, 0.008, 0.0008],
                3,
                [color((116, 77, 29)), color((168, 118, 42)), color((145, 87, 32))],
                0.22,
            )
        if i == 2:
            for j in range(6):
                orb(
                    "Cluster",
                    np.array([v(-0.43, 0.66), 0.017, v(0.2, 0.48)]),
                    Y,
                    0.016,
                    0.017,
                    color((194, 46, 12)),
                    9,
                    6,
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
        if layer in ("Specimen", "Cluster"):
            pbr["roughnessFactor"] = 0.38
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
        asset={"version": "2.0", "generator": "Bach Nong Chi - Ke rung"},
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
