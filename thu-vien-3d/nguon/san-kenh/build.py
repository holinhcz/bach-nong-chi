"""Timber canal house, Mekong delta. Geometry in metres, Z up, door faces -Y."""
from pathlib import Path
from runpy import run_path
import os
root=Path(__file__).resolve().parent
shared=root.parent/'hien-tre'
for source in [shared/'house.py',shared/'export.py']:
    exec(compile(source.read_text(),str(source),'exec'))
defs=run_path(str(shared/'catalog.py'))
catalog,sel=defs['catalog'],defs['selection']
slug='nha-dat-san-kenh'
# Keep the V6 interiors at their native level until all construction is complete.
lift=1.61
water=-1.28
teal='wood:71bfbb'
green='wood:88c4ac'
soil='earth:937350'
def pile(x,y,z,r=.109):
    # Wet band and taper at each high-water mark.
    lathe((x,y,water),[(r*1.06,-.295,.31),(r*1.07,.052,.32),(r*1.03,.16,.48),(r,.24,.73),(r*.967,z-water,.91)],'bark',13)
    if z>0:bind((x,y,z-.133),Z,r*1.015,3)
    else:ring((x,y,z-.123),r+.004,.009,rope,16)
def boards(x1,x2,y1,y2,h,n,c=wood):
    step=(y2-y1)/n
    for i in range(n):
        y=y1+(i+.5)*step
        box((x1+x2)*.5,y,h-.028,x2-x1+u(-.012,.01),step-(.013 if h<0 else .004),.056,c,u(.56,.927),.004)
        for x in (x1+.112,x2-.112):
            for q in [-1,1]:
                rod((x,y+q*.036,h-.006),(x,y+q*.036,h+.001),.0058,iron,7)
def lower():
    group('Coc_tram')
    xs=[-3.035,-.92,1.308,3.035]
    ys=[-P,0,2.16,D]
    for x in xs:
        for y in ys:pile(x,y,-.065,.128)
        beam((x,-1.867,-.084),(x,4.62,-.084),.149,.184,wood,.521,.009)
    for y in ys:
        beam((-3.32,y,-.217),(3.32,y,-.217),.186,.143,wood,.675,.008)
        for a,b in zip(xs,xs[1:]):
            for x,sign in [(a,1),(b,-1)]:
                beam((x,y-.123,-.927),(x+sign*.742,y-.123,-.213),.089,.104,wood,.511,.009)
                for z,off in [(-.842,.09),(-.296,.638)]:
                    rod((x+off*sign,y-.192,z),(x+off*sign,y-.16,z),.017,'metal:4f483a')
    for x in [xs[0],xs[-1]]:
        for a,b in zip(ys,ys[1:]):
            for i in [0,1]:
                dx=x+(.121 if i else -.121)
                beam((dx,a,-1.002 if i else -.15),(dx,b,-.15 if i else -1.002),.072,.082,wood,.618,.006)
    group('Nen_dap')
    for j in range(18):
        y=-1.799+j*.373
        box(0,y,.075,6.51,.098,.15,wood,.678,.007)
    boards(-3.241,3.241,-1.888,4.571,F,38)
    for x in [-3.22,3.22]:box(x,1.344,.084,.073,6.49,.189,wood,.623,.006)
    for y in [-1.88,4.58]:box(0,y,.08,6.55,.072,.216,wood,.66,.005)
    group('Cau_van')
    for y in [-1.209,-.081]:
        for x in [-6.578,-4.838,-3.349]:
            if x>-6:pile(x,y,-.024,.082)
            rod((x,y,-.092),(x,y,1.116),.058,wood,10,.66)
            for h in [.527,1.013]:bind((x,y,h),Z,.062,3)
        box(-4.941,y,.046,3.479,.122,.195,wood,.7,.005)
        for h in [.516,1.019]:bamboo((-6.689,y,h),(-3.269,y,h),.046,.79)
        for i in range(2):
            x=-6.56+1.62*i
            beam((x,y,.249),(x+1.566,y,.921),.052,.06,wood,.589)
    for i in range(21):
        x=-6.69+(i+.5)*.1643
        box(x,-.645,.177,.16,1.352+u(-.029,.037),.056,wood,u(.526,.925),.005)
        for y in [-1.13,-.16]:rod((x,y,.196),(x,y,.207),.01,iron,8)
    # Pot stand on the bank next to the bridge rail.
    lathe((-6.762,-1.641,.145),[(.138,0),(.116,.378),(.132,.418)],'bark',18)
    box(-6.762,-1.641,.599,.515,.49,.074,wood,.67,.007)
    group('Bac_ben')
    for y in [-1.72,-.489]:
        beam((3.223,y,.101),(5.407,y,-1.018),.114,.136,wood,.667,.008)
        for x in [3.266,4.269,5.378]:
            h=F-(x-3.225)*.508
            rod((x,y,h-.186),(x,y,h+.843),.056,wood,11,.73)
            bind((x,y,h+.733),Z,.059,3)
        bamboo((3.202,y,.976),(5.51,y,-.199),.044,.824)
        bamboo((3.202,y,.55),(5.51,y,-.625),.031,.693)
    for i in range(1,8):
        x=3.238+(i-.5)*.3;h=F-i*.155
        box(x,-1.11,h-.036,.296,1.39,.072,wood,u(.639,.906),.007)
        for y in [-1.642,-.566]:
            box(x,y,h-.097,.21,.152,.074,wood,.525,.005)
            rod((x,y,h-.004),(x,y,h+.002),.011,iron,8)
    group('San_rua')
    for x in [5.44,6.962]:
        for y in [-2.623,-.1,1.65]:pile(x,y,-.449 if y<0 else -.848,.087)
        box(x,-.463,-1.02,.13,4.57,.161,wood,.564,.008)
    boards(5.34,7.111,-2.74,1.815,-.88,25)
    group('Thau_rua')
    p=V((6.399,.783,-.878))
    lathe(p,[(.217,0),(.238,.02),(.325,.139),(.339,.149),(.337,.163),(.314,.16),(.219,.023),(.21,.017)],'glaze:cadcce',48)
    ring(p+Z*.159,.335,.006,'glaze:255054',48)
    lathe(p+Z*.097,[(.268,0),(.269,.002)],'glass:79aaa7',42)
    for t in range(3):ring(p+Z*.099,.068+t*.059,.0017,'glass:bad6c9',35)
    box(6.207,1.359,-.854,1.028,.308,.05,wood,.484,.012)
    # Split bamboo brush on the washboard and a cake of soap in a shallow dish.
    for j in range(24):
        a=j*2.4;r=.008*sqrt(j)
        p=V((5.936,1.342,-.782))+Y*(r*cos(a))+Z*(r*sin(a))
        tube([p,p+X*.242,p+X*(.346+.018*cos(j))+Y*.022*cos(a)-Z*.003],[.007,.007,.004],reed,5)
    for x in [6.017,6.141]:bind((x,1.342,-.782),X,.041,3)
    p=V((6.501,1.344,-.828))
    lathe(p,[(.072,0),(.087,.007),(.112,.035),(.106,.037),(.081,.015),(.064,.012)],'glaze:3e6667',28)
    box(6.5,1.349,-.794,.113,.074,.045,'ecc895',.96,.013)
    for i in range(9):
        x=5.714+i*.121
        rod((x,1.462,-.833),(x,1.462,-.826),.005,iron,7)
    block(6.373,1.006,1.22,.999)

def sampan():
    # Flared, double-ended hull with an upswept stem, ribs and removable floor.
    group('Xuong_ba_la')
    def station(t,h,side):
        x=3.345+3.11*t
        y=-3.559+.545*side*(1-abs(t)**2.23)*(.575+.425*h)
        z=water-.179+.496*h+(.283+.113*h)*t**4+.033*t
        return V((x,y,z))
    for s in [-1,1]:
        for j in range(4):
            ts=[-1+i/26 for i in range(53)]
            r=[[station(t,h,s) for t in ts] for h in [j/4,(j+1)/4]]
            surface(r,wood,[(t*4.48,h*.113) for h in range(2) for t in ts],.429+j*.095,s>0)
            tube(r[0],.009,'362820',6,.75)
        gunwale=[station(t,1,s) for t in ts]
        tube(gunwale,.032,wood,11,.695)
        tube([station(t,.907,s) for t in ts],.014,'wood:da734f',8)
        tube([station(t,.73,s) for t in ts],.013,teal,8)
        for end in [-1,1]:
            row=[station(end*(.796+j*.017),.849,s) for j in range(13)]
            surface([row,[p-Z*.176 for p in row]],'wood:b4452c',lights=.95)
            p=station(.887*end,.693,s)+Y*s*.012
            a=(X*end-Y*s*.312).normalized()
            n=V((end*.31,s,0)).normalized()
            face([p+a*cos(i*tau/24)*.109+Z*(.043*sin(i*tau/24)+.027*cos(i*tau/24)) for i in range(24)],'ead9ab')
            p+=n*.006
            rod(p,p+n*.005,.035,'201c19',20);rod(p+n*.005+Z*.011,p+n*.007+Z*.011,.009,cream,12)
    surface([[station(t,0,s) for t in ts]for s in [-1,1]],wood,[(t*4,h*.41) for h in [0,1] for t in ts],.433,True)
    for i in range(-7,8):
        t=i/8.2
        beam(station(t,.218,-.94),station(t,.218,.94),.049,.061,wood,.661,.005)
        for s in [-1,1]:
            beam(station(t,.176,.91*s),station(t,.977,.92*s),.046,.044,wood,.575,.005)
    # Floorboards bear on the ribs. Stop the outside pair short of the flare.
    for j in range(-2,3):
        y=-3.559+.104*j
        length=.485 if abs(j)==2 else .605
        shade=u(.619,.875)
        for i in range(10):
            a,b=[station((k/5-1)*length,.218,0)+Z*.049 for k in [i,i+1]]
            a.y=b.y=y
            beam(a,b,.099,.036,wood,shade,.002,Y)
        for i in [-3,-1,1,3]:
            a=station(i/8.2,.218,0)+Z*.066
            a.y=y;rod(a,a+Z*.003,.004,iron,6)
    for side in [-1,1]:
        for i in range(-7,8):
            for level in [.348,.59,.876]:
                a=station(i/8.2,level,side)
                rod(a-Y*side*.008,a+Y*side*.006,.005,'metal:79654a',7)
        for h in [.705,.922]:
            tube([station(t,h,side)-Y*side*.008 for t in ts],.013,wood,7,.57)
    for t in [-.695,-.42,.295,.684]:
        p=station(t,.948,0)
        box(p.x,p.y,p.z,.278,1.047*(1-abs(t)**2.23),.046,wood,.69,.005)
        for side in [-1,1]:
            a=station(t,.84,side*.89)
            box(a.x,a.y,p.z-.046,.293,.066,.049,wood,.53,.004)
            beam(a-Y*side*.055,a+Y*side*.038-Z*.123,.038,.043,wood,.55,.004)
        for s in [-1,1]:
            q=station(t,.961,s*.843)
            rod(q-Z*.014,q+Z*.02,.009,iron,8)
    for t in [-1,1]:
        beam(station(t,0,0),station(t,1,0)+Z*.048,.097,.068,wood,.53,.012)
        for j in range(5):
            a=.712+j*.052
            p=station(t*a,1,0)
            box(p.x,p.y,p.z+.022,.165,1.081*(1-a**2.23)+.01,.049,wood,.59,.006)
    group('Mai_cheo')
    left=station(-.42,.948,0);right=station(.295,.948,0)
    axis=(right-left+Z*.007).normalized()
    tip=left+Z*.045-Y*.134+axis*.139
    lathe(tip,[(.019,0),(.024,.061),(.022,1.975),(.032,2.119),(.024,2.189)],wood,14,axis,.898)
    rod(tip+axis*2.18-Y*.107,tip+axis*2.18+Y*.107,.029,wood,12,.79)
    rows=[]
    for h,w in [(-.65,.061),(-.617,.105),(-.531,.124),(-.223,.108),(.1,.023)]:
        rows.append([tip+h*axis+V((-.117,1,0))*w*cos(i*tau/10)+Z*(.015*sin(i*tau/10)+.04*h*h) for i in range(11)])
    surface(rows,wood,lights=.692);face(rows[0][:-1],wood)
    group('Day_neo')
    fibre='coir:dcb87a'
    for x,t in [(6.962,.899),(5.44,-.36)]:
        group("Day_neo" if t>0 else "Day_giang")
        a=V((x,-2.623,-.603));b=station(t,1,1)
        bind(a,Z,.093,5)
        d=(b-a).normalized()
        tube([a.lerp(b,j/24)-Z*(.139 if t>0 else .214)*sin(j*pi/24) for j in range(25)],.013,fibre,8)
        bind(b,station(t+.01,1,1)-station(t-.01,1,1),.037,4)
    group("Day_neo")
    path=[]
    for i in range(225):
        a=tau*i/40;r=.216-.00058*i+.004*sin(3*a)
        path.append(V((6.302+.986*r*cos(a),-2.214+.843*r*sin(a),-.869+.001*cos(4*a))))
    path=[V((6.881,-2.64,-.61)),V((6.869,-2.574,-.702)),V((6.796,-2.515,-.839)),V((6.645,-2.404,-.869)),V((6.522,-2.291,-.868))]+path
    path.extend([V((6.26,-2.27,-.851)),V((6.312,-2.257,-.87)),V((6.35,-2.202,-.869))])
    tube(path,.0091,fibre,8)
    for j in range(5):
        tube([path[-1],path[-1]+Y*.024+X*.005*j+Z*.004,path[-1]+Y*(.03+.004*j)+X*.009*j],[.003,.002,.001],rope,4)
    group('Lo_ca')
    p=V((6.782,-.032,-.704))
    for i in range(22):
        a=i*tau/22;v=X*cos(a)+Z*sin(a)
        tube([p+v*r+Y*y for r,y in [(.145,-.436),(.166,-.283),(.166,.268),(.127,.418),(.076,.497)]],.0062,reed,6,.762)
    for j in range(14):
        y=-.433+j*.068
        r=min(.166,.145+(y+.433)*.149,.077+(.497-y)*.273)
        ring(p+Y*y,r,.009 if j%3 else .014,wood,24,Y,.771)
    for i in range(30):
        a=i*tau/30;v=X*cos(a)+Z*sin(a)
        rod(p-Y*.436+v*.144,p-Y*.203+v*.051,.004,reed,5)
    for y,r in [(-.436,.147),(-.211,.055),(.48,.086),(.497,.077)]:
        ring(p+Y*y,r,.007,'rattan',32,Y)
    for j in range(13):
        a=-.073+j*.012;b=sqrt(.076**2-a*a)
        rod(p+Y*.497+X*a-Z*b,p+Y*.497+X*a+Z*b,.0049,reed,6)
    for a in [-.044,.044]:
        rod(p+Y*.503+Z*a-X*.062,p+Y*.503+Z*a+X*.062,.007,wood,7)
    tube([p+Z*(.164+.063*sin(pi*j/15))+Y*(-.15+.34*j/15) for j in range(16)],.007,rope)
    for y in [-.15,.19]:
        ring(p+Y*y,.17,.005,rope,32,Y)
    block(p.x,p.y,.39,.987)
def foliage():
    group('Mat_kenh')
    # The waterline follows the actual, ruled hull panels. Clip through the
    # middle of the planking, including the flat-bottomed portion at both ends.
    sections=[]
    for i in range(53):
        t=-1+i/26
        sections.append((3.345+3.11*t,-.179+.283*t**4+.033*t,.496+.113*t**4,.545*(1-abs(t)**2.23)))
    xs=[(-8.2+i*(8.435/80),0) for i in range(80)]
    for (x,z,h,w),(x1,z1,h1,w1) in zip(sections,sections[1:]):
        xs.append((x,0 if z>=0 else w*(.575-.425*z/h)-.001))
        if z*z1<0:
            f=-z/(z1-z);x0=x+f*(x1-x);r=.575*(w+f*(w1-w))-.001
            # Split the two surfaces exactly at the transom.
            xs.extend([(x0-.0005,0 if z>0 else r),(x0+.0005,r if z>0 else 0)])
    xs.extend([(6.455+i*1.745/17,0) for i in range(18)])
    def wave(x,y):
        d=max(0,abs(y+3.559)-.53,abs(x-3.345)-2.924)
        return min(1,d*2)*(.006*sin(x*4.1+y*9.3+2*cos(x*1.66))+.003*sin(y*14.7-x*4.6)+.002*sin(24*y+2.5*x))
    def wall(edge):
        surface([edge,[V((p.x,p.y,-lift))for p in edge]],'354a3b',lights=[.9]*len(edge)+[.39]*len(edge))
    for end,count in [(-5.366,18),(6.118,82)]:
        rows=[];lights=[]
        for j in range(count+1):
            row=[]
            for x,r in xs:
                f=j/count
                y0=-3.559+(-r if end<0 else r)
                y=y0+(end-y0)*f
                row.append(V((x,y,water+wave(x,y))))
                lights.append(.745+.076*sin(1.77*x+1.24*cos(y))+.062*cos(4*y+x)+.044*cos(4*x-7*y))
            rows.append(row)
        surface(rows,'glass:4a7463',lights=lights,rev=end<0)
        wall(rows[-1])
        for side in [0,-1]:wall([r[side] for r in rows])
    box(0,.376,-lift+.004,16.4,11.484,.008,'293f38')
    # Short broken crescents around immersed timber.
    for x,y in [(x,-P) for x in [-3.035,-.92,1.308,3.035]]+[(5.44,-2.623),(6.962,-2.623),(-4.838,-1.209)]:
        for i in range(4):
            a=-pi+i*.74
            row=[]
            for k in range(19):
                t=a+k*.122;r=.18+i*.071
                xx=x+1.15*r*cos(t);yy=y+r*sin(t)
                row.append(V((xx,yy,water+wave(xx,yy)+.002)))
            surface([row,[q+radial(a+k*.122)*(.013*sin(pi*k/18))+Z*.002 for k,q in enumerate(row)]],'glass:73927b',lights=.87)
    group('Bo_kenh')
    def edge(y):return -5.982+.185*cos(y*1.77)+.077*sin(y*4.25)
    section=[(-1.58,.55),(-1.33,.516),(-1.08,.348),(-.644,.176),(-.234,.083),(.068,0),(.172,-.229),(.191,-.576),(.193,-1.24),(.194,-2.45)]
    def shore(i,y):
        z,off=section[i];x=max(-8.199,edge(y)+off)
        if i==len(section)-1:x=-8.2
        return V((x,y,z+u(-.027,.009)))
    rows=[[shore(i,-5.361+j*.1912)for j in range(61)] for i in range(len(section))]
    surface(rows,'earth',[(j*.109,i*.159) for i in range(len(section)) for j in range(61)],sum(([a]*61 for a in [.26,.32,.404,.565,.721,.782,.962,.871,.818,.81]),[]))
    for j in [0,-1]:
        face([row[j] for row in rows]+[V((-8.2,rows[0][j].y,-1.58))],'60442d')
    for j in range(23):
        y=-4.834+j*.478
        if abs(y+.64)<.75:continue
        p=V((edge(y)+.42,y,water-.05))
        for k in range(26):
            r=radial(k*2.4);l=u(.19,.708);v=r.cross(Z)*.014
            a=p+r*u(.01,.27)
            face([a-v,a+v,a+Z*l*.57+r*.074+v,a+Z*l+r*l*.4,a+Z*l*.57+r*.074-v],pick(['60863a','9eaa55','718837','4e742e']),light=u(.7,1.1))
    for x,y,z in [(-6.68,1.257,.172),(-6.933,4.599,.172),(-7.393,-3.159,.187),(-6.303,-4.366,.133)]:
        taro(x,y,z,u(.613,.943))
    group('Dua_nuoc')
    for ix,(x,y,sz) in enumerate([(-7.195,3.492,1.017),(-6.734,2.783,.73),(-7.21,-3.913,.619)]):
        group('Dua_nuoc'+('' if not ix else '_'+str(ix)))
        base=V((x,y,.183))
        for i in range(11):
            d=radial(2.398*i);v=Z.cross(d)
            reach=u(1.209,1.809)*sz
            height=u(1.31,2.19)*sz
            def spine(t):
                return base+d*(reach*t**1.56)+Z*(height*(t+.572*sin(2.842*t)))
            tube([spine(j/19) for j in range(20)],[.047*(1-.947*j/19) for j in range(20)],'718137',8)
            for j in range(22):
                t=.188+.0353*j
                w=.436*sz*sin(t*pi)**.583
                for q in [1,-1]:
                    a=spine(t);b=spine(t+.04)
                    tip=a+q*v*w+d*(.157+t*.284)*sz-Z*u(.167,.336)*sz
                    mid=(a+tip)*.5+Z*.127*sz
                    edge=(b-a).normalized()*.039*sz
                    tip+=d*(.046*sin(5*j+i))
                    surface([[a,a.lerp(b,.5),b],[mid-edge,mid+Z*.017,mid+edge],[tip-edge*.05,tip,tip+edge*.05]],'leaf:'+pick(['4f762a','55813b','7b943b','447535']),lights=[.51,.66,.59,.79,1.09,.84,.67,.8,.77])
    for index,(x,y) in enumerate([(-3.55,-3.536),(-4.414,-2.842),(-1.609,-4.53),(6.667,3.442),(4.52,4.668)]):
        group('Bong_sung'+('' if not index else '_'+str(index)))
        for i in range(8):
            p=V((x,y,water+.012))+radial(2.4*i)*.205*sqrt(i)
            p.z+=wave(p.x,p.y)
            r=u(.106,.183);a=u(0,6)
            def pad(t,k):
                ang=a+.1844*t
                return p+radial(ang)*r*k*(1+.013*sin(3.97*t)+.05*cos(ang-a))+Z*(k*.005*cos(t*.75)+.011*k**4+.002*sin(t*4)*k**6)
            rows=[[pad(t,k) for t in range(33)] for k in [.008,.38,.74,1]]
            surface(rows,'leaf:'+['577738','839340','466632','788d43'][i%4],rev=True,lights=[l*(.96+.071*cos(t*1.2)) for l in [.51,.85,1,.86] for t in range(33)])
            for t in range(0,33,3):
                tube([row[t]+Z*.001 for row in rows],[.0011,.00087,.00052,.00025],'8e993f',3,.79,False)
            tube([p-Z*.106,p],.004,'536532',5)
        p=V((x,y,water+.091))
        tube([p-Z*.16+X*.029,p-Z*.035,p],.007,'588239',8)
        for j in range(26):
            d=radial(j*2.4);q=Z.cross(d)
            w=.024-.00052*j
            rows=[]
            for t,b in [(0,.11),(.21,.67),(.54,1),(.78,.614),(1,.021)]:
                center=p+d*((.151-.00485*j)*t**1.32)+Z*((.049+.003*j)*t-.018*sin(pi*t))
                rows.append([center+q*w*b*k+(Z-d*.5)*(.006*b*k*k) for k in [-1,-.4,0,.4,1]])
            surface(rows,'petal:'+pick(['dc6288','f8a1bb','e57598','ffd6db']),rev=True,lights=[v*(1-.079*abs(k)) for v in [.44,.84,1.25,1.36,.97] for k in [-2,-1,0,1,2]])
        lathe(p,[(.012,.003),(.017,.057),(.013,.067)],'da871a',14)
        for j in range(30):
            d=radial(2.4*j);q=p+d*(.011+j*.00049)+Z*u(.059,.082)
            tube([p+Z*.036,q-Z*.007,q],[.0014,.0024,.0012],'ffc34b',5)

def roof_plane(a,b,c,d,layers):
    # Course ends taper along the hips. The physical width of a sheaf stays constant.
    a,b,c,d=map(V,(a,b,c,d))
    e=(b-a).normalized();up=e.cross(d-a).normalized()
    if up.z<0:up=-up
    width=(b-a).length
    def pt(x,t):
        r=a.lerp(b,x).lerp(d.lerp(c,x),t)
        r.z-=.055*sin(t*pi)+.032*sin(pi*x)+.008*sin(17*r.x+5*r.y)
        return r
    surface([[pt(i/24,j/8)-up*.078 for i in range(25)]for j in range(9)],reed,
            [(i*width/48,j*.22) for j in range(9) for i in range(25)],.56)
    steps=ceil(width/.435)
    for j in range(layers):
        t=(j+.47)/layers
        tube([pt(k/14,t)-up*.103 for k in range(15)],.036,wood,8,.77)
    for i in range(steps):
        x=(i+.5)/steps
        side=(pt(x,1)-pt(x,0)).normalized()
        tube([pt(x,.02+j*.157)-up*.152 for j in range(7)],.049,wood,9,.655)
        bind(pt(x,.5/layers)-up*.153,side,.051,3)
    for j in range(layers):
        off=u(0,1)
        n=max(9,round((pt(1,j/layers)-pt(0,j/layers)).length*19))
        def point(x,h):
            wav=.079*sin(x*width*6+j)+.035*cos(13*width*x-2*j)+.031*sin(41*x*width)
            t=min(1.002,(j+wav+h)/layers)
            return pt(x,t)+up*(.034+.094*exp(-max(0,h)*1.1)+.018*cos(9*x*width+j)+.006*sin(31*width*x))
        uv=[];rows=[];lights=[]
        for m,light in [(-.04,.29),(.048,.83),(.39,1),(1.31,.87)]:
            row=[]
            for i in range(n+1):
                x=i/n;r=point(x,m)
                if m<0:r-=up*(.195 if j==0 else .061)
                row.append(r);uv.append((off+e.dot(r)*.619,.154+.48*m))
                lights.append(light*(.915+u(-.101,.09)+.094*sin(5*e.dot(r)+j)))
            rows.append(row)
        surface(rows,reed,uv,lights)
        for i in range(n*2):
            x=(i+u(.04,.94))/(n*2);p=point(x,.052)+up*.004
            q=point(x,-u(.051,.267))-up*u(.033,.096)
            w=e*u(.005,.017);z=q+e*u(-.014,.014)
            face([p-w,p+w,z+w*.54,z-w*.17],pick(['cba46d','a38150','916438','cfaf7e','735133']),light=u(.62,1))
    for x in [0,1]:
        tube([pt(x,i/9)+up*.036 for i in range(10)],.086,reed,9,.83)
    for x in [.093,.335,.665,.907]:
        path=[pt(x,.043+j*.074)+up*.141 for j in range(14)]
        tube(path,.019,wood,9,.56)
        for j in [1,5,10]:bind(path[j],path[j+1]-path[j],.022,2)

def ridge_cap(lo,hi,r):
    a=V(lo);b=V(hi);axis=(b-a).normalized()
    n=ceil((b-a).length/.337)
    spine=[a.lerp(b,j/n)-Z*.033*sin(j*pi/n) for j in range(n+1)]
    tube(spine,r,reed,14,.866)
    for s in [-1,1]:
        tube([p+Z.cross(axis)*r*.712*s+Z*r*.615 for p in spine],r*.134,wood,8,.67)
    for p in spine:
        ring(p,r+.003,.009,dark,15,axis)
        ring(p+.024*axis,r+.004,.006,rope,15,axis)

def frame():
    group('Vach_dat_va_khung')
    def wall(o,d,width,holes):
        o=V(o);n=d.cross(Z)
        def span(a,b,lo,hi):
            if b-a<.03 or hi-lo<.02:return
            p=o+d*a+Z*lo
            if lo==F:bounds.append([*p[:2],*(p+d*(b-a))[:2],.06])
            height=hi-lo
            if lo>=1.95 or height<.68:
                sheet(p,d*(b-a),Z*height,9,5,'reedmat',.81,.788,.006)
            else:
                count=ceil((b-a)/.179);pitch=(b-a)/count
                for i in range(count):
                    c=p+d*pitch*(i+.5)+n*u(-.006,.006)
                    beam(c,c+Z*height,pitch-.002,.053,wood,u(.506,.91),.003,d)
                    for h in [.154,height-.163]:
                        rod(c+Z*h+n*.024,c+Z*h+n*.031,.009,iron,7)
                    if i%3==0:
                        k=c+Z*u(.04,.33)+n*.029
                        face([k,k+.008*d,k+Z*u(.091,.396)+d*.006],'523827')
            for h in [lo+.049,hi-.05]:
                beam(o+d*a+Z*h+n*.041,o+d*b+Z*h+n*.041,.059,.096,wood,.622,.004,n)
        t=0
        for a,b,l,h in holes:
            span(t,a,F,2.844);span(a,b,F,l);span(a,b,h,2.844);t=b
            for x in [a,b]:
                p=o+d*x
                beam(p+Z*F,p+Z*2.845,.145,.096,wood,.58,.007,n)
            for z in [l,h]:
                p=o+Z*z
                beam(p+d*(a-.081),p+d*(b+.081),.236,.078,wood,.676,.006,n)
            if l==F:continue
            if l>1.75:
                for j in range(4):
                    p=o+Z*(l+(j+.5)*(h-l)/4)
                    beam(p+d*a,p+d*b,.16,.027,wood,.589,.003,n*.876-Z*.483)
                continue
            for i in range(1,8):
                p=o+d*(a+(b-a)*i/8)
                bamboo(p+Z*l,p+Z*h,.015,.688)
            # Slatted shutters fold outward around the jambs.
            group('Chop_go')
            if n.y>-.99 or a>1:group('Chop_go_'+str(len([k for k in groups if k.startswith('Chop_go')])))
            for x,s in [(a,-1),(b,1)]:
                origin=o+d*x+n*.128+Z*(l+.046);axis=d*(s*.981)+n*.194 if n.y<-.99 else d*(s*.682)+n*.731
                w=(b-a)/2-.018
                for e in [0,w]:
                    p=origin+e*axis
                    beam(p,p+Z*(h-l-.092),.071,.045,teal,1.23,.006,axis)
                for i in range(12):
                    p=origin+Z*((i+.5)*(h-l-.092)/12)
                    beam(p,p+axis*w,.084,.031,green if i%4 else teal,u(.921,1.42),.004,(Z*.845+axis.cross(Z)*.535))
                for z in [.078,h-l-.17]:
                    p=origin+Z*z
                    beam(p,p+w*axis,.063,.092,teal,1.34,.006)
                    rod(p-Z*.054,p+Z*.054,.019,iron,10)
                    rod(p-n*.099,p,.013,iron,8)
                    beam(p,p+axis*(w*.41),.011,.036,'metal:494138',.84,.002,n*s-axis*axis.dot(n*s))
                    for rivet in [.08,.33]:
                        v=p+axis*w*rivet
                        rod(v-Z*.021,v+Z*.021,.006,'metal:ab8954',8)
            group('Vach_dat_va_khung')
        span(t,width,F,2.844)
    wall((-W,0,0),X,W*2,[(.639,1.711,1.205,2.17),(W+E-H-.051,W+E+H+.051,F,2.392),(5.151,5.957,1.205,2.17)])
    wall((W,0,0),Y,D,[(.722,2.076,1.139,2.164)])
    wall((-W,D,0),-Y,D,[(1.569,2.929,1.163,2.133)])
    wall((W,D,0),-X,2*W,[(.221,1.986,2.032,2.57),(4.287,5.556,1.32,2.17)])
    for y in [0,D]:
        box(0,y,2.771,6.957,.159,.176,wood,.52,.009)
        for x in [-W,-.893,1.42,W]:
            box(x,y,1.49,.162,.163,2.797,wood,.61,.011)
            bind((x,y,2.609),Z,.119,3)
    for x in [-W,W]:
        box(x,D/2,2.725,.168,D+.294,.174,wood,.617,.01)
        face([(x,0,2.789),(x,D,2.789),(x,D/2,4.452)],'reedmat',[(0,0),(3.83,0),(1.916,1.46)],.864)
        for i in range(1,14):
            y=D*i/14
            rod((x,y,2.786),(x,y,2.79+min(y,D-y)*.74),.029,wood,9,.682)
        for y in [0,D]:beam((x,y,2.764),(x,D/2,4.434),.142,.122,wood,.634,.006)
        box(x,D/2,3.273,.11,3.075,.093,wood,.631,.006)
    group('Lan_can')
    posts=[-3.038,-.91,1.415,3.035]
    box(0,-P,2.324,6.968,.16,.159,wood,.636,.011)
    for x in posts:
        rod((x,-P,F),(x,-P,2.37),.085,wood,15,.688)
        for h in [.301,1.264,2.149]:bind((x,-P,h),Z,.087,4)
        for s in [-1,1]:
            if abs(x+s*.404)<3.211:
                beam((x,-P,1.929),(x+s*.417,-P,2.274),.084,.084,wood,.649,.008)
        block(x,-P,.151,.15)
    for a,b in [posts[:2],posts[2:]]:
        for z in [.39,.979]:bamboo((a,-P,z),(b,-P,z),.046,.787)
        for i in range(1,12):
            x=a+(b-a)*i/12
            rod((x,-P,.397),(x,-P,.972),.021,wood,10,.735)
            for h in [.496,.879]:ring((x,-P,h),.023,.006,rope,9)
        block((a+b)/2,-P,b-a,.085)
    group('Mai_thao_roi')
    w=W+.635;y=D/2
    roof_plane((-w,-.574,2.762),(w,-.574,2.762),(w,y,4.583),(-w,y,4.583),10)
    roof_plane((w,D+.603,2.762),(-w,D+.603,2.762),(-w,y,4.583),(w,y,4.583),10)
    roof_plane((-w,-2.223,2.322),(w,-2.223,2.322),(w,-.076,2.934),(-w,-.076,2.934),7)
    ridge_cap((-w-.036,y,4.614),(w+.036,y,4.614),.169)
    box(0,y,4.348,w*2,.157,.182,wood,.616,.011)
    for x in [-W,-.893,1.42,W]:
        box(x,y,2.741,.128,D+.395,.169,wood,.65,.008)
        rod((x,y,2.805),(x,y,4.362),.075,wood,12,.521)
        bind((x,y,3.89),Z,.079)
        for yy in [0,D]:
            beam((x,yy,2.724),(x,y,4.33),.121,.122,wood,.493,.007)
            beam((x,(yy+y)*.5,2.801),(x,y,4.027),.094,.094,wood,.534,.007)
        beam((x,-1.893,2.234),(x,-.015,2.769),.109,.118,wood,.666,.009)
def fishing():
    group('Vong')
    # Bunched cloth suspended between the column and its neighbour on the porch.
    a=V((-2.993,-1.537,1.463));b=V((-.91,-1.538,1.431))
    for x in [-3.038,-.91]:bind((x,-P,1.45),Z,.088,5)
    axis=(b-a).normalized();n=Z.cross(axis)
    def pt(t,s):
        k=sin(pi*t)
        return a.lerp(b,t)+n*(k**.712*(.395+.253*s))+Z*(k*(-.738+.184*s*s+.013*cos(13*s+t*3)))
    rows=[[pt(i/44,(j-12)/12) for i in range(45)] for j in range(25)]
    surface(rows,'khan')
    for row in [rows[0],rows[-1]]:tube(row,.009,'862f28',7)
    for i in range(9):
        s=(i-4)/4
        for t,h in [(0,.113),(1,.891)]:tube([pt(t,0),pt(h,s)],.005,rope,5)
    for t,x,h in [(0,-3.038,.052),(1,-.91,.947)]:
        p=pt(t,0);q=pt(h,0)
        ring(p,.031,.006,'metal:705a42',16,Y)
        tube([V((x,-P,1.45)),p,q],.014,rope,8)
        bind(p.lerp(q,.64),q-p,.028,3)
    for s in [-.922,.922]:
        tube([pt(i/44,s)+Z*.002 for i in range(45)],.0027,'e0bf85',5)
    for t in [.134,.287,.46,.65,.84]:block(*pt(t,0)[:2],.365,.414)
    group('Luoi_chai')
    # Each half-step hits a knot. Both ends of every cut mesh are seized
    # to the selvedge, including incomplete diamonds at the two edges.
    cols=22;steps=20
    def net(s,t):
        sag=sin(pi*s)
        return V((1.486+s*1.482+.043*t*sin(8*s+1),-1.748-.043*sin(s*7+t*3)-.052*t-.026*sin(14*s+t*2)*t,1.932-.279*sag-t*(.807+.069*cos(8*s)+.052*sin(s*11))))
    for sign in [-1,1]:
        for i in range(-steps//2,cols+steps//2+1):
            r=[net(s,j/steps)for j in range(steps+1) if 0<=(s:=(i+sign*j*.5)/cols)<=1]
            if len(r)>1:tube(r,.00192,pick(['c0b392','bdab8d','ddd1aa']),4)
    for j in [0,1]:
        tube([net(j,k/steps)for k in range(steps+1)],.0058,'coir:ab9162',6)
        line=[net(i/(cols*2),j)for i in range(cols*2+1)]
        tube(line,.008,rope,7)
        for i in range(2,cols*2,4):
            p=line[i];ax=(line[i+1]-line[i-1]).normalized()
            if j:
                ring(p-Z*.018,.017,.004,'metal:836247',12,Y)
                lathe(p-Z*.038,[(.009,-.017),(.014,0),(.006,.012)],'metal:625b50',9)
            else:
                lathe(p,[(.012,-.049),(.027,-.036),(.032,-.022),(.031,.021),(.025,.038),(.013,.049)],'wood:f4c987',11,ax,u(1.18,1.64))
                for h in [-.052,.052]:ring(p+ax*h,.011,.004,rope,8,ax)
    for s,x in [(0,1.415),(1,3.035)]:
        tube([net(s,0),V((x,-P,1.966))],.011,rope)
        bind((x,-P,1.966),Z,.089,3)
    group('Chan_lua')
    # Stagger brick joints and progressively blacken the two flues.
    box(2.011,4.308,1.034,1.876,.066,1.658,'grit',.33)
    for j in range(12):
        for i in range(8+j%2):
            a=max(0,i-.5*(j%2));b=min(8,i+1-.5*(j%2))
            x=1.071+(a+b)*.1175
            soot=sum(exp(-((x-center)/.347)**2) for center in [1.514,2.423])
            box(x,4.294,.274+j*.138,(b-a)*.235-.007,.095,.131,'clay:ae6747',u(.584,.947)*(1-.78*soot*min(1,j/6)),.005)
    box(2.011,4.29,1.877,1.891,.112,.035,'grit',.42,.004)
    group('Bep_cui')
    for i in range(6):
        box(1.222+i*.30,3.011,.244,.297,.161,.076,'grit',.65,.005)
    for x in [1.514,2.423]:
        for j in range(26):
            p=V((x+u(-.146,.146),u(3.015,3.463),.285))
            r=u(.003,.015)
            lathe(p,[(r,0),(r*.64,r*.56)],pick(['332b24','a09887','5c5448']),5)
    # Keep the vessel's foot on the shelf while giving the lid headroom.
    for m in groups['Vo_2'].values():
        for v in m[0]:v.z=.406+(v.z-.406)*.944
    group('Khan_treo')
    for y in [.54,1.236]:
        box(-3.034,y,1.913,.098,.078,.153,wood,.61,.006)
        for z in [1.864,1.962]:
            rod((-3.002,y,z),(-2.979,y,z),.008,iron,8)
    group('Phen_ngan')
    for y in [2.934,4.219]:
        box(-1.062,y,F+.023,.339,.088,.046,wood,.54,.007)
        for s in [-1,1]:
            beam((-1.062+s*.145,y,F+.04),(-1.062+s*.022,y,F+.181),.031,.024,wood,.77,.002)
    group('Choi')
    a=V((1.409,-.349,F+.383))+V((.145,.215,.966)).normalized()*.776
    rod((1.464,-.048,1.496),(1.464,-.214,1.514),.013,wood,10)
    tube([a-X*.018,V((1.45,-.19,1.523)),V((1.48,-.19,1.523)),a+X*.018],.004,rope,6)
    bind(a,(.145,.215,.966),.021,3)
    group('Coc_tram')
    for x in [-3.035,-.92,1.308,3.035]:
        for y in [-P,0,2.16,D]:
            for z in [-.219,-.893]:
                p=V((x,y-.167,z))
                rod(p-Y*.016,p+Y*.342,.012,'metal:615444',9)
                for dx in [0,.322]:
                    lathe(p+Y*dx,[(.017,-.018),(.017,-.004),(.029,-.004),(.029,.003)],'metal:806645',8,Y)
    group('Bac_ben')
    for y in [-1.72,-.489]:
        for x in [3.266,4.269,5.378]:
            h=F-(x-3.225)*.508
            bind((x,y,h+.326),Z,.061,3)
            rod((x,y-.074,h-.099),(x,y+.074,h-.099),.014,'metal:645444',8)
    group('San_rua')
    for y in [-2.55,-.1,1.64]:
        box(6.199,y,-1.113,1.739,.115,.127,wood,.54,.007)
        for s,x in [(1,5.44),(-1,6.962)]:
            beam((x,y-.089,-1.41),(x+s*.389,y-.089,-1.118),.073,.089,wood,.51,.005)
    group('Mai_thao_roi')
    # Split and weather the exposed ends under the apron.
    for i in range(520):
        x=u(-3.726,3.726)
        z=2.292-.032*cos(x*.42)-.008*sin(17*x-11.115)
        p=V((x,-2.18,z+u(.017,.143)))
        q=p-Y*u(.081,.198)-Z*u(.066,.149)+X*u(-.028,.028)
        a=X*u(.003,.009)
        face([p-a,p+a,q+.2*a,q-.64*a],pick(['997442','c59d67','7e5e37','c7a471']),light=u(.61,.99))

def prepare():
    global groups,anchors,bounds
    rng.seed(4661)
    inside();yard()
    for key in ['Nen_dap','Cui_ngoai','Bui_mon_va_co','Mon_trai','Mon_phai','Sap_tre','Thung_bi','Nia_tre','Chau_trai']:
        groups.pop(key,None);anchors.pop(key,None)
    def move(keys,dx,dy,dz=0):
        v=V((dx,dy,dz))
        for name in keys.split():
            for m in groups[name].values():m[0]=[p+v for p in m[0]]
    move('Lu_nuoc Gao_dua',.101,.201)
    move('Den_dau',-4.495,0)
    move('Chum_nho',2.946,1.748,-1.085)
    move('Chau_phai',-9.064,.037,.431)
    move('Gio_ca',7.94,.221,-1.085)
    # Keep the shallot peg in front of the porch post, clear of the folding shutters.
    move('Guoc_moc',-.188,.126)
    bounds=[]
    for key in ['Giuong_chieu','Chan_bat','Ruong_ao','Ghe_trong','Ghe_ngoai','Ban_tra','Bep_cui','Ke_bep','Phen_ngan','Lu_nuoc','Chum_nho','Chau_phai','Gio_ca']:
        pts=np.array([v for prim in groups[key].values() for v in prim[0]])
        bounds.append([*pts.min(0)[:2],*pts.max(0)[:2],0])
    doors();lower();frame();fishing();sampan();foliage()
    for key in groups:
        for m in groups[key].values():m[0]=[p+Z*lift for p in m[0]]
        anchors[key]+=Z*lift
    outside=catalog[1]
    outside[:]=[x for x in outside if all(k in groups for k in x[1])]
    for x in outside:
        if x[0]=='Nền và bậc':x[0]='Sàn ván'
        if x[0]=='Khung và vách':x[0]='Khung gỗ và vách'
    outside[:0]=[sel('Xuồng ba lá','Xuong_ba_la Mai_cheo',25),sel('Mái chèo','Mai_cheo',15),
        sel('Lờ cá','Lo_ca',53),sel('Lưới chài','Luoi_chai',-12),sel('Võng vải','Vong',-35),
        sel('Bến và cầu thang','Bac_ben San_rua',32),sel('Thau rửa','Thau_rua',-22),
        sel('Cầu ván','Cau_van',42),sel('Cọc tràm và giằng','Coc_tram',28),sel('Lan can hiên','Lan_can'),
        sel('Bụi dừa nước','Dua_nuoc'),sel('Cửa chớp','Chop_go'),sel('Bông súng','Bong_sung'),sel('Dây neo','Day_neo')]
    catalog[0].append(sel('Tường gạch sau bếp','Chan_lua'))
    for name,keys,_ in sum(catalog,[]):assert all(k in groups for k in keys),name

def build():
    if os.getenv('BUILD','1')=='1':
        prepare();export()
        plan=json.loads((studio/'plan.json').read_text())
        plan.update(catalog=catalog,center=[0,.334,2.459],span=21.4,floorLift=lift)
        (studio/'layout.json').write_text(json.dumps(plan,ensure_ascii=False,separators=(',',':')))
    if os.getenv('SAVE','1')=='1' or os.getenv('RENDER','1')=='1':load_house()
    if os.getenv('RENDER','1')=='1':
        file=root/'photos.py'
        exec(compile(file.read_text(),str(file),'exec'),globals())
        render_views()
if __name__=='__main__' and not os.getenv('PARTS'):build()
