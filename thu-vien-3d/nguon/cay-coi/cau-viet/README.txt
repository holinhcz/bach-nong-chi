CAU VIỆT · BỘ 3D V3

Mở các tệp Blender trong patch/thu-vien-3d/tep bằng Blender 4.3 trở lên. Dùng Material Preview để xem màu đỉnh kết hợp vân thân.
Mỗi mẫu có một tệp Blender và ba tệp GLB ở các mức chi tiết khác nhau. Đơn vị là mét. Khi đưa vào Unity, dùng trình nhập glTF hỗ trợ màu đỉnh, vật liệu hai mặt và ảnh màu nhúng. Ghép các mức trong LOD Group với cùng vị trí gốc.

0  cau-non           Cau non
1  cau-truong-thanh  Cau trưởng thành
2  cau-sai-qua       Cau sai quả
3  cau-gia           Cau già
4  cau-moc-cum       Cau mọc cụm

Để xem trên web ở máy cá nhân, giải nén, mở dòng lệnh trong thư mục vừa giải nén và chạy
python3 -m http.server 3000 --bind 127.0.0.1 --directory patch
Mở http://127.0.0.1:3000/cau-viet-360/ và chọn mẫu ở dải ảnh dưới cùng. Kéo để xoay. Chụm hai ngón hoặc lăn chuột để phóng vào điểm muốn xem. Dùng hai ngón kéo hoặc giữ Shift và kéo để dịch khung hình. Dùng các phím 1 đến 5 để đổi cây và phím 0 để đưa góc nhìn về ban đầu.

Mã dựng hình dùng Python 3, NumPy, SciPy và Pillow. Ví dụ lệnh python3 areca.py 2 0 dựng lại cau sai quả bản chi tiết. Tham số thứ hai nhận 0, 1 hoặc 2, từ gần đến xa. Chạy blender -b --factory-startup -P separate.py để xuất lại 5 tệp Blender từ GLB chi tiết. Các lệnh dựng lại sẽ ghi đè tệp tương ứng.

Các việc cần kiểm tra trên bản đồ nằm trong Viec-can-lam-Cau-V3.md.
Ảnh Cau-Viet-cung-ti-le-V3.jpg thể hiện cả năm mẫu ở cùng khoảng cách và góc máy.

Tệp San-lang-Cau-V3.glb là cảnh thử riêng có đủ năm mẫu, gồm hai cụm ba cây và năm cây đơn. Mở trong Blender để kiểm tra góc nhìn. Tệp này gộp các đối tượng để xem bố cục. Dùng các mẫu GLB riêng khi đưa vào game. Ảnh dựng dùng nguồn sáng và bóng của trình xem WebGL nên kết quả trong Blender có thể khác.
Lệnh python3 yard.py tạo lại cảnh thử từ các mẫu LOD 1. Thao tác này ghi đè San-lang-Cau-V3.glb.
Ảnh Cau-Viet-V3.jpg cho thấy từng cây ở ba góc. Ảnh Cau-Viet-V2-V3.jpg đặt V2 cạnh V3. Ba hàng lần lượt cho thấy chỗ nối thân và bẹ của cau mọc cụm, chân cuống của cau sai quả và gốc cau trưởng thành khi tắt cỏ.
Ảnh Cau-V3-kiem-tra-goc-va-be.jpg cho thấy cả năm mẫu với cùng bốn góc kiểm tra.
Để xem rễ, chọn Chi tiết, mở Tùy chỉnh bằng nút hình các lớp chồng nhau, bỏ chọn “Cỏ và lá rụng” và giữ “Rễ cau”. Ở mức xa nhất (LOD 2), cả rễ và cỏ đều được lược bỏ.
