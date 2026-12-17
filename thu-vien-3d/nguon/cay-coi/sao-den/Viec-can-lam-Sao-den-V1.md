# Sao đen V1

[Ba dáng](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Sao-den-V1.jpg) · [Lá](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Sao-den-V1-la.jpg) · [Lộc non và quả hai cánh](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Sao-den-V1-qua.jpg) · [Rễ nổi và chạc](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Sao-den-V1-goc.jpg) · [Góc dàn trận](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Sao-den-V1-dan-tran.jpg) · [Rừng 90 cây](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Rung-sao-V1.jpg)

## Đã kiểm tra
- Thân, cổ rễ và chạc chính tạo thành một lưới kín ở cả ba mức. Đã kiểm tra từng cành khung và rễ nổi có tiếp xúc với thân, trực tiếp hoặc qua nhánh khác.
- LOD 0 và LOD 1 có phiến lá và cuống riêng. Kiểm tra vị trí hai đầu từng cuống với phiến và cành nhỏ. Quả được tách thành lớp riêng trên hai cây lớn.
- Ba bản Blender chứa họa tiết đã đóng gói. Cảnh rừng WebGL dùng 30 cây mỗi dáng ở LOD 2.

## Khi ghép vào bản đồ
- Chọn ngưỡng chuyển mức theo chiều cao cây trên màn hình. Khi nhìn quá gần, LOD 2 sẽ lộ cụm lá và quả giản lược.
- Thử rễ trên nền dốc và kiểm tra tán che quân. Đặt vùng va chạm theo thân và rễ lớn.
- Đo thời gian dựng khung hình và bộ nhớ trong Unity cùng địa hình, bóng đổ và 100 quân. Chỉ dùng bản chi tiết khi camera đến gần.
- Gió hiện chạy trong trình xem. Khi nhập vào Unity, cần vật liệu hỗ trợ gió, màu đỉnh, lá hai mặt và ngưỡng alpha.
