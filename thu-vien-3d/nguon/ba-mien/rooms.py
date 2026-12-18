"""Furniture, sleeping wings and service rooms. Coordinates use the plane of the front doors."""
def mid(key):
    pts=np.array([v for a in groups[key].values() for v in a[0]])
    x,y,z=(pts.min(0)+pts.max(0))/2
    return V((x,y,pts.min(0)[2]))
def move(keys,x,y,angle=0,level=None):
    o=mid(keys.split()[0])
    a=V((x,y,o.z if level is None else level))-Matrix.Rotation(angle,3,'Z')@o
    shift(keys,*a,angle)
def duplicate(keys,suffix,dx,dy,dz=0):
    for name in keys.split():
        copy_group(name,name+suffix,dx,dy,dz)
        copies.setdefault(name,[]).append(name+suffix)
def add(label,keys,angle=25,outside=False):
    catalog[int(outside)].append(sel(label,keys,angle))
def fixed(keys):
    for name in keys.split():obstacle(name)
def bedroom(i,x,y,w,h):
    # Vary the bed type, the wood finish, the contents and the valance in each bay.
    suffix=str(i)
    bx=x+.19;by=y+h-1.664
    if i==1:
        move(defs['bedset']+' Man_tuyn',bx,by)
        move('Ruong_ao',bx,y+1.046)
        move('Dem_ngoi',bx,y+1.69)
        fixed('Giuong_chieu Ruong_ao')
    else:
        n='Giuong_go'
        if i==2:move(n,bx,by)
        else:
            d=V((bx,by,F))-mid(n)
            duplicate(n,suffix,*d);n+=suffix
        obstacle(n)
        extra='Chan_goi_'+suffix
        group(extra)
        for key in ('cloth','khan'):
            if key in groups[n]:groups[extra][key]=groups[n].pop(key)
            elif i>2 and key in groups['Chan_goi_2']:
                src=groups['Chan_goi_2'][key]
                groups[extra][key]=[[v+d for v in src[0]],*src[1:]]
        for mesh in groups[extra].values():
            tint=[(),(),(.98,.95,.72),(.72,1,.86),(1,.68,.76)][i]
            mesh[3]=[tuple(a*b for a,b in zip(c,tint)) for c in mesh[3]]
        for strip in [-1,1]:
            for j in range(4):
                box(bx+.043+strip*(.36+j*.025),by-.557,1.071,.012,.448,.004,cream if j%2==0 else go)
        add('Chăn gối buồng '+suffix,extra)
        add('Giường buồng '+suffix,n+' '+extra,41)
    # A fitted bedside chest, carved feet and fitted ring pulls.
    group('Tab_'+suffix)
    tx=bx-1.361
    for a in [-1,1]:
        for b in [-1,1]:
            lathe((tx+.222*a,by+.18*b,F),[(.04,0),(.029,.046),(.049,.091),(.04,.183)],walnut,10)
    box(tx,by,.758,.522,.436,.48,go,.84,.012)
    box(tx,by,1.013,.569,.491,.052,edge,.89,.012)
    for z in [.67,.877]:
        box(tx,by-.231,z,.448,.036,.168,lim,.93,.011)
        rod((tx,by-.245,z),(tx,by-.281,z),.017,gilt,10)
        ring((tx,by-.278,z-.027),.031,.005,gilt,14,Y)
    lathe((tx,by,1.039),[(.067,0),(.086,.045),(.083,.122),(.026,.188),(.027,.238),(.04,.245),(.03,.25),(.02,.222)],'glaze:'+['','659ba3','c9af85','427973','5c779c'][i],22)
    for k in range(3):ring((tx,by,1.135+.009*k),.085,.002,'glaze:eed7bf',22)
    obstacle('Tab_'+suffix)
    if i==1:add('Tủ đầu giường và bình men','Tab_1')
    else:copies.setdefault('Tab_1',[]).append('Tab_'+suffix)
def wings():
    for s in ([-1,1] if royal else [1]):
        edgeX=s*(6.8 if royal else 5.5)
        outerX=s*W
        inner=s*(5 if royal else 3.8)
        depth=10 if royal else 9
        k='Day_ngu_'+('tay' if s<0 else 'dong')
        deck(k,min(edgeX,outerX),max(edgeX,outerX),R,R+depth,2)
        deck('Hanh_lang',min(inner,edgeX),max(inner,edgeX),R,R+depth,1)
        rear=R+depth
        gap=5.8 if s<0 else 5 if royal else 4.5
        for j,(y,h) in enumerate([(R,gap),(R+gap,depth-gap)]):
            i=(1 if s<0 else 3 if royal else 2)+j
            key='Cua_buong_trai' if i==1 else 'Cua_buong_phai' if i==2 else 'Cua_ngu_'+str(i)
            panelwall(k,edgeX,y,Y,h,[entry(key,edgeX,y+1.13,Y,1.088,-s)],3.086)
            panelwall(k,outerX,y,Y,h,[glazing('ngu_'+str(i),outerX,y+h*.55,s*pi/2)],3.086,royal)
            panelwall(k,min(edgeX,outerX),y,X,abs(outerX-edgeX),top=3.086)
            bedroom(i,(edgeX+outerX)*.5,y,abs(outerX-edgeX),h)
            if i==2:move('Tu_ao',outerX-s*.577,y+1.032,pi if s<0 else 0);obstacle('Tu_ao')
        panelwall(k,min(edgeX,outerX),rear,X,abs(outerX-edgeX),top=3.086)
        group('Hanh_lang')
        for j in range(5):
            y=R+.21+(depth-.42)*j/4
            porchpost(inner+s*.18,y,3.043)
            beam((inner,y,3.062),(outerX,y,3.062),.121,.142,lim,.77,.006,X)
            for ds in [-1,1]:
                if j+ds in range(5):beam((inner+s*.18,y,2.602),(inner+s*.18,y+.416*ds,3.008),.081,.088,go,.82,.005,X)
        box(inner+s*.18,R+depth*.5,3.093,.163,depth,.154,ironwood,.86,.009)
        cover('Mai_'+k,(inner+outerX)*.5,R+depth*.5,abs(outerX-inner)+1.02,depth+.74,3.132,1.862)
        add('Dãy buồng '+('phía trái' if s<0 else 'phía phải'),k+' Mai_'+k,-36*s,True)
        add('Mái dãy '+('trái' if s<0 else 'phải'),'Mai_'+k,27,True)
    if not royal:bedroom(1,-7.76,0,4.5,6)
def bookcase(x,y):
    group('Ke_sach')
    for s in [-1,1]:
        box(x+s*.892,y,1.421,.094,.437,2.06,walnut,.84,.011)
    box(x,y+.197,1.499,1.791,.035,1.841,go,.76)
    for j in range(6):
        z=.554+.37*j;box(x,y,z,1.907,.474,.047,lim,.83,.009)
        if j==5:continue
        for i in range(5):
            a=x+(i-2)*.331
            if (j+i)%4:
                for r in range((i+j)%3+3):
                    p=V((a+u(-.012,.012),y+u(-.021,.021),z+.045+r*.043))
                    box(*p,.288,.292,.039,'e2c88c')
                    box(*(p+Z*.018),.291,.295,.005,indigo)
                    box(*(p-Y*.147),.288,.007,.041,pick(['465467','6f4741','957248']))
                    box(*(p-Y*.151),.117,.005,.022,cream)
            else:
                lathe((a,y,z+.024),[(.083,0),(.11,.099),(.084,.18),(.047,.209),(.05,.235)],'glaze:86aeac',16)
    add('Kệ sách và sách đóng chỉ','Ke_sach');obstacle('Ke_sach')
def study():
    if not royal:
        desk()
        add('Bàn sổ sách','An_thu_phong Van_phong Tinh_ban')
        add('Bút, nghiên và sổ','Van_phong')
    dx=-9.07 if royal else 7.866
    shift('An_thu_phong Van_phong',dx-3.01,3.736-5.398)
    bookcase(dx+(-1.236 if royal else .625),D-.417)
    obstacle('An_thu_phong')
    if not royal:
        # Counting frame with a dividing bar and two bead registers.
        group('Tinh_ban')
        x=dx-.469;y=3.514
        for s in [-1,1]:
            box(x+s*.15,y,1.1895,.017,.175,.039,ebony)
            box(x,y+s*.081,1.1895,.312,.014,.039,ebony)
        box(x,y+.033,1.1875,.306,.012,.034,go)
        for i in range(11):
            q=x+(i-5)*.026
            rod((q,y-.078,1.1885),(q,y+.078,1.1885),.002,gilt,6)
            for z in [-.061,-.043,-.025,-.007,.054]:
                lathe((q,y+z-.008,1.1885),[(.003,0),(.011,.007),(.004,.016)],go,8,Y)
        add('Bàn tính gỗ','Tinh_ban')
    else:
        # Separate salon: round marble table with four turned stools.
        group('Tra_that')
        p=V((9.29,3.64,F))
        lathe(p,[(.379,0),(.412,.052),(.252,.142),(.117,.286),(.172,.412),(.114,.609),(.364,.712),(.69,.731),(.704,.786)],ebony,36)
        lathe(p+Z*.785,[(.668,0),(.667,.017)],'grit:e8dec2',44)
        for j in range(4):
            q=p+radial(j*pi/2)*1.147
            lathe(q,[(.205,0),(.183,.04),(.243,.217),(.182,.384),(.216,.427),(.217,.461)],'glaze:48847c',28)
            for h in [.047,.387]:ring(q+Z*h,.195,.009,gilt,28)
            for i in range(12):
                v=radial(i*pi/6)
                rod(q+v*.237+Z*.214,q+v*.249+Z*.214,.032,cream,10)
        o=mid('Khay_dong')
        duplicate(defs['tea'],'_tra',p.x-o.x,p.y-o.y,F+.802-o.z)
        add('Trà thất và đôn sứ','Tra_that '+' '.join(t+'_tra' for t in defs['tea'].split()))
        obstacle('Tra_that')
def furnish():
    shift('Tu_tho Do_tho Hoanh_phi Cau_doi Buc_tho Kham_tu Lu_dong',0,D-6)
    rescale('Tu_quy',pitch/3.5,1,0,D-6)
    shift('Ban_tra Dia_oi Chieu_tra Ghe_ngoai Ghe_trong Kham_oc '+defs['tea'],3.5-pitch,.397 if royal else -.131)
    if not royal:
        # Face the cabinet across an aisle, with both bench ends clear of its doors.
        move('Ban_tra Dia_oi Chieu_tra Ghe_ngoai Ghe_trong Kham_oc '+defs['tea'],-3.263,2.959,-pi/2)
    move('Tu_che',-pitch, D-.591) if royal else move('Tu_che',-5.108,2.963,pi/2)
    shift(('Sap_gu' if royal else 'Bo_van')+' '+' '.join('Van_'+k for k in defs['tea'].split()),pitch-3.4,.39 if royal else -.123)
    for k in ['Non_la','Hanh_tim']:
        shift(k,(-1 if k=='Non_la' else 1)*(outer-5.25),-P+2.126)
    shift('Den_dau',pitch*.827-mid('Den_dau').x,-P+2.126)
    move('Sap_tre Thung_bi',-(W+outer)/2,-1.52)
    move('Chau_trai',-pitch,-P+.41)
    move('Chau_phai',pitch,-P+.41)
    move('Lu_nuoc Gao_dua',outer+.882,-1.61)
    move('Chum_nho',outer+1.664,-1.61)
    move('Gio_ca',-outer+.54,-1.36)
    move('Choi',W-.485,-.337)
    move('Guoc_moc',1.115,-P+.746)
    fixed('Tu_tho Buc_tho Tu_che Ban_tra Ghe_ngoai Ghe_trong Sap_tre Chau_trai Chau_phai Lu_nuoc Chum_nho Gio_ca '+('Sap_gu An_thu Be_can' if royal else 'Bo_van'))
    study()
def stores(x0,x1,y0,y1):
    group('Ke_kho')
    x=x0+.49
    for j in [-1,1]:
        for k in [-1,1]:box(x+j*.28,y0+1.76+k*1.133,1.292,.067,.064,1.805,walnut)
    for i in range(4):
        z=.593+i*.496
        for k in range(3):box(x+(k-1)*.203,y0+1.76,z,.194,2.398,.049,lim,.918,.005)
        for j in range(4):
            p=V((x,y0+.952+j*.534,z+.025))
            if i in [0,2]:
                lathe(p,[(.128,0),(.172,.052),(.19,.201),(.129,.284),(.132,.326),(.095,.329)],'glaze:'+pick(['95523b','51473d','66938a']),18)
                lathe(p+Z*.328,[(.148,0),(.136,.022),(.033,.056),(.034,.09)],wood,16)
            else:
                box(*list(p+Z*.114),.418,.471,.225,'weave',.9,.043)
                for a in [-1,1]:box(*(p+Y*a*.144+Z*.111),.428,.019,.229,rope)
    obstacle('Ke_kho')
    add('Kệ kho, vò và kiện hàng','Ke_kho',69)
    mark=len(bounds)
    grain_store()
    del bounds[mark:]
    # Keep both loading and front doors free.
    move('Bo_thoc',x1-.826,(y0+y1)/2+.305,pi/2)
    move('Bau_gat',x1-1.027,y0+.902,pi/2)
    fixed('Bo_thoc Bau_gat')
    add('Bồ thóc đan','Bo_thoc',44);add('Bao đay buộc lạt','Bau_gat',15)
def bathroom(x0,x1,y0,y1,k):
    width=x1-x0;xc=(x0+x1)*.5
    if royal:
        panelwall(k,x0,y0,X,width,[(xc,2.75,F,2.21)],3.1,True)
        y0+=1.69
    w=(width/2-.456 if royal else 1.02)
    a=(x0+xc)/2;b=(x1+xc)/2
    suffix='_dong' if k!='Gian_tam' else ''
    panelwall(k,x0,y0,X,width,[entry('Cua_ve_sinh'+suffix,a,y0,X,w,-1),entry('Cua_tam'+suffix,b,y0,-X if royal else X,w,1 if royal else -1)],3.104,True)
    panelwall(k,xc,y0,Y,y1-y0,top=3.104,plaster=True)
    for x in [a,b]:
        group(k)
        # Ventilation grilles below the clerestory.
        for j in range(4):box(x,y1-.093,2.27+j*.088,w,.061,.036,go)
    items='Ban_cau Hu_tro Chau_tam Lu_tam Gia_khan Thoat_nuoc San_rua Thau_dong'.split()
    if not suffix:
        move('Ban_cau',a,y1-1.014,level=F)
        move('Hu_tro',a+.454,y0+.511,level=F)
        move('Chau_tam',b,y1-.869,level=F)
        move('Lu_tam',b+.302 if royal else b+.866,y0+.559,level=F)
        move('Gia_khan',x1-.223,y0+.98,level=1.424)
        move('Thoat_nuoc',b-.353,y0+.829,level=F)
        if royal:
            for item in ["San_rua","Thau_dong"]:
                rescale(item,.55,.62)
            move('San_rua Thau_dong',xc,y0-1.416,pi/2,F-.01)
        else:move('San_rua Thau_dong',2.702,17.29,0,F-.01)
        fixed('Ban_cau Hu_tro Chau_tam Lu_tam San_rua')
    else:
        duplicate(' '.join(items),suffix,20.9,0)
        fixed(' '.join(i+suffix for i in ['Ban_cau','Hu_tro','Chau_tam','Lu_tam','San_rua']))
    add('Khu tắm bên phải' if suffix else ('Khu tắm bên trái' if royal else 'Nhà tắm và vệ sinh'),k+' Cua_tam'+suffix+' Cua_ve_sinh'+suffix+' '+' '.join(i+suffix for i in items[:6]),27,True)
def side_wash():
    """Left service wing. Doors face the screened gallery, away from the dining table."""
    k='Gian_tam'
    x=-7.25
    deck(k,-10,x,R,16.6,1)
    deck('Hanh_lang',x,-5.55,R,16.6,1)
    panelwall(k,-10,R,Y,9,[(a,1.13,2.18,.529) for a in [10.8,13.6]],3.104,True)
    for y in (9.4,12.2,15):
        panelwall(k,-10,y,X,2.75,top=3.104,plaster=True)
    panelwall(k,x,9.4,Y,5.6,[entry('Cua_ve_sinh',x,10.8,Y,1.01,1),entry('Cua_tam',x,13.6,Y,1.01,1)],3.104,True)
    group(k)
    for a in (10.8,13.6):
        for j in range(4):
            box(-9.91,a,2.24+j*.116,.06,1.127,.042,go)
    for key,xx,yy,z in [('Ban_cau',-8.98,10.8,F),('Hu_tro',-7.88,11.48,F),
        ('Chau_tam',-9.03,13.58,F),('Lu_tam',-7.88,14.37,F),('Gia_khan',-8.333,14.807,1.42),
        ('Thoat_nuoc',-7.986,13.472,F),('San_rua Thau_dong',-8.72,8.38,F-.01)]:
        move(key,xx,yy,pi/2,z)
    fixed('Ban_cau Hu_tro Chau_tam Lu_tam San_rua')
    # Slatted privacy screens stop direct views from the main hall. Both ends
    # of the 1.70 m gallery remain open, with a vented plinth facing the court.
    for a in (10.8,13.6):
        group(k)
        box(-5.736,a,.687,.153,2.317,.589,'daub',.81,.015)
        for z in (.99,2.552):
            box(-5.736,a,z,.177,2.358,.076,lim,.87,.006)
        for j in range(19):
            q=V((-5.736,a+(j-9)*.12,1.778))
            v=V((.039,.057,0))
            beam(q-v-Z*.744,q-v+Z*.744,.088,.036,walnut,.91,.002,V((.55,.84,0)))
        block(-5.736,a,.167,2.317)
    group('Hanh_lang')
    for i in range(5):
        y=R+.21+i*2.145
        porchpost(-5.73,y,3.043)
        beam((-10,y,3.062),(-5.55,y,3.062),.121,.142,lim,.77,.006,X)
    for x in (-9.866,-7.25):
        for y in (R+.21,16.39):porchpost(x,y,3.043)
    cover('Mai_tam',-7.775,12.1,5.47,9.74,3.132,1.5)
    add('Nhà tắm và vệ sinh','Gian_tam Cua_tam Cua_ve_sinh Ban_cau Hu_tro Chau_tam Lu_tam Gia_khan Thoat_nuoc',27,True)

def rear():
    x0,x1,x2,x3,y0,y1=(-8.9,-3.3,3.3,8.9,19.8,24.2) if royal else (-10,-4.32,3.65,10,18.4,23.4)
    xk=(x0+x1)*.5;xd=(x1+x2)*.5;xs=(x2+x3)*.5
    annexKey='Nha_ngang' if royal else 'Nha_duoi'
    deck(annexKey,x0,x3,y0,y1,1)
    deck('Hanh_lang',-W,W,y0-1.8,y0,1)
    if royal:
        for s,k in [(-1,'Gian_tam'),(1,'Khu_tam_dong')]:
            xx=-12 if s==-1 else 8.9
            deck(k,xx,xx+3.1,y0,y1,1)
            panelwall(k,xx if s==-1 else 12,y0,Y,4.4,top=3.104,plaster=True)
            panelwall(k,xx,y1,X,3.1,[(xx+.775,.842,2.158,.561),(xx+2.325,.842,2.158,.561)],3.104,True)
            bathroom(xx,xx+3.1,y0,y1,k)
    else:side_wash()
    group('Hanh_lang')
    for x in ([-11.835,-8.92,-5.667,-1.956,1.956,5.667,8.92,11.835] if royal else [-9.82,-5.55,-2,2.46,5.5,9.82]):
        porchpost(x,y0-1.63,3.184)
    box(0,y0-1.63,3.174,2*W+.2,.174,.154,go)
    cover('Mai_bep',0,(y0-1.53+y1+.53)/2,2*W+1.04,y1-y0+2.06,3.574,1.87)
    panelwall(annexKey,x0,y0,Y,y1-y0,top=3.104)
    panelwall(annexKey,x1,y0,Y,y1-y0,top=3.104)
    panelwall(annexKey,x2,y0,Y,y1-y0,[(y0+1.172,1.194,F,2.16)],3.104,True)
    panelwall(annexKey,x3,y0,Y,y1-y0,top=3.104,plaster=True)
    panelwall(annexKey,x0,y0,X,x3-x0,[entry('Cua_kho',xk,y0,X,1.182,1),(xd,1.706,F,2.242),(xs,1.18,F,2.242)],3.104)
    panelwall(annexKey,x0,y1,X,x3-x0,[entry('Cua_nhap',xk,y1,X,1.313,1),glazing('an',xd,y1,pi,1.821),entry('Cua_bep',x2+.848,y1,X,1.091,1)],3.104,True)
    for x in [xk,x2+.848]:
        for j in range(2):
            group(annexKey);box(x,y1+.237+j*.34,.144-j*.064,1.692,.458,.289-j*.128,slate,1,.009)
    stores(x0,x1,y0,y1)
    move('Ban_an Ghe_dai Mam_com',xd,(y0+y1)/2)
    move('Ke_chen',x1+.425,y1-1.172)
    move(defs['armoire'],xd+(1.816 if royal else 2.86),y1-1.042,-pi/2)
    move(defs['kitchen']+' Gia_treo '+defs['tools']+' Cuoi_bep',x3-1.455,y1-.796)
    move('Cui_ngoai',x3-.641,y0+.824)
    move('Ke_bep Cui_bep Thot Dao_bep Gia_vi',x3-.571,y0+2.006)
    move('Doi_lu',x3-5.678 if royal else -8.597,y0-.569 if royal else 15.797,level=F)
    group('Thong_gio')
    for i in range(13):
        a=x3-2.54+i*.182
        box(a,y1-.109,2.747,.144,.042,.155,'grit:57483e')
        for t in [-1,1]:box(a,y1-.139,2.747+t*.056,.138,.056,.022,lim)
    fixed('Ban_an Ghe_dai Ke_chen Chan_bat Bep_cui Cui_ngoai Ke_bep Doi_lu')
    add('Cửa kho lúa','Cua_kho',22,True)
    add('Nhà ngang và kho' if royal else 'Nhà dưới và kho',annexKey+' Mai_bep Thong_gio Cua_kho Cua_nhap Cua_bep',-33,True)
    add('Hiên và hành lang','Hanh_lang',28,True)
    add('Mái nhà sau','Mai_bep',22,True)
    if not royal:add('Mái dãy tắm và giặt','Mai_tam',25,True)
def estate():
    global W,D,P,R,pitch,outer,fore,endY,route,bounds,shutters,motion,roofs,copies
    W,D,P,R,pitch,outer,fore,endY=(12,6.2,3,8,4.4,6.6,7.77,24.2) if royal else (10,6,2.4,7.6,11/3,5.5,5.7,23.4)
    bounds=[];roofs=[];copies={}
    route={'floor':[],'leaves':[],'fore':fore,'end':endY,'copies':copies}
    rng.seed(1964 if royal else 1922)
    motion[:]=[a for a in motion if a[1]=='main']
    for key in list(groups):
        if key.startswith('Cua_') and key not in facade:remove(key)
    remove('Nen_dap Gach_bong Gach_bat San_gach San_nuoc Vach_dat_va_khung Vach_go Cot_hien Moc_hien Mai_thao_roi Bo_noc Mai_tam Mai_loi Mai_bep Binh_phong Nha_duoi Nha_ngang Thong_gio Hanh_lang Gian_tam')
    shutters=[]
    for cat in catalog:
        cat[:]=[i for i in cat if not set(i[1]).intersection({'Gian_tam','Binh_phong','Hanh_lang','Nha_ngang','Nha_duoi','Mai_bep'})]
        for entry0 in cat:
            if entry0[0]=='Giường gỗ chái phải':entry0[0]='Khung giường chạm gỗ'
    grounds();mainhall();wings();rear();furnish();roof_joints()
    if not royal:add('Bộ vì kèo','Vi_keo',54)
    if royal:
        for x0 in [-2.2,2.2]:block(x0,1.74,.416,.416)
    # Include front leaves and window sweeps in pedestrian collision tests.
    for key,kind,angle,parent in motion:
        if kind!='window':continue
        q=anchors[key]
        d=mid(key)-q
        route['leaves'].append([key,q.x,q.y,d.x*2,d.y*2,1])
    route['pitch']=pitch
