"""Bearing lines, doors, galleries and floor finishes for the two new estates."""
if not royal:
    # Reuse only the study furniture from the Hue crafts library.
    f=workshop.parent/'ruong-hue'/'court.py'
    exec(compile(f.read_text(),str(f),'exec'))
    teakwood=go;eb=ebony;white='glaze:f5e5c0'
def remove(names):
    for n in names.split():
        groups.pop(n,None);anchors.pop(n,None)
def rescale(n,sx,sy,dx=0,dy=0):
    for m in groups[n].values():
        m[0]=[V((p.x*sx+dx,p.y*sy+dy,p.z)) for p in m[0]]
        m[2]=[V((p.x/sx,p.y/sy,p.z)).normalized() for p in m[2]]
def deck(name,x0,x1,y0,y1,pattern=0):
    group(name)
    w=x1-x0;d=y1-y0
    box((x0+x1)/2,(y0+y1)/2,.19,w,d,.38,'grit',.79,.009)
    if pattern==2:
        n=round(w/.193)
        for j in range(n):
            box(x0+(j+.5)*w/n,(y0+y1)/2,.384,w/n-.003,d,.012,go,u(.74,1.02))
    else:
        n=round(w/(.324 if royal or pattern else .232));m=round(d/(.324 if royal or pattern else .232))
        if name=='Nen_dap':
            group('Gach_bat' if royal else 'Gach_bong')
            box((x0+x1)/2,(y0+y1)/2,.384,w,d,.008,'grit',.7)
        for i in range(n):
            for j in range(m):
                q=V((x0+(i+.5)*w/n,y0+(j+.5)*d/m,F))
                lr=i in (0,n-1);bt=j in (0,m-1)
                if not royal and not pattern:
                    A,B=(Y,-X) if lr else (X,Y)
                    if i==0 or j==m-1:A,B=-A,-B
                    atlas(q,A,B,d/m if lr else w/n,w/n if lr else d/m,'bong',2 if lr and bt else 1 if lr or bt else 3 if q.y<0 or abs(q.x)>5.5 else 0,u(.83,1.02))
                else:
                    col=pick(['ba6845','c07c54','be724c','ae6042']) if not (lr or bt) else '925239'
                    face([q+X*(w/n-.005)*s*.5+Y*(d/m-.005)*t*.5 for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]],'clay:'+col,light=u(.81,1.09))
    route['floor'].append([x0,x1,y0,y1])
def grounds():
    deck('Nen_dap',-W-.14,W+.14,-P,D)
    deck('Hanh_lang',-W-.14,W+.14,D,R,1)
    group('Nen_dap')
    for i in range(3):
        y=-P-.18-.334*i
        for j in range(-3,4):
            box(j*.804,y,.19-.051*i,.799,.361,.38-.102*i,'grit',.85,.009)
            box(j*.804,y,.375-.102*i,.8,.389,.03,'grit',1,.008)
    group('San_gach')
    box(0,-P-fore/2,.015,2*W+.28,fore,.03,'grit',.81)
    pave(-W-.14,W+.14,-P-fore,-P,.082,.42,.9)
    group('San_nuoc')
    box(0,(R+endY)/2,.063,2*W+.28,endY-R,.126,'grit',.75)
    pave(-W-.14,W+.14,R,endY,.177,.485,.83)
    if royal:
        # Perforated stone drains at the base of the covered walk.
        for s in [-1,1]:
            for j in range(24):
                y=8.2+j*.416
                box(s*4.845,y,.18,.25,.407,.019,'grit:544b42')
                for i in range(5):box(s*4.845,y+(i-2)*.08,.195,.239,.042,.019,'grit',.94)
            for j in range(6):
                box((j-2.5)*.546,13+s*4.78,.239,.54,.41,.123,slate,.86,.008)
def leaf(key,x,y,A,w,sign,height=2.17):
    # The axis is 60 mm inside the opening. Positive rotations are CCW in plan.
    p=V((x,y,0))-A*(w/2-.060)
    group(key)
    l=w-.10;top=height+F-.02
    for j in range(5):
        box((j+.5)*l/5,0,(F+.018+top)/2,l/5-.002,.044,height-.038,walnut,u(.68,.91),.004)
    for s in [-1,1]:
        for h in [F+.1,F+.91,top-.099]:
            box(l/2,s*.034,h,l-.06,.026,.113,ironwood,.98,.006)
        for a in [.048,l-.048]:box(a,s*.032,(F+.018+top)/2,.076,.032,height-.038,lim,.85,.004)
        rod((l-.156,s*.022,1.337),(l-.156,s*.084,1.337),.024,brass,12)
        ring((l-.156,s*.081,1.286),.058,.009,brass,20,Y)
        for a in [.14,l-.14]:
            for z in [F+.1,top-.1]:rod((a,s*.043,z),(a,s*.058,z),.012,brass,8)
    for h in [.548,1.31,top-.136]:hinge(0,-.049,h,-1)
    shift(key,*p,atan2(A.y,A.x))
    motion.append([key,'private',sign*1.531,''])
    route['leaves'].append([key,p.x,p.y,A.x,A.y,l])
def entry(name,x,y,A,w,sign):
    leaf(name,x,y,A,w,sign)
    return (x if A.x else y,w,F,2.17)
def panelwall(name,x,y,A,length,openings=(),top=3.24,plaster=False):
    group(name)
    start=x if A.x else y
    ops=[(c-start,w,z,h) for c,w,z,h in openings]
    for c,w,z,h in ops:assert c>=w/2 and c+w/2<=length,(name,c,length)
    wall(x,y,A,length,ops,top,plaster)
    p=V((x,y,top))
    beam(p,p+A*length,.153,.13,ironwood,.91,.006)
    for c,w,z,h in ops:
        if z==F:
            q=V((x,y,F+h+.064))+A*c
            beam(q-A*(w*.5+.067),q+A*(w*.5+.067),.177,.116,lim,.89,.009)
            if top-F-h>.53:
                for j in range(5):
                    t=q+A*(j-2)*w*.17
                    rod(t+Z*.043,t+Z*.17,.022,edge,8)
def glazing(key,x,y,a,w=1.4):
    window(key,x,y,a,w,1.434,1.052)
    return (y if abs(sin(a))>.5 else x,w,1.434,1.052)
def porchpost(x,y,h=3.16,r=.113):
    lathe((x,y,F),[(.181,0),(.185,.083),(.157,.122),(.145,.173)],slate,12)
    lathe((x,y,F+.164),[(r,.001),(r*1.14,.034),(r,.066),(r*1.03,.292),(r*.938,h-F-.211),(r*1.14,h-F-.16)],walnut,14)
    box(x,y,h-.061,.301,.278,.139,lim,.93,.009)
    block(x,y,.314,.314)
def cover(name,x,y,w,d,top=3.212,rise=1.42):
    roofs.append(name)
    if royal:
        if w<d:
            ngoi(name,0,0,d,w,top,rise)
            shift(name,x,y,0,pi/2)
        else:ngoi(name,x,y,w,d,top,rise)
    else:
        hip(name,x,y,w,d,top,rise)
def mainhall():
    # The main entry sets retain individual 750 mm leaves. Wide bays use glazed sidelights.
    for i,k in enumerate(facade):shift(k,(i//4-1)*(pitch-3.5))
    cols=[-W,-outer,-pitch/2,pitch/2,outer,W]
    for x in cols:
        for y in [-P+.216,0,D]:
            group('Cot_hien' if x==-pitch/2 and y<0 else 'Vach_dat_va_khung')
            if royal:hue_post(x,y,3.46,.143)
            else:lotus_post(x,y,.15)
        group('Vach_dat_va_khung')
        beam((x,-P+.025,3.347),(x,R+.103,3.347),.162,.179,walnut,.94,.008)
        for s in [-1,1]:
            if abs(x+s*.6)<W:scroll(V((x,-P+.216,2.965)),s*X,.645)
    for y in [-P+.216,0,D]:
        box(0,y,3.385,2*W+.26,.176,.192,ironwood,1,.008)
    for i,x in enumerate([-pitch,0,pitch]):
        box(x,-.074,.441,3.174,.225,.104,lim,.65,.009)
        box(x,-.116,2.575,3.208,.225,.128,lim,.82,.008)
        lattice((x-1.51,0,2.66),X,3.02,.631,15)
        for s in [-1,1]:
            a=x+s*1.571
            box(a,-.071,1.887,.121,.215,3.003,lim,.86,.008)
            fill=pitch*.5-1.626
            b=x+s*(1.626+fill*.5)
            box(b,0,.868,fill,.115,.958,go,.85,.009)
            for j in range(1,6):
                box(b+fill*(j-3)/5,0,2.354,.023,.057,2.087,lim,.79)
            for z in [1.335,2.49,3.294]:box(b,0,z,fill,.13,.071,ironwood)
            block(b,0,fill+.212,.195)
    for s,t in [(-1,'trai'),(1,'phai')]:
        xc=s*(W+outer)/2
        panelwall('Vach_dat_va_khung',outer if s>0 else -W,0,X,W-outer,[glazing('hien_'+t,xc,0,0,1.72)],3.4,royal)
        panelwall('Vach_dat_va_khung',s*W,0,Y,D,[glazing('hoi_'+t,s*W,3.22,s*pi/2,1.55)],3.4,royal)
        openings=[] if not royal and s<0 else [(3.08 if royal else 1.31,1.73 if royal else 1.21,F,2.32)]
        panelwall('Vach_go' if s>0 else 'Vach_dat_va_khung',s*outer,0,Y,D,openings,3.4)
    if royal:
        ops=[entry('Cua_hau' if s>0 else 'Cua_thu_phong',s*7.9,D,X,1.38,-s) for s in [-1,1]]
    else:
        ops=[entry(k,x,D,X,w,sign) for k,x,w,sign in [('Cua_buong_trai',-6.59,1.16,1),('Cua_hau',-4.26,1.28,1),('Cua_hau_phai',4.26,1.28,1),('Cua_so_sach',6.59,1.16,-1)]]
    panelwall('Vach_dat_va_khung',-W,D,X,2*W,ops,3.4)
    # Aisle and gallery framing supports both ends of the trusses.
    group('Hanh_lang')
    for x in cols:
        porchpost(x,R-.18,3.333)
        for s in [-1,1]:
            if abs(x+s*.434)<W:beam((x,R-.18,2.792),(x+s*.446,R-.18,3.235),.09,.091,lim,1,.005,Y)
    box(0,R-.18,3.287,2*W+.22,.171,.178,go,.85,.006)
    if royal:
        ngoi('Mai_thao_roi',0,2.5,25.64,12.54,3.446,3.1)
        roofs.extend(['Bo_noc','Vi_keo'])
        rescale('Vi_keo',pitch/3.5,1.29,0,.07)
        rescale('Dieu_khac',pitch/3.5,1,0,-P+.216+1.91)
        for s,t in [(-1,'trai'),(1,'phai')]:
            shift('Den_long_'+t,.62*s,-P+2.216)
    else:
        hip('Mai_thao_roi',0,2.6,21.41,11.4,3.454,3.3)
        group('Vi_keo')
        for x in cols[1:-1]:
            z=6.46-max(0,abs(x)-4.92)*.604
            beam((x,2.6,3.35),(x,2.6,z),.154,.163,go,.97,.008)
            for s in [-1,1]:
                beam((x,2.6+s*5.11,3.42),(x,2.6+s*max(0,abs(x)-4.92),z),.164,.149,lim,.9,.006,X)
                beam((x,2.6,3.515),(x,2.6+s*1.711,5.09),.11,.105,walnut,.91)
        roofs.append('Vi_keo')
        rescale('Bao_lam',pitch/3.5,1,0,-P+2.126)
    for s in [-1,1]:
        group('Vach_dat_va_khung')
        for y in [1.647,D-1.23]:
            if not royal:lotus_post(s*pitch/2,y,.145)
        box(s*1.75,D-.134,1.737,.134,.17,2.71,walnut,.94,.009)
    group('Moc_hien')
    for x,z in [(-outer,2.04),(outer,1.896)]:
        rod((x,-P+.216,z),(x,-P-.071,z),.018,brass,10)
    rod((pitch*.827,-P+.216,2.547),(pitch*.827,-P+.216,3.353),.012,brass)
    if royal:
        for s in [-1,1]:
            beam((s*2.881,-P+.216,3.313),(s*2.881,-P+.52,3.313),.057,.052,go)
