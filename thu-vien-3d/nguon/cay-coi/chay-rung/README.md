# Chay rừng V1

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=chay-rung&v=chay-1) · [Lối rừng với 90 cây chay](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/rung.html?v=chay-1)

[GLB và mã nguồn](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Chay-rung-V1.zip) · [Blender](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Chay-rung-Blender-V1.zip)

Ba dáng cây ăn quả lấy mẫu từ cây chay Bắc Bộ (*Artocarpus tonkinensis*). Chiều cao tính từ mặt đất đến đỉnh mô hình. Chọn Chi tiết và Cận cảnh để xem gân lá, đọt non, cụm hoa đực và quả chín. Ở cây trổ hoa, bấm Xem cả cành để thấy thêm cụm hoa cái. Ở cây sai quả, chọn Soi quả chín để xem vỏ và sẹo đầu quả.

| Dáng | Chiều cao | Tam giác bản gần | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|
| Chay non | 3,62 m | 20.493 | 5.637 | 2.092 |
| Chay trổ hoa | 10,50 m | 70.969 | 12.219 | 5.182 |
| Chay sai quả | 8,97 m | 87.783 | 14.297 | 6.034 |

Bản gần dùng phiến lá có gân trên cành mẫu, nhị hoa và vỏ quả có đốm nhỏ. Tán cây dùng các cụm lá có nền trong suốt. Hai mức xa giản lược cành lá, hoa và quả. Cảnh ven lối dùng 30 cây mỗi dáng ở LOD 2.

## Dựng lại

Chạy trong thư mục chứa mã. Kết quả sẽ ghi vào thư mục `build` cạnh mã nguồn và thay thế các tệp trùng tên khi chạy lại. Gói GLB có đủ chín tệp để chạy kiểm tra và tạo các tệp Blender. Có thể mở trực tiếp các tệp trong gói Blender.

```sh
python -m pip install numpy scipy pillow
python chay_rung.py
python check.py
blender -b --python-exit-code 1 -P blend.py
```

GLB dùng mét, màu đỉnh, vật liệu hai mặt và kết cấu nhúng. Dùng Material Preview trong Blender để xem màu. Trình xem web tạo thêm gió, ánh sáng và bóng đổ.

![Chay rừng V1](Chay-rung-V1.jpg)
