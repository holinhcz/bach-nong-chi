TRÁI NGỌT V2   ·   Chôm chôm, măng cụt, nhãn
https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&v=ngot-2

Mỗi gói chứa ba dáng của một loài, bản Blender chi tiết, ba mức GLB cho mỗi dáng và trình xem 3D. Giải nén và chạy từ thư mục có README.txt
    python3 -m http.server 8000 --directory patch
Mở http://localhost:8000/trai-ngot-360/ rồi chọn dáng cây ở hàng dưới.

Chỉnh trực tiếp tệp .blend hoặc thay thuật toán trong garden.py. Lưu bản chỉnh tay trước khi dựng lại vì các lệnh sau ghi đè mô hình. Dùng Python 3, NumPy, SciPy và Blender 4.3. Các chỉ số lần lượt tương ứng với trưởng thành, cây con, dáng nghiêng.
    Chôm chôm     0 3 6
    Măng cụt        1 4 7
    Nhãn     2 5 8

Ví dụ dựng lại bộ chôm chôm trên Linux
    for i in 0 3 6; do for lod in 0 1 2; do python3 garden.py "$i" "$lod"; done; done
    python3 check.py
    blender -b --factory-startup --python-exit-code 1 -P contacts.py
    blender -b --factory-startup --python-exit-code 1 -P separate.py -- 0 3 6

Tệp inspect.cjs dùng Node.js, Playwright, Chromium và dữ liệu đủ cả ba loài ở kho GitHub để dựng ảnh đối chiếu. Mỗi đơn vị trong mô hình ứng với một mét.

Soi quả chuyển giữa năm vị trí trên mỗi cây có quả. Kéo dọc khi soi để nhìn đáy măng cụt.
Mỗi chùm có một mã trong extras.tags của GLB. Ba LOD dùng cùng nhánh đậu quả và giữ nguyên số trái.
Calyx lưu râu chôm chôm, đài và hoa thị măng cụt hoặc đài nhãn tuỳ loài.
Trước khi chốt khoảng cách chuyển LOD, thử nhiều cây cạnh nhau trên bản đồ có quân.

V2 · Thân cây mang quả thanh hơn, chùm trĩu ở đầu nhánh, rễ chìm dần vào đất.
Tỉ lệ được điều chỉnh cho góc nhìn trong game. So với V1, đường kính thiết kế
của quả chôm chôm và nhãn tăng 25%, măng cụt tăng 10%. Cây con chưa mang quả.
Mỗi nhánh chôm chôm có 9–15 quả, nhãn có 20–35 quả. Măng cụt mọc đơn hoặc đôi.
Chạy inspect.cjs trên thư mục có patch và đủ 9 dáng rồi chạy sheets.py để tạo bảng ảnh.
