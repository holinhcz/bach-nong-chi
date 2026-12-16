# Thông Việt V3

[Góc dàn trận](Thong-V3-high.jpg) · [Lá kim](Thong-V3-leaf.jpg) · [Cành và đọt](Thong-V3-bare.jpg) · [Gốc và rễ](Thong-V3-root.jpg) · [Đồi thông 3D](Doi-thong-V3.glb)

## Chi tiết đã sửa

- LOD 0 và 1 giữ ba lá kim mỗi bó. LOD 2 giữ hai lá mảnh cùng chân bó. Chồi non có màu sáng hơn, lá già chuyển dần sang vàng nâu. Lá có vệt dọc, độ cong và góc xòe khác nhau.
- Chỗ cành tỏa từ thân và vai rễ loe dần. Vỏ có vảy, khe tối và vết sẹo. Thông cổ thụ có đầu cành gãy. Thân kép liền lưới ở chạc chữ Y. Cành và rễ là các lưới riêng giao với thân để tiện chỉnh.
- Cả ba mức đều giữ chồi, cỏ, lá rụng và các nón ở cây đã trưởng thành. Mỗi mức có 83 nón trên cây và 11 nón rụng tính trên cả bộ. Cây non chưa có nón.

## Kiểm tra

Kiểm tra giao nhau bằng Blender trên 15 GLB. Cả 92.394 lá ở mỗi mức 0 và 1 cùng 61.596 lá ở mức 2 đều chạm cành. Đã kiểm tra 170 cành chính, 693 cành nhỏ, 1.755 nhánh mang lá, 761 chồi và 33 rễ chính ở mỗi mức. Không có vảy nón trên cây bị rời hay thân nón trên cây xuyên nhau. Phép thử giao nhau không đánh giá độ mượt của bề mặt.

Đo riêng lá ở khung hình 768 × 690, nhìn xuống khoảng 49°, bốn hướng mỗi mẫu. So với LOD 0, diện tích lá chiếu lên màn hình đạt 99,85–100,34% ở LOD 1 và 98,40–100,60% ở LOD 2. Lệnh node mask.cjs in ra hai số mỗi hướng. Số đầu là diện tích tương đối theo %, số sau là phần giao trên phần hợp theo %. Độ phủ tương đương vẫn có thể đi cùng thay đổi vị trí từng lá.

| Mẫu | LOD 0 | LOD 1 | LOD 2 |
|---|---:|---:|---:|
| Non | 74.777 | 38.830 | 17.958 |
| Trưởng thành | 124.334 | 64.269 | 30.529 |
| Đón gió | 111.419 | 56.944 | 26.354 |
| Cổ thụ | 111.131 | 56.607 | 26.362 |
| Song đôi | 142.728 | 73.511 | 35.320 |

## Việc còn lại khi tích hợp vào Unity

- Số tam giác ở bảng trên tăng so với V2, nhất là tầm xa. Đo thời gian CPU, GPU và số lượt vẽ trên cảnh rừng với 100 quân. Thử dùng chung lưới cho cây cùng mẫu và thêm mức tối giản cho nền xa nếu cần.
- Kiểm tra nhấp nháy khi kéo bản đồ, thử chuyển LOD theo kích thước cây trên màn hình. Kiểm tra chọn quân dưới tán, vùng cản của cây nghiêng và cây hai thân.
- Thử trên địa hình dốc ngoài cảnh đồi mẫu. Kiểm tra rễ bám đất, cỏ và nón rụng khi đổi độ dốc. Cây hiện đứng yên. Khi thêm gió, giữ gốc cố định và cho chồi, nón chuyển động theo cành.
