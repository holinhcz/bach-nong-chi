THÔNG VIỆT V2 · Pinus kesiya

Trong thư mục patch/thu-vien-3d/tep, mở tệp .blend bằng Blender 4.3 trở lên.
Mỗi mẫu có một tệp Blender và ba GLB. Tệp không có hậu tố là bản gần.
Bật Material Preview để xem vỏ cây. Màu đỉnh và ảnh vỏ 512 px nằm trong tệp.
Nhánh, thân, rễ, cỏ và các phần lá, chồi hoặc nón là các đối tượng riêng.
Khi đổi màu trong phần mềm khác, hãy giữ thuộc tính COLOR_0 và UV của vỏ.
Gốc cây ở tâm, mặt đất ngang mức 0. Một đơn vị là một mét.
Trục đứng là Z trong Python và Blender, Y trong GLB.

Mã số cho pine.py
0   thong-non             Thông non
1   thong-truong-thanh    Thông trưởng thành
2   thong-don-gio        Thông đón gió
3   thong-co-thu          Thông cổ thụ
4   thong-song-doi     Thông song đôi

Làm việc trong thư mục chứa README.txt. Tạo bản sao trước khi dựng lại.
Các lệnh sinh mô hình sẽ ghi đè tệp cùng tên, kể cả các chỉnh sửa thủ công.
Môi trường đã thử dùng Python 3.12, NumPy 2.3.5, SciPy 1.17.0 và Blender 4.3.2.

python -m pip install numpy==2.3.5 scipy==1.17.0

Ví dụ dựng lại thông đón gió ở ba mức gần, trung và xa.

python pine.py 2 0
python pine.py 2 1
python pine.py 2 2

Để tạo đủ bộ, lặp lại ba lệnh với đối số đầu từ 0 đến 4.
Lệnh sau tạo năm tệp .blend từ năm GLB mức gần, sau đó kiểm tra từng tệp.

blender -b --factory-startup --python-exit-code 1 -P separate.py

Lệnh sau dựng Doi-thong-V2.glb bằng năm GLB mức trung.
Cảnh thử có bảy cây trên đồi, đường đất đỏ, đá và hoa dại.

python hill.py

Để xem trên máy, chạy lệnh sau rồi mở liên kết trong trình duyệt hỗ trợ WebGL 2.

python -m http.server 3000 --bind 127.0.0.1 --directory patch
http://127.0.0.1:3000/thong-viet-360/?mon=thong-don-gio

Kéo để xoay, dùng con lăn hoặc hai ngón để thu phóng. Nhấn 1 đến 5 để đổi mẫu.
Nút lớp cho phép ẩn các phần và tải GLB tầm trung hoặc xa.

Để kiểm tra cấu trúc, chỉ số đỉnh và số tam giác của 15 tệp GLB, chạy lệnh sau.

python verify_pines.py

Kiểm tra cũng đối chiếu cạnh ở chạc chữ Y của thông song đôi tại cả ba mức.
Thân đôi có chung một gốc. Các cành bên và rễ là lưới riêng ăn vào thân, có thể
chỉnh trong Blender. Cây tĩnh. Xem Viec-can-lam-Thong-V2.md để biết giới hạn.
