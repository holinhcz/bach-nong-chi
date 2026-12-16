CAU VIỆT V5 · HUYỀN SỬ LẠC VIỆT

Năm mẫu theo thứ tự 0–4 gồm cau non, cau trưởng thành, cau sai quả, cau già và cau mọc cụm. Trong patch/thu-vien-3d/tep, mỗi mẫu có một tệp Blender đã đóng gói ảnh vật liệu và ba GLB cùng gốc tọa độ. GLB dùng mét và trục Y hướng lên. San-lang-Cau-V5.glb là cảnh thử bảy vị trí trồng, dùng chung mô hình LOD 1 và vật liệu.

XEM MÔ HÌNH
Tại thư mục giải nén chạy
  python3 -m http.server 3000 --bind 127.0.0.1 --directory patch
Mở http://127.0.0.1:3000/cau-viet-360/?mon=cau-sai-qua
Chọn mẫu dưới màn hình, thay mức LOD ở trên. Dùng Soi lá để xem gần. Trong bảng tùy chỉnh có thể tắt cỏ để xem rễ. Khi thiếu WebGL 2, máy sẽ hiện ảnh toàn cây và cận lá.

DỰNG LẠI
Sửa areca.py ở thư mục gốc. Bản sao dưới patch/thu-vien-3d/nguon/cay-coi/cau-viet phục vụ nút tải mã trong trình xem. Chạy trên bản sao thư mục giải nén vì các lệnh này ghi lại GLB và Blender. Đã thử với Python 3, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0 và Blender 4.3.2.
  python3 -m pip install numpy scipy pillow
  for lod in 0 1 2; do
    for tree in 0 1 2 3 4; do
      python3 areca.py "$tree" "$lod" || exit 1
    done
  done
  blender -b --factory-startup --python-exit-code 1 -P verify.py
  blender -b --factory-startup --python-exit-code 1 -P separate.py
  python3 yard.py
  blender -b --factory-startup --python-exit-code 1 -P yard_test.py

Tùy chọn kiểm tra bằng Node.js, gói playwright và Chromium ở /usr/bin/chromium
  node shoot.cjs
  node measure.cjs
Chạy shoot.cjs để chụp từng góc của cả 15 mô hình. measure.cjs chỉ đo diện tích lá trên màn hình, ghi số điểm ảnh vào measure.json. Trong Unity, dùng trình nhập glTF giữ màu đỉnh, UV, vật liệu lá hai mặt và alpha MASK. Đặt đúng ba tệp vào LOD Group, kiểm tra tầm chuyển bằng camera của bản đồ thật.
