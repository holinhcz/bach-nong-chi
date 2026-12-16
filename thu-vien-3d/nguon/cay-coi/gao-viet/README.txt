Gạo Việt V4 · Bombax ceiba

Mở một trong 5 tệp .blend trong patch/thu-vien-3d/tep bằng Blender 4.3.2.
Chọn Material Preview để xem màu. Các bộ phận đã tách thành đối tượng để sửa.
Sao lưu bản sửa tay trước khi chạy lại lệnh tạo mô hình.

Xem trên web tại máy
  python3 -m http.server 3000 --bind 127.0.0.1 --directory patch
  http://127.0.0.1:3000/gao-viet-360/
Chọn cây và mức chi tiết. Kéo để xoay, lăn chuột hoặc dùng hai ngón để phóng to.
Bật Gió nhẹ trong Tùy chỉnh. Gió và một phần chi tiết bề mặt do trình xem WebGL tạo.
Tệp GLB và Blender là mô hình tĩnh.

Dựng lại từ thư mục vừa giải nén với Python 3.12, Bash và Blender
  python3 -m pip install numpy==2.3.5 scipy==1.17.0
  for i in 0 1 2 3 4; do for level in 0 1 2; do python3 bombax.py "$i" "$level"; done; done
  blender -b --factory-startup --python-exit-code 1 -P geometry.py
  blender -b --factory-startup --python-exit-code 1 -P separate.py
  python3 bank.py

Chỉ số cây lần lượt là non, trưởng thành, tháng ba, cổ thụ và linh thiêng.
Mức 0 là bản gần, mức 1 và 2 lần lượt dùng ở cự ly trung và xa.
Giữ poses.json và blossoms.json cạnh bombax.py. Hai tệp này lưu cách bố trí lá và hoa.
Khi sửa cấu trúc cành, cần cập nhật vị trí tương ứng và kiểm tra lại bằng geometry.py.
bank.py dùng 5 GLB mức 1 để dựng cảnh Ben-gao-V4.glb. Cảnh và ảnh đối chiếu có sẵn
trong thư mục gao-viet trên GitHub, đặt riêng để giảm dung lượng gói tải.

Tùy chọn chụp ảnh trên Linux với Chromium và Node.js
  npm install playwright
  python3 targets.py
  node shoot.cjs all
Điều chỉnh đường dẫn /usr/bin/chromium trong shoot.cjs nếu cần.
