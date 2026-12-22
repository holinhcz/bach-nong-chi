"""Three-bay thatched house with rear cookhouse. Blender 4.3+, metre units, +Y towards rear."""
import os, json, math
from pathlib import Path
from mathutils import Matrix
root = Path(__file__).resolve().parent
shared = root.parent / 'hien-tre'
kind = 'ba-gian'

three = kind == 'ba-gian'
for source in [shared / 'house.py', shared / 'export.py']:
    exec(compile(source.read_text(), str(source), 'exec'))
from runpy import run_path
definitions = run_path(str(shared / 'catalog.py'))
for field in ['catalog', 'selection', 'tea', 'bedset', 'armoire', 'tools', 'kitchen']:
    globals()[field] = definitions[field]
slug = 'nha-dat-' + kind
mats.add('culm');mapped.add('culm')
shell=False
shell_path=root.parents[2]/'nha-dat-360'/(slug+'-chi-nha.glb')
props_path=(studio if os.getenv('PROPS_ONLY') else out)/(slug+'-do-dac.glb')
W, D, P, E, H = (4.37, 4.91, 1.63, 0, 0.922)
cols = [-W + 0.11, *[-1.19, 1.19], W - 0.11]
source = root / 'rear.py'
exec(compile(source.read_text(), str(source), 'exec'))

exec((root/'washroom.py').read_text())
exec((root/'linked.py').read_text())
exec((root/'hardware.py').read_text())

def fired_tile():
    # A tileable matte slip with fine mineral grain, separate from pottery.
    import zlib
    rand=np.random.default_rng(771)
    n=256
    y,x=np.mgrid[:n,:n]*tau/n
    v=rand.normal(0,3.8,(n,n))
    for scale,weight in [(2,1.97),(5,1.63),(13,1.45),(32,1.06),(74,.82)]:
        for _ in range(12):
            i,j=rand.integers(-scale,scale+1,2)
            v+=weight*np.cos(i*x+j*y+rand.uniform(0,tau))
    # Faded slip and fine, interrupted abrasion marks, no soot specks.
    for _ in range(65):
        cx,cy=rand.uniform(0,tau,2)
        dx=np.sin((x-cx)*.5)*2
        dy=np.sin((y-cy)*.5)*2
        v+=rand.uniform(3,14)*np.exp(-(dx/.18)**2-((dy+.21*dx)/.017)**2)
    pix=np.clip(v+226,196,249).astype('uint8')
    def chunk(t,data):
        return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data))
    rows=b''.join(bytes(1)+row.tobytes() for row in pix)
    png=bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,0,0,0,0))
    (studio/'tex/terracotta.png').write_bytes(png+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))
    mapped.add('terracotta')
    # Tangent normals and packed roughness, periodic across UV seams.
    def relief(key,height,rough,gain):
        dx,dy=[(np.roll(height,1,k)-np.roll(height,-1,k))*gain for k in (1,0)]
        normal=np.stack([dx,dy,np.ones_like(dx)],2)
        normal/=np.linalg.norm(normal,axis=2,keepdims=True)
        packed=np.stack([np.full_like(dx,255),rough,np.zeros_like(dx)],2)
        for suffix,data in [('-n',127.5*(1+normal)),('-r',packed)]:
            header=png[:8]+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))
            raw=b''.join(bytes(1)+row.tobytes() for row in np.clip(data,0,255).astype('uint8'))
            (studio/'tex'/(key+suffix+'.png')).write_bytes(header+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b''))
    pores=np.maximum(0,rand.normal(size=v.shape)-1.72)
    relief('terracotta',v-24*pores,np.clip(213-.83*v+18*pores,179,248),.006)
    # Follow the real split bamboo image so highlights track the painted fibres.
    img=bpy.data.images.load(str(studio/'tex/split.jpg'),check_existing=False)
    img.scale(n,n)
    grain=np.array(img.pixels[:]).reshape(n,n,4)[::-1,:,:3].mean(2)
    bpy.data.images.remove(img)
    relief('bay-split',grain,219-52*grain,.56)

def tread(x,y,kind):
    # Sweep the nosing with a broken bevel on selected bricks. Each
    # station defines the surviving height and recession of the front lip.
    cuts={
        'Gach_bac':[],
        'Me_trai':[(-.114,0,0),(-.106,.006,.003),(-.097,.014,.007),
                   (-.086,.012,.012),(-.080,.009,.005),(-.065,0,0)],
        'Me_phai':[(.074,0,0),(.086,.003,.005),(.091,.008,.004),
                    (.104,.019,.011),(.112,.015,.007),(.122,.023,.013),(.133,.025,.014)]
    }[kind]
    sections=[]
    for dx,d,h in [(-.133,0,0),*cuts]+([] if kind=='Me_phai' else [(.133,0,0)]):
        edge=max(0,abs(dx)-.129)
        profile=[(.003,.094),(0,.097),(0,.115-h),(.003+d,.1185-edge),
                 (.404,.1185-edge),(.408,.115),(.408,.094)]
        sections.append([V((x+dx,y-.204+v,w)) for v,w in profile])
    for a,b in zip(sections,sections[1:]):
        for j in range(len(a)):
            k=(j+1)%len(a)
            quad=[a[j],b[j],b[k],a[k]]
            chipped=j==2 and min(a[j].z,b[j].z)<.1149
            c='terracotta:'+('c68b62' if chipped else 'ac6041' if j==3 else 'a25134')
            uv=[((p.x-x)*2.7+.45,(p.y-y+p.z)*2.7+.26) for p in quad]
            if j==2:
                for ids in [(0,1,2),(0,2,3)]:
                    face([quad[i] for i in ids],c,[uv[i] for i in ids],.82 if chipped else .93)
            else:face(quad,c,uv,.91)
    for points in [sections[0],sections[-1][::-1]]:
        face(points,'terracotta:904c34',[(v.y*3,v.z*4) for v in points],.8)

def moss_on_risers(y):
    # Local, irregular cushions occupy the damp stone below the tread.
    # Keep them off the walking surface and clear of mortar gaps.
    rand=random.Random(802)
    for i,offset,length in [(0,-.078,.057),(1,.089,.038),(3,-.107,.017),
                            (6,.093,.039),(7,-.095,.024),(8,.049,.071)]:
        x=E+(i-4)*.271
        for j in range(round(length*630)):
            t=rand.uniform(-1,1)
            dx=offset+t*length
            r=rand.uniform(.002,.012)*(1-.52*abs(t))
            z=.012+rand.random()**2*.035*(1-abs(t))
            if abs(dx)+r>.123:continue
            c=rand.choice(('586032','696833','717b3e','535829','858049'))
            p=V((x+dx,y-.2045-rand.random()*.001,z))
            ringpts=[]
            for k in range(12):
                a=k*tau/12
                ringpts.append(p+V((cos(a),0,.78*sin(a)))*r*rand.uniform(.46,1.17))
            for k,q in enumerate(ringpts):
                face([p-Y*r*.26,q,ringpts[(k+1)%12]],c,light=rand.uniform(.63,1.08))

def masonry():
    fired_tile()
    group('Nen_dap')
    depth = D + P + 0.616
    box(0, (D - P - 0.22) / 2, 0.096, W * 2 + 0.38, depth, 0.19, 'earth', 0.69, 0.019)
    # One continuous mortar bed and tile grid, from veranda to back door.
    box(0, (D-.22-P)/2, .194, 2*W+.32, depth-.016, .008, 'earth', .52)
    n = round((2 * W + 0.36) / 0.32)
    pitch = (2 * W + 0.36) / n
    for i in range(n):
        x = (i + 0.5 - n / 2) * pitch
        box(x, D + 0.193, 0.092, pitch - 0.006, 0.106, 0.18, 'grit', u(0.52, 0.83), 0.012)
        box(x, -P - 0.425, 0.097, pitch - 0.006, 0.109, 0.192, 'grit', u(0.51, 0.95), 0.01)
    stair_y=-P-.68
    for i in range(9):
        x=E+(i-4)*.271
        with part('Nen_dap','Bac_hien',(x,stair_y,0)) as first:
            if first:
                box(x,stair_y,.049,.266,.408,.096,'grit',u(.6,1),.009)
                # Preserve the old cap's random stream for the rest of the house.
                for _ in range(3):u(0,1)
        kind={1:'Me_phai',4:'Me_trai',7:'Me_phai'}.get(i,'Gach_bac')
        with part('Nen_dap',kind,(x,stair_y,0)) as first:
            if first:tread(x,stair_y,kind)
    moss_on_risers(stair_y)
    for side in [-1, 1]:
        for i in range(22):
            y = -P - 0.414 + (i + 0.5) * depth / 22
            if side == 1 and (not three) and (-0.22 < y < 3.88):
                continue
            box(side * (W + 0.178), y, 0.093, 0.128, depth / 22 - 0.009, 0.178, 'grit', u(0.48, 0.78), 0.016)
    for i in range(24):
        for j in range(-12,6):
            x = (i - 11.5) * 0.376
            y = .147 - j * .3958
            pick(['ae653d','b56742','a95e3c','b56440']); u(.88,.97)
            with part('Nen_dap','Gach_tau',(x,y,.195)) as first:
                if first:
                    box(x,y,.195,.37,.3898,.02,'terracotta:91523d',.72,.0055)
                    pts,_,normals,colors,_=cur['terracotta']
                    # Pale rubbed edges on the upper bevel only.
                    for j,(pt,normal) in enumerate(zip(pts,normals)):
                        if pt.z>.198 and .1<normal.z<.95:
                            colors[j]=color('a17155',.69)
                else:u(0,1);u(0,1)

def framed_wall(o,axis,width,height,holes,hearth=None):
    start=len(bounds)
    plaster(o,axis,width,height,holes,hearth,framed=True)
    if o[1] in (D,front) and abs(axis.x)==1:
        # A rounded wall-end collider would eat 34 mm beyond each jamb.
        for i in range(start,len(bounds)):
            x,y,u,v,r=bounds[i]
            if abs(y-v)>.0001:continue
            lo,hi=sorted((x,u))
            if abs(hi-opening[0])<.0001:hi=path_x-clear_width/2
            elif abs(lo-opening[1])<.0001:lo=path_x+clear_width/2
            else:continue
            bounds[i]=[lo,y-.1295,hi,y+.1295,0]

def frame():
    group('Vach_dat_va_khung')
    framed_wall((-W, 0, 0), X, 2 * W, 2.646, [(W + E - H - 0.057, W + E + H + 0.057, F, 2.424)] + porch_holes, hearth=())
    back = [(W - opening[1], W - opening[0], F, 2.302)]
    framed_wall((W, D, 0), -X, 2 * W, 2.646, back, hearth=())
    framed_wall((-W, D, 0), -Y, D, 2.646, [west_hole])
    framed_wall((W, 0, 0), Y, D, 2.646, [east_hole], hearth=())
    for y in [0, D]:
        beam((-W - .108, y, 2.737), (W + .108, y, 2.737), .244, .204, wood, 0.505, 0.013)
        for x in [-W, *cols[1:3], W]:
            if abs(x)==W:
                post(x,y,2.66,wall_role='corner',porch_base=True)
            else:
                with part('Vach_dat_va_khung','Cot_am',(x,y,F)) as first:
                    if first:post(x,y,2.66,wall_role='stud')
                    else:block(x,y,.22,.22)
    for x in [-W, W]:
        beam((x, .106, 2.737), (x, D - .106, 2.737), .244, .204, wood, 0.57, 0.009)
    beam((-W - 0.25, -P, 2.334), (W + 0.25, -P, 2.334), 0.158, 0.142, wood, 0.59, 0.014)
    for x in cols:
        # The end posts have handed braces. Only the inner pair is interchangeable.
        if abs(x)>2:
            post(x,-P,2.372,.08,True,porch_base=True)
        else:
            with part('Vach_dat_va_khung','Cot_hien',(x,-P,F)) as first:
                if first:post(x,-P,2.372,.08,True,porch_base=True)
                else:
                    block(x,-P,.22,.22)
                    porch_foot(x,-P)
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
    for x in cols[1:3]:
        with part('Vach_dat_va_khung','Cot_giua',(x,D*.53,F)) as first:
            if first:post(x,D*.53,2.807,.089)
            else:block(x,D*.53,.22,.22)
    group('Lan_can')
    for s in [-1, 1]:
        a = cols[2]
        b = W - 0.11
        for z in [0.506, 1.013]:
            bamboo((s * a, -P, z), (s * b, -P, z), 0.046, 0.73)
        for i in range(13):
            x = s * (a + (i + 0.5) * (b - a) / 13)
            with part('Lan_can','Song_hien',(x,-P,.496)) as first:
                if first:
                    bamboo((x,-P,.496),(x,-P,1.013),.021,.829)
                    for z in [.51,.99]:bind((x,-P,z),Z,.043,2)
        block(s * (a + b) * 0.5, -P, b - a, 0.109)
    group('Phen_ngan')
    for x in cols[1:3]:
        a = D * 0.53
        b = D
        if x>0:
            link('Phen_ngan_phai','Phen_ngan',(2*x,0,0))
            members['Phen_ngan'].append('Phen_ngan_phai')
            block(x,(a+b)*.5,.084,b-a)
            continue
        sheet((x, a, 0.366), Y * (b - a), Z * 1.87, 20, 16, 'weave', 0.61, 0.78, 0.009)
        for z in [0.36, 1.28, 2.23]:
            bamboo((x, a, z), (x, b, z), 0.047, 0.78)
            for y in [a + 0.133, b - 0.133]:
                bind((x, y, z), Y, 0.048)
        for y in [a + 0.08, (a + b) / 2, b - 0.08]:
            bamboo((x, y, 0.36), (x, y, 2.237), 0.03)
        block(x, (a + b) * 0.5, 0.084, b - a)
    group('Vach_dat_va_khung')
    for x, y, d in [(-W - 0.116, 1.426, -Y), (W - 0.53, -0.115, X), (-W + 0.32, -0.115, X)]:
        scar(x, y, 0.62, 0.131, 0.158, d)

def eave_lift(x):
    # A raised, gently splayed apron over the lower connector.
    f=max(0,min(1,(1.53-abs(x-path_x))/1.02))
    return f*f*(3-2*f)

def roof_plane(a, b, c, d, layers, saddle=0):
    a, b, c, d = map(V, (a, b, c, d))
    # Flip the winding of the whole thatch strip, including its outer skin.
    if (b-a).cross(d-a).z < 0:
        a,b,c,d=b,a,d,c
    e = (b - a).normalized()
    up = e.cross(d - a).normalized()
    width = (b - a).length

    def pt(x, t):
        r = a.lerp(b, x).lerp(d.lerp(c, x), t)
        r.z -= 0.055 * sin(t * pi) + 0.032 * sin(pi * x) + 0.008 * sin(17 * r.x + 5 * r.y)
        if saddle:
            r.z+=saddle*eave_lift(r.x)*max(0,1-t)**1.64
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
            wav = 0.116 * sin(x * width * 6 + j) + .056*sin(2.7*x*width+3.4*j) + 0.035 * cos(13 * width * x - 2 * j) + 0.031 * sin(41 * x * width)
            t = min(1.002, (j + wav + h) / layers)
            return pt(x, t) + up * (0.034 + (.093+.012*sin(12*x*width+j*4)) * exp(-max(0, h) * 1.1) + 0.018 * cos(9 * x * width + j) + 0.006 * sin(31 * width * x))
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
                uv.append((off + e.dot(r) * 0.619, 0.154 + 0.48 * m))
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
        path = [pt(x+.007*sin(j*.65+x*32), 0.043 + j * 0.074) + up * 0.141 for j in range(14)]
        tube(path, 0.019, wood, 9, 0.56)
        for j in [1, 5, 10]:
            bind(path[j], path[j + 1] - path[j], 0.022, 2)

def rafters():
    group('Mai_thao_roi')
    w = W + 0.556
    y = D / 2
    h = 4.78
    t = 2.21
    l = (-t, y, h)
    r = (t, y, h)
    a = (-w, -0.31, 2.852)
    b = (w, -0.31, 2.852)
    c = (w, D + 0.54, 2.694)
    d = (-w, D + 0.54, 2.694)
    roof_plane(a, b, r, l, 10)
    roof_plane(c, d, l, r, 10, saddle=.24)
    roof_plane(b, c, r, r, 10)
    roof_plane(d, a, l, l, 10)
    roof_plane((-w + 0.066, -P - 0.49, 2.44), (w - 0.066, -P - 0.49, 2.44), (w - 0.066, -0.036, 2.973), (-w + 0.066, -0.036, 2.973), 6)
    for j, (v, q) in enumerate([(l, r), (a, l), (b, r), (c, r), (d, l)]):
        v = V(v)
        q = V(q)
        axis = (q - v).normalized()
        width = 0.201 if not j else 0.141
        n = ceil((v - q).length / 0.39)
        pts = [v.lerp(q, i / n) + Z * (0.048 - 0.038 * sin(pi * i / n)) for i in range(n + 1)]
        tube(pts,[width*(.943+.023*sin(i*3.7)) for i in range(n+1)],reed,14,.863,cap=False)
        # Irregular interleaved rings of cut straw at the exposed end.
        for end,direction in [(v+Z*.048,-axis),(q+Z*.048,axis)]:
            e1,e2,_=basis(direction)
            for k in range(3):
                rim=[end+direction*(.004*k+.003*sin(7*i))+
                     (e1*cos(i*tau/14)+e2*sin(i*tau/14))*width*(.98-.255*k+.025*sin(5*i+k))
                     for i in range(14)]
                face(rim,reed,[(.5+.41*cos(i*tau/14),.5+.41*sin(i*tau/14)) for i in range(14)],.49+.14*k,direction)
        for sign in [-1, 1]:
            tube([p + sign * Z.cross(axis) * width * 0.73 + Z * width * 0.67 for p in pts], 0.028, wood, 8, 0.78)
        for p in pts:
            ring(p, width*.96, 0.013, dark, 16, axis)
            ring(p + axis * 0.024, width*.96, 0.008, rope, 14, axis)
        if j:
            beam(v - Z * 0.208, q - Z * 0.218, 0.117, 0.149, wood, 0.635, 0.007)
    beam((-t, y, h - 0.253), (t, y, h - 0.253), 0.173, 0.172, wood, 0.57, 0.012)
    for x in [-W, *cols[1:3], W]:
        with part('Mai_thao_roi','Vi_bien' if abs(x)==W else 'Vi_giua',(x,0,2.599)) as first:
            if not first:continue
            apex = h - 0.265 if abs(x) < t or not three else 2.927
            beam((x, 0, 2.599), (x, D, 2.599), 0.151, 0.188, wood, 0.621, 0.011)
            beam((x, -P, 2.294), (x, 0, 2.751), 0.105, 0.137, wood, 0.611, 0.01)
            rod((x, y, 2.578), (x, y, apex), 0.081, wood, 14, 0.625)
            for end in [0, D]:
                beam((x, end, 2.621), (x, y, apex), 0.134, 0.139, wood, 0.672, 0.012)
                if apex > 3.4:
                    beam((x, 0.476 * end + 0.524 * y, 2.64), (x, y, 3.562), 0.088, 0.092, wood, 0.65, 0.007)
                    if end==0:bind((x, y, 3.53), Z, 0.079)
                if abs(x)<t:
                    bind((x, .206 if end==0 else D-.239, 2.596), Y, 0.113)
    # Close the raised eave above the wall plate with a woven transom.
    apron(D,2.82,2.947,.18)
    for s in [-1, 1]:
        beam((s * W, y, 2.794), (s * t, y, h - 0.266), 0.158, 0.136, wood, 0.641, 0.008)

def ancestral():
    group('Tu_tho')
    y = D - 0.584
    z = F + 1.077
    walnut = 'wood:a35d37'
    for s in [-1, 1]:
        for t in [-1, 1]:
            p = V((s * 0.866, y + t * 0.28, F))
            lathe(p, [(0.067, 0), (0.078, 0.021), (0.064, 0.068), (0.046, 0.086), (0.059, 0.158)], walnut, 16)
            box(p.x, p.y, F + 0.573, 0.101, 0.105, 0.854, walnut, 0.813, 0.009)
    box(0, y, F + 0.553, 1.786, 0.593, 0.768, walnut, 0.482, 0.012)
    for dx, h0, w0, d0 in [(0, 0.154, 1.917, 0.698), (0, 0.219, 1.849, 0.682), (0, 0.919, 1.884, 0.706), (0, 0.988, 1.961, 0.766), (0, 1.051, 2.018, 0.819)]:
        box(dx, y, F + h0, w0, d0, 0.052, walnut, 0.75, 0.01)
        box(dx, y - d0 / 2, F + h0, 0.997 * w0, 0.008, 0.008, 'metal:c99643', 0.86)
    for i in [-1, 0, 1]:
        x = i * 0.561
        for k, (w0, h0, l) in enumerate([(0.54, 0.651, 0.94), (0.479, 0.566, 0.57), (0.406, 0.499, 1)]):
            box(x, y - 0.309 - k * 0.022, F + 0.564, w0, 0.041, h0, walnut, l, 0.012)
        for j in range(8):
            a = j * pi / 4
            p = V((x, y - 0.379, F + 0.562))
            v = X * cos(a) + Z * sin(a)
            tube([p, p + v * 0.063, p + v * 0.124], [0.004, 0.021, 0.004], 'metal:bb8031', 7, 0.79)
        ring((x, y - 0.391, F + 0.565), 0.142, 0.004, 'metal:be8b44', 28, Y)
        ring((x, y - 0.39, F + 0.754), 0.031, 0.006, 'metal:e4ad5d', 22, Y)
        rod((x, y - 0.369, F + 0.781), (x, y - 0.396, F + 0.781), 0.01, bronze)
    block(0, y, 2.02, 0.82)
    group('Hoanh_phi')
    box(0, D - 0.151, 2.205, 1.837, 0.092, 0.492, walnut, 0.549, 0.012)
    for j in [-1, 1]:
        box(0, D - 0.215, 2.205 + j * 0.221, 1.835, 0.049, 0.058, walnut, 1, 0.007)
        box(j * 0.884, D - 0.215, 2.205, 0.063, 0.049, 0.408, walnut, 1, 0.007)
    for i in range(3):
        x = (i - 1) * 0.571
        for j in range(12):
            a = j * pi / 6
            p = V((x, D - 0.201, 2.205))
            v = X * cos(a) + Z * sin(a)
            tube([p, p + v * 0.086, p + v * 0.16], [0.008, 0.019, 0.001], 'metal:c99846', 7)
        ring((x, D - 0.225, 2.205), 0.053, 0.011, 'metal:dcb566', 25, Y)
    group('Do_tho')
    for s in [-1, 1]:
        x = s * 0.732
        with part('Do_tho','Chan_nen',(x,y+.064,z)) as first:
            if first:
                lathe((x, y + 0.064, z), [(0.096, 0), (0.098, 0.021), (0.052, 0.068), (0.024, 0.116), (0.038, 0.132), (0.021, 0.171), (0.024, 0.26), (0.063, 0.294), (0.085, 0.302), (0.082, 0.316), (0.041, 0.314), (0.036, 0.332)], 'metal:c89445', 32)
                rod((x, y + 0.064, z + 0.315), (x, y + 0.064, z + 0.506), 0.028, 'b5351b', 20)
                rod((x, y + 0.064, z + 0.504), (x, y + 0.064, z + 0.519), 0.002, dark)
        with part('Do_tho','Binh_tho',(s*.439,y+.17,z)) as first:
            if first:
                lathe((s * 0.439, y + 0.17, z), [(0.06, 0), (0.061, 0.024), (0.093, 0.113), (0.075, 0.168), (0.034, 0.209), (0.031, 0.292), (0.047, 0.304), (0.037, 0.313), (0.026, 0.304), (0.026, 0.258)], 'glaze:537578', 32)
                for k in [0.022, 0.301]:
                    ring((s * 0.439, y + 0.17, z + k), 0.062 if k < 0.1 else 0.044, 0.003, 'metal:c79743', 32)
    lathe((0, y, z), [(0.114, 0), (0.124, 0.023), (0.1, 0.049), (0.145, 0.088), (0.148, 0.169), (0.159, 0.183), (0.158, 0.197), (0.139, 0.2), (0.133, 0.17), (0.124, 0.127)], 'glaze:638e78', 40)
    for k, r in [(0.016, 0.124), (0.07, 0.129), (0.164, 0.148), (0.198, 0.151)]:
        ring((0, y, z + k), r, 0.004, 'metal:b78038', 36)
    rod((0, y, z + 0.132), (0, y, z + 0.167), 0.134, 'grit', 32, 0.599)
    for i in [-1, 0, 1]:
        p = V((0.025 * i, y, z + 0.155))
        q = p + Z * 0.385 + X * (0.024 * i)
        rod(p, q, 0.003, 'bc3b21', 8)
        rod(q, q + Z * 0.019, 0.003, '51504c', 8)
    for i in [-1, 0, 1]:
        with part('Do_tho','Chen_tho',(i*.169,y-.287,z)) as first:
            if not first:continue
            bowl(i * 0.169, y - 0.287, z, 0.818)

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
    state = rng.getstate()
    stove()
    rng.setstate(state)
    yard()
    source = groups
    groups, anchors, bounds = scene

    def place(keys, dx=0, dy=0, angle=0, suffix='', dz=0):
        rot = Matrix.Rotation(angle, 3, 'Z')
        delta = V((dx, dy, dz))
        for name in keys.split():
            key = name + suffix
            if suffix and name in groups:
                ref=next(iter(groups[name].values()))[0][0]
                link(key,name,rot@next(iter(source[name].values()))[0][0]+delta-ref)
                continue
            group(key)
            for m, (points, tri, normals, colors, uv) in source[name].items():
                cur[m] = [[rot @ v + delta for v in points], tri, [rot @ v for v in normals], colors, uv]

    def obstacle(names):
        p = np.asarray([placed_vertex(name,v) for name in names.split() for primitive in groups[name].values() for v in primitive[0]])
        lo, hi = (p.min(0), p.max(0))
        bounds.append([*lo[:2], *hi[:2], 0])
    tx, ty = (-1.847, 1.014)
    place('Ban_tra Ghe_ngoai Ghe_trong Dia_oi Chieu_tra ' + tea, tx, ty)
    for k in ['Ban_tra', 'Ghe_ngoai', 'Ghe_trong']:
        obstacle(k)
    beds = bedset + ' Man_tuyn'
    place(beds, -0.991, 0.636)
    place(beds, 5.35, 0.636, suffix='_dong')
    # A 1.20 m single bed. Keep the wall edge and all bedding aligned
    # using one world-space transform, without duplicating the west meshes.
    for item in beds.split():
        k=item+'_dong'
        width_scale=.745
        linked_scales[k]=V((width_scale,1,1))
        anchors[k].x=4.23+(anchors[k].x-4.23)*width_scale
    place('Dem_ngoi Ruong_ao', -0.991, 0.387)
    place('Khan_treo', -1.27, 0)
    place(armoire, 1.141+shift, 6.75)
    obstacle('Giuong_chieu_dong')
    ancestral()
    for k in ['Giuong_chieu', 'Ruong_ao', 'Chan_bat']:
        obstacle(k)
    place('Choi', 1.30, -.04)
    place('Den_dau Den_dau_moc', 0.591, 1.604 - P)
    for pts, *_ in groups['Den_dau_moc'].values():
        for point in pts:
            if point.z > 2.25:
                point.z += 0.023
    place('Non_la', cols[0] + 3.039, 1.604 - P)
    place('Hanh_tim', cols[1] + 0.911, 1.604 - P)
    place('Bap_kho', 3.724, 1.604 - P)
    place('Guoc_moc', E - 0.24, 1.604 - P)
    place('Nia_tre', 0, D - 4.41)
    place('Lu_nuoc Gao_dua', .464, -.262)
    place('Chum_nho', 1.082, 0.108)
    place('Sap_tre Thung_bi', -1.16, 0.186)
    place('Gio_ca', -0.43, 0.522)
    place('Chau_phai Chau_phai_gom', -0.125, 0.532)
    place('Chau_trai Chau_trai_gom', 0.004, 0.257)
    for k in ['Sap_tre', 'Chum_nho', 'Lu_nuoc', 'Gio_ca', 'Chau_phai', 'Chau_trai']:
        obstacle(k)
    edge = W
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
    kitchen_tools(place, obstacle)
    wash_items()

def shelter():
    edge=W
    group('Che_cui')
    for y in [2.056, 3.032]:
        beam((edge + 0.1, y, 0.875), (edge + 1.21, y, 0.719), 0.054, 0.076, wood, 0.592, 0.006)
        beam((edge + 0.1, y, 0.325), (edge + 0.898, y, 0.777), 0.047, 0.049, wood, 0.61, 0.004)
    for j in range(11):
        y = 1.982 + j * 0.113
        beam((edge + 0.115, y, 0.926), (edge + 1.225, y, 0.772), 0.108, 0.039, wood, 0.613 + 0.08 * sin(2 * j), 0.006)

# Apertures follow the outside view, from the observer's left jamb.
# Each cutout, frame and shutter pair uses the same local wall interval.
def centered(lo,hi,width,sill,head):
    mid=(lo+hi)/2
    return (mid-width/2,mid+width/2,sill,head)

# Leave room for the fully folded entrance doors beside the two front bays.
porch_holes=[centered(0,W+cols[1],.84,1.126,2.142),
             centered(W+cols[2],2*W,.84,1.126,2.142)]
west_hole=centered(0,D,1.284,1.105,2.045)
east_hole=centered(0,D,1.18,1.186,2.124)
cook_front=centered(0,opening[0]-left,1.04,1.243,2.084)
cook_side=centered(0,rear-front,1.25,1.133,2.103)

def aperture_spec(x,y,axis,hole):
    a,b,sill,head=hole
    return (V((x,y,sill))+axis*a,axis,b-a,head)

bay_windows=[aperture_spec(-W,0,X,h) for h in porch_holes]+[
    aperture_spec(-W,D,-Y,west_hole),aperture_spec(W,0,Y,east_hole),
    aperture_spec(left,front,X,cook_front),aperture_spec(right,front,Y,cook_side)]
footings=[((-W,0),(-H-.04,0)),((H+.04,0),(W,0)),((-W,0),(-W,D)),((W,0),(W,D)),
          ((-W,D),(opening[0],D)),((opening[1],D),(W,D)),
          ((left,front),(opening[0],front)),((opening[1],front),(right,front)),
          ((left,front),(left,rear)),((right,front),(right,rear)),((left,rear),(right,rear))]

def prepare():
    global boundary
    masonry()
    frame()
    doors()
    rafters()
    passage()
    cookhouse()
    shelter()
    washroom()
    exec(compile((shared / 'joinery.py').read_text(), str(shared / 'joinery.py'), 'exec'), globals())
    split_windows()
    boundary = len(bounds)
    structure = dict(groups)
    if not os.getenv('PROPS_ONLY'):
        export(shell_path, structure, structure, 'shell-plan.json')
    furnish()
    link_contents()
    export(props_path, {k: v for k, v in groups.items() if k not in structure}, groups, 'plan.json')
    catalog[0].extend([selection('Gian thờ', 'Tu_tho Do_tho Hoanh_phi', -18), selection('Tủ thờ', 'Tu_tho'), selection('Bộ đồ thờ', 'Do_tho', -11), selection('Bảng chạm hoa', 'Hoanh_phi', 8), selection('Giường gian đông', ' '.join((k + '_dong' for k in (bedset + ' Man_tuyn').split())), -36)])
    for _,keys,_ in catalog[1]:
        if 'Vach_dat_va_khung' in keys:keys.extend(foot_instances)
    catalog[1].append(selection('Chân cột đá',next(iter(foot_instances)),35))
    catalog[1].append(selection('Lan can hiên', 'Lan_can'))
    catalog[1].append(selection('Mái che củi', 'Che_cui', 57))
    for idx in range(1,len(bay_windows)+1):
        for key in members[f'Khung_so_{idx}']:
            members['Vach_dat_va_khung' if idx<=4 else 'Vach_bep_sau'].append(key)
    for name, parts, _ in sum(catalog, []):
        parts.extend(extra for key in list(parts) for extra in members.get(key,()))
        assert all((k in groups or k in foot_instances for k in parts)), name

def save_plan():
    for _,keys,_ in sum(catalog,[]):
        for k,indices in [('Vach_dat_va_khung',range(1,5)),('Vach_bep_sau',range(5,len(bay_windows)+1))]:
            if k in keys:keys.extend(f'Chop_{i}_{side}' for i in indices for side in 'LR')
    plan = json.loads((studio / 'plan.json').read_text())
    plan['related']={k:v for k,v in members.items() if k.startswith(('Bat_','Chen_','Chau_','Den_'))}
    plan.update(catalog=catalog, center=[0, 1.29, 2.05], span=13.49)
    plan.update(center=[0, 4.52, 2.08], span=18.8, connection=dict(yard=[-W,D,W,front],bath=[bath_left,front,bath_right,rear], kitchen=[left, front, right, rear]), extraRoofs=['Mai_bep', 'Mai_loi', 'Mai_tam']+[key for roof in ('Mai_thao_roi','Mai_bep','Mai_tam') for key in members[roof]])
    (studio / 'layout.json').write_text(json.dumps(plan, ensure_ascii=False, separators=(',', ':')))
if os.getenv('BUILD','1')=='1':
    prepare()
    save_plan()
if os.getenv('SAVE','1')=='1' or os.getenv('RENDER','1')=='1':load_house()
if os.getenv('RENDER','1')=='1':
    exec((root/'photos.py').read_text())
    render_views()
