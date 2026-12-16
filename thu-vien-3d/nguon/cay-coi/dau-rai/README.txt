DẦU RÁI V2  ·  Dipterocarpus alatus
Thư viện 3D / Cây cối

Mỗi mẫu có một tệp Blender chỉnh được và ba tệp glTF nhị phân trong patch/thu-vien-3d/tep.
Ảnh so sánh tự căn khung từng cây. Mở rung.html để so sánh khi đặt chung trong rừng.

Mã   Mẫu                 Tên tệp           Số lá LOD 0     Số tam giác LOD 0 / 1 / 2
0    Dầu non             dau-non              2 316           67 751 / 15 523 / 2 718
1    Dầu trưởng thành    dau-truong-thanh     3 052          100 395 / 19 645 / 3 140
2    Dầu cổ thụ          dau-co-thu           3 797          127 670 / 22 290 / 3 499
3    Dầu mọc lệch        dau-moc-lech         3 052          102 314 / 19 587 / 3 122
4    Dầu rừng già        dau-rung-gia         3 052          113 427 / 21 985 / 3 487

Xem trên máy
Giải nén ZIP, vào thư mục chứa README.txt rồi chạy
python -m http.server 3000 --bind 127.0.0.1 --directory patch
Mở http://127.0.0.1:3000/dau-rai-360/ hoặc http://127.0.0.1:3000/dau-rai-360/rung.html
Dùng trình duyệt có WebGL 2. Kéo để xoay, cuộn chuột hoặc chụm hai ngón để thu phóng.
Cảnh rừng dùng 40 bản sao của mỗi mẫu LOD 2, thay đổi hướng, sắc độ và tỉ lệ.

Thay đổi trong V2
- Cây non có lá nhỏ hơn, tán thoáng hơn. Cây mọc lệch đổi độ cong và vươn cành đối trọng.
- Thân, bạnh gốc và chạc chính tạo thành một khối. Thêm rễ phụ chìm nổi, vỏ bong và rêu.
- Tán có đọt đồng, lá già, lá khuyết, gân, cuống và vùng tối dưới các cụm nhánh.
- Dây leo và cành khô riêng cho cây rừng già. LOD 2 dùng bốn kiểu cụm lá uốn theo cành.
- Xem Dau-V2-doi-chieu.jpg để so sánh V1 và V2 với cùng hướng nhìn.

Chỉnh tay
Mở .blend trong Blender 4.3.2, bật Material Preview. Lưu bản sửa dưới tên khác.
Giữ màu đỉnh COLOR_0, UV và vật liệu lá hai mặt có ngưỡng cắt alpha 0,32.
Khi xuất GLB, giữ gốc tọa độ tại mặt đất và đúng tên lớp hình học như bản GLB nguồn
nếu thay thế trong studio.js. Shader trên web bổ sung ánh nắng và bóng theo góc nhìn.

Dựng lại bằng mã
Dùng Python 3.12. Lệnh dựng ghi đè đầu ra nên hãy giữ một bản sao nếu đã chỉnh tay.
python -m pip install numpy==2.3.5 scipy==1.17.0 vtk==9.3.1

Tham số đầu là mã mẫu, tham số sau là LOD. Ví dụ dựng lại cây cổ thụ
python dau_rai.py 2 0
python dau_rai.py 2 1
python dau_rai.py 2 2

Chạy kiểm tra trên đủ 15 GLB
python verify_dau.py

Xuất lại cả năm tệp .blend từ GLB chi tiết, ghi đè cả năm bản cũ
blender -b --factory-startup --python-exit-code 1 -P separate.py

Hai kịch bản chụp ảnh tùy chọn dùng Node.js, Playwright và Chromium tại /usr/bin/chromium
node shoot.cjs all
node forest.cjs
