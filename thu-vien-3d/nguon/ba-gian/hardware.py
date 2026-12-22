"""Ba gian entry hardware. All dimensions in metres, +Z up, -Y outdoors."""
brass='metal:bc864a'

def stud(p,r=.006):
    lathe(p,[(r,0),(r,.002),(.78*r,.004),(.35*r,.005)],brass,12,-Y)

def barrel(p,half,r):
    lathe(p,[(r-.002,-half),(r,-half+.002),(r,half-.002),(r-.002,half)],'iron',24)

def socket(x,s,z):
    # Fixed blade sits directly on the timber jamb; both ears reach the pin.
    cx=x+s*.062
    box(cx,-.134,z,.096,.012,.191,'iron',1.14,.003)
    for dz in [-.069,0,.069]:
        for dx in [-.031,.031]:
            stud((cx+dx,-.139,z+dz))
    for k in (-1,1):
        a=V((x,-DOOR_PIN,z+.061*k))
        barrel(a,.014,.019)
        beam(a,a+X*s*.072+Y*.094,.016,.021,'iron',1.18,.002)
        rod(a+Z*(k*.013),a+Z*(k*.016),.019,brass,20)
    rod((x,-DOOR_PIN,z-.081),(x,-DOOR_PIN,z+.08),.007,'iron',16)
    lathe((x,-DOOR_PIN,z+.076),[(.015,0),(.015,.004),(.011,.007),(.004,.009)],'iron',18)

def moving_strap(x,s,z):
    p=V((x,-DOOR_PIN,z))
    box(x-s*.147,-.227,z,.270,.010,.045,'iron',1.25,.003)
    # 14 mm pin in a 16 mm bore. The washers share the same bore.
    lathe(p,[(.008,-.042),(.016,-.042),(.018,-.04),(.018,.04),
             (.016,.042),(.008,.042),(.008,-.042)],'iron',24,cap=False)
    for k in (-1,1):
        q=p+Z*(k*.044)
        lathe(q,[(.008,-.0017),(.0185,-.0017),(.0185,.0017),
                 (.008,.0017),(.008,-.0017)],brass,24,cap=False)
        u(0,1)  # Keep following planks on the same grain offsets.
    for offset in (.057,.148,.253):
        q=p-X*(s*offset)-Y*.002
        rod(q,q-Y*.003,.011,'iron',16,1.45)
        stud(q-Y*.002,.0075)
    stud((x-s*(H-.065),-.222,z))

def pull_ring(center,axis,r,t):
    # Both UV directions follow arc length. Wear is stronger on the lower grip.
    u0,v0,_=basis(axis)
    rows=[];uv=[];light=[]
    for i in range(49):
        angle=i*tau/48
        radial=u0*cos(angle)+v0*sin(angle)
        row=[]
        for j in range(13):
            a=j*tau/12
            row.append(center+radial*(r+t*cos(a))+axis*(t*sin(a)))
            uv.append((i/16,j/12*.42))
            light.append(.74+.42*max(0,-radial.z)+.08*sin(angle*5+a))
        rows.append(row)
    # First tangent runs around the cross section, second around the ring.
    surface(rows,'metal:ad7b47',uv,light,rev=True)

def door_pull(x):
    p=V((x,-.184,1.131))
    box(*p,.081,.021,.145,'iron',1.35,.007)
    for dx in (-.027,.027):
        for dz in (-.056,.056):stud(p+dx*X+dz*Z-.010*Y)
    a=p+.024*Z
    lathe(a-.009*Y,[(.027,0),(.026,.004),(.02,.006),(.016,.009),(.012,.014)],brass,28,-Y)
    # The top of the loose ring passes through the eye, clear of the stem.
    rod(a-.018*Y,a-.032*Y,.009,'iron',16)
    eye=a-.046*Y
    pull_ring(eye,X,.015,.0048)
    pull_ring(eye-Z*.059,Y,.054,.007)

# The inside of a closed door faces +Y. Standoff clears the centre rebate
# and keeps both guides on the left leaf engaged over the 265 mm travel.
BOLT_Y=-.067
def staple(cx):
    tube([(cx,-.109,1.3648),(cx,-.042,1.3648),(cx,-.035,1.3718),
          (cx,-.035,1.432),(cx,-.042,1.439),(cx,-.109,1.439)],.0085,'iron',12,1.22)
    for z,d in [(1.365,-1),(1.439,1)]:
        box(cx,-.104,z+d*.008,.042,.022,.046,'iron',1.25,.005)
        lathe((cx,-.094,z+d*.019),[(.006,0),(.006,.002),(.0047,.004),(.002,.005)],brass,12,Y)

def inside_bolt():
    y=BOLT_Y
    group('Then_truot',(E,y,1.4))
    box(E-.15,y,1.4,.61,.033,.053,wood,.62,.005)
    for dx in [-.411,-.383]:
        box(E+dx,y,1.4,.025,.044,.065,'metal:674327',1,.005)
    rod((E-.383,y+.006,1.399),(E-.383,y+.060,1.399),.014,'metal:b27f44',12)
    lathe((E-.383,y+.052,1.399),[(.017,0),(.023,.01),(.009,.026)],'metal:a87438',14,Y)

# Window hardware. A forked strap clamps the shutter from both sides.
# The front leaf lands on the cross rail, the return on the plank itself.
def shutter_socket(pin,n):
    a=Z.cross(n)
    base=pin-n*.060
    beam(base-Z*.091,base+Z*.091,.090,.009,'iron',1.26,.003,a)
    for s in (-1,1):
        q=pin+Z*(s*.059)
        beam(q-n*.008,q-n*.061,.016,.022,'iron',1.26,.002,a)
        barrel(q,.014,.018)
        rod(q+Z*(s*.013),q+Z*(s*.016),.016,brass,16)
        for sign in (-1,1):
            p=base+a*(sign*.031)+Z*(s*.066)+n*.004
            rod(p,p+n*.004,.006,brass,12)
    rod(pin-Z*.081,pin+Z*.081,.006,'iron',16)
    lathe(pin+Z*.074,[(.014,0),(.014,.004),(.009,.007),(.004,.009)],brass,16)

def shutter_clamp(pin,inward,n):
    # 14 mm axial bore, 12 mm pin. The sleeve clears both fixed ears.
    lathe(pin,[(.007,-.040),(.015,-.040),(.017,-.038),(.017,.038),
               (.015,.040),(.007,.040),(.007,-.040)],'iron',16,cap=False)
    for sign in (-1,1):
        lathe(pin+Z*(sign*.0425),[(.007,-.0017),(.018,-.0017),(.018,.0017),
               (.007,.0017),(.007,-.0017)],brass,16,cap=False)
        out=n*sign
        p=pin+out*.035
        beam(pin+out*.012+inward*.009,p+inward*.017,.008,.041,'iron',1.32,.0015)
        beam(p+inward*.015,p+inward*.202,.008,.049,'iron',1.28,.002,out)
        # Turned heads sit in dark iron washers on each face.
        for dx in (.074,.164):
            q=p+inward*dx+out*.003
            rod(q,q+out*.002,.010,'iron',12,1.6)
            lathe(q+out*.0015,[(.0068,0),(.0068,.002),(.0045,.004),(.002,.0047)],brass,12,out)
