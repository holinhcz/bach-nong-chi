CÂY ĐA · V4
Đa làng (da-lang), Đa bến nước (da-ben), Đa rừng (da-rung).

Mỗi mẫu có bốn tệp trong patch/thu-vien-3d/tep.
• .blend dành cho Blender 4.3 trở lên. Chọn Material Preview để xem vật liệu vỏ cây.
• .glb là bản chi tiết với vân vỏ cây được nhúng trong tệp.
• -lod1.glb dùng ở tầm trung, -lod2.glb dùng ở tầm xa. Hai bản này dùng màu đỉnh và đơn giản hóa hình học.

Đơn vị là mét. Cả ba mức chi tiết cùng gốc tọa độ, đã bỏ phần đế tròn. Đặt gốc cây ngang mặt đất. Với Đa bến nước, đặt phần rễ và đá nhô xuống phía mép bờ dốc. Có thể ẩn riêng nhóm đá Bank.

Trong Unity, dùng trình nhập hỗ trợ glTF 2.0, màu đỉnh và vật liệu hai mặt cho lá. Ghép các mức bằng LOD Group và chọn ngưỡng chuyển theo camera thực tế. Ánh sáng xuyên tán và bóng đổ trên trang xem được tính khi hiển thị. Hãy bố trí ánh sáng riêng trong cảnh game.

Muốn dựng lại, dùng Python 3, NumPy và SciPy trong thư mục đã giải nén. Lệnh python3 banyan.py 0 0 tạo Đa làng bản chi tiết. Đối số thứ nhất từ 0 đến 2 theo thứ tự cây ở trên, đối số thứ hai là mức chi tiết từ 0 đến 2. Lệnh blender -b --factory-startup -P separate.py tạo lại cả ba tệp Blender từ GLB chi tiết. Những lệnh này ghi đè các tệp tương ứng.

So sánh V3 và V4 trong cảnh thử 240 cây
Thử nghiệm dùng 80 cây mỗi loại, cùng vị trí và góc nhìn trên Chromium, WebGL 2 qua SwiftShader, 1280 × 800. Mỗi lượt vẽ theo nhóm bằng drawElementsInstanced với màu đỉnh và chiếu sáng đơn giản. Sau 2 khung khởi động, lấy trung vị của 8 khung có đọc lại một điểm ảnh để chờ GPU. Kết quả chỉ đo chi phí dựng hình của cây bằng phần mềm, chưa bao gồm địa hình, bóng đổ, quân hay logic của game.

Toàn cảnh xa (240 LOD 2)
V3     1.650.560 tam giác     11 lệnh vẽ     408 ms/khung
V4       583.840 tam giác      8 lệnh vẽ     192 ms/khung

Cảnh hỗn hợp (3 bản chi tiết, 24 LOD 1, 213 LOD 2)
V3     2.486.392 tam giác     43 lệnh vẽ     728 ms/khung
V4     1.211.752 tam giác     40 lệnh vẽ     304 ms/khung

Các phép thử dùng nhóm LOD cố định để so sánh, chưa đo chuyển mức tự động. LOD 2 dùng cho tầm rất xa. Khi phóng gần, tán sẽ lộ các mặt đa giác. Hãy chuyển sang LOD 1 hoặc bản chi tiết khi cây chiếm nhiều diện tích màn hình.
