"""Tạo ZIP độc lập từ mã nguồn đang sửa và các mô hình của thư viện."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from argparse import ArgumentParser

HERE = Path(__file__).resolve().parent
LIBRARY = HERE.parents[1]
GROUPS = {
    'vuon-xanh': ('Vuon-xanh-V1.zip', ['thanh-long', 'man-roi', 'bo-sap', 'thanh-long-con', 'man-roi-con', 'bo-sap-con', 'thanh-long-nghieng', 'man-roi-nghieng', 'bo-sap-nghieng']),
    'trai-ngot': ('Trai-ngot-V2.zip', ['chom-chom', 'mang-cut', 'nhan', 'chom-chom-con', 'mang-cut-con', 'nhan-con', 'chom-chom-nghieng', 'mang-cut-nghieng', 'nhan-nghieng']),
    'qua-viet': ('Qua-viet-V2.zip', ['vai-thieu', 'na-dai', 'sau-rieng', 'vai-thieu-con', 'na-dai-con', 'sau-rieng-con', 'vai-thieu-nghieng', 'na-dai-nghieng', 'sau-rieng-nghieng']),
    'vuon-qua': ('Vuon-qua-V2.zip', ['du-du-ta', 'oi-ta', 'khe-ngot', 'du-du-ta-con', 'oi-ta-con', 'khe-ngot-con', 'du-du-ta-nghieng', 'oi-ta-nghieng', 'khe-ngot-nghieng']),
    'cay-an-trai': ('Cay-an-trai-V4.zip', ['xoai-cat', 'mit-dai', 'buoi-da-xanh', 'xoai-cat-con', 'mit-dai-con', 'buoi-da-xanh-con', 'xoai-cat-nghieng', 'mit-dai-nghieng', 'buoi-da-xanh-nghieng']),
    'sao-den': ('Sao-den-V2.zip', ['sao-non', 'sao-truong-thanh', 'sao-co-thu']),
    'cho-chi': ('Cho-chi-V2.zip', ['cho-truong-thanh', 'cho-dai-thu', 'cho-ngan-nam']),
    'co-ta': ('Co-ta-V2.zip', ['co-ta-non', 'co-ta-truong-thanh', 'co-ta-lau-nam']),
    'duong-xi-than-go': ('Duong-xi-V2.zip', ['duong-xi-non', 'duong-xi-truong-thanh', 'duong-xi-rung-gia']),
    'dau-rai': ('Dau-rai-V2.zip', ['dau-non', 'dau-truong-thanh', 'dau-co-thu', 'dau-moc-lech', 'dau-rung-gia']),
    'si-viet': ('Si-Viet-V2.zip', ['si-non', 'si-co-thu', 'si-om-da']),
    'lieu-viet': ('Lieu-Viet-V4.zip', ['lieu-non', 'lieu-ru', 'lieu-ben-nuoc']),
    'phuong-vi': ('Phuong-Vi-V1.1.zip', ['phuong-non', 'phuong-tan-xanh', 'phuong-do']),
    'bang-viet': ('Bang-Viet-V2.1.zip', ['bang-non', 'bang-truong-thanh', 'bang-la-do']),
    'chuoi-viet': ('Chuoi-Viet-V3.2.zip', ['chuoi-non', 'chuoi-truong-thanh', 'chuoi-tro-hoa', 'chuoi-triu-buong', 'chuoi-moc-bui']),
    'thong-viet': ('Thong-Viet-V3.2.zip', ['thong-non', 'thong-truong-thanh', 'thong-don-gio', 'thong-co-thu', 'thong-song-doi']),
    'gao-viet': ('Gao-Viet-V5.zip', ['gao-non', 'gao-truong-thanh', 'gao-thang-ba', 'gao-co-thu', 'gao-linh-thieng']),
    'dua-viet': ('Dua-Viet-V9.zip', ['dua-non', 'dua-truong-thanh', 'dua-sai-qua', 'dua-gia', 'dua-moc-cum']),
    'cay-da': ('Cay-da-V10.zip', ['da-lang', 'da-ben', 'da-rung']),
    'tre-viet': ('Bo-tre-Viet-V5.zip', ['tre-lang', 'tre-gai', 'tre-rung', 'tre-ven-song', 'tre-gia-kho']),
    'cau-viet': ('Cau-Viet-3D-V5.zip', ['cau-non', 'cau-truong-thanh', 'cau-sai-qua', 'cau-gia', 'cau-moc-cum']),
}

def orchard_packages(destination, models):
    """Each species ships with its source, a local viewer and three complete LOD sets."""
    destination.mkdir(parents=True, exist_ok=True)
    for i,stem in enumerate(('Xoai-cat','Mit-dai','Buoi-da-xanh')):
        path = destination / (stem+'-V4.zip')
        root = HERE / 'cay-an-trai'
        with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=3) as z:
            for p in sorted(root.iterdir()):
                if p.is_file() and p.suffix in {'.py','.json','.txt','.cjs','.md','.jpg'} and not any(tag in p.name for tag in ("-V1","-V2")):
                    z.write(p,p.name)
            for model in models[i::3]:
                for suffix in ('.blend','.glb','-lod1.glb','-lod2.glb','.webp'):
                    folder = 'anh' if suffix=='.webp' else 'tep'
                    z.write(LIBRARY/folder/(model+suffix), 'patch/thu-vien-3d/'+folder+'/'+model+suffix)
            viewer = LIBRARY.parent / 'cay-an-trai-360'
            for file in ('viewer.js','studio.js','index.html'):
                data = (viewer/file).read_bytes()
                if file=='index.html':
                    data=data.replace(b'<meta charset="utf-8">',b'<meta charset="utf-8"><meta name="orchard" content="%d">'%i)
                    assert b'name="orchard"' in data
                z.writestr('patch/cay-an-trai-360/'+file,data)
        print(path,path.stat().st_size)

def garden_packages(destination, models):
    """Each species ships with its source, a local viewer and three complete LOD sets."""
    destination.mkdir(parents=True, exist_ok=True)
    for i,stem in enumerate(('Du-du-ta','Oi-ta','Khe-ngot')):
        path = destination / (stem+'-V2.zip')
        root = HERE / 'vuon-qua'
        with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=3) as z:
            for p in sorted(root.iterdir()):
                if p.is_file() and p.suffix in {'.py','.json','.txt','.cjs','.md','.jpg'}:
                    z.write(p,p.name)
            for model in models[i::3]:
                for suffix in ('.blend','.glb','-lod1.glb','-lod2.glb','.webp'):
                    folder = 'anh' if suffix=='.webp' else 'tep'
                    z.write(LIBRARY/folder/(model+suffix), 'patch/thu-vien-3d/'+folder+'/'+model+suffix)
            viewer = LIBRARY.parent / 'vuon-qua-360'
            for file in ('viewer.js','studio.js','index.html'):
                data = (viewer/file).read_bytes()
                if file=='index.html':
                    data=data.replace(b'<meta charset="utf-8">',b'<meta charset="utf-8"><meta name="orchard" content="%d">'%i)
                    assert b'name="orchard"' in data
                z.writestr('patch/vuon-qua-360/'+file,data)
        print(path,path.stat().st_size)

def tropic_packages(destination, models, group="qua-viet"):
    """Each species ships with its source, a local viewer and three complete LOD sets."""
    destination.mkdir(parents=True, exist_ok=True)
    stems, version = (('Chom-chom','Mang-cut','Nhan'), 'V2') if group == 'trai-ngot' else (('Vai-thieu','Na-dai','Sau-rieng'), 'V2')
    if group=='vuon-xanh':stems,version=('Thanh-long','Man-roi','Bo-sap'),'V1'
    for i,stem in enumerate(stems):
        path = destination / (stem+'-'+version+'.zip')
        root = HERE / group
        with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=8) as z:
            for p in sorted(root.iterdir()):
                if p.is_file() and p.suffix in {'.py','.json','.txt','.cjs','.md','.jpg'}:
                    z.write(p,p.name)
            for model in models[i::3]:
                for suffix in ('.blend','.glb','-lod1.glb','-lod2.glb','.webp'):
                    folder = 'anh' if suffix=='.webp' else 'tep'
                    z.write(LIBRARY/folder/(model+suffix), 'patch/thu-vien-3d/'+folder+'/'+model+suffix)
            viewer = LIBRARY.parent / (group+'-360')
            for file in ('viewer.js','studio.js','index.html'):
                data = (viewer/file).read_bytes()
                if file=='index.html':
                    data=data.replace(b'<meta charset="utf-8">',b'<meta charset="utf-8"><meta name="orchard" content="%d">'%i)
                    assert b'name="orchard"' in data
                z.writestr('patch/'+group+'-360/'+file,data)
        print(path,path.stat().st_size)

def package(group, destination):
    if group in ('qua-viet', 'trai-ngot', 'vuon-xanh'):return tropic_packages(destination,GROUPS[group][1],group)
    if group == 'vuon-qua':return garden_packages(destination,GROUPS[group][1])
    if group == 'cay-an-trai':
        return orchard_packages(destination, GROUPS[group][1])
    name, models = GROUPS[group]
    paths = sorted(p for p in (HERE / group).iterdir()
                   if p.is_file() and p.suffix in {'.py', '.md', '.txt', '.glb', '.jpg', '.json', '.cjs'})
    if group in ('dua-viet', 'gao-viet', 'thong-viet', 'chuoi-viet', 'bang-viet'):
        paths = [p for p in paths if '-V1.' not in p.name and '-V1-' not in p.name]
    if group == 'lieu-viet':
        paths = [p for p in paths if p.suffix in {'.py', '.cjs'} or p.name == 'README.txt' or '-V4' in p.name]
    if group == 'si-viet':
        paths = [p for p in paths if '-V1.' not in p.name and '-V1-' not in p.name]
    if group == 'bang-viet':
        paths = [p for p in paths if p.suffix == '.py' or p.name == 'README.txt' or '-V2.1.' in p.name or '-V2.1-' in p.name]
    if group in ('duong-xi-than-go', 'co-ta'):
        paths = [p for p in paths if '-V1' not in p.name]
    if group in ('cho-chi','sao-den'):
        paths = [p for p in paths if '-V1' not in p.name]
    if group == 'dau-rai':
        paths = [p for p in paths if '-V1' not in p.name]
    if group == 'cay-da':
        paths = [p for p in paths if '-V10' in p.name or p.name in {'banyan.py', 'README.txt', 'shoot.cjs', 'verify_da.py', 'separate.py'}]
    if group == 'gao-viet':
        paths = [p for p in paths if p.name in ['bombax.py', 'poses.json', 'lod1.json', 'blossoms.json', 'geometry.py', 'separate.py', 'bank.py', 'shoot.cjs', 'targets.json', 'targets.py', 'README.txt', 'Viec-can-lam-Gao-V5.md']]
    if group in ('tre-viet','cau-viet'):
        paths = [p for p in paths if p.suffix in {'.py', '.cjs'} or p.name == 'README.txt' or '-V5' in p.name]
    if group == 'dua-viet':
        paths = [p for p in paths if p.suffix in {'.py', '.cjs'} or p.name == 'README.txt' or '-V9' in p.name]
    if group == 'thong-viet':
        paths = [p for p in paths if p.suffix in {'.py', '.cjs'} or p.name == 'README.txt' or ('-V3.2' in p.name and p.suffix != '.glb')]
    if group == 'chuoi-viet':
        paths = [p for p in paths if p.suffix in {'.py', '.cjs'} or p.name == 'README.txt' or '-V3.2' in p.name]
    files = {p.name: p for p in paths}
    for model in models:
        for suffix in ['.blend', '.glb', '-lod1.glb', '-lod2.glb']:
            entry = 'tep/' + model + suffix
            files['patch/thu-vien-3d/' + entry] = LIBRARY / entry
        entry = 'anh/' + model + '.webp'
        files['patch/thu-vien-3d/' + entry] = LIBRARY / entry
    viewers = ['index.html', 'studio.js', 'viewer.js']
    if group == 'cay-da':
        viewers += ['v9.html', 'v9-studio.js', 'v9-viewer.js']
    if group in ('duong-xi-than-go', 'co-ta'):
        for tree in ['truong-thanh', 'moc-lech', 'rung-gia']:
            entry = 'tep/dau-' + tree + '-lod2.glb'
            files['patch/thu-vien-3d/' + entry] = LIBRARY / entry
    if group in ('sao-den', 'cho-chi', 'dau-rai', 'duong-xi-than-go', 'co-ta'):
        viewers += ['rung.html', 'rung.js']
    if group == 'tre-viet':
        files['patch/thu-vien-3d/nguon/cay-coi/tre-viet/bamboo.py'] = HERE / group / 'bamboo.py'
        viewers += ['stills/' + model + '-v5-' + shot + '.jpg' for model in models for shot in ('cay', 'la')]
    if group == 'cau-viet':
        files['patch/thu-vien-3d/nguon/cay-coi/cau-viet/areca.py'] = HERE / group / 'areca.py'
        viewers += ['stills/' + model + '-v5-' + shot + '.jpg' for model in models for shot in ('cay', 'la')]
    if group == 'dua-viet':
        files['patch/thu-vien-3d/nguon/cay-coi/dua-viet/coconut.py'] = HERE / group / 'coconut.py'
        viewers += ['stills/' + model + '-' + shot + '.jpg' for model in models for shot in ('full', 'leaf', 'detail')]
    if group == 'thong-viet':
        files['patch/thu-vien-3d/nguon/cay-coi/thong-viet/pine.py'] = HERE / group / 'pine.py'
        viewers += ['stills/' + model + '-' + shot + '.jpg' for model in models for shot in ('full', 'leaf', 'detail')]
    for viewer in viewers:
        entry = group + '-360/' + viewer
        files['patch/' + entry] = LIBRARY.parent / entry
    for path in files.values():
        if not path.is_file():
            raise FileNotFoundError(path)
    destination.mkdir(parents=True, exist_ok=True)
    output = destination / name
    with ZipFile(output, 'x', compression=ZIP_DEFLATED) as archive:
        for entry, path in files.items():
            archive.write(path, entry)
    print(output, len(files))

if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('group', choices=[*GROUPS, 'all'])
    parser.add_argument('output', type=Path, help='Thư mục nhận bộ ZIP mới')
    args = parser.parse_args()
    for group in GROUPS if args.group == 'all' else [args.group]:
        package(group, args.output)
