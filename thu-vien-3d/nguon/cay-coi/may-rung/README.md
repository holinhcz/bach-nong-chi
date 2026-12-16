# Mây rừng · Tầng thấp rừng nhiệt đới

[Thư viện 3D Bách Nông Chí](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=may-rung-bui-non&v=may-1) · [Xoay 360°](https://holinhcz.github.io/bach-nong-chi/may-rung-360/?v=may-1)

![Ba dáng mây rừng](May-rung-V1.jpg)

Ba mẫu mô phỏng mây mọc bụi có roi ở đầu trục lá, lấy cảm hứng từ chi *Calamus*. Hình thái và kích thước phục vụ dựng cảnh. Bộ này chưa định danh đến loài.

| Dáng | Chiều cao | Thân | Tàu lá | Lá chét | Roi | Tam giác ở mức chi tiết / vừa / xa |
|---|---:|---:|---:|---:|---:|---:|
| [Bụi non](https://holinhcz.github.io/bach-nong-chi/may-rung-360/?mon=may-rung-bui-non&v=may-1) | 1,26 m | 2 | 12 | 184 | 0 | 71.592 / 11.958 / 3.480 |
| [Bụi xòe](https://holinhcz.github.io/bach-nong-chi/may-rung-360/?mon=may-rung-bui-xoe&v=may-1) | 2,09 m | 5 | 27 | 640 | 1 | 205.460 / 34.506 / 9.428 |
| [Vươn móc](https://holinhcz.github.io/bach-nong-chi/may-rung-360/?mon=may-rung-vuon-moc&v=may-1) | 3,27 m | 4 | 26 | 600 | 3 | 209.134 / 35.258 / 9.236 |

Đo từ mặt đất đến điểm cao nhất của mỗi bụi ở mức chi tiết. Số lá chét chỉ tính các tàu đã mở. Đặt bụi non dưới bóng cây lớn, bụi xòe ở khoảng trống và dáng vươn móc cạnh cành thấp của cây đỡ. Mẫu được tách riêng để người dựng cảnh tự chọn cây đỡ.

## Xem chi tiết

Kéo để xoay, chụm hai ngón hoặc lăn chuột để thu phóng. Dùng hai ngón hoặc giữ Shift khi kéo để dịch hình. Chọn biểu tượng lớp ở bên phải để xem Gốc, Bẹ gai, Lá, Roi và Toàn bụi. Chế độ Bẹ gai tạm ẩn phiến lá. Bụi non chưa có roi. LOD 1 giữ móc bám và gai lớn. LOD 2 giản lược nếp lá, bỏ gai, móc và lá khô. Gió nhẹ do trình xem tạo.

Giải nén gói ZIP vào một thư mục riêng. Chạy `python3 -m http.server 3000 --bind 127.0.0.1` từ thư mục chứa `may-rung-360` rồi mở [trình xem cục bộ](http://127.0.0.1:3000/may-rung-360/). Thư mục `thu-vien-3d/tep` chứa GLB và tệp Blender đã đóng gói ảnh vật liệu. GLB dùng mét, trục Y hướng lên, gốc tọa độ tại nền đất. Giữ màu đỉnh, UV, vật liệu hai mặt và alpha MASK ngưỡng 0,32.

## Dựng lại và kiểm tra

Chạy trong thư mục mã nguồn này với Python 3, NumPy, SciPy, Pillow, Blender 4.3, Node.js, Playwright và Chromium. Có thể đặt biến CHROMIUM_PATH. Lệnh dựng ghi đè các mẫu tương ứng.

```bash
for level in 0 1 2; do
  for form in 0 1 2; do
    python3 may_rung.py "$form" "$level" || exit 1
  done
done
python3 check.py
blender -b --factory-startup --python-exit-code 1 -P blend.py
node preview.cjs all details
node test.cjs standalone
```

Trong kho mã có thể chạy thêm `node test.cjs` để thử tích hợp thư viện. Kiểm tra hình học gồm chỉ số mặt, tọa độ, pháp tuyến, cạnh kín của các ống, điểm nối lá chét vào trục. Lệnh xuất Blender mở lại từng tệp và đối chiếu tọa độ các mặt với GLB.
