"""A small timber and split-bamboo henhouse. Blender 4.3, metres, Z up, front at -Y."""
from pathlib import Path
here=Path(__file__).resolve().parent
for file in ['house.py','export.py']:
    f=here.parent/'hien-tre'/file
    exec(compile(f.read_text(),str(f),'exec'))
slug='chuong-ga-hien-tre'
rng.seed(38629)
def cane(p,q,r=.023):
    p=V(p);q=V(q)
    v=(q-p).normalized()
    col=pick(['split:c9d6e7','split:bcc8c7','split:bfcbc1','split:d6e1e8'])
    tube([p,p.lerp(q,.46),q],[r,r*.96,.91*r],col,9)
    s=u(.082,.237)
    while s<(q-p).length-.015:
        c=p+s*v
        rod(c-v*.005,c+v*.006,r*1.069,'split:dce2db',10,.94)
        ring(c+v*.006,r,.00165,'806b4b',9,v)
        s+=u(.22,.34)

# Front faces -Y. The ridge runs along X.
def head(y):return 2.126-.696*abs(y)
def frame():
    group('Coc_tre')
    for x in [-1.6,-.52,.52,1.6]:
        for y in [-1,1]:
            cane((x,y,0),(x,y,head(y)),.049)
            for z in [.335,head(y)-.114]:bind((x,y,z),Z,.05,4)
        cane((x,-1.06,.337),(x,1.06,.337),.042)
    for y in [-1,1]:
        cane((-1.71,y,head(y)-.045),(1.71,y,head(y)-.045),.04)
    group('San_nua')
    for y in [-.963,-.49,0,.49,.963]:
        cane((-1.64,y,.4),(1.64,y,.4),.037)
    for i in range(-30,31):
        box(i*.051,0,.449,.047,1.99,.024,pick(['wood:ae8545','wood:c3a063','wood:976e3d']),u(.72,1),.004)
    group('Vach_nan')
    for x in [-.247,.247]:
        cane((x,-1,.39),(x,-1,head(-1)-.026),.026)
    for y in [-1,1]:
        for x1,x2,z0 in ([(-1.6,-.247,.416),(-.247,.247,1.05),(.247,1.6,.416)] if y<0 else [(-1.6,1.6,.416)]):
            for z in [z0+.04,head(y)-.16]:
                cane((x1,y,z),(x2,y,z),.021)
            count=round((x2-x1)/.058)
            for i in range(count):
                x=x1+(i+.5)*(x2-x1)/count
                cane((x,y*1.033,z0),(x+u(-.009,.009),y*1.033,head(y)-u(.042,.08)),u(.012,.016))
    for x in [-1.6,1.6]:
        for i in range(34):
            y=(i-16.5)*.058
            cane((x,y,.414),(x+u(-.01,.01),y,head(y)-.014),u(.012,.016))
        for z in [.505,1.06]:
            cane((x*1.021,-1.06,z),(x*1.021,1.06,z),.023)
            for y in [-.972,.972]:bind((x*1.021,y-.012,z),Y,.023,3)
    for start,side,normal,count in [(V((-1.595,1.032,0)),X,Y,55),(V((1.6,-.986,0)),Y,X,34),(V((-1.6,-.986,0)),Y,-X,34)]:
        for i in range(14):
            row=[]
            for j in range(-1,count+1):
                q=start+side*((j+.5)*.058)+normal*(.022*(-1)**(j+i))+Z*(.497+.032*i+u(-.002,.002))
                row.append([q-Z*.015,q+Z*.015])
            surface(row,pick(['a38963','bc9f70','c5ad84','978262']),lights=u(.71,1))
    group('Cau_dau')
    for y,z in [(.035,.716),(.46,.908)]:
        for x in [-1.39,.78]:
            cane((x,y,.46),(x,y,z),.028)
            cane((x,y-.175,.487),(x,y+.175,.487),.024)
            cane((x,y-.148,.49),(x,y,z-.045),.014)
        cane((-1.5,y,z),(.894,y,z),.026)
        for x in [-1.39,.78]:bind((x-.017,y,z),X,.027,3)
    group('Cua_phen',(-.247,-1.096,.49))
    for i in range(10):
        x=-.247+.055*i
        cane((x,-1.096,.502),(x+u(-.003,.003),-1.096,u(1.066,1.087)),.014)
    for z in [.554,1.002]:
        cane((-.269,-1.122,z),(.27,-1.122,z),.015)
        for x in [-.227,.224]:bind((x-.012,-1.122,z),X,.015,2)
    cane((-.22,-1.122,.57),(.215,-1.122,.986),.012)
    group('Lat_buoc')
    for z in [.554,1.002]:
        for dz in [-.008,0,.008]:
            tube([V((-.247+.033*cos(a),-1.048+.076*sin(a),z+dz)) for a in np.linspace(0,tau,19)],.004,'96682f',6)
    group('Thang_ga')
    a=V((0,-2.13,.023));b=V((0,-.996,.44))
    for i in range(-3,4):
        off=X*i*.049
        cane(a+off,b+off,.022)
    for i in range(9):
        q=a.lerp(b,.035+i*.111)+Z*.03
        cane(q-X*.198,q+X*.198,.013)
        for side in [-1,1]:
            for dx in [-.005,.005]:
                ring(q+X*(side*.146+dx)-Z*.017,.035,.003,'88542f',11,X)
    # Seat each bamboo rail on the ground without moving its upper end.
    for pts,*_ in groups['Thang_ga'].values():
        for p in pts:
            if p.y < -2.09 and p.z < .015:
                p.z=0
    group('Ngan_o')
    for y in [-.66,-.16,.34,.84]:
        for i in range(7):
            cane((.994,y,.478+i*.039),(1.558,y,.478+i*.039),.019)
        for x in [1.02,1.53]:cane((x,y,.46),(x,y,.78),.022)
    for y in [-.41,.09,.59]:nest(1.286,y)
def nest(x,y):
    group('O_rom')
    basket(x,y,.464,.186,.104)
    lathe((x,y,.496),[(.137,0),(.168,.046),(.143,.061),(.089,.034),(.011,.031)],'straw',23)
    # Irregular tangential wisps around a depressed centre.
    for i in range(206):
        a=u(0,tau);v=radial(a);w=Z.cross(v)
        r=u(.029,.169)
        q=V((x,y,.53+.038*(r/.16)**2+u(-.005,.014)))+r*v
        l=u(.029,.10)
        tone=pick(['926033','d7ab58','f5cd7c','c5954c','f1d88d'])
        surface([[q+w*t*l+v*(s*.0026-.012*t*t)+Z*(.008*t*t+.003*s) for s in [-1,1]] for t in [-1,0,1]],tone)
    group('Trung_ga')
    for i in range(3):
        a=i*2.17
        p=V((x,y,.559))+radial(a)*(.053 if i<3 else 0)
        d=(Z*u(.02,.52)+radial(a+.78)).normalized()
        lathe(p,[(.021*(1-.135*cos(t))*sin(t),-.03*cos(t)) for t in np.linspace(.018,pi-.018,14)],pick(['f7e9ce','ffefdb','d49961','f0c59b']),17,d)

def bedding():
    group('Rom_vun')
    for i in range(240):
        p=V((u(-1.5,1.4),u(-.914,.88),.463+u(0,.004)))
        a=radial(u(0,tau))
        face([p,p+Z.cross(a)*.004,p+a*u(.04,.09)+Z*.004],pick(['bf9247','80552d','d6ae57']))
def feed():
    group('Bat_sanh')
    for x,r in [(.657,.131),(1.05,.107)]:
        lathe((x,-1.445,0),[(.01,0),(.56*r,0),(.6*r,.014),(.86*r,.044),(r,.087),(r,.095),(.93*r,.097),(.76*r,.05),(.5*r,.025),(.01,.025)],'wood:ae5431',28)
        ring((x,-1.445,.088),r,.004,'a25933',32)
        if x>.85:
            lathe((x,-1.445,.074),[(.78*r,-.014),(.862*r,0)],'89aaa3',32)
        else:
            lathe((x,-1.445,.055),[(.101,0),(.001,.012)],'b38540',26,cap=False)
            for i in range(360):
                v=radial(u(0,tau));d=u(0,.10)
                q=V((x,-1.445,.069-d*.12))+v*d
                rod(q,q+radial(u(0,tau))*.009,.0026,pick(['c09a53','edc978','936936']),5)

def house_roof():
    # Use the actual Hien tre main roof, including trusses and ridge lashings.
    # Fit the house's 6.20 x 4.41 m wall plate to our 3.20 x 2.00 m posts.
    roof(with_porch=False)
    parts=groups.pop('Mai_thao_roi')
    del anchors['Mai_thao_roi']
    sx,sy,sz=1.6/W,2/D,.408
    for points,tri,normals,colors,uv in parts.values():
        points[:]=[V((p.x*sx,(p.y-D/2)*sy,1.43+(p.z-2.584)*sz)) for p in points]
        normals[:]=[V((n.x/sx,n.y/sy,n.z/sz)).normalized() for n in normals]
    groups['Mai_la']=parts
    anchors['Mai_la']=V((0,0,0))

def latch():
    # Pin through the timber backplate, with a small round shoulder and cap.
    group('Khoa_cua')
    box(.352,-1.075,.817,.126,.101,.103,'wood:b99a74',.98,.008)
    lathe((.334,-1.115,.817),[(.032,0),(.032,.034),(.025,.044)],'805634',10,-Y)
    lathe((.334,-1.12,.817),[(.012,0),(.012,.078),(.019,.08),(.019,.087),(.013,.091)],'584932',10,-Y)
    for z in [.555,1.002]:bind((.247,-1,z),Z,.026,3)
    group('Chot',(.334,-1.179,.817))
    box(.256,-1.179,.817,.241,.032,.042,'wood:d2b68f',1.1,.007)
    for x in [.152,.163]:ring((x,-1.179,.817),.026,.004,'946331',12,X)

if Path(__file__).name=="build.py":
    frame();bedding();feed();house_roof();latch()
    for key,obj in groups.items():
        for mat,(points,tris,ns,col,uv) in obj.items():
            assert len(points)==len(ns)==len(col)==len(uv),(key,mat)
            assert max(max(t) for t in tris)<len(points)
    export()
    load_house()
    # Moving parts use the same pivots and Euler axes as the viewer.
    bpy.data.objects['Cua_phen'].rotation_mode='XYZ'
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(slug+'.blend')),compress=True)
