TRE VIỆT V5 · HUYỀN SỬ LẠC VIỆT

Trong patch/thu-vien-3d/tep, mỗi mẫu gồm một GLB chi tiết, hai GLB giảm lưới (-lod1, -lod2) và một tệp Blender có ảnh vật liệu đóng gói. Đơn vị mét. GLB dùng trục Y hướng lên. Rang-tre-V5.glb dùng chung lưới LOD 2 cho 19 bụi trên nền đất.
Xem nhanh trong trình duyệt bằng cách chạy lệnh sau từ thư mục đã giải nén
  python3 -m http.server 3000 --bind 127.0.0.1 --directory patch
Mở http://127.0.0.1:3000/tre-viet-360/?mon=tre-lang
Chọn mẫu ở dưới, đổi mức chi tiết ở trên, bấm Soi lá để xem gần. Nút so V4 và V3 hoạt động trên thư viện trực tuyến. ZIP chỉ chứa V5.

DỰNG LẠI
Chạy trong một bản sao của thư mục giải nén. Các lệnh dưới đây ghi đè kết quả dựng. Đã thử với Python 3, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0 và Blender 4.3.2.
  python3 -m pip install numpy scipy pillow
  for lod in 0 1 2; do
    for tree in 0 1 2 3 4; do
      python3 bamboo.py "$tree" "$lod" || exit 1
    done
  done
  blender -b --factory-startup --python-exit-code 1 -P verify.py
  blender -b --factory-startup --python-exit-code 1 -P separate.py
  python3 grove.py
  blender -b --factory-startup --python-exit-code 1 -P grove_test.py

Mã mẫu từ 0 đến 4 lần lượt là tre làng, tre gai, tre rừng, tre ven sông và tre già khô. Sửa bamboo.py ở thư mục gốc để dựng lại cây. Bản trong patch/thu-vien-3d/nguon/cay-coi/tre-viet phục vụ nút tải mã của trình xem.
Tùy chọn kiểm tra bằng Node.js, gói playwright và Chromium tại /usr/bin/chromium
  node shoot.cjs
  node measure.cjs
shoot.cjs chụp các góc toàn cây, dàn trận, cận lá và gốc. measure.cjs đo diện tích lá nhìn thấy ở bốn góc và lưu measure.json. Khi nhập sang engine, giữ màu đỉnh, UV, vật liệu lá hai mặt và ngưỡng cắt alpha từ GLB.
