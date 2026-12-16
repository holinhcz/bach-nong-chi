# Dừa Việt V9

[Thư viện 5 mẫu](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=dua-sai-qua&v=dua-9) · [Góc dàn trận](Dua-V9-high.jpg) · [Lá và quả](Dua-V9-leaf.jpg) · [Gốc và rễ](Dua-V9-root.jpg) · [Bẹ và cuống](Dua-V9-detail.jpg) · [Bến dừa](Ben-dua-V9.glb)

## Đã kiểm tra

- Mỗi LOD có 6.140 lá chét trên 110 tàu. Dùng BVH của Blender kiểm tra giao bề mặt giữa từng lá chét với sống tàu và từng sống tàu với bẹ. Không có trường hợp hở. Hai đọt chưa mở trên mỗi thân và đầu phiến liền của cây non được tính riêng.
- Từ bốn hướng ở góc nhìn xuống khoảng 49°, độ phủ ảnh của lớp lá tại LOD 1 và 2 bằng khoảng 98–99% LOD 0 sau khi làm tròn. Mỗi ảnh dùng cùng khung nhìn 768 × 690 cho cả ba LOD. Các phiến giữ nếp gấp ở LOD 1, giảm còn sáu tam giác ở LOD 2. Cả ba mức có vân màu và bản đồ pháp tuyến.
- Dừa sai quả có 4 buồng, mỗi buồng 9 trái. Mẫu trưởng thành và mọc cụm mỗi mẫu có 10 trái. Kiểm tra cả ba LOD cho thấy cả 168 lượt quả đều chạm cuống, không xuyên quả khác, thân, bẹ, sống tàu hay lá. Rễ và quả rụng đều chạm mặt đất trên nền phẳng.
- Năm tệp Blender dựng từ LOD 0 đã mở lại và kiểm tra 3 ảnh đóng gói trong từng tệp.

| Mẫu | Lá chét mỗi LOD | Tam giác LOD 0 | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|
| Non | 461 | 65.448 | 9.550 | 4.990 |
| Trưởng thành | 1.377 | 190.454 | 26.262 | 13.570 |
| Sai quả | 1.467 | 219.972 | 34.296 | 17.828 |
| Già | 1.194 | 162.644 | 21.610 | 10.968 |
| Mọc cụm | 1.641 | 232.734 | 35.320 | 18.618 |

## Khi đưa vào bản đồ

- [ ] Đo thời gian khung hình, bộ nhớ, bóng lá và hiệu quả vẽ theo nhóm trong trận có 100 quân. LOD 1 và 2 giữ nhiều hình học hơn trước. Chọn ngưỡng chuyển theo kích thước tán trên màn hình.
- [ ] Căn tỷ lệ với nhà, quân và cau ở Bến Ngọc. Đặt riêng vùng va chạm theo từng thân, thử lối đi giữa các gốc và độ che khuất của tán nghiêng.
- [ ] Kiểm tra rễ, cỏ và quả rụng trên dốc, nhất là bờ nước. Xoay dừa già để ngọn vươn ra sông.
- [ ] Kiểm tra lại giao nhau khi thêm gió. Giữ gốc, bẹ và điểm bám của cuống cố định. Các phép đo V9 dùng cây tĩnh.
