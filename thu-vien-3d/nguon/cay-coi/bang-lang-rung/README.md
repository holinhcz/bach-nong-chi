# Bằng lăng rừng V2

> [Hướng dẫn cho bản hiện tại](../PHUONG-BANG-LANG-SI.md). Các số liệu và ảnh bên dưới thuộc bản trước.

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=bang-lang-than-thang&v=bl-2) · [Xoay cây 360°](https://holinhcz.github.io/bach-nong-chi/bang-lang-rung-360/?v=bl-2) · [Xem rừng 90 cây](https://holinhcz.github.io/bach-nong-chi/bang-lang-rung-360/rung.html?v=bl-2)

![Ba dáng bằng lăng rừng V2](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-lang-rung/Bang-lang-rung-V2.jpg)

Chiều cao đo từ mặt đất đến đỉnh chùm hoa ở bản chi tiết. Ba cột cuối là số tam giác mỗi cây.

| Dáng | Cao | Chùm hoa | Bông nở | Chi tiết | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|---:|---:|
| Thân thẳng | 8,9 m | 228 | 1.995 | 407.072 | 48.922 | 5.968 |
| Thân đôi | 7,6 m | 267 | 2.392 | 484.696 | 58.294 | 6.870 |
| Thân nghiêng | 7,7 m | 252 | 2.284 | 446.938 | 52.542 | 6.364 |

Thân thẳng có một nhánh thấp lệch khỏi trục tán. Thân đôi tách ở chạc chữ Y, hai vòm có độ cao khác nhau. Thân nghiêng có rễ bạnh dài về phía đối diện hướng vươn của tán. [Xem ba dáng V1 để đối chiếu](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-lang-rung/Bang-lang-rung-V1.jpg).

## Xem và chỉnh cây

Mở tệp Blender trong `thu-vien-3d/tep` ở chế độ Material Preview. Mỗi cây có bảy đối tượng gồm thân, rễ phụ, cành khung, cành nhỏ, lá, hoa và lá rụng. Rễ lớn và chạc chính liền với thân. Đơn vị là mét, gốc tọa độ ở chân thân. Một phần rễ nằm dưới đất.

Trên trang 360°, kéo để xoay. Dùng hai ngón để phóng hoặc di chuyển. Trên máy tính, lăn chuột để phóng và giữ Shift khi kéo để di chuyển. Tùy chỉnh cho phép ẩn từng lớp, bật gió và tải mô hình. Gió chạy trong WebGL, các tệp GLB và Blender là cây tĩnh.

Bản chi tiết dùng lưới riêng cho sáu cánh, nhị và nụ. LOD 1 dùng một mặt phẳng cắt theo hình mỗi bông. LOD 2 dùng các mặt phẳng đan chéo có vùng trong suốt cho cụm lá và hoa. Giữ màu đỉnh, vật liệu hai mặt và chế độ alpha mask khi nhập vào game.

![Rừng bằng lăng nhìn từ trên cao](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-lang-rung/Rung-bang-lang-V2.jpg)

Cảnh WebGL dùng 30 cây mỗi dáng, xoay và thay đổi tỉ lệ từng cây. Tổng cộng 576.060 tam giác ở LOD 2, giảm 44,7% so với 1.040.880 ở V1. Cần đo tốc độ khung hình và bộ nhớ trên thiết bị đích khi tích hợp vào game.

## Dựng lại và kiểm tra

Dùng Python với NumPy, SciPy, Pillow, VTK và Blender 4.3.2 có lệnh `blender` trong PATH. Sao lưu các chỉnh sửa thủ công trước khi ghi lại mô hình. Từ thư mục chứa tệp này, chạy trong Bash

```bash
for shape in 0 1 2; do
  for lod in 0 1 2; do
    python3 bang_lang.py "$shape" "$lod"
  done
done
blender -b --factory-startup --python-exit-code 1 -P verify.py
blender -b --factory-startup --python-exit-code 1 -P blend.py
node preview.cjs all
node forest.cjs
```

- Mã dáng từ 0 đến 2 theo thứ tự bảng. LOD 1 và LOD 2 dùng Blender để giảm số mặt trên cùng bề mặt thân gốc.
- `verify.py` đọc chín GLB, kiểm tra các thuộc tính đỉnh, cạnh hở, cạnh có trên hai mặt và giao nhau giữa các mặt không chung đỉnh của lưới thân. Kiểm tra lá giao cánh hoa bằng BVH ở trạng thái tĩnh và năm thời điểm có gió cho bản chi tiết và LOD 1. V2 ghi nhận 0 trong 6.671 bông giao lá ở từng lần thử. Không áp dụng phép đo này cho cụm hoa LOD 2.
- `blend.py` lưu và mở lại ba tệp, kiểm tra màu đỉnh, số đối tượng và ảnh vật liệu nhúng 1.024 × 1.024.
- Hai lệnh Node cần Playwright và Chromium. Có thể đặt biến CHROMIUM_PATH. Các lệnh xuất ảnh vào thư mục đang chạy, cập nhật ảnh thu nhỏ của thư viện và kiểm tra cảnh 90 cây.
- Để xem cục bộ, chạy `python3 -m http.server 3000 --bind 127.0.0.1` từ thư mục chứa `bang-lang-rung-360` và mở [trang xem](http://127.0.0.1:3000/bang-lang-rung-360/).
