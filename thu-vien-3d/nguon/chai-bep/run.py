"""Chái bếp. Reuse the Hiên tre structure details, furnishings and materials."""
from pathlib import Path
from mathutils import Matrix
root=Path(__file__).resolve().parent
shared=root.parent/'hien-tre'
for script in ('house.py','export.py'):
    exec(compile((shared/script).read_text(),str(shared/script),'exec'))
mats.add('culm');mapped.add('culm')
slug='nha-dat-chai-bep'
shell=os.getenv('SHELL_ONLY')=='1'
shell_path=root.parents[2]/'nha-dat-360'/(slug+'-chi-nha.glb')
props_path=out/(slug+'-do-dac.glb')
W, D, P, E, H = (3.27, 4.3, 1.42, 0.0, 0.772)
bay = 1.214
cols = [-W + 0.11, E - bay, E + bay, W - 0.11]
assert E == 0 and cols == [-x for x in reversed(cols)]

def cross_wall(origin, axis, length, height, holes, hearth=None):
    # Continue across the end grain of the side walls without moving openings.
    cap = .104
    plaster(V(origin)-axis*cap, axis, length+2*cap, height,
            [(a+cap,b+cap,z,t) for a,b,z,t in holes], hearth=hearth)

def masonry():
    group('Nen_dap')
    depth = D + P + 0.616
    box(0, (D - P - 0.22) / 2, 0.096, W * 2 + 0.38, depth, 0.19, 'earth', 0.69, 0.019)
    start = -P - 0.406
    sheet((-W - 0.167, start, 0.2047), X * (2 * W + 0.334), Y * (D + 0.186 - start), 60, 48, 'earth', 1.93, 0.92, 0.0015)
    n = round((2 * W + 0.36) / 0.32)
    pitch = (2 * W + 0.36) / n
    for i in range(n):
        x = (i + 0.5 - n / 2) * pitch
        box(x, D + 0.193, 0.092, pitch - 0.006, 0.106, 0.18, 'grit', u(0.52, 0.83), 0.012)
        box(x, -P - 0.425, 0.097, pitch - 0.006, 0.109, 0.192, 'grit', u(0.51, 0.95), 0.01)
    for i in range(9):
        x = E + (i - 4) * 0.271
        box(x, -P - 0.68, 0.049, 0.266, 0.408, 0.096, 'grit', u(0.6, 1), 0.009)
        box(x, -P - 0.68, 0.106, 0.266, 0.408, 0.025, 'clay:c47349', u(0.69, 0.96), 0.006)
    for side in [-1, 1]:
        for i in range(22):
            y = -P - 0.414 + (i + 0.5) * depth / 22
            if side == 1 and (-0.22 < y < 3.88):
                continue
            box(side * (W + 0.178), y, 0.093, 0.128, depth / 22 - 0.009, 0.178, 'grit', u(0.48, 0.78), 0.016)
    box(W + 1.389, 1.82, 0.097, 2.404, 3.87, 0.19, 'earth', 0.794, 0.02)
    sheet((W + 0.167, -0.1, 0.2047), X * 2.402, Y * 3.84, 25, 29, 'earth', 2.03, 0.92, 0.0015)
    for i in range(13):
        box(W + 2.56, 0.035 + i * 0.297, 0.094, 0.097, 0.292, 0.181, 'grit', u(0.63, 0.84), 0.008)
    for i in range(8):
        box(W + 0.336 + i * 0.295, -0.097, 0.094, 0.29, 0.11, 0.181, 'grit', u(0.64, 0.82), 0.008)

def frame():
    group('Vach_dat_va_khung')
    windows = [(-2.56, 0.54)]
    cross_wall((-W, 0, 0), X, 2 * W, 2.825, [(W + E - H - 0.057, W + E + H + 0.057, F, 2.424)] + [(W + x - w / 2, W + x + w / 2, 1.126, 2.142) for x, w in windows], hearth=())
    back = [(W - 2.91, W - 1.35, 1.992, 2.612)]
    cross_wall((W, D, 0), -X, 2 * W, 2.825, back, hearth=())
    plaster((-W, D, 0), -Y, D, 2.825, [(0.956, 2.24, 1.105, 2.045)])
    plaster((W, 0, 0), Y, D, 2.825, [(0.699, 2.082, F, 2.399)], hearth=())
    for y in [0, D]:
        beam((-W - 0.17, y, 2.736), (W + 0.17, y, 2.736), 0.262, 0.177, wood, 0.505, 0.013)
        for x in [-W, *cols[1:3], W]:
            post(x, y, 2.81, .075, embedded=True)
    for x in [-W, W]:
        beam((x, -0.1, 2.744), (x, D + 0.1, 2.744), 0.251, 0.168, wood, 0.57, 0.009)
        peak = V((x, D / 2, 4.538))
        face([V((x, 0, 2.763)), V((x, D, 2.763)), peak], 'split', [(0, 0), (2, 0), (1, 0.96)], 0.714)
        for y in [0, D]:
            beam((x, y, 2.782), peak, 0.143, 0.126, wood, 0.694, 0.01)
        for j in range(1, 9):
            y = j * D / 9
            bamboo((x + copysign(0.056, x), y, 2.77), (x + copysign(0.056, x), y, 2.77 + min(y, D - y) * 0.805), 0.034, 0.79)
        bamboo((x + copysign(0.089, x), 0.72, 3.338), (x + copysign(0.089, x), D - 0.72, 3.338), 0.042, 0.76)
    beam((-W - 0.25, -P, 2.334), (W + 0.25, -P, 2.334), 0.158, 0.142, wood, 0.59, 0.014)
    for x in cols:
        post(x, -P, 2.372, 0.08, True)
        for s in [-1, 1]:
            bind((x + 0.102 * s, -P, 2.334), X, 0.103, 3)
    for x, sign in zip(cols[1:3], [-1, 1]):
        p = V((x, -P - 0.069, 2.264))
        for k in [0, 1]:
            line = []
            for j in range(17):
                t = j * pi / 32
                line.append(p + X * sign * (0.48 - 0.456 * cos(t)) + Z * (-0.49 + 0.457 * sin(t) - k * 0.041))
            tube(line, 0.022 if not k else 0.012, wood, 8, 0.73)
        for j in range(4):
            v = p + sign * X * (0.106 + j * 0.082)
            rod(v - Z * (0.147 - 0.032 * j), v + Z * 0.042, 0.014, wood, 9, 0.64)
        for j in range(7):
            q = p + sign * X * (0.055 + 0.047 * j) - Z * (0.354 - 0.049 * j)
            rod(q - Y * 0.026, q + Y * 0.067, 0.008, 'metal:a66832', 9)
    for i in range(15):
        p = V((E + (i - 7) * H * 0.126, -0.145, 2.552))
        for s in [-1, 1]:
            beam(p - X * 0.056 - Z * 0.062 * s, p + X * 0.056 + Z * 0.062 * s, 0.016, 0.017, teak, 0.87)
    box(E, -0.113, 2.55, H * 2, 0.03, 0.141, wood, 0.21)
    group('Vach_chai')
    end = W + 2.42
    cross_wall((W, 0.12, 0), X, 2.42, 2.328, [(0.74, 1.68, 1.16, 2.067)])
    cross_wall((end, 3.57, 0), -X, 2.42, 2.328, [], hearth=(4.03, 4.94))
    plaster((end, 0.12, 0), Y, 3.45, 2.328, [(1.096, 2.099, 1.135, 2.056)])
    for y in [0.12, 3.57]:
        post(end, y, 2.31, .075, embedded=True)
        if y < 1:
            face([V((W, y, 2.31)), V((end, y, 2.31)), V((end, y, 2.362)), V((W, y, 2.776))], 'split', [(0, 0), (1.65, 0), (1.65, 0.05), (0, 0.4)], 0.633)
        beam((W, y, 2.694), (end, y, 2.3), 0.128, 0.119, wood, 0.55, 0.007)
    beam((end, -0.14, 2.282), (end, 3.84, 2.282), 0.136, 0.141, wood, 0.69, 0.01)
    # Slatted opening for smoke, tucked below the rear verge.
    for j in range(10):
        x = W + 0.18 + j * 0.194
        beam((x, 3.554, 2.295), (x, 3.554, 2.69 - j * 0.033), 0.039, 0.04, wood, 0.437)
    group('Vach_dat_va_khung')
    for x, y, d in [(-W - 0.116, 1.426, -Y), (W - 0.53, -0.115, X)]:
        scar(x, y, 0.62, 0.131, 0.158, d)

def roof_plane(a, b, c, d, layers):
    a, b, c, d = map(V, (a, b, c, d))
    e = (b - a).normalized()
    up = e.cross(d - a).normalized()
    if up.z < 0:
        up = -up
    width = (b - a).length

    def pt(x, t):
        r = a.lerp(b, x).lerp(d.lerp(c, x), t)
        r.z -= 0.055 * sin(t * pi) + 0.032 * sin(pi * x) + 0.008 * sin(17 * r.x + 5 * r.y)
        return r
    surface([[pt(i / 24, j / 8) - up * 0.078 for i in range(25)] for j in range(9)], reed, [(i * width / 48, j * 0.22) for j in range(9) for i in range(25)], 0.56)
    steps = ceil(width / 0.435)
    for j in range(layers):
        t = (j + 0.47) / layers
        tube([pt(k / 14, t) - up * 0.103 for k in range(15)], 0.036, wood, 8, 0.77)
    for i in range(steps):
        x = (i + 0.5) / steps
        side = (pt(x, 1) - pt(x, 0)).normalized()
        tube([pt(x, 0.02 + j * 0.157) - up * 0.152 for j in range(7)], 0.049, wood, 9, 0.655)
        bind(pt(x, 0.5 / layers) - up * 0.153, side, 0.051, 3)
    for j in range(layers):
        off = u(0, 1)
        n = max(9, round((pt(1, j / layers) - pt(0, j / layers)).length * 19))

        def point(x, h):
            wav = 0.079 * sin(x * width * 6 + j) + 0.035 * cos(13 * width * x - 2 * j) + 0.031 * sin(41 * x * width)
            t = min(1.002, (j + wav + 0.095 * sin(2.4 * width * x + j * 1.4) + 0.045 * sin(24 * x * width + j) + h) / layers)
            return pt(x, t) + up * (0.034 + 0.094 * exp(-max(0, h) * 1.1) + 0.018 * cos(9 * x * width + j) + 0.006 * sin(31 * width * x))
        uv = []
        rows = []
        lights = []
        for m, light in [(-0.04, 0.29), (0.048, 0.83), (0.39, 1), (1.31, 0.87)]:
            row = []
            for i in range(n + 1):
                x = i / n
                r = point(x, m)
                if m < 0:
                    r -= up * (0.195 if j == 0 else 0.061)
                row.append(r)
                uv.append((off + e.dot(r) * 0.619, 0.11 + off * 0.53 + 0.46 * m))
                lights.append(light * (0.915 + u(-0.101, 0.09) + 0.094 * sin(5 * e.dot(r) + j)))
            rows.append(row)
        surface(rows, reed, uv, lights)
        for i in range(n * 2):
            x = (i + u(0.04, 0.94)) / (n * 2)
            p = point(x, 0.052) + up * 0.004
            q = point(x, -u(0.051, 0.267)) - up * u(0.033, 0.096)
            w = e * u(0.005, 0.017)
            z = q + e * u(-0.014, 0.014)
            face([p - w, p + w, z + w * 0.54, z - w * 0.17], pick(['cba46d', 'a38150', '916438', 'cfaf7e', '735133']), light=u(0.62, 1))
    for x in [0, 1]:
        tube([pt(x, i / 9) + up * 0.036 for i in range(10)], 0.086, reed, 9, 0.83)
    for x in [0.093, 0.335, 0.665, 0.907]:
        path = [pt(x, 0.043 + j * 0.074) + up * 0.141 for j in range(14)]
        tube(path, 0.019, wood, 9, 0.56)
        for j in [1, 5, 10]:
            bind(path[j], path[j + 1] - path[j], 0.022, 2)

def rafters():
    group('Mai_thao_roi')
    w = W + 0.556
    y = D / 2
    h = 4.67
    t = w
    l = (-t, y, h)
    r = (t, y, h)
    a = (-w, -0.31, 2.852)
    b = (w, -0.31, 2.852)
    c = (w, D + 0.54, 2.694)
    d = (-w, D + 0.54, 2.694)
    roof_plane(a, b, r, l, 10)
    roof_plane(c, d, l, r, 10)
    roof_plane((6.15, -0.312, 2.297), (6.15, 4.011, 2.297), (W - 0.006, 4.011, 2.752), (W - 0.006, -0.312, 2.752), 8)
    beam((W, -0.21, 2.64), (W, 3.98, 2.64), 0.142, 0.118, wood, 0.71, 0.01)
    roof_plane((-w + 0.066, -P - 0.49, 2.44), (w - 0.066, -P - 0.49, 2.44), (w - 0.066, -0.036, 2.973), (-w + 0.066, -0.036, 2.973), 6)
    for j, (v, q) in enumerate([(l, r), (a, l), (b, r), (c, r), (d, l)]):
        v = V(v)
        q = V(q)
        axis = (q - v).normalized()
        width = 0.201 if not j else 0.141
        n = ceil((v - q).length / 0.39)
        pts = [v.lerp(q, i / n) + Z * (0.048 - 0.038 * sin(pi * i / n)) for i in range(n + 1)]
        tube(pts, width, reed, 14, 0.863)
        for sign in [-1, 1]:
            tube([p + sign * Z.cross(axis) * width * 0.73 + Z * width * 0.67 for p in pts], 0.028, wood, 8, 0.78)
        for p in pts:
            ring(p, width + 0.006, 0.013, dark, 16, axis)
            ring(p + axis * 0.024, width + 0.008, 0.008, rope, 14, axis)
        if j:
            beam(v - Z * 0.208, q - Z * 0.218, 0.117, 0.149, wood, 0.635, 0.007)
    beam((-t, y, h - 0.253), (t, y, h - 0.253), 0.173, 0.172, wood, 0.57, 0.012)
    for x in [-W, *cols[1:3], W]:
        apex = h - 0.265 if abs(x) < t or True else 2.927
        beam((x, -0.154, 2.599), (x, D + 0.12, 2.599), 0.151, 0.188, wood, 0.621, 0.011)
        bind((x, 0.04, 2.6), Y, 0.107, 3)
        rod((x, y, 2.578), (x, y, apex), 0.081, wood, 14, 0.625)
        for end in [0, D]:
            beam((x, end, 2.621), (x, y, apex), 0.134, 0.139, wood, 0.672, 0.012)
            if apex > 3.4:
                beam((x, 0.476 * end + 0.524 * y, 2.64), (x, y, 3.562), 0.088, 0.092, wood, 0.65, 0.007)
                bind((x, y, 3.53), Z, 0.079)
            bind((x, end + 0.126, 2.596), Y, 0.113)

def furnish():
    global groups, anchors, bounds
    scene = (groups, anchors, bounds)
    groups = {}
    anchors = {}
    bounds = []
    rng.seed(4661)
    bed()
    rack()
    brew()
    stove()
    yard(bench_width=1.26)
    source = groups
    groups, anchors, bounds = scene

    def place(keys, dx=0, dy=0, angle=0, suffix='', dz=0):
        rot = Matrix.Rotation(angle, 3, 'Z')
        delta = V((dx, dy, dz))
        for name in keys.split():
            key = name + suffix
            group(key)
            for m, (points, tri, normals, colors, uv) in source[name].items():
                cur[m] = [[rot @ v + delta for v in points], tri, [rot @ v for v in normals], colors, uv]

    def obstacle(names):
        p = np.asarray([v for name in names.split() for primitive in groups[name].values() for v in primitive[0]])
        lo, hi = (p.min(0), p.max(0))
        bounds.append([*lo[:2], *hi[:2], 0])
    tx, ty = (-1.718, 1.26)
    place('Ban_tra Ghe_ngoai Ghe_trong Dia_oi Chieu_tra ' + tea, tx, ty)
    for k in ['Ban_tra', 'Ghe_ngoai', 'Ghe_trong']:
        obstacle(k)
    beds = bedset + ' Man_tuyn'
    place(beds, -0.13, -0.033)
    place('Phen_ngan', -0.13, -0.11)
    obstacle('Phen_ngan')
    place('Dem_ngoi Ruong_ao', -0.136, -0.044)
    place('Khan_treo', -0.17, 0)
    place(armoire, 2.038, -0.107)
    place(kitchen + ' Gia_treo ' + tools, 2.516, -0.84)
    place('Ke_bep Cui_bep Thot Dao_bep Gia_vi', 2.504, -0.998)
    obstacle('Bep_cui')
    obstacle('Ke_bep')
    for k in ['Giuong_chieu', 'Ruong_ao', 'Chan_bat']:
        obstacle(k)
    place('Choi', .275, -.016)
    place('Den_dau', -0.243, 1.604 - P)
    for pts, *_ in groups['Den_dau'].values():
        for point in pts:
            if point.z > 2.25:
                point.z += 0.023
    place('Non_la', cols[0] + 3.039, 1.604 - P)
    place('Hanh_tim', cols[1] + 0.911, 1.604 - P)
    place('Guoc_moc', E - 0.32, 1.604 - P)
    place('Nia_tre', 0, D - 4.41)
    place('Lu_nuoc Gao_dua', 2.494, 1.411)
    place('Chum_nho', -5.002, 0.66)
    place('Sap_tre Thung_bi', 4.425, 0.108)
    place('Gio_ca', -0.745, 0.46)
    place('Chau_phai', .184, .184)
    place('Chau_trai', -0.19, 0.493)
    for k in ['Sap_tre', 'Chum_nho', 'Lu_nuoc', 'Gio_ca', 'Chau_phai', 'Chau_trai']:
        obstacle(k)
    edge = W + 2.42
    place('Mon_trai', 3.03 - W, -0.145)
    place('Mon_phai', edge - 2.95, -0.63)
    place('Cui_ngoai', edge - 3.1, -0.421)
    group('Bui_mon_va_co')
    for i in range(182):
        s = pick([-1, 1])
        y = u(-1.958, D + 0.04)
        x = s * ((W if s < 0 or y < -0.19 or y > 3.84 else edge) + u(0.27, 0.55))
        if s > 0 and 1.9 < y < 3.3:
            continue
        p = V((x, y, 0.002))
        r = u(0.016, 0.073)
        lathe(p, [(r, 0), (r * 0.76, r * 0.5), (r * 0.43, r * 0.781)], 'grit', 6, light=u(0.46, 0.81))
        if i % 4:
            continue
        for j in range(13):
            v = radial(j * 2.4)
            side = v.cross(Z) * 0.009
            tip = p + v * u(0.052, 0.13) + Z * u(0.061, 0.236)
            mid = (p + tip) * 0.5 + Z * 0.046
            face([p, mid - side, tip, mid + side], pick(['697832', 'adb166', '7b8c38']), light=0.73)

def wood_cover():
    edge = W + 2.42
    group('Che_cui')
    for y in [2.056, 3.032]:
        beam((edge + 0.1, y, 0.875), (edge + 1.21, y, 0.719), 0.054, 0.076, wood, 0.592, 0.006)
        beam((edge + 0.1, y, 0.325), (edge + 0.898, y, 0.777), 0.047, 0.049, wood, 0.61, 0.004)
    for j in range(11):
        y = 1.982 + j * 0.113
        beam((edge + 0.115, y, 0.926), (edge + 1.225, y, 0.772), 0.108, 0.039, wood, 0.613 + 0.08 * sin(2 * j), 0.006)

window_specs=[
    (V((-2.83,0,1.126)),X,.54,2.142),
    (V((-W,D-.956,1.105)),-Y,1.284,2.045),
    (V((W+.74,.12,1.16)),X,.94,2.067),
    (V((W+2.42,1.216,1.135)),Y,1.003,2.056)]
footings=[((-W,0),(E-H-.04,0)),((E+H+.04,0),(W,0)),((-W,D),(W,D)),
          ((-W,0),(-W,D)),((W,0),(W,.699)),((W,2.082),(W,D)),
          ((W,.12),(W+2.42,.12)),((W,3.57),(W+2.42,3.57)),((W+2.42,.12),(W+2.42,3.57))]
if os.getenv('BUILD','1')=='1':
    masonry();frame();doors();rafters();wood_cover()
    exec(compile((shared/'joinery.py').read_text(),str(shared/'joinery.py'),'exec'))
    boundary=len(bounds)
    structure=dict(groups)
    export(shell_path,structure,structure,'shell-plan.json')
    if not shell:
        from runpy import run_path
        defs=run_path(str(shared/'catalog.py'))
        for key in ['tea','bedset','armoire','tools','kitchen']:
            globals()[key]=defs[key]
        furnish()
        export(props_path,{k:v for k,v in groups.items() if k not in structure},groups,'plan.json')
if os.getenv('SAVE','1')=='1' or os.getenv('RENDER','1')=='1':load_house()
if os.getenv('RENDER','1')=='1':
    exec((root/'photos.py').read_text())
    render_views()
