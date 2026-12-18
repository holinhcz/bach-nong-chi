"""Interior joinery and ceramics in the three workshops. All positions in metres."""
def extents(name):
    v=np.array([p for mesh in groups[name].values() for p in mesh[0]])
    return V(v.min(0)),V(v.max(0))

def finish_color(mesh,col):
    mesh[3]=[tuple(x*y for x,y in zip(c,col)) for c in mesh[3]]

def region_palette():
    domestic=set(q for _,keys,_ in catalog[0] for q in keys)
    domestic.update(k for k in groups if k.startswith(('Tab_','Chau_tam','Lu_tam','Gia_khan')))
    timber=(.79,.72,.63) if north else (.52,.34,.32) if royal else (.85,.57,.41)
    for key in sorted(domestic):
        if key.startswith(('Cua_','Vach_','Vi_keo','Cuoi_bep','Tu_quy')):continue
        obj=groups[key]
        for mat,mesh in obj.items():
            if mat in ('wood','rings'):
                # The pale chopping board, ladles and split firewood remain unfinished.
                if key.startswith(('Thot','Dao_bep','Cui_bep','Dung_cu','Gia_treo','Chao','Than_','Vo_','Hu_','Bau_gat')):continue
                finish_color(mesh,timber if key not in ('Chan_bat','Ke_bep','Ke_kho','Gia_khan','Chau_tam') else tuple(.46+.54*c for c in timber))
            if mat=='reedmat':finish_color(mesh,(1,.91,.72) if not royal else (.98,.85,.65))
            if mat=='cloth' and key.startswith(('Chan_','Goi_','Giuong_')):
                finish_color(mesh,(.91,.96,.97) if north else (1,.78,.52) if royal else (1,.9,.69))
            if mat=='glaze':
                if 'Am_tra' in key and (north or royal):
                    # Paint the lid and the handle to match the porcelain body.
                    mesh[3]=[rgb('203f78' if royal else '35527a') if max(c)<.13 else rgb('f3ecd4' if royal else 'd6dfe1') for c in mesh[3]]
                elif key.startswith(('Lu_tam','Hu_tro','Vo_','Gia_vi','Hu_','Ke_kho','Ke_chen')):
                    finish_color(mesh,(.91,.92,.76) if north else (.54,.8,1.12) if royal else (1,.71,.44))
            if mat=='earth' and key.startswith('Lo_'):
                finish_color(mesh,(.96,.88,.79) if north else (.64,.68,.69) if royal else (1,.66,.45))
    if not north:
        for key in list(groups):
            if key.startswith('Thoat_nuoc') and royal:place_group(key,dz=-.024)
    else:place_group('Thoat_nuoc',dz=-.024)

def vase_flowers():
    # Paired stems pass through the existing 52 mm openings, clear of candles and inscription.
    group('Do_tho')
    shade=('eeb947','ef9229','ffe58b') if north else ('f6dde1','ea96a7','fff1df') if royal else ('f8f1cf','f3d57c','fff9e0')
    for s in (-1,1):
        o=V((s*.439,D-.414,1.467+.313))
        for j,(dx,dy,z) in enumerate([(-.112,-.038,.21),(.015,.016,.27),(.118,-.003,.146)]):
            tip=o+V((s*dx,dy,z));a=o+V((.007*(j-1),0,-.046))
            tube([a,a+Z*.051,o+(tip-o)*.49+Z*.012,tip],[.0038,.0036,.003,.0027],'4a6333',7)
            for r in (-1,1):
                b=o+(tip-o)*(.32 if r<0 else .55)+Z*.007
                v=V((r*.07,-.025,.036))
                surface([[b+t*v+Y*w*.022*sin(t*pi)+Z*(.017-.008*abs(w))*sin(t*pi) for w in [-1,0,1]] for t in [0,.28,.61,.88,1]],'506b35')
            # Daisies in the north, lotus in Hue, and ivory flowers in the southern hall.
            d=V((s*dx*2,-.68,.81)).normalized()
            u,v,_=basis(d)
            for layer in range(3 if north or royal else 2):
                petals=(15 if north else 8 if royal else 6)-layer
                for i in range(petals):
                    t=tau*(i+.36*layer)/petals+j
                    ray=u*cos(t)+v*sin(t);side=d.cross(ray)
                    h=(.043 if north else .066 if royal else .049)*(1-.18*layer)
                    rows=[]
                    for f in [0,.23,.49,.75,.96,1]:
                        width=(.2 if north else .44 if royal else .58)*h*(.023+sin(pi*f**1.26)**.69)
                        rows.append([tip+ray*(.004+f*h)+side*(w*width)+d*(.002*layer+h*(.12*f+.20*layer*f+(.46 if royal else .11)*f*f)+.004*w*w*sin(pi*f)) for w in [-1,0,1]])
                    surface(rows,shade[(layer+i%2)%3])
            lathe(tip,[(.008,.001),(.013,.006),(.008,.015),(.002,.016)],'d99622',12,d)

def tea_caddy():
    # Place a lidded tea jar and a curved bamboo scoop opposite the fruit plate.
    a,b=extents('Khay_dong');p=(a+b)/2
    along=Y if royal else X
    wide=-X if royal else Y
    p+=along*(-.432);p.z=1.036
    group('Tra_cu')
    shade='glaze:5e7656' if north else 'glaze:ece2cb' if royal else 'glaze:a2542e'
    trim='glaze:224578' if royal else 'metal:d19a4a' if not north else 'glaze:b2ae7f'
    lathe(p,[(.054,0),(.056,.007),(.061,.012),(.072,.036),(.071,.104),(.064,.124),(.046,.133),(.046,.142),(.039,.142),(.039,.115)],shade,32)
    lathe(p,[(.048,.14),(.055,.144),(.051,.151),(.021,.157),(.012,.165),(.014,.172),(.009,.177),(.002,.178)],'wood:9d6846' if not royal else shade,28)
    for r,z in [(.072,.04),(.072,.047),(.071,.1),(.054,.146)]:ring(p+Z*z,r,.0017,trim,32)
    for i in range(12):
        ray=X*cos(tau*i/12)+Y*sin(tau*i/12)
        q=p+ray*.0714+Z*.074
        if royal:
            for t in [-.9,0,.9]:
                tube([q-Z*.012,q+ray.cross(Z)*(.01*t),q+Z*.016+ray.cross(Z)*(.017*t)],[.001,.004,.001],trim,6)
        else:rod(q-Z*.013,q+Z*.013,.0019,trim,6)
    q=p-wide*.166+Z*.023
    rows=[]
    for f in [0,.07,.28,.43,.73,.91,1]:
        rows.append([q+wide*(.189*f-.098)+along*(.021*sin(t))+Z*(-.021*cos(t)) for t in np.linspace(-1.3,1.3,10)])
    surface(rows,'d1a65f')
    for row in [rows[0],rows[-1]]:tube(row,.0019,'926336',6)
    for j in [0,-1]:tube([r[j] for r in rows],.0016,'b58c57',6)
    catalog[0].append(sel('Hũ trà và muỗng tre','Tra_cu',31))
    for name,keys,_ in catalog[0]:
        if 'Ban_tra' in keys and 'Dia_oi' in keys:keys.append('Tra_cu')

def northern():
    group('Ban_tra')
    for s in [-1,1]:
        # Pegged rails and pierced corner knees, fixed to the table frame.
        y=3.325+.295*s
        box(-3.48,y,.939,1.11,.037,.086,'wood:ab7950',.83,.007)
        for j in (-1,1):
            p=V((-3.48+j*.512,y,.93))
            for r in [.101,.132]:
                tube([p-X*j*r*(1-cos(t))-Z*r*(1-sin(t)) for t in np.linspace(0,pi/2,10)],.014,'wood:98653f',7)
            rod(p-Y*.023,p+Y*.023,.009,'593419',10)
    group('Ruong_ao')
    a,b=extents('Ruong_ao')
    for x in (a.x+.065,b.x-.065):
        for z in (a.z+.11,b.z-.054):
            box(x,a.y+.037,z,.062,.013,.058,'iron',.75,.004)

def fit_interior():
    rng.seed(3834)
    region_palette()
    # The cooking pot is fired ceramic. Soot darkens the base, the lid retains its glaze.
    pot=groups['Noi_dat']
    body=pot.pop('iron')
    z0=min(v.z for v in body[0])
    clay=rgb('9c5d3c' if north else '604437' if royal else 'b6532c')
    body[3]=[tuple(v*(.28+.72*min(1,max(0,(p.z-z0)*5)))*(.88+.12*c[0]) for v in clay) for p,c in zip(body[0],body[3])]
    pot['glaze']=body
    vase_flowers()
    tea_caddy()
    if north:northern()
    else:grand_rooms()

def reed_back(key,s):
    # Local X along the seat, +Y towards its back. Both benches face the table.
    a,b=extents(key);c=(a+b)*.5
    del groups[key];group(key)
    oak='wood:8e442d' if not royal else 'wood:743329'
    rim='wood:c17b50' if not royal else 'wood:a45335'
    lining='metal:c79d52' if royal else 'glaze:ecdab8'
    for i in (-1,1):
        for j in (-1,1):
            x=i*.777;y=j*.186
            lathe((x,y,0),[(.049,0),(.054,.027),(.037,.076),(.031,.146),(.046,.241),(.046,.302),(.053,.329),(.043,.392)],oak,14)
            for z in (.033,.299):ring((x,y,z),.048,.0035,lining,14)
            lathe((x,y,.399),[(.039,0),(.048,.046),(.027,.088),(.043,.169),(.044,.201)],rim,12)
        box(i*.777,0,.6,.087,.494,.057,oak,1,.014)
        box(i*.777,0,.16,.043,.396,.046,rim,1,.007)
        box(i*.777,.197,.75,.067,.066,.526,oak,1,.009)
        box(0,i*.182,.337,1.575,.056,.096,oak,1,.007)
        box(0,i*.212,.354,1.52,.007,.008,lining)
        box(0,.11*i,.403,1.661,.218,.055,rim,1,.009)
        for f in (-1,1):box(i*.64,.185*f,.259,.209,.052,.065,oak,1,.018)
    for z in (.501,.934):
        box(0,.194,z,1.69,.079,.076,oak,1,.014)
        box(0,.152,z,1.533,.008,.009,lining)
    if not royal:
        # Splint panels with alternating over-under crossings and a rounded binding.
        for j in [-1,0,1]:
            x=.502*j
            for s0 in [-1,1]:
                box(x+s0*.237,.194,.717,.033,.057,.39,rim,1,.007)
                box(x+s0*.217,.174,.717,.006,.009,.37,lining)
            for i in range(25):
                q=x+(i-12)*.0176
                face([(q+dx,.191,z) for dx,z in [(-.0066,.532),(.0066,.532),(.0066,.899),(-.0066,.899)]],'c9a46b',light=.72+.12*cos(i))
            for i in range(20):
                z=.546+.018*i
                surface([[V((x+t*.0176,.191+.003*(-1)**(i+t),z+dz)) for t in range(-13,14)] for dz in [-.006,.006]],'b8854e',lights=.89+.08*cos(i))
        tube([V((x,.197,.98+.042*cos(x*1.86))) for x in np.linspace(-.843,.843,33)],.028,rim,11)
    else:
        # Openwork back: central roundel with lotus, flanking key frets.
        for i in (-1,1):
            for j in range(4):
                x=i*(.249+j*.136)
                box(x,.19,.714,.022,.036,.383,rim,1,.004)
                for t in (-1,1):
                    p=V((x,.19,.717+t*.155))
                    tube([p,p+X*i*.099,p+X*i*.099-Z*t*.094,p+X*i*.04-Z*t*.094,p+X*i*.04-Z*t*.043],.011,rim,6)
                rod((x,.17,.72),(x,.153,.72),.015,lining)
        p=V((0,.192,.717))
        rod(p+Y*.02,p-Y*.02,.186,oak,36)
        for r in [.148,.178]:ring(p-Y*.022,r,.005,lining,36,Y)
        for j in range(-3,4):
            t=j*.402;v=Z*cos(t)+X*sin(t)
            q=p-Y*.026-Z*.06
            tube([q,q+v*.087,q+v*(.19-.022*abs(j))],[.003,.023,.002],lining if j%2 else 'glaze:f4dc9e',8)
        for s0 in [-1,1]:
            tube([V((x,.19,.973+.128*cos(pi*x/1.56)**4+s0*.016)) for x in np.linspace(-.82,.82,30)],.023,rim,9)
        for i in range(-3,4):
            x=i*.085
            rod((x,.194,.951),(x,.194,.973+.128*cos(pi*x/1.56)**4),.014,oak)
    place_group(key,c.x,c.y,.39,s*pi/2 if royal else (0 if s>0 else pi))

def chambers():
    # The mosquito net's front valance hangs on its own rail.
    a,b=extents('Giuong_chieu')
    x=(a.x+b.x)*.5;y=(a.y+b.y)*.5-1.032
    group('Man_tuyn')
    rod((x-.774,y-.029,2.448),(x+.774,y-.029,2.448),.021,'wood:985938',14)
    n=72
    rows=[]
    for j in range(7):
        f=j/6
        row=[]
        for i in range(n+1):
            t=i/n
            fall=.128+(.142 if royal else .093)*sin(pi*3*t)**2
            row.append(V((x+1.501*(t-.5),y-.052+.017*sin(t*44*pi)*(1+.39*f),2.455-f*fall)))
        rows.append(row)
    surface(rows,'khan',rev=True)
    tube(rows[-1],.005,'d5ac64' if royal else '9d6b3e',6)
    for i in range(0,n+1,6):
        p=rows[-1][i]
        tube([p,p-Z*.019,p-Z*.053],[.004,.007,.011],'dfb566' if royal else 'ac6335',7)
        ring(p-Z*.017,.006,.002,'metal:d9a551',8)
    for i in range(2,5 if royal else 4):
        key='Giuong_go'+(str(i) if i>2 else '')
        a,b=extents(key);x=(a.x+b.x)*.5;y=b.y-.077
        # Duplicated beds share face and UV arrays until their individual joinery is cut.
        for target in (key,'Chan_goi_'+str(i)):
            groups[target]=defaultdict(lambda:[[],[],[],[],[]],{m:[list(a) for a in arrays] for m,arrays in groups[target].items()})
        group(key)
        # Jointed head rail and a different crest for each chamber.
        if royal:
            for r in [0,.033]:
                tube([V((x+t,y,1.34+r+(.115+.014*i)*cos(t*2.146)**4)) for t in np.linspace(-.733,.733,34)],.023,'wood:7e3c30',10)
            for t in range(-4,5):
                dx=.082*t
                rod((x+dx,y,1.326),(x+dx,y,1.355+(.115+.014*i)*cos(dx*2.146)**4),.013,'metal:bf9557',9)
        else:
            for j in range(-2,3):
                q=V((x+j*.264,y-.049,1.302))
                for t in range(5):
                    v=Z*sin(t*tau/5)+X*cos(t*tau/5)
                    tube([q,q+v*.017,q+v*.029],[.002,.006,.002],'glaze:f2dcb3',6)
        # Brocade runner wraps the edge of the folded quilt.
        group('Chan_goi_'+str(i))
        cy=a.y+1.059-.557
        for s in [-1,1]:
            px=x+.043+s*.326
            rows=[]
            for dy,z in [(-.247,1.005),(-.247,1.051),(-.239,1.066),(-.218,1.071),(.217,1.071),(.24,1.064),(.248,1.042),(.248,1.008)]:
                rows.append([V((px+u0,cy+dy,z)) for u0 in (-.063,.063)])
            surface(rows,'khan')
    # A low chest against the outside wall leaves the doorway and the shutters clear.
    for i,y in ([(3,9.11),(4,14.11)] if royal else [(3,13.19)]):
        key='Ruong_buong_'+str(i)
        copy_group('Ruong_ao',key,0,0,0)
        move(key,W-.496,y,-pi/2)
        obstacle(key)
        catalog[0].append(sel('Rương áo buồng '+str(i),key,-63))

def grand_rooms():
    reed_back('Ghe_ngoai',-1)
    reed_back('Ghe_trong',1)
    chambers()
    for item in catalog[0]:
        title,keys,angle=item
        if title=='Ghế trường kỷ':
            item[0]='Trường kỷ chạm sen' if royal else 'Trường kỷ đan mây'
            item[2]=65 if royal else 22
        if not royal and len(keys)==1:
            item[2]={'Cua_buong_trai':21,'Gia_khan':25,'Am_tra':-18}.get(keys[0],angle)
        if title=='Chạn bát':item[2]=-65
        if title=='Chăn kẻ':item[0]='Chăn gấm' if royal else 'Chăn ca rô'
        if title=='Màn tuyn':item[0]='Màn và diềm gấm' if royal else 'Màn và diềm ca rô'
        if title=='Tủ chè' and not royal:item[2]=63
        if title=='Tủ áo hai cánh':item[2]=64 if royal else -64
    if royal:
        # Gilt fillets follow the dining aprons, below the working surface.
        a,b=extents('Ban_an');c=(a+b)*.5
        group('Ban_an')
        for j in [-1,1]:
            for z in (.986,1.072):
                box(c.x+j*.454,c.y,z,.005,1.799,.006,'metal:d19956')
            for i in range(-4,5):
                q=V((c.x+j*.454,c.y+i*.182,1.03))
                for v in [Y,-Y]:
                    tube([q,q+v*.026+Z*.012,q+v*.055],[.002,.01,.001],'glaze:ebd59e',7)
