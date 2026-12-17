# Lim xanh đại thụ V2.1

> [Hướng dẫn cho bản hiện tại](../TAN-LA-V3.md). Các số liệu và ảnh bên dưới thuộc bản trước.

*Erythrophleum fordii* · [Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=lim-than-tru&v=lim-21) · [Rừng thử 90 cây](https://holinhcz.github.io/bach-nong-chi/lim-xanh-360/rung.html?v=lim-21)

![Lim xanh đại thụ với ba dáng](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/lim-xanh/Lim-xanh-V2.1.jpg)

Ba cây đều ở giai đoạn trưởng thành. Chiều cao tính từ mặt đất đến đỉnh tán ở bản chi tiết. Ba cột cuối là số tam giác của từng tệp GLB.

| Dáng | Cao | Chùm quả | Quả | Chi tiết | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|---:|---:|
| [Thân trụ](https://holinhcz.github.io/bach-nong-chi/lim-xanh-360/?mon=lim-than-tru&v=lim-21) | 37,2 m | 21 | 51 | 315.943 | 42.915 | 6.264 |
| [Tán ô](https://holinhcz.github.io/bach-nong-chi/lim-xanh-360/?mon=lim-tan-o&v=lim-21) | 27,9 m | 37 | 91 | 327.873 | 45.898 | 6.240 |
| [Song thân](https://holinhcz.github.io/bach-nong-chi/lim-xanh-360/?mon=lim-song-than&v=lim-21) | 34,0 m | 38 | 97 | 429.001 | 57.383 | 7.838 |

## Điểm mới của V2.1

- Thân trụ có cành thấp lệch trục và tán chia tầng. Tán ô lộ rõ cành đỡ phía dưới vòm. Ở V2.1, các cành phía trong của song thân vươn chéo ở nhiều độ cao. Hai ngọn cùng tạo một vòm lá liên tục. Thân trụ và tán ô giữ nguyên mô hình V2.
- Bạnh rễ nhô cao thấp khác nhau. Thân có rãnh, sẹo cành và mấu gãy. Cỏ mọc xen các cụm lá khô quanh chân cây.
- Chiều dài trung vị của trục lá kép giảm từ 98,7 xuống 76,3 cm. Quả có hai gờ dọc và 4–5 khoang hạt, chiều dài trung vị giảm từ 50,4 xuống 37,9 cm.

## Xem và bố trí

- Thân trụ có đoạn thân dài dưới tán, dùng làm cây vượt tầng giữa rừng. Tán ô có gốc bè và vòm rộng, hợp với bìa rừng hay khoảng trống lớn. Với song thân, chọn góc nhìn thấy rõ chạc chữ Y bên dưới tán chung.
- Kéo để xoay, dùng hai ngón để phóng hoặc di chuyển. Trên máy tính dùng con lăn và giữ Shift khi kéo. Trong bảng tùy chỉnh, chọn Gốc, Chạc hoặc Quả để xem gần. Chọn Toàn cây để trở lại. Có thể ẩn lá, quả, rễ nhỏ, cỏ và lá rụng.
- Mở tệp Blender trong `thu-vien-3d/tep` bằng Material Preview. Mỗi cây có chín đối tượng gồm thân liền với bạnh rễ và chạc chính, rễ nhỏ, cành khung, cành nhỏ, cuống lá, lá, quả, cỏ và lá rụng. Gốc tọa độ ở chân cây. Đơn vị là mét. Một phần rễ nằm dưới đất.
- Giải nén gói vào thư mục riêng. Từ thư mục chứa `lim-xanh-360`, chạy `python3 -m http.server 3000 --bind 127.0.0.1` và mở [trình xem](http://127.0.0.1:3000/lim-xanh-360/).

## Tích hợp vào game

Lá kép lông chim hai lần có ba đôi nhánh lá. LOD 0 dùng cuống riêng và sáu mặt cong có họa tiết lá chét cắt alpha. LOD 1 gộp mỗi lá kép thành một mặt phẳng. Hai mức này giữ quả đậu dẹt ở các đầu cành thoáng. Lá và quả được phóng đại để thấy rõ hơn khi nhìn từ trên cao.

LOD 2 dùng các cụm lá đan chéo và lược bỏ quả, cỏ, lá rụng và rễ phụ. Giữ màu đỉnh, UV, vật liệu hai mặt và alpha MASK ngưỡng 0,32. GLB tĩnh dùng trục Y hướng lên. Gió là hiệu ứng trong trình xem WebGL.

![Cảnh thử 90 cây lim xanh](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/lim-xanh/Rung-lim-xanh-V2.1.jpg)

Cảnh thử dùng 30 cây mỗi dáng, tổng 610.260 tam giác ở mức xa. Các cây cùng dáng dùng chung lưới và cả rừng dùng chung một bản đồ họa tiết. Khi tích hợp cần đo tốc độ khung hình, bộ nhớ và khả năng che khuất nhân vật trên máy đích.

Trong rừng thử, thân trụ được ưu tiên gần lối đi. Chọn **Góc dàn trận 56°** rồi bật và tắt **Tán lá** để so sánh khoảng trống giữa các cây.

## Đo độ che khuất

Với từng cây đứng riêng, lấy 72 điểm cao 1,7 m trên vòng tròn bán kính 6 m quanh gốc. Nhìn xuống 56° từ tám hướng, đếm số lần lá che điểm ở LOD 2 trong 576 lượt. Hai cột cuối so sánh diện tích lá trung bình trên màn hình với LOD 0 của cùng phiên bản.

| Dáng | Điểm bị che V1 | Điểm bị che V2.1 | Chênh diện tích LOD 2 ở V1 | Chênh diện tích LOD 2 ở V2.1 |
|---|---:|---:|---:|---:|
| Thân trụ | 30,7% | 22,0% | +6,7% | −0,1% |
| Tán ô | 81,4% | 54,3% | +6,6% | +0,1% |
| Song thân | 50,0% | 39,4% | +5,7% | −0,4% |

`visibility.cjs` ghi kết quả theo hướng vào `audit/mask*.json` ở thư mục chạy lệnh. Ảnh đo WebGL có kích thước 512 × 512, mỗi mét ứng với 10 pixel. Phép đo chỉ xét lá. Hai tầng chi tiết có thể có diện tích gần bằng nhau nhưng vẫn khác đường viền và khoảng hở khi chuyển cảnh.

## Dựng lại

Dùng Python 3.12 với NumPy, SciPy, Pillow, VTK và Blender 4.3.2 có trong PATH. Ba lệnh cuối cần Playwright và Chromium. Đặt CHROMIUM_PATH nếu cần. Sao lưu chỉnh sửa thủ công trước khi chạy trong thư mục mã nguồn này.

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
node visibility.cjs
```

Mã dáng theo thứ tự bảng, bắt đầu từ 0. Trình kiểm tra đọc lại chín GLB, kiểm tra thuộc tính đỉnh, họa tiết dùng chung, cạnh lưới thân, giao nhau giữa các mặt thân không chung đỉnh, chỗ nối nhánh lá với cuống chính ở mức chi tiết và giao nhau của phiến quả với mặt lá ở hai mức gần. Kiểm tra phiến quả ở tư thế tĩnh và năm thời điểm có gió, loại trừ cuống quả. Lệnh tạo Blender đóng gói ảnh và mở lại từng tệp để kiểm tra.
