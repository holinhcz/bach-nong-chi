# Cây si V1

Ba mẫu tĩnh, mỗi mẫu có ba mức chi tiết. Ở LOD 0 và 1, mã kiểm tra đo khoảng cách từ chân mỗi lá tới đường tâm của cành nhỏ. Ở LOD 2, cụm lá dùng mặt cắt theo độ trong suốt. Cần bật hiển thị hai mặt, màu đỉnh và alpha clipping khi đưa vào game.

## Việc cần thử trong Unity

- Kiểm tra mép rễ và chân đá trên bờ dốc. Chỉnh chỗ đặt cây theo địa hình để rễ chống chạm đất.
- Kiểm tra độ sáng của lá trên máy thật, nhất là lúc camera nhìn xuyên từ dưới tán lên.
- Đo tốc độ khung hình khi có nhiều cây và khoảng 100 quân. Chọn khoảng cách đổi LOD theo diện tích tán trên màn hình.
- Thêm chuyển động gió nhẹ cho ngọn và rễ buông. Giữ cố định rễ chống, thân và đá.
- Thử vùng cản đường của thân cổ thụ và khối đá để quân không mắc giữa các rễ.

Khi sửa mẫu, tăng số phiên bản trên thẻ thư viện, thanh tên, trình xem riêng và liên kết tải. Lưu ảnh đối chiếu cùng góc với V1.
