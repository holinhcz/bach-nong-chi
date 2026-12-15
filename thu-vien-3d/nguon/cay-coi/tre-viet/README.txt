BỘ TRE VIỆT · 3D · V3
Năm mẫu trong thư mục patch/thu-vien-3d/tep
0   tre-lang       Tre làng
1   tre-gai        Tre gai
2   tre-rung       Tre rừng
3   tre-ven-song   Tre ven sông
4   tre-gia-kho    Tre già khô

Mỗi mẫu gồm bốn tệp. Mở .blend bằng Blender 4.3 trở lên. Thân, cành, lá và phần gốc được chia thành các đối tượng có tên tiếng Việt. Các tệp GLB dùng màu đỉnh. Bản chi tiết nhúng ảnh vân vật liệu cho thân và măng. Trong Blender, bật Material Preview để xem cả vân và màu. Tệp .glb là bản chi tiết, -lod1.glb dùng ở tầm trung, -lod2.glb dùng cho tầm xa. Măng, bẹ, đá và cỏ có thể được lược ở các mức nhẹ.

Đơn vị là mét, gốc nằm giữa bụi, ngang mặt đất. Khi đưa vào Unity, hãy chọn bộ nhập glTF và vật liệu hỗ trợ màu đỉnh nhân với màu vật liệu và hỗ trợ lá hai mặt. Ghép ba mức cùng gốc trong LOD Group. Chọn ngưỡng theo kích thước bụi trên màn hình. Màu, bóng và độ bóng bề mặt còn phụ thuộc ánh sáng cùng vật liệu trong game.

Ảnh Bo-tre-Viet-V3.jpg lần lượt thể hiện góc toàn bụi, góc dàn trận và cận gốc. Trình xem 3D nằm trong patch/tre-viet-360. Có thể chạy python3 -m http.server 3000 --bind 127.0.0.1 --directory patch rồi mở http://127.0.0.1:3000/tre-viet-360/?mon=tre-lang rồi chọn mẫu bằng dải ảnh ở dưới. Kéo để xoay và cuộn hoặc chụm hai ngón để thu phóng.

Để dựng lại, dùng Python 3 với NumPy, SciPy và Pillow trong thư mục đã giải nén. Lệnh python3 bamboo.py 0 0 tạo Tre làng mức chi tiết. Tham số đầu tiên từ 0 đến 4 theo danh sách trên. Tham số thứ hai từ 0 đến 2 chỉ mức chi tiết. Lệnh blender -b --factory-startup -P separate.py tạo lại năm tệp .blend từ GLB chi tiết. Các lệnh tạo lại sẽ ghi đè tệp tương ứng.

Ảnh Mang-tre-V3.jpg là phần măng mới của mẫu Tre làng. Măng xuất hiện ở bốn mẫu tre sống. Thân tre khô có màu bạc nắng, vệt nâu và vết nứt.

Rang-tre-V3.jpg cho thấy 19 bụi tre ở mức LOD 1 trong một cảnh thử góc nhìn dàn trận. Tệp Rang-tre-V3.glb đi kèm chứa cả rặng tre và mặt đất. Mô hình này dùng để xem bố cục và độ lặp. Khi đưa vào game, nên dùng từng bụi riêng, lặp đối tượng theo nhóm và ghép các mức chi tiết theo khoảng cách. Độ sáng trong ảnh còn phụ thuộc vào ánh sáng và bóng đổ của trình dựng.

Lệnh python3 grove.py tạo lại cảnh thử từ năm tệp LOD 1. Bản dựng sử dụng 19 vị trí có góc xoay, kích thước và màu sắc khác nhau.

Xem Viec-can-lam-Tre-V3.md để theo dõi các mục còn mở khi đưa tre vào map.
