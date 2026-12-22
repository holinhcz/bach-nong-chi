from pathlib import Path
root=Path(__file__).resolve().parent
for script in ['house.py','export.py']:
    exec(compile((root/script).read_text(),str(root/script),'exec'))
# All three houses use the same forged fittings and linked prototypes.
for script in ('linked.py','hardware.py'):
    src=root.parent/'ba-gian'/script
    exec(compile(src.read_text(),str(src),'exec'))
mats.add('culm');mapped.add('culm')
shell=os.getenv('SHELL_ONLY')=='1'
shell_path=root.parents[2]/'nha-dat-360'/(slug+'-chi-nha.glb')
props_path=out/(slug+'-do-dac.glb')
if os.getenv('BUILD','1')=='1':
    base();house();doors();roof()
    state=rng.getstate()
    exec(compile((root/'joinery.py').read_text(),str(root/'joinery.py'),'exec'))
    rng.setstate(state)
    structure=list(groups)
    boundary=len(bounds)
    rng.seed(4662)
    footing()
    rng.setstate(state)
    # Build one frame. The accessory pass samples it for shadows but never exports it.
    frame={k:groups[k] for k in structure}
    export(shell_path,frame,frame,'shell-plan.json')
    if not shell:
        inside();yard()
        props={k:v for k,v in groups.items() if k not in frame}
        export(props_path,props,groups,'plan.json')
if os.getenv('SAVE','1')=='1' or os.getenv('RENDER','1')=='1':
    load_house()
if os.getenv('RENDER','1')=='1':
    photo()

