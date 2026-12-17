# Cây si V2

Ba mẫu tĩnh, mỗi mẫu có ba mức chi tiết. Ở LOD 0 và 1, mã kiểm tra đối chiếu từng điểm nối từ cành đến cuống và từ cuống đến sống lá. Xem [cận lá](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/si-viet/Si-V2-can-la.jpg) và [đối chiếu với V1](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/si-viet/Si-V2-doi-chieu.jpg). Ở LOD 2, cụm lá dùng mặt cắt theo độ trong suốt. Cần bật hiển thị hai mặt, màu đỉnh và alpha clipping khi đưa vào game.

## Mức chi tiết

Cây si cổ thụ tăng từ 98.685 lên 178.217 tam giác khi nhìn cận. Bản tầm xa giữ nguyên 6.139 tam giác. Mỗi cành nhỏ mang ít lá hơn để chừa khoảng sáng, song trong lõi tán vẫn có thể có phiến giao nhau. Khi đặt cây hàng loạt, ưu tiên hai mức nhẹ và kiểm tra độ lấp lánh ở viền lá khi chuyển tầm nhìn.

## Việc cần thử trong Unity

- Kiểm tra mép rễ và chân đá trên bờ dốc. Chỉnh chỗ đặt cây theo địa hình để rễ chống chạm đất.
- Kiểm tra độ sáng của lá trên máy thật, nhất là lúc camera nhìn xuyên từ dưới tán lên.
- Đo tốc độ khung hình khi có nhiều cây và khoảng 100 quân. Chọn khoảng cách đổi LOD theo diện tích tán trên màn hình.
- Thêm chuyển động gió nhẹ cho ngọn và rễ buông. Giữ cố định rễ chống, thân và đá.
- Thử vùng cản đường của thân cổ thụ và khối đá để quân không mắc giữa các rễ.

Khi sửa mẫu, tăng số phiên bản trên thẻ thư viện, thanh tên, trình xem riêng và liên kết tải. Lưu ảnh đối chiếu cùng góc với V2.
