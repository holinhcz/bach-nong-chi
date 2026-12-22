"""Packed earth yard and a private washroom on the west side of the rear kitchen."""
bath_left,bath_right=-W,-2.08

def washroom():
    a,b=bath_left,bath_right
    x=(a+b)/2
    group('San_dat')
    # Open stone-lined runnel between the two drip lines, falling to the rear.
    y0,y1=front-.181,rear+.18
    mid=(left+b)/2
    lo,hi=mid-.116,mid+.116
    def base(l,r,start,level):
        box((l+r)/2,(start+y1)/2,level/2,r-l,y1-start,level,'earth',.76,.007)
    base(-W-.18,lo,D,.19)
    base(hi,W+.18,D,.19)
    base(lo,hi,D,.096)
    box(mid,(D+y0)/2,.143,hi-lo,y0-D,.094,'earth',.73,.005)
    def slab(l,r,y,t):
        sheet((l,y,.2047),X*(r-l),Y*(t-y),round((r-l)*9),round((t-y)*9),'earth',1.76,.797,.0015)
    slab(-W-.18,W+.18,D+.186,front-.181)
    slab(b-.05,lo,y0,y1)
    slab(hi,left-.181,y0,y1)
    for j in range(14):
        p=y0+(y1-y0)*j/14
        q=p+(y1-y0)/14
        for xx in (lo,hi):
            box(xx,(p+q)/2,.151,.057,q-p-.003,.108,'grit',.52+.06*sin(j),.006)
        beam((mid,p,.15-.003*j),(mid,q,.147-.003*j),.185,.026,'grit',.365+.042*cos(j),.003)
    for xx in (mid-.077,mid+.077):
        beam((xx,y0,.17),(xx,y1,.128),.021,.018,'earth:707344',.63,.004)
    group('Nha_tam')
    slab(a-.18,b-.05,front-.181,rear+.18)
    framed_wall((a,front,0),X,b-a,2.424,[(.38,1.29,F,2.26)],hearth=())
    framed_wall((b,rear,0),-X,b-a,2.424,[(.4,1.91,2.004,2.38)],hearth=())
    framed_wall((a,rear,0),-Y,rear-front,2.424,[(.91,2.36,2.014,2.39)],hearth=())
    framed_wall((b,front,0),Y,rear-front,2.424,[],hearth=())
    for xx in (a,b):
        for yy in (front,rear):
            with part('Nha_tam','Cot_tam',(xx,yy,F)) as first:
                if first:post(xx,yy,2.44,wall_role='corner')
                else:block(xx,yy,.22,.22)
        beam((xx,front+.106,2.49),(xx,rear-.106,2.49),.244,.145,wood,.61,.009)
    for yy in (front,rear):
        beam((a-.11,yy,2.483),(b+.11,yy,2.483),.244,.14,wood,.64,.008)
        peak=(x,yy,3.32)
        face([(a,yy,2.5),(b,yy,2.5),peak],'split',[(0,0),(1.3,0),(.65,.54)],.7)
        gable_trim((a,yy,2.5),(b,yy,2.5),peak,Y)
    # Removable split-bamboo duckboard in the washing area.
    for xx in [-3.65,-3.035]:
        beam((xx,7.908,.232),(xx,9.266,.232),.059,.051,wood,.62,.005)
    for i in range(19):
        yy=7.95+i*.071
        with part('Nha_tam','Nan_tam',(-3.348,yy,.271)) as first:
            if not first:continue
            box(-3.348,yy,.271,.789,.062,.031,'split',u(.68,.88),.005)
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
        with part('Mai_tam','Vi_tam',(x,yy,2.44)) as first:
            if not first:continue
            for xx in (a,b):beam((xx,yy,2.44),(x,yy,3.232),.093,.12,wood,.65,.01)
    # Dry privy. Two joists carry the boards above a recessed clay receptacle.
    group('San_go_xi')
    cx,cy=-3.29,10.388
    lathe((cx,cy,F),[(.15,0),(.205,.091),(.191,.147),(.164,.156),(.145,.143),(.125,.015)],'clay:78422c',40,Z,light=.54,cap=False)
    lathe((cx,cy,F),[(.128,.013),(.13,.018)],'271a11',32)
    for side in [-1,1]:
        for sign in [-1,1]:
            box(cx+side*.391,cy+sign*.398,.275,.087,.103,.146,wood,.59,.006)
        box(cx,cy+side*.398,.351,1.013,.093,.091,wood,.63,.008)
        box(cx+side*.171,cy,.356,.074,.716,.079,wood,.62,.007)
        for i in range(3):
            xx=cx+side*(.187+i*.119)
            box(xx,cy,.423,.115,1.011,.056,wood,u(.65,.82),.005)
            for sign in [-1,1]:
                rod((xx,cy+sign*.398,.45),(xx,cy+sign*.398,.453),.009,dark,9)
        box(cx,cy+side*.353,.423,.255,.305,.056,wood,.68,.005)
        box(cx+side*.253,cy,.468,.197,.439,.036,'split',.77,.006)
    block(cx,cy,.974,1.026)
    group('Lu_tam')
    xx,yy=-2.592,8.388
    # Pottery with a turned lip, throwing lines and a visible inner wall.
    lathe((xx,yy,F),[(.184,0),(.204,.018),(.196,.052),(.249,.122),(.301,.263),(.336,.435),(.334,.525),(.312,.615),(.262,.679),(.243,.704),(.257,.724),(.256,.745),(.246,.755),(.225,.752),(.216,.732),(.218,.704),(.24,.654),(.292,.586),(.308,.51),(.301,.368),(.205,.06)],'clay:934e30',64,light=.84,cap=False)
    for z,r in [(.045,.2),(.528,.334),(.549,.329),(.682,.261),(.73,.258)]:
        ring((xx,yy,F+z),r,.005,'clay:643620',56)
    lathe((xx,yy,F),[(.286,.579),(.291,.583)],'glaze:405040',48)
    # Coconut scoop rests across the mouth.
    lathe((xx+.097,yy,.9),[(.055,0),(.113,.04),(.123,.096),(.116,.099),(.105,.046),(.049,.011)],'coir:8b5e36',32)
    rod((xx+.013,yy,.978),(xx-.406,yy,.992),.016,wood)
    bind((xx-.034,yy,.98),X,.017,3)
    block(xx,yy,.682,.682)
    group('Phen_tam')
    for tx in [-3.152,-2.237]:
        bamboo((tx,9.505,F),(tx,9.505,2.095),.038)
    sheet((-3.15,9.505,.291),X*.913,Z*1.695,13,25,'reedmat',.86,.85,.004)
    for zz in [.32,1.125,1.972]:
        for ty in [9.476,9.534]:
            bamboo((-3.195,ty,zz),(-2.204,ty,zz),.021)
        for tx in [-3.152,-2.237]:bind((tx,9.505,zz),Z,.056,4)
    block(-2.686,9.505,1.014,.106)
    for yy in [8.21,9.16]:rod((-4.276,yy,1.736),(-4.087,yy,1.736),.022,bronze)
    bamboo((-4.087,8.15,1.736),(-4.087,9.22,1.736),.027)
    towel=[]
    for j in range(27):
        t=j/26;ang=pi*min(1,max(0,(t-.418)/.164))
        towel.append([V((-4.087+.036*cos(ang)+.008*sin(1.7*i),8.29+.023*i,1.736+.039*sin(ang)-max(0,.418-t)*1.1-max(0,t-.582)*1.47)) for i in range(21)])
    surface(towel,'khan')
    catalog[1].extend([selection('Sân đất đầm','San_dat'),selection('Phòng tắm và vệ sinh','Nha_tam Canh_tam Mai_tam San_go_xi Lu_tam Phen_tam',35)])
    catalog[0].extend([selection('Cầu tiêu sàn gỗ','San_go_xi'),selection('Lu sành và gáo dừa','Lu_tam')])

def wash_items():
    group('Ghe_tam')
    bench(-3.93,8.195,.405,.386,.297)
    block(-3.93,8.195,.405,.386)
