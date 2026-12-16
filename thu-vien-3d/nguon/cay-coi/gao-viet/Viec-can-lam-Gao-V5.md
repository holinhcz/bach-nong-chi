# Gạo Việt V5 · Hai mức chi tiết dùng trong game

[Đối chiếu V4 và V5](Gao-V5-doi-chieu.jpg) · [Góc dàn trận](Gao-V5-LOD.jpg) · [Góc ngang](Gao-V5-ngang.jpg) · [Cận lá và hoa](Gao-V5-can.jpg) · [Cảnh bến nước](Ben-gao-V5.glb)

| Mẫu | Chi tiết | LOD 1 | LOD 2 | Lá kép | Hoa trên cành | Nụ |
|---|---:|---:|---:|---:|---:|---:|
| Non | 55 430 | 12 608 | 2 663 | 269 | 0 | 0 |
| Trưởng thành | 313 176 | 59 604 | 10 939 | 2 061 | 0 | 0 |
| Tháng ba | 672 214 | 50 880 | 12 000 | 0 | 550 | 56 |
| Cổ thụ | 374 708 | 71 836 | 12 992 | 2 464 | 0 | 0 |
| Linh thiêng | 254 992 | 31 042 | 6 952 | 259 | 151 | 21 |

Ba cột đầu là số tam giác. Số vị trí lá kép, hoa trên cành và nụ giống nhau ở cả ba mức.

- Bản Chi tiết và Blender giữ nguyên từ V4.
- LOD 1 giữ cuống, năm phiến uốn riêng và hai kiểu mép lá. Có gân chính, gân phụ và nhánh nhỏ. Hoa năm cánh có tám nhị phân bố tròn.
- LOD 2 dùng bốn mẫu cụm lá chân vịt. Mỗi cụm có hai tam giác gấp nhẹ quanh điểm nối cuống. Mỗi hoa dùng năm mảnh chung tâm. Nhị gom thành phần giữa màu vàng. Ẩn cỏ, gai và cánh rụng ở tầm xa.
- Hai mức dùng màu đỉnh và vật liệu hai mặt cắt viền ở ngưỡng 0,32. Trình xem áp cùng ngưỡng lên bóng. Chuyển mức trên cùng cây giữ nguyên khung nhìn.
- Kiểm tra trong Blender ở trạng thái tĩnh và năm tư thế gió. Ở LOD 1, kiểm tra điểm nối và lấy mẫu phần hiện rõ khi các phiến giao nhau giữa các lá kép. Các mặt mang cụm lá ở LOD 2 có thể chồng lên nhau theo thiết kế. Phóng sát sẽ thấy khác biệt so với bản Chi tiết.

## Khi tích hợp vào game

Đo hiệu năng trên bản đồ có rừng và 100 quân. LOD 1 của cây cổ thụ tăng số tam giác so với V4 vì giữ lại lá và cuống. LOD 2 giảm số tam giác ở cả năm cây. Chọn ngưỡng chuyển theo kích thước trên màn hình, kiểm tra bóng và độ phủ của lá khi thu nhỏ. Chuyển gió từ WebGL sang vật liệu Unity và đặt lại rễ, hoa rụng theo độ dốc.
