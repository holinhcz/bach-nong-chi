"""Run with HOUSE and PARTS set to export separate catalogue files."""
from pathlib import Path
import os,gc,unicodedata,re
assert os.getenv('PARTS'), 'Set PARTS to the output directory'
src=Path(__file__).resolve().with_name('build.py')
exec(compile(src.read_text(),str(src),'exec'))
prepare()
all_groups=groups;origins=anchors
import csv
parent=Path(os.getenv('PARTS',studio/'parts'))
parent.mkdir(exist_ok=True,parents=True)
def portable(label):
    s=unicodedata.normalize('NFD',label.lower().replace('đ','d'))
    return re.sub(r'[^a-z0-9 ]','',s).replace(' ','-')
count=0
with (parent/'Danh-muc.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    report=csv.writer(fp)
    report.writerow(['Tên','Tệp','Ngang (cm)','Sâu (cm)','Cao (cm)','Vị trí gốc X (m)','Vị trí gốc Y (m)','Vị trí gốc Z (m)'])
    for k,cat in enumerate(catalog):
        out=parent/('Ngoai-that' if k else 'Noi-that');out.mkdir(exist_ok=True)
        for label,keys,_ in cat:
            count+=1
            if os.getenv("ONLY") and count not in set(map(int,os.environ["ONLY"].split(","))):skip=True
            else:skip=False
            slug=f'{count:02d}-'+portable(label)
            verts=np.array([v for key in keys for mesh in all_groups[key].values() for v in mesh[0]])
            lo=verts.min(0);hi=verts.max(0)
            center=V((lo[0]*.5+hi[0]*.5,lo[1]*.5+hi[1]*.5,lo[2]))
            report.writerow([label,out.name+'/'+slug+'.glb',*np.round((hi-lo)*100,2),round(center.x,5),round(center.z,5),round(-center.y,5)])
            if skip:continue
            groups={};anchors={}
            for name in keys:
                groups[name]={}
                anchors[name]=origins[name]-center if name.startswith('Cua_') or name=='Then_truot' else zero
                for key,(points,faces,normals,colors,tex) in all_groups[name].items():
                    groups[name][key]=([v-center for v in points],faces,normals,colors,tex)
            export()
            gc.collect()
