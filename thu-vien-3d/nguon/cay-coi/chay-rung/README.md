# Chay rừng V3

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=chay-rung&v=chay-3) · [Lối rừng với 90 cây chay](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/rung.html?v=chay-3)

[GLB và mã nguồn](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Chay-rung-V3.zip) · [Blender](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Chay-rung-Blender-V3.zip)

[Soi chạc cây non](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/?mon=chay-rung-non&khop=1&v=chay-3) · [Cây hoa](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/?mon=chay-rung-hoa&khop=1&v=chay-3) · [Cây quả](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/?mon=chay-rung-qua&khop=1&v=chay-3)

Bản V3 nối thân, cành chính và nhánh con thành một lưới gỗ kín tên Trunk cho từng cây ở cả ba mức chi tiết. Rễ, lá, hoa, quả và cành mẫu cận cảnh vẫn tách lớp. Chọn Soi chạc cành để tạm ẩn lá, hoa và quả, rồi kéo để xoay hoặc thu phóng. Chọn Xem toàn cây để trở lại.

Ba dáng cây ăn quả lấy mẫu từ cây chay Bắc Bộ (*Artocarpus tonkinensis*). Chiều cao tính từ mặt đất đến đỉnh mô hình. Chọn Chi tiết và Cận cảnh để xem gân lá, đọt non, cụm hoa đực và quả chín. Ở cây trổ hoa, bấm Xem cả cành để thấy thêm cụm hoa cái. Ở cây sai quả, chọn Soi quả chín để xem vỏ và sẹo đầu quả. Chọn [Mặt cắt](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/?mon=chay-rung-qua&can=1&bo=1&v=chay-3) để xoay nửa quả. Thịt hồng và cách sắp xếp các hạt chỉ có tính minh họa.

Đối chiếu [Flora of China, tập 5, chi Artocarpus, mục 14](https://www.iplant.cn/foc/pdf/Artocarpus.pdf) cho phiến lá, cuống, cụm hoa đực hình bầu dục dài 1–1,5 cm, cụm hoa cái tròn và quả chín vàng gần hình cầu với cuống dài 3–4 cm.

| Dáng | Chiều cao | Tam giác bản gần | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|
| Chay non | 4,09 m | 22.868 | 6.988 | 2.754 |
| Chay trổ hoa | 13,01 m | 106.874 | 19.594 | 7.905 |
| Chay sai quả | 9,14 m | 110.906 | 22.810 | 9.539 |

Số tam giác tính cho toàn bộ dữ liệu trong tệp, kể cả cành mẫu và mặt cắt. Trình xem chỉ vẽ cành mẫu khi soi gần hoặc phóng lớn. Mặt cắt ở cảnh thứ hai trong GLB cây sai quả, được ẩn mặc định trong Blender.

Bản gần dùng phiến lá có gân trên cành mẫu, nhị hoa và vỏ quả có đốm nhỏ. Tán cây dùng các cụm lá có nền trong suốt. Hai mức xa giản lược cành lá, hoa và quả. Cảnh ven lối dùng 30 cây mỗi dáng ở LOD 2.

## Dựng lại

Chạy trong thư mục chứa mã. Kết quả sẽ ghi vào thư mục `build` cạnh mã nguồn và thay thế các tệp trùng tên khi chạy lại. Gói GLB có đủ chín tệp để chạy kiểm tra và tạo các tệp Blender. Có thể mở trực tiếp các tệp trong gói Blender.

```sh
python -m pip install numpy scipy pillow manifold3d==4.0.0 libigl==2.6.3 pymeshlab==2025.7.post1
python chay_rung.py
python check.py
blender -b --python-exit-code 1 -P blend.py
```

GLB dùng mét, màu đỉnh, vật liệu hai mặt và kết cấu nhúng. Dùng Material Preview trong Blender để xem màu. Trình xem web tạo thêm gió, ánh sáng và bóng đổ.

![Chay rừng V3](Chay-rung-V3.jpg)
