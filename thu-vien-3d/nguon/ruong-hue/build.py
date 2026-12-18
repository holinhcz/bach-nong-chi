"""Nhà rường Huế. Z up, front at negative Y. Reuse the workshop fixtures and hinge layout."""
from pathlib import Path
here=Path(__file__).resolve().parent
common=here.parent/'co-nam-bo'/'build.py'
hue_entry,hue_script=__name__,__file__
__name__,__file__='workshop',str(common)
exec(compile(common.read_text(),str(common),'exec'))
__name__,__file__=hue_entry,hue_script
for component in ('frame.py','court.py'):
    file=here/component
    exec(compile(file.read_text(),str(file),'exec'))
walnut='wood:ab7150'
ironwood='wood:8e5038'
lim='wood:bc875c'
lime=ochre
def hue_floor():
    group('Gach_bat')
    box(0,2,.361,16.4,8.4,.048,'grit',.72)
    for i in range(55):
        for j in range(28):
            q=V((-8.2+(i+.5)*16.4/55,-2.2+(j+.5)*.3,F))
            face([q+X*.147*s+Y*.148*t for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]],
                 'clay:'+pick(['bf704b','c57a56','c68361','b66945']),light=u(.82,1.06))
    group('Nen_dap')

def main_house():
    group('Nen_dap')
    box(0,2,.168,16.4,8.4,.336,'grit',.85,.026)
    hue_floor()
    for i in range(3):
        h=.08+i*.103
        box(0,-2.475-.18*(2-i),h/2+.031,5.6,.55,h-.062,slate,.68,.007)
        for j in range(7):
            box((j-3)*.802,-2.475-.18*(2-i),h+.044,.8,.54,.088,slate,1,.013)
    group('San_gach')
    box(0,-6.4,.016,16.42,8.4,.032,'grit',.77)
    pave(-8.2,8.2,-10.6,-2.2,.082,.37,.83)
    group('Vach_dat_va_khung')
    for s,side in [(-1,'trai'),(1,'phai')]:
        start=5.25 if s>0 else -8
        wall(start,0,X,2.75,[(1.375,1.354,1.424,1.038)],plaster=True)
        wall(s*8,0,Y,6,[(2.86,1.48,1.46,1.06)],plaster=True)
        if s==1:group('Vach_go')
        wall(s*5.25,0,Y,6,[(1.43,1.136,F,2.22)])
        group('Vach_dat_va_khung')
        wall(start,6,X,2.75,[(1.375,1.42,1.54,1.044)],plaster=True)
    wall(-5.25,6,X,10.5,[(1.75,1.58,1.51,1.047),(9.61,1.285,F,2.25)])
    for s in [-1,1]:
        for z,h,c in [(.568,.356,'grit'),(.816,.089,creamstone),(2.811,.102,creamstone),(3.093,.24,ochre)]:
            box(s*6.625,0,z,2.724,.162,h,c,.86,.008)
            box(s*8,3,z,.162,6.018,h,c,.86,.008)
    for x in [-7.954,-5.25,-1.75,1.75,5.25,7.954]:
        for y in [-1.91,0,5.985]:
            if (x,y)==(-1.75,-1.91):group('Cot_hien')
            hue_post(x,y,3.394,.139 if y<0 else .132)
            group('Vach_dat_va_khung')
        beam((x,-2.218,3.342),(x,6.23,3.342),.171,.177,walnut,.95,.011)
        for s in [-1,1]:
            if abs(x+s*.6)<8.04:scroll(V((x,-1.91,2.956)),s*X,.666)
    for y in [-1.91,0,6]:
        box(0,y,3.384,16.28,.198,.21,ironwood,1,.009)
    for c in [-3.5,0,3.5]:
        lattice((c-1.52,0,2.663),X,3.04,.628,14)
        for s in [-1,1]:
            box(c+1.574*s,-.07,2.984,.122,.175,.723,walnut,.8,.006)
    for x in [-1.75,1.75]:
        hue_post(x,4.77,3.39,.144)
    for x in [-1.75,1.75]:
        box(x,5.868,1.737,.122,.19,2.699,walnut,.93,.007)
    # A timber rear leaf swings against the east partition. Bedroom doors
    # open into their own rooms, leaving the central aisle free.
    for key,ox,oy,rot,width,sign in [('Cua_hau',4.972,5.91,pi,1.217,1),
          ('Cua_buong_trai',-5.353,.899,pi/2,1.061,1),
          ('Cua_buong_phai',5.353,.899,pi/2,1.061,-1)]:
        group(key)
        for j in range(5):
            box((j+.5)*width/5,0,1.482,width/5-.002,.047,2.152,walnut,u(.78,1.04),.004)
        for dy in [-1,1]:
            for h in [.528,1.311,2.423]:
                box(width/2,.031*dy,h,width-.08,.034,.102,ironwood,1,.006)
            for x in [.052,width-.052]:
                box(x,.035*dy,1.482,.086,.044,2.136,lim,.82,.005)
            rod((width-.141,.044*dy,1.322),(width-.141,.084*dy,1.322),.018,brass,10)
            ring((width-.141,.081*dy,1.277),.052,.008,brass,20,Y)
        for h in [.535,1.31,2.417]:hinge(0,-.052,h,-1)
        shift(key,ox,oy,0,rot)
        motion.append([key,'private',sign*1.539,''])
    group('Vach_dat_va_khung')
    # Gathered cotton door curtains on timber rails, tied back clear of each bedroom threshold.
    for side in [-1,1]:
        x=side*5.157
        rod((x,.742,2.511),(x,2.11,2.511),.022,walnut,12)
        for s in [-1,1]:
            rows=[]
            for i in range(17):
                t=i/16
                width=.142+.302*abs(2*t-1)**1.48
                rows.append([V((x+(.018+.016*abs(2*t-1))*sin(j*pi/2),1.43+s*(.594-j*width/24),.435+t*2.079)) for j in range(25)])
            surface(rows,'khan',lights=.78)
            ring((x,1.43+s*.524,1.47),.083,.012,rope,18)

    seasons()
    eave()
    bang_khoa()
    keo()
    ngoi('Mai_thao_roi',0,2,17.7,9.7,3.316,2.65)
    for side in [-1,1]:silk_lantern(side*2.261,'Den_long_'+('trai' if side<0 else 'phai'))
    for s,side in [(-1,'trai'),(1,'phai')]:
        window('hien_'+side,6.625*s,0,0,1.354,1.424,1.038)
        window('hoi_'+side,8*s,2.86,s*pi/2,1.48,1.46,1.06)
        window('hau_'+side,6.625*s,6,pi,1.42,1.54,1.044)
    window('khach',-3.5,6,pi,1.58,1.51,1.047)
    group('Moc_hien')
    for x,z in [(-5.25,2.04),(5.25,1.896)]:
        rod((x,-1.91,z),(x,-2.193,z),.018,brass,10)
    for s in [-1,1]:
        beam((s*2.261,-1.91,3.274),(s*2.261,-1.61,3.274),.046,.049,eb)
    rod((2.948,-1.91,2.546),(2.948,-1.91,3.329),.012,brass)
    # Inlaid aprons along the two long edges of the tea table.
    group('Kham_oc')
    for s in [-1,1]:
        box(-3.5+s*.318,3.09,.935,.025,1.203,.119,ironwood,.91,.006)
        for j in range(9):
            q=V((-3.5+s*.332,3.09+(j-4)*.13,.935))
            for k in range(5):
                v=Y*cos(tau*k/5)+Z*sin(tau*k/5)
                tube([q,q+v*.026,q+v*.048],[.003,.008,.002],shell,6)
            rod(q-X*.006,q+X*.006,.009,brass)
    for j in [-1,1]:
        for z in [.46,.75,1.01]:
            box(-3.5+j*.32,3.09,z,.016,1.162,.012,brass)
def sap():
    group('Sap_gu')
    x,y=3.4,2.945
    for a in (-1,1):
        for b in (-1,1):
            p=V((x+a*.986,y+b*.687,F))
            tube([p,p+Z*.044,p-.048*(a*X+b*Y)+Z*.174,p+Z*.311,p+Z*.416],[.082,.102,.049,.093,.103],eb,14)
        box(x+a*.985,y,F+.321,.101,1.461,.178,cam,.99,.011)
        box(x,y+a*.695,F+.319,2.015,.119,.194,cam,1,.014)
        for j in range(-4,5):
            p=V((x+j*.194,y+a*.759,F+.313))
            ring(p,.071,.006,gilt,16,Y)
            bloom(p,.064,7,edge)
        box(x,y+a*.795,F+.424,2.236,.05,.029,edge,1,.004)
    box(x,y,F+.451,2.25,1.621,.108,teakwood,1,.016)
    obstacle('Sap_gu')
    for k in defs['tea'].split():
        copy_group(k,'Van_'+k,7.01,-.13,F+.505-1.035)
def table():
    group('Ban_an')
    x=.671;y=11.214
    for i in [-1,1]:
        for j in [-1,1]:
            p=V((x+i*.421,y+j*.923,F))
            lathe(p,[(.044,0),(.057,.031),(.034,.092),(.045,.21),(.045,.523),(.061,.633),(.052,.718)],walnut,12)
        box(x+.421*i,y,F+.639,.064,1.919,.128,walnut,.84,.009)
        box(x,y+.923*i,F+.639,.893,.07,.125,walnut,.8,.009)
        box(x,y+.921*i,F+.183,.85,.057,.065,walnut,.84,.005)
    box(x,y,F+.183,.065,1.847,.065,walnut)
    for j in range(-2,3):
        box(x+j*.206,y,F+.738,.204,2.111,.073,lim,u(.75,1.05),.009)
    obstacle('Ban_an')
    group('Ghe_dai')
    for s in [-1,1]:
        cx=x+s*.869
        for j in [-1,1]:
            for i in [-1,1]:
                box(cx+i*.121,y+j*.813,F+.205,.062,.072,.409,walnut,.89,.009)
            box(cx,y+j*.814,F+.163,.287,.058,.058,walnut,.88)
            box(cx+.094*j,y,F+.418,.185,1.95,.06,lim,.86,.009)
        box(cx,y,F+.158,.056,1.672,.062,walnut)
        block(cx,y,.381,1.95)
    group('Mam_com')
    z=F+.775
    for s in [-1,1]:
        for j in [-1,0,1]:
            bowl(x+s*.315,y+j*.702,z,1.202)
            for i in range(2):
                q=V((x+s*.31,y+j*.702+.141+i*.017,z+.006))
                rod(q-X*.115,q+X*.115,.005,ironwood,8)
    lathe((x,y,z),[(.205,0),(.236,.008),(.238,.026),(.225,.028),(.214,.013),(.019,.013)],brass,32)
    for j in [-1,0,1]:bowl(x,y+j*.128,z+.014,.85)
    for j in [-1,1]:
        lathe((x,y+j*.634,z),[(.091,0),(.101,.019),(.135,.128),(.115,.147),(.082,.161),(.023,.168),(.03,.192)],'glaze:91ae91',28)
        ring((x,y+j*.634,z+.134),.128,.006,'glaze:344f54',24)

def annex():
    group('Nha_ngang')
    box(3.175,11.05,.17,9.93,5.38,.34,'grit',.86,.025)
    pave(-1.79,8.14,8.36,13.74,F,.319,1.1)
    wall(-1.65,8.5,X,9.65,[(2.4,1.51,1.418,1.15),(6.01,1.468,F,2.29),(8.205,1.28,1.318,1.12)],3.105)
    wall(-1.65,8.5,Y,5.1,[(1.128,1.26,F,2.278)],3.105,True)
    wall(8,8.5,Y,5.1,[(2.14,1.38,1.381,1.119)],3.105,True)
    wall(-1.65,13.6,X,9.65,[(2.371,1.49,1.314,1.18)],3.105,True)
    for x in [-1.65,2.609,5.413,8]:
        for y in [8.5,13.6]:stone_post(x,y,3.144,.113,F)
        box(x,11.05,3.089,.159,5.422,.171,teakwood,.87,.007)
    for y in [8.5,13.6]:box(3.176,y,3.075,9.937,.151,.196,eb,1,.012)
    ngoi('Mai_bep',3.175,11.05,10.84,6.169,3.038,1.806)
    window('an',.75,8.5,0,1.51,1.418,1.15)
    window('bep',6.555,8.5,0,1.28,1.318,1.12)
    window('bep_hoi',8,10.64,pi/2,1.38,1.381,1.119)
    window('sau',.721,13.6,pi,1.49,1.314,1.18)
    group('Hanh_lang')
    box(4.36,7.28,.17,2.398,2.16,.34,'grit',.84,.009)
    pave(3.161,5.559,6.2,8.36,F,.298,1.04)
    for x in [3.37,5.35]:
        for y in [6.454,8.121]:stone_post(x,y,2.791,.084,F)
        box(x,7.28,2.734,.161,2.218,.15,teakwood)
    for y in [6.454,8.121]:box(4.36,y,2.77,2.31,.138,.144,teakwood)
    roof('Mai_loi',(4.36,7.308,0),X,Y,1.347,.574,2.94,.301,False)
    for x in [2.977,5.742]:box(x,7.282,.236,.37,1.477,.119,slate,.95,.013)
    table()
    group('Thong_gio')
    for x in [4.31,6.59]:
        for i in range(7):
            q=V((x+(i-3)*.22,13.516,2.702))
            box(*q,.218,.046,.249,slate,.247,.006)
            for a in [-1,1]:
                for b in [-1,1]:beam(q+Z*.118*a-Y*.029,q+X*.105*b-Y*.029,.039,.029,red)
    group('Ke_chen')
    x=2.842;y=11.487
    for j in [-1,1]:
        for i in [-1,1]:
            box(x+i*.223,y+j*.637,F+.456,.057,.056,.912,walnut,.89,.005)
        box(x,y+j*.637,F+.207,.503,.054,.062,ironwood)
    for h in [.231,.816]:
        box(x,y,F+h,.55,1.426,.047,lim,.84,.007)
        for j in range(4):
            bowl(x,y+(j-1.5)*.324,F+h+.024,1.33)
    obstacle('Ke_chen')
    group('Cuoi_bep')
    box(6.588,13.483,1.321,2.312,.134,1.868,'grit',.86,.012)
    for i in range(7):
        for j in range(4):
            box(6.588+(j-1.5)*.561,13.407,.526+i*.258,.552,.047,.252,'clay:b47348',u(.43,.78),.005)

def washing():
    group('San_nuoc')
    box(0,9.985,.064,16.42,7.55,.128,'grit',.79,.021)
    pave(-8.21,8.21,6.208,13.76,.177,.406,.946)
    group('San_rua')
    x=-5.094;y=7.795
    box(x,y,.245,1.742,1.091,.136,slate,.76,.019)
    for j in range(5):
        box(x+(j-2)*.337,y,.335,.328,1.039,.058,'grit',.97,.007)
    for s in [-1,1]:
        box(x+s*.832,y,.393,.082,1.059,.142,slate,.93,.01)
    box(x,y+.511,.39,1.681,.072,.148,slate,.93,.01)
    box(x,y-.686,.192,1.79,.276,.051,'grit',.28)
    for j in range(26):
        box(x+(j-12.5)*.068,y-.694,.225,.028,.274,.021,'metal:785948')
    for s in [-1,1]:
        box(x,y-.696+s*.123,.229,1.776,.038,.026,'metal:67513f')
    obstacle('San_rua')
    group('Thau_dong')
    lathe((x-.187,y,.364),[(.183,0),(.202,.022),(.277,.157),(.286,.163),(.284,.175),(.262,.171),(.193,.033),(.15,.021)],'metal:bf8656',36)
    ring((x-.187,y,.519),.27,.009,brass,36)
    group('Doi_lu')
    for j in [-1,1]:
        x=-7.139+.54*j;y=7.721
        mat='glaze:8b5437' if j==1 else 'glaze:a57645'
        lathe((x,y,.177),[(.246,0),(.282,.047),(.328,.126),(.409,.364),(.43,.59),(.397,.771),(.334,.853),(.263,.891),(.272,.918),(.286,.935),(.264,.951),(.239,.939),(.219,.884)],mat,40)
        for h,r in [(.078,.31),(.744,.407),(.776,.397),(.919,.275)]:
            ring((x,y,.177+h),r,.009,'glaze:684632',40)
        lathe((x,y,1.125),[(.307,0),(.304,.025),(.215,.078),(.043,.102),(.026,.123),(.046,.139),(.043,.162),(.011,.171)],'weave',36)
        for i in range(4):ring((x,y,1.151+i*.021),.297-i*.041,.006,rope,32)
        block(x,y,.844,.844)

def prepare():
    global W,D,F,P,slug,bounds,groups,anchors,motion,shutters,catalog
    prefabs()
    slug='nha-dat-ruong-hue'
    W,D,F,P=8,6,.39,2
    bounds=[]
    invalid={'Vach_dat_va_khung','Mai_thao_roi','Nen_dap','San_gach','San_sau','Nha_bep','Kho_thoc','Bo_thoc','Bau_gat','Loi_bep','Mai_bep','Binh_phong_bep','Sap_gu','Phen_ngan','Nia_tre','Khan_treo'}
    for k in list(groups):
        if k in invalid or k.startswith('Cua_so_'):
            del groups[k];del anchors[k]
    motion=[m for m in motion if m[0] in groups]
    shutters=[]
    rng.seed(1902)
    # Keep the joinery clear of the three moving door sets.
    group('Vach_dat_va_khung')
    for c in [-3.5,0,3.5]:
        box(c,-.074,.441,3.174,.225,.104,lim,.65,.009)
        box(c,-.116,2.575,3.208,.225,.128,lim,.82,.008)
        for s in [-1,1]:
            box(c+s*1.572,-.071,1.488,.121,.215,2.219,lim,.8,.008)
            block(c+s*1.431,-.577,.352,1.12)
            block(c+s*1.612,0,.239,.218)
    shift('Tu_tho Do_tho Hoanh_phi Cau_doi Buc_tho',0,-.5)
    shift('Tu_che',-6.252,-.42)
    shift('Giuong_go',-.27,-.217)
    shift('Tu_ao',-.31,-.06)
    shift(defs['bedset']+' Man_tuyn',.288,-.207)
    shift('Ruong_ao',-.045,.241)
    shift('Dem_ngoi',.188,-.102)
    # Turn the benches and table together, preserving place settings.
    shift('Ban_tra Dia_oi Chieu_tra Ghe_ngoai Ghe_trong '+defs['tea'],-.175,6.57,0,pi/2)
    shift('Den_dau',.366,.302,-.042)
    shift('Hanh_tim Non_la',0,.283)
    shift('Choi',-.26,0)
    shift('Chau_trai Chau_phai',0,.328)
    shift('Gio_ca',-.29,.05)
    shift('Chum_nho Lu_nuoc Gao_dua',0,-.06)
    shift('Gian_tam Cua_tam Cua_ve_sinh Mai_tam Ban_cau Hu_tro Chau_tam Lu_tam Gia_khan Thoat_nuoc Binh_phong',.462,.162)
    shift(defs['armoire'],3.283,.591,.185)
    shift(defs['kitchen'],2.884,.616,.185)
    shift('Gia_treo '+defs['tools'],2.884,.561,.185)
    shift('Ke_bep Cui_bep Thot Dao_bep Gia_vi',2.965,-.344,.185)
    shift('Cui_ngoai',6.963,.079,.184)
    main_house();sap();incense();annex();washing();desk();screen();basin()
    for k in 'Tu_tho Buc_tho Tu_che Giuong_go Tu_ao Giuong_chieu Ruong_ao Ban_tra Ghe_trong Ghe_ngoai Sap_tre Lu_nuoc Chum_nho Chau_trai Chau_phai Gio_ca Chan_bat Bep_cui Ke_bep Cui_ngoai Binh_phong Ban_cau Hu_tro Chau_tam Lu_tam'.split():
        obstacle(k)
    for x in [-7.81,-5.43,-3.046]:block(x,12.064,.161,2.844)
    block(-5.43,13.377,4.832,.15)
    for l,r in [(-7.81,-7.145),(-6.176,-4.799),(-3.812,-3.046)]:block((l+r)/2,10.69,r-l,.175)
    group('San_nuoc')
    box(-1.994,9.628,.231,.412,1.418,.111,slate,1,.012)
    # Individual prop entries contain their fitted hardware and inlay.
    for category in catalog:
        category[:]=[e for e in category if all(k in groups for k in e[1])]
        for entry in category:
            label,keys,angle=entry
            if 'Tu_tho' in keys:keys.append('Kham_tu')
            if 'Do_tho' in keys:keys.append('Lu_dong')
            if 'Ban_tra' in keys:keys.append('Kham_oc')
            if label=='Bộ trường kỷ và trà':entry[2]=33
            if label=="Ghế trường kỷ":entry[2]=62
            if label=="Ấm trà":entry[2]=66
            if label=='Cửa bức bàn':entry[0]='Ba bộ cửa bảng khoa'
    catalog[0].extend([sel('Cửa buồng ngủ','Cua_buong_trai',65),sel('Lư đồng','Lu_dong'),sel('Khay trà trên sập',' '.join('Van_'+k for k in defs['tea'].split())),sel('Bộ bàn ăn','Ban_an Ghe_dai Mam_com',37),sel('Bàn ăn','Ban_an'),sel('Ghế dài','Ghe_dai'),sel('Mâm cơm','Mam_com'),sel('Kệ chén','Ke_chen'),sel('Vách bếp','Cuoi_bep')])
    catalog[1].extend([sel('Cửa hậu','Cua_hau',-14),sel('Đầu kèo tứ linh','Dieu_khac',9),sel('Nhà ngang','Nha_ngang Mai_bep Thong_gio',-39),sel('Mái nhà ngang','Mai_bep',-46),sel('Hành lang có mái','Hanh_lang Mai_loi'),sel('Sân nước','San_nuoc'),sel('Đôi lu đậy nắp','Doi_lu'),sel('Sàn rửa và rãnh','San_rua'),sel('Thau đồng','Thau_dong')])
    for label,keys,angle in sum(catalog,[]):
        if 'Nen_dap' in keys:keys.append('Gach_bat')
        if 'Vach_dat_va_khung' in keys:keys.extend(['Vach_go','Cot_hien'])
    catalog[0].extend([sel('Bao lam tứ quý','Tu_quy',8),sel('Vách gỗ ô nổi','Vach_go',72)])
    catalog[1].extend([sel('Cột và tảng sen','Cot_hien',15),sel('Nền gạch Bát Tràng','Gach_bat',9)])
    for item in catalog[1]:
        if item[0]=='Mái ngói âm dương':item[:]=sel('Mái ngói liệt','Mai_thao_roi Bo_noc',25)
        if item[0]=='Bình phong':item[0]='Vách chắn khu tắm'
        if item[0]=='Cột và tảng sen':item[0]='Cột hiên và chân tảng'
    catalog[0].extend([sel('Án thư và ghế','An_thu_phong Van_phong',21),sel('Bút nghiên và sách','Van_phong'),sel('Bộ vì kèo','Vi_keo',58)])
    catalog[1].extend([sel('Bờ nóc khảm sành','Bo_noc',12),sel('Bình phong tứ linh','An_thu',9),sel('Bể cạn và non bộ','Be_can Non_bo Sen',19),sel('Hòn non bộ','Non_bo',18),sel('Sen trong bể','Sen'),sel('Đèn lồng','Den_long_trai')])
    for label,keys,_ in sum(catalog,[]):assert all(k in groups for k in keys),label
    entries=sum(catalog,[])
    assert len(entries)==len({label for label,_,_ in entries})==len({tuple(keys) for _,keys,_ in entries})
    print('CATALOGUE',list(map(len,catalog)),len(motion),flush=True)
def build():
    prepare()
    export()
    plan=json.loads((studio/'plan.json').read_text())
    plan.update(catalog=catalog,center=[0,1.51,2.06],span=26,floorLift=.185,extraRoofs=['Bo_noc','Vi_keo','Mai_bep','Mai_tam','Mai_loi'],motion=motion)
    (studio/'layout.json').write_text(json.dumps(plan,ensure_ascii=False,separators=(',',':')))
    if os.getenv('SAVE','1')=='1':load_house()
if __name__=='__main__' and not os.getenv('PARTS'):build()
