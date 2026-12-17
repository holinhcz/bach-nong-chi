LIỄU VIỆT V4 · Salix babylonica

Mở tệp Blender trong patch/thu-vien-3d/tep/ bằng Blender 4.3 trở lên. Bật Material Preview.
Thân, cành khung, nhánh phụ và nhánh rủ dùng chung một lưới gỗ. Rễ, lá, cỏ và lá rụng là các đối tượng riêng.
Lưu bản sao trước khi xuất lại nếu đã chỉnh thủ công.

Xem trên máy
python -m http.server 3000 --bind 127.0.0.1 --directory patch
Mở http://127.0.0.1:3000/lieu-viet-360/?mon=lieu-ru

Mẫu                               Số tam giác
                                 LOD 0     LOD 1   LOD 2
0  lieu-non       Liễu non       63 895    22 388   7 224
1  lieu-ru        Liễu rủ       205 169    58 024  11 456
2  lieu-ben-nuoc  Liễu bến nước 203 496    58 035  11 344

Dựng từ thư mục vừa giải nén. Cần Python 3, NumPy, SciPy, Pillow và Blender 4.3.2 có lệnh blender trong PATH. lieu.py gọi fork_skin.py và relax.py để tạo chạc và làm mượt.
Thay i bằng mã mẫu và j bằng mức chi tiết từ 0 đến 2 trong lệnh python lieu.py i j.
Để dựng cả bộ trên Bash, chạy lần lượt các lệnh sau.
for i in 0 1 2; do for j in 0 1 2; do python3 lieu.py "$i" "$j"; done; done
python3 verify_lieu.py
blender -b --factory-startup --python-exit-code 1 -P contacts.py
blender -b --factory-startup --python-exit-code 1 -P separate.py
python3 ben_lieu.py

Lá dùng mặt hai phía, cắt theo kênh alpha ở ngưỡng 0,32. Giữ UV, màu đỉnh tuyến tính, cả hai mặt và kết cấu PNG khi nhập GLB vào game. Trình xem bổ sung ánh sáng xuyên lá, sắc bạc mặt dưới, chi tiết vỏ và bóng đổ. Phần mềm khác có thể hiển thị khác màu.
LOD 0 dành cho cận cảnh. LOD 1 có lá riêng và cành rủ giản lược. LOD 2 dùng tám mẫu chùm lá trên các dải cong. Mô hình tĩnh.
Các ảnh so sánh đều theo thứ tự cột ghi trên ảnh. Ben-lieu-V4.glb dùng sáu cây LOD 1 đặt trên địa hình thử.
Các lệnh dưới đây dùng Node.js, playwright và Chromium tại /usr/bin/chromium để xem lại bản cục bộ.
node shoot.cjs local
node measure.cjs local
node river.cjs
