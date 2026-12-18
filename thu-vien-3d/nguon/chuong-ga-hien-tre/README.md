# Chuồng gà hiên tre

Khung 3,2 × 2 m, sàn nứa cao 46 cm. Khi dựng cảnh, quay mặt cửa ra sân để nước mưa thoát ra phía sau. Chừa khoảng trống 1,3 m phía trước cho cửa mở.

Trong GLB, xoay Cua_phen quanh Y từ 0 đến −1,49 rad để mở cửa. Ẩn Mai_la để nhìn vào trong. Trong Blender, trục đứng là Z.

Chạy từ thư mục này với Blender 4.3, NumPy, SciPy, Pillow và bộ công cụ hiên tre dùng chung. Ảnh bề mặt gốc dùng giấy phép CC0 của Poly Haven.

```sh
export STUDIO="$PWD/studio"
python3 ../hien-tre/surfaces.py
AO=10 blender -b --factory-startup --python-exit-code 1 -P build.py
```
