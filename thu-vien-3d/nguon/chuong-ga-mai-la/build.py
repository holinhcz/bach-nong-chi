"""A small timber and split-bamboo henhouse. Blender 4.3, metres, Z up, front at -Y."""
from pathlib import Path
here=Path(__file__).resolve().parent
for file in ['house.py','export.py']:
    f=here.parent/'hien-tre'/file
    exec(compile(f.read_text(),str(f),'exec'))
slug='chuong-ga-mai-la'
rng.seed(38629)
W=1.05;D=.65;F=.51
honey='wood:e8b16c';barn='wood:b76640';oak='wood:c78f62'
nut='wood:8e5c3f';eb='wood:795239';nail='metal:514337';band='metal:766246'
def pin(p,v=-Y,r=.008):
    p=V(p);rod(p-v*.012,p+v*.004,r,nail,9)
def cane(p,q,r=.023):
    p=V(p);q=V(q)
    v=(q-p).normalized()
    col=pick(['wood:ddbb6e','wood:e8c884','wood:cfa75a','wood:c3a65b'])
    tube([p,p.lerp(q,.46),q],[r,r*.96,.91*r],col,9)
    s=u(.082,.237)
    while s<(q-p).length-.015:
        c=p+s*v
        rod(c-v*.005,c+v*.006,r*1.069,'wood:c9ad66',10,.94)
        ring(c+v*.006,r,.00165,'756136',9,v)
        s+=u(.22,.34)
def stone(x,y,z,r,h):
    a=u(0,1)
    t=[(a+j*tau/9,u(.91,1.1)) for j in range(9)]
    rows=[]
    for size,dz in [(.87,0),(1,.016),(.91,h-.009),(.76,h)]:
        row=[V((x+cos(b)*f*r*size,y+sin(b)*r*f*size,z+dz)) for b,f in t]
        rows.append(row+row[:1])
    surface(rows,'grit',lights=.71);face(rows[-1][:-1],'grit',light=.81);face(rows[0][-2::-1],'grit',light=.51)
def timber():
    group('Chan_ke')
    for x in [-W,0,W]:
        for y in [-D,D]:
            stone(x,y,0,.128,.077)
            box(x,y,.226,.107,.107,.306,nut,.97,.008)
    group('San_van')
    for y in [-D,D]:
        box(0,y,.413,2.27,.094,.119,oak,.78,.009)
        for x in [-W,0,W]:
            for z in [.394,.439]:pin((x,y+copysign(.048,y),z),Y*(1 if y>0 else -1))
    for x in [-1.05,-.525,0,.525,1.05]:box(x,0,.428,.079,1.224,.091,nut,.94,.004)
    for j in range(18):
        x=(j-8.5)*.122
        box(x,0,.491,.119,1.395,.038,wood,u(.62,.97),.003)
        for s in [-1,1]:pin((x,s*.622,.51),Z,.0048)
    group('Cot_va_giang')
    for s in [-1,1]:
        for t in [-1,1]:
            x=W*s;y=D*t
            box(x,y,1.024,.081,.081,1.033,oak,.92,.006)
            beam((x,y,.138),(x-s*.278,y,.392),.048,.056,oak,.86,.004)
            beam((x,y,.138),(x,y-t*.248,.404),.048,.056,oak,.86,.004)
            beam((x,y,1.277),(x-s*.19,y,1.505),.039,.053,oak,.88,.004)
            bind((x,y,1.41),Z,.052,4)
            for z in [.575,1.128,1.502]:pin((x,y+t*.041,z),t*Y)
        for z in [.555,1.124,1.515]:
            box(0,s*D,z,2.146,.066,.062,oak,.93,.005)
            box(s*W,0,z,.061,1.293,.062,oak,.92,.004)
        for j in range(31):
            x=(j-15)*.065
            cane((x,s*.648,1.144),(x,s*.648,1.493),.012)
        for j in range(19):
            y=(j-9)*.064
            cane((s*W,y,1.14),(s*W,y,1.505),.012)
        for y in [-.466,.466]:
            box(s*W,y,.821,.061,.056,.615,oak,.93,.004)
        for j in range(19):
            y=(j-9)*.066
            cane((s*W,y,1.532),(s*W,y,1.984-abs(y)*.681),.016)
        box(s*W,0,1.757,.05,.049,.493,barn,.94,.005)
        for t in [-1,1]:
            beam((s*W,.653*t,1.522),(s*W,0,1.99),.057,.062,oak,1,.004)
    # Solid back catches draughts and is braced across the posts.
    group('Vach_hau')
    for j in range(17):box(.118*(j-8),.641,.838,.116,.028,.55,wood,u(.61,.89),.003)
    for s in [-1,1]:
        beam((s, .677,1.087),(0,.677,.577),.033,.059,barn,1,.004)
    box(0,.666,.84,.05,.05,.58,oak,.96,.004)
    for x in [-.864,-.296,.357]:box(x,-.65,.833,.05,.063,.598,oak,.96,.003)
    # The low sill retains the bedding at the sliding entrance.
def weave_panel(o,horiz,w,h):
    # Flat rattan strips bend alternately over and under the warp.
    normal=horiz.cross(Z)
    for axis,l,perp,m,s in [(horiz,w,Z,h,1),(Z,h,horiz,w,-1)]:
        count=round(m/.036);steps=round(l/.036)
        for i in range(count):
            q=o+perp*(m*(i+.5)/count)
            row=[]
            for j in range(-1,steps+1):
                t=max(0,min(1,(j+.5)/steps))
                p=q+axis*l*t+normal*(.0053*s*(-1)**(i+j))
                row.append([p+perp*d*.482*m/count for d in [-1,1]])
            surface(row,pick(['cc9e57','cba05f','d2ac76','b38a51','c59a5a']),lights=u(.86,1))
            for edge in [.085,.31,.88]:
                tone=pick(['a67743','e6c887','bb914a'])
                surface([[a.lerp(b,edge+delta)+normal*.0008 for delta in [-.012,.012]] for a,b in row],tone)
def walls():
    group('Phen_dan')
    for x0,x1 in [(-1.02,-.88),(-.28,.34),(.38,1.02)]:weave_panel(V((x0,-D,.571)),X,x1-x0,.539)
    for s in [-1,1]:
        for y0,y1 in [(-.631,-.48),(.48,.631)]+([(-.446,.446)] if s<0 else []):
            weave_panel(V((W*s,y0,.57)),Y,y1-y0,.53)
    group('Ray_go')
    for z in [.545,1.127]:
        box(-.267,-.722,z,1.291,.078,.037,nut,1,.004)
        box(-.267,-.775,z+.018*(1 if z<1 else -1),1.288,.021,.065,oak,.92,.005)
        for j in range(7):pin((-.855+j*.197,-.788,z),r=.006)
    for x in [-.916,.354]:box(x,-.739,.836,.027,.044,.56,nut,1,.003)
    group('Cua_truot',(0,-.732,.84))
    for j in range(6):box(.016+(j-2.5)*.104,-.719,.836,.102,.027,.533,barn,u(.78,1.06),.004)
    for z in [.637,1.035]:
        box(.016,-.746,z,.606,.026,.064,oak,1,.005)
        for j in range(6):pin((.016+(j-2.5)*.103,-.759,z),r=.005)
    beam((-.23,-.745,.668),(.259,-.745,1.005),.025,.055,oak,1,.003)
    tube([(-.209,-.73,.783),(-.209,-.803,.795),(-.209,-.803,.894),(-.209,-.731,.906)],.009,band,9)
    for z in [.783,.906]:box(-.209,-.735,z,.051,.009,.041,nail,1,.005)
    group('Nap_o_de',(1.119,0,.565))
    for j in range(8):
        y=(j-3.5)*.106
        box(1.059,y,.835,.034,.103,.494,wood,u(.61,.88),.004)
    for y in [-.318,.318]:
        box(1.089,y,.835,.027,.065,.491,oak,1,.005)
        box(1.109,y,.658,.015,.047,.181,nail,.96,.005)
        for z in [.607,.713,.996]:pin((1.117 if z<.8 else 1.103,y,z),X)
    for z in [.621,1.055]:box(1.086,0,z,.02,.66,.051,oak,1,.003)
    for y in [-.318,.318]:rod((1.119,y-.031,.565),(1.119,y+.031,.565),.015,band,10)
    rod((1.08,0,.976),(1.128,0,.976),.012,nail,10)
    ring((1.123,0,.937),.045,.006,band,20,X)
    group('Ban_le')
    for y in [-.318,.318]:
        box(1.102,y,.505,.026,.052,.111,nail,1,.004)
        for t in [-1,1]:rod((1.119,y+t*.032,.565),(1.119,y+t*.057,.565),.017,band,10)
    group('Chot',(1.111,.165,1.124))
    box(1.111,.165,1.071,.019,.041,.159,nut,1,.008)
    rod((1.078,.165,1.124),(1.128,.165,1.124),.011,band,10)
def steps():
    group('Thang_ga')
    x=-.58
    p=V((x,-1.962,.064));q=V((x,-.76,.517))
    v=(q-p).normalized();n=X.cross(v)
    for s in [-1,1]:
        for t in [0,1]:
            a=p+s*X*(.055+t*.111);b=q+s*X*(.055+t*.111)
            beam(a,b,.108,.028,wood,u(.69,.92),.003,X)
        stone(x+s*.157,-1.933,0,.077,.047)
        beam(p+X*s*.161-n*.024+v*.08,q+X*s*.161-n*.024,.044,.029,oak,.93,.002,X)
        box(x+.164*s,-.731,.488,.05,.165,.062,nut,1,.004)
    for i in range(10):
        a=p.lerp(q,.037+.1*i)+n*.025
        beam(a-X*.217,a+X*.217,.033,.025,oak,.92,.004)
        for s in [-1,1]:pin(a+X*s*.163+n*.012,n,.0046)
def bedding():
    group('Cau_dau')
    for j,(y,z) in enumerate([(.091,.717),(.384,.952)]):
        for x in [-.961,.388]:
            box(x,y,.51+(z-.526)/2,.048,.056,z-.526,oak,.94,.004)
            box(x,y,.539,.064,.207,.05,nut,.94,.004)
            beam((x,y,.584),(x+(.128 if x<0 else -.128),y,z-.02),.027,.032,nut,.93,.002)
        cane((-1.007,y,z),(.446,y,z),.032)
        for x in [-.937,.356]:bind((x-.019,y,z),X,.033,3)
    group('Ngan_o_de')
    for y in [-.423,0,.423]:
        box(.788,y,.688,.442,.02,.356,oak,.84,.005)
        box(.788,y,.865,.459,.024,.019,honey,.93,.004)
    box(.576,0,.546,.024,.86,.072,nut,.88,.004)
    for y in [-.214,.214]:
        group('O_rom')
        basket(.805,y,.51,.186,.104)
        lathe((.805,y,.542),[(.137,0),(.168,.046),(.143,.061),(.089,.034),(.011,.031)],'straw',23)
        # Irregular tangential wisps around a depressed centre.
        for i in range(206):
            a=u(0,tau);v=radial(a);w=Z.cross(v)
            r=u(.029,.169)
            q=V((.805,y,.576+.038*(r/.16)**2+u(-.005,.014)))+r*v
            l=u(.029,.10)
            tone=pick(['926033','d7ab58','f5cd7c','c5954c','f1d88d'])
            surface([[q+w*t*l+v*(s*.0026-.012*t*t)+Z*(.008*t*t+.003*s) for s in [-1,1]] for t in [-1,0,1]],tone)
        group('Trung_ga')
        for i in range(4 if y<0 else 3):
            a=i*2.17
            p=V((.805,y,.605))+radial(a)*(.053 if i<3 else 0)
            d=(Z*u(.02,.52)+radial(a+.78)).normalized()
            lathe(p,[(.021*(1-.135*cos(t))*sin(t),-.03*cos(t)) for t in np.linspace(.018,pi-.018,14)],pick(['f7e9ce','ffefdb','d49961','f0c59b']),17,d)
    group('Rom_lot')
    for j in range(250):
        x=u(-.989,.53);y=u(-.583,.58)
        q=V((x,y,.513+u(0,.003)));a=u(0,tau);v=radial(a)
        d=v.cross(Z)*u(.001,.003)
        face([q-d,q+d,q+v*u(.021,.108)+Z*.001],pick(['bc914f','96602e','dfbc79']))
def feed():
    group('Mang_thoc')
    p=V((.234,-1.214,.171))
    for s in [-1,1]:
        box(p.x+s*.311,p.y,.051,.072,.281,.102,nut,.91,.006)
        ends=[]
        for x in [.429,.45]:
            edge=[p+s*x*X+.108*(Y*sin(a)-Z*cos(a)) for a in np.linspace(-pi/2,pi/2,17)]
            face(edge if s<0 else edge[::-1],'rings',light=.84)
            ends.append(edge)
        for k in range(17):
            face([ends[0][k-1],ends[0][k],ends[1][k],ends[1][k-1]],oak,light=.92)
        for x in [s*.312]:
            for y in [-.096,.096]:pin(p+X*x+Y*y-Z*.087,-Y if y<0 else Y,.007)
    for r in [.104,.091]:
        rows=[];uv=[]
        for j in range(7):
            row=[]
            for a in np.linspace(-pi/2,pi/2,15):
                row.append(p+(j/6-.5)*X*.868+(Y*sin(a)-Z*cos(a))*r)
                uv.append((j*.256,a*.18))
            rows.append(row)
        surface(rows,'wood',uv,.88 if r>.1 else 1.11,rev=r<.1)
    for s in [-1,1]:
        box(.234,-1.214+s*.097,.17,.86,.014,.01,honey,1,.003)
        for x in [-.29,.29]:
            tube([p+x*X+.108*(Y*sin(a)-Z*cos(a)) for a in np.linspace(-pi/2,pi/2,15)],.005,'a27842',6)
    box(.234,-1.214,.113,.853,.144,.032,'bf9044',1,.009)
    for j in range(420):
        x=u(-.413,.413);y=u(-.072,.072)
        q=p+V((x,y,-.042+u(-.002,.008)+.006*cos(18*x)))
        lathe(q,[(.002,-.005),(.004,.001),(.003,.006)],pick(['eac066','dc8c2a','f4d88c','b17730']),5,radial(u(0,tau)))
    group('Binh_nuoc')
    p=V((.966,-1.176,.069))
    stone(p.x,p.y,0,.22,p.z)
    lathe(p,[(.117,0),(.129,.014),(.175,.073),(.178,.092),(.168,.099),(.16,.088),(.154,.068),(.123,.027),(.011,.027)],'clay:d78758',44)
    lathe(p+Z*.064,[(.157,0),(.156,.005)],'glass:6c9694',38)
    lathe(p,[(.071,.027),(.079,.048),(.076,.105),(.106,.139),(.126,.208),(.12,.29),(.084,.346),(.064,.357),(.067,.373),(.061,.38),(.053,.368),(.052,.324)],'glaze:69988a',44)
    for z,r in [(.141,.106),(.29,.12),(.306,.11),(.378,.063)]:
        ring(p+Z*z,r,.003,'glaze:e2ce9a',32)
    lathe(p+Z*.379,[(.069,0),(.074,.006),(.067,.013),(.017,.021),(.024,.031),(.014,.042)],'wood:c78a51',26)
    for i in range(9):
        v=radial(i*tau/9)
        rod(p+v*.075+Z*.052,p+v*.081+Z*.052,.008,'423128',9)
def thatch():
    group('Mai_la')
    for s in [-1,1]:
        def base(x,t):
            y=.948*(1-t)
            return V((x,s*y,2.118-.708*y-.026*sin(t*pi)+.018*(x/1.29)**2+.005*sin(x*7+t)))
        n=V((0,s*.708,1)).normalized()
        for i in range(-5,6):
            x=i*.231
            tube([base(x,j/7)-n*.116 for j in range(8)],.032,oak,9)
            bind(base(x,.111)-n*.116,(base(x,1)-base(x,0)).normalized(),.031,3)
        for j in range(5):
            tube([base(i*.157,.024+.236*j)-n*.066 for i in range(-8,9)],.025,honey,9)
        surface([[base(i*.106,j/8)-n*.033 for i in range(-12,13)] for j in range(9)],'straw',[(i*.086,j*.108) for j in range(9) for i in range(25)],.63,s>0)
        for j in range(7):
            shade=u(.84,1.03);phase=u(0,3.14)
            def straw(x,t):
                drift=.055*cos(x*5+j)+.057*cos(x*16+phase)+.024*sin(41*x+j)+.021*cos(90*x+phase)
                f=(j+t+drift)/7
                return base(x,f)+n*(.014+.072*exp(-1.32*max(t,0))+.008*cos(13*x+phase)+.004*sin(51*x+j))
            rows=[];uv=[];ls=[]
            for t,l in [(-.029,.51),(.037,.98),(.432,1),(1.34,.84)]:
                row=[]
                for i in range(109):
                    x=(i-54)*.0236
                    q=straw(x,t)
                    if t<0:q-=n*(.118 if j==0 else .058)
                    row.append(q);ls.append(l*shade*u(.86,1.06));uv.append((x*.72+phase,.19+t*.29))
                rows.append(row)
            surface(rows,'straw',uv,ls,s>0)
            for i in [0,-1]:face([r[i] for r in rows],aged)
            for i in range(245 if j else 490):
                x=u(-1.265,1.265);dx=u(-.012,.012);w=u(.001,.006)
                q=straw(x,.029)+n*u(-.026,.002)
                a=straw(x+dx,.47)+n*.004
                b=q+V((dx,s*u(.005,.046),-u(.012,.075 if j==0 else .047)))
                surface([[a-X*w,a+X*w],[q-X*w,q+X*w],[b-X*w*.24,b+X*w*.24]],pick(['946331','cb9751','d4a665','a37346','886438','dcbb7c']),lights=shade)
        for x in [-1.26,1.26]:
            tube([base(x,j*.10)-n*.025 for j in range(11)],.037,honey,10)
    def ridge(x):return V((x,0,2.182+.018*(x/1.28)**2+.004*cos(x*6)))
    tube([ridge(i*.108) for i in range(-12,13)],.091,'straw',14)
    for s in [-1,1]:
        tube([ridge(i*.109)+Z*.066+Y*s*.055 for i in range(-12,13)],.021,oak,10)
    for i in range(-5,6):
        q=ridge(i*.246)
        for dx in [-.009,.009]:ring(q+X*dx,.11,.006,'8b6238',20,X)
    box(0,0,1.996,2.443,.084,.072,oak,.91,.005)
timber();walls();steps();bedding();feed();thatch()
for key,obj in groups.items():
    for mat,(points,tris,ns,col,uv) in obj.items():
        assert len(points)==len(ns)==len(col)==len(uv),(key,mat)
        assert max(max(t) for t in tris)<len(points)
export()
load_house()
# Moving parts use the same pivots and Euler axes as the viewer.
for name in ['Nap_o_de','Chot','Cua_truot']:
    bpy.data.objects[name].rotation_mode='XYZ'
bpy.ops.wm.save_as_mainfile(filepath=str(out/(slug+'.blend')),compress=True)
