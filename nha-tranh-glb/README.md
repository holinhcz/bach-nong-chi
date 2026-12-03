# Nhà tranh Nam Bộ · Mẫu 03

- [Mở bản 360° trên GitHub Pages](https://holinhcz.github.io/bach-nong-chi/nha-tranh-glb/)
- [Tải mô hình GLB](https://holinhcz.github.io/bach-nong-chi/nha-tranh-glb/nha-tranh-nam-bo.glb)

Bản thử riêng, chưa tích hợp vào bản đồ hoặc thay V2. Khung tre chạm nền đất, cột có mắt tre và dây lạt, vách đan nổi và cửa sổ có tấm chống mở. Lá mái xếp chồng, đầu lá cong ngẫu nhiên. Texture là vật liệu tạo bằng Python, không phải ảnh chụp. Ánh sáng và bóng trên trang xem không nằm trong file GLB.

glTF 2.0, trục Y hướng lên, kích thước tính bằng mét, 125.196 tam giác, 7 nhóm vật liệu, texture nằm trong file. Đây là bản để duyệt hình; chưa đo hiệu năng khi đặt nhiều căn trong map.

Tạo lại: chạy `python build_hut.py` với NumPy và Pillow; tùy chọn truyền đường dẫn đầu ra làm đối số đầu tiên. Dùng HTTP server để chạy viewer, không mở file HTML qua `file://`.
