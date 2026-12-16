# Thông Việt V3.2

[Góc dàn trận](Thong-V3.2-high.jpg) · [Lá kim](Thong-V3.2-leaf.jpg) · [Cành và đọt](Thong-V3.2-bare.jpg) · [Gốc và rễ](Thong-V3.2-root.jpg) · [Đồi thông 3D](Doi-thong-V3.2.glb)

## Soi chồi
Chọn Soi chồi để xem lớp vảy xoắn và đọt xanh mọc từ đầu cành, sau đó chuyển mức chi tiết hoặc xoay. Chồi của thông là chồi sinh trưởng. Mỗi chồi có 60 vảy và 41 lá non ở LOD 0, 40 vảy và 21 lá non ở LOD 1, 18 vảy và 9 lá non ở LOD 2. Các đầu cành dùng chung một lưới Candles trong từng tệp GLB. Nút Soi chồi chỉ đổi góc máy. Kiểm tra tiếp xúc từng vảy và lá non với lõi, cùng 761 điểm nối chồi với nhánh ở mỗi mức bằng inspect_geo.py.

Dựng lại cảnh đồi 7 cây bằng hill.py sau khi giải nén bộ cây. Cảnh GLB được lưu riêng trên GitHub để giữ gói tải dưới 100 MiB.

## Chi tiết đã sửa

- LOD 0 và 1 giữ ba lá kim mỗi bó. LOD 2 giữ hai lá mảnh cùng chân bó. Chồi non có màu sáng hơn, lá già chuyển dần sang vàng nâu. Lá có vệt dọc, độ cong và góc xòe khác nhau.
- Chỗ cành tỏa từ thân và vai rễ loe dần. Vỏ có vảy, khe tối và vết sẹo. Thông cổ thụ có đầu cành gãy. Thân kép liền lưới ở chạc chữ Y. Cành và rễ là các lưới riêng giao với thân để tiện chỉnh.
- Cả ba mức đều giữ chồi, cỏ, lá rụng và các nón ở cây đã trưởng thành. Mỗi mức có 83 nón trên cây và 11 nón rụng tính trên cả bộ. Cây non chưa có nón.

## Kiểm tra

Kiểm tra giao nhau bằng Blender trên 15 GLB. Cả 92.394 lá ở mỗi mức 0 và 1 cùng 61.596 lá ở mức 2 đều chạm cành. Đã kiểm tra 170 cành chính, 693 cành nhỏ, 1.755 nhánh mang lá, 761 chồi và 33 rễ chính ở mỗi mức. Không có vảy nón trên cây bị rời hay thân nón trên cây xuyên nhau. Phép thử giao nhau không đánh giá độ mượt của bề mặt.

Bảng dưới tính số tam giác sau khi nhân lưới chồi theo số đầu cành. Dùng node mask.cjs để so diện tích tán ở bốn góc. Số đầu là diện tích tương đối theo %, số sau là phần giao trên phần hợp theo %.

| Mẫu | LOD 0 | LOD 1 | LOD 2 |
|---|---:|---:|---:|
| Non | 545.075 | 141.418 | 40.000 |
| Trưởng thành | 909.686 | 235.581 | 67.337 |
| Đón gió | 778.055 | 202.360 | 57.598 |
| Cổ thụ | 745.805 | 195.051 | 56.108 |
| Song đôi | 1.060.494 | 273.707 | 78.334 |

## Việc còn lại khi tích hợp vào Unity

- Số tam giác ở bảng trên tăng so với V3.1, nhất là tầm xa. Đo thời gian CPU, GPU và số lượt vẽ trên cảnh rừng với 100 quân. Thử dùng chung lưới cho cây cùng mẫu và thêm mức tối giản cho nền xa nếu cần.
- Kiểm tra nhấp nháy khi kéo bản đồ, thử chuyển LOD theo kích thước cây trên màn hình. Kiểm tra chọn quân dưới tán, vùng cản của cây nghiêng và cây hai thân.
- Thử trên địa hình dốc ngoài cảnh đồi mẫu. Kiểm tra rễ bám đất, cỏ và nón rụng khi đổi độ dốc. Cây hiện đứng yên. Khi thêm gió, giữ gốc cố định và cho chồi, nón chuyển động theo cành.
