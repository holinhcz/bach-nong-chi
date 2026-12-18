# Chuồng gà tre mái lá

Khung rộng 2,10 m, sâu 1,30 m. Sàn cao 0,51 m. Khi đặt trên bản đồ, chừa khoảng trống trước thang và bên phải để mở nắp lấy trứng. Mẫu chỉ gồm chuồng và dụng cụ, có thể đặt gà riêng.

## Dựng lại

Chạy từ thư mục này với Blender 4.3 và Python có NumPy, SciPy, Pillow. Bước chuẩn bị bề mặt dùng ảnh CC0 của Poly Haven qua bộ công cụ chung trong `../hien-tre`.

```sh
export STUDIO="$PWD/studio"
python3 ../hien-tre/surfaces.py
AO=10 blender -b --factory-startup --python-exit-code 1 -P build.py
```

Hai tệp GLB và Blender được ghi vào `../../tep`.

## Chuyển động trong GLB

- Dịch `Cua_truot` theo X từ 0 đến −0,596 m để đóng cửa.
- Xoay `Chot` quanh X đến −π/2 rad, sau đó xoay `Nap_o_de` quanh Z đến −1,79 rad để lấy trứng. Đóng theo trình tự ngược lại.
- Ẩn `Mai_la` để xem cầu đậu, vách ngăn và hai ổ rơm.
