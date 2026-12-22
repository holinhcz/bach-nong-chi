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
        socket(x,side,z)
finish_frame(before,"entry")
# Projecting sills, drip edges, through pegs and lashings at the rail crossings.
if 'bay_windows' in globals():
    windows=bay_windows
else:
    windows=[window_at((-W,0,0),X,porch_left),window_at((-W,D,0),-Y,west_window)]
    windows+=globals().get('kitchen_windows',[window_at((W,0,0),Y,east_window)])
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
def socket_part(index,pin,outward):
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
        # Rebate the two clamp seats, leaving a continuous wooden stop.
        cuts=[.054,levels[0]-.028,levels[0]+.028,levels[1]-.028,levels[1]+.028,height-.054]
        for j,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
            recess=.013 if j%2 else 0
            q=p-outward*(recess/2)
            beam(q+Z*lo,q+Z*hi,.037,.034-recess,wood,.59,.002,inward)
        for z in levels:
            pin=pivot+Z*z
            with socket_part(index,pin,outward) as first:
                if not first:continue
                shutter_socket(pin,outward)
        name='Chop_%d_%s'%(index,'L' if side<0 else 'R')
        group(name,pivot)
        shutters[name]={'windowIndex':index,'angle':side*pi,'lap':side>0}
        def at(x,z,depth):
            return edge+inward*x+Z*z+outward*depth
        # Clear the 18 mm fixed ears throughout the full 180 degree swing.
        start=.0205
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
            shutter_clamp(pin,inward,outward)
            rod(at(end-.067,z,.22),at(end-.067,z,.235),.007,bronze,10)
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
    # Restore the palette after the shutter pass.
    old_hardware=iron,bronze
    iron,bronze='iron',brass
    casements(index,*window)
    iron,bronze=old_hardware
    finish_frame(before,aperture(window[0]))
    if 'bay_windows' not in globals():
        # Include the linked hinge forks when the viewer isolates this pair.
        opening_spans[aperture(window[0])].extend(
            [key,-1,0,0] for key in members[f'Khung_so_{index}'])

before=start_frame()
# Recessed head and threshold stops cover the swing clearances of the main leaves.
group('Vach_dat_va_khung')
for z,height in [(.25,.038),(2.348,.064)]:
    box(E,-.073,z,2*H-.034,.041,height,wood,.55,.003)

finish_frame(before,"entry")

# A friction hinge on the lower rail holds the hook upright when released.
# Build the three pieces once in front-wall coordinates. Each window has
# its own pivot, with the keeper moving on the back of the shutter.
def catch_piece(key,p):
    if key=='Khoen':
        eye=p-Y*.067-Z*.023
        ring(eye,.0185,.004,'iron',24,Z,1.45)
        rod(eye-Y*.018,eye-Y*.105,.005,'iron',12)
        lathe(eye-Y*.038,[(.016,0),(.016,.003),(.011,.006),(.005,.007)],brass,18,Y)
    elif key=='DeMoc':
        # Twin cheeks above the rail, through pin and peened brass ends.
        for s in [-1,1]:
            q=p+X*(s*.012)
            beam(q+Y*.04-Z*.043,q-Z*.043,.009,.025,'iron',1.34,.002,X)
            beam(q-Z*.047,q,.009,.019,'iron',1.34,.002,X)
            rod(q-X*.0045,q+X*.0045,.011,'iron',16)
            lathe(q+X*(s*.004),[(.007,0),(.007,.002),(.004,.004)],brass,12,X*s)
        rod(p-X*.017,p+X*.017,.004,'iron',14)
    else:
        lathe(p,[(.0043,-.007),(.009,-.007),(.01,-.005),(.01,.005),
                 (.009,.007),(.0043,.007),(.0043,-.007)],'iron',18,X,1.5,False)
        path=[(7,0),(31,0),(57,0),(63,-1),(66,-4),(67,-9),(67,-31),(67,-40),(67,-42)]
        tube([p-Y*(d*.001)+Z*(h*.001) for d,h in path],
             [.005,.005,.005,.005,.005,.005,.0046,.0038,.002],'iron',12,1.65)
        # Raised finger tab, accessible from the room between two bars.
        lathe(p-Y*.036,[(.005,0),(.005,.012),(.009,.015),(.009,.018),(.006,.020)],brass,16,Z)

import math
catch_yaw={}
for idx,(origin,axis,width,head) in enumerate(windows,1):
    divisions=7 if width<.65 else 9
    for s,hand in [(-1,'L'),(1,'R')]:
        p=origin+axis*(width*(.5+s/divisions))+axis.cross(Z)*.055+Z*.253
        for key in ('Khoen','DeMoc','Moc'):
            name=f'{key}_{idx}_{hand}'
            catch_yaw[name]=math.atan2(axis.y,axis.x)
            base_name=key+'_1_L'
            if name==base_name:
                group(name,p)
                catch_piece(key,p)
            else:link(name,base_name,p-anchors[base_name])
