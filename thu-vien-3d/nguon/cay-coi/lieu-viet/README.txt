LIỄU VIỆT V1 · Salix babylonica

Mở patch/thu-vien-3d/tep/*.blend bằng Blender 4.3 trở lên. Bật Material Preview.
Mỗi cây tách riêng thân, rễ, cành khung, cành nhỏ, lá, cỏ và lá rụng.
Mọi thay đổi thủ công trong Blender cần lưu ra tệp riêng trước khi chạy lại lệnh xuất.

Từ thư mục giải nén, chạy
python -m http.server 3000 --bind 127.0.0.1 --directory patch
Mở http://127.0.0.1:3000/lieu-viet-360/?mon=lieu-ru

Mã mẫu                         Chi tiết    LOD 1    LOD 2  (tam giác)
0  lieu-non       Liễu non       47 943    13 300    3 473
1  lieu-ru        Liễu rủ       206 849    37 685    6 112
2  lieu-ben-nuoc  Liễu bến nước 195 890    37 002    6 198

Dùng Python 3.12. Tham số đầu là mã mẫu, sau đó là mức chi tiết. Ví dụ dựng lại cây liễu rủ
python -m pip install numpy==2.3.5 scipy==1.17.0
python lieu.py 1 0
python lieu.py 1 1
python lieu.py 1 2

Kiểm tra cả chín tệp GLB
python verify_lieu.py

Xuất lại ba tệp Blender, ghi đè các bản Blender có sẵn trong patch
blender -b --factory-startup --python-exit-code 1 -P separate.py

Dựng lại cảnh thử Ben-lieu-V1.glb từ các cây LOD 1 và địa hình 3D
python ben_lieu.py

Cây dùng mét, gốc ở mặt đất. Trong Unity, nhân màu đỉnh với màu vật liệu và bật hiển thị hai mặt.
Ở hai mức gần, lá có hình học riêng. Mức xa dùng cụm lá trên lưới cong, cần Alpha Clipping 0,32 cả trong lượt vẽ bóng.
Ảnh Lieu-Viet-V1.jpg chụp từng cây tự căn khung. Lieu-V1-goc-xem.jpg gồm cận lá, góc dàn trận và góc nghiêng.
Lieu-V1-LOD.jpg xếp theo thứ tự chi tiết, LOD 1 và LOD 2 từ trên xuống.
Ảnh Ben-lieu-V1.jpg chụp cảnh thử có hiệu ứng phản sáng mặt nước trong trình xem. Màu nước khi nhập GLB phụ thuộc vật liệu của phần mềm.
