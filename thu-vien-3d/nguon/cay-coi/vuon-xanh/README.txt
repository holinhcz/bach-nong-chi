VƯỜN XANH V1   ·   Thanh long, mận đỏ, bơ sáp
https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&v=xanh-1

Mỗi gói chứa ba dáng của một loài, bản Blender chi tiết, ba mức GLB cho mỗi dáng và trình xem 3D. Giải nén và chạy từ thư mục có README.txt
    python3 -m http.server 8000 --directory patch
Mở http://localhost:8000/vuon-xanh-360/ rồi chọn dáng cây ở hàng dưới.

Chỉnh trực tiếp tệp .blend hoặc thay thuật toán trong garden.py. Lưu bản chỉnh tay trước khi dựng lại vì các lệnh sau ghi đè mô hình. Dùng Python 3, NumPy, SciPy và Blender 4.3. Các chỉ số lần lượt tương ứng với trưởng thành, cây con, dáng nghiêng.
    Thanh long     0 3 6
    Mận đỏ        1 4 7
    Bơ sáp     2 5 8

Ví dụ dựng lại bộ thanh long trên Linux
    for i in 0 3 6; do for lod in 0 1 2; do python3 garden.py "$i" "$lod"; done; done
    python3 check.py
    blender -b --factory-startup --python-exit-code 1 -P contacts.py
    blender -b --factory-startup --python-exit-code 1 -P separate.py -- 0 3 6

Tệp inspect.cjs dùng Node.js, Playwright, Chromium và dữ liệu đủ cả ba loài ở kho GitHub để dựng ảnh đối chiếu. Mỗi đơn vị trong mô hình ứng với một mét.

Mận đỏ trong bộ này là mận miền Nam (roi). Thanh long có trụ, dây buộc, rễ bám và cành ba cạnh.
Nút Soi quả chuyển qua năm vị trí trên mỗi cây đang có trái. Ba LOD giữ cùng số quả và vị trí cuống.
Chạy python3 sheets.py sau inspect.cjs để dựng các bảng ảnh bằng Pillow và phông DejaVu Sans.
Cần thử hiệu năng trên bản đồ đông quân trước khi chốt khoảng chuyển LOD.
