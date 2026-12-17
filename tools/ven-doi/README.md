# Bảy loài ven đồi núi Việt Nam

Mỗi loài có ba dáng. Các tệp GLB dùng đơn vị mét, Y hướng lên, gốc tại mặt đất. Tệp chính dành cho cận cảnh. Hai bản có đuôi `-lod1` và `-lod2` giữ bố cục của mỗi bụi và giảm mật độ lưới. Tệp Blender lưu mô hình chi tiết với ảnh gân lá đóng gói bên trong, trục Z thẳng đứng.

## Dựng lại

Đã thử với Blender 4.3.2, NumPy và Pillow trong Python của Blender. Chạy tại thư mục gốc kho mã. Các lệnh sau ghi lại GLB và Blender cho những loài trong danh sách.

```sh
set -e
mkdir -p thu-vien-3d/tep
for loai in co-tranh-doi choi-chit guot da-quy ngu-sac mam-xoi-rung do-quyen
do
  blender -b -t 2 --python-exit-code 1 -P tools/ven-doi/build.py -- "$loai"
  blender -b -t 2 --python-exit-code 1 -P tools/ven-doi/blend.py -- "$loai"
done
blender -b -t 2 --python-exit-code 1 -P tools/ven-doi/check.py
```

## Kiểm tra

Mỗi dòng GLB ghi mã dáng, chiều cao theo mét, số hoa hoặc cụm hoa, số quả hoặc cụm quả, số phiến lá hoặc đoạn lá và số tam giác của ba mức chi tiết. Riêng guột, hai trường hoa và quả trong giao diện dùng để xem ngọn cuộn và các đoạn lá có ổ túi bào tử. Bộ đếm ở đây ghi số đoạn lá được chọn để dựng bào tử trên bản chi tiết.

Dòng Contact ghi số phần hình học trong nhóm cành, cuống và bẹ, số phần thiếu kết nối đến thân, số phiến hoặc đoạn lá và số phiến thiếu tiếp xúc. Phép thử trên bản chi tiết dùng giao nhau của tam giác và loại trừ gân lá khi kiểm tra cuống. Các bộ phận được tách theo vật liệu, không yêu cầu hàn chung đỉnh.

Sau khi thay đổi hình dáng, kiểm tra các góc soi ở `ven-doi-360` và cập nhật ảnh tương ứng trong `thu-vien-3d/anh`.
