# Liễu Việt V3

Ba dáng cây giữ thế đứng của V2. Phiến lá có cuống, gân, hai mặt và mép răng nhỏ. Cổ cành nở theo hướng mọc, rễ tách nhánh và chìm dần xuống nền. Các phần gỗ giao nhau để có thể tắt riêng rễ trong trình xem.

## Kiểm tra độ phủ tán

Đo phần diện tích màn hình do lá che trong khung 160 × 160 pixel. Camera nghiêng khoảng 51° so với mặt đất. Giữ khung của LOD 0, ẩn thân và nền khi đếm điểm ảnh. Mỗi hàng ứng với một góc nhìn cụ thể, không đại diện cho mọi góc.

| Mẫu | LOD 0 | LOD 1 | LOD 2 |
|---|---:|---:|---:|
| Liễu non | 5238 | 5234 | 5150 |
| Liễu rủ | 7150 | 7149 | 6996 |
| Liễu bến nước | 5759 | 5837 | 5522 |

## Khi tích hợp game

- Đặt ngưỡng chuyển LOD theo độ lớn của tán trên màn hình. Kiểm tra đổi góc và chuyển mức trên thiết bị thật vì độ phủ phụ thuộc vào bộ lọc kết cấu và góc máy.
- Đo thời gian khung hình với 100 quân, kiểm tra che khuất và số lớp lá trong suốt. Hai mẫu lớn có hơn 168 nghìn tam giác ở mức chi tiết nhất.
- Căn rễ theo triền dốc và mực nước. Khi thêm gió cần neo cuống và chạc, tăng biên độ về phía ngọn.
