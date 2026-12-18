"""Hipped roof, lime ridges, trusses and folding doors. Dimensions in metres."""
mapped.update({'liet','linh'});mats.update({'liet','linh'})
creamstone='grit:e6d4ab'; ink='glaze:295469'; cel='glaze:539487';white='glaze:f5e5c0'
ochre='daub:f4c77c';red='clay:ab5535'; teakwood='wood:985a3d';eb='wood:6e422c'
def coin(q,r,i,sign=1):
    a=X*sign;b=Z;axis=-Y*sign
    rod(q-axis*.015,q+axis*.012,r*1.08,creamstone,40)
    p=q+axis*.014
    for j in range(40):
        a0,a1=[tau*k/40 for k in (j,j+1)]
        vs=[(0,0),(cos(a0),sin(a0)),(cos(a1),sin(a1))]
        face([p+r*(a*x+b*y) for x,y in vs],'linh',[(.25+.5*(i%2)+x*.246,.75-.5*(i//2)+y*.246) for x,y in vs],1.08)
    ring(p,r*1.015,.019,ink,36,Y)
    ring(p,r*1.069,.012,white,36,Y)
def flame_scroll(p,s,A=X,size=1):
    for k,c in enumerate([creamstone,ink,cel]):
        path=[p+size*(s*A*(t*.62-.167*t**3)+Z*(.03+.54*t**3+k*.052*(1-t))) for t in np.linspace(0,1,11)]
        tube(path,[size*(.081 if not k else .026)*(1-.87*i/10) for i in range(11)],c,9)
    tube([p+size*(s*A*(.23+cos(t)*(.164-.016*t))+Z*(.206+sin(t)*(.157-.017*t))) for t in np.linspace(-1.7,4.9,22)],.031*size,creamstone,8)
def ridge(cx,cy,z,length,major):
    if major:group('Bo_noc')
    for h,d,a,c in [(.082,.285,.17,creamstone),(.19,.187,.134,creamstone),(.278,.225,.066,ink),(.329,.137,.051,cel)]:
        box(cx,cy,z+h,length+.117,d,a,c,1,.008)
    for sign in [-1,1]:
        for k in range(round(length/.18)):
            dx=length/round(length/.18)
            q=V((cx-length/2+dx*(k+.5),cy+.097*sign,z+.205))
            box(*q,dx-.003,.014,.076,[cel,white,ink,white][k%4],1)
        flame_scroll(V((cx+sign*length*.5,cy,z+.251)),sign,size=1 if major else .62)
    if not major:return
    # A central roundel on a bed of cloud scrolls, finished on both slopes.
    p=V((cx,cy,z+.559))
    rod(p-Y*.116,p+Y*.116,.292,creamstone,36)
    for s in [-1,1]:
        coin(p-s*Y*.119,.248,3 if s<0 else 0,s)
        for j in range(3):
            a=V((cx+s*(.297+j*.209),cy,z+.345))
            flame_scroll(a,s,size=.58-.107*j)
        for j in range(9):
            v=X*s*sin(j*pi/18)+Z*cos(j*pi/18)
            if j==0 and s<0:continue
            tube([p+v*.266,p+v*.336,p+v*(.447 if j%2==0 else .388)],[.041,.039,.005],red if j%2==0 else cel,8)
def ngoi(key,x,y,w,d,e,rise):
    group(key)
    major=key=='Mai_thao_roi'
    L,H=w/2,d/2
    assert L>H
    c=V((x,y,e))
    def z(t):return t*rise/H-.054*sin(pi*t/H)
    for A,B,R in [(X,-Y,L),(-X,Y,L),(Y,X,H),(-Y,-X,H)]:
        def pt(u,t,h=0):return c+A*u+B*(L+H-R-t)+Z*(z(t)+h)
        steps=round(hypot(H,rise)/.128)
        pitch=H/steps
        for j in range(steps):
            t=j*pitch;t1=(j+1)*pitch
            a=R-t;b=max(0,R-t1)
            shade=u(.85,1.06)
            # A raised edge and a recessed overlap for each staggered row of flat tiles.
            count=max(1,round(a*1.8))
            for k in range(count):
                f=k*2/count-1;g=(k+1)*2/count-1
                points=[(f*a,t),(g*a,t),(g*b,t1),(f*b,t1)]
                if b<1e-6:points.pop()
                face([pt(m,n,.027 if n==t else -.002) for m,n in points],'liet',
                     [(m/.992+.0625*(j%2),((j%4)+(.017 if n==t else .983))*.25) for m,n in points],shade)
            face([pt(-a,t,-.009),pt(a,t,-.009),pt(a,t,.027),pt(-a,t,.027)],'clay:7f482f',light=.94)
            if j%6==0:
                beam(pt(-a,t,-.112),pt(a,t,-.112),.086,.103,teakwood,.84)
        # The ceiling side of the tile bed and exposed timber battens.
        for j in range(6):
            t=H*j/6;b=H*(j+1)/6
            q=[pt(-R+t,t,-.046),pt(-R+b,b,-.046),pt(R-b,b,-.046),pt(R-t,t,-.046)]
            if (q[1]-q[2]).length<.0001:q.pop(2)
            face(q,'clay:975b3e',light=.76)
        for i in range(1,round(2*R/.234)):
            v=R*(i*2/round(2*R/.234)-1)
            beam(pt(v,0,-.188),pt(v,min(H,R-abs(v)),-.188),.069,.086,teakwood,.84)
        for h,w0,b0,m in [(-.141,.121,.216,eb),(-.035,.164,.073,red),(-.009,.179,.018,creamstone)]:
            beam(pt(-R,0,h),pt(R,0,h),w0,b0,m,.92,.005)
        line=[pt(-R+t,t,.086+.104*exp(-t*4)) for t in np.linspace(0,H,19)]
        tube(line,.121,creamstone,10)
        tube([p+Z*.091 for p in line],.057,cel,10)
        for i,p in enumerate(line[:-1]):ring(p+Z*.092,.058,.008,white,10,(line[-1]-line[0]).normalized())
        flame_scroll(line[0]-Z*.032,1,(B-A).normalized(),.64 if major else .38)
    ridge(x,y,e+rise,2*(L-H),major)
def hue_post(x,y,top,r=.137):
    o=V((x,y,F))
    box(x,y,F+.044,.401,.401,.088,'grit',.8,.014)
    lathe(o,[(.197,.087),(.2,.11),(.167,.128),(.161,.159),(.181,.197),(.176,.218),(.155,.231)],'grit',24)
    for i in range(16):
        p=radial(i*tau/16);v=p.cross(Z)
        rows=[[o+p*(R+.012*(1-abs(a)))+Z*h+v*a*w for a in [-1,0,1]] for h,R,w in [(.118,.166,.012),(.151,.155,.029),(.196,.176,.026),(.217,.169,.002)]]
        surface(rows,'grit',rev=True)
    lathe(o,[(r*1.081,.225),(r*1.108,.257),(r,.285),(r*1.027,.419),(r*1.036,1.33),(r*.948,top-F-.19),(r*1.024,top-F-.13),(r,top-F)],teakwood,24)
    for h in [F+.271,top-.154]:ring((x,y,h),r*1.047,.011,eb,24)
    for h,w,d in [(.093,.336,.074),(.034,.394,.063)]:
        box(x,y,top-h,w,w,d,go,.89,.01)
    block(x,y,.384,.384)
def keo():
    group('Vi_keo')
    for x in (-5.25,-1.75,1.75,5.25):
        half=4.85-max(0,abs(x)-4)
        high=3.316+(half/4.85)*2.65-.41
        box(x,2.05,3.358,.179,8.54,.19,teakwood,.94,.009)
        for s in [-1,1]:
            # Sloping keo members bear on the outer posts and rise to the ridge.
            y=2+s*4.375; end=2+s*max(0,abs(x)-4)
            beam((x,y,3.277),(x,end,high),.179,.177,go,.97,.009,X)
            box(x,2+s*2.38,3.489,.165,.226,.27,cam,.9,.012)
            for offset,thick in [(2.38,.149),(.0,.185)]:
                if not offset and (s<0 or abs(x)>4):continue
                h=3.316+2.65*(4.85-offset)/4.85-.406
                yy=2+s*offset
                box(x,yy,(3.42+h)*.5,thick,thick,h-3.42,teakwood,1,.007)
                for h0 in [3.528,h-.103]:
                    box(x,yy,h0,thick+.078,thick+.078,.076,edge,.78,.011)
        if abs(x)<4:
            for z,w in [(4.084,4.91),(4.717,2.817)]:
                box(x,2,z,.206,w,.176,cam,.93,.014)
                for s in [-1,1]:
                    box(x,2+s*w*.397,z+.127,.198,.359,.096,go,.99,.014)
                    beam((x,2+s*.12,z-.144),(x,2+s*w*.377,z+.104),.126,.122,teakwood,.96,.009,X)
            lathe((x,2,3.47),[(.154,0),(.184,.075),(.116,.171),(.158,.202),(.1,.284)],teakwood,12)
    for x in [-1.75,1.75]:
        hue_post(x,1.294,3.44,.131)
    for y,z in [(1.294,3.363),(4.77,3.36)]:
        box(0,y,z,10.61,.168,.18,eb,1,.009)
    box(0,2,5.58,8.17,.16,.169,go,1,.008)
def bang_khoa():
    # Each leaf retains the shared hinge origin and the central sliding latch.
    for i,key in enumerate(facade):
        j=i%4;s=-1 if j<2 else 1
        x=(i//4-1)*3.5+[-1.125,-.375,1.125,.375][j]
        del groups[key]
        group(key,anchors[key])
        y=-.222
        for d in [-1,1]:
            box(x+d*(.321 if j%2 and d==-s else .331),y,1.499,.069 if j%2 and d==-s else .079,.077,1.994,teakwood,.89,.005)
        for z,h in [(.565,.126),(1.184,.097),(2.375,.101),(2.462,.061)]:
            box(x,y,z,.599,.078,h,teakwood,.91,.005)
        box(x,y,.884,.595,.046,.513,eb,.88,.007)
        for d in [-1,1]:
            box(x,y+d*.026,.884,.521,.018,.444,go,.78,.006)
            for a in [-1,1]:
                box(x+a*.273,y+d*.032,.884,.021,.019,.486,edge,.72,.004)
                box(x,y+d*.032,.884+a*.236,.538,.019,.022,edge,.72,.003)
        q=V((x,y-.04,.882))
        for d in [-1,1]:
            for b in [-1,1]:
                v=q+X*d*.195+Z*b*.143
                beam(v,v-X*d*.095,.013,.018,edge)
                beam(v,v-Z*b*.071,.014,.017,edge)
        ring(q,.142,.01,edge,24,Y)
        bloom(q-Y*.005,.122,8,edge)
        for n in range(-4,5):
            a=x+n*.063
            box(a,y,1.793,.021,.034,1.097,go,.98,.004)
        for z in [1.278,1.421,2.174,2.305]:
            box(x,y,z,.605,.048,.024,teakwood,1,.003)
        for z in [1.35,2.24]:
            for k in range(4):
                p=V((x+(k-1.5)*.146,y-.023,z))
                for a in (-1,1):
                    for b in (-1,1):beam(p+X*.073*a,p+Z*.064*b,.016,.017,edge,.87)
        for h in [.696,1.491,2.321]:
            hinge(anchors[key].x,-.269 if j%2==0 else -.158,h,s,.91)
        if j%2:
            escutcheon(x-s*.269,-.263,1.184,.832)
            box(x-s*.269,-.149,1.116,.061,.091,.098,iron,.79,.005)
def eave():
    group('Dieu_khac')
    for i,x in enumerate([-5.25,-1.75,1.75,5.25]):
        q=V((x,-1.91,3.058))
        for s in [-1,1]:
            beam(q-X*.01*s-Z*.349,q+X*s*.654+Z*.244,.095,.116,cam,.94,.013,Y)
            tube([q+X*s*(.13+.511*t)-Z*(.28-.51*sqrt(t)) for t in np.linspace(0,1,12)],.029,go,7)
            for k in range(3):
                leaf_carving(q+X*s*(.176+.086*k)+Z*(.086*k-.122)-Y*.062,X*s*.132-Z*.028,.036,edge)
        box(x,-2.068,3.065,.369,.152,.412,eb,.89,.024)
        coin(V((x,-2.156,3.064)),.153,i)
def silk_lantern(x,key):
    group(key)
    p=V((x,-1.61,2.51))
    rod(p+Z*.23,p+Z*.856,.007,bronze)
    lathe(p,[(.067,-.24),(.126,-.198),(.188,-.067),(.192,.059),(.145,.187),(.067,.25)],'cloth:d9482e',16,light=1.28)
    for i in range(12):
        v=radial(i*pi/6)
        tube([p+Z*h+v*r for r,h in [(.068,-.24),(.127,-.198),(.19,-.067),(.194,.059),(.148,.187),(.072,.249)]],.005,gilt,5)
    for s in (-1,1):
        lathe(p+Z*.241*s,[(.084,-.019),(.088,.002),(.065,.039)],eb,16)
        ring(p+Z*.241*s,.09,.006,gilt,16)
    for j in range(18):
        v=radial(j*tau/18)
        tube([p-Z*.249,p-Z*.314+v*.015,p-Z*u(.435,.468)+v*.031],.005,'b6321e',5)
    ring(p-Z*.322,.026,.008,gilt)
