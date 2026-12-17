# Chay rừng V4

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=chay-rung&v=chay-4) · [Lối rừng với 90 cây chay](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/rung.html?v=chay-4)

[GLB non và hoa](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Chay-rung-GLB-Non-Hoa-V4.zip) · [GLB quả](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Chay-rung-GLB-Qua-V4.zip) · [Blender non và hoa](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Chay-rung-Blender-Non-Hoa-V4.zip) · [Blender quả](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Chay-rung-Blender-Qua-V4.zip)

[Soi chạc cây non](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/?mon=chay-rung-non&khop=1&v=chay-4) · [Cây hoa](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/?mon=chay-rung-hoa&khop=1&v=chay-4) · [Cây quả](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/?mon=chay-rung-qua&khop=1&v=chay-4)

[Soi hoa trên cây](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/?mon=chay-rung-hoa&canh=1&v=chay-4) · [Soi quả trên cây](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/?mon=chay-rung-qua&canh=1&v=chay-4)

Bấm Soi hoa trên cây hoặc Soi quả trên cây, sau đó chọn Cành tiếp theo để lần lượt xem 8 vị trí trong tán mỗi cây. Khi nhìn xa, trình xem tự phóng rõ hoa và quả. Bạn có thể tắt tùy chọn này trong Tùy chỉnh. Các góc soi cành và tệp GLB luôn giữ tỉ lệ gốc.

Bản chi tiết có 191 cụm hoa đực, 123 cụm hoa cái trên dáng trổ hoa và 369 quả trên cành ở dáng sai quả. LOD 1 và LOD 2 cũng có hoa hoặc quả trên các nhánh ngoài tán. Trong cảnh 90 cây, trình xem phóng rõ hoa và quả để dễ nhận biết.

Bản V4 nối thân, cành chính và nhánh con thành một lưới gỗ kín tên Trunk cho từng cây ở cả ba mức chi tiết. Rễ, lá, hoa, quả và cành mẫu cận cảnh vẫn tách lớp. Chọn Soi chạc cành để tạm ẩn lá, hoa và quả, rồi kéo để xoay hoặc thu phóng. Chọn Xem toàn cây để trở lại.

Ba dáng cây ăn quả lấy mẫu từ cây chay Bắc Bộ (*Artocarpus tonkinensis*). Chiều cao tính từ mặt đất đến đỉnh mô hình. Chọn Chi tiết và Cận cảnh để xem gân lá, đọt non, cụm hoa đực và quả chín. Ở cây trổ hoa, bấm Xem cả cành để thấy thêm cụm hoa cái. Ở cây sai quả, chọn Soi quả chín để xem vỏ và sẹo đầu quả. Chọn [Mặt cắt](https://holinhcz.github.io/bach-nong-chi/chay-rung-360/?mon=chay-rung-qua&can=1&bo=1&v=chay-4) để xoay nửa quả. Thịt hồng và cách sắp xếp các hạt chỉ có tính minh họa.

Đối chiếu [Flora of China, tập 5, chi Artocarpus, mục 14](https://www.iplant.cn/foc/pdf/Artocarpus.pdf) cho phiến lá, cuống, cụm hoa đực hình bầu dục dài 1–1,5 cm, cụm hoa cái tròn và quả chín vàng gần hình cầu với cuống dài 3–4 cm.

| Dáng | Chiều cao | Tam giác bản gần | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|
| Chay non | 4,09 m | 22.868 | 6.988 | 2.754 |
| Chay trổ hoa | 12,97 m | 192.980 | 33.928 | 12.173 |
| Chay sai quả | 8,94 m | 207.398 | 47.032 | 17.243 |

Số tam giác tính cho toàn bộ dữ liệu trong tệp, kể cả cành mẫu và mặt cắt. Trình xem chỉ vẽ cành mẫu khi soi gần hoặc phóng lớn. Mặt cắt ở cảnh thứ hai trong GLB cây sai quả, được ẩn mặc định trong Blender.

Bản gần dùng phiến lá có gân trên cành mẫu, nhị hoa và vỏ quả có đốm nhỏ. Tán cây dùng các cụm lá có nền trong suốt. Hai mức xa giản lược cành lá, hoa và quả. Cảnh ven lối dùng 30 cây mỗi dáng ở LOD 2.

## Dựng lại

Chạy trong thư mục chứa mã. Kết quả sẽ ghi vào thư mục `build` cạnh mã nguồn và thay thế các tệp trùng tên khi chạy lại. Gộp thư mục build từ hai gói GLB để đủ chín tệp khi chạy kiểm tra và tạo các tệp Blender. Có thể mở trực tiếp các tệp trong gói Blender.

```sh
python -m pip install numpy scipy pillow manifold3d==4.0.0 libigl==2.6.3 pymeshlab==2025.7.post1
python chay_rung.py
python check.py
blender -b --python-exit-code 1 -P blend.py
```

GLB dùng mét, màu đỉnh, vật liệu hai mặt và kết cấu nhúng. Dùng Material Preview trong Blender để xem màu. Trình xem web tạo thêm gió, ánh sáng và bóng đổ.

![Chay rừng V4](Chay-rung-V4.jpg)
