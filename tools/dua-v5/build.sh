#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
ROOT=$PWD
A="$ROOT/thu-vien-3d/nguon/cay-coi/dua-viet"
T="$ROOT/tools/dua-v5"
mkdir -p .build/dua
mkdir -p .build/dua/baseline
for m in dua-non dua-truong-thanh dua-sai-qua dua-gia dua-moc-cum; do
 for suffix in "" -lod1 -lod2; do cp "thu-vien-3d/tep/$m$suffix.glb" .build/dua/baseline/; done
done
(
 cd .build/dua
 for v in 0 1 2 3 4; do for l in 0 1 2; do echo "$v $l"; done; done | xargs -n2 -P3 /usr/bin/python3 "$A/coconut.py"
 /usr/bin/python3 "$T/preserve.py"
 blender -b -t 3 --python-exit-code 1 -P "$A/verify_fruit.py"
 blender -b -t 3 --python-exit-code 1 -P "$A/separate.py"
 /usr/bin/python3 "$A/bank.py"
 blender -b -t 3 --python-exit-code 1 -P "$T/render.py"
 cp "$ROOT"/dua-viet-360/stills/dua-*-leaf.jpg stills/
)
cp .build/dua/patch/thu-vien-3d/tep/dua-* thu-vien-3d/tep/
cp .build/dua/Ben-dua-V5.glb "$A/"
/usr/bin/python3 "$T/catalog.py"
/usr/bin/python3 "$T/package.py"
