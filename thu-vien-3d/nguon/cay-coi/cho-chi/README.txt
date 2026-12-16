CHÒ CHỈ V2 · Parashorea chinensis
Ba dáng dành cho góc nhìn dàn trận. Đơn vị mét. Tên “ngàn năm” mô tả tạo hình.
0  cho-truong-thanh   Thân uốn nhẹ, ngọn vươn cao, bạnh gọn.
1  cho-dai-thu        Bạnh rễ lớn, cành khung vươn rộng, nhiều tầng lá.
2  cho-ngan-nam       Thân lệch, hốc tối, chạc gãy, dây leo, dương xỉ.

XEM VÀ SỬA
Giải nén vào thư mục riêng. Mở các tệp .blend trong patch/thu-vien-3d/tep bằng Blender 4.3.2.
Dùng Material Preview để thấy màu đỉnh và bản đồ màu đã đóng gói. Đối tượng Thân gồm bạnh rễ và chạc chính. Rễ nhỏ, cành khung, cành nhỏ, cuống và phiến lá là các đối tượng riêng.
Tệp .blend chứa bản chi tiết. GLB được xuất trực tiếp từ Python. Chỉnh riêng trong Blender sẽ không cập nhật mã sinh cây hoặc hai mức còn lại. Sao lưu trước khi chạy lại.
Để xem bằng trình duyệt WebGL 2, chạy từ thư mục giải nén
  python3 -m http.server 3000 --bind 127.0.0.1 --directory patch
  http://127.0.0.1:3000/cho-chi-360/?mon=cho-ngan-nam
  http://127.0.0.1:3000/cho-chi-360/rung.html
Mỗi mẫu có 3 mức. Kéo xoay, chụm hai ngón để thu phóng. Mở bảng tùy chọn để xem riêng từng lớp.

SỐ TAM GIÁC
                        LOD 0    LOD 1    LOD 2   Lá riêng ở mỗi mức 0 và 1
Trưởng thành          265 149   70 985    4 289    9 199
Đại thụ               384 386  102 340    5 705   13 432
Ngàn năm              403 268  105 322    6 310   12 604
Chiều dài trung vị đo từ chân phiến đến đầu phiến trên mô hình lần lượt là 33,5 cm, 45,3 cm và 44,6 cm. Phiến được phóng đại có chủ ý để giữ tán rõ khi nhìn xa trong game.
LOD 0 và 1 giữ cuống và phiến riêng. LOD 2 dùng bốn kiểu cụm lá trên lưới cong, bỏ cỏ và dương xỉ nhỏ. Ba mẫu xa dùng chung một ảnh họa tiết. Gió là hiệu ứng của trình xem. GLB tĩnh, trục Y hướng lên. Khi nhập cần giữ COLOR_0, UV, mặt lá hai phía và alpha MASK với ngưỡng 0,32.

DỰNG LẠI TỪ NGUỒN
Đã dùng Python 3.12, numpy 2.3.5, scipy 1.17.0, vtk 9.3.1, Blender 4.3.2. Chạy trong bản sao thư mục giải nén bằng Bash
  python3 -m pip install numpy==2.3.5 scipy==1.17.0 vtk==9.3.1
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VTK_SMP_MAX_THREADS=1
  for level in 0 1 2; do for shape in 0 1 2; do python3 cho_chi.py "$shape" "$level" || exit 1; done; done
  blender -b --factory-startup --python-exit-code 1 -P cross.py
  python3 verify_cho.py
  blender -b --factory-startup --python-exit-code 1 -P separate.py
cross.py sửa cục bộ mặt thân tự cắt sau bước giảm đa giác, cập nhật pháp tuyến và kiểm tra từng cành khung và rễ nhỏ có tiếp xúc trực tiếp với thân hoặc gián tiếp qua nhánh khác. verify_cho.py kiểm tra 9 tệp, lưới thân kín, cuống nối phiến và cành nhỏ, UV và họa tiết cho cụm lá xa. separate.py nhập 3 GLB chi tiết, đóng gói rồi mở lại từng tệp Blender.
Ảnh kiểm tra được chụp từ trình xem. Nếu cần chụp lại, cài Node.js, playwright và Chromium ở /usr/bin/chromium, chạy
  python3 targets.py
  node shoot.cjs all
  node forest.cjs
