# Chò chỉ V2

[So với V1](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/cho-chi/Cho-chi-V2-doi-chieu.jpg) · [Gốc và chạc](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/cho-chi/Cho-chi-V2-goc.jpg) · [Cận lá](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/cho-chi/Cho-chi-V2-la.jpg) · [Góc dàn trận](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/cho-chi/Cho-chi-V2-dan-tran.jpg) · [Rừng thử](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/cho-chi/Rung-cho-V2.jpg)

## Tạo hình
- Chò trưởng thành có đường thân uốn nhẹ và tầng tán vươn cao. Chò đại thụ có vòm rộng, bạnh rễ phân nhánh. Chò ngàn năm có ngọn lệch, một khoảng tán khuyết, chạc khô, dây leo và hốc gỗ.
- Thu nhỏ phiến, tăng nhánh bên, làm lại gân nhỏ, mép lá, ánh sáng mặt dưới và lộc non. Chất liệu vỏ bổ sung nứt vảy và địa y. Búi dương xỉ được thêm rễ bám.
- Kiểm tra lưới thân kín, mặt thân tự xuyên, mối nối từng cành khung và rễ phụ trên cả chín tệp. Kiểm tra từng cặp cuống và phiến ở hai mức gần.
- LOD 2 dùng cụm lá trên lưới cong, bỏ dương xỉ nhỏ và thảm gốc. Mỗi cây xa giảm từ 4.649 xuống 4.289, từ 6.167 xuống 5.705 hoặc từ 6.756 xuống 6.310 tam giác tùy dáng.
- Các ảnh so sánh cây đơn được căn theo khung hình của từng cây. Cảnh 90 cây dùng ba mẫu xa, mỗi mẫu 30 cây có góc xoay, sắc độ và kích thước khác nhau.

## Khi đưa vào game
1. Đo tải CPU, GPU và bộ nhớ trong Unity với địa hình, bóng và 100 quân. Hai mức gần tốn nhiều tam giác hơn V1. Giới hạn số cây ở hai mức này và kiểm tra khoảng cách chuyển LOD theo kích thước trên màn hình.
2. So tán khi camera di chuyển liên tục. Kiểm tra lá hai mặt và viền alpha trên máy yếu. Khi nhìn gần có thể thấy các cụm lá của LOD 2.
3. Kiểm tra rễ trên dốc và vùng va chạm quanh bạnh. Thử làm mờ tán khi che quân. Dựng lại hiệu ứng gió trong vật liệu Unity nếu cần, vì chuyển động hiện chạy trong trình xem WebGL.
