"""Measured eave clearances in metres. Positions are in the Blender plan."""
def fit_piece(key,mat,hue):
    start=8 if hue else 7.6
    end=18 if hue else 16.6
    if key=='Vi_keo':
        # Centre the ridge on the shortened upper roof. Keep the middle posts fixed.
        return (.85,.261,1,0) if hue else (.93,-.213,.97,.1005)
    if key=='Thoat_nuoc' and not hue:
        # Set the grille flush with the floor below the sweep of the bath door.
        return 1,0,1,-.024
    if key in ('Mai_thao_roi','Bo_noc'):
        front=-3.77 if hue else -3.1
        ratio=1+.18/(start-.27-front)
        return ratio,front*(1-ratio),1,0
    if key=='Mai_bep':
        back=(24.2 if hue else 23.4)+.53
        ratio=1+.18/(back-end-.27)
        return ratio,back*(1-ratio),1,0
    if key in ('Mai_Day_ngu_dong','Mai_Day_ngu_tay','Mai_tam'):
        ratio=1-.36/(end-start-.54)
        return ratio,(1-ratio)*(start+end)*.5,1,0
    if key=='Mang_xoi':
        # The folded sheet sits above the support rail. Tuck each lip under the bottom course.
        return (.8,0,.46,3.46-.46*3.126) if mat=='metal' else (1,0,.89,.11*3.06)
    return None

def fit_eaves():
    for key,obj in groups.items():
        for mat,mesh in obj.items():
            tr=fit_piece(key,mat,royal)
            if not tr:continue
            sy,dy,sz,dz=tr
            if key=='Mang_xoi':
                mesh[0]=[V((x,c+(y-c)*sy+sign*.18,z*sz+dz)) for x,y,z in mesh[0]
                         for c,sign in ([(R,1)] if y<R+4 else [(R+(10 if royal else 9),-1)])]
                if mat=='metal':
                    mesh[3]=[(.31,.47,.415)]*len(mesh[0])
            else:
                mesh[0]=[V((x,y*sy+dy,z*sz+dz)) for x,y,z in mesh[0]]
            mesh[2]=[V((x,y/sy,z/sz)).normalized() for x,y,z in mesh[2]]
