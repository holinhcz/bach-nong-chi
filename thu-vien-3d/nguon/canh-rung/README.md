# Cành cây rụng V2

[Mở trong Thảm nền rừng](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=canh-rung-moi-gay&v=cr2)

| Mã tệp | Dáng | Chi tiết |
| --- | --- | --- |
| canh-rung-moi-gay | Cành mới gãy | Lõi sáng và dăm xé dọc thớ, vỏ nứt và mắt cành |
| canh-rung-kho-cong | Cành khô cong | Thân đổi hướng, mép vỏ bong, cành con gãy cụt |
| canh-rung-chac-nhanh | Cành chạc nhiều nhánh | Nhiều cấp nhánh, gốc phình và chồi nhỏ |
| canh-rung-muc-reu | Cành mục bám rêu | Hốc mục lệch tâm, rêu thấp và nấm tai có mặt dưới |
| canh-rung-cum-vun | Cụm cành vụn | Bảy cành xếp chéo, năm cành ngắn và chín mảnh vỏ hoặc gỗ chẻ |

## Thay đổi ở V2

- Mắt cành lõm vào thân và có gờ vỏ. Cổ nhánh làm nở bề mặt cành mẹ, nhận màu và một phần vân vỏ ở vùng tiếp giáp.
- Đầu gãy mới có vùng chịu nén, dăm dài và cụm thớ nhỏ. Mặt gỗ mục lõm sâu, sẫm ở đáy. Lớp rêu mọc thành mảng và nấm mọc thành tầng.
- Mảnh vụn được thử dịch chuyển tới khoảng trống gần vị trí rơi, sau đó tính góc và độ cao kê lên lớp trước.

Tệp dùng mét, đặt gốc ở mặt đất. Xoay mảng quanh trục đứng để ghép cùng lá rụng. Với nền dốc, chỉnh góc và cao độ theo địa hình. Mỗi cành lớn có một mặt tựa lấy từ bao lồi. Cụm vụn dựa trên độ cao tại các điểm lấy mẫu trên tam giác, có thể còn giao nhẹ giữa các mảnh. Các nhánh con, dăm và cuống nhỏ giao với thân tại chỗ bám. Lưới dùng để ghép cảnh, không phải khối đặc để in 3D.

## Dựng lại

Cần Python, NumPy, SciPy, Pillow và Blender 4.3.2. Chạy từ thư mục này. Ảnh nguồn dùng chung nằm trong [thư mục vật liệu gỗ mục](../cay-coi/go-muc/surfaces). [Bark Brown 02](https://polyhaven.com/a/bark_brown_02) và [Rough Wood](https://polyhaven.com/a/rough_wood) do Rob Tuytel thực hiện, [giấy phép CC0](https://polyhaven.com/license). Hình học và các biến thể vỏ, vòng gỗ, đốm bề mặt được tạo bằng mã.

```sh
python3 -B atlas.py
python3 -B build.py
blender -b --factory-startup --python-exit-code 1 -P blender.py
python3 -B register.py
```

Các lệnh ghi lại tệp cùng tên. Blender mở lại từng tệp, kiểm tra vị trí đỉnh, số tam giác, màu, UV và ba ảnh vật liệu nhúng. Trình xem dùng GLB, thước theo mức phóng và ảnh chụp WebGL. Độ sáng, màu vỏ và bóng có thể khác trong Blender. Trên GitHub Pages, trình xem tải tệp từ nhánh main, tách khỏi gói triển khai.
