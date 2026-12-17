# Nấm rừng V2

[Nấm mọc trên đất](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=nam-rung-mu-do&v=nam-2) · [Nấm bám gỗ](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=nam-rung-tai-nau&v=nam-2) · [Tải trọn bộ](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Nam-rung-V2.zip)

![Ảnh chụp chín mẫu trong trình xem](Nam-rung-V2.jpg)

Bộ mô hình dùng để dựng cảnh rừng nhiệt đới. Tên gọi mô tả hình thái. Không dùng các hình này để nhận dạng nấm ngoài tự nhiên hoặc xác định nấm ăn được.

| Mẫu | Ngang × cao cả nền (mm) | Số tam giác chi tiết / vừa / xa |
|---|---|---|
| Mũ đỏ | 180 × 62 | 73.604 / 31.620 / 11.462 |
| Chuông nâu | 140 × 80 | 125.704 / 52.750 / 18.708 |
| Phễu vàng | 170 × 76 | 87.548 / 37.188 / 13.394 |
| Ô vảy | 179 × 119 | 80.308 / 37.136 / 13.874 |
| Mũ tím | 140 × 64 | 88.226 / 37.436 / 13.438 |
| Tai nâu | 167 × 77 | 154.806 / 69.280 / 23.362 |
| Vân chi | 190 × 65 | 165.650 / 74.296 / 25.074 |
| Sò xám | 178 × 87 | 145.590 / 61.064 / 19.550 |
| Sơn đỏ | 177 × 94 | 106.288 / 44.718 / 14.140 |

## Thay đổi ở V2

Mỗi mũ có hai mặt và một vành cuộn. Đầu cuống thu nhỏ bên trong mũ. Tai nâu và Vân chi có nếp uốn riêng, Sò xám có phiến lệch tâm. Ô vảy có chân vảy chìm vào mũ. Bốn khúc gỗ khác nhau về vỏ, đầu gãy, lõi và rêu. Lá khô và rêu bám theo lưới của từng mức chi tiết.

Tổng cả chín mẫu lần lượt có 1.027.724, 445.488 và 153.002 tam giác. Để ghép nhiều cụm ở xa, có thể chọn bản Nhìn xa.

## Xem và ghép cảnh

Chọn ảnh thu nhỏ để đổi mẫu. Kéo để xoay, dùng con lăn hoặc hai ngón tay để thu phóng, giữ Shift khi kéo để dịch hình. Mở bảng tùy chỉnh để xem mặt trên, mặt dưới hoặc chân nấm. Chọn Mặt dưới để xem riêng cây chính, tạm ẩn đất, gỗ và các cây khác trong cụm. Chọn Toàn cảnh để trở lại. Trong trình xem độc lập, nút đầu bảng chuyển giữa hai nhóm.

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

Kiểm tra hình học gồm chỉ số mặt, tọa độ, pháp tuyến, tam giác suy biến, tiếp xúc giữa cuống với mũ, giữa cụm với nền và giao cắt giữa các mũ. Phép thử trên các tệp GLB cũng kiểm tra nếp mũ tự cắt, cuống hoặc phiến xuyên mặt trên, mũ cắt nền, lá khô, rêu, vảy và vòng cuống rời. Giao cắt dùng để gắn các bộ phận ở mặt dưới là có chủ đích. Blender mở lại từng tệp để so với bản GLB chi tiết. Trong kho mã, chạy thêm `node test.cjs` để kiểm tra thanh tải và danh mục.
