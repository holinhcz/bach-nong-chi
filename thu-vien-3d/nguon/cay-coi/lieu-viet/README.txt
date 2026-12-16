LIỄU VIỆT V2 · Salix babylonica

Mở patch/thu-vien-3d/tep/*.blend bằng Blender 4.3 trở lên. Bật Material Preview.
Mỗi cây tách riêng thân, rễ, cành khung, cành nhỏ, lá, cỏ và lá rụng.
Mọi thay đổi thủ công trong Blender cần lưu ra tệp riêng trước khi chạy lại lệnh xuất.

Từ thư mục giải nén, chạy
python -m http.server 3000 --bind 127.0.0.1 --directory patch
Mở http://127.0.0.1:3000/lieu-viet-360/?mon=lieu-ru

Mã mẫu                         Chi tiết    LOD 1    LOD 2  (tam giác)
0  lieu-non       Liễu non       29 329     8 595    3 346
1  lieu-ru        Liễu rủ        96 515    22 739    5 860
2  lieu-ben-nuoc  Liễu bến nước  99 928    23 482    5 910

Dùng Python 3.12. Tham số đầu là mã mẫu, sau đó là mức chi tiết. Ví dụ dựng lại cây liễu rủ
python -m pip install numpy==2.3.5 scipy==1.17.0
python lieu.py 1 0
python lieu.py 1 1
python lieu.py 1 2

Kiểm tra cả chín tệp GLB
python verify_lieu.py

Xuất lại ba tệp Blender, ghi đè các bản Blender có sẵn trong patch
blender -b --factory-startup --python-exit-code 1 -P separate.py

Dựng lại cảnh thử Ben-lieu-V2.glb từ các cây LOD 1 và địa hình 3D
python ben_lieu.py

Cây dùng mét, gốc ở mặt đất. Trong Unity, nhân màu đỉnh với màu vật liệu và bật hiển thị hai mặt.
Ở hai mức gần, lá có hình học riêng. Mức xa dùng cụm lá trên lưới cong, cần Alpha Clipping 0,32 cả trong lượt vẽ bóng.
Ảnh Lieu-Viet-V2.jpg chụp từng cây tự căn khung. Lieu-V2-goc-xem.jpg gồm cận lá, góc dàn trận và góc nghiêng.
Lieu-V2-LOD.jpg xếp theo thứ tự chi tiết, LOD 1 và LOD 2 từ trên xuống.
Ảnh Ben-lieu-V2.jpg chụp cảnh thử có hiệu ứng phản sáng mặt nước trong trình xem. Màu nước khi nhập GLB phụ thuộc vật liệu của phần mềm.

Lieu-V2-goc-re.jpg cho thấy rễ và chạc thân. Lieu-V2-doi-chieu.jpg so sánh V1 và V2 qua cùng góc máy, từng cây tự căn khung.
Bản V2 có thân liễu non cong, các chùm lá tách nhau và rễ phân nhánh chìm xuống đất. Liễu bến nước vươn dài về phía trục X dương. Mô hình tĩnh, chưa có gió.
Mỗi lá ở bản chi tiết có 6 đỉnh, 4 tam giác và gân lá theo UV. Trình xem tô bạc mặt dưới của lá. Khi nhập vào engine khác, hiệu ứng hai mặt này phụ thuộc shader.
Chạy thử từ gói đã giải nén với Chromium ở /usr/bin/chromium và Playwright cho Node.js
node shoot.cjs full
node shoot.cjs base
node shoot.cjs lod
node river.cjs
