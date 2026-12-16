DƯƠNG XỈ THÂN GỖ V1  ·  Cyatheaceae
Thư viện 3D / Cây cối

Có ba mẫu trong cùng mục. Mẫu dương xỉ thấp ở nhóm cỏ và hoa vẫn giữ nguyên.
Mỗi mẫu có tệp .blend, GLB chi tiết và hai GLB nhẹ trong patch/thu-vien-3d/tep.
Các cây đứng trên mặt phẳng gốc, đơn vị mét. Ảnh căn khung riêng cho từng mẫu.

Mã   Tên tệp                 Tàu lá   Lá chét nhỏ   Số tam giác LOD 0 / 1 / 2
0    duong-xi-non               13          7 474          76 474 / 13 243 / 1 372
1    duong-xi-truong-thanh      19         10 955         109 628 / 18 682 / 1 786
2    duong-xi-rung-gia          22         12 082         120 874 / 20 945 / 1 948

Ở mức Chi tiết, từng lá chét nhỏ có hình khối uốn theo trục phụ. LOD 1 giữ
từng nhánh lá. LOD 2 dùng mặt cong cho mỗi tàu lá và vật liệu cắt viền.
Cả ba mức có đọt cuộn xoắn ốc, thân và rễ. Hai cây lớn có bẹ khô.
Ảnh cận đọt cuộn tạm ẩn tán lá để dễ kiểm tra phần ngọn.

Xem trên máy
Giải nén ZIP rồi chạy từ thư mục có README.txt
python -m http.server 3000 --bind 127.0.0.1 --directory patch

Mở trình duyệt có WebGL 2
http://127.0.0.1:3000/duong-xi-than-go-360/
http://127.0.0.1:3000/duong-xi-than-go-360/rung.html

Kéo xoay và cuộn chuột hoặc chụm hai ngón để thu phóng. Phím 1 đến 3 đổi mẫu.
Trong Tùy chỉnh, bỏ chọn Tán lá để xem đọt non và chỗ tiếp giáp bẹ lá.
Cảnh thử gồm 176 dương xỉ và 24 dầu rái. Dương xỉ trong bán kính 10,25 m
quanh tâm dùng LOD 1, các cây khác dùng LOD 2. Cảnh thử dùng ba tệp
dau-*-lod2.glb của bộ Dầu rái V2, kèm sẵn trong gói để xem ngoại tuyến.

Chỉnh sửa trong Blender
Mở tệp .blend bằng Blender 4.3.2 và dùng Material Preview. Màu và hình ảnh
được lưu trong tệp. Giữ COLOR_0, UV, vật liệu lá hai mặt và ngưỡng cắt alpha 0,34.
Khi tự xuất GLB để thay thế trong trình xem, dùng tên lưới gốc theo bảng tên
trong separate.py. Ánh sáng và bóng trong trình xem sử dụng shader WebGL riêng.

Dựng lại mô hình
Dùng Python 3.12. Sao lưu bản chỉnh tay trước khi dựng lại vì các lệnh ghi đè đầu ra.
python -m pip install numpy==2.3.5 scipy==1.17.0

Tham số thứ nhất là mã mẫu, tham số sau là mức chi tiết. Ví dụ cây trưởng thành
python duong_xi.py 1 0
python duong_xi.py 1 1
python duong_xi.py 1 2

Kiểm tra 9 tệp GLB, bao gồm các điểm nối từ trục tàu lá tới lá chét
python verify_fern.py

Xuất và mở lại cả 3 tệp Blender từ ba GLB chi tiết
blender -b --factory-startup --python-exit-code 1 -P separate.py

Kịch bản chụp ảnh tùy chọn dùng Node.js, Playwright, Chromium tại /usr/bin/chromium
node shoot.cjs all
node forest.cjs
