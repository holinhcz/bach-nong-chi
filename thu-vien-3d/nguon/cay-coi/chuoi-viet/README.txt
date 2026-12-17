CHUỐI VIỆT V3.2
Mở một trong năm tệp .blend trong patch/thu-vien-3d/tep bằng Blender 4.3 trở lên.
Mỗi bộ phận có tên riêng. Bật Material Preview để xem gân lá và thớ bẹ.
Giữ COLOR_0 và UV khi xuất lại. Ảnh vân được nhúng trong tệp, không cần tải thêm.
Mỗi đơn vị là một mét. Trục đứng là Z trong Blender và Y trong GLB.

0  chuoi-non           Chuối non
1  chuoi-truong-thanh  Chuối trưởng thành
2  chuoi-tro-hoa       Chuối trổ hoa
3  chuoi-triu-buong    Chuối trĩu buồng
4  chuoi-moc-bui       Bụi chuối

Để xem riêng trên máy có WebGL 2, chạy trong thư mục chứa README.txt

python -m http.server 3000 --bind 127.0.0.1 --directory patch

Mở http://127.0.0.1:3000/chuoi-viet-360/?mon=chuoi-triu-buong
Kéo để xoay, cuộn hoặc chụm hai ngón để thu phóng. Giữ Shift rồi kéo để
dịch khung hình. Nút lớp tách các phần. Các phím 1 đến 5 đổi mẫu cây.

Dựng lại từ mã nguồn

Làm việc trên bản sao. Các lệnh sau ghi đè tệp tương ứng, bao gồm chỉnh sửa tay.
Môi trường đã thử dùng Python 3.12 và Blender 4.3.2.

python -m pip install numpy==2.3.5 scipy==1.17.0

Ví dụ dựng lại chuối trĩu buồng. Tham số đầu là mã cây ở trên.
Tham số sau là mức chi tiết từ gần đến xa.

python banana.py 3 0
python banana.py 3 1
python banana.py 3 2

Đổi tham số đầu lần lượt từ 0 đến 4 để tạo đủ 15 tệp GLB.
Lần lượt kiểm tra cả bộ, xuất tệp Blender từ mức gần và dựng vườn từ mức trung.

python verify_bananas.py
blender -b --factory-startup --python-exit-code 1 -P check_contacts.py
blender -b --factory-startup --python-exit-code 1 -P separate.py
python hill.py

Xem Viec-can-lam-Chuoi-V3.2.md để chọn mức chi tiết và kiểm tra khi ghép bản đồ.

Kiểm tra độ phủ tán với python measure.py (cài thêm Pillow). Chạy node shoot.cjs để chụp mô hình bằng Playwright và Chromium ở /usr/bin/chromium. Dùng node yard.cjs để chụp vườn sau khi dựng bằng hill.py.
