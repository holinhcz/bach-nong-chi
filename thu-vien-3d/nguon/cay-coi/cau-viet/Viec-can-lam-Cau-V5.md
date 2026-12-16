# Cau Việt V5

[Ba mức chi tiết](Cau-V5-high.jpg) · [Tán và buồng quả](Cau-V5-leaf.jpg) · [Bẹ và gốc](Cau-V5-detail.jpg) · [Rễ qua từng mức](Cau-V5-root.jpg) · [Sân làng](San-lang-Cau-V5.glb)

Lá chét bám trực tiếp vào các đoạn của sống tàu. Bản chi tiết có nếp gấp, gân dọc, cạnh lá sờn và xơ trên tàu khô. LOD 1 giữ từng lá và điểm gắn. LOD 2 dùng các dải cong có khe trong suốt tách cặp lá. Cả ba mức đều giữ rễ và cỏ. Hai buồng quả có 79 quả ở mức gần và trung bình, 60 quả ở mức xa.

| Mẫu | Lá chét mỗi mức 0 và 1 | Cụm lá ở mức 2 | Tam giác LOD 0 | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|---:|
| Cau non | 448 | 224 | 34.246 | 9.874 | 3.184 |
| Cau trưởng thành | 704 | 352 | 54.918 | 14.530 | 4.564 |
| Cau sai quả | 660 | 330 | 71.994 | 23.388 | 8.078 |
| Cau già | 601 | 302 | 51.760 | 13.402 | 4.068 |
| Cau mọc cụm | 1.540 | 770 | 126.842 | 33.630 | 10.468 |

## Đã kiểm tra

- verify.py kiểm tra lưới 15 GLB, vòng nối thân với bẹ, giao nhau giữa lá chét và sống tàu, tàu với bẹ, quả với cuống, rễ với thân và mặt đất phẳng. Không tính đọt giữa hay sợi xơ là lá chét.
- separate.py lưu và mở lại năm tệp Blender. yard_test.py nhập lại cảnh bảy vị trí trồng.
- measure.cjs so số điểm ảnh lá trong khung 768 × 690 ở góc nhìn xuống khoảng 49° và bốn hướng xoay. So với LOD 0, độ phủ lá sau khi làm tròn đạt 100–101% ở LOD 1 và 99–103% ở LOD 2. Phép đo này không đánh giá độ khớp từng mép lá.

## Khi tích hợp vào game

- Thử chuyển mức ở nhiều độ cao và góc nắng, xem khe lá có rung khi thu nhỏ và kiểm tra bóng lá trên máy thật.
- Kiểm tra gốc trên sườn dốc, tỉ lệ buồng cau so với nhà và quân. Cây đang ở dạng tĩnh, chưa có chuyển động gió hay va chạm riêng.
- Đo thời gian khung hình trong Unity với nhiều cụm cau và 100 quân. Ưu tiên LOD 2 ở xa. Kiểm tra riêng chi phí vẽ các lớp lá chồng nhau.
