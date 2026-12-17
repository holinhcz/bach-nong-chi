# Bàng Việt V1

[Ba dáng cây](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Bang-Viet-V1.jpg) · [Bốn góc xoay](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Bang-V1-bon-goc.jpg) · [Cành và gốc](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Bang-V1-chi-tiet.jpg) · [So sánh LOD](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Bang-V1-LOD.jpg) · [Hàng bàng](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/bang-viet/Hang-bang-V1.jpg)

| Mẫu | Tam giác ở mức chi tiết | LOD 1 | LOD 2 |
|---|---:|---:|---:|
| Bàng non | 24.835 | 7.025 | 2.799 |
| Bàng trưởng thành | 119.795 | 34.654 | 11.327 |
| Bàng cổ thụ mùa thay lá | 118.705 | 35.748 | 12.886 |

Lá bản rộng tụ ở đầu cành. Kích thước lá đã được tăng để nhìn rõ khi thu nhỏ. Mức xa nhất bỏ quả, cỏ và lá rụng. [Mã kiểm tra](verify_bang.py) kiểm tra lưới, số cụm lá và điểm nối giữa lá với phần gỗ ở cả ba mức. Các lá trong cùng cụm có thể giao nhau.

## Khi đưa vào trận

- Đo thời gian dựng khung hình khi có 100 quân và nhiều cây cùng hiện. Dùng chung lưới cho các cây lặp lại, thử giảm thêm LOD 2 nếu cần.
- Đặt ngưỡng đổi LOD theo kích thước tán trên màn hình. Kiểm tra độ dày tán khi chuyển mức và khi có quân đi dưới bóng cây.
- Kiểm tra rễ và lá rụng trên địa hình dốc. Tách vùng cản đường quanh gốc khỏi phần tán nhô ra.
- Cây hiện đứng yên. Khi thêm gió, giữ gốc lá bám vào cành và chỉ cho mép lá rung nhẹ.
