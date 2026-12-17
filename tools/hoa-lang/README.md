# Bảy loài hoa làng quê Việt Nam

Mỗi loài có ba dáng. Các tệp GLB dùng đơn vị mét, Y hướng lên, gốc tại mặt đất. Tệp chính dành cho cận cảnh. Hai bản có đuôi `-lod1` và `-lod2` giữ bố cục của mỗi bụi và giảm mật độ lưới. Tệp Blender lưu mô hình chi tiết với ảnh gân lá đóng gói bên trong, trục Z thẳng đứng.

## Dựng lại

Đã thử với Blender 4.3.2, NumPy và Pillow trong Python của Blender. Chạy tại thư mục gốc kho mã. Các lệnh sau ghi lại GLB và Blender cho những loài trong danh sách.

```sh
set -e
mkdir -p thu-vien-3d/tep
for loai in dam-but hoa-giay trang-do hoa-nhai mao-ga van-tho bim-bim
do
  blender -b -t 2 --python-exit-code 1 -P tools/hoa-lang/build.py -- "$loai"
  blender -b -t 2 --python-exit-code 1 -P tools/hoa-lang/blend.py -- "$loai"
done
blender -b -t 2 --python-exit-code 1 -P tools/hoa-lang/check.py
```

## Kiểm tra

Mỗi dòng GLB ghi mã dáng, chiều cao theo mét, số hoa hoặc cụm hoa đang nở, số bộ phận ở giai đoạn sau hoa, số phiến lá hoặc lá chét và số tam giác của ba mức chi tiết. Với hoa giấy, một cụm gồm ba lá bắc và ba hoa ống. Trang đỏ được đếm theo chùm. Trường `fruitCount` dùng cho quả trang đỏ và bìm bìm, đầu hạt mào gà và vạn thọ, lá bắc già hoa giấy hoặc hoa tàn dâm bụt và nhài. Chọn Nụ, Hoa, Lá hoặc tên bộ phận tương ứng trong trình xem để kiểm tra từng chi tiết.

Dòng Contact ghi số phần hình học trong nhóm cành, cuống và gai, số phần thiếu kết nối đến thân, số phiến hoặc lá chét và số phiến thiếu tiếp xúc. Phép thử trên bản chi tiết dùng giao nhau của tam giác và loại trừ gân lá khi kiểm tra cuống. Các bộ phận được tách theo vật liệu, không yêu cầu hàn chung đỉnh.

Sau khi thay đổi hình dáng, kiểm tra các góc soi ở `hoa-lang-360` và cập nhật ảnh tương ứng trong `thu-vien-3d/anh`.
