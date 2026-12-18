# Vườn gia vị và đậu biếc

Bảy loài, mỗi loài có ba dáng `non`, `no`, `gia`. Tên cụ thể theo từng loài nằm trong trình xem `gia-vi-360`. Mô hình dùng mét và có mặt đất tại Y = 0 trong GLB. Blender nhập về hệ Z hướng lên. Thân rễ của gừng và nghệ nằm ở lớp Roots, phần cọc tre của đậu biếc nằm ở Trunk.

## Dựng lại

Dùng Blender 4.3.2 có NumPy và Pillow trong Python của Blender. Chạy từ gốc kho mã. Lệnh dựng và xuất Blender ghi lại các tệp cùng tên trong `thu-vien-3d/tep`. Có thể truyền riêng một tên loài cho build.py và blend.py.

```sh
blender -b --python-exit-code 1 -P tools/gia-vi/build.py -- sa-chanh gung nghe ot-hiem tia-to la-lot dau-biec
blender -b --python-exit-code 1 -P tools/gia-vi/check.py
blender -b --python-exit-code 1 -P tools/gia-vi/blend.py -- sa-chanh gung nghe ot-hiem tia-to la-lot dau-biec
```

Mỗi dáng có GLB chi tiết, hai GLB giản lược và một tệp Blender đóng gói vật liệu. Trình dựng dùng cùng bố cục cho ba mức chi tiết. Bộ kiểm tra đọc cả 63 GLB, kiểm tra mặt lá với các lá khác, mặt đất và tiếp xúc với nhóm thân, bẹ, cuống. Phép thử này không kiểm tra mọi giao điểm trên hoa, rễ và gân. Khi xuất Blender, chương trình mở lại từng tệp để kiểm tra số lưới, số tam giác, UV, màu đỉnh và ảnh đã đóng gói.

Để xem trên máy, chạy `python -m http.server 8000` từ gốc kho mã rồi mở [gừng ra hoa](http://localhost:8000/gia-vi-360/?mon=gung-gia). Bấm **Củ** để xem riêng thân rễ hoặc bật **Rễ, củ và thân ngầm** trong phần tùy chỉnh để quan sát toàn cây.
