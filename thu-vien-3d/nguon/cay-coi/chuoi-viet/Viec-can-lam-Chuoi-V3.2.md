# Chuối Việt V3.2

[Năm mẫu](Chuoi-Viet-V3.2.jpg) · [Từ trên cao](Chuoi-V3.2-LOD.jpg) · [Hoa và quả](Chuoi-V3.2-hoa.jpg) · [Gân lá](Chuoi-V3.2-la.jpg) · [Gốc và bẹ](Chuoi-V3.2-goc.jpg) · [Vườn chuối](Vuon-chuoi-V3.2.glb)

Cả ba mức giữ 97 quả trên 8 nải của cây trĩu buồng và 75 quả trên 6 nải của bụi mẹ con. Các quả khác nhau về chiều dài, độ cong, gờ vỏ và độ chín. Vết hoa khô, lá bắc, hoa con, nhị và đoạn loe ở cuống có hình khối ở mọi mức.

Độ cong dọc của cả 62 gân chính và cuống lá ở từng mức chi tiết trùng với V3. Phiến mở ngang sang hai bên, giảm độ quặp, giảm gợn sóng ở mép và độ rũ cục bộ của các dải rách. Số tam giác không đổi. Góc mở mặc định theo V3.

Lá có mép khô, vết rách và đốm theo tuổi lá. Bản gần và trung có thêm sợi ở mép rách. Vân lá và thớ bẹ dùng ảnh nhúng 1024, 512 và 256 pixel mỗi chiều. Cả ba mức giữ rễ nông, mầm, cỏ và lá mục. Vườn thử dùng tám cây hoặc bụi ở mức trung và dùng chung một ảnh vân.

| Mẫu | LOD 0 | LOD 1 | LOD 2 |
|---|---:|---:|---:|
| Non | 39.768 | 12.124 | 3.796 |
| Trưởng thành | 75.120 | 22.798 | 7.002 |
| Trổ hoa | 92.626 | 27.398 | 8.552 |
| Trĩu buồng | 118.408 | 36.757 | 13.115 |
| Bụi mẹ con | 169.128 | 56.829 | 18.929 |

Bảng ghi số tam giác mỗi mô hình. Kiểm tra hình học bằng Blender trên 15 GLB. Mọi quả chạm cuống, đầu hoa khô chạm quả, các quả khác nhau không giao nhau. Đã kiểm tra tiếp xúc cuống buồng với bắp và thân, cuống lá với thân, bẹ khô với thân và lá mục với mặt đất phẳng. Các mảnh lưới có thể chồng lên nhau ở mối nối để chỉnh riêng trong Blender.

Từ bốn hướng nhìn xuống 51°, diện tích phiến lá chiếu lên màn hình đạt khoảng 99,4–99,8% ở mức trung và 98,0–99,7% ở mức xa so với mức gần. Xem chi tiết trong measure.py. Phép đo này không đánh giá tốc độ khung hình.

## Việc còn lại trong game

- Mô hình nặng hơn V2 do giữ từng quả ở xa. Đo thời gian khung hình và số lượt vẽ với nhiều bụi, địa hình dốc và 100 quân trước khi chọn ngưỡng LOD.
- Thử chọn quân dưới tán, kiểm tra rễ, mầm và lá rụng sát đất khi đổi độ dốc.
- Cây hiện đứng yên. Khi thêm gió, giữ gốc và bẹ ổn định, kiểm tra mép rách và buồng ở tư thế uốn lớn nhất.
