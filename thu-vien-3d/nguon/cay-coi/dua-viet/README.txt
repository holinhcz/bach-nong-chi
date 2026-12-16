DỪA VIỆT V9 · HUYỀN SỬ LẠC VIỆT

Bộ gồm dừa non (0), trưởng thành (1), sai quả (2), già nghiêng (3) và mọc cụm (4). Trong patch/thu-vien-3d/tep, mỗi mẫu có một tệp Blender đóng gói vật liệu và 3 GLB dùng mét, trục Y hướng lên. GLB không hậu tố là LOD 0. Bến dừa là cảnh mẫu dùng chung các mô hình LOD 1 ở 7 vị trí.

Xem trên web
https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=dua-sai-qua&v=dua-9

Xem tại máy bằng cách vào thư mục giải nén, chạy
  python3 -m http.server 3000 --bind 127.0.0.1 --directory patch
Mở http://127.0.0.1:3000/dua-viet-360/?mon=dua-sai-qua
Dùng chuột hoặc cảm ứng xoay cây, thu phóng và đổi mẫu. Trong tùy chỉnh có thể tắt lá để xem cuống hoặc tắt cỏ để soi rễ. Khi thiếu WebGL 2, trang chuyển sang ảnh tĩnh.

Dựng lại trong thư mục giải nén. Lưu riêng các chỉnh sửa thủ công vì các lệnh sau ghi đè tệp đầu ra. Sửa coconut.py ở thư mục gốc rồi chép bản mới vào patch/thu-vien-3d/nguon/cay-coi/dua-viet nếu cần đồng bộ nút tải mã. Blender 4.3.2 dùng Material Preview để xem vân lá và thân.
  python3 -m pip install numpy scipy pillow
  for lod in 0 1 2; do
    for tree in 0 1 2 3 4; do
      python3 coconut.py "$tree" "$lod" || exit 1
    done
  done
  blender -b --factory-startup --python-exit-code 1 -P verify.py
  blender -b --factory-startup --python-exit-code 1 -P verify_fruit.py
  blender -b --factory-startup --python-exit-code 1 -P separate.py
  python3 bank.py
  blender -b --factory-startup --python-exit-code 1 -P bank_test.py

Hai công cụ kiểm tra hiển thị dùng Node.js, Playwright và /usr/bin/chromium trên Linux. Chạy node shoot.cjs để chụp lại ảnh và node measure.cjs để đo độ phủ tán. Các ghi chú thử nghiệm trên bản đồ nằm trong Viec-can-lam-Dua-V9.md.
