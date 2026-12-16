# Mây rừng V2 · Tầng thấp rừng nhiệt đới

[Thư viện 3D Bách Nông Chí](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=may-rung-bui-non&v=may-2) · [Xoay 360°](https://holinhcz.github.io/bach-nong-chi/may-rung-360/?v=may-2)

![Ba dáng mây rừng](May-rung-V2.jpg)

Ba mẫu mô phỏng mây mọc bụi có roi ở đầu trục lá, lấy cảm hứng từ chi *Calamus*. Hình thái và kích thước phục vụ dựng cảnh. Bộ này chưa định danh đến loài.

| Dáng | Chiều cao | Thân | Tàu lá | Lá chét | Roi | Tam giác ở mức chi tiết / vừa / xa |
|---|---:|---:|---:|---:|---:|---:|
| [Bụi non](https://holinhcz.github.io/bach-nong-chi/may-rung-360/?mon=may-rung-bui-non&v=may-2) | 1,27 m | 2 | 12 | 184 | 0 | 71.400 / 15.228 / 4.280 |
| [Bụi xòe](https://holinhcz.github.io/bach-nong-chi/may-rung-360/?mon=may-rung-bui-xoe&v=may-2) | 1,97 m | 5 | 27 | 642 | 1 | 205.494 / 43.184 / 12.192 |
| [Vươn móc](https://holinhcz.github.io/bach-nong-chi/may-rung-360/?mon=may-rung-vuon-moc&v=may-2) | 3,24 m | 4 | 26 | 600 | 3 | 207.768 / 43.680 / 11.836 |

Đo từ mặt đất đến điểm cao nhất của mỗi bụi ở mức chi tiết. Số lá chét chỉ tính các tàu đã mở. Đặt bụi non dưới bóng cây lớn, bụi xòe ở khoảng trống và dáng vươn móc cạnh cành thấp của cây đỡ. Mẫu được tách riêng để người dựng cảnh tự chọn cây đỡ.

## Thay đổi ở V2

- Bụi non để lộ đọt giữa hai thân. Bụi xòe tách các tầng lá. Dáng vươn móc có thêm độ phủ ở đoạn giữa, các roi cong rủ khác nhau.
- Mỗi lá chét được chỉnh góc tại chỗ bám vào trục. Hai mức giản lược lấy đường cong từ bản chi tiết. LOD 2 dùng 10 tam giác mỗi lá chét, tổng số tam giác của cả ba bụi ở mức này tăng từ 22.144 lên 28.308.
- Mép bẹ già bong, gai có độ dài và mật độ khác nhau. Bốn roi mang tổng cộng 179 móc. Lá khô tụ quanh gốc và chạm nền phẳng.
- Gió thay đổi theo vị trí, ngọn và lá ngoài rung nhiều hơn gần gốc. Góc cận lá và bẹ được chọn riêng cho từng dáng.

[Tải trọn bộ V2](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/May-rung-V2.zip)

## Xem chi tiết

Kéo để xoay, chụm hai ngón hoặc lăn chuột để thu phóng. Dùng hai ngón hoặc giữ Shift khi kéo để dịch hình. Chọn biểu tượng lớp ở bên phải để xem Gốc, Bẹ gai, Lá, Roi và Toàn bụi. Chế độ Bẹ gai tạm ẩn phiến lá. Bụi non chưa có roi. LOD 1 giữ móc bám và gai lớn. LOD 2 giản lược nếp lá, bỏ gai, móc và lá khô. Gió nhẹ do trình xem tạo.

Giải nén gói ZIP vào một thư mục riêng. Chạy `python3 -m http.server 3000 --bind 127.0.0.1` từ thư mục chứa `may-rung-360` rồi mở [trình xem cục bộ](http://127.0.0.1:3000/may-rung-360/). Thư mục `thu-vien-3d/tep` chứa GLB và tệp Blender đã đóng gói ảnh vật liệu. GLB dùng mét, trục Y hướng lên, gốc tọa độ tại nền đất. Giữ màu đỉnh, UV, vật liệu hai mặt và alpha MASK ngưỡng 0,32.

## Dựng lại và kiểm tra

Chạy trong thư mục mã nguồn này với Python 3, NumPy, SciPy, Pillow, Blender 4.3, Node.js, Playwright và Chromium. Cần có lệnh `blender` trong PATH để tính giao cắt. Dựng mức 0 trước mức 1 và 2. Có thể đặt biến CHROMIUM_PATH. Lệnh dựng ghi đè các mẫu tương ứng.

```bash
for level in 0 1 2; do
  for form in 0 1 2; do
    python3 may_rung.py "$form" "$level" || exit 1
  done
done
python3 check.py
blender -b --factory-startup --python-exit-code 1 -P verify.py
blender -b --factory-startup --python-exit-code 1 -P blend.py
node preview.cjs all details
node test.cjs standalone
```

Trong kho mã có thể chạy thêm `node test.cjs` để thử tích hợp thư viện. Kiểm tra hình học gồm chỉ số mặt, tọa độ, pháp tuyến, cạnh kín của các ống, điểm nối lá chét vào trục. Lệnh xuất Blender mở lại từng tệp và đối chiếu tọa độ các mặt với GLB.

`verify.py` kiểm tra 9 GLB khi đứng yên và tại 6 thời điểm có gió. Phép thử xét các cặp lá chét và giao cắt của lá chét với các bộ phận khác, chừa đoạn gắn vào trục khi xét lá với trục. Đây là kiểm tra theo mẫu thời gian. Gió trong trình xem không được lưu thành hoạt cảnh trong GLB.
