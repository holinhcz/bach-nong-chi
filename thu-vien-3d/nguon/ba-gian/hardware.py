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

def staple(cx):
    # Lower saddle touches the underside of the sliding timber.
    tube([(cx,-.175,1.365),(cx,-.247,1.365),(cx,-.253,1.371),
          (cx,-.253,1.433),(cx,-.247,1.439),(cx,-.175,1.439)],.0085,'iron',12,1.22)
    for z,d in [(1.365,-1),(1.439,1)]:
        box(cx,-.187,z+d*.008,.042,.030,.046,'iron',1.25,.005)
        stud((cx,-.201,z+d*.019))
