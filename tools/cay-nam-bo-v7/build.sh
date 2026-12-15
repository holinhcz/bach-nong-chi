#!/usr/bin/env bash
set -euo pipefail
root="$PWD"
T="$root/tools/cay-nam-bo-v7"
export OPENBLAS_NUM_THREADS=1
for sp in cau tre da; do mkdir -p ".build/$sp/patch/thu-vien-3d/tep" ".build/$sp/original"; done
# Copy only existing baselines, before overwriting any public download.
for stem in cau-non cau-truong-thanh cau-sai-qua cau-gia cau-moc-cum; do cp "thu-vien-3d/tep/$stem.glb" .build/cau/original/; done
for stem in tre-lang tre-gai tre-rung tre-ven-song tre-gia-kho; do cp thu-vien-3d/tep/"$stem"*.glb .build/tre/original/; done
mkdir -p tre-viet-360/v3 cay-da-360/v6 .build/old-da/patch/thu-vien-3d/tep
cp .build/tre/original/*.glb tre-viet-360/v3/
generate() {
  local wd="$1" script="$2" last="$3"
  ( cd "$wd"; for v in $(seq 0 "$last"); do for l in 0 1 2; do echo "$v $l"; done; done | xargs -n2 -P3 /usr/bin/python3 "$T/$script" )
}
generate .build/old-da banyan-v6.py 2
cp .build/old-da/patch/thu-vien-3d/tep/*.glb .build/da/original/
cp .build/da/original/*.glb cay-da-360/v6/
generate .build/cau areca.py 4
generate .build/tre bamboo.py 4
generate .build/da banyan.py 2
/usr/bin/python3 "$T/verify.py"
for sp in cau tre da; do
  ( cd ".build/$sp"; blender -b -t 3 --python-exit-code 1 -P "$T/$sp-blender.py" )
  cp ".build/$sp/patch/thu-vien-3d/tep/"* thu-vien-3d/tep/
  blender -b -t 3 --python-exit-code 1 -P "$T/$sp-render.py"
done
blender -b -t 3 --python-exit-code 1 -P "$T/da-leaf.py"
/usr/bin/python3 "$T/catalog.py"
