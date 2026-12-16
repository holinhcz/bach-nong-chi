THÔNG VIỆT V3.2 • Thông ba lá Đà Lạt

Mở các tệp trong patch/thu-vien-3d/tep bằng Blender. Mỗi mẫu có bản .blend chỉnh sửa được, bản .glb chi tiết và hai tệp -lod1.glb, -lod2.glb cho tầm trung và xa. Mở Material Preview để thấy vật liệu kết hợp ảnh bề mặt với màu đỉnh. Chồi là các bản sao dùng chung lưới Candles trong từng cây. Trong trình xem, chọn Soi chồi để xoay quanh chồi đầu cành, bấm lại để xem toàn cây. Cảnh thử Doi-thong-V3.2.glb với 7 cây ở LOD 1 có thể dựng bằng python3 hill.py hoặc tải riêng để giảm dung lượng ZIP.
https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/thong-viet/Doi-thong-V3.2.glb Đơn vị là mét.

Xem cả năm mẫu
Từ thư mục giải nén, chạy python3 -m http.server 3000 --bind 127.0.0.1 --directory patch
Mở http://127.0.0.1:3000/thong-viet-360/?mon=thong-don-gio
Chọn từng mẫu và mức chi tiết, kéo để xoay, cuộn hoặc chụm ngón tay để thu phóng. Dùng bảng lớp để ẩn lá và kiểm tra cành. Trình xem 3D cần WebGL 2. Các nút tải trọn bộ dùng GitHub.

Dựng lại và kiểm tra
Cài Python 3, NumPy, SciPy, Pillow và Blender 4.3.2. Chạy tại thư mục chứa README.txt. Sao lưu bản đã chỉnh tay trước khi dựng vì tệp trùng tên sẽ được ghi lại.
python3 pine.py 2 1
Số đầu là mẫu (0 non, 1 trưởng thành, 2 đón gió, 3 cổ thụ, 4 song đôi), số sau là LOD (0–2).
Dựng đủ 15 tệp trong Bash rồi kiểm tra bằng các lệnh sau.
for i in 0 1 2 3 4; do for l in 0 1 2; do python3 pine.py "$i" "$l"; done; done
python3 verify_pines.py
blender -b --factory-startup --python-exit-code 1 -P inspect_geo.py
blender -b --factory-startup --python-exit-code 1 -P separate.py
python3 hill.py
blender -b --factory-startup --python-exit-code 1 -P hill_test.py

pine.py ở gốc là mã dựng chính. Cập nhật bản sao patch/thu-vien-3d/nguon/cay-coi/thong-viet/pine.py nếu đổi mã và muốn nút tải trong trình xem dùng cùng phiên bản.
Đo tán bằng node mask.cjs và chụp các góc bằng node shoot.cjs. Hai lệnh cần Playwright và Chromium tại /usr/bin/chromium. Xem cách đọc kết quả trong Viec-can-lam-Thong-V3.2.md.
