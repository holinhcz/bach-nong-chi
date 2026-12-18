"""Front screen, shallow rock basin and writing table."""
def screen():
    group('An_thu')
    y=-9.07
    for h,w,d,b,c in [(.182,5.104,.693,.198,'grit'),(.347,4.971,.533,.139,creamstone),(.438,4.868,.451,.054,ink),
                       (.562,4.716,.435,.191,ochre),(.694,4.85,.511,.081,creamstone)]:
        box(0,y,h,w,d,b,c,.97,.016)
    for j in range(-1,2):
        x=j*1.536;h=1.216 if j else 1.445
        box(x,y,h,1.541,.237,2*h-1.396,ochre,.98,.01)
        for s in (-1,1):
            for z in [.78,2*h-.769]:
                box(x,y+s*.137,z,1.459,.041,.037,ink,1,.003)
            for a in [-1,1]:
                box(x+.687*a,y+s*.137,h,.033,.039,2*h-1.543,ink,1,.003)
            if j:
                coin(V((x,y-s*.132,h)),.377,(0 if j==-1 else 3) if s>0 else (1 if j==-1 else 2),s)
            else:
                p=V((0,y-.138*s,h))
                rod(p,p-Y*.034*s,.617,ink,40)
                ring(p-Y*.042*s,.609,.026,white,40,Y)
                ring(p-Y*.043*s,.553,.015,cel,40,Y)
                # Round stylised longevity seal in low relief.
                for t in [-1,1]:
                    for z,l in [(.354,.536),(.241,.785),(.124,.9)]:
                        box(0,y-s*.192,h+z*t,l,.046,.054,white,.94,.008)
                    for a in [-1,1]:
                        box(a*.227,y-s*.193,h+t*.29,.05,.042,.152,white,1,.008)
                        box(a*.395,y-s*.193,h+t*.182,.05,.041,.17,white,1,.008)
                    box(t*.313,y-s*.191,h,.234,.039,.054,white,.97,.005)
                box(0,y-s*.191,h,.053,.048,.941,white,1,.005)
        top=2*h-.698
        for z,w,d,b,m in [(top,1.576,.298,.081,creamstone),(top+.077,1.651,.348,.083,cel),(top+.147,1.716,.424,.058,ink)]:
            box(x,y,z,w,d,b,m,.98,.012)
    for s in [-1,1]:
        for a,h in [(.773,2.218),(2.322,1.764)]:
            x=s*a
            box(x,y,h/2+.314,.202,.337,h-.574,creamstone,1,.009)
            box(x,y,h,.254,.39,.143,ink,1,.008)
            lathe((x,y,h+.066),[(.091,0),(.073,.032),(.098,.091),(.082,.151),(.012,.228)],cel,14)
        path=[V((s*(.839+1.469*t),y,2.253-.39*sin(t*pi/2)**.76)) for t in np.linspace(0,1,15)]
        tube(path,.056,creamstone,8)
        flame_scroll(path[-1],s,size=.541)
        flame_scroll(V((s*.534,y,2.35)),s,size=.427)
    obstacle('An_thu')
def mountain(x,y,z,r,h):
    rows=[]
    seed=u(0,tau)
    for j in range(13):
        t=j/12;row=[]
        for i in range(19):
            a=tau*i/19
            d=r*(1-t**1.8+.034)*(.784+.162*sin(5*a+seed+t)+.133*cos(a*3+seed)+u(-.091,.084))
            row.append(V((x+cos(a)*d+t*r*.203,y+sin(a)*d*.76,z+h*t+r*u(-.073,.073))))
        rows.append(row+[row[0]])
    surface(rows,'grit:96947d',[(k*.114,j*.141) for j in range(13) for k in range(20)],
        [.64+.31*(j/12)+u(-.162,.128) for j in range(13) for k in range(20)])
    face(rows[-1][:-1],'grit:757853')
def lotus(x,y,s,f):
    p=V((x,y,.494))
    rod(p-Z*.22,p,.005,'455333',6)
    arr=[]
    for r,z in [(.002,0),(.37,.12),(.87,.166),(1,.215)]:
        arr.append([p+radial(i*.297)*s*r+Z*s*(z+.066*sin(i*1.74)*r) for i in range(21)])
    surface(arr,pick(['475e2e','5e793b','789044','376044']),lights=1.1)
    for i in range(0,20,3):rod(p+Z*.009,arr[-1][i],.0015,'9ead5f',5)
    if not f:return
    q=p+X*.027+Z*.122
    rod(p-Z*.144,q,.006,'547331',7)
    for k in [0,1]:
        for j in range(9):
            a=j*tau/9+k*.27
            v=radial(a);t=Z.cross(v)
            rows=[]
            for l,h,w in [(.007,0,.006),(.034,.017,.023),(.07,.054,.018),(.085,.088,.001)]:
                rows.append([q+v*l*(1-.51*k)+t*w*i+Z*(h*(1+k*.39)+abs(i)*.007) for i in [-1,0,1]])
            surface(rows,'f7a3b5' if k else 'c74d74',lights=1.21)
    rod(q,q+Z*.042,.018,'f9bc42',10)
def basin():
    y=-6.67
    group('Be_can')
    box(0,y,.151,3.872,1.639,.138,'grit',.76,.02)
    for s in [-1,1]:
        for z,b,w,t,c in [(.317,.249,3.736,.122,ochre),(.433,.065,3.789,.154,ink),(.51,.097,3.844,.177,creamstone)]:
            box(0,y+.729*s,z,w,t,b,c,.96,.009)
            box(s*(1.803+(w-3.736)/2),y,z,t,1.39,b,c,.96,.008)
        for j in range(13):
            q=V(((j-6)*.265,y+s*.795,.305))
            rod(q-Y*.009,q+Y*.009,.073,cel,16)
            ring(q,.074,.01,white,16,Y)
    box(0,y,.474,3.462,1.306,.024,'glaze:47817a',.86)
    obstacle('Be_can')
    group('Non_bo')
    for x,a,r,h in [(-.389,-.031,.528,1.02),(-.754,.044,.325,.622),(-.113,.124,.365,.737),(.722,-.073,.311,.436),(.442,.116,.212,.215)]:
        mountain(x,y+a,.208,r,h+.229)
    for i in range(15):
        x=u(-.89,.91)
        mountain(x,y+u(-.25,.26),.313,u(.084,.229),u(.219,.359))
    # Miniature stone bridge and four-post pavilion.
    for j in range(11):
        x=.02+.066*j
        box(x,y-.137,.618+.097*sin(j*pi/10),.071,.158,.037,'grit',.93,.003)
    for s in [-1,1]:
        for a in [-1,1]:rod((.775+s*.08,y-.07+a*.08,.919),(.775+s*.08,y-.07+a*.08,1.121),.012,eb)
    box(.775,y-.07,.886,.28,.28,.097,slate,.91,.012)
    lathe((.775,y-.07,1.111),[(.214,0),(.211,.028),(.083,.069),(.026,.133),(.014,.173)],cel,4)
    group('Sen')
    for s in [-1,1]:
        for i in range(9):
            x=s*(1.193+(i%3)*.197+u(-.027,.037))
            lotus(x,y+(i//3-1)*.301+u(-.051,.049),u(.088,.122),i in (1,6))
    for i in range(7):lotus(-.861+i*.277,y+.509,u(.09,.123),i==4)
def desk():
    x,y=3.01,5.398
    group('An_thu_phong')
    for s in [-1,1]:
        for k in [-1,1]:
            p=V((x+s*.592,y+k*.221,F))
            lathe(p,[(.042,0),(.054,.043),(.032,.097),(.043,.183),(.036,.568),(.047,.706)],eb,12)
        box(x+s*.592,y,.568,.059,.446,.061,eb,.92,.008)
        box(x,y+s*.221,1.02,1.19,.051,.136,teakwood,.92,.008)
        box(x+s*.296,y-.257,1.023,.552,.029,.115,eb,.96,.008)
        escutcheon(x+s*.296,y-.277,1.027,.44)
    box(x,y,1.119,1.428,.628,.068,go,.96,.017)
    box(x,y,1.158,1.477,.675,.024,teakwood,.97,.006)
    for s in [-1,1]:
        for a in [-1,1]:box(x+s*.187,y-.554+a*.122,.609,.042,.042,.432,eb,.91,.006)
        box(x+s*.187,y-.554,.565,.042,.244,.033,eb)
    box(x,y-.554,.84,.469,.34,.049,go,1,.008)
    obstacle('An_thu_phong')
    group('Van_phong')
    for i in range(3):
        q=V((x-.454,y+.043,1.186+i*.033))
        box(*q,.213,.328,.026,'e0c897')
        for s in [-1,1]:box(q.x,q.y,q.z+s*.014,.222,.335,.003,'324555')
        box(q.x-.089,q.y,q.z+.016,.021,.29,.003,'aa8856')
        box(q.x+.048,q.y+.064,q.z+.016,.045,.157,.003,cream)
        for j in range(5):
            box(q.x-.091,q.y+j*.051-.114,q.z,.032,.004,.036,cream)
    p=V((x+.481,y+.143,1.17))
    lathe(p,[(.052,0),(.061,.013),(.057,.141),(.06,.152),(.048,.152),(.046,.043)],'glaze:31526e',20)
    for h in [.028,.128]:ring(p+Z*h,.058,.003,white,20)
    for j in range(6):
        q=p+Z*u(.242,.301)+radial(j*1.05)*.073
        rod(p+Z*.048,q,.007,go,8)
        tube([q,q+Z*.017,q+Z*.047],[.011,.013,.002],cream,8)
    box(x+.336,y-.119,1.189,.134,.171,.038,'grit:4a4443',.83,.009)
    rod((x+.336,y-.13,1.208),(x+.336,y-.13,1.211),.046,'202023',20)
    box(x-.027,y-.014,1.172,.371,.487,.004,'eddfbc')
    for s in [-1,1]:rod((x-.215,y+s*.241,1.19),(x+.162,y+s*.241,1.19),.018,'dabc89',12)
    box(x+.103,y+.139,1.182,.046,.046,.014,'a44228',.95,.002)
