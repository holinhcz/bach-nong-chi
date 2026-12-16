# Nấm rừng V1

[Nấm mọc trên đất](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=nam-rung-mu-do&v=nam-1) · [Nấm bám gỗ](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=nam-rung-tai-nau&v=nam-1) · [Tải trọn bộ](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Nam-rung-V1.zip)

![Ảnh chụp chín mẫu trong trình xem](Nam-rung-V1.jpg)

Bộ mô hình dùng để dựng cảnh rừng nhiệt đới. Tên gọi mô tả hình thái. Không dùng các hình này để nhận dạng nấm ngoài tự nhiên hoặc xác định nấm ăn được.

| Mẫu | Ngang × cao cả nền (mm) | Số tam giác chi tiết / vừa / xa |
|---|---|---|
| Mũ đỏ | 178 × 62 | 69.320 / 28.904 / 10.252 |
| Chuông nâu | 138 × 81 | 122.260 / 50.034 / 17.498 |
| Phễu vàng | 167 × 76 | 83.144 / 34.472 / 12.184 |
| Ô vảy | 174 × 119 | 71.928 / 33.916 / 15.600 |
| Mũ tím | 137 × 64 | 83.734 / 34.720 / 12.228 |
| Tai nâu | 173 × 74 | 172.226 / 74.346 / 24.194 |
| Vân chi | 173 × 60 | 187.070 / 80.934 / 26.486 |
| Sò xám | 173 × 87 | 155.142 / 63.486 / 20.122 |
| Sơn đỏ | 173 × 93 | 115.308 / 47.580 / 14.912 |

## Xem và ghép cảnh

Chọn ảnh thu nhỏ để đổi mẫu. Kéo để xoay, dùng con lăn hoặc hai ngón tay để thu phóng, giữ Shift khi kéo để dịch hình. Mở bảng tùy chỉnh để xem mặt trên, mặt dưới hoặc chân nấm. Góc mặt dưới tạm ẩn đất và gỗ. Trong trình xem độc lập, nút đầu bảng chuyển giữa hai nhóm.

Bản Chi tiết trên web và tệp Blender dùng cùng hình học. Góc máy, ánh sáng, độ bóng và hiển thị màu có thể khác. GLB dùng đơn vị mét, trục Y hướng lên và màu đỉnh COLOR_0. Chất nền, rêu và các bộ phận của nấm được tách riêng. Giữ vật liệu hai mặt để thấy các phiến và vảy mỏng. Tệp có đuôi -lod1 hoặc -lod2 giảm độ chi tiết cho cảnh xa.

Giải nén ZIP. Chạy `python3 -m http.server 3000 --bind 127.0.0.1` từ thư mục chứa `nam-rung-360` và mở [trình xem](http://127.0.0.1:3000/nam-rung-360/).

## Dựng lại

Chạy trong thư mục này với Python 3, NumPy, Blender 4.3, Node.js, Playwright và Chromium. Có thể đặt biến CHROMIUM_PATH. Lệnh dựng sẽ thay thế các tệp tương ứng.

```bash
python3 fungi.py
python3 check.py
blender -b --factory-startup --python-exit-code 1 -P contact.py
blender -b --factory-startup --python-exit-code 1 -P blend.py
node preview.cjs all details
node test.cjs standalone
```

Kiểm tra hình học gồm chỉ số mặt, tọa độ, pháp tuyến, tam giác suy biến, tiếp xúc giữa cuống với mũ, giữa cụm với nền và giao cắt giữa các mũ. Blender mở lại từng tệp để so với bản GLB chi tiết. Trong kho mã, chạy thêm `node test.cjs` để kiểm tra thanh tải và danh mục.
