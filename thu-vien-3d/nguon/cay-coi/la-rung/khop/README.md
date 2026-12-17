# Bứa V3.1, Chay V5.1, Dẻ V4.1

Mỗi tệp NPZ chứa các đường tâm cành của một cây Bứa hoặc Chay, lấy từ bản dựng gốc. Với Dẻ, chương trình đọc trực tiếp các vòng đỉnh gỗ trong GLB.

1. Khôi phục đường tâm, bán kính và hướng cành. Đặt gốc nhánh tại vị trí phân nhánh trên cành mẹ. Chọn hướng để mỗi nhánh chỉ có một vùng giao với phần gỗ đã dựng.
2. Tạo cổ cành loe, hợp khối gỗ, loại bỏ mặt trong và làm mượt vùng giao. Tán sử dụng lại các phiến lá và cuống. Lưới gỗ được tối giản riêng cho từng mức chi tiết.
3. Chia nhỏ thêm các mặt quanh sáu điểm soi, giữ chung cạnh với lưới xung quanh. Ghi phạm vi chỉ số các mặt đó trong Trunk.extras.forks để trình xem sử dụng.
4. Đọc lại tệp GLB. Kiểm tra số thành phần liên thông, hướng và số mặt chung mỗi cạnh, đặc trưng Euler, đỉnh không hợp lệ, giao cắt và đối chiếu các phần hoa, quả, rễ với dữ liệu gốc.

## Dựng lại trên Linux

Dùng Python 3.12, g++ và Blender 4.3. Chạy trong thư mục này. Tệp trung gian .cache chỉ dùng trong lần dựng cục bộ. Không nạp tệp .cache từ nguồn bên ngoài.

```bash
python -m pip install numpy scipy libigl manifold3d==4.0.0 pymeshlab pillow
g++ -std=c++17 -O3 -fPIC -shared spacing.cpp -o spacing.so
python prepare.py
set -- bua-rung-non bua-rung-hoa bua-rung-qua chay-rung-non chay-rung-hoa chay-rung-qua de-non de-truong-thanh de-than-chac
python graft.py "$@"
python finish.py "$@"
python export.py
python audit.py
blender -b -t 3 --python-exit-code 1 -P blend.py
```

Trong kiem-tra.txt, các cột lần lượt là tên GLB, số đỉnh gỗ, số tam giác gỗ, số vị trí phân nhánh của các cụm lá và kết quả kiểm tra. Mức LOD 2 vẫn dùng mô hình nhẹ cho cảnh rừng.
