"""Specialist joinery for the main house. Units in metres."""
mats.update(['kham','bong'])
mapped.update(['kham','bong'])
go='wood:a55b3c'
cam='wood:844026'
edge='wood:dc9860'
ebony='wood:663424'
gilt='metal:e3b463'
def atlas(q,A,B,w,h,material,idx,shade=1):
    # Vertices run from bottom left, texture cell numbers run from top left.
    pts=[q+A*(a*w/2)+B*(b*h/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    d=.003 if material=='kham' else .0005
    face(pts,material,[((idx%2+x)/2,(1-idx//2+y)/2) for x,y in [(d,d),(1-d,d),(1-d,1-d),(d,1-d)]],shade)
def pavement():
    group('Gach_bong')
    # Full tiles through the hall and the two wings, friezes stop at each threshold.
    def carpet(x0,x1,y0,y1,n,m,field):
        a=(x1-x0)/n;b=(y1-y0)/m
        for i in range(n):
            for j in range(m):
                lr=i in (0,n-1);bt=j in (0,m-1)
                k=2 if lr and bt else 1 if lr or bt else field
                q=V((x0+a*(i+.5),y0+b*(j+.5),F))
                A,B=(Y,-X) if lr else (X,Y)
                if i==0 or j==m-1:A,B=-A,-B
                atlas(q,A,B,b if lr else a,a if lr else b,'bong',k,u(.83,.99))
    carpet(-5.25,5.25,0,6.2,52,31,0)
    for x in [-8.2,5.25]:carpet(x,x+2.95,0,6.2,15,31,3)
    carpet(-8.2,8.2,-2.2,0,82,11,3)
    # A 24 mm cement layer, including the exposed edge and underside.
    rim=[V((x,y,F)) for x,y in [(-8.2,-2.2),(8.2,-2.2),(8.2,6.2),(-8.2,6.2)]]
    for i,q in enumerate(rim):
        a=rim[i-1]
        face([a-Z*.024,q-Z*.024,q,a],'grit',light=.84)
    face([q-Z*.024 for q in reversed(rim)],'grit',light=.55)
    group('Nen_dap')
    box(0,2,.351,16.399,8.399,.03,'grit',.73)
    for s in [-1,1]:
        for j in range(27):
            atlas(V((s*(2.9+j*.2),-2.201,.244)),X,Z,.2,.184,'bong',1,.92)
def raised_panel(p,A,L,lo,hi):
    # Recessed boards held by continuous rails and rebated stiles on both faces.
    B=Z.cross(A)
    n=max(1,round(L/.66))
    span=L/n
    def rail(q,w,h,d,c):
        beam(q-A*w/2,q+A*w/2,d,h,c,.94,.005)
    def stile(q,w,h,d,c):
        beam(q-Z*h/2,q+Z*h/2,w,d,c,.92,.004,A)
    if L<.29 or hi-lo<.29:
        rail(p+A*L/2+Z*((hi+lo)/2),L,hi-lo,.095,cam)
        return
    cuts=[lo+.05]+[z for z in (1.265,2.68) if lo+.38<z<hi-.38]+[hi-.05]
    for i in range(n+1):
        offset=.021 if i==0 else -.021 if i==n else 0
        stile(p+A*(span*i+offset)+Z*((hi+lo)/2),.044 if offset else .086,hi-lo,.116,cam)
    for i in range(n):
        u0=p+A*((i+.5)*span)
        for h in cuts:rail(u0+Z*h,span-.085,.1,.118,cam)
        for a,b in zip(cuts,cuts[1:]):
            q=u0+Z*((a+b)/2); w,h=span-.085,b-a-.098
            stile(q,w,h,.057,go)
            stile(q,w-.069,h-.08,.078,walnut)
            for s in (-1,1):
                rail(q+Z*s*(h/2-.011),w,.022,.089,edge)
                stile(q+A*s*(w/2-.011),.022,h-.044,.089,edge)
def lotus_post(x,y,r):
    p=V((x,y,F))
    # Octagonal plinth, sixteen relief petals, turned foot, entasis and a collar under the tie.
    lathe(p,[(.226,0),(.226,.042),(.207,.061),(.189,.064),(.193,.085)],'grit',8,light=.93)
    lathe(p,[(.19,.077),(.184,.106),(.209,.17),(.201,.201),(.182,.216),(.182,.242),(.163,.251)],'grit',32,light=.89)
    for j in range(16):
        b=radial(j*tau/16);a=Z.cross(b)
        rows=[]
        for h,R,w in [(.087,.185,.004),(.122,.187,.029),(.164,.198,.04),(.187,.193,.029),(.203,.192,.003)]:
            rows.append([p+Z*h+b*(R+(.028 if .09<h<.2 else .002)*(1-abs(t)**1.3))+a*t*w for t in (-1,-.5,0,.5,1)])
        surface(rows,slate,[(j*.134+t*.06,l*.09) for l in range(5) for t in range(5)],.99)
    ring(p+Z*.222,.184,.009,slate,32)
    lathe(p,[(r*1.09,.246),(r*1.12,.273),(r,.314),(r*1.027,.388),(r*1.04,1.38),(r*.955,2.666),(r,2.749),(r*1.1,2.786),(r,3.021)],go,24,light=1.09)
    for h,R in [(.282,1.095),(.336,1.01),(2.745,1),(2.787,1.1)]:
        ring(p+Z*h,r*R,.007,gilt,24)
    for z,w,c in [(3.215,.366,cam),(3.267,.422,edge),(3.303,.481,cam)]:
        box(x,y,z,w,w,.046,c,.92,.007)
    block(x,y,.397,.397)
def plaque(x,y,z,w,h,k):
    q=V((x,y,z))
    atlas(q,X,Z,w,h,'kham',k,1.18)
    for s in (-1,1):
        box(x+s*(w/2+.005),y,z,.013,.013,h+.022,gilt,.92,.003)
        box(x,y,z+s*(h/2+.005),w,.013,.013,gilt,.92,.003)
def panel(x,y,z,w,h):
    # Runs in the furniture maker's local frame, before placement.
    box(x,y,z,w,.056,h,cam,.94,.008)
    box(x,y-.032,z,w-.033,.034,h-.036,go,.97,.006)
    k=int(round((x+3.48)/.504))+1 if abs(w-.427)<.001 else round(10*abs(x+z))
    if y<3 and abs(w-.427)<.001:k+=1
    plaque(x,y-.05,z,w-.071,h-.078,k%4)
def cabinet():
    # Relief mouldings frame a flush shell veneer. Keep the old altar height and footprint.
    del groups['Tu_tho']
    group('Tu_tho')
    y=5.414
    for s in [-1,1]:
        for t in [-1,1]:
            lathe((s*.861,y+t*.285,F),[(.068,0),(.079,.028),(.061,.064),(.048,.088),(.073,.158)],cam,18)
        box(s*.883,y,.967,.059,.65,.795,cam,1,.009)
        for h in [.764,1.115]:
            box(s*.914,y,h,.037,.518,.308,go,1,.008)
            atlas(V((s*.934,y,h)),Y*s,Z,.46,.262,'kham',2 if s>0 else 3)
    box(0,y,.96,1.754,.632,.819,ebony,.81,.01)
    for h,w,d,t,c in [(.539,1.935,.725,.053,go),(.586,1.868,.688,.048,cam),
                         (1.301,1.863,.712,.069,go),(1.364,1.972,.765,.066,cam),(1.432,2.018,.819,.07,go)]:
        box(0,y,h,w,d,t,c,1,.011)
        box(0,y-d/2,h,w-.033,.009,.007,gilt)
    for i in [-3,-1,1,3]:
        x=i*.284
        lathe((x,5.071,.602),[(.048,0),(.049,.044),(.036,.074),(.029,.16),(.03,.518),(.038,.579),(.047,.611),(.046,.673)],go,14)
        for h in [.66,1.201]:ring((x,5.071,h),.043,.005,gilt,14)
    for i in range(3):
        x=(i-1)*.568
        box(x,5.084,.941,.467,.044,.633,go,.92,.007)
        box(x,5.062,.941,.433,.023,.596,cam,.92,.006)
        plaque(x,5.049,.925,.391,.473,[0,3,1][i])
        rod((x,5.06,1.2),(x,5.025,1.2),.015,gilt,16)
        ring((x,5.024,1.174),.029,.005,gilt,20,Y)
        for s in (-1,1):box(x+s*.172,5.048,1.196,.064,.012,.025,gilt,.86,.004)
    group('Kham_tu')
    for j in range(15):
        p=V(((j-7)*.119,5.056,1.302))
        rosette(p,.027,shell,6)
        for s in [-1,1]:
            tube([p+s*X*.023,p+s*X*.045+s*Z*.013,p+s*X*.061],[.003,.007,.002],shell,5)
def leaf_carving(q,v,w,c=edge):
    b=v.normalized().cross(Y)
    rows=[]
    for t,g in [(0,.15),(.27,.75),(.58,1),(.84,.52),(1,.025)]:
        r=q+t*v+w*b*sin(t*pi)*.41
        rows.append([r+b*w*s*g-Y*(1-abs(s))*.013 for s in [-1,0,1]])
    surface(rows,c,rev=True)
    surface([[p+Y*.018 for p in row] for row in rows],go)
    for i in [0,2]:
        line=[row[i] for row in rows]
        surface([line,[p+Y*.018 for p in line]],cam,rev=i==0)
def bloom(q,r,n,c):
    for j in range(n):
        v=X*cos(tau*j/n)+Z*sin(tau*j/n)
        leaf_carving(q,v*r,r*2.69/n,c)
    rod(q+Y*.012,q-Y*.021,r*.175,gilt,12)
def seasons():
    group('Tu_quy')
    y=4.77
    for z,w,d,h,c in [(3.233,3.52,.205,.144,cam),(3.15,3.34,.153,.038,edge),
                       (2.68,3.34,.127,.074,cam),(2.725,3.317,.138,.019,edge)]:
        box(0,y,z,w,d,h,c,.99,.008)
    for i in range(5):
        x=(i-2)*.79
        box(x,y,2.94,.047,.092,.453,go,.89,.006)
        for z in [2.794,3.089]:rod((x,y-.039,z),(x,y-.061,z),.013,gilt,10)
    for s in (-1,1):
        p=V((s*1.575,y,2.68))
        box(s*1.578,y,2.235,.084,.131,.923,cam,1,.012)
        lathe(p-Z*1.029,[(.006,0),(.048,.069),(.029,.11),(.06,.168)],edge,16)
        for i in range(2):
            path=[p-X*s*(.068+.511*t)+Z*(-.52*(1-t)**2+i*.105-.031) for t in np.linspace(0,1,12)]
            tube(path,.028-i*.009,go,8)
        for j in range(4):
            q=p-X*s*(.11+j*.091)-Z*(.458*(1-j/4)**2)
            leaf_carving(q,-X*s*.082+Z*.109,.032)
        bloom(p-X*s*.132-Z*.157-Y*.022,.116,8,edge)
    # Pine, chrysanthemum, bamboo and mai branches pass through the open frame.
    for i in range(4):
        p=V(((i-1.5)*.79,y,2.722))
        def pt(a,b,d=0):return p+X*a+Z*b-Y*d
        def twig(pts,r=.012):
            tube([pt(x,h) for x,h in pts],r,go,7)
        if i==0:
            twig([(-.32,0),(-.21,.067),(-.258,.163),(-.105,.191),(-.027,.305),(.139,.282),(.221,.404)],[.038,.033,.029,.025,.022,.019,.014])
            for x,z,b,h in [(-.232,.151,-.289,.264),(-.121,.193,-.126,.307),(-.022,.29,.083,.329),(.133,.28,.263,.209),(-.222,.072,.025,.098)]:
                twig([(x,z),(b,h)])
                for j in [-1,0,1]:
                    q=pt(b+.064*j,h+.024*(1-abs(j)))
                    for k in range(-3,4):
                        leaf_carving(q,(X*sin(.44*k)+Z*cos(.44*k))*.079,.012)
                    twig([(b,h),(b+.064*j,h+.024*(1-abs(j)))],.009)
        if i==1:
            for j in [-1,0,1]:
                x=j*.237;h=.331-abs(j)*.114
                twig([(-.082,0),(x*.45,.093),(x-.031,h-.048),(x,h)])
                bloom(pt(x,h,.015),.101 if j else .093,14,edge)
                for s in [-1,1]:leaf_carving(pt(x*.45,.093),X*s*.104+Z*.084,.043)
        if i==2:
            for j in range(3):
                x=(j-1)*.131
                for k in range(3):
                    b=x*(1+k*.18)
                    twig([(b,k*.14),(b+.18*x,(k+1)*.14)],.011)
                    if k:
                        twig([(b-.018,k*.14),(b+.018,k*.14)],.007)
                        for s in [-1,1]:
                            a=b+.074*s;z=.14*k+.056
                            twig([(b,k*.14),(a,z)],.006)
                            for l in [-1,0,1]:leaf_carving(pt(a,z),X*s*.076+Z*(l*.076-.027),.012)
        if i==3:
            twig([(-.283,0),(-.143,.087),(-.179,.17),(-.054,.187),(.05,.278),(.171,.255),(.289,.421)],[.032,.024,.021,.018,.014,.012,.007])
            for x,z,b,h in [(-.179,.17,-.255,.306),(-.055,.185,-.05,.345),(.167,.261,.286,.185),(-.145,.087,.097,.101)]:
                twig([(x,z),(b,h)])
                leaf_carving(pt((x+b)/2,(z+h)/2),X*.069+Z*.043,.019)
                bloom(pt(b,h,.012),.069,5,edge)
                bloom(pt(x,z,.012),.039,5,edge)
def door_relief(x):
    # Leaves fit inside the corner pockets of the lower diamond panel.
    for s in [-1,1]:
        for t in [-1,1]:
            p=V((x+s*.207,-.262,.921+t*.195))
            for v in [-s*.104*X,-t*.105*Z]:
                leaf_carving(p,v,.021,edge)
            bloom(p-Y*.011,.038,5,go)
    for s in [-1,1]:
        q=V((x+s*.199,-.264,1.276))
        for t in [-1,1]:
            leaf_carving(q,t*X*.074,.018,edge)
        rod(q,q-Y*.01,.014,gilt,10)
