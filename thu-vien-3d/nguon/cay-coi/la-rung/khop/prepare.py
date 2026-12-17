from pathlib import Path
from urllib.request import urlopen
from graft import names, root

(root / "base").mkdir(exist_ok=True)
(root / "build").mkdir(exist_ok=True)
for label in names:
    for suffix in (".glb", "-lod1.glb"):
        name = label + suffix
        path = root / "base" / name
        if not path.exists():
            with urlopen(
                "https://raw.githubusercontent.com/holinhcz/bach-nong-chi/711b1db341c85d8a7be01e45c9053de1dc977317/thu-vien-3d/tep/"
                + name
            ) as response:
                path.write_bytes(response.read())
