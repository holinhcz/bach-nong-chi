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
def head(y):return .928-.34*y
def frame():
    group('Coc_tre')
    for x in [-.64,.64]:
        for y in [-.4,.4]:
            cane((x,y,0),(x,y,head(y)),.037)
            bind((x,y,.076),Z,.037,3)
            bind((x,y,head(y)-.094),Z,.037,3)
        cane((x,-.46,head(-.46)),(x,.46,head(.46)),.025)
        cane((x,-.41,.11),(x,.41,.11),.024)
    for y in [-.4,.4]:
        cane((-.716,y,head(y)-.045),(.716,y,head(y)-.045),.028)
    group('San_nua')
    for y in [-.371,0,.371]:
        cane((-.66,y,.109),(.66,y,.109),.031)
    for i in range(-12,13):
        box(i*.048,0,.151,.044,.79,.024,pick(['wood:ae8545','wood:c3a063','wood:976e3d']),u(.72,1),.004)
    group('Vach_nan')
    for x in [-.49,-.054]:
        cane((x,-.403,.112),(x,-.403,1.036),.024)
    for y in [-.409,.409]:
        for x1,x2 in ([(-.65,-.49),(-.054,.65)] if y<0 else [(-.65,.65)]):
            for z in [.195,head(y)-.165]:
                cane((x1,y,z),(x2,y,z),.017)
            count=round((x2-x1)/.055)
            for i in range(count):
                x=x1+(i+.5)*(x2-x1)/count
                cane((x,y*1.057,.137),(x+u(-.008,.008),y*1.057,head(y)-u(.041,.081)),u(.012,.017))
    for x in [-.64,.64]:
        for i in range(14):
            y=(i-6.5)*.055
            cane((x,y,.13),(x+u(-.009,.009),y,head(y)-.014),u(.012,.016))
        for z in [.204,.59]:
            cane((x*1.039,-.43,z),(x*1.039,.43,z),.016)
            for y in [-.39,.39]:bind((x*1.039,y-.012,z),Y,.017,2)
    # A low windbreak made of split bamboo woven around the verticals.
    for start,side,normal,count,high in [(V((-.635,.408,0)),X,Y,23,14),(V((.64,-.385,0)),Y,X,14,10),(V((-.64,-.385,0)),Y,-X,14,8)]:
        for i in range(high):
            row=[]
            for j in range(-1,count+1):
                q=start+side*((j+.5)*.055)+normal*(.022*(-1)**(j+i))+Z*(.202+.032*i+u(-.002,.002))
                row.append([q-Z*.015,q+Z*.015])
            surface(row,pick(['997239','b18c4a','ba994e','967643']),lights=u(.71,1))
    group('Cau_dau')
    for x in [-.61,.61]:
        cane((x,-.27,.398),(x,.34,.398),.017)
    cane((-.654,-.064,.435),(.654,-.064,.435),.024)
    for x in [-.61,.61]:bind((x-.017,-.064,.435),X,.024,3)
    group('Cua_phen',(-.49,-.479,.17))
    for i in range(9):
        x=-.49+.054*i
        cane((x,-.479,.169),(x+u(-.003,.003),-.479,u(.901,.942)),.014)
    for z in [.23,.846]:
        cane((-.51,-.504,z),(-.019,-.504,z),.015)
        for x in [-.48,-.067]:bind((x-.012,-.504,z),X,.015,2)
    cane((-.47,-.502,.244),(-.07,-.502,.83),.012)
    group('Lat_buoc')
    for z in [.23,.846]:
        for dz in [-.008,0,.008]:
            tube([V((-.49+.033*cos(a),-.441+.063*sin(a),z+dz)) for a in np.linspace(0,tau,19)],.004,'96682f',6)
def bedding():
    x=.383;y=.177
    group('O_rom')
    basket(x,y,.166,.186,.104)
    lathe((x,y,.198),[(.137,0),(.168,.046),(.143,.061),(.089,.034),(.011,.031)],'straw',23)
    # Irregular tangential wisps around a depressed centre.
    for i in range(206):
        a=u(0,tau);v=radial(a);w=Z.cross(v)
        r=u(.029,.169)
        q=V((x,y,.232+.038*(r/.16)**2+u(-.005,.014)))+r*v
        l=u(.029,.10)
        tone=pick(['926033','d7ab58','f5cd7c','c5954c','f1d88d'])
        surface([[q+w*t*l+v*(s*.0026-.012*t*t)+Z*(.008*t*t+.003*s) for s in [-1,1]] for t in [-1,0,1]],tone)
    group('Trung_ga')
    for i in range(3):
        a=i*2.17
        p=V((x,y,.261))+radial(a)*(.053 if i<3 else 0)
        d=(Z*u(.02,.52)+radial(a+.78)).normalized()
        lathe(p,[(.021*(1-.135*cos(t))*sin(t),-.03*cos(t)) for t in np.linspace(.018,pi-.018,14)],pick(['f7e9ce','ffefdb','d49961','f0c59b']),17,d)

    group('Rom_vun')
    for i in range(240):
        p=V((u(-.55,.49),u(-.334,.287),.165+u(0,.004)))
        a=radial(u(0,tau))
        face([p,p+Z.cross(a)*.004,p+a*u(.04,.09)+Z*.004],pick(['bf9247','80552d','d6ae57']))
def feed():
    group('Bat_sanh')
    for x,r in [(.122,.131),(.433,.107)]:
        lathe((x,-.643,0),[(.01,0),(.56*r,0),(.6*r,.014),(.86*r,.044),(r,.087),(r,.095),(.93*r,.097),(.76*r,.05),(.5*r,.025),(.01,.025)],'wood:ae5431',28)
        ring((x,-.643,.088),r,.004,'a25933',32)
        if x>.3:
            lathe((x,-.643,.074),[(.78*r,-.014),(.862*r,0)],'89aaa3',32)
        else:
            lathe((x,-.643,.055),[(.101,0),(.001,.012)],'b38540',26,cap=False)
            for i in range(360):
                v=radial(u(0,tau));d=u(0,.10)
                q=V((x,-.643,.069-d*.12))+v*d
                rod(q,q+radial(u(0,tau))*.009,.0026,pick(['c09a53','edc978','936936']),5)
def thatch():
    group('Mai_la')
    def base(x,t):
        y=.576-1.183*t
        return V((x,y,head(y)+.124-.019*sin(pi*t)+.011*sin(7*x+t)))
    n=V((0,.34,1)).normalized()
    for i in range(-3,4):
        x=i*.236
        cane(base(x,0)-n*.102,base(x,1)-n*.102,.023)
    for j in range(6):
        t=.018+j*.192
        cane(base(-.84,t)-n*.056,base(.84,t)-n*.056,.018)
    surface([[base(i*.084,j/8)-n*.032 for i in range(-10,11)] for j in range(9)],'straw',lights=.61,rev=True)
    for j in range(5):
        shade=u(.84,1.03);phase=u(0,3.14)
        def straw(x,t):
            drift=.13*cos(x*5+j)+.11*cos(x*16+phase)+.024*sin(41*x+j)+.055*cos(90*x+phase)
            f=(j+t+drift)/5
            return base(x,f)+n*(.014+.072*exp(-1.32*max(t,0))+.008*cos(13*x+phase)+.004*sin(51*x+j))
        rows=[];uv=[];ls=[]
        for t,l in [(-.029,.51),(.037,.98),(.432,1),(1.34,.84)]:
            row=[]
            for i in range(73):
                x=(i-36)*.0236
                q=straw(x,t)
                if t<0:q-=n*(.118 if j==0 else .058)
                row.append(q);ls.append(l*shade*u(.86,1.06));uv.append((x*.72+phase,.19+t*.29))
            rows.append(row)
        surface(rows,'straw',uv,ls,True)
        for i in [0,-1]:face([r[i] for r in rows],aged)
        for i in range(202 if j else 360):
            x=u(-.837,.837);dx=u(-.012,.012);w=u(.001,.006)
            q=straw(x,.029)+n*u(-.026,.002)
            a=straw(x+dx,.47)+n*.004
            b=q+V((dx,u(.005,.055),-u(.012,.075 if j==0 else .047)))
            surface([[a-X*w,a+X*w],[q-X*w,q+X*w],[b-X*w*.24,b+X*w*.24]],pick(['946331','cb9751','d4a665','a37346','886438','dcbb7c']),lights=shade)

    # Fold the exposed straw over a bamboo rail on the uphill edge.
    def lip(x):
        return base(x,1.062)+n*(.045+.008*cos(x*22))
    tube([lip(i*.021) for i in range(-40,41)],.066,'straw',13)
    for i in range(480):
        x=u(-.836,.836)
        w=u(.001,.005)
        q=lip(x)
        ends=[q+Y*.145+Z*.02,q+Z*u(.058,.079),q-Y*u(.063,.086),q-Y*u(.061,.094)-Z*u(.033,.096)+X*u(-.018,.018)]
        surface([[p-X*w,p+X*w] for p in ends],pick(['997539','d5b372','b69859','bb985a','e5c98c']))
    cane(lip(-.87)-Y*.073,lip(.87)-Y*.073,.014)
    for i in range(-4,5):
        for dx in [-.006,.006]:
            ring(lip(i*.196)+X*dx,.083,.004,'855629',17,X)
    for x in [-.824,.824]:
        cane(base(x,0)-n*.023,base(x,1)-n*.023,.029)
    for t in [.091,.903]:
        tube([base(i*.085,t)+n*.081 for i in range(-10,11)],.017,'wood:b09057',9)
        for x in [-.708,0,.708]:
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
