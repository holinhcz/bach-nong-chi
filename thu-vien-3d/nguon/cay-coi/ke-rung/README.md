# Kè rừng V1

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=ke-rung&v=ke-1) · [Rừng 90 cây](https://holinhcz.github.io/bach-nong-chi/ke-rung-360/rung.html?v=ke-1)

Ba dáng tầng tán thấp rừng nhiệt đới, lấy cảm hứng từ *Licuala spinosa*. Chiều cao tính từ mặt đất đến đỉnh lá của mô hình. Hoa và quả có hình học riêng để quan sát từ nhiều góc. Bản tầm xa giản lược các chi tiết nhỏ như nhị hoa và gai cuống.

| Dáng | Chiều cao | Tam giác bản gần | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|
| Kè non | 1,05 m | 18.480 | 5.526 | 1.204 |
| Kè trổ hoa | 2,45 m | 90.298 | 13.908 | 3.500 |
| Kè bụi có quả | 2,86 m | 94.048 | 26.446 | 5.244 |

## Dựng lại

Chạy trong thư mục chứa mã. Tệp mới nằm trong thư mục `build` cạnh mã nguồn. Khi chạy lại, các tệp trùng tên ở đó sẽ được ghi đè.

```sh
python -m pip install numpy scipy pillow
python ke_rung.py
python check.py
blender -b --python-exit-code 1 -P blend.py
```

Đã thử với NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0 và Blender 4.3.2. Màu đỉnh, kết cấu, các phần riêng của cây và đơn vị mét nằm trong GLB. Trong Blender, dùng chế độ Material Preview để xem màu. Hiệu ứng gió và ánh sáng của trình xem web chạy riêng.

![Ba dáng và chi tiết lá, hoa, quả](Ke-rung-V1.jpg)
