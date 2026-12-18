"""Nhà chữ Đinh Nam Bộ. Metres, front towards -Y, Z up."""
from pathlib import Path
project=Path(__file__).resolve().parent
src=project.parent/'ngoi-bac'/'build.py'
# Reuse the shared cabinetmaking, tea service, bedding and kitchen meshes.
entry,script=__name__,__file__
__name__,__file__='prefabs',str(src)
exec(compile(src.read_text(),str(src),'exec'))
__name__,__file__=entry,script
out=Path(os.getenv('EXPORT_DIR',out))
prefabs=prepare
walnut='wood:bf8051'
ironwood='wood:a46140'
shell='glaze:eedcaa'
def shift(keys,x=0,y=0,z=0,a=0):
    for k in keys.split():
        place_group(k,x,y,z,a)
        anchors[k]=Matrix.Rotation(a,3,'Z')@anchors[k]+V((x,y,z))
def copy_group(k,new,x,y,z,a=0):
    groups[new]={m:[v,f,n,c,t] for m,(v,f,n,c,t) in groups[k].items()}
    anchors[new]=anchors[k].copy()
    shift(new,x,y,z,a)

def hip(key,cx,cy,w,d,e,rise):
    """A continuous four-slope roof. Clip parallel courses at the hip rafters."""
    group(key)
    C=V((cx,cy,e))
    A,B=(X,Y) if w>=d else (Y,-X)
    long,short=max(w,d)/2,min(w,d)/2
    crest=long-short
    for uaxis,vaxis,L in [(A,-B,long),(-A,B,long),(B,A,short),(-B,-A,short)]:
        def pt(x,t,h=0):
            return C+uaxis*x+vaxis*(long+short-L-t)+Z*(rise*t/short-.072*sin(pi*t/short)+h)
        n=round(L/.119);pitch=2*L/n
        count=round(hypot(short,rise)/.265)
        step=short/count
        for k in range(count):
            t=k*step;b=min(t+step,short)
            # Underlay above the exposed rafters.
            p=[pt(-L+t,t,-.037),pt(L-t,t,-.037),pt(L-b,b,-.037),pt(-L+b,b,-.037)]
            face(p[:3] if abs(L-b)<1e-4 else p,'clay:8e542f',light=.68)
            if k%2==0:
                rod(pt(-L+t,t,-.111),pt(L-t,t,-.111),.059,walnut,9,.82)
            for i in range(n):
                left=-L+i*pitch
                if left>=L-t or left+pitch<=-L+t:continue
                col='clay:'+pick(['ab5539','b96743','97472e','ac5936','ae5833','b06947'])
                if u(0,1)<.036+.1*(abs(left)/L)**6:col='clay:80724b'
                profile=[(0,0),(.22,.023),(.35,.075),(.5,.091),(.65,.075),(.78,.023),(1,0)]
                shade=u(.76,1.09)
                rows=[]
                for depth,dh in [(t-.017,-.021),(t-.017,.016),(b+.003,0)]:
                    limit=L-max(0,min(short,depth))
                    rows.append([pt(min(limit,max(-limit,left+a*pitch)),depth,h+dh) for a,h in profile])
                surface(rows,col,[(a*.52,uv) for uv in [0,.047,.45] for a,h in profile],
                         [shade*q for q in [.46,1,.86] for a,h in profile])
                if k==0:
                    q=pt(left+pitch/2,-.019,.037)
                    rod(q-vaxis*.02,q+vaxis*.012,.065,col,12)
                    ring(q+vaxis*.014,.047,.005,'clay:e29c67',12,vaxis)
                    rod(q+vaxis*.01,q+vaxis*.022,.017,'clay:844630',9)
                    if i%2==0:
                        x=left+pitch/2
                        rod(pt(x,0,-.188),pt(x,min(short,L-abs(x)),-.188),.062,walnut,9,.83)
        beam(pt(-L,0,-.154),pt(L,0,-.154),.107,.216,ironwood,.98,.013)
        # Tile rolls bedded in lime mortar along each diagonal.
        tline=[pt(-L+t,t,.093) for t in [short*j/14 for j in range(15)]]
        tube(tline,.137,'grit',10,.69)
        tube([p+Z*.096 for p in tline],.084,'clay:86442c',10)
        for p in tline[:-1]:ring(p+Z*.096,.085,.009,'clay:bf7553',10,(tline[-1]-tline[0]).normalized())
    for h,r,mat in [(.089,.194,'grit'),(.234,.114,'clay:88412b'),(.312,.067,'clay:c16b44')]:
        rod(C-A*crest+Z*(rise+h),C+A*crest+Z*(rise+h),r,mat,16,.82)
    for s in (-1,1):
        a=C+s*A*crest+Z*rise
        tube([a-s*A*.35+Z*.281,a+Z*.304,a+s*A*.15+Z*.405,a+s*A*.175+Z*.513],[.096,.102,.075,.024],'clay:a45134',12)

def rosette(p,r,mat=shell,n=8):
    for j in range(n):
        v=X*cos(tau*j/n)+Z*sin(tau*j/n)
        tube([p+v*.14*r,p+v*.57*r,p+v*r],[r*.028,r*.137,.002],mat,6)
    rod(p,p-Y*.012,.18*r,brass,14)
def fret(x,y,z,w):
    # Carved openwork frieze with mirrored S scrolls, leaf tips and central flower.
    p=V((x,y,z))
    for s in [-1,1]:
        box(x,y,z+s*.203,w,.089,.053,walnut,.94,.009)
        q=p+X*s*w*.478
        tube([q-Z*.48,q-X*s*.032-Z*.35,q-X*s*.244-Z*.217,q-X*s*.52-Z*.2],[.046,.083,.069,.031],walnut,10)
    count=round((w-.41)/.44)
    for i in range(count):
        q=p+X*((i-(count-1)/2)*(w-.39)/count)
        for s in [-1,1]:
            c=q+X*.105*s
            tube([c+X*s*cos(j*.28)*(.114-j*.0038)+Z*s*sin(j*.28)*(.168-j*.0058) for j in range(23)],.022,walnut,7)
            tube([q,c+Z*s*.145,c+X*s*.115+Z*s*.176],[.023,.029,.013],walnut,8)
        rod(q-Y*.02,q+Y*.02,.047,ironwood,12)
        rosette(q-Y*.027,.061,brass,6)
    ring(p-Y*.062,.164,.023,walnut,28,Y)
    rod(p-Y*.049,p-Y*.079,.158,ironwood,28)
    rosette(p-Y*.082,.126)

# Keep the shared models untouched. Load only this house's custom joinery.
file=project/'joinery.py'
exec(compile(file.read_text(),str(file),'exec'))

def plank(p,A,L,lo,hi,plaster=False):
    if hi<=lo or L<.001:return
    if plaster:
        beam(p+Z*((lo+hi)/2),p+A*L+Z*((lo+hi)/2),.133,hi-lo,lime,.98)
        return
    if p.y<7:
        raised_panel(p,A,L,lo,hi)
        return
    n=max(1,round(L/.228))
    for j in range(n):
        q=p+A*((j+.5)*L/n)
        beam(q+Z*lo,q+Z*hi,L/n-.002,.071,walnut,u(.6,.89),.004,A)
    for h in [lo+.037,hi-.045]:
        beam(p+Z*h,p+A*L+Z*h,.106,.083,ironwood,1,.005)
def wall(x,y,A,L,openings=(),top=3.43,plaster=False):
    p=V((x,y,0));last=0;start=0
    def fill(a,b,lo,hi):plank(p+A*a,A,b-a,lo,hi,plaster)
    for c,w,z,h in sorted(openings):
        left,right=c-w/2,c+w/2
        fill(start,left,F,top);start=right
        fill(left,right,F,z);fill(left,right,z+h,top)
        for a in (left-.039,right+.039):
            q=p+A*a
            beam(q+Z*F,q+Z*top,.084,.153,lim,.88,.007,A)
        if z>F+.09:
            beam(p+A*left+Z*(z-.033),p+A*right+Z*(z-.033),.236,.076,lim,.816,.008)
            for j in range(1,10):
                q=p+A*(left+w*j/10)
                rod(q+Z*z,q+Z*(z+h),.019,walnut,10)
        else:
            block(*(p+A*((last+left)/2))[:2],*(abs(a)*(left-last)+.09 for a in A[:2]))
            last=right
    fill(max([c+w/2 for c,w,z,h in openings]+[0]),L,F,top)
    block(*(p+A*((last+L)/2))[:2],*(abs(a)*(L-last)+.09 for a in A[:2]))

def main_house():
    group('Nen_dap')
    box(0,2,.168,16.4,8.4,.336,'grit',.85,.026)
    pavement()
    for i in range(3):
        h=.08+i*.103
        box(0,-2.475-.18*(2-i),h/2+.031,5.6,.55,h-.062,slate,.68,.007)
        for j in range(7):
            box((j-3)*.802,-2.475-.18*(2-i),h+.044,.8,.54,.088,slate,1,.013)
    group('San_gach')
    box(0,-4.2,.016,16.42,4,.032,'grit',.77)
    pave(-8.2,8.2,-6.2,-2.2,.082,.4,.88)
    group('Vach_dat_va_khung')
    for s,side in [(-1,'trai'),(1,'phai')]:
        start=5.25 if s>0 else -8
        wall(start,0,X,2.75,[(1.375,1.354,1.424,1.038)])
        wall(s*8,0,Y,6,[(2.86,1.48,1.46,1.06)])
        if s==1:group('Vach_go')
        wall(s*5.25,0,Y,6,[(1.43,1.136,F,2.22)])
        group('Vach_dat_va_khung')
        wall(start,6,X,2.75,[(1.375,1.42,1.54,1.044)])
    wall(-5.25,6,X,10.5,[(1.75,1.58,1.51,1.047),(9.61,1.285,F,2.25)])
    for x in [-7.954,-5.25,-1.75,1.75,5.25,7.954]:
        for y in [-1.91,0,5.985]:
            if (x,y)==(-1.75,-1.91):group('Cot_hien')
            lotus_post(x,y,.151 if y<0 else .137)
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
        lotus_post(x,4.77,.144)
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
    group('Bao_lam')
    for x in [-3.5,0,3.5]:fret(x,-1.91,3.076,3.31)
    # Sloping louvres in each moving door leaf. Fold pivots come from the common joinery.
    for i,k in enumerate(facade):
        pivot=anchors[k].copy()
        group(k,pivot)
        x=(-3.5+i//4*3.5)+[-1.125,-.375,1.125,.375][i%4]
        door_relief(x)
        for j in range(13):
            q=V((x,-.235,1.552+j*.0491))
            beam(q-Y*.032-Z*.02,q+Y*.032+Z*.02,.584,.012,walnut,.97,.002,X)
    group('Mai_thao_roi')
    hip('Mai_thao_roi',0,2,17.52,9.52,3.31,3.08)
    for x in [-5.25,-1.75,1.75,5.25]:
        h=3.31+min(1,(8.76-abs(x))/4.76)*3.08-.37
        beam((x,2,3.395),(x,2,h),.149,.149,walnut,.94,.009)
        for s in [-1,1]:
            beam((x,2+s*4.27,3.368),(x,2+s*max(0,abs(x)-4),h),.168,.146,walnut,.89,.005)
            beam((x,2,3.488),(x,2+s*1.63,4.917),.103,.133,walnut,.92)
    for s,side in [(-1,'trai'),(1,'phai')]:
        window('hien_'+side,6.625*s,0,0,1.354,1.424,1.038)
        window('hoi_'+side,8*s,2.86,s*pi/2,1.48,1.46,1.06)
        window('hau_'+side,6.625*s,6,pi,1.42,1.54,1.044)
    window('khach',-3.5,6,pi,1.58,1.51,1.047)
    group('Moc_hien')
    for x,z in [(-5.25,2.04),(5.25,1.896)]:
        rod((x,-1.91,z),(x,-2.193,z),.018,brass,10)
    rod((2.582,-1.91,2.546),(2.582,-1.91,3.061),.012,brass)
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
def plank_bed():
    group('Bo_van')
    x,y=3.4,2.945
    for s in [-1,1]:
        for t in [-1,1]:
            p=V((x+s*.959,y+t*.739,F))
            lathe(p,[(.083,0),(.094,.031),(.069,.078),(.048,.17),(.073,.239),(.083,.361)],walnut,18)
        box(x+s*.962,y,F+.309,.087,1.558,.155,ironwood,.96,.012)
        box(x,y+s*.748,F+.314,1.993,.114,.149,ironwood,.96,.009)
        for j in range(9):
            q=V((x+(j-4)*.213,y+s*.806,F+.315))
            rosette(q,.052,shell,6)
            ring(q,.061,.004,brass,18,Y)
        box(x,y+s*.439,F+.446,2.275,.875,.118,walnut,1.14,.016)
    obstacle('Bo_van')
    # Separate lacquer tray, covered teacups and a handled pot, aligned on the slab.
    for k in defs['tea'].split():
        copy_group(k,'Van_'+k,3.51-(-3.5),2.96-3.09,F+.505-1.035)
def table():
    group('Ban_an')
    x=5.615;y=10.682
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
    group('Nha_duoi')
    box(5.5,12.5,.169,5.28,9.28,.338,'grit',.87,.024)
    pave(2.86,8.14,7.86,17.14,F,.374,1.04)
    wall(3,8,X,5,[(1.36,1.39,F,2.314),(3.708,1.285,1.286,1.15)],3.164)
    wall(3,8,Y,9,[(1.217,1.38,F,2.31),(3.306,1.53,1.264,1.261),(6.092,1.451,F,2.28)],3.164)
    wall(8,8,Y,9,[(2.61,1.64,1.349,1.209),(5.752,1.32,1.353,1.097)],3.164)
    wall(3,17,X,5,[],3.164,True)
    for x in [3,8]:
        for y in [8,12.556,17]:
            stone_post(x,y,3.22,.105,F)
            if x==3:box(5.5,y,3.149,5.35,.158,.178,lim,.77,.009)
        box(x,12.5,3.12,.157,9.46,.187,lim,.86,.008)
    group('Thong_gio')
    for x in [4.38,6.673]:
        for j in range(8):
            q=V((x+(j-3.5)*.22,16.916,2.788))
            box(q.x,q.y,q.z,.211,.032,.24,'grit',.31,.007)
            for s in [-1,1]:
                beam(q+Z*.11*s-Y*.029,q+X*.103-Y*.029,.036,.025,'clay:c07a59')
                beam(q+Z*.11*s-Y*.029,q-X*.103-Y*.029,.036,.025,'clay:c07a59')
    hip('Mai_bep',5.5,12.5,6.036,10.14,2.994,1.844)
    window('nha_duoi',6.708,8,0,1.285,1.286,1.15)
    window('san',3,11.306,-pi/2,1.53,1.264,1.261)
    window('an',8,10.61,pi/2,1.64,1.349,1.209)
    window('bep',8,13.752,pi/2,1.32,1.353,1.097)
    group('Hanh_lang')
    box(4.736,7.03,.169,6.808,1.711,.338,'grit',.84,.014)
    pave(1.332,8.14,6.199,7.861,F,.403,.94)
    for i in range(2):
        box(1.164-i*.282,7.023,.246-i*.037,.32,1.409,.143-i*.074,slate,.92,.01)
    for x in [1.549,3.128,5.238,7.915]:
        for y in [6.356,7.692]:
            stone_post(x,y,2.813,.077,F)
        box(x,7,2.797,.107,1.904,.118,walnut,.89,.006)
    for y in [6.356,7.692]:
        box(4.738,y,2.812,6.99,.122,.122,walnut)
    roof('Mai_loi',(4.736,7,0),X,Y,3.554,.692,2.952,.321,False)
    for z in [.572,1.215]:
        box(7.915,7.022,z,.082,1.338,.079,walnut,.9,.012)
    for j in range(9):
        lathe((7.915,6.496+j*.132,.592),[(.028,0),(.036,.063),(.019,.201),(.034,.357),(.018,.435),(.036,.55),(.027,.6)],walnut,10)
    table()
    # A narrow rack for the jars and the food-safe side of the kitchen.
    group('Ke_chen')
    x=7.413;y=12.301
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
    box(6.588,16.883,1.321,2.312,.134,1.868,'grit',.86,.012)
    for i in range(7):
        for j in range(4):
            box(6.588+(j-1.5)*.561,16.807,.526+i*.258,.552,.047,.252,'clay:b47348',u(.43,.78),.005)

def washing():
    group('San_nuoc')
    box(-2.676,11.651,.064,11.068,10.92,.128,'grit',.79,.021)
    pave(-8.21,2.859,6.208,17.111,.177,.403,.899)
    group('San_rua')
    x=.894;y=14.513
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
        x=.896+.54*j;y=15.865
        mat='glaze:8b5437' if j==1 else 'glaze:a57645'
        lathe((x,y,.177),[(.246,0),(.282,.047),(.328,.126),(.409,.364),(.43,.59),(.397,.771),(.334,.853),(.263,.891),(.272,.918),(.286,.935),(.264,.951),(.239,.939),(.219,.884)],mat,40)
        for h,r in [(.078,.31),(.744,.407),(.776,.397),(.919,.275)]:
            ring((x,y,.177+h),r,.009,'glaze:684632',40)
        lathe((x,y,1.125),[(.307,0),(.304,.025),(.215,.078),(.043,.102),(.026,.123),(.046,.139),(.043,.162),(.011,.171)],'weave',36)
        for i in range(4):ring((x,y,1.151+i*.021),.297-i*.041,.006,rope,32)
        block(x,y,.844,.844)

def incense():
    group('Lu_dong')
    x=-.34;y=5.173;z=1.467
    for i in range(3):
        v=radial(tau*i/3)
        p=V((x,y,z))
        tube([p+v*.091,p+v*.079+Z*.055,p+v*.107+Z*.105],[.019,.011,.026],brass,10)
    lathe((x,y,z),[(.052,.067),(.108,.096),(.124,.159),(.112,.203),(.073,.232),(.094,.271),(.102,.288),(.071,.306),(.044,.321),(.028,.342),(.035,.378),(.008,.404)],'metal:cd8d47',30)
    for s in [-1,1]:
        q=V((x+s*.098,y,z+.147))
        tube([q,q+X*s*.05+Z*.027,q+X*s*.056+Z*.139,q+X*s*.029+Z*.171,q+Z*.154,q-X*s*.016+Z*.122],.012,brass,9)
    for h,r in [(.137,.122),(.173,.123),(.27,.094),(.296,.092)]:ring((x,y,z+h),r,.005,brass,30)
    cabinet()

def prepare():
    global W,D,F,P,slug,bounds,groups,anchors,motion,shutters,catalog
    prefabs()
    slug='nha-dat-co-nam-bo'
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
    shift('Den_dau',0,.302,-.042)
    shift('Hanh_tim Non_la',0,.283)
    shift('Choi',-.26,0)
    shift('Chau_trai Chau_phai',0,.328)
    shift('Gio_ca',-.29,.05)
    shift('Chum_nho Lu_nuoc Gao_dua',0,-.06)
    shift('Gian_tam Cua_tam Cua_ve_sinh Mai_tam Ban_cau Hu_tro Chau_tam Lu_tam Gia_khan Thoat_nuoc Binh_phong',.462,3.512)
    shift(defs['armoire'],3.283,3.991,.185)
    shift(defs['kitchen'],2.884,4.016,.185)
    shift('Gia_treo '+defs['tools'],2.884,3.961,.185)
    shift('Ke_bep Cui_bep Thot Dao_bep Gia_vi',2.965,3.056,.185)
    shift('Cui_ngoai',6.963,3.479,.184)
    main_house();plank_bed();incense();annex();washing()
    for k in 'Tu_tho Buc_tho Tu_che Giuong_go Tu_ao Giuong_chieu Ruong_ao Ban_tra Ghe_trong Ghe_ngoai Sap_tre Lu_nuoc Chum_nho Chau_trai Chau_phai Gio_ca Chan_bat Bep_cui Ke_bep Cui_ngoai Binh_phong Ban_cau Hu_tro Chau_tam Lu_tam'.split():
        obstacle(k)
    for x in [-7.81,-5.43,-3.046]:block(x,15.414,.161,2.844)
    block(-5.43,16.727,4.832,.15)
    for l,r in [(-7.81,-7.145),(-6.176,-4.799),(-3.812,-3.046)]:block((l+r)/2,14.04,r-l,.175)
    # Step down from the two side exits to the washing court.
    group('San_nuoc')
    for y in [9.217,14.092]:
        box(2.657,y,.227,.401,1.568,.103,'grit',1,.013)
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
            if label=='Cửa bức bàn':entry[0]='Ba bộ cửa lá sách'
    catalog[0].extend([sel('Cửa buồng ngủ','Cua_buong_trai',65),sel('Lư đồng','Lu_dong'),sel('Bộ ván ngựa','Bo_van'),sel('Khay trà trên ván',' '.join('Van_'+k for k in defs['tea'].split())),sel('Bộ bàn ăn','Ban_an Ghe_dai Mam_com',37),sel('Bàn ăn','Ban_an'),sel('Ghế dài','Ghe_dai'),sel('Mâm cơm','Mam_com'),sel('Kệ chén','Ke_chen'),sel('Vách bếp','Cuoi_bep')])
    catalog[1].extend([sel('Cửa hậu','Cua_hau',-14),sel('Bao lam chạm hoa','Bao_lam',9),sel('Nhà dưới','Nha_duoi Mai_bep Thong_gio',-39),sel('Mái nhà dưới','Mai_bep',-46),sel('Hành lang có mái','Hanh_lang Mai_loi'),sel('Sân nước','San_nuoc'),sel('Đôi lu đậy nắp','Doi_lu'),sel('Sàn rửa và rãnh','San_rua'),sel('Thau đồng','Thau_dong')])
    for label,keys,angle in sum(catalog,[]):
        if 'Nen_dap' in keys:keys.append('Gach_bong')
        if 'Vach_dat_va_khung' in keys:keys.extend(['Vach_go','Cot_hien'])
    catalog[0].extend([sel('Bao lam tứ quý','Tu_quy',8),sel('Vách gỗ ô nổi','Vach_go',72)])
    catalog[1].extend([sel('Cột và tảng sen','Cot_hien',15),sel('Gạch bông và viền','Gach_bong',9)])
    for label,keys,_ in sum(catalog,[]):assert all(k in groups for k in keys),label
    entries=sum(catalog,[])
    assert len(entries)==len({label for label,_,_ in entries})==len({tuple(keys) for _,keys,_ in entries})
    print('CATALOGUE',list(map(len,catalog)),len(motion),flush=True)
def build():
    prepare()
    export()
    plan=json.loads((studio/'plan.json').read_text())
    plan.update(catalog=catalog,center=[0,5.56,2.07],span=26,floorLift=.185,extraRoofs=['Mai_bep','Mai_tam','Mai_loi'],motion=motion)
    (studio/'layout.json').write_text(json.dumps(plan,ensure_ascii=False,separators=(',',':')))
    if os.getenv('SAVE','1')=='1':load_house()
if __name__=='__main__' and not os.getenv('PARTS'):build()
