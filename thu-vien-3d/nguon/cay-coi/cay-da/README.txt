CÂY ĐA V10 · Thư viện 3D Lạc Việt

Mở tệp .blend trong patch/thu-vien-3d/tep bằng Blender 4.3.2. Bật Material Preview để xem đúng đường viền phiến lá. Mô hình tĩnh, đơn vị mét. Thân, bạnh, chạc chính và các rễ chống trưởng thành nằm chung một lưới. Cuống, phiến, rễ nhỏ, rễ buông, quả và phụ kiện có thể sửa riêng.

Mã  Dáng              Tệp          Tam giác chi tiết / LOD 1 / LOD 2
0   Đa làng           da-lang      216 672 / 44 852 / 9 550
1   Đa bến nước       da-ben       207 917 / 42 262 / 8 435
2   Đa rừng           da-rung      214 727 / 43 709 / 8 600

Xem trên máy khác
Giải nén trọn gói rồi chạy lệnh sau từ thư mục có README.txt.
  python -m http.server 3000 --bind 127.0.0.1 --directory patch
  http://127.0.0.1:3000/cay-da-360/?mon=da-lang
Ba mẫu V10 mở ở mức Chi tiết. Kéo để xoay, lăn chuột hoặc dùng hai ngón để phóng to. Giữ Shift khi kéo để dịch khung. Tùy chỉnh cho phép ẩn từng lớp. Mục so sánh V6 đến V9 cần mạng để đọc dữ liệu lưu trên GitHub.

Dựng lại bằng Python 3.12
  python -m pip install numpy==2.3.5 scipy==1.17.0 vtk==9.3.1
  python banyan.py 0 0
Số thứ nhất là mã mẫu, số thứ hai là mức chi tiết từ 0 đến 2. Dựng lại cả chín GLB bằng lệnh sau.
  python -c "import subprocess,sys; [subprocess.run([sys.executable,'banyan.py',str(i),str(j)],check=True) for i in range(3) for j in range(3)]"
  python verify_da.py
  blender -b --factory-startup --python-exit-code 1 -P separate.py
Các lệnh ghi lại GLB và tệp Blender. Sao lưu bản sửa tay trước khi chạy. Để sửa hình dáng, chỉnh guides, oldwood, form và props. Các hàm silk, stonebank, climbers tạo riêng lụa, đá với rễ ôm và dây leo. Hàm flush dựng lá và cuống. Hàm atlas tạo vật liệu đóng gói trong từng GLB.

Trình xem WebGL dùng màu đỉnh, ánh sáng và đổ bóng riêng. Khi nhập vào game, bật vật liệu hai mặt và giữ màu đỉnh COLOR_0, UV, alpha clip 0,32 cho lá. LOD 1 giữ từng lá và cuống với ít đa giác hơn. LOD 2 dùng cụm lá cho tầm xa.

Ảnh đi kèm
Cay-da-V10.jpg          Ba mẫu nhìn chính diện
Da-V10-doi-chieu.jpg    V9 và V10 ở mức Chi tiết, toàn cây và gốc
Da-V10-can-la.jpg       Cận lá
Da-V10-goc-re.jpg       Gốc, rễ và chạc
Da-V10-goc-xem.jpg      Cận tán, góc chiến thuật và cạnh bên
Da-V10-LOD.jpg          Chi tiết, LOD 1, LOD 2 theo hàng
Có thể chụp lại từng góc trong Linux với Playwright và /usr/bin/chromium bằng lệnh node shoot.cjs all.
