# Chò chỉ V1

## Đã kiểm tra
- Kiểm tra thân liền bạnh rễ trên cả chín lưới. Kiểm tra cuống với cành nhỏ và phiến cho từng lá ở hai mức gần.
- Mở lại ba mẫu Blender đã đóng gói. Xem [bạnh rễ](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/cho-chi/Cho-chi-V1-goc.jpg), [lá](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/cho-chi/Cho-chi-V1-la.jpg), [ba mức ở góc dàn trận](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/cho-chi/Cho-chi-V1-dan-tran.jpg) và [rừng 90 cây](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/cho-chi/Rung-cho-V1.jpg).

## Khi ghép vào bản đồ
- Dùng LOD 2 cho rừng xa. Đo thời gian dựng khung hình và phần tán che đơn vị trong Unity với 100 quân trước khi chọn ngưỡng chuyển theo chiều cao cây trên màn hình. Cảnh rừng WebGL chỉ thử mô hình và cách bố trí.
- Kiểm tra độ sáng hai mặt lá, bóng đổ dưới tán và viền khi bật khử răng cưa. So sánh các mức khi di chuyển camera liên tục. LOD 2 sẽ lộ cụm lá nếu phóng quá gần.
- Đặt va chạm theo thân và bạnh lớn. Kiểm tra các chân rễ trên đất dốc, điều chỉnh nền để rễ nhỏ không hở. Tách phần cỏ và lá rụng nếu địa hình đã có lớp phủ.
- Tạo hiệu ứng gió trong vật liệu game và kiểm tra độ đồng bộ của các cuống lá khi chuyển mức.
