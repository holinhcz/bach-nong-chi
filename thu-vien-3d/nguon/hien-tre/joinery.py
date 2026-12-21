"""Detail pass for the porch house, independent of the furniture random stream."""
group('Nen_dap')
if 'footings' not in globals() or globals().get('include_steps'):
    # Close the exposed back edge of the plinth. Mortar is recessed below the nosing.
    for i in range(24):
        x=(i-11.5)*.267
        box(x,D+.187,.093,.261,.116,.176,'grit',u(.58,.81),.012)
    # Support the lip of the upper riser all the way back to the compacted bed.
    box(E,-P-.431,.144,2.279,.161,.073,'grit',.47,.006)
    for i in range(21):
        x=E+(i-10)*.108
        box(x,-P-.49,.151,.103,.093,.086,'earth:da8854',u(1.05,1.38),.008)
# Thin broken courses of brick footing, set below the timber sole plates.
for a,b in globals().get('footings',[((-W,0),(E-H-.04,0)),((E+H+.04,0),(W,0)),((-W,D),(W,D)),((-W,0),(-W,D)),((W,0),(W,D))]):
    a,b=V((*a,F-.008)),V((*b,F-.008))
    d=b-a;n=round(d.length/.258)
    for j in range(n):
        beam(a+d*(j+.012)/n+Z*.039,a+d*(j+.988)/n+Z*.039,.244,.079,'earth:e3a475',u(.73,1.03),.006)
group('Vach_dat_va_khung')
before=start_frame()
# Jamb-side hinge straps and fixed sockets on the same pin axis as the leaves.
for side in [-1,1]:
    x=E+side*H
    for z in [.453,1.258,2.157]:
        if 'bay_windows' in globals():
            socket(x,side,z)
            continue
        box(x+side*.079,-.147,z,.137,.042,.106,wood,.54,.006)
        for k in [-1,1]:
            a=V((x,-DOOR_PIN,z+.079*k))
            rod(a-Z*.016,a+Z*.016,.028,iron,12)
            rod(a,a-Z*(k*.04),.009,iron,9)
            beam(a,a+X*side*.105+Y*.078,.018,.024,iron,.81,.002)
            rod(a+X*side*.091+.055*Y,a+X*side*.091+.083*Y,.007,bronze,8)
finish_frame(before,"entry")
# Projecting sills, drip edges, through pegs and lashings at the rail crossings.
porch_windows=[(V((-2.57,0,1.171)),X,.78,2.061),
         (V((-W,3.454,1.105)),-Y,1.284,2.045),
         (V((W,1.182,1.137)),Y,1.408,2.147)]
windows=porch_windows if 'kitchen_windows' not in globals() else porch_windows[:2]+kitchen_windows
if 'bay_windows' in globals():windows=bay_windows
for o,a,width,head in windows:
    before=start_frame()
    outwards=a.cross(Z)
    p=o+outwards*.173-Z*.024
    beam(p-a*.092,p+a*(width+.092),.078,.044,wood,.73,.007)
    for t in [.08,.92]:
        q=p+a*width*t
        beam(q-Z*.112-outwards*.08,q-Z*.014,.034,.044,wood,.55,.005)
    divisions=7 if width<.65 else 9
    for j in range(1,divisions):
        for level in [o.z+.21,head-.203]:
            mid=o+a*(width*j/divisions)+Z*(level-o.z)
            # Two crossed loops passing around both rail and bar.
            for k in [-1,1]:
                corners=[mid+a*.023*s+Z*.029*k*s+outwards*.036*t for s,t in [(-1,-1),(-1,1),(1,1),(1,-1),(-1,-1)]]
                tube(corners,.0028,rope,4,.79,False)
    finish_frame(before,aperture(o))
# Knee braces on the end bays and collar dowels at the porch beam.
for x in globals().get('cols',[-W+.061,-.911,1.571,W-.061]):
    for sign in [-1,1]:
        p=V((x+sign*.072,-P-.123,2.319))
        rod(p,p+.055*Y,.013,'rings',10)
    beam((x,-P,2.31),(x,0,2.716),.109,.116,wood,.65,.007)
    for y in [-P+.02,-.082]:
        z=2.31+.406*(y+P)/P
        bind(V((x-.032,y,z)),X,.079,3)

before=start_frame()
# Jamb seals and rain stops behind closed leaves.
for side in [-1,1]:
    x=E+side*H
    box(x,-.069,1.303,.039,.053,2.139,wood,.61,.004)
    for z in [.358,2.31]:
        rod((x+side*.05,-.135,z),(x+side*.05,-.159,z),.011,aged,9)
finish_frame(before,"entry")
# Bamboo laths on the gable are tied at each crossing.
for sign in [-1,1]:
    for i in range(3,7):
        c=V((sign*(W+.089),D*i/9,3.338))
        bind(c-Y*.024,Y,.046,4)
        tube([c+V((sign*.048,s*.043,s*.048)) for s in [-1,1]],.005,rope,5)

# A runs left to right when viewed from outside. A cross Z points outwards.
# The aperture is inset 64 mm at each jamb and 54 mm at the head and sill.
# Export closed, with hinges at the local origin and signed travel in radians.
shutters={}
from contextlib import nullcontext
def socket_part(index,pin,outward):
    if 'bay_windows' not in globals():return nullcontext(True)
    direction={(-1,0):'T',(1,0):'P',(0,-1):'Tr',(0,1):'S'}[tuple(outward[:2])]
    return part(f'Khung_so_{index}','Ban_le_'+direction,pin)

def casements(index,o,a,width,head):
    outward=a.cross(Z)
    height=head-o.z
    group('Vach_dat_va_khung')
    for z in (.038,height-.038):
        p=o+outward*.151+Z*z
        beam(p,p+a*width,.018,.032,wood,.53,.002,outward)
    for side in [-1,1]:
        group('Vach_dat_va_khung')
        inward=-side*a
        edge=o+(a*width if side>0 else zero)
        pivot=edge+outward*.192
        p=edge+inward*.042+outward*.143
        levels=[.157,height-.157]
        if 'bay_windows' in globals():
            # Rebate the two clamp seats, leaving a continuous wooden stop.
            cuts=[.054,levels[0]-.028,levels[0]+.028,levels[1]-.028,levels[1]+.028,height-.054]
            for j,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
                recess=.013 if j%2 else 0
                q=p-outward*(recess/2)
                beam(q+Z*lo,q+Z*hi,.037,.034-recess,wood,.59,.002,inward)
        else:
            beam(p+Z*.054,p+Z*(height-.054),.037,.034,wood,.59,.002,inward)
        for z in levels:
            pin=pivot+Z*z
            with socket_part(index,pin,outward) as first:
                if not first:continue
                if 'bay_windows' in globals():
                    shutter_socket(pin,outward)
                    continue
                rod(pin-Z*.072,pin+Z*.072,.009,iron,12)
                for dz in [-.054,.054]:
                    q=pin+Z*dz
                    rod(q-Z*.016,q+Z*.016,.016,iron,12)
                    beam(q,q-outward*.081,.024,.026,iron,.95,.002)
                    rod(q+Z*.016,q+Z*.021,.011,bronze,10)
        name='Chop_%d_%s'%(index,'L' if side<0 else 'R')
        group(name,pivot)
        shutters[name]={'windowIndex':index,'angle':side*pi,'lap':side>0}
        def at(x,z,depth):
            return edge+inward*x+Z*z+outward*depth
        # Clear the 18 mm fixed ears throughout the full 180 degree swing.
        start=.0205 if 'bay_windows' in globals() else .012
        end=width/2-.002
        lo=.022;hi=height-.022
        # Continuous backing closes the recessed plank joints and meets the stop.
        beam(at((start+end)/2,lo,.166),at((start+end)/2,hi,.166),end-start,.012,wood,.52,0,inward)
        count=round((end-start)/.114)
        pitch=(end-start)/count
        for j in range(count):
            x=start+pitch*(j+.5)
            beam(at(x,lo,.182),at(x,hi,.182),pitch-.0018,.02,wood,u(.57,.81),.002,inward)
        # Diagonal compression brace rises from the bottom hinge to the free edge.
        beam(at(.052,levels[0]+.041,.206),at(end-.061,levels[1]-.041,.206),.052,.028,wood,.57,.004,outward.cross(inward*(end-.113)+Z*(levels[1]-levels[0]-.082)).normalized())
        for z in levels:
            beam(at(start,z,.208),at(end-.033,z,.208),.032,.082,wood,.69,.004,outward)
            pin=pivot+Z*z
            if 'bay_windows' in globals():
                shutter_clamp(pin,inward,outward)
                rod(at(end-.067,z,.22),at(end-.067,z,.235),.007,bronze,10)
                continue
            rod(pin-Z*.036,pin+Z*.036,.017,iron,12)
            beam(pin+outward*.014,at(.036,z,.229),.012,.034,iron,.86,.002)
            beam(at(.035,z,.228),at(.162,z,.228),.009,.04,iron,.93,.002,outward)
            for x in [.056,.138,end-.067]:
                rod(at(x,z,.22),at(x,z,.235),.007,bronze,10)
        if side>0:
            # The outer astragal opens first and closes last. It bridges both
            # leaves from top to bottom, extending 22 mm beyond the centreline.
            beam(at(end,lo,.201),at(end,hi,.201),.048,.018,wood,.76,.002,inward)
            for z in [.088,height*.5,height-.088]:
                rod(at(end-.014,z,.207),at(end-.014,z,.214),.0045,bronze,9)
        # Pull rings accessible through the gaps between the interior bars.
        radius=min(.029,width*.04)
        hook=at(width*(3/7 if width<.65 else 4/9),height*.47,.152)
        rod(hook-outward*.02,hook+outward*.012,.009,iron,9)
        ring(hook-outward*.017-Z*radius,radius,.004,bronze,18,outward)
for index,window in enumerate(windows,1):
    before=start_frame()
    if 'bay_windows' in globals():
        # Restore the palette after the shutter pass.
        old_hardware=iron,bronze
        iron,bronze='iron',brass
        casements(index,*window)
        iron,bronze=old_hardware
    else:casements(index,*window)
    finish_frame(before,aperture(window[0]))

before=start_frame()
# Recessed head and threshold stops cover the swing clearances of the main leaves.
group('Vach_dat_va_khung')
for z,height in [(.25,.038),(2.348,.064)]:
    box(E,-.073,z,2*H-.034,.041,height,wood,.55,.003)

finish_frame(before,"entry")
