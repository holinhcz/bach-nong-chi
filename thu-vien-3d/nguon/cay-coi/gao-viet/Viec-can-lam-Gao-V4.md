# Gạo Việt V4

## Thay đổi

- Tách năm lá chét, chỉnh độ rủ, gân, cuống và sắc độ hai mặt. Giữ Gạo tháng ba trụi lá ở mùa hoa.
- Làm dày cánh, uốn mép, đổi độ mở và sắc đỏ. Bổ sung đài, nụ, nhị có bao phấn, vòi nhụy và cánh rụng. Đặt cuống ở phía sau đài.
- Chỉnh tiếp giáp bạnh rễ với thân và chạc cành. Bổ sung gió nhẹ tùy chọn trong trình xem.
- [Đối chiếu](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/gao-viet/Gao-V4-doi-chieu.jpg) · [Toàn cây](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/gao-viet/Gao-Viet-V4.jpg) · [Lá](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/gao-viet/Gao-V4-la.jpg) · [Hoa](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/gao-viet/Gao-V4-hoa.jpg) · [Gốc](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/gao-viet/Gao-V4-goc.jpg) · [Ba cự ly](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/gao-viet/Gao-V4-LOD.jpg) · [Bến gạo](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/gao-viet/Ben-gao-V4.glb)

## Số tam giác theo cự ly

| Mẫu | Gần | Trung | Xa |
|---|---:|---:|---:|
| Non | 55 430 | 10 932 | 3 659 |
| Trưởng thành | 313 176 | 46 014 | 14 320 |
| Tháng ba | 672 214 | 73 704 | 18 370 |
| Cổ thụ | 374 708 | 55 470 | 15 881 |
| Linh thiêng | 254 992 | 35 904 | 9 934 |

## Đã kiểm tra

Cả 15 GLB tĩnh qua kiểm tra trong Blender. Không phát hiện giao cắt giữa các lá chét ngoài phần chung ở cuống, giữa các cánh hoa hoặc giữa cánh hoa và thân, cành, nhánh. Nhóm rễ và nhóm cành đều tiếp xúc với thân. Ở mức gần có tổng cộng 5 053 lá kép, 701 hoa trên cành và 77 nụ.

## Khi ghép vào game

- Đo thời gian khung hình trên bản đồ có rừng và khoảng 100 quân. Chọn khoảng chuyển mức chi tiết theo kích thước trên màn hình. Nếu cần, giảm thêm số tam giác ở tán xa và dùng GPU instancing.
- Kiểm tra lại bóng đổ, màu hai mặt và độ rung khi chuyển vật liệu sang Unity. Gió nhẹ hiện chạy trong trình xem WebGL. Đã kiểm tra hình học ở tư thế tĩnh và 5 thời điểm có gió trên cả 15 mô hình.
- Áp sát rễ và cánh rụng theo cao độ tại vị trí đặt cây trên địa hình dốc.
