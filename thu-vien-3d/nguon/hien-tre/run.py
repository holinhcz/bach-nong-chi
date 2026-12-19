from pathlib import Path
root=Path(__file__).resolve().parent
for script in ['house.py','export.py']:
    exec(compile((root/script).read_text(),str(root/script),'exec'))
mats.add('culm');mapped.add('culm')
shell=os.getenv('SHELL_ONLY')=='1'
if shell:
    out=root.parents[2]/'nha-dat-360'
    out.mkdir(exist_ok=True)
    slug+='-chi-nha'
if os.getenv('BUILD','1')=='1':
    base();house();doors();roof()
    state=rng.getstate()
    exec(compile((root/'joinery.py').read_text(),str(root/'joinery.py'),'exec'))
    rng.setstate(state)
    structure=list(groups)
    boundary=len(bounds)
    # yard() also contributes the masonry facing and loose foundation stones.
    # Keep those pieces and recalculate occlusion without the removable props.
    inside();yard()
    if shell:
        for key in list(groups):
            if key not in structure:del groups[key]
        del bounds[boundary:]
    export()
if os.getenv('SAVE','1')=='1' or os.getenv('RENDER','1')=='1':
    load_house()
if os.getenv('RENDER','1')=='1':
    photo()

