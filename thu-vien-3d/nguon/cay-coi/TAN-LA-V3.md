# Lim xanh, Trám đen và Sao đen V3

Bản chi tiết có nút Lá và Hoa để xem riêng một mẫu trích từ lưới cây. Nút Quả giữ nguyên bối cảnh cành và tán. Dùng Toàn cây để trở lại. Sao non chưa ra hoa hoặc quả. Các cây khác minh họa cả hai giai đoạn để tiện đối chiếu. Tắt lớp hoa hoặc quả khi cần một giai đoạn riêng.

- Lim giữ ba đôi nhánh trên trục thuôn năm cạnh. Mỗi nhánh dùng 18 đỉnh, độ vặn và độ rủ thay đổi theo từng hàng. Lá chét trong một nhánh dùng chung họa tiết cắt nền. LOD 2 giữ ba lá kép nhỏ theo từng chồi.
- Trám có 5, 7 hoặc 9 lá chét. Mỗi phiến dùng 15 đỉnh với gân chính, gân phụ, nhánh gân nhỏ và biến thể sứt mép.
- Sao giữ nguyên nếp phiến, giảm chiều dài và tăng số lá theo trục chồi. Chân cành nhỏ được khép vào cành mẹ. Phiến nối với đầu cuống năm cạnh.
- Hoa và nụ là lưới riêng ở bản gần. Kích thước cố định theo mô hình. Các mức xa lược hoa. LOD 2 lược quả Lim và Trám.

## Dựng lại

Từ thư mục gốc của kho, lấy 27 tệp GLB của ba loài từ phiên bản 07138be01bc58bb8120451324ba4932601b4166d vào một thư mục riêng. Giữ tên tệp và đặt cả ba mức cùng thư mục. Các trình tạo V2 gốc nằm trong thư mục từng loài.

```bash
src=thu-vien-3d/nguon/cay-coi
mkdir -p /tmp/tan-la-v2
for p in thu-vien-3d/tep/{lim,tram,sao}-*.glb; do
  git show "07138be01bc58bb8120451324ba4932601b4166d:$p" > "/tmp/tan-la-v2/$(basename "$p")"
done
python "$src/tan_la_v3.py" thu-vien-3d/tep /tmp/tan-la-v2/*.glb
for file in lim-xanh/blend.py tram-den/blend.py sao-den/separate.py kiem_tra_v3.py; do
  blender -b --python-exit-code 1 -P "$src/$file"
done
```

Dùng NumPy, SciPy, Pillow và Blender 4.3.2. Bài kiểm tra đo tiếp xúc tam giác giữa cuống và gỗ cùng đường nối của các phần gỗ về thân. Tính cả vành nắp đầu cành có tọa độ trùng nhưng tách đỉnh theo pháp tuyến. Không dùng phép thử này thay cho kiểm tra hình cắt trong suốt trên ảnh.

Nút ZIP trong trình xem đóng gói 9 tệp GLB của loài đang xem từ chính các tệp trên thư viện. Tải riêng Blender theo từng dáng.
