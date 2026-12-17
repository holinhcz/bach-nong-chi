# Liễu Việt V4

Cổ cành dùng chung cạnh và đỉnh với cành mẹ. Thân, 37 cành khung, 15 chồi đỉnh và 287 nhánh cấp hai của cả bộ đều dùng cách dựng này. Ở LOD 0 và 1, thêm 920 nhánh rủ. LOD 2 neo các dải tán vào đường tâm của nhánh đã hoàn thiện.

## Kiểm tra

- verify_lieu.py đọc lại GLB, kiểm tra cạnh, hướng mặt, liên thông, diện tích tam giác và cuống lá trên nhánh.
- contacts.py kiểm tra các rễ, ghi số cặp tam giác gỗ không kề nhau có giao nhau. Tán dày vẫn có nhánh cắt nhau, nhất là ở nhánh tăm và những chạc hẹp. Lưới khép kín không đảm bảo loại hết giao cắt.
- Trình xem có thể tắt riêng nhánh rủ ở hai mức gần. Khi tắt, phần mềm đậy tạm các mặt cắt.
- Ảnh Lieu-V4-chac.jpg so sánh các chạc V3 và V4 tại cùng vị trí máy ảnh.

## Độ phủ lá

Số pixel lá ở góc dàn trận nghiêng 51 độ, khung 160 × 160 pixel. Giữ khung LOD 0, ẩn toàn bộ phần gỗ và nền. Mức chênh thay đổi theo hướng nhìn.

| Dáng | LOD 0 | LOD 1 | LOD 2 |
|---|---:|---:|---:|
| Non | 5111 | 4980 | 4943 |
| Rủ | 7135 | 7053 | 6964 |
| Bến nước | 5628 | 5482 | 5377 |

## Khi tích hợp

Đo khung hình với 100 quân trong Unity, chọn ngưỡng chuyển LOD theo đường kính tán trên màn hình. Hai mẫu trưởng thành ở LOD 0 vượt 200 nghìn tam giác. Kiểm tra quân ở dưới tán, độ chìm của rễ trên nền dốc và điểm neo nhánh khi thêm gió.
