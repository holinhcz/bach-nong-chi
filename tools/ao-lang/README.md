# Ao làng và bờ ruộng V2

Bảy loài, mỗi loài có ba dáng độc lập. Hậu tố `non` dùng cho dáng non hoặc mới ra nụ, `no` cho dáng nở hoa hoặc trổ bông, `gia` cho dáng mang quả, hạt hoặc lan thành thảm.

GLB dùng mét, Y hướng lên. Mốc Y bằng 0 là mặt nước với ba loài thủy sinh và mặt đất với bốn loài cỏ. Tệp Blender có trục Z hướng lên. Nước và bóng nền do trình xem vẽ. Rễ có trong cả ba mức lưới và được ẩn mặc định khi xem cỏ trên đất. Chọn Rễ hoặc Củ để soi riêng. Nhãn Gié nhỏ đưa máy ảnh đến hình học trên một bông thật của mô hình. Các góc soi dùng lưới chi tiết, không tăng kích thước hoa, hạt hay lá.

## Dựng và kiểm tra

Từ thư mục gốc kho mã, dùng Blender 4.3 với NumPy và Pillow. Các lệnh sau ghi lại cả ba mức GLB và tệp Blender có đóng gói ảnh gân lá.

```sh
set -e
mkdir -p thu-vien-3d/tep
set -- sen-hong sung-tim rau-dua-nuoc co-man-trau co-gung co-gau co-long-vuc
blender -b -t 2 --python-exit-code 1 -P tools/ao-lang/build.py -- "$@"
blender -b -t 2 --python-exit-code 1 -P tools/ao-lang/check.py
blender -b -t 2 --python-exit-code 1 -P tools/ao-lang/blend.py -- "$@"
```

Bộ kiểm tra đọc các tệp, so sánh số tam giác, số hoa và quả giữa các mức, kiểm tra chỉ mục, pháp tuyến, UV, vùng soi và giao nhau giữa từng phần lưới lá với thân hoặc cuống. Từng dòng GLB ghi mã, chiều cao phần nổi, số hoa hoặc cụm bông, số quả hoặc cụm hạt, số phiến lá (kể cả lá bắc cỏ gấu, tách đĩa giữa lá và lá cuộn của sen) và ba số tam giác. Tệp Blender được mở lại để so số tam giác, vật liệu có ảnh đóng gói và lớp màu đỉnh.


## Kiểm tra hình học V2

Bộ dựng chọn chung hướng lá và độ cong cho ba mức lưới. Nếu lá của chồi sau vướng lá đã đặt, chương trình xét lại lá cũ. Cuống sen và súng được uốn quanh các phiến khác. Các bước kiểm tra đọc lại tam giác của tệp GLB.

- Blades ghi số phiến, số cặp phiến giao nhau, các cặp đầu và tung độ thấp nhất theo mm. Đĩa giữa lá và gân không được tính là phiến riêng.
- Pad phát hiện giao điểm của cuống và phiến cách tâm phiến hơn 43 mm. Mốc này dành riêng cho kích thước sen và súng trong bộ này.
- Shoots ghi số thân, số cụm bông hoặc hạt, số lượt dựng vỏ và số nhánh chính từng cụm. Từng chồi chưa trổ phải có phiến sát đỉnh thân. Cùng một hàm dựng vỏ cho cả cụm, độc lập với việc chọn gié để soi.
- Mỗi vị trí mọc rễ của rau dừa nước chỉ được dùng một lần. Đầu phao phải hướng lên và vượt mặt nước quy ước.

Đây là các phép thử theo từng nhóm hình học. Có những phần chủ động lồng vào nhau để gắn với cây như bẹ, nhị và hạt trong gương.
