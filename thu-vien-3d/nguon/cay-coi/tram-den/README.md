# Trám đen tầm trung V2

> [Hướng dẫn cho bản hiện tại](../TAN-LA-V3.md). Các số liệu và ảnh bên dưới thuộc bản trước.

*Canarium tramdenum* · [Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=tram-than-thang&v=tram-2) · [Xoay cây 360°](https://holinhcz.github.io/bach-nong-chi/tram-den-360/?v=tram-2) · [Rừng trám 90 cây](https://holinhcz.github.io/bach-nong-chi/tram-den-360/rung.html?v=tram-2)

![Ba dáng trám đen mùa quả](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/tram-den/Tram-den-V2.jpg)

Ba dáng dùng chung kiểu lá và quả, mỗi dáng có đường thân và các tầng cành riêng. Chiều cao đo từ mặt đất đến đỉnh lá ở mức chi tiết nhất. Ba cột cuối là số tam giác của từng tệp GLB.

| Dáng | Cao | Chùm | Quả | Chi tiết | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|---:|---:|
| [Thân thẳng](https://holinhcz.github.io/bach-nong-chi/tram-den-360/?mon=tram-than-thang&v=tram-2) | 11,7 m | 26 | 132 | 291.998 | 43.028 | 9.731 |
| [Tán rộng](https://holinhcz.github.io/bach-nong-chi/tram-den-360/?mon=tram-tan-rong&v=tram-2) | 9,2 m | 30 | 147 | 319.743 | 47.000 | 10.593 |
| [Đón sáng](https://holinhcz.github.io/bach-nong-chi/tram-den-360/?mon=tram-don-sang&v=tram-2) | 10,2 m | 31 | 148 | 311.112 | 46.068 | 10.224 |

## Chọn vị trí

- **Thân thẳng** có đoạn thân dài dưới tán bầu. Dùng làm cây chủ đạo khi trồng thành cụm.
- **Tán rộng** phân cành thấp, nhiều cành ngang cùng nâng vòm lá. Chừa khoảng thoáng quanh gốc ở bìa rừng hoặc vườn.
- **Đón sáng** có thân cong, rễ neo dài và tán lệch. Xoay ngọn về phía trống bên đường hoặc bờ suối.

Thân và cành chính liền khối, có bạnh dẹt, nếp vỏ quanh cổ cành và sẹo cành cũ. Lá kép lông chim lẻ có 5, 7 hoặc 9 lá chét. Lộc xanh nhạt và màu đồng tập trung ở đầu cành. Lá già có thể sứt mép hoặc ngả vàng.

Mỗi chùm có 3–7 quả rủ trên các nhánh cuống dài ngắn khác nhau. Quả chín màu tím đen có lớp phấn mỏng, xen quả xanh và quả đang chuyển màu. Chiều dài trung vị trong mô hình là 5,4 cm. Quả được phóng đại nhẹ để dễ thấy trên màn hình.

## Xem và tải

Kéo để xoay, dùng hai ngón để thu phóng hoặc dịch chuyển. Trên máy tính có thể dùng con lăn và giữ Shift khi kéo. Trong **Tùy chỉnh**, chọn **Gốc**, **Chạc**, **Lá**, **Quả** hoặc **Toàn cây**. Có thể bật gió, ẩn từng lớp hoặc tải mô hình đang xem.

Giải nén gói ZIP vào thư mục riêng. Từ thư mục chứa `tram-den-360`, chạy `python3 -m http.server 3000 --bind 127.0.0.1` rồi mở [trình xem cục bộ](http://127.0.0.1:3000/tram-den-360/). Tệp Blender nằm trong `thu-vien-3d/tep`. Dùng Material Preview để xem màu. Mỗi tệp gồm chín đối tượng và ảnh vật liệu đã đóng gói.

## Dùng trong game

Đơn vị là mét, gốc tọa độ ở chân cây. GLB dùng trục Y hướng lên. Giữ màu đỉnh, UV, vật liệu hai mặt và alpha MASK ngưỡng 0,32. LOD 0 có từng lá chét cong, cuống riêng và quả khối. LOD 1 gộp lá chét trên một mặt phẳng cho mỗi lá kép. LOD 2 giữ khoảng 42% số lá kép của LOD 1 tại đúng vị trí cũ, bỏ quả, rễ nhỏ, cỏ cùng lá rụng. Khi dựng, chương trình chiếu lá từ 12 hướng để ưu tiên giữ viền tán và những lá ít bị che. Gió do trình xem WebGL tạo ra.

![Rừng thử trám đen](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/tram-den/Rung-tram-den-V2.jpg)

Rừng dùng 30 cây mỗi dáng, tổng 916.440 tam giác ở LOD 2, tăng so với 582.840 của V1 để giảm thay đổi viền lá khi chuyển mức. Các cây cùng dáng dùng chung lưới. Thử **Góc dàn trận 56°** và bật tắt **Tán lá** để xem khoảng trống ven đường. Chạm vào một tán để nhìn xuyên xuống gốc. Chạm lại cùng chỗ hoặc kéo xoay để khép tán. Hiệu năng cần được đo trên thiết bị đích.

## Dựng lại và kiểm tra

Chạy từ thư mục mã nguồn này với Python 3.12, NumPy, SciPy, Pillow, VTK, Blender 4.3.2, Node.js, Playwright và Chromium. Đặt CHROMIUM_PATH nếu cần. Các lệnh tạo lại mô hình sẽ ghi đè tệp tương ứng.

```bash
export OPENBLAS_NUM_THREADS=1 VTK_SMP_MAX_THREADS=1
for level in 0 1 2; do
  for shape in 0 1 2; do
    python3 tram_den.py "$shape" "$level" || exit 1
  done
done
blender -b --factory-startup --python-exit-code 1 -P verify.py
blender -b --factory-startup --python-exit-code 1 -P blend.py
node preview.cjs all details
node visibility.cjs
node forest.cjs
```

Mã dáng theo thứ tự bảng, bắt đầu từ 0. Kiểm tra lưới thân, vị trí nối cành khung, cuống lá và quả. Thử giao cắt quả với mặt lá ở tư thế tĩnh và năm thời điểm có gió tại hai mức gần. Phép đo tán dùng ảnh WebGL 512 × 512, 29 pixel mỗi mét, nhìn xuống 56° từ tám hướng. Tệp `audit/mask*.json` lưu diện tích lá trên màn hình và số điểm cao 1,7 m bị che trên các vòng bán kính 2–6 m.
