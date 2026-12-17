from pathlib import Path
root=Path(__file__).resolve().parent
for script in ['house.py','export.py']:
    exec(compile((root/script).read_text(),str(root/script),'exec'))
if os.getenv('BUILD','1')=='1':
    base();house();doors();roof()
    if 'inside' in globals():inside()
    if 'yard' in globals():yard()
    export()
if os.getenv('SAVE','1')=='1' or os.getenv('RENDER','1')=='1':
    load_house()
if os.getenv('RENDER','1')=='1':
    photo()

