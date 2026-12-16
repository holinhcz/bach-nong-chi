# Lim xanh đại thụ V1

*Erythrophleum fordii* · [Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=lim-than-tru&v=lim-1) · [Rừng thử 90 cây](https://holinhcz.github.io/bach-nong-chi/lim-xanh-360/rung.html?v=lim-1)

![Lim xanh đại thụ với ba dáng](Lim-xanh-V1.jpg)

Ba cây đều ở giai đoạn trưởng thành. Chiều cao tính từ mặt đất đến đỉnh tán ở bản chi tiết. Ba cột cuối là số tam giác của từng tệp GLB.

| Dáng | Cao | Chùm quả | Quả | Chi tiết | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|---:|---:|
| [Thân trụ](https://holinhcz.github.io/bach-nong-chi/lim-xanh-360/?mon=lim-than-tru&v=lim-1) | 36,7 m | 31 | 71 | 336.247 | 45.059 | 6.318 |
| [Tán ô](https://holinhcz.github.io/bach-nong-chi/lim-xanh-360/?mon=lim-tan-o&v=lim-1) | 27,2 m | 38 | 91 | 387.430 | 51.273 | 7.078 |
| [Song thân](https://holinhcz.github.io/bach-nong-chi/lim-xanh-360/?mon=lim-song-than&v=lim-1) | 33,9 m | 38 | 96 | 412.555 | 54.159 | 7.458 |

## Xem và bố trí

- Thân trụ có đoạn thân dài dưới tán, dùng làm cây vượt tầng giữa rừng. Tán ô có gốc bè và vòm rộng khoảng 34 m, hợp với bìa rừng hay khoảng trống lớn. Song thân có hai đỉnh cao thấp. Xoay sao cho người xem nhìn rõ khoảng mở giữa hai thân.
- Kéo để xoay, dùng hai ngón để phóng hoặc di chuyển. Trên máy tính dùng con lăn và giữ Shift khi kéo. Trong bảng tùy chỉnh, chọn Gốc, Chạc hoặc Quả để xem gần. Chọn Toàn cây để trở lại. Có thể ẩn lá, quả, rễ nhỏ, cỏ và lá rụng.
- Mở tệp Blender trong `thu-vien-3d/tep` bằng Material Preview. Mỗi cây có chín đối tượng gồm thân liền với bạnh rễ và chạc chính, rễ nhỏ, cành khung, cành nhỏ, cuống lá, lá, quả, cỏ và lá rụng. Gốc tọa độ ở chân cây. Đơn vị là mét. Một phần rễ nằm dưới đất.
- Giải nén gói vào thư mục riêng. Từ thư mục chứa `lim-xanh-360`, chạy `python3 -m http.server 3000 --bind 127.0.0.1` và mở [trình xem](http://127.0.0.1:3000/lim-xanh-360/).

## Tích hợp vào game

Lá kép lông chim hai lần có ba đôi nhánh lá. LOD 0 dùng cuống riêng và sáu mặt cong có họa tiết lá chét cắt alpha. LOD 1 gộp mỗi lá kép thành một mặt phẳng. Hai mức này giữ quả đậu dẹt ở các đầu cành thoáng. Lá và quả được phóng đại để thấy rõ hơn khi nhìn từ trên cao.

LOD 2 dùng các cụm lá đan chéo và lược bỏ quả, cỏ, lá rụng và rễ phụ. Giữ màu đỉnh, UV, vật liệu hai mặt và alpha MASK ngưỡng 0,32. GLB tĩnh dùng trục Y hướng lên. Gió là hiệu ứng trong trình xem WebGL.

![Cảnh thử 90 cây lim xanh](Rung-lim-xanh-V1.jpg)

Cảnh thử dùng 30 cây mỗi dáng, tổng 625.620 tam giác ở mức xa. Các cây cùng dáng dùng chung lưới và cả rừng dùng chung một bản đồ họa tiết. Khi tích hợp cần đo tốc độ khung hình, bộ nhớ và khả năng che khuất nhân vật trên máy đích.

## Dựng lại

Dùng Python 3.12 với NumPy, SciPy, Pillow, VTK và Blender 4.3.2 có trong PATH. Hai lệnh cuối cần Playwright và Chromium. Đặt CHROMIUM_PATH nếu cần. Sao lưu chỉnh sửa thủ công trước khi chạy trong thư mục mã nguồn này.

```bash
export OPENBLAS_NUM_THREADS=1 VTK_SMP_MAX_THREADS=1
for level in 0 1 2; do
  for shape in 0 1 2; do
    python3 lim_xanh.py "$shape" "$level" || exit 1
  done
done
blender -b --factory-startup --python-exit-code 1 -P verify.py
blender -b --factory-startup --python-exit-code 1 -P blend.py
node preview.cjs all details
node forest.cjs
```

Mã dáng theo thứ tự bảng, bắt đầu từ 0. Trình kiểm tra đọc lại chín GLB, kiểm tra thuộc tính đỉnh, họa tiết dùng chung, cạnh lưới thân, giao nhau giữa các mặt thân không chung đỉnh, chỗ nối nhánh lá với cuống chính ở mức chi tiết và giao nhau của phiến quả với mặt lá ở hai mức gần. Phép đo quả thực hiện ở tư thế tĩnh và loại trừ cuống quả. Lệnh tạo Blender đóng gói ảnh và mở lại từng tệp để kiểm tra.
