# Tám loài hoa sân vườn Việt Nam

Mỗi loài có ba dáng. Các tệp GLB dùng đơn vị mét, Y hướng lên, gốc tại mặt đất. Tệp chính dành cho cận cảnh. Hai bản có đuôi `-lod1` và `-lod2` giữ bố cục của mỗi bụi và giảm mật độ lưới. Tệp Blender lưu mô hình chi tiết với ảnh gân lá đóng gói bên trong, trục Z thẳng đứng.

## Dựng lại

Đã thử với Blender 4.3.2, NumPy và Pillow trong Python của Blender. Chạy tại thư mục gốc kho mã. Các lệnh sau ghi lại GLB và Blender cho những loài trong danh sách.

```sh
set -e
mkdir -p thu-vien-3d/tep
for loai in cam-tu-mai dua-can mai-van-phuc hong-que danh-danh chuoi-ngoc nguyet-que muoi-gio-kep
do
  blender -b -t 2 --python-exit-code 1 -P tools/hoa-vuon/build.py -- "$loai"
  blender -b -t 2 --python-exit-code 1 -P tools/hoa-vuon/blend.py -- "$loai"
done
blender -b -t 2 --python-exit-code 1 -P tools/hoa-vuon/check.py
```

## Kiểm tra

Mỗi dòng GLB ghi mã dáng, chiều cao theo mét, số hoa hoặc chùm đang nở, số bộ phận ở giai đoạn sau hoa, số lá hoặc lá chét và số tam giác của ba mức chi tiết. Chuỗi ngọc và nguyệt quế được đếm theo chùm. Trường `fruitCount` biểu thị số quả, cặp quả hoặc chùm quả theo từng loài. Với mai vạn phúc, trường này đếm hoa tàn. Hoa mười giờ kép dùng mã riêng `muoi-gio-kep` để giữ nguyên mẫu mười giờ trong nhóm Cỏ & Hoa.

Dòng Contact ghi số phần hình học trong nhóm cành, cuống và gai, số phần thiếu kết nối đến thân, số phiến hoặc lá chét và số phiến thiếu tiếp xúc. Phép thử trên bản chi tiết dùng giao nhau của tam giác và loại trừ gân lá khi kiểm tra cuống. Các bộ phận được tách theo vật liệu, không yêu cầu hàn chung đỉnh.

Sau khi thay đổi hình dáng, kiểm tra các góc soi ở `hoa-vuon-360` và cập nhật ảnh tương ứng trong `thu-vien-3d/anh`.
