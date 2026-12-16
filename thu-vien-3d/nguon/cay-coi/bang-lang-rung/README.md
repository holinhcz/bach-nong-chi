# Bằng lăng rừng V1

![Ba dáng bằng lăng](Bang-lang-rung-V1.jpg)

Chiều cao từ mặt đất đến đỉnh hoa ở bản chi tiết. Các số còn lại là số tam giác mỗi cây.

| Dáng | Cao | Chi tiết | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|
| Thân thẳng | 9,1 m | 926.636 | 102.692 | 10.364 |
| Thân đôi | 7,6 m | 1.172.424 | 128.550 | 13.048 |
| Thân nghiêng | 7,7 m | 1.004.372 | 111.226 | 11.284 |

Mở tệp Blender trong `thu-vien-3d/tep` ở chế độ Material Preview. Mỗi cây có sáu đối tượng riêng gồm thân, rễ, cành khung, cành nhỏ, lá và hoa. Mô hình tính theo mét, gốc tọa độ ở chân thân. Phần thấp của rễ nằm dưới mặt đất.

Chạy `python3 -m http.server 3000 --bind 127.0.0.1` từ thư mục chứa `bang-lang-rung-360` và mở [trang xem](http://127.0.0.1:3000/bang-lang-rung-360/). Dùng hai ngón để phóng to hoặc di chuyển. Trên máy tính, kéo chuột để xoay và giữ Shift khi kéo để di chuyển. Mục tùy chỉnh cho phép tắt lá, hoa, rễ và bật gió.

Bản chi tiết dùng cánh hoa và nhị bằng lưới để xem gần. LOD 1 dùng mặt phẳng cắt theo hình hoa. LOD 2 dùng cụm lá và chùm hoa trên các mặt phẳng cắt alpha. Bật vật liệu hai mặt và giữ màu đỉnh khi nhập GLB. Chuyển động gió ở trang 360° chạy trong shader WebGL. Các tệp GLB và Blender là cây tĩnh.

## Dựng lại

- Chạy `python3 bang_lang.py 0 0` trong thư mục này với NumPy, SciPy và Pillow. Tham số đầu là dáng theo thứ tự trong bảng, từ 0 đến 2. Tham số sau là mức chi tiết, từ 0 đến 2.
- Sau khi tạo ba GLB chi tiết, chạy `blender -b --factory-startup --python-exit-code 1 -P blend.py` bằng Blender 4.3.2. Lệnh ghi lại cả ba tệp Blender. Lưu riêng các chỉnh sửa thủ công trước khi chạy.
- Chạy `node preview.cjs all` với Playwright và Chromium để kiểm tra chín tệp, tạo ảnh xem trước và cập nhật hình thu nhỏ. Có thể đặt biến CHROMIUM_PATH nếu Chromium ở vị trí khác.
