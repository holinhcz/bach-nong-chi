# Bàng Việt V2

[Đối chiếu V1 và V2](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Bang-V2-doi-chieu.jpg) · [Ba dáng cây](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Bang-Viet-V2.jpg) · [Bốn góc xoay](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Bang-V2-bon-goc.jpg) · [Cành và gốc](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Bang-V2-chi-tiet.jpg) · [So sánh LOD](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Bang-V2-LOD.jpg) · [Hàng bàng](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Hang-bang-V2.jpg)

| Mẫu | Tam giác ở mức chi tiết | LOD 1 | LOD 2 | LOD 2 của V1 |
|---|---:|---:|---:|---:|
| Bàng non | 23.470 | 6.301 | 2.184 | 2.799 |
| Bàng trưởng thành | 77.054 | 23.132 | 5.485 | 11.327 |
| Bàng cổ thụ mùa thay lá | 74.619 | 22.696 | 5.857 | 12.886 |

## Thay đổi

- Lá bàng non ngắn hơn khoảng 17% theo kích thước cơ sở. Trên bản chi tiết, cuống nối vào ba vị trí dọc theo mỗi chồi. Cụm lá nằm dưới tán nhận ít ánh sáng hơn.
- Tán trưởng thành lệch về các hướng khác nhau ở mỗi tầng. Cành già lộ rõ hơn ở các khoảng trống giữa tán. Vỏ có rãnh dọc và mắt cành. Quả nhỏ hơn và có gờ bên.
- Bàng cổ thụ giữ lại các mảng lá xanh ô liu, vàng và đỏ gạch. Tán thưa có nhánh trơ, đầu gãy và gốc bè. Rễ hạ thấp dần, cỏ cong và lá khô tụ theo đám.
- Hai mức xa giản lược cuống và chồi. Ở mức xa nhất, cành nhỏ dùng hai dải mặt cắt chéo trong không gian, bỏ quả, cỏ và lá rụng.

[Mã kiểm tra](verify_bang.py) kiểm tra cấu trúc lưới, số điểm mọc lá và độ khớp giữa gốc từng lá với phần gỗ trong 9 GLB. Các lá có thể giao nhau trong tán. Cảnh [hàng bàng](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Hang-bang-V2.glb) đặt sáu cây LOD 1 trên đường đất.

## Khi đưa vào trận

- Đo thời gian dựng khung hình khi có 100 quân và nhiều cây. Dùng chung lưới cho các cây lặp lại.
- Chọn khoảng chuyển LOD theo kích thước tán trên màn hình. Kiểm tra chỗ tán có thể đổi mật độ khi thu phóng và tầm nhìn của quân dưới tán.
- Kiểm tra rễ, quả và lá rụng trên địa hình dốc. Đặt vùng cản đường theo gốc.
- Cây hiện đứng yên. Khi thêm gió, giữ gốc lá bám vào cành và chỉ cho mép lá rung nhẹ.
