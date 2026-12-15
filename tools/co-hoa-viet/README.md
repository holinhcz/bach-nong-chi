# Cỏ & Hoa 3D — Nông Bách Chí

10 mô hình thực vật nguyên bản. Các bản Blender theo mét (Z lên), GLB theo glTF (Y lên). Thân, lá, bông và gân sử dụng hình học hoặc màu đỉnh; không dùng ảnh phẳng thay cây. Bản này là lưới chi tiết, chưa phải bộ LOD.

- Xem: `co-hoa-viet-360/` (đổi mẫu bằng `?mau=muoi-gio`).
- Tải: `thu-vien-3d/tep/{mã}.glb` và `thu-vien-3d/tep/{mã}.blend`. Danh sách mã ở `catalog.json`.
- Dựng ở Blender: `blender -b -t 2 --python-exit-code 1 -P grass.py -- /đường/dẫn/xuất`. Lặp lại với `blooms.py` và `trinh-nu.py`. Với `ground.py`, tệp tạo ngay cạnh kịch bản.
- Kiểm tra: `python3 verify.py /đường/dẫn/xuất catalog.json reference.json` kiểm màu đỉnh, số tam giác và hộp bao. `check-blender.py` mở lại toàn bộ tệp trong Blender.
- Các ảnh 3/4, từ trên và nhìn từ dưới được render trực tiếp từ GLB. Giữ mô hình ở `ROOT/site/dist/models`, tạo `ROOT/site/dist/thumbs`, rồi chạy `preview.py -- ROOT MÃ...`; dùng `FLORA_ANGLE=top` hoặc `FLORA_ANGLE=below` với `views.py`.

Bộ xem dùng model-viewer 4.1.0, giấy phép đính kèm trong thư mục xem.
