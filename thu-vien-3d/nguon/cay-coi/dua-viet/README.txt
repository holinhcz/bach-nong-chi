DỪA VIỆT · BỘ 3D V2

Mỗi mẫu có tệp Blender và ba mức chi tiết dạng GLB trong patch/thu-vien-3d/tep.
0   dua-non            Dừa non, tàu ngắn và lá rộng
1   dua-truong-thanh   Dừa cao với hai buồng quả xanh
2   dua-sai-qua        Bốn buồng quả ở ba độ chín
3   dua-gia            Dừa già nghiêng ven sông, vài tàu khô rủ xuống
4   dua-moc-cum        Ba cây cao thấp trên cùng một khoảnh đất

Xem và sửa
Mở tệp .blend bằng Blender 4.3 trở lên và bật Material Preview. Thân, bẹ, lá chét, sống lá, buồng, quả, rễ và lớp cỏ được tách thành các đối tượng khi có mặt trên mẫu. Tệp GLB chi tiết nhúng vân thân. Chọn trình nhập hỗ trợ glTF 2.0, màu đỉnh và vật liệu hai mặt. Đơn vị là mét. Mỗi mẫu có cùng gốc tọa độ ở cả ba mức. Thân dừa già vươn về phía X âm. Xoay cây quanh trục đứng khi đặt sát bờ.

Xem trên web
Từ thư mục giải nén, chạy python -m http.server 3000 --bind 127.0.0.1 --directory patch
Mở http://127.0.0.1:3000/dua-viet-360/ để chọn từng mẫu. Kéo để xoay, lăn chuột hoặc chụm ngón tay để thu phóng, giữ Shift và kéo hoặc dùng hai ngón để dịch khung hình. Bấm 1 đến 5 để đổi mẫu và 0 để đặt lại góc nhìn. Mở nút Tùy chỉnh để tắt cỏ khi soi rễ. LOD 2 lược bỏ cỏ và rễ.

Dựng lại
Dùng Python 3.12 và chạy python -m pip install numpy==2.3.5 scipy==1.17.0 Pillow==13.0.0
Chạy các lệnh trong thư mục có README.txt sau khi giải nén ZIP. Sao lưu những tệp đã chỉnh tay vì các lệnh dựng lại ghi đè kết quả cũ.
python coconut.py 2 0
python coconut.py 2 1
python coconut.py 2 2
Số đầu là mẫu trong danh sách trên. Số sau là mức chi tiết từ 0 đến 2. Hình dáng từng cây nằm trong bảng designs của coconut.py.
blender -b --factory-startup --python-exit-code 1 -P separate.py
Lệnh Blender trên tạo lại cả 5 tệp .blend từ các GLB chi tiết, sau đó mở lại và kiểm tra dữ liệu.

Cảnh thử Bến dừa
python bank.py tạo lại Ben-dua-V2.glb từ năm tệp LOD 1. Cảnh có 9 cây ở 7 vị trí, bờ sông, lối đi và cầu ván. Mở cảnh trong Blender để kiểm tra tỉ lệ. Màu nước và bóng trong ảnh tham chiếu dùng ánh sáng của trình dựng WebGL. Trong game nên dùng từng mẫu riêng để quản lý LOD và va chạm.

Dua-Viet-V2.jpg ghi lại toàn cây, góc dàn trận và cận ngọn. Dua-V2-be-qua-va-re.jpg cho thấy ngọn, gốc và rễ khi tắt cỏ. Viec-can-lam-Dua-V2.md ghi các mục còn cần thử trong game.

Kiểm tra lại bằng Blender
blender -b --factory-startup --python-exit-code 1 -P verify_fruit.py
Lệnh đọc cả 15 GLB của bộ dừa để kiểm tra giao nhau giữa quả với các bộ phận còn lại ở 3 mức chi tiết. Phép kiểm tra dùng cách chia lưới của coconut.py V2.

Dua-doi-chieu.jpg đặt V1 ở trái và V2 ở phải. Các hàng từ trên xuống lần lượt là buồng quả khi ẩn lá chét, bẹ dừa non, rễ dừa già và dừa sai quả ở LOD 2. Xem thêm Dua-V2-soi-tung-mau.jpg và Dua-V2-doi-chieu-LOD.jpg.
