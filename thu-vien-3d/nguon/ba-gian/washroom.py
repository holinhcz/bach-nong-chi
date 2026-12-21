"""Cement yard and a private washroom on the west side of the rear kitchen."""
bath_left,bath_right=-W,-2.08
cement='grit:d4e0ec'
porcelain='glaze:f1ead7'

def washroom():
    a,b=bath_left,bath_right
    x=(a+b)/2
    group('San_xi_mang')
    # Cement floats over the shared base, falling slightly towards the side drains.
    box(0,(D+rear+.18)/2,.095,2*W+.36,rear+.18-D,.19,cement,.78,.014)
    def slab(l,r,y,t):
        sheet((l,y,F-.002),X*(r-l),Y*(t-y),max(4,round((r-l)*9)),max(4,round((t-y)*9)),cement,2.9,1.36,.001,
              lambda p,i,j:.94+.047*sin(3*p.x+1.4*p.y)-.13*exp(-min(i,1-i,j,1-j)*30))
    slab(-W-.18,W+.18,D+.186,front-.181)
    slab(b-.05,left+.12,front-.181,rear+.18)
    for xx in [-4.39,4.39]:
        for k in range(7):
            yy=D+.345+k*.309
            box(xx,yy,F,.108,.302,.008,'grit',.38,.003)
            for i in range(7):box(xx,yy+(i-3)*.041,F+.005,.09,.018,.009,iron,.72,.002)
    for xx in (-2.87,-.94,1.02,3.12):
        box(xx,6.188,F-.001,.006,2.17,.002,'grit',.52)
    group('Nha_tam')
    slab(a-.18,b-.05,front-.181,rear+.18)
    plaster((a,front,0),X,b-a,2.54,[(.38,1.29,F,2.26)],hearth=())
    plaster((b,rear,0),-X,b-a,2.54,[(.4,1.91,2.004,2.38)],hearth=())
    plaster((a,rear,0),-Y,rear-front,2.54,[(.91,2.36,2.014,2.39)],hearth=())
    plaster((b,front,0),Y,rear-front,2.54,[],hearth=())
    for xx in (a,b):
        for yy in (front,rear):post(xx,yy,2.555,.098)
        beam((xx,front-.1,2.49),(xx,rear+.1,2.49),.21,.145,wood,.61,.009)
    for yy in (front,rear):
        beam((a-.11,yy,2.483),(b+.11,yy,2.483),.209,.14,wood,.64,.008)
        peak=(x,yy,3.32)
        face([(a,yy,2.5),(b,yy,2.5),peak],'split',[(0,0),(1.3,0),(.65,.54)],.7)
        for xx in (a,b):beam((xx,yy,2.5),peak,.086,.111,wood,.6,.006)
    # Raised wet-area skirting and trapped floor drain.
    for xx in [a+.116,b-.116]:box(xx,9.31,.39,.038,3.49,.37,cement,.86,.006)
    box(x,rear-.116,.39,b-a-.21,.04,.37,cement,.86,.006)
    box(-2.48,8.76,.206,.18,.18,.006,'2f302c')
    for j in range(8):box(-2.48,8.76+.022*(j-3.5),.211,.18,.012,.008,'steel',.39)
    # External sliding door, upper track and retaining pins.
    box(-3.07,front-.219,2.37,2.23,.105,.104,wood,.63,.009)
    box(-3.07,front-.275,2.35,2.17,.016,.034,iron)
    for xx in [-4.1,-3.02,-2.18]:
        box(xx,front-.155,2.39,.084,.16,.09,wood,.53,.006)
    group('Canh_tam')
    cx=-3.535
    box(cx,front-.208,1.26,1.025,.018,2.064,wood,.28)
    for i in range(8):box(cx+(i-3.5)*.128,front-.234,1.26,.126,.042,2.063,wood,u(.52,.82),.004)
    for zz in [.354,1.217,2.17]:
        box(cx,front-.276,zz,1.015,.049,.091,wood,.56,.005)
        for xx in (cx-.423,cx+.423):rod((xx,front-.313,zz),(xx,front-.283,zz),.01,iron)
    for xx in (cx-.354,cx+.354):
        box(xx,front-.297,2.263,.051,.018,.215,iron)
        rod((xx,front-.293,2.356),(xx,front-.318,2.356),.04,iron)
    for yy,sgn in [(front-.258,-1),(front-.195,1)]:
        tube([(cx-.407,yy,1.31),(cx-.407,yy+sgn*.048,1.31),(cx-.407,yy+sgn*.048,1.12),(cx-.407,yy,1.12)],.013,bronze,10)
    group('Mai_tam')
    l,r=a-.32,b+.276
    s,t=front-.37,rear+.34
    roof_plane((l,s,2.45),(l,t,2.45),(x,t,3.403),(x,s,3.403),6)
    roof_plane((r,t,2.45),(r,s,2.45),(x,s,3.403),(x,t,3.403),6)
    ridge_cap((x,s-.04,3.43),(x,t+.04,3.43),.155)
    beam((x,s,3.222),(x,t,3.222),.12,.135,wood,.6,.008)
    for yy in [front,9.31,rear]:
        for xx in (a,b):beam((xx,yy,2.44),(x,yy,3.232),.093,.12,wood,.65,.01)
    # Glazed squat pan with recessed bowl, foot treads and raised splash guard.
    group('Ban_cau')
    cx,cy=-3.29,10.388
    box(cx,cy,.289,.974,1.026,.172,cement,.95,.024)
    box(cx,cy,.381,.637,.829,.043,porcelain,.97,.019)
    lathe((cx,cy,.402),[(.122,0),(.119,.009),(.123,.018)],'24201d',32)
    rows=[]
    for rx,ry,z in [(.085,.142,.019),(.121,.209,.04),(.139,.282,.086),(.159,.295,.092),(.18,.327,.071),(.182,.329,0)]:
        rows.append([V((cx+rx*cos(i*pi/24),cy+ry*sin(i*pi/24),.402+z)) for i in range(49)])
    surface(rows,porcelain,lights=.92)
    for side in [-1,1]:
        xx=cx+side*.247
        box(xx,cy,.433,.142,.58,.075,porcelain,.88,.016)
        for j in range(14):box(xx,cy+(j-6.5)*.037,.474,.117,.015,.009,porcelain,1,.004)
    box(cx,cy+.332,.49,.398,.045,.226,porcelain,.9,.02)
    block(cx,cy,.974,1.026)
    group('Be_nuoc')
    xx,yy=-2.592,8.388
    for s in [-1,1]:
        box(xx+s*.313,yy,.565,.074,1.136,.722,cement,1.01,.009)
        box(xx,yy+s*.531,.56,.584,.074,.71,cement,1.04,.008)
        box(xx+s*.313,yy,.935,.092,1.165,.04,porcelain,.78,.007)
        box(xx,yy+s*.531,.935,.547,.094,.04,porcelain,.78,.007)
    box(xx,yy,.816,.55,.98,.013,'glaze:49746b',.78)
    for r in [.073,.128]:ring((xx,yy+.24,.825),r,.002,'glass:8ab2aa',32)
    tube([(-2.25,yy+.24,.255),(-2.25,yy+.24,1.282),(xx,yy+.24,1.282),(xx,yy+.24,1.18)],.021,'steel',14)
    rod((xx+.114,yy+.24,1.28),(xx+.114,yy+.24,1.36),.023,bronze)
    box(xx+.114,yy+.24,1.36,.138,.029,.02,bronze,.84,.005)
    lathe((xx+.075,yy-.22,.776),[(.054,0),(.112,.04),(.135,.107),(.128,.115),(.115,.054),(.045,.019)],'coir:8b5e36',32)
    rod((xx,yy-.22,.864),(xx-.453,yy-.22,1.016),.018,wood)
    block(xx,yy,.70,1.136)
    # Half-height splash screen and towel rail.
    group('Vach_uot')
    box(-2.686,9.505,1.009,1.014,.106,1.608,cement,1.12,.01)
    box(-2.686,9.505,1.816,1.06,.138,.044,wood,.63,.006)
    block(-2.686,9.505,1.014,.106)
    for yy in [8.21,9.16]:rod((-4.276,yy,1.736),(-4.087,yy,1.736),.022,bronze)
    bamboo((-4.087,8.15,1.736),(-4.087,9.22,1.736),.027)
    towel=[]
    for j in range(27):
        t=j/26;ang=pi*min(1,max(0,(t-.418)/.164))
        towel.append([V((-4.087+.036*cos(ang)+.008*sin(1.7*i),8.29+.023*i,1.736+.039*sin(ang)-max(0,.418-t)*1.1-max(0,t-.582)*1.47)) for i in range(21)])
    surface(towel,'khan')
    catalog[1].extend([selection('Sân xi măng','San_xi_mang'),selection('Phòng tắm và vệ sinh','Nha_tam Canh_tam Mai_tam Ban_cau Be_nuoc Vach_uot',35)])
    catalog[0].extend([selection('Bệ xí','Ban_cau'),selection('Bể tắm và gáo','Be_nuoc')])

def wash_items():
    group('Ghe_tam')
    bench(-3.93,8.195,.405,.386,.297)
    block(-3.93,8.195,.405,.386)
