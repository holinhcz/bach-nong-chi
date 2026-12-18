"""Fetch the CC0 scan maps and verify digests supplied by Poly Haven."""
from pathlib import Path
import json,hashlib,urllib.request
source=Path(__file__).with_name('scans.json')
for key,(url,md5) in json.loads(source.read_text()).items():
 path=Path(key)
 if not path.exists():
  req=urllib.request.Request(url,headers={'User-Agent':'BachNongChi-3D/1.0'})
  raw=urllib.request.urlopen(req,timeout=90).read()
  if hashlib.md5(raw).hexdigest()!=md5:raise ValueError(key)
  path.write_bytes(raw)
 if hashlib.md5(path.read_bytes()).hexdigest()!=md5:raise ValueError(key)
