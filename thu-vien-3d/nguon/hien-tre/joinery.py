"""Detail pass for the porch house, independent of the furniture random stream."""
group('Nen_dap')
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
for a,b in [((-W,0),(E-H-.04,0)),((E+H+.04,0),(W,0)),((-W,D),(W,D)),((-W,0),(-W,D)),((W,0),(W,D))]:
    a,b=V((*a,F-.008)),V((*b,F-.008))
    d=b-a;n=round(d.length/.258)
    for j in range(n):
        beam(a+d*(j+.012)/n+Z*.039,a+d*(j+.988)/n+Z*.039,.244,.079,'earth:e3a475',u(.73,1.03),.006)
group('Vach_dat_va_khung')
# Jamb-side hinge straps and fixed sockets on the same pin axis as the leaves.
for side in [-1,1]:
    x=E+side*H
    for z in [.453,1.258,2.157]:
        box(x+side*.079,-.147,z,.137,.042,.106,wood,.54,.006)
        for k in [-1,1]:
            a=V((x,-.193,z+.048*k))
            rod(a-Z*.016,a+Z*.016,.028,iron,12)
            beam(a,a+X*side*.105+Y*.03,.018,.024,iron,.81,.002)
            rod(a+X*side*.091+.008*Y,a+X*side*.091+.031*Y,.007,bronze,8)
# Rear casements fold flat against the outside wall. Front reed shades hang
# under the eaves, clear of the outward swing of the main leaves.
for s,x in [(-1,-2.536),(1,-1.438)]:
    a=V((x,D+.19,1.246));span=X*s*.54
    for j in range(5):
        p=a+span*(j+.5)/5
        beam(p,p+Z*.931,.104,.031,wood,u(.53,.74),.004,X)
    for z in [.112,.818]:
        p=a+Z*z+Y*.033
        beam(p,p+span,.036,.072,wood,.57,.005)
        rod(p-Z*.061,p+Z*.061,.015,iron,10)
        beam(p,p-Y*.105,.039,.043,iron,.76,.003)
        for t in [.13,.87]:rod(p+span*t,p+span*t+Y*.023,.009,bronze,8)
    beam(a+Y*.033+Z*.149,a+span+Y*.033+Z*.783,.032,.046,wood,.56,.004)
# Projecting sills, drip edges, through pegs and lashings at the rail crossings.
windows=[(V((-2.522,0,1.121)),X,1.379,2.128),(V((1.635,0,1.218)),X,1,2.152),
         (V((-1.438,D,1.243)),-X,1.098,2.179),(V((-W,3.454,1.105)),-Y,1.284,2.045),
         (V((W,1.182,1.137)),Y,1.408,2.147)]
for o,a,width,head in windows:
    outwards=a.cross(Z)
    p=o+outwards*.173-Z*.024
    beam(p-a*.092,p+a*(width+.092),.078,.044,wood,.73,.007)
    for t in [.08,.92]:
        q=p+a*width*t
        beam(q-Z*.112-outwards*.08,q-Z*.014,.034,.044,wood,.55,.005)
    for j in range(1,9):
        for level in [o.z+.21,head-.203]:
            mid=o+a*(width*j/9)+Z*(level-o.z)
            # Two crossed loops passing around both rail and bar.
            for k in [-1,1]:
                corners=[mid+a*.023*s+Z*.029*k*s+outwards*.036*t for s,t in [(-1,-1),(-1,1),(1,1),(1,-1),(-1,-1)]]
                tube(corners,.0028,rope,4,.79,False)
    for t in [.1,.5,.9]:
        p=o+a*width*t+Z*(head-o.z+.052)
        rod(p+outwards*.092,p+outwards*.198,.011,aged,8)
        bind(p+outwards*.169,a,.017,2)
# Knee braces on the end bays and collar dowels at the porch beam.
for x in [-W+.061,-.911,1.571,W-.061]:
    for sign in [-1,1]:
        p=V((x+sign*.072,-P-.123,2.319))
        rod(p,p+.055*Y,.013,'rings',10)
    beam((x,-P,2.31),(x,0,2.716),.109,.116,wood,.65,.007)
    for y in [-P+.02,-.082]:
        z=2.31+.406*(y+P)/P
        bind(V((x-.032,y,z)),X,.079,3)

# Raised bamboo strips close the gap between shutter and frame. The ends
# of the shutter stays are pinned into the wall, away from the iron hinges.
for sign,lo,hi,z in [(-1,2.17,3.454,1.105),(1,1.182,2.59,1.137)]:
    for side,yy in [(-1,lo),(1,hi)]:
        mid=V((sign*(W+.173),yy+side*(hi-lo)*.39,z+.33))
        rod(mid-X*(sign*.089),mid+X*(sign*.024),.016,iron,8)
        rod(mid+X*(sign*.069),mid+X*(sign*.069)+Z*.083,.012,bronze,8)
        rod(mid,mid+X*(sign*.069),.012,bronze,8)
# Jamb seals and rain stops behind closed leaves.
for side in [-1,1]:
    x=E+side*H
    box(x,-.069,1.303,.039,.053,2.139,wood,.61,.004)
    for z in [.358,2.31]:
        rod((x+side*.05,-.135,z),(x+side*.05,-.159,z),.011,aged,9)
# Bamboo laths on the gable are tied at each crossing.
for sign in [-1,1]:
    for i in range(3,7):
        c=V((sign*(W+.089),D*i/9,3.338))
        bind(c-Y*.024,Y,.046,4)
        tube([c+V((sign*.048,s*.043,s*.048)) for s in [-1,1]],.005,rope,5)
