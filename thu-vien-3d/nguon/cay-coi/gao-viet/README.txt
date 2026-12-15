GẠO VIỆT V3 · Lá chi tiết

Chỉ cập nhật lá ở bản gần của Gạo non, Gạo trưởng thành, Gạo cổ thụ và Gạo linh thiêng. Vẫn giữ đúng 5 lá chét mỗi lá kép trong bản gần, nguyên điểm gắn và đầu lá; mép lá được chia thêm đoạn và uốn cong, gân chính và gân phụ nằm trong ảnh 512 px được đóng gói. Không cập nhật mẫu Gạo tháng ba vì mẫu này không có lá. Cả hai LOD xa và trung giữ nguyên V2. Gói ZIP V2 giữ để lưu trữ; dùng liên kết GLB và Blender theo từng mẫu cho V3.

GẠO VIỆT V2 · Bombax ceiba

Trong thư mục patch/thu-vien-3d/tep, mở tệp .blend bằng Blender 4.3 trở lên.
Mỗi mẫu có một tệp Blender và ba GLB. Tệp không có hậu tố là bản gần.
Bật Material Preview để xem vỏ cây. Màu đỉnh và ảnh vỏ 512 px nằm trong tệp.
Nhánh, thân, rễ, cỏ và các phần lá, gai hoặc hoa là các đối tượng riêng.
Khi đổi màu trong phần mềm khác, hãy giữ thuộc tính COLOR_0 và UV của vỏ.
Gốc cây ở tâm, mặt đất ngang mức 0. Một đơn vị là một mét.
Trục đứng là Z trong Python và Blender, Y trong GLB.

Mã số cho bombax.py
0   gao-non             Gạo non
1   gao-truong-thanh    Gạo trưởng thành
2   gao-thang-ba        Gạo tháng ba
3   gao-co-thu          Gạo cổ thụ
4   gao-linh-thieng     Gạo linh thiêng

Làm việc trong thư mục chứa README.txt. Tạo bản sao trước khi dựng lại.
Các lệnh sinh mô hình sẽ ghi đè tệp cùng tên, kể cả các chỉnh sửa thủ công.
Môi trường đã thử dùng Python 3.12, NumPy 2.3.5, SciPy 1.17.0 và Blender 4.3.2.

python -m pip install numpy==2.3.5 scipy==1.17.0

Ví dụ dựng lại gạo tháng ba ở ba mức gần, trung và xa.

python bombax.py 2 0
python bombax.py 2 1
python bombax.py 2 2

Để tạo đủ bộ, lặp lại ba lệnh với đối số đầu từ 0 đến 4.
Lệnh sau tạo năm tệp .blend từ năm GLB mức gần, sau đó kiểm tra từng tệp.

blender -b --factory-startup --python-exit-code 1 -P separate.py

Lệnh sau dựng Ben-gao-V2.glb bằng năm GLB mức trung.
Miếu nhỏ, đường làng, bến gỗ và mặt nước nằm riêng trong cảnh thử.

python bank.py

Để xem trên máy, chạy lệnh sau rồi mở liên kết trong trình duyệt hỗ trợ WebGL 2.

python -m http.server 3000 --bind 127.0.0.1 --directory patch
http://127.0.0.1:3000/gao-viet-360/?mon=gao-thang-ba

Kéo để xoay, dùng con lăn hoặc hai ngón để thu phóng. Nhấn 1 đến 5 để đổi mẫu.
Nút lớp cho phép ẩn các phần và tải GLB tầm trung hoặc xa.
