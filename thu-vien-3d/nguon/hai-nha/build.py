"""Two Southern Vietnamese houses. Blender 4.3+, metre units, +Y towards rear."""
import os, json, math
from pathlib import Path
from mathutils import Matrix
root=Path(__file__).resolve().parent
shared=root.parent/'hien-tre'
kind=os.environ['HOUSE']
assert kind in ('ba-gian','chai-bep')
three=kind=='ba-gian'
for source in [shared/'house.py',shared/'export.py']:
    exec(compile(source.read_text(),str(source),"exec"))
from runpy import run_path
definitions=run_path(str(shared/'catalog.py'))
for field in ['catalog','selection','tea','bedset','armoire','tools','kitchen']:
    globals()[field]=definitions[field]
slug='nha-dat-'+kind
W,D,P,E,H=(4.37,4.91,1.63,0,.922) if three else (3.27,4.30,1.42,-.37,.772)
cols=[-W+.11,*([-1.475,1.475] if three else [-1.55,.878]),W-.11]
if three:
    source=root/'rear.py'
    exec(compile(source.read_text(),str(source),'exec'))
def masonry():
    group('Nen_dap')
    depth=D+P+.616
    box(0,(D-P-.22)/2,.096,W*2+.38,depth,.19,'earth',.69,.019)
    sheet((-W-.167,-P-.406,.194),X*(2*W+.334),Y*(depth-.016),60,46,'earth',2.03,.91,.001)
    start=-.069 if three else -P-.406
    sheet((-W-.167,start,.2047),X*(2*W+.334),Y*(D+.186-start),60,48,'earth',1.93,.92,.0015)
    n=round((2*W+.36)/.32)
    pitch=(2*W+.36)/n
    for i in range(n):
        x=(i+.5-n/2)*pitch
        box(x,D+.193,.092,pitch-.006,.106,.18,'grit',u(.52,.83),.012)
        box(x,-P-.425,.097,pitch-.006,.109,.192,'grit',u(.51,.95),.01)
    for i in range(9):
        x=E+(i-4)*.271
        box(x,-P-.68,.049,.266,.408,.096,'grit',u(.6,1),.009)
        box(x,-P-.68,.106,.266,.408,.025,'clay:c47349',u(.69,.96),.006)
    for side in [-1,1]:
        for i in range(22):
            y=-P-.414+(i+.5)*depth/22
            if side==1 and not three and -.22<y<3.88:continue
            box(side*(W+.178),y,.093,.128,depth/22-.009,.178,'grit',u(.48,.78),.016)
    if three:
        # Terracotta paving with narrow mortar joints and a fired-brick border.
        for i in range(24):
            for j in range(5):
                x=(i-11.5)*.376;y=-.27-j*.386
                box(x,y,.195,.37,.38,.02,'clay:'+pick(['ae653d','bf734d','9c5535','b6623c']),u(.75,1),.004)
    else:
        box(W+1.389,1.82,.097,2.404,3.87,.19,'earth',.794,.02)
        sheet((W+.166,-.1,.2047),X*2.403,Y*3.84,25,29,'earth',2.03,.77,.0015)
        for i in range(13):
            box(W+2.56,.035+i*.297,.094,.097,.292,.181,'grit',u(.63,.84),.008)
        for i in range(8):
            box(W+.336+i*.295,-.097,.094,.29,.11,.181,'grit',u(.64,.82),.008)

def frame():
    group('Vach_dat_va_khung')
    windows=[(-2.799,1.397),(2.799,1.397)] if three else [(-2.257,1.121),(1.937,1.257)]
    plaster((-W,0,0),X,2*W,2.825,[(W+E-H-.057,W+E+H+.057,F,2.424)]+
        [(W+x-w/2,W+x+w/2,1.126,2.142) for x,w in windows],hearth=())
    back=[(W-3.94,W-2.882,1.31,2.25),(W-opening[1],W-opening[0],F,2.302),(W+2.31,W+3.55,1.31,2.25)] if three else [(W+1.36,W+2.52,1.24,2.19),(W-2.91,W-1.35,1.992,2.612)]
    plaster((W,D,0),-X,2*W,2.825,back,hearth=())
    plaster((-W,D,0),-Y,D,2.825,[(.956,2.24,1.105,2.045)])
    plaster((W,0,0),Y,D,2.825,[(2.4,3.58,1.186,2.124)] if three else [(.699,2.082,F,2.399)],hearth=())
    for y in [0,D]:
        beam((-W-.17,y,2.736),(W+.17,y,2.736),.262,.177,wood,.505,.013)
        for x in [-W,*cols[1:3],W]:post(x,y,2.866,.103)
    for x in [-W,W]:
        beam((x,-.1,2.744),(x,D+.1,2.744),.251,.168,wood,.57,.009)
        if not three:
            peak=V((x,D/2,4.538))
            face([V((x,0,2.763)),V((x,D,2.763)),peak],'split',[(0,0),(2,0),(1,.96)],.714)
            for y in [0,D]:beam((x,y,2.782),peak,.143,.126,wood,.694,.01)
            for j in range(1,10):
                y=j*D/10
                bamboo((x,y,2.77),(x,y,2.77+min(y,D-y)*.805),.034,.79)
            bamboo((x,.64,3.287),(x,D-.64,3.287),.042,.76)
    beam((-W-.25,-P,2.334),(W+.25,-P,2.334),.158,.142,wood,.59,.014)
    for x in cols:
        post(x,-P,2.372,.08,True)
        for s in [-1,1]:bind((x+.102*s,-P,2.334),X,.103,3)
    # Fretwork braces under the eaves, bolted to the two inner porch posts.
    for x,sign in zip(cols[1:3],[-1,1]):
        p=V((x,-P-.069,2.264))
        for k in [0,1]:
            line=[]
            for j in range(17):
                t=j*pi/32
                line.append(p+X*sign*(.48-.456*cos(t))+Z*(-.49+.457*sin(t)-k*.041))
            tube(line,.022 if not k else .012,wood,8,.73)
        for j in range(4):
            v=p+sign*X*(.106+j*.082)
            rod(v-Z*(.147-.032*j),v+Z*.042,.014,wood,9,.64)
        for j in range(7):
            q=p+sign*X*(.055+.047*j)-Z*(.354-.049*j)
            rod(q-Y*.026,q+Y*.067,.008,'metal:a66832',9)
    for i in range(15):
        p=V((E+(i-7)*H*.126,-.145,2.552))
        for s in [-1,1]:beam(p-X*.056-Z*.062*s,p+X*.056+Z*.062*s,.016,.017,teak,.87)
    box(E,-.113,2.55,H*2,.03,.141,wood,.21)
    for x in cols[1:3]:
        if three:post(x,D*.53,2.807,.089)
    if three:
        group('Lan_can')
        for s in [-1,1]:
            a=1.475;b=W-.11
            for z in [.506,1.013]:
                bamboo((s*a,-P,z),(s*b,-P,z),.046,.73)
            for i in range(13):
                x=s*(a+(i+.5)*(b-a)/13)
                bamboo((x,-P,.496),(x,-P,1.013),.021,.829)
                for z in [.51,.99]:bind((x,-P,z),Z,.043,2)
            block(s*(a+b)*.5,-P,b-a,.109)
        group('Phen_ngan')
        for x in cols[1:3]:
            a=D*.53;b=D
            sheet((x,a,.366),Y*(b-a),Z*1.87,20,16,'weave',.61,.78,.009)
            for z in [.36,1.28,2.23]:
                bamboo((x,a,z),(x,b,z),.047,.78)
                for y in [a+.133,b-.133]:bind((x,y,z),Y,.048)
            for y in [a+.08,(a+b)/2,b-.08]:bamboo((x,y,.36),(x,y,2.237),.03)
            block(x,(a+b)*.5,.084,b-a)
    else:
        group('Vach_chai')
        end=W+2.42
        plaster((W,.12,0),X,2.42,2.328,[(.58,1.95,1.16,2.067)])
        plaster((end,3.57,0),-X,2.42,2.328,[],hearth=(4.03,4.94))
        plaster((end,.12,0),Y,3.45,2.328,[(1.096,2.099,1.135,2.056)])
        for y in [.12,3.57]:
            post(end,y,2.368,.091)
            face([V((W,y,2.31)),V((end,y,2.31)),V((end,y,2.362)),V((W,y,2.781))],
                 'split',[(0,0),(1.65,0),(1.65,.05),(0,.4)],.633)
            beam((W,y,2.694),(end,y,2.3),.128,.119,wood,.55,.007)
        beam((end,-.14,2.282),(end,3.84,2.282),.136,.141,wood,.69,.01)
        # Smoke stains and a slatted vent below the lean-to roof.
        for j in range(10):
            x=W+.18+j*.194
            beam((x,3.554,2.295),(x,3.554,2.69-j*.033),.039,.04,wood,.437)
        group('Vach_dat_va_khung')
    group('Vach_dat_va_khung')
    for x,y,d in [(-W-.116,1.426,-Y),(W-.53,-.115,X),(-W+.32,-.115,X)]:scar(x,y,.62,.131,.158,d)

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

def rafters():
    group('Mai_thao_roi')
    w=W+.556; y=D/2
    h=4.78 if three else 4.67
    t=2.21 if three else w
    l=(-t,y,h);r=(t,y,h)
    a=(-w,-.31,2.852);b=(w,-.31,2.852)
    c=(w,D+.54,2.694);d=(-w,D+.54,2.694)
    roof_plane(a,b,r,l,10);roof_plane(c,d,l,r,10)
    if three:
        roof_plane(b,c,r,r,10);roof_plane(d,a,l,l,10)
    else:
        roof_plane((6.15,-.312,2.297),(6.15,4.011,2.297),(W-.012,4.011,2.832),(W-.012,-.312,2.832),8)
        beam((W,-.21,2.64),(W,3.98,2.64),.142,.118,wood,.71,.01)
    roof_plane((-w+.066,-P-.49,2.44),(w-.066,-P-.49,2.44),(w-.066,-.036,2.973),(-w+.066,-.036,2.973),6)
    for j,(v,q) in enumerate([(l,r),(a,l),(b,r),(c,r),(d,l)]):
        v=V(v);q=V(q);axis=(q-v).normalized()
        width=.201 if not j else .141
        n=ceil((v-q).length/.39)
        pts=[v.lerp(q,i/n)+Z*(.048-.038*sin(pi*i/n)) for i in range(n+1)]
        tube(pts,width,reed,14,.863)
        for sign in [-1,1]:
            tube([p+sign*Z.cross(axis)*width*.73+Z*width*.67 for p in pts],.028,wood,8,.78)
        for p in pts:
            ring(p,width+.006,.013,dark,16,axis)
            ring(p+axis*.024,width+.008,.008,rope,14,axis)
        if j:beam(v-Z*.208,q-Z*.218,.117,.149,wood,.635,.007)
    beam((-t,y,h-.253),(t,y,h-.253),.173,.172,wood,.57,.012)
    for x in [-W,*cols[1:3],W]:
        apex=h-.265 if abs(x)<t or not three else 2.927
        beam((x,-.154,2.599),(x,D+.12,2.599),.151,.188,wood,.621,.011)
        beam((x,-P,2.294),(x,0,2.751),.105,.137,wood,.611,.01)
        rod((x,y,2.578),(x,y,apex),.081,wood,14,.625)
        for end in [0,D]:
            beam((x,end,2.621),(x,y,apex),.134,.139,wood,.672,.012)
            if apex>3.4:
                beam((x,.476*end+.524*y,2.64),(x,y,3.562),.088,.092,wood,.65,.007)
                bind((x,y,3.53),Z,.079)
            bind((x,end+.126,2.596),Y,.113)
    if three:
        for s in [-1,1]:beam((s*W,y,2.794),(s*t,y,h-.266),.158,.136,wood,.641,.008)

def ancestral():
    # Recessed lacquered panels, carved corner spandrels and turned bronze candlesticks.
    group('Tu_tho')
    y=D-.584;z=F+1.077;walnut='wood:a35d37'
    for s in [-1,1]:
        for t in [-1,1]:
            p=V((s*.866,y+t*.28,F))
            lathe(p,[(.067,0),(.078,.021),(.064,.068),(.046,.086),(.059,.158)],walnut,16)
            box(p.x,p.y,F+.573,.101,.105,.854,walnut,.813,.009)
    box(0,y,F+.553,1.786,.593,.768,walnut,.482,.012)
    for dx,h0,w0,d0 in [(0,.154,1.917,.698),(0,.219,1.849,.682),(0,.919,1.884,.706),(0,.988,1.961,.766),(0,1.051,2.018,.819)]:
        box(dx,y,F+h0,w0,d0,.052,walnut,.75,.01)
        box(dx,y-d0/2,F+h0,.997*w0,.008,.008,'metal:c99643',.86)
    for i in [-1,0,1]:
        x=i*.561
        for k,(w0,h0,l) in enumerate([(.54,.651,.94),(.479,.566,.57),(.406,.499,1)]):
            box(x,y-.309-k*.022,F+.564,w0,.041,h0,walnut,l,.012)
        for j in range(8):
            a=j*pi/4
            p=V((x,y-.379,F+.562));v=X*cos(a)+Z*sin(a)
            tube([p,p+v*.063,p+v*.124],[.004,.021,.004],'metal:bb8031',7,.79)
        ring((x,y-.391,F+.565),.142,.004,'metal:be8b44',28,Y)
        ring((x,y-.39,F+.754),.031,.006,'metal:e4ad5d',22,Y)
        rod((x,y-.369,F+.781),(x,y-.396,F+.781),.01,bronze)
    block(0,y,2.02,.82)
    group('Hoanh_phi')
    box(0,D-.151,2.205,1.837,.092,.492,walnut,.549,.012)
    for j in [-1,1]:
        box(0,D-.215,2.205+j*.221,1.835,.049,.058,walnut,1,.007)
        box(j*.884,D-.215,2.205,.063,.049,.408,walnut,1,.007)
    for i in range(3):
        x=(i-1)*.571
        for j in range(12):
            a=j*pi/6;p=V((x,D-.201,2.205));v=X*cos(a)+Z*sin(a)
            tube([p,p+v*.086,p+v*.16],[.008,.019,.001],'metal:c99846',7)
        ring((x,D-.225,2.205),.053,.011,'metal:dcb566',25,Y)
    group('Do_tho')
    for s in [-1,1]:
        x=s*.732
        lathe((x,y+.064,z),[(.096,0),(.098,.021),(.052,.068),(.024,.116),(.038,.132),(.021,.171),(.024,.26),(.063,.294),(.085,.302),(.082,.316),(.041,.314),(.036,.332)],'metal:c89445',32)
        rod((x,y+.064,z+.315),(x,y+.064,z+.506),.028,'b5351b',20)
        rod((x,y+.064,z+.504),(x,y+.064,z+.519),.002,dark)
        lathe((s*.439,y+.17,z),[(.06,0),(.061,.024),(.093,.113),(.075,.168),(.034,.209),(.031,.292),(.047,.304),(.037,.313),(.026,.304),(.026,.258)],'glaze:537578',32)
        for k in [.022,.301]:ring((s*.439,y+.17,z+k),.062 if k<.1 else .044,.003,'metal:c79743',32)
    lathe((0,y,z),[(.114,0),(.124,.023),(.1,.049),(.145,.088),(.148,.169),(.159,.183),(.158,.197),(.139,.2),(.133,.17),(.124,.127)],'glaze:638e78',40)
    for k,r in [(.016,.124),(.07,.129),(.164,.148),(.198,.151)]:ring((0,y,z+k),r,.004,'metal:b78038',36)
    rod((0,y,z+.132),(0,y,z+.167),.134,'grit',32,.599)
    for i in [-1,0,1]:
        p=V((.025*i,y,z+.155));q=p+Z*.385+X*(.024*i)
        rod(p,q,.003,'bc3b21',8);rod(q,q+Z*.019,.003,'51504c',8)
    for i in [-1,0,1]:bowl(i*.169,y-.287,z,.818)

def furnish():
    global groups,anchors,bounds
    # Model each set in its own coordinate system. Apply only rigid transforms
    # to protect the weave pitch, joinery, face normals and node origins.
    scene=groups,anchors,bounds
    groups={};anchors={};bounds=[]
    rng.seed(4661)
    bed();rack();brew()
    state=rng.getstate();stove()
    if three:rng.setstate(state)
    yard()
    source=groups
    groups,anchors,bounds=scene
    def place(keys,dx=0,dy=0,angle=0,suffix='',dz=0):
        rot=Matrix.Rotation(angle,3,'Z');delta=V((dx,dy,dz))
        for name in keys.split():
            key=name+suffix
            group(key)
            for m,(points,tri,normals,colors,uv) in source[name].items():
                cur[m]=[[rot@v+delta for v in points],tri,[rot@v for v in normals],colors,uv]
    def obstacle(names):
        p=np.asarray([v for name in names.split() for primitive in groups[name].values() for v in primitive[0]])
        lo,hi=p.min(0),p.max(0)
        bounds.append([*lo[:2],*hi[:2],0])
    tx,ty=(-1.847,1.014) if three else (-1.718,1.26)
    place('Ban_tra Ghe_ngoai Ghe_trong Dia_oi Chieu_tra '+tea,tx,ty)
    for k in ['Ban_tra','Ghe_ngoai','Ghe_trong']:obstacle(k)
    beds=bedset+' Man_tuyn'
    if three:
        place(beds,-.991,.636)
        place(beds,5.35,.636,suffix='_dong')
        # Indigo cotton in the western room, madder red in the eastern room.
        for k in ['Chan_vai_dong','Goi_trai_dong']:
            for prim in groups[k].values():prim[3]=[(r*1.553,g*.65,b*.445) for r,g,b in prim[3]]
        place('Dem_ngoi Ruong_ao',-.991,.387)
        place('Khan_treo',-1.27,0)
        place(armoire,1.141,6.75)
        obstacle('Giuong_chieu_dong')
        ancestral()
    else:
        place(beds,-.13,-.033)
        place('Phen_ngan',-.13,-.11)
        obstacle('Phen_ngan')
        place('Dem_ngoi Ruong_ao',-.136,-.044)
        place('Khan_treo',-.17,0)
        place(armoire,2.038,-.107)
        place(kitchen+' Gia_treo '+tools,2.516,-.84)
        place('Ke_bep Cui_bep Thot Dao_bep Gia_vi',2.504,-.998)
        obstacle('Bep_cui');obstacle('Ke_bep')
    for k in ['Giuong_chieu','Ruong_ao','Chan_bat']:obstacle(k)
    place('Choi',.48 if three else -3.008,0)
    place('Den_dau',.591 if three else -.243,1.604-P)
    # Recess the tip of the hook in the underside of the porch beam.
    for pts,*_ in groups['Den_dau'].values():
        for point in pts:
            if point.z>2.25:point.z+=.023
    place('Non_la',cols[0]+3.039,1.604-P)
    place('Hanh_tim',cols[1]+.911,1.604-P)
    place('Guoc_moc',E-.24,1.604-P)
    place('Nia_tre',0,D-4.41)
    if three:
        place('Lu_nuoc Gao_dua',.924,.002)
        place('Chum_nho',1.082,.108)
        place('Sap_tre Thung_bi',-1.16,.186)
        place('Gio_ca',-.43,.522)
        place('Chau_phai',-.125,.532)
        place('Chau_trai',.004,.257)
    else:
        place('Lu_nuoc Gao_dua',2.701,1.411)
        place('Chum_nho',-5.114,.425)
        place('Sap_tre Thung_bi',3.983,.108)
        place('Gio_ca',-.51,.57)
        place('Chau_phai',-4.705,.331)
        place('Chau_trai',-.19,.493)
    for k in ['Sap_tre','Chum_nho','Lu_nuoc','Gio_ca','Chau_phai','Chau_trai']:obstacle(k)
    edge=W if three else W+2.42
    place('Mon_trai',3.03-W,-.145)
    place('Mon_phai',edge-2.95,-.63)
    place('Cui_ngoai',edge-3.1,-.421)
    group('Che_cui')
    for y in [2.056,3.032]:
        beam((edge+.1,y,.875),(edge+1.21,y,.719),.054,.076,wood,.592,.006)
        beam((edge+.1,y,.325),(edge+.898,y,.777),.047,.049,wood,.61,.004)
    for j in range(11):
        y=1.982+j*.113
        beam((edge+.115,y,.926),(edge+1.225,y,.772),.108,.039,wood,.613+.08*sin(2*j),.006)
    group('Bui_mon_va_co')
    for i in range(182):
        s=pick([-1,1]);y=u(-1.958,D+.04)
        x=s*((W if s<0 or y<-.19 or y>3.84 else edge)+u(.27,.55))
        if s>0 and 1.9<y<3.3:continue
        p=V((x,y,.002))
        r=u(.016,.073);lathe(p,[(r,0),(r*.76,r*.5),(r*.43,r*.781)],'grit',6,light=u(.46,.81))
        if i%4:continue
        for j in range(13):
            v=radial(j*2.4);side=v.cross(Z)*.009
            tip=p+v*u(.052,.13)+Z*u(.061,.236)
            mid=(p+tip)*.5+Z*.046
            face([p,mid-side,tip,mid+side],pick(['697832','adb166','7b8c38']),light=.73)

    if three:
        passage();cookhouse();kitchen_tools(place,obstacle)

def prepare():
    masonry();frame();doors();rafters();furnish()
    if three:
        catalog[0].extend([selection('Gian thờ','Tu_tho Do_tho Hoanh_phi',-18),
            selection('Tủ thờ','Tu_tho'),selection('Bộ đồ thờ','Do_tho',-11),
            selection('Bảng chạm hoa','Hoanh_phi',8),
            selection('Giường gian đông',' '.join(k+'_dong' for k in (bedset+' Man_tuyn').split()),-36)])
        catalog[1].append(selection('Lan can hiên','Lan_can'))
    else:
        catalog[1].append(selection('Vách chái bếp','Vach_chai',34))
        for i in [4,5,6]:catalog[0].append(catalog[1][i])
        del catalog[1][4:7]
    catalog[1].append(selection('Mái che củi','Che_cui',57))
    for name,parts,_ in sum(catalog,[]):assert all(k in groups for k in parts),name

def save_plan():
    plan=json.loads((studio/'plan.json').read_text())
    plan.update(catalog=catalog,center=[0 if three else 1.065,1.29,2.05],span=13.49 if three else 13.21)
    if three:plan.update(center=[.7,4.52,2.08],span=18.8,connection=dict(bridge=path_edges,kitchen=[left,front,right,rear]),extraRoofs=['Mai_bep','Mai_loi'])
    (studio/'layout.json').write_text(json.dumps(plan,ensure_ascii=False,separators=(',',':')))

def build():
    if os.getenv('BUILD','1')=='1':
        prepare()
        export()
        save_plan()
    if os.getenv('SAVE','1')=='1' or os.getenv('RENDER','1')=='1':load_house()
    if os.getenv('RENDER','1')=='1':
        source=root/'photos.py'
        exec(compile(source.read_text(),str(source),'exec'),globals())
        render_views()

if __name__=='__main__' and not os.getenv('PARTS'):build()
