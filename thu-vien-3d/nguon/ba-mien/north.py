"""Hand-cut brick gables, tiled drip edge, mortises, fitted bronze and altar joinery."""
def refine():
    rng.seed(1881)
    group('Bo_hoi')
    for s in [-1,1]:
        # Canted brick courses around the gable vent. Side set in grey lime mortar.
        x=s*8.349
        for j in range(24):
            z=3.025+j*.092
            half=(5.72-z)*1.45
            for i in range(-16,16):
                d=(i+.5*(j%2))*.262
                if abs(d)+.132>half or hypot(z-4.116,d)<.584:continue
                box(x,2.05+d,z,.038,.254,.085,'clay:'+pick(['99523d','a85f46','975241','b87054']),u(.73,.98),.003)
        center=V((x,2.05,4.116))
        rod(center,center+s*X*.035,.53,'grit:52514b',36)
        for r,c in [(.51,'daub'),(.45,'grit'),(.371,'daub')]:
            ring(center+X*s*.058,r,.035,c,44,X)
        for i in range(8):
            v=Y*cos(i*pi/4)+Z*sin(i*pi/4)
            p=center+X*s*.073
            tube([p+v*.061,p+v*.23,p+v*.374],[.025,.061,.012],'daub',7)
        rod(center+X*s*.036,center+X*s*.112,.086,'glaze:457368',18)
        for z,w in [(2.821,9.185),(2.955,8.74)]:
            box(x,2.05,z,.118,w,.078,slate,.84,.007)
    group('Dau_du')
    for x in cols:
        for h,r in [(.437,.22),(.477,.214),(.544,.186)]:
            ring((x,-P,h),r,.012,'grit',8)
        for dx in [-.096,.096]:
            rod((x+dx,-P-.104,2.867),(x+dx,-P-.184,2.867),.021,'wood:794323',10)
        for d in [-1,1]:
            if abs(x+d*.38)>W:continue
            p=V((x,-P-.05,2.415))
            for j in range(3):
                a=.083+j*.046
                path=[p+X*d*(.267+.104*j+a*cos(t))+Z*(.268-.7*a+.7*a*sin(t)) for t in np.linspace(-2.36,2.44,15)]
                tube(path,.017,'wood:b67c45',7)
                rod(path[0],p+X*d*(.061+j*.045)+Z*.066,.022,lim,8)
    # Apron hanging from the underside of the transverse tie.
    group('Cua_vong')
    for z,h in [(3.043,.063),(2.844,.043)]:
        box(0,4.65,z,3.474,.11,h,'wood:84452f',.96,.007)
    for i in range(-7,8):
        x=i*.212
        path=[V((x+.098*cos(t),4.65,2.935+.079*sin(t))) for t in np.linspace(0,tau,9)]
        tube(path,.017,lac,7)
        rod((x,4.61,2.935),(x,4.69,2.935),.036,brass,8)
        rod((x,4.65,2.867),(x,4.65,3.011),.012,lim)
    for s in [-1,1]:
        p=V((s*1.64,4.65,2.837))
        for r in [.384,.482,.568]:
            tube([p-X*s*r*(1-cos(t))-Z*r*(1-sin(t)) for t in np.linspace(0,pi/2,19)],.028,lac,9)
        for j in range(8):
            t=(j+.5)*pi/16
            q=p-X*s*.482*(1-cos(t))-Z*.482*(1-sin(t))
            rod(q-Y*.042,q+Y*.042,.022,brass,10)
    group('Chan_nen')
    for s in [-1,1]:
        for j in range(13):
            x=s*(4.273+.332*j)
            for z in [.083,.175,.266]:
                box(x,-2.693,z,.324,.051,.084,'clay:ac624b',u(.61,.96),.004)
        for i in range(5):
            for j in range(8):
                x=s*(5.378+.326*j+.061*(i%2))
                box(x,-.092,.747+.086*i,.319,.046,.079,'clay:bb8059',u(.6,.94),.004)
    group('Dia_trau')
    p=V((3.576,3.284,1.0175))
    lathe(p,[(.166,0),(.171,.015),(.214,.038),(.215,.052),(.21,.053),(.185,.029),(.001,.027)],'metal:af7441',36)
    for i in range(5):
        q=p+V((.121*cos(i*1.256),.121*sin(i*1.256),.029))
        lathe(q,[(.012,0),(.03,.017),(.025,.049),(.008,.063)],'fruit:83a14e',12)
        rod(q+Z*.056,q+Z*.073,.005,'42512b')
    lathe(p+Z*.027,[(.034,0),(.055,.032),(.037,.078),(.043,.091),(.014,.108),(.008,.127)],'glaze:79a499',20)
    for h in [.108,.119]:ring(p+Z*h,.042,.003,'glaze:234670',20)
    for name,keys,_ in sum(catalog,[]):
        if 'Vach_dat_va_khung' in keys:keys.extend(['Dau_du','Bo_hoi','Chan_nen'])
    catalog[0].extend([sel('Cửa võng gian thờ','Cua_vong',7),sel('Khay cau và bình vôi','Dia_trau',31)])
    catalog[1].extend([sel('Gạch và hoa thị đầu hồi','Bo_hoi',82),sel('Đầu dư và đai cột','Dau_du',12)])
