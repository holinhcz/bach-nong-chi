#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
ROOT=$PWD
A="$ROOT/thu-vien-3d/nguon/cay-coi/dua-viet"
T="$ROOT/tools/dua-v6"
P=".build/dua/patch/thu-vien-3d/tep"
mkdir -p "$P" .build/dua/baseline .build/dua/stills
for m in dua-non dua-truong-thanh dua-sai-qua dua-gia dua-moc-cum; do
 for suffix in "" -lod1 -lod2; do cp "thu-vien-3d/tep/$m$suffix.glb" .build/dua/baseline/; done
 cp "thu-vien-3d/tep/$m.blend" "$P/"
 for view in full detail leaf; do cp "dua-viet-360/stills/$m-$view.jpg" .build/dua/stills/; done
done
cp .build/dua/baseline/*.glb "$P/"
(
 cd .build/dua
 for l in 0 1 2; do echo "2 $l"; done | xargs -n2 -P3 /usr/bin/python3 "$A/coconut.py"
 # Preserve published non-fruit normals before checking the new bunches.
 /usr/bin/python3 "$T/preserve.py"
 blender -b -t 3 --python-exit-code 1 -P "$A/verify_fruit.py"
 ONLY_TREE=dua-sai-qua blender -b -t 3 --python-exit-code 1 -P "$A/separate.py"
 /usr/bin/python3 "$A/bank.py"
 blender -b -t 3 --python-exit-code 1 -P "$T/render.py"
)
cp "$P"/dua-sai-qua* thu-vien-3d/tep/
cp .build/dua/Ben-dua-V6.glb "$A/"
/usr/bin/python3 "$T/catalog.py"
/usr/bin/python3 "$T/package.py"
