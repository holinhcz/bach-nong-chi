# Tre Việt V5

[Toàn bộ năm mẫu](Bo-tre-Viet-V5.jpg) · [Lá](Tre-V5-close.jpg) · [Gốc](Tre-V5-root.jpg) · [Ba mức chi tiết](Tre-V5-high.jpg) · [Đối chiếu V4 và V5](Tre-V5-doi-chieu.jpg)

Đã sửa điểm gắn lá vào cành, độ cong phiến, gân và màu lá, mắt đốt, gai móc, bẹ măng và rễ con. LOD 1 dùng cùng điểm gắn và số lá với bản chi tiết. LOD 2 thay từng nhóm lá bằng một cụm cong có mặt nạ alpha, giữ nhánh đỡ và thảm gốc, lược măng nhỏ.

| Mẫu | Lá riêng ở mỗi mức 0 và 1 | Cụm ở mức 2 | Tam giác LOD 0 | LOD 1 | LOD 2 | Độ phủ lá LOD 2 so với LOD 0 |
|---|---:|---:|---:|---:|---:|---:|
| Tre làng | 5.850 | 650 | 172.138 | 36.830 | 5.112 | 98–101% |
| Tre gai | 4.384 | 548 | 143.358 | 32.544 | 5.248 | 98–101% |
| Tre rừng | 6.075 | 675 | 203.804 | 43.042 | 6.074 | 100–102% |
| Tre ven sông | 4.680 | 468 | 132.388 | 29.192 | 3.414 | 97–104% |
| Tre già khô | 450 | 75 | 34.674 | 8.604 | 1.786 | 99–105% |

Đã kiểm tra 15 GLB bằng verify.py, mở lại cả 5 tệp Blender và nhập cảnh 19 bụi. Khoảng cách từ tâm gốc lá hoặc cụm đến bề mặt cành, thân hoặc gai gần nhất dưới 1 cm. LOD 1 và LOD 0 trùng điểm gắn theo từng lá.

measure.cjs chỉ đo số điểm ảnh lá ở khung 768 × 690, góc nhìn xuống khoảng 49°, bốn hướng xoay. LOD 1 đạt 99–100% độ phủ lá so với LOD 0. Các tỉ lệ làm tròn đến phần trăm, không đo độ trùng khít của từng lá.

## Khi đưa lên bản đồ

- Dùng LOD 0 để xem gần. Lưới chi tiết nặng nhất là tre rừng. Đo thời gian khung hình và số lớp lá chồng lên nhau trong Unity với mật độ rừng thực tế trước khi chọn khoảng chuyển LOD.
- Kiểm tra rung viền khi camera lùi xa và độ đổi màu tán khi chuyển sang cụm lá. Lá được phóng nhẹ để dễ đọc ở góc dàn trận.
- Cây đang ở dạng tĩnh. Chưa dựng chuyển động gió hay va chạm cho đơn vị. Kiểm tra độ chìm rễ trên sườn dốc khi có địa hình chính thức.
