PHƯỢNG VĨ V1 · Delonix regia

Mở patch/thu-vien-3d/tep/*.blend trong Blender 4.3 trở lên và bật Material Preview.
Thân, rễ, cành khung, cành nhỏ, lá, cỏ và lá rụng đã tách riêng. Hai cây lớn có thêm quả. Mẫu phượng đỏ có hoa và nụ tách riêng.
Lưu bản sửa tay ra thư mục riêng. Các lệnh dựng sẽ ghi đè tệp đầu ra cùng tên.

Xem trên máy sau khi giải nén, từ thư mục chứa README.txt
python -m http.server 3000 --bind 127.0.0.1 --directory patch
http://127.0.0.1:3000/phuong-vi-360/?mon=phuong-tan-xanh

Mã mẫu
0   phuong-non             Phượng non
1   phuong-tan-xanh    Phượng tán xanh, có quả dài
2   phuong-do           Phượng đỏ mùa hoa

Dựng GLB bằng Python 3.12. Số đầu là mã mẫu, số sau là mức chi tiết từ 0 đến 2.
Ví dụ dựng cả ba mức của phượng trưởng thành
python -m pip install numpy==2.3.5 scipy==1.17.0
python phuong.py 1 0
python phuong.py 1 1
python phuong.py 1 2

Kiểm tra đủ 9 GLB, sau đó ghép 6 cây từ các tệp LOD 1 thành Hang-phuong-V1.glb
python verify_phuong.py
python hill.py

Xuất lại cả 3 tệp Blender từ GLB chi tiết, ghi đè các bản Blender hiện có
blender -b --factory-startup --python-exit-code 1 -P separate.py

Chỉnh tay trong Blender không tự cập nhật mã dựng, GLB hay ảnh thu nhỏ.
Mã nguồn trên GitHub dùng chung thư mục patch trong gói ZIP khi dựng cục bộ.

Vật liệu lá dùng ảnh RGBA gói trong GLB và Blender. Khi chuyển sang Unity, dùng vật liệu hai mặt, nhân màu đỉnh với màu ảnh và bật Alpha Clipping ở ngưỡng 0,32 cho cả lượt vẽ bóng. Chế độ Solid có thể hiện nguyên lưới cong của lá. Chọn Material Preview để thấy các lá chét.

Trình xem web V1.1
Giữ màu của vùng trong suốt khi thu nhỏ ảnh lá. Nếu thiếu ImageBitmap, trình xem dùng Image và Canvas để giữ hình lá chét. Các tệp GLB và Blender vẫn là mẫu V1.
Phuong-V1.1-web.jpg ghép ảnh chụp trình xem trên Chromium trước và sau khi sửa, cùng góc máy và mức thu phóng.
