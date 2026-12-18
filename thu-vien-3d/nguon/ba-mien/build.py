"""One workshop for three floor plans. Z up, front is -Y. Run with HOUSE and STUDIO."""
import os
from pathlib import Path
workshop=Path(__file__).resolve().parent
region=os.environ['HOUSE']
north=region=='ngoi-bac'
royal=region=='ruong-hue'
entrypoint,filename=__name__,__file__
base_file=workshop.parent/region/'build.py'
__name__,__file__='components',str(base_file)
exec(compile(base_file.read_text(),str(base_file),'exec'))
__name__,__file__=entrypoint,filename
base_model=prepare
for unit in (['north.py'] if north else ['structure.py','rooms.py','fitting.py'])+['interior.py']:
    f=workshop/unit
    exec(compile(f.read_text(),str(f),'exec'))
def prepare():
    base_model()
    if north:refine()
    else:
        estate()
        fit_eaves()
    fit_interior()
    for name,obj in groups.items():
        for material,(pts,faces,normals,colors,uv) in obj.items():
            assert len(pts)==len(colors)==len(normals),(name,material)
            if material in mapped:assert len(pts)==len(uv),(name,material)
    keys=sum(catalog,[])
    assert len({e[0] for e in keys})==len(keys)
    for label,names,_ in keys:
        for q in names:assert q in groups,(label,q)
    for name,_,_,parent in motion:assert name in groups and (not parent or parent in groups),name
    print('READY',region,list(map(len,catalog)),len(motion),flush=True)
    if os.getenv('REPORT'):
        dims={}
        for n,b in groups.items():
            p=np.array([v for m in b.values() for v in m[0]])
            dims[n]=[float(x) for x in np.round(np.r_[p.min(0),p.max(0)],4)]
        Path(os.environ['REPORT']).write_text(json.dumps(dims,indent=1))
def publish():
    prepare()
    if os.getenv('DRY'):return
    export()
    layout=json.loads((studio/'plan.json').read_text())
    layout.update(catalog=catalog,center=[0,3.05,1.91] if north else [0,6.72 if royal else 7.65,2.12],span=25 if north else 36 if royal else 32,floorLift=.185,extraRoofs=['Mai_bep','Mai_tam'] if north else roofs,motion=motion)
    if not north:layout.update(estate=route)
    (studio/'layout.json').write_text(json.dumps(layout,ensure_ascii=False,separators=(',',':')))
    if os.getenv('SAVE','1')=='1':load_house()
if __name__=='__main__' and not os.getenv('PARTS'):publish()
