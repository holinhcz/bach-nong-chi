# Trám đen tầm trung V1

*Canarium tramdenum* · [Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=tram-than-thang&v=tram-1) · [Xoay cây 360°](https://holinhcz.github.io/bach-nong-chi/tram-den-360/?v=tram-1) · [Rừng trám 90 cây](https://holinhcz.github.io/bach-nong-chi/tram-den-360/rung.html?v=tram-1)

![Ba dáng trám đen mùa quả](Tram-den-V1.jpg)

Ba dáng dùng chung kiểu lá và quả, mỗi dáng có đường thân và các tầng cành riêng. Chiều cao đo từ mặt đất đến đỉnh lá ở mức chi tiết nhất. Ba cột cuối là số tam giác của từng tệp GLB.

| Dáng | Cao | Quả | Chi tiết | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|---:|
| [Thân thẳng](https://holinhcz.github.io/bach-nong-chi/tram-den-360/?mon=tram-than-thang&v=tram-1) | 11,6 m | 163 | 311.655 | 46.187 | 6.096 |
| [Tán rộng](https://holinhcz.github.io/bach-nong-chi/tram-den-360/?mon=tram-tan-rong&v=tram-1) | 9,1 m | 183 | 356.456 | 52.246 | 6.856 |
| [Đón sáng](https://holinhcz.github.io/bach-nong-chi/tram-den-360/?mon=tram-don-sang&v=tram-1) | 10,2 m | 193 | 338.371 | 50.678 | 6.476 |

## Chọn vị trí

- **Thân thẳng** có đoạn thân dài dưới tán bầu. Dùng làm cây chủ đạo khi trồng thành cụm.
- **Tán rộng** phân cành thấp, nhiều cành ngang cùng nâng vòm lá. Chừa khoảng thoáng quanh gốc ở bìa rừng hoặc vườn.
- **Đón sáng** có thân cong, rễ neo dài và tán lệch. Xoay ngọn về phía trống bên đường hoặc bờ suối.

Lá kép lông chim lẻ có ba đôi lá chét và một lá chét tận cùng. Mỗi cây có 36 chùm rủ, mỗi chùm 4–6 quả. Quả chín có màu tím đen, một số quả còn xanh. Quả được phóng đại nhẹ để dễ thấy khi xem gần.

## Xem và tải

Kéo để xoay, dùng hai ngón để thu phóng hoặc dịch chuyển. Trên máy tính có thể dùng con lăn và giữ Shift khi kéo. Trong **Tùy chỉnh**, chọn **Gốc**, **Chạc**, **Quả** hoặc **Toàn cây**. Có thể bật gió, ẩn từng lớp hoặc tải mô hình đang xem.

Giải nén gói ZIP vào thư mục riêng. Từ thư mục chứa `tram-den-360`, chạy `python3 -m http.server 3000 --bind 127.0.0.1` rồi mở [trình xem cục bộ](http://127.0.0.1:3000/tram-den-360/). Tệp Blender nằm trong `thu-vien-3d/tep`. Dùng Material Preview để xem màu. Mỗi tệp gồm chín đối tượng và ảnh vật liệu đã đóng gói.

## Dùng trong game

Đơn vị là mét, gốc tọa độ ở chân cây. GLB dùng trục Y hướng lên. Giữ màu đỉnh, UV, vật liệu hai mặt và alpha MASK ngưỡng 0,32. LOD 0 có từng lá chét cong, cuống riêng và quả khối. LOD 1 gộp lá chét trên một mặt phẳng cho mỗi lá kép. LOD 2 dùng cụm lá và bỏ quả, rễ nhỏ, cỏ cùng lá rụng. Gió do trình xem WebGL tạo ra.

![Rừng thử trám đen](Rung-tram-den-V1.jpg)

Rừng dùng 30 cây mỗi dáng, tổng 582.840 tam giác ở LOD 2. Các cây cùng dáng dùng chung lưới. Thử **Góc dàn trận 56°** và bật tắt **Tán lá** để xem khoảng trống ven đường. Hiệu năng cần được đo trên thiết bị đích.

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
