CÂY ĂN TRÁI V1   ·   Xoài cát, Mít dai, Bưởi da xanh
https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&v=trai-1

Mở trực tiếp tệp .blend trong patch/thu-vien-3d/tep để sửa theo từng lớp. Bản Blender dùng hình học LOD0, kèm texture. Tệp GLB cùng tên dành cho cận cảnh. Các hậu tố -lod1 và -lod2 dành cho tầm trung và xa. Đơn vị mét. Trong trình xem, kéo để xoay, dùng Soi quả để ngắm từng cụm, Toàn cây để trở lại. Nút lớp cho phép ẩn tán, quả kèm cuống, rễ hoặc thảm gốc.

Chạy bộ ZIP đã giải nén
    python3 -m http.server 8000 --directory patch
    http://localhost:8000/cay-an-trai-360/

Dựng lại trong một bản sao của thư mục đã giải nén. Cần Python 3, NumPy, SciPy và Blender 4.3 có thể chạy bằng lệnh blender. Các lệnh dưới đây ghi đè tệp cùng tên trong patch.
    for species in 0 1 2; do for lod in 0 1 2; do python3 orchard.py "$species" "$lod"; done; done
    python3 check.py
    blender -b -t 2 --factory-startup --python-exit-code 1 -P contacts.py
    blender -b -t 2 --factory-startup --python-exit-code 1 -P separate.py

Chỉ số 0, 1, 2 tương ứng xoài, mít, bưởi. orchard.py định hình tán, rễ, cành, lá, quả và vân bề mặt. fork_skin.py tạo chạc cành chung lưới. relax.py làm mượt chạc trong Blender. check.py kiểm tra GLB, pháp tuyến và lưới kín của thân, quả, cuống. contacts.py đối chiếu tiếp xúc cuống và các giao cắt với bề mặt quả. separate.py xuất Blender và mở lại để kiểm tra.
Để chụp ảnh kiểm thử trên Linux, cài Playwright cho Node và Chromium ở /usr/bin/chromium, sau đó chạy node inspect.cjs. Tất cả yêu cầu được chuyển tới thư mục patch cục bộ.
