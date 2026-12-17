"""Rear cookhouse and roofed passage for the three-bay house, in metres."""
# Coordinates in the same frame as the main house, +Y towards the back garden.
left,right,front,rear=.16,5.66,7.46,11.16
path_x=2.04
opening=(1.632,2.546)
path_edges=(1.29,2.79)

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

def passage():
    group('Loi_bep')
    # Three courses of brickwork carry a continuous, flush terracotta path.
    center=(D+front)*.5
    box(path_x,center,.094,1.708,front-D-.368,.187,'earth',.68,.008)
    for i in range(5):
        for j in range(8):
            x=path_x+(i-2)*.324;y=center+(j-3.5)*.289
            box(x,y,.192,.319,.284,.026,'clay:'+pick(['ac593e','c37749','974931','b36842']),u(.68,1),.004)
    for s,x in zip([-1,1],path_edges):
        for i in range(8):
            box(x+s*.071,center+(i-3.5)*.277,.092,.122,.271,.182,'grit',u(.6,.9),.011)
        a=D+.323;b=front-.323
        for y in [a,b]:
            post(x,y,2.23,.062)
            beam((x,y,1.851),(x,center,2.209),.057,.066,wood,.73,.007)
            bind((x,y,2.06),Z,.069,3)
        beam((x,D+.12,2.189),(x,front-.12,2.189),.105,.091,wood,.61,.008)
        for z in [.477,.997]:
            bamboo((x,a,z),(x,b,z),.043,.82)
        for j in range(9):
            y=a+(j+.5)*(b-a)/9
            bamboo((x,y,.47),(x,y,1.003),.021,.774)
            for z in [.474,.986]:bind((x,y,z),Z,.043,2)
        block(x,center,.133,b-a)
    # A timber and woven bamboo screen protects the bed from the walking lane.
    group('Phen_buong_dong')
    x=2.406
    for y in [2.28,4.557]:
        bamboo((x,y,F),(x,y,2.357),.037)
        for z in [.457,1.197,2.17]:bind((x,y,z),Z,.046)
    for z in [.462,1.201,2.183]:bamboo((x,2.241,z),(x,4.595,z),.036,.74)
    sheet((x,2.276,.423),Y*2.284,Z*1.781,19,16,'reedmat',.85,.769,.006)
    block(x,3.42,.085,2.35)
    group('Mai_loi')
    a=D+.165;b=front-.174
    # Tuck the two low ends underneath the projecting eaves.
    roof_plane((path_x-.973,a,2.254),(path_x-.973,b,2.254),(path_x,b,2.465),(path_x,a,2.465),3)
    roof_plane((path_x+.973,b,2.254),(path_x+.973,a,2.254),(path_x,a,2.465),(path_x,b,2.465),3)
    ridge_cap((path_x,a,2.498),(path_x,b,2.498),.097)
    for y in [D+.323,center,front-.323]:
        beam((1.197,y,2.144),(2.883,y,2.144),.081,.084,wood,.59,.006)
        for x in path_edges:beam((x,y,2.144),(path_x,y,2.318),.071,.086,wood,.62,.007)
    # Opposite the utility window, a short rope supports a bamboo drying pole.
    group('Sao_phoi')
    for y in [a+.389,b-.389]:
        tube([(1.28,y,2.2),(.98,y,1.933),(.98,y,1.771)],.011,rope,7)
    bamboo((.98,a+.256,1.775),(.98,b-.256,1.775),.026,.884)
    for y in [a+.389,b-.389]:bind((.98,y,1.775),Y,.028,3)
    rows=[]
    for i in range(31):
        t=i/30
        ang=pi*min(1,max(0,(t-.438)/.124))
        z=1.775+.043*sin(ang)-max(0,.438-t)*.886-max(0,t-.562)*1.272
        rows.append([V((.98+.044*cos(ang)+.012*sin(j*1.31+t)*abs(t-.5)*2,center-.253+j*.023,z+.008*cos(j*1.31))) for j in range(23)])
    surface(rows,'khan')
    for row in [rows[0],rows[-1]]:
        tube(row,.0029,'d1ae79',6)
        for j,p in enumerate(row):tube([p,p+.002*X-Z*.023,p+Y*.004-Z*(.032+.005*cos(j))],.0016,cream,4)

def cookhouse():
    group('Nen_bep')
    w=right-left;d=rear-front;x=(left+right)/2;y=(front+rear)/2
    box(x,y,.097,w+.392,d+.386,.19,'earth',.76,.019)
    sheet((left-.181,front-.181,.2047),X*(w+.362),Y*(d+.362),48,32,'earth',1.76,.797,.0015)
    for s in [-1,1]:
        for i in range(19):
            xx=x+(i-9)*.309
            if s<0 and abs(xx-path_x)<.86:continue
            box(xx,y+s*(d/2+.184),.09,.303,.122,.172,'grit',u(.52,.815),.012)
        for i in range(13):
            box(x+s*(w/2+.19),y+(i-6)*.315,.091,.113,.31,.173,'grit',u(.49,.91),.011)
    group('Vach_bep_sau')
    # Large openings admit cross-drafts. Louvered smoke vent above the hearth.
    plaster((left,front,0),X,w,2.656,[(1.28,2.51,F,2.299),(3.096,4.681,1.243,2.084)],hearth=())
    plaster((right,rear,0),-X,w,2.656,[(.412,2.476,1.994,2.581)],hearth=(3.786,4.699))
    plaster((left,rear,0),-Y,d,2.656,[(1.146,2.497,1.19,2.13)],hearth=())
    plaster((right,front,0),Y,d,2.656,[(.933,2.34,1.133,2.103)],hearth=())
    for yy in [front,rear]:
        for xx in [left,2.94,right]:post(xx,yy,2.682,.088)
        beam((left-.158,yy,2.612),(right+.158,yy,2.612),.207,.127,wood,.591,.012)
    for xx in [left,right]:
        beam((xx,front-.12,2.596),(xx,rear+.12,2.596),.181,.149,wood,.533,.011)
        face([V((xx,front,2.625)),V((xx,rear,2.625)),V((xx,y,3.832))],
             'split',[(0,0),(2,0),(1,.81)],.744)
        for j in range(1,10):
            yy=front+j*d/10
            bamboo((xx,yy,2.619),(xx,yy,2.645+.656*min(yy-front,rear-yy)),.031,.721)
        bamboo((xx,front+.57,3.003),(xx,rear-.57,3.003),.039,.69)
    scar(4.92,front-.115,.69,.21,.12,X)
    scar(left-.115,8.796,.461,.143,.118,-Y)
    scar(right+.115,10.248,.691,.121,.187,Y)
    group('Mai_bep')
    a=left-.428;b=right+.427
    roof_plane((a,front-.465,2.586),(b,front-.465,2.586),(b,y,3.955),(a,y,3.955),8)
    roof_plane((b,rear+.472,2.586),(a,rear+.472,2.586),(a,y,3.955),(b,y,3.955),8)
    ridge_cap((a-.05,y,3.981),(b+.05,y,3.981),.169)
    beam((a,y,3.718),(b,y,3.718),.149,.164,wood,.58,.011)
    for xx in [left,2.94,right]:
        beam((xx,front-.182,2.523),(xx,rear+.182,2.523),.134,.153,wood,.564,.011)
        rod((xx,y,2.56),(xx,y,3.752),.071,wood,14,.586)
        for yy in [front,rear]:
            beam((xx,yy,2.546),(xx,y,3.768),.109,.114,wood,.585,.008)
            beam((xx,(yy+y)/2,2.548),(xx,y,3.197),.078,.082,wood,.61,.006)
        bind((xx,y,3.216),Z,.076,3)
        bind((xx,y,3.559),Z,.076,3)
    # A short heat shield of staggered, smoke-darkened fired brick.
    group('Tuong_chan_lua')
    for j in range(8):
        for i in range(8+(j%2)):
            lo=max(3.161,3.161+(i-.5*(j%2))*.264)
            hi=min(5.273,3.161+(i+1-.5*(j%2))*.264)
            burnt=sum(exp(-((.5*(lo+hi)-center)*3.94)**2) for center in [3.78,4.69])
            box((lo+hi)*.5,11.008,F+.058+j*.117,hi-lo-.005,.095,.112,'clay:aa6040',u(.495,.872)*(1-.659*burnt),.006)
    box(4.217,11.009,F+.94,2.116,.094,.027,'grit',.57,.004)


def kitchen_tools(place,obstacle):
    place(kitchen+' Gia_treo '+tools,2.258,6.75)
    place('Ke_bep Cui_bep Thot Dao_bep Gia_vi',2.48,6.528)
    place('Lu_nuoc Gao_dua',-1.488,8.871,suffix='_bep')
    for key in ['Bep_cui','Ke_bep','Lu_nuoc_bep']:obstacle(key)
    group('Ke_rua')
    x=.692;y=9.373;z=F+.625
    bench(x,y,.64,1.245,.625)
    for j in range(6):
        yy=y+.046+j*.091
        bamboo((x-.245,yy,z+.016),(x+.245,yy,z+.016),.014,.85)
        for s in [-1,1]:rod((x+s*.206,yy,z+.024),(x+s*.212,yy+.04,z+.225),.011,wood,8,.664)
    for s in [-1,1]:
        bamboo((x+s*.211,y+.001,z+.025),(x+s*.211,y+.558,z+.025),.017,.78)
    for j in range(4):
        p=V((x,y+.094+j*.091,z+.18));axis=V((0,1,-.187)).normalized()
        lathe(p,[(.063,-.015),(.068,-.013),(.07,-.004),(.101,.005),(.14,.026),(.149,.033),
                 (.148,.039),(.139,.039),(.101,.011),(.081,.006)],'glaze:eeeadd',42,axis)
        ring(p+axis*.04,.142,.0029,'glaze:245279',40,axis)
    group('Thau_men')
    p=V((x,y-.285,z))
    lathe(p,[(.143,0),(.165,.003),(.182,.019),(.222,.096),(.236,.129),(.25,.131),
             (.251,.137),(.232,.141),(.217,.107),(.175,.025),(.146,.011)],'glaze:b8d4ce',52)
    ring(p+Z*.136,.25,.005,'glaze:1a485c',52)
    ring(p+Z*.092,.22,.003,'glaze:2e6776',52)
    for i in range(6):
        a=i*pi/3
        v=radial(a);w=Z.cross(v)
        for h in [-1,1]:
            tube([p+Z*.0115+v*.026,p+Z*.0116+v*.065+w*.016*h,p+Z*.0115+v*.093],
                 [.001,.002,.001],'glaze:447783',6)
    group('Coi_da')
    x=4.52;y=7.978
    bench(x,y,1.42,.563,.53)
    z=F+.53
    p=V((x-.338,y,z))
    lathe(p,[(.093,0),(.121,.009),(.113,.061),(.15,.093),(.181,.2),(.172,.224),
             (.14,.223),(.125,.18),(.088,.107),(.056,.088)],'grit',32,light=.626)
    axis=V((.585,.038,1)).normalized()
    lathe(p+Z*.087,[(.032,0),(.046,.023),(.044,.066),(.027,.165),(.023,.292),(.034,.389),(.028,.418)],wood,22,axis,.75)
    basket(x+.292,y,z,.223,.129)
    for i in range(8):
        p=V((x+.292,y,z+.061))+radial(i*2.399)*(.122*sqrt(i/7))
        lathe(p,[(.011,-.033),(.028,-.024),(.032,.008),(.024,.025),(.01,.034),(.006,.045)],
              'skin:'+pick(['a25358','b15664','b77773']),20)
        tube([p+Z*.042,p+Z*.055,p+Z*.062+X*.005],[.006,.003,.0008],gold,5)
    group('Khap_gao')
    x=2.565;y=10.614
    vessel(x,y,F,1.207,'glaze:6d492b')
    p=V((x,y,F+.668*1.207))
    lathe(p,[(.171,0),(.201,.001),(.212,.015),(.204,.03),(.127,.034),(.016,.034)],wood,44,light=.784)
    for s in [-1,1]:
        box(x+s*.056,y,p.z+.054,.029,.052,.046,wood,.633,.005)
        rod((x+s*.056,y,p.z+.079),(x+s*.056,y,p.z+.09),.005,iron,9)
    box(x,y,p.z+.078,.179,.054,.023,wood,.706,.006)
    obstacle('Khap_gao')
    group('Den_bep')
    lantern(2.94,9.29,1.699)
    for prim in groups['Den_bep'].values():prim[0]=[p+Z*.275 for p in prim[0]]
    group('Cui_kho')

    # Keep logs off the wet ground on a pegged rack under the right eave.
    for xx in [6.01,6.35]:
        box(xx,9.173,.083,.081,1.22,.166,wood,.581,.006)
        for yy in [8.62,9.726]:
            rod((xx,yy,.007),(xx,yy,.743),.039,wood,12,.711)
    for j in range(5):
        for i in range(8-j):
            y=8.728+.127*i+.0635*j
            z=.166+.0635+.127*j*sqrt(.75)
            logwood((5.931,y,z),(u(6.492,6.625),y,z),.0635)
    for yy in [8.596,9.758]:
        beam((5.739,yy,1.075),(6.718,yy,.938),.055,.071,wood,.619,.007)
        beam((5.744,yy,.455),(6.485,yy,.965),.05,.069,wood,.535,.007)
    for i in range(13):
        y=8.479+i*.114
        beam((5.75,y,1.131),(6.752,y,.994),.111,.041,wood,u(.48,.779),.006)
    group('Bui_mon_va_co')
    for j in range(150):
        x=pick([-.223,6.051])+u(-.135,.132);y=u(7.336,11.392)
        if x>5 and 8.24<y<10:continue
        r=u(.014,.053)
        lathe((x,y,0),[(r,0),(r*.746,r*.65),(r*.24,r*.85)],'grit',6,light=u(.55,.871))
        if j%5:continue
        for i in range(12):
            a=radial(i*2.4);b=Z.cross(a)*.009
            p=V((x,y,.001));tip=p+a*u(.053,.154)+Z*u(.07,.247)
            mid=(p+tip)*.5+Z*.039
            face([p,mid-b,tip,mid+b],'leaf:738537',light=.81)
    # Keep existing rooms and the saved main-house objects independently accessible.
    catalog[0].extend([selection('Lu và gáo trong bếp','Lu_nuoc_bep Gao_dua_bep',-15),
        selection('Phên buồng đông','Phen_buong_dong',60),selection('Kệ úp đĩa','Ke_rua Thau_men',63),selection('Thau men','Thau_men',34),
        selection('Bàn giã gia vị','Coi_da',-26),selection('Khạp gạo','Khap_gao',-31),
        selection('Đèn dầu nhà bếp','Den_bep'),selection('Tường chắn lửa','Tuong_chan_lua')])
    catalog[1].extend([selection('Lối đi có mái','Loi_bep Mai_loi Sao_phoi',62),
        selection('Sào phơi khăn','Sao_phoi',54),selection('Nhà bếp phụ','Nen_bep Vach_bep_sau Mai_bep',37),
        selection('Mái nhà bếp','Mai_bep'),selection('Giá củi khô','Cui_kho',53)])

