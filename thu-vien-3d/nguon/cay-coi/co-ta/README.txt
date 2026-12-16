CỌ TA V2  ·  Livistona saribus
Thư viện 3D / Cây cối

Ba dáng cọ lá quạt, đơn vị mét. Mỗi cây có một tệp Blender, một GLB chi tiết
và hai GLB cho tầm trung và xa trong patch/thu-vien-3d/tep.

Mã   Mẫu                    Tàu lá xanh    Số tam giác LOD 0 / 1 / 2
0    co-ta-non                   15             68 794 / 10 080 /   840
1    co-ta-truong-thanh          25            172 174 / 20 104 / 1 380
2    co-ta-lau-nam               24            208 820 / 22 644 / 1 392

Các nếp trên tàu lá dùng chung chân, tách dần ở các khoảng cách khác nhau
và thuôn về ngọn. Cọ non có cuống ngắn hơn V1. Tán cây lâu năm thưa và lệch
về một bên. Gốc thân có 10 cụm rễ nổi, các rễ con và xơ nhỏ sát đất.
Mỗi tàu lá ở mức Chi tiết có 40 thùy xếp nếp với độ xẻ và độ rủ khác nhau.
Thân là lưới kín. Rễ, bẹ, xơ, cuống và lá là các phần riêng tiếp xúc với nhau.
Hai cây lớn có chùm quả và lá khô. Ảnh cận chùm quả tạm ẩn phần phiến lá.
LOD 1 và 2 dùng phiến cong có vật liệu cắt viền. Chùm quả và gai cuống
chỉ hiện ở mức Chi tiết. LOD 2 lược bỏ rễ con, bẹ rời và lá khô.

Xem trên máy
Giải nén gói và chạy từ thư mục có README.txt
python -m http.server 3000 --bind 127.0.0.1 --directory patch

Mở trình duyệt có WebGL 2
http://127.0.0.1:3000/co-ta-360/
http://127.0.0.1:3000/co-ta-360/rung.html

Kéo xoay, chụm hai ngón hoặc cuộn chuột để thu phóng. Dùng phím 1 đến 3 để
đổi mẫu. Trong Tùy chỉnh, bỏ chọn Tán lá để thấy rõ bẹ cũ và chùm quả.
Bật Gió nhẹ trong Tùy chỉnh hoặc ở thanh dưới trong cảnh đồi cọ để xem chuyển
động. Gió mặc định tắt. Hiệu ứng gió, bóng đổ và màu mặt dưới lá do trình
xem WebGL xử lý. Các tệp Blender và GLB lưu mô hình tĩnh.
Cảnh thử gồm 176 cọ và 24 dầu rái. Cọ trong bán kính 10,25 m từ tâm dùng LOD 1.
Các cây còn lại dùng LOD 2. Gói có kèm ba GLB nhẹ của bộ Dầu rái V2.

Chỉnh sửa trong Blender
Mở tệp .blend bằng Blender 4.3.2 và dùng Material Preview để xem màu và vân.
Giữ COLOR_0, UV, tên lưới theo separate.py và vật liệu hai mặt khi xuất lại.
Trình xem dùng ánh sáng WebGL riêng. Vật liệu lá LOD 1 và 2 dùng ngưỡng alpha 0,34.

Dựng lại từ mã nguồn
Dùng Python 3.12. Sao lưu các chỉnh sửa thủ công trước khi ghi đè đầu ra.
python -m pip install numpy==2.3.5 scipy==1.17.0

Tham số đầu là mã mẫu, tham số thứ hai là mức chi tiết. Ví dụ với cọ trưởng thành
python co_ta.py 1 0
python co_ta.py 1 1
python co_ta.py 1 2

Kiểm tra cả 9 GLB, kiểm tra tiếp xúc hình học, xuất và mở lại 3 tệp Blender
python verify_co.py
blender -b --factory-startup --python-exit-code 1 -P overlaps.py
blender -b --factory-startup --python-exit-code 1 -P wind.py
blender -b --factory-startup --python-exit-code 1 -P contacts.py
blender -b --factory-startup --python-exit-code 1 -P separate.py

wind.py kiểm tra riêng từng GLB ở 12 thời điểm với công thức gió của trình xem.
overlaps.py kiểm tra các tam giác của phiến lá xanh khi đứng yên. Kiểm tra
bỏ qua các cặp chung đỉnh hoặc cạnh. contacts.py kiểm tra đường nối vật lý
giữa các phần và thân cây. Ảnh sử dụng đúng tệp trong thư mục patch.

Chụp ảnh tùy chọn bằng Node.js, Playwright và Chromium tại /usr/bin/chromium
node shoot.cjs all
node forest.cjs
