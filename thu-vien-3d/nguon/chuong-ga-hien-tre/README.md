# Chuồng gà hiên tre

Khung 3,2 × 2 m, sàn nứa cao 46 cm. Chừa 1,3 m phía trước cho thang và cửa phên.

Hai mặt mái, vì kèo, đòn nóc và dây buộc dùng chung hàm `roof(with_porch=False)` trong `../hien-tre/house.py`. Mái chính được thu theo khoảng cột của chuồng. Nhà hiên tre vẫn giữ mái hiên phụ theo mặc định.

Trong GLB, xoay Cua_phen quanh Y từ 0 đến −1,49 rad để mở cửa. Ẩn Mai_la để nhìn vào trong. Trong Blender, trục đứng là Z.

Chạy từ thư mục này với Blender 4.3, NumPy, SciPy, Pillow và bộ công cụ hiên tre dùng chung. Ảnh bề mặt gốc dùng giấy phép CC0 của Poly Haven.

```sh
export STUDIO="$PWD/studio"
python3 ../hien-tre/surfaces.py
AO=10 blender -b --factory-startup --python-exit-code 1 -P build.py
```
