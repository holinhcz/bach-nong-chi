CÂY SI V2 · Ficus microcarpa

Cả ba mẫu dùng đơn vị mét. Mở tệp .blend trong patch/thu-vien-3d/tep bằng Blender 4.3.2 và bật Material Preview. Có thể chọn riêng thân, rễ, cành, cuống lá và phiến lá. Ở mẫu si ôm đá, ẩn đối tượng Đá rêu để xem các rễ chạy từ thân xuống đất.

Mã  Tên          Tên tệp       Số tam giác ở LOD 0 / 1 / 2
0   Si non       si-non              85 606 / 18 025 / 3 267
1   Si cổ thụ    si-co-thu          178 217 / 37 047 / 6 139
2   Si ôm đá     si-om-da           141 960 / 31 531 / 5 816

Thay đổi ở V2
  Mỗi phiến lá ở mức Chi tiết có 15 đỉnh và 16 tam giác. Cuống lá là một ống tam giác riêng. Phần giữa của phiến tạo sống nổi. Bản đồ màu và độ trong suốt trong GLB tạo đường viền mềm cùng gân chính, gân phụ và nhánh nhỏ. Màu lá còn phụ thuộc vào độ tuổi và vị trí trên cành. Quả si có cuống và lỗ nhỏ ở đáy.
  Trong Blender, bật Material Preview để xem đúng mép lá. Khi nhập vào game, giữ màu đỉnh COLOR_0, UV, vật liệu hai mặt và alpha clip ở ngưỡng 0,32 cho cả ba mức. Mức Chi tiết dùng cho cận cảnh. LOD 1 giữ cuống và từng phiến đơn giản hơn. LOD 2 dùng cụm lá cho tầm xa.

Xem 3D sau khi giải nén
  python -m http.server 3000 --bind 127.0.0.1 --directory patch
  http://127.0.0.1:3000/si-viet-360/?mon=si-om-da

Dựng lại bằng Python 3.12
  python -m pip install numpy==2.3.5 scipy==1.17.0
  python si.py 2 0
Số đầu là mã mẫu, số sau là mức chi tiết. Lệnh trên ghi lại si-om-da.glb. Đổi số sau thành 1 hoặc 2 để dựng bản nhẹ. Sau khi dựng đủ 9 GLB, chạy các lệnh sau trong thư mục đã giải nén.
  python verify_si.py
  python goc_si.py
  blender -b --factory-startup --python-exit-code 1 -P separate.py

Sao lưu phần sửa tay trước khi chạy vì separate.py ghi lại cả ba tệp .blend. Trong si.py, sửa form để chỉnh dáng cành, air để chỉnh rễ buông và flush để chỉnh lá. Goc-si-V2.glb là cảnh thử sáu cây LOD 1 bên bờ nước. Ảnh minh họa dùng ánh sáng và đổ bóng của trình xem WebGL. Màu trong phần mềm khác phụ thuộc vào cách đọc màu đỉnh và ánh sáng.

Ảnh trong gói
  Si-Viet-V2.jpg       Ba mẫu nhìn cùng hướng
  Si-V2-goc-re.jpg     Gốc và chạc cây
  Si-V2-goc-xem.jpg    Cận tán, nhìn chéo trên cao và nhìn ngang
  Si-V2-LOD.jpg        Mỗi hàng là một mức chi tiết từ gần đến xa
  Si-V2-can-la.jpg     Cận cảnh ba mẫu ở mức Chi tiết
  Si-V2-doi-chieu.jpg  So sánh lá V1 và V2 từ cùng góc nhìn
  Goc-si-V2.jpg        Cảnh thử

Để chụp lại các góc trong Linux với Playwright và /usr/bin/chromium, chạy lần lượt node shoot.cjs full, node shoot.cjs base, node shoot.cjs leaf, node shoot.cjs lod và node river.cjs từ thư mục này.
