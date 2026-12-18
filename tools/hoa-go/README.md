# Bốn loài cây hoa thân gỗ Việt Nam

Mỗi loài có ba dáng. Các tệp GLB dùng đơn vị mét, Y hướng lên, gốc tại mặt đất. Tệp chính dành cho cận cảnh. Hai bản có đuôi `-lod1` và `-lod2` giữ bố cục của mỗi bụi và giảm mật độ lưới. Tệp Blender lưu mô hình chi tiết với ảnh gân lá đóng gói bên trong, trục Z thẳng đứng.

## Dựng lại

Đã thử với Blender 4.3.2, NumPy và Pillow trong Python của Blender. Chạy tại thư mục gốc kho mã. Các lệnh sau ghi lại GLB và Blender cho những loài trong danh sách.

```sh
set -e
mkdir -p thu-vien-3d/tep
for loai in su-dai loc-vung muong-hoang-yen ken-hong
do
  blender -b -t 2 --python-exit-code 1 -P tools/hoa-go/build.py -- "$loai"
  blender -b -t 2 --python-exit-code 1 -P tools/hoa-go/blend.py -- "$loai"
done
blender -b -t 2 --python-exit-code 1 -P tools/hoa-go/check.py
```

## Kiểm tra

Mỗi dòng GLB ghi mã dáng, chiều cao theo mét, số chùm đang nở, số cụm quả hoặc quả, số lá hoặc lá chét và số tam giác ở ba mức chi tiết. Với sứ đại, một cặp quả được tính một lần. Với lộc vừng, bộ đếm ghi số chùm quả. Trình xem có góc Gốc, Lá, Nụ, Hoa, Chùm và Quả tùy giai đoạn. Camera cận cảnh giữ nguyên kích thước hình học.

Dòng Contact ghi số phần hình học trong nhóm cành và cuống, số phần thiếu kết nối đến thân, số phiến hoặc lá chét và số phiến thiếu tiếp xúc. Phép thử trên bản chi tiết dùng giao nhau của tam giác và loại trừ gân lá khi kiểm tra cuống. Các bộ phận được tách theo vật liệu, không yêu cầu hàn chung đỉnh.

Sau khi thay đổi hình dáng, kiểm tra các góc soi ở `hoa-go-360` và cập nhật ảnh tương ứng trong `thu-vien-3d/anh`.
