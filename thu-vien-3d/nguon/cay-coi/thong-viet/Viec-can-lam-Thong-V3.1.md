# Thông Việt V3.1

[Góc dàn trận](Thong-V3.1-high.jpg) · [Lá kim](Thong-V3.1-leaf.jpg) · [Cành và đọt](Thong-V3.1-bare.jpg) · [Gốc và rễ](Thong-V3.1-root.jpg) · [Đồi thông 3D](Doi-thong-V3.1.glb)

## Soi chồi
Chọn Soi chồi để xem lớp vảy xoắn và đọt xanh mọc từ đầu cành, sau đó chuyển mức chi tiết hoặc xoay. Chồi của thông là chồi sinh trưởng. Mẫu gần có 19 vảy và 5 lá non trên mỗi chồi. Mẫu trung và xa lần lượt có 13 và 7 vảy, 4 và 3 lá non. Kiểm tra tiếp xúc riêng từng vảy và lá non với lõi cho 761 chồi mỗi mức bằng inspect_geo.py.

Trong cảnh đồi, hoa dại có thân cong và lá nhỏ, đài, nhụy vàng và 8–12 cánh màu kem hoặc vàng. Dựng cảnh riêng bằng hill.py sau khi giải nén bộ cây. Cảnh GLB được lưu riêng trên GitHub để giữ gói tải dưới 100 MiB.

## Chi tiết đã sửa

- LOD 0 và 1 giữ ba lá kim mỗi bó. LOD 2 giữ hai lá mảnh cùng chân bó. Chồi non có màu sáng hơn, lá già chuyển dần sang vàng nâu. Lá có vệt dọc, độ cong và góc xòe khác nhau.
- Chỗ cành tỏa từ thân và vai rễ loe dần. Vỏ có vảy, khe tối và vết sẹo. Thông cổ thụ có đầu cành gãy. Thân kép liền lưới ở chạc chữ Y. Cành và rễ là các lưới riêng giao với thân để tiện chỉnh.
- Cả ba mức đều giữ chồi, cỏ, lá rụng và các nón ở cây đã trưởng thành. Mỗi mức có 83 nón trên cây và 11 nón rụng tính trên cả bộ. Cây non chưa có nón.

## Kiểm tra

Kiểm tra giao nhau bằng Blender trên 15 GLB. Cả 92.394 lá ở mỗi mức 0 và 1 cùng 61.596 lá ở mức 2 đều chạm cành. Đã kiểm tra 170 cành chính, 693 cành nhỏ, 1.755 nhánh mang lá, 761 chồi và 33 rễ chính ở mỗi mức. Không có vảy nón trên cây bị rời hay thân nón trên cây xuyên nhau. Phép thử giao nhau không đánh giá độ mượt của bề mặt.

Đo riêng lá ở khung hình 768 × 690, nhìn xuống khoảng 49°, bốn hướng mỗi mẫu. So với LOD 0, diện tích lá chiếu lên màn hình đạt 99,85–100,34% ở LOD 1 và 98,40–100,60% ở LOD 2. Lệnh node mask.cjs in ra hai số mỗi hướng. Số đầu là diện tích tương đối theo %, số sau là phần giao trên phần hợp theo %. Độ phủ tương đương vẫn có thể đi cùng thay đổi vị trí từng lá.

| Mẫu | LOD 0 | LOD 1 | LOD 2 |
|---|---:|---:|---:|
| Non | 98.261 | 47.482 | 21.460 |
| Trưởng thành | 163.550 | 78.717 | 36.377 |
| Đón gió | 144.707 | 69.208 | 31.318 |
| Cổ thụ | 142.823 | 68.283 | 31.088 |
| Song đôi | 188.556 | 90.395 | 42.154 |

## Việc còn lại khi tích hợp vào Unity

- Số tam giác ở bảng trên tăng so với V2, nhất là tầm xa. Đo thời gian CPU, GPU và số lượt vẽ trên cảnh rừng với 100 quân. Thử dùng chung lưới cho cây cùng mẫu và thêm mức tối giản cho nền xa nếu cần.
- Kiểm tra nhấp nháy khi kéo bản đồ, thử chuyển LOD theo kích thước cây trên màn hình. Kiểm tra chọn quân dưới tán, vùng cản của cây nghiêng và cây hai thân.
- Thử trên địa hình dốc ngoài cảnh đồi mẫu. Kiểm tra rễ bám đất, cỏ và nón rụng khi đổi độ dốc. Cây hiện đứng yên. Khi thêm gió, giữ gốc cố định và cho chồi, nón chuyển động theo cành.
