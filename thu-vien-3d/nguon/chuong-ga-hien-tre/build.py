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
    col=pick(['wood:bb9654','wood:c59f54','wood:9a884c','wood:b69053'])
    tube([p,p.lerp(q,.46),q],[r,r*.96,.91*r],col,9)
    s=u(.082,.237)
    while s<(q-p).length-.015:
        c=p+s*v
        rod(c-v*.005,c+v*.006,r*1.069,'wood:c9ad66',10,.94)
        ring(c+v*.006,r,.00165,'756136',9,v)
        s+=u(.22,.34)

# Front faces -Y. The shed roof drains away from the entrance.
def head(y):return 1.51-.285*y
def frame():
    group('Coc_tre')
    for x in [-1.6,-.52,.52,1.6]:
        for y in [-1,1]:
            cane((x,y,0),(x,y,head(y)),.049)
            for z in [.335,head(y)-.114]:bind((x,y,z),Z,.05,4)
        cane((x,-1.08,head(-1.08)),(x,1.08,head(1.08)),.035)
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
        cane((x,-1,.39),(x,-1,1.77),.026)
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
            surface(row,pick(['997239','b18c4a','ba994e','967643']),lights=u(.71,1))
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
def thatch():
    group('Mai_la')
    def base(x,t):
        y=1.27-2.54*t
        return V((x,y,head(y)+.124-.019*sin(pi*t)+.011*sin(7*x+t)))
    n=V((0,.285,1)).normalized()
    for i in range(-7,8):
        x=i*.258
        cane(base(x,0)-n*.102,base(x,1)-n*.102,.023)
    for j in range(11):
        t=.018+j*.096
        cane(base(-1.9,t)-n*.056,base(1.9,t)-n*.056,.018)
    surface([[base(i*.19,j/8)-n*.032 for i in range(-10,11)] for j in range(9)],'straw',lights=.61,rev=True)
    for j in range(10):
        shade=u(.84,1.03);phase=u(0,3.14)
        def straw(x,t):
            drift=.13*cos(x*5+j)+.11*cos(x*16+phase)+.024*sin(41*x+j)+.055*cos(90*x+phase)
            f=(j+t+drift)/10
            return base(x,f)+n*(.014+.072*exp(-1.32*max(t,0))+.008*cos(13*x+phase)+.004*sin(51*x+j))
        rows=[];uv=[];ls=[]
        for t,l in [(-.029,.51),(.037,.98),(.432,1),(1.34,.84)]:
            row=[]
            for i in range(141):
                x=(i-70)*.0272
                q=straw(x,t)
                if t<0:q-=n*(.118 if j==0 else .058)
                row.append(q);ls.append(l*shade*u(.86,1.06));uv.append((x*.72+phase,.19+t*.29))
            rows.append(row)
        surface(rows,'straw',uv,ls,True)
        for i in [0,-1]:face([r[i] for r in rows],aged)
        for i in range(346 if j else 580):
            x=u(-1.895,1.895);dx=u(-.012,.012);w=u(.001,.006)
            q=straw(x,.029)+n*u(-.026,.002)
            a=straw(x+dx,.47)+n*.004
            b=q+V((dx,u(.005,.055),-u(.012,.075 if j==0 else .047)))
            surface([[a-X*w,a+X*w],[q-X*w,q+X*w],[b-X*w*.24,b+X*w*.24]],pick(['946331','cb9751','d4a665','a37346','886438','dcbb7c']),lights=shade)

    # Fold the exposed straw over a bamboo rail on the uphill edge.
    def lip(x):
        return base(x,1.03)+n*(.045+.008*cos(x*22))
    tube([lip(i*.0475) for i in range(-40,41)],.066,'straw',13)
    for i in range(760):
        x=u(-1.896,1.896)
        w=u(.001,.005)
        q=lip(x)
        ends=[q+Y*.145+Z*.02,q+Z*u(.058,.079),q-Y*u(.063,.086),q-Y*u(.061,.094)-Z*u(.033,.096)+X*u(-.018,.018)]
        surface([[p-X*w,p+X*w] for p in ends],pick(['997539','d5b372','b69859','bb985a','e5c98c']))
    cane(lip(-1.92)-Y*.073,lip(1.92)-Y*.073,.014)
    for i in range(-8,9):
        for dx in [-.006,.006]:
            ring(lip(i*.23)+X*dx,.083,.004,'855629',17,X)
    for x in [-1.874,1.874]:
        cane(base(x,0)-n*.023,base(x,1)-n*.023,.029)
    for t in [.091,.903]:
        tube([base(i*.19,t)+n*.081 for i in range(-10,11)],.017,'wood:b09057',9)
        for x in [-1.806,-.774,0,.774,1.806]:
            q=base(x,t)
            for dx in [-.006,.006]:
                tube([q+X*dx+X*.029*cos(a)+n*(.124*sin(a)-.012) for a in np.linspace(0,tau,23)],.004,'855b31',5)
frame();bedding();feed();thatch()
for key,obj in groups.items():
    for mat,(points,tris,ns,col,uv) in obj.items():
        assert len(points)==len(ns)==len(col)==len(uv),(key,mat)
        assert max(max(t) for t in tris)<len(points)
export()
load_house()
# Moving parts use the same pivots and Euler axes as the viewer.
bpy.data.objects['Cua_phen'].rotation_mode='XYZ'
bpy.ops.wm.save_as_mainfile(filepath=str(out/(slug+'.blend')),compress=True)
