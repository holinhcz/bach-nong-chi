SAO ĐEN V1 · Hopea odorata
Ba dáng cây 3D cho góc nhìn dàn trận. Đơn vị mét.
0  sao-non           Cành thấp, tán thon, lộc màu đồng, chưa có quả.
1  sao-truong-thanh  Thân vươn thẳng, chùm quả hai cánh bên dưới vòm lá.
2  sao-co-thu        Vòm lệch, chạc lớn, rễ nổi và vỏ xám sẫm nứt dọc.

XEM VÀ SỬA
Giải nén vào thư mục riêng. Mở các tệp .blend trong patch/thu-vien-3d/tep bằng Blender 4.3.2.
Dùng Material Preview để thấy màu đỉnh và bản đồ màu đã đóng gói. Đối tượng Thân gồm cổ rễ và chạc chính. Rễ nhỏ, cành khung, cành nhỏ, cuống và phiến lá là các đối tượng riêng.
Tệp .blend chứa bản chi tiết. GLB được xuất trực tiếp từ Python. Chỉnh riêng trong Blender sẽ không cập nhật mã sinh cây hoặc hai mức còn lại. Sao lưu trước khi chạy lại.
Để xem bằng trình duyệt WebGL 2, chạy từ thư mục giải nén
  python3 -m http.server 3000 --bind 127.0.0.1 --directory patch
  http://127.0.0.1:3000/sao-den-360/?mon=sao-truong-thanh
  http://127.0.0.1:3000/sao-den-360/rung.html
Mỗi mẫu có 3 mức. Kéo xoay, chụm hai ngón để thu phóng. Mở bảng tùy chọn để xem riêng từng lớp.

Trên hai mẫu lớn, chọn Quả hai cánh trong bảng tùy chọn để bật hoặc tắt chùm quả.

SỐ TAM GIÁC
                           LOD 0   LOD 1   LOD 2    Lá riêng    Quả ở mức 0 và 1
Sao non                  196 616  54 100   3 828       6 942      0
Sao trưởng thành         354 430  93 609   5 053      10 517    156
Sao cổ thụ               373 294  99 268   5 620      11 941     88

Lá và quả được phóng đại có chủ ý cho góc nhìn từ trên cao. Chiều dài trung vị phiến lá lần lượt là 22,1 cm, 33,3 cm và 38,3 cm trên mô hình. Mức xa giữ 16 quả trên sao trưởng thành, 12 quả trên sao cổ thụ.
LOD 0 và 1 giữ cuống và phiến riêng. LOD 2 dùng bốn kiểu cụm lá trên lưới cong, bỏ cỏ và dương xỉ nhỏ. Ba mẫu xa dùng chung một ảnh họa tiết. Gió là hiệu ứng của trình xem. GLB tĩnh, trục Y hướng lên. Khi nhập cần giữ COLOR_0, UV, mặt lá hai phía và alpha MASK với ngưỡng 0,32.

DỰNG LẠI TỪ NGUỒN
Đã dùng Python 3.12, numpy 2.3.5, scipy 1.17.0, vtk 9.3.1, Blender 4.3.2. Chạy trong bản sao thư mục giải nén bằng Bash
  python3 -m pip install numpy==2.3.5 scipy==1.17.0 vtk==9.3.1
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VTK_SMP_MAX_THREADS=1
  for level in 0 1 2; do for shape in 0 1 2; do python3 sao_den.py "$shape" "$level" || exit 1; done; done
  blender -b --factory-startup --python-exit-code 1 -P cross.py
  python3 verify_sao.py
  blender -b --factory-startup --python-exit-code 1 -P separate.py
cross.py sửa cục bộ mặt thân tự cắt sau bước giảm đa giác, cập nhật pháp tuyến và kiểm tra từng cành khung và rễ nhỏ có tiếp xúc trực tiếp với thân hoặc gián tiếp qua nhánh khác. verify_sao.py kiểm tra 9 tệp, lưới thân kín, cuống nối phiến và cành nhỏ, UV và họa tiết cho cụm lá xa. separate.py nhập 3 GLB chi tiết, đóng gói rồi mở lại từng tệp Blender.
Ảnh kiểm tra được chụp từ trình xem. Nếu cần chụp lại, cài Node.js, playwright và Chromium ở /usr/bin/chromium, chạy
  python3 targets.py
  node shoot.cjs all
  node forest.cjs
