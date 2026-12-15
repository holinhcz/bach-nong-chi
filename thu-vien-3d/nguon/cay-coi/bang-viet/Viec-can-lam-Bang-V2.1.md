# Bàng Việt V2.1

[Đối chiếu V1, V2 và V2.1](Bang-V2.1-doi-chieu.jpg) · [Ba dáng cây](Bang-Viet-V2.1.jpg) · [Bốn góc xoay](Bang-V2.1-bon-goc.jpg) · [Cành và gốc](Bang-V2.1-chi-tiet.jpg) · [So sánh LOD](Bang-V2.1-LOD.jpg) · [Hàng bàng](Hang-bang-V2.1.jpg)

## Dáng lá

Cuống và chồi thấp hơn, phiến rộng, có gân giữa liên tục và đầu tròn. Lá ngoài rìa tán rủ hơn lá trong. Chồi non còn hơi nhô lên. V2.1 giữ bảng màu, thân, cành khung, rễ, quả và lớp phủ mặt đất của V2.

Góc dưới đây đo từ chân cuống đến đầu lá so với mặt phẳng ngang trên GLB chi tiết. Góc âm là lá chúc xuống. Tỷ lệ tính trên toàn bộ lá còn trên cây, kể cả lá non.

| Mẫu | Góc trung vị V2 | Góc trung vị V2.1 | Lá ngẩng trên 20° ở V2 | Lá ngẩng trên 20° ở V2.1 |
|---|---:|---:|---:|---:|
| Bàng non | +5,8° | −2,9° | 29,67% | 13,83% |
| Bàng trưởng thành | +2,7° | −4,5° | 29,50% | 11,96% |
| Bàng cổ thụ | +1,2° | −6,0° | 27,18% | 9,35% |

## Chi phí hình học

| Mẫu | Tam giác ở mức chi tiết | LOD 1 | LOD 2 |
|---|---:|---:|---:|
| Bàng non | 25.870 | 6.301 | 2.184 |
| Bàng trưởng thành | 86.886 | 23.132 | 5.485 |
| Bàng cổ thụ | 82.787 | 22.696 | 5.857 |

Bản gần tăng từ 17 lên 21 tam giác cho mỗi phiến để gân và đầu lá chuyển tiếp mềm. Hai mức xa giữ số tam giác của V2. [Mã kiểm tra](verify_bang.py) đo góc ở bản gần và kiểm tra điểm nối lá với cành ở cả 9 GLB. Cảnh [hàng bàng](Hang-bang-V2.1.glb) dùng 6 cây LOD 1.

## Khi đưa vào trận

- Đo thời gian dựng khung hình khi có 100 quân và nhiều cây. Dùng chung lưới cho các cây lặp lại.
- Chọn khoảng chuyển LOD theo kích thước tán trên màn hình. Kiểm tra chỗ tán có thể đổi mật độ khi thu phóng và tầm nhìn của quân dưới tán.
- Kiểm tra rễ, quả và lá rụng trên địa hình dốc. Đặt vùng cản đường theo gốc.
- Cây hiện đứng yên. Khi thêm gió, giữ gốc lá bám vào cành và chỉ cho mép lá rung nhẹ.
