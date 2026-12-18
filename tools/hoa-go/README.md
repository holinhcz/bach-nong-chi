# Bốn loài cây hoa thân gỗ Việt Nam

Mỗi loài có ba dáng. Các tệp GLB dùng đơn vị mét, Y hướng lên, gốc tại mặt đất. Tệp chính dành cho cận cảnh. Hai bản có đuôi `-lod1` và `-lod2` giữ bố cục của mỗi cây và giảm mật độ lưới. Tệp Blender lưu mô hình chi tiết với ảnh gân lá đóng gói bên trong, trục Z thẳng đứng.

## Dựng lại

Đã thử với Blender 4.3.2, NumPy, Pillow, SciPy và fast-simplification 0.2.0 trong Python của Blender. Nếu dùng thư mục gói riêng, đặt PYTHONPATH trỏ tới thư mục đó. Chạy tại thư mục gốc kho mã. Các lệnh sau ghi lại GLB và Blender cho những loài trong danh sách.

```sh
set -e
mkdir -p thu-vien-3d/tep
for loai in su-dai loc-vung muong-hoang-yen ken-hong
do
  blender --python-use-system-env -b -t 2 --python-exit-code 1 -P tools/hoa-go/build.py -- "$loai"
  blender --python-use-system-env -b -t 2 --python-exit-code 1 -P tools/hoa-go/blend.py -- "$loai"
done
blender --python-use-system-env -b -t 2 --python-exit-code 1 -P tools/hoa-go/check.py
```

## Thân và cành V2

Nút Trunk gồm cả rễ, thân và các cấp cành. Đường tâm cong của nhánh bắt đầu tại một nút trên cành mẹ. Đường kính và hướng ban đầu phụ thuộc bán kính cùng tiếp tuyến tại nút. Sau khi hợp nhất các thể tích bằng OpenVDB, chương trình tạo rãnh vỏ và sẹo, sau đó giảm lưới. Nút Twigs chứa cuống. Trong trình xem, chọn Cành để ẩn tán và Chạc để đưa máy ảnh tới chạc chính đầu tiên.

## Kiểm tra

Dòng Wood ghi số thành phần liên thông của lưới gỗ đã xuất, số cành của ba cấp, tỷ số đường kính con trên mẹ lớn nhất và góc phân nhánh lớn nhất tính bằng độ. Hai số cuối đo trên khung dựng trước khi hợp nhất bề mặt, không tính rễ.

Mỗi dòng GLB ghi mã dáng, chiều cao theo mét, số chùm đang nở, số cụm quả hoặc quả, số lá hoặc lá chét và số tam giác ở ba mức chi tiết. Với sứ đại, một cặp quả được tính một lần. Với lộc vừng, bộ đếm ghi số chùm quả. Trình xem có góc Gốc, Cành, Chạc, Lá, Nụ, Hoa, Chùm và Quả tùy giai đoạn. Camera cận cảnh giữ nguyên kích thước hình học.

Dòng Contact ghi số phần hình học trong nhóm cuống, số phần thiếu kết nối đến thân, số phiến hoặc lá chét và số phiến thiếu tiếp xúc. Phép thử trên bản chi tiết dùng giao nhau của tam giác, kiểm tra thêm vị trí cuống nằm chìm so với mặt vỏ gần nhất và loại trừ gân lá khi kiểm tra cuống. Các bộ phận được tách theo vật liệu, không yêu cầu hàn chung đỉnh.

Sau khi thay đổi hình dáng, kiểm tra các góc soi ở `hoa-go-360` và cập nhật ảnh tương ứng trong `thu-vien-3d/anh`.
