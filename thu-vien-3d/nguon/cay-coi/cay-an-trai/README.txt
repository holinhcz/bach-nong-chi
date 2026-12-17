CÂY ĂN TRÁI V4  ·  3 loài, mỗi loài 3 dáng độc lập
https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&v=trai-4

Mỗi gói có ba dáng của một loài. Chọn dáng bằng hàng hình thu nhỏ bên dưới, chọn mức chi tiết bằng hàng nút phía trên. Tệp .blend chứa lưới cận cảnh và vật liệu nhúng. Các tệp .glb cùng tên chứa LOD0, hậu tố -lod1 và -lod2 dùng cho tầm trung và xa. Đơn vị mét.

Giải nén rồi chạy từ thư mục chứa README.txt
    python3 -m http.server 8000 --directory patch
    http://localhost:8000/cay-an-trai-360/

Chỉnh hình học ở orchard.py. fork_skin.py và relax.py nối, làm mượt lưới thân và cành. Cần Python 3, NumPy, SciPy và Blender 4.3 trên PATH. Hãy làm việc trong một bản sao vì các bước sau sẽ ghi lại tệp cùng tên.
    Xoài cát       0 3 6
    Mít dai        1 4 7
    Bưởi da xanh   2 5 8
Chỉ số lần lượt là trưởng thành, cây con, dáng nghiêng. Đổi ba số trong hai lệnh dựng và xuất theo loài cần sửa.
    for model in 0 3 6; do for lod in 0 1 2; do python3 orchard.py "$model" "$lod"; done; done
    python3 check.py
    blender -b -t 2 --factory-startup --python-exit-code 1 -P contacts.py
    blender -b -t 2 --factory-startup --python-exit-code 1 -P separate.py -- 0 3 6

Trong kho đầy đủ có thể dùng node inspect.cjs với Node, Playwright và /usr/bin/chromium để chụp 9 mẫu từ patch. Ảnh được chụp từ WebGL với cùng góc, căn khung riêng cho mỗi cây.
