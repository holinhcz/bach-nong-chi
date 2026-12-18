"""Make the garden's verified source assets same-origin on Pages."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import re
import time
from urllib.request import Request, urlopen

BASE = Path("nha-vuon-hien-tre/v2")
root = BASE / "blender-assets"
root.mkdir(parents=True, exist_ok=True)
assets = json.loads((BASE / "blender-assets.json").read_text())
assert len(assets) == 28

def stage(item):
    name, f = item
    if not (re.fullmatch(r"[a-z0-9-]+\.(bin|glb)", name)
            and re.fullmatch(r"[0-9a-f]{40}", f["commit"])
            and re.fullmatch(r"[0-9a-f]{64}", f["sha256"])
            and re.fullmatch(r"thu-vien-3d/tep/(nha-vuon-hien-tre-v1/)?[a-z0-9-]+\.(bin|glb)", f["source"])):
        raise ValueError("Invalid garden asset manifest")
    url = f'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/{f["commit"]}/{f["source"]}'
    temporary = root / (name + ".part")
    for attempt in range(3):
        try:
            digest = sha256()
            with urlopen(Request(url, headers={"User-Agent":"Bach-Nong-Chi-Pages"}), timeout=35) as stream, temporary.open("wb") as out:
                while part := stream.read(1 << 20):
                    digest.update(part)
                    out.write(part)
            if digest.hexdigest() != f["sha256"]:
                raise ValueError(f"Garden asset digest mismatch: {name}")
            temporary.replace(root / name)
            return name
        except OSError:
            temporary.unlink(missing_ok=True)
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
    raise AssertionError("unreachable")

with ThreadPoolExecutor(max_workers=5) as workers:
    uploaded = list(workers.map(stage, sorted(assets.items())))
print(f"Staged {len(uploaded)} immutable garden assets under {root}")
