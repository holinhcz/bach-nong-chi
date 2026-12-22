"""Chái bếp. Reuse the Hiên tre structure details, furnishings and materials."""
from pathlib import Path
from mathutils import Matrix
root=Path(__file__).resolve().parent
shared=root.parent/'hien-tre'
for script in ('house.py','export.py'):
    exec(compile((shared/script).read_text(),str(shared/script),'exec'))
# All three houses use the same forged fittings and linked prototypes.
for script in ('linked.py','hardware.py'):
    src=root.parent/'ba-gian'/script
    exec(compile(src.read_text(),str(src),'exec'))
mats.add('culm');mapped.add('culm')
slug='nha-dat-chai-bep'
shell=os.getenv('SHELL_ONLY')=='1'
shell_path=root.parents[2]/'nha-dat-360'/(slug+'-chi-nha.glb')
props_path=out/(slug+'-do-dac.glb')

# All main-house dimensions and door pivots come from hien-tre/house.py.
include_steps=True
passage=(.699,2.082)
kitchen_front=centered_window(2.42,.94,1.16,2.067)
kitchen_side=centered_window(3.45,1.003,1.135,2.056)
def kitchen_shell():
    group('Nen_dap')
    box(W + 1.389, 1.82, 0.097, 2.404, 3.87, 0.19, 'earth', 0.794, 0.02)
    sheet((W + 0.155, -0.1, 0.2047), X * 2.414, Y * 3.84, 25, 29, 'earth', 2.03, 0.92, 0.0015)
    for i in range(13):
        box(W + 2.56, 0.035 + i * 0.297, 0.094, 0.097, 0.292, 0.181, 'grit', u(0.63, 0.84), 0.008)
    for i in range(8):
        box(W + 0.336 + i * 0.295, -0.097, 0.094, 0.29, 0.11, 0.181, 'grit', u(0.64, 0.82), 0.008)

    group('Vach_chai')
    end = W + 2.42
    plaster((W, 0.12, 0), X, 2.42, 2.328, [kitchen_front])
    plaster((end, 3.57, 0), -X, 2.42, 2.328, [], hearth=(3.86, 4.77))
    plaster((end, 0.12, 0), Y, 3.45, 2.328, [kitchen_side])
    for y in [0.12, 3.57]:
        post(end, y, 2.368, .095)
        if y < 1:
            face([V((W, y, 2.31)), V((end, y, 2.31)), V((end, y, 2.362)), V((W, y, 2.776))], 'split', [(0, 0), (1.65, 0), (1.65, 0.05), (0, 0.4)], 0.633)
        beam((W, y, 2.694), (end, y, 2.3), 0.128, 0.119, wood, 0.55, 0.007)
    beam((end, -0.14, 2.282), (end, 3.84, 2.282), 0.136, 0.141, wood, 0.69, 0.01)
    # Slatted opening for smoke, tucked below the rear verge.
    for j in range(10):
        x = W + 0.18 + j * 0.194
        beam((x, 3.554, 2.295), (x, 3.554, 2.69 - j * 0.033), 0.039, 0.04, wood, 0.437)
    group('Mai_thao_roi')
    roof_plane((W + 2.88, -0.312, 2.297), (W + 2.88, 4.011, 2.297), (W - 0.006, 4.011, 2.752), (W - 0.006, -0.312, 2.752), 8)
    beam((W, -0.21, 2.64), (W, 3.98, 2.64), 0.142, 0.118, wood, 0.71, 0.01)

    # Move the original log shelter onto the free outer kitchen wall.
    for pts,*_ in groups['Che_cui'].values():
        for point in pts:
            point.x+=2.42
            point.y-=.421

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

def furnish():
    global groups, anchors, bounds
    scene = (groups, anchors, bounds)
    groups = {}
    anchors = {}
    bounds = []
    inside();yard()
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
    place(beds)
    place('Phen_ngan')
    obstacle('Phen_ngan')
    place('Dem_ngoi Ruong_ao')
    place('Khan_treo')
    place(armoire, 1.93, -0.107)
    place(kitchen + ' Gia_treo ' + tools, 2.346, -0.84)
    place('Ke_bep Cui_bep Thot Dao_bep Gia_vi', 2.334, -0.998)
    obstacle('Bep_cui')
    obstacle('Ke_bep')
    for k in ['Giuong_chieu', 'Ruong_ao', 'Chan_bat']:
        obstacle(k)
    place('Choi Den_dau Non_la Hanh_tim Bap_kho Guoc_moc Nia_tre')
    place('Lu_nuoc Gao_dua Chum_nho Sap_tre Thung_bi Gio_ca Chau_phai Chau_trai')
    for k in ['Sap_tre', 'Chum_nho', 'Lu_nuoc', 'Gio_ca', 'Chau_phai', 'Chau_trai']:
        obstacle(k)
    edge = W + 2.42
    place('Mon_trai', 3.03 - W, -0.145)
    place('Mon_phai', edge - 2.95, -0.63)
    place('Cui_ngoai', 2.42, -0.421)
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


kitchen_windows=[
    window_at((W,.12,0),X,kitchen_front),
    window_at((W+2.42,.12,0),Y,kitchen_side)]
footings=[((-W,0),(E-H-.04,0)),((E+H+.04,0),(W,0)),((-W,D),(W,D)),
          ((-W,0),(-W,D)),((W,0),(W,.699)),((W,2.082),(W,D)),
          ((W,.12),(W+2.42,.12)),((W,3.57),(W+2.42,3.57)),((W+2.42,.12),(W+2.42,3.57))]
if os.getenv('BUILD','1')=='1':
    base();house(passage=passage);doors();roof()
    state=rng.getstate()
    kitchen_shell()
    exec(compile((shared/'joinery.py').read_text(),str(shared/'joinery.py'),'exec'))
    rng.seed(4662)
    footing()
    rng.setstate(state)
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
