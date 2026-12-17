# Cỏ và hoa miền quê Việt Nam

Sáu loài, mỗi loài có ba dáng. Mã `non` là bụi non, `no` là lúc trổ bông hoặc nở hoa và `gia` là lúc có hạt hoặc quả. Cỏ may có thân bò và chùm hạt có râu, cỏ đuôi chồn có bông trụ, lau có chùm tơ phân nhánh. Xuyến chi có quả bế mang móc, mua có quả nứt, sim có quả mọng còn đài.

Các mô hình minh họa đặc điểm nhận dạng và sự khác biệt theo tuổi. Kích thước, mật độ hoa, màu lá và tỷ lệ cây già có hoa muộn được chọn để dựng cảnh.

## Tạo lại mô hình

Chạy tại gốc kho trên bản sao làm việc. Lệnh ghi đè tệp tương ứng trong `thu-vien-3d/tep`. Dùng Blender 4.3.2 có NumPy và Pillow trong môi trường Python của Blender.

```bash
set -e
mkdir -p thu-vien-3d/tep
for loai in co-may co-duoi-chon xuyen-chi co-lau hoa-mua hoa-sim
do
  blender -b -t 2 --python-exit-code 1 -P tools/bui-hoa/build.py -- "$loai"
  blender -b -t 2 --python-exit-code 1 -P tools/bui-hoa/blend.py -- "$loai"
done
blender -b -t 2 --python-exit-code 1 -P tools/bui-hoa/check.py
```

Đơn vị là mét. GLB dùng trục Y hướng lên, Blender dùng Z hướng lên. Tệp Blender đóng gói ảnh vật liệu và chia theo thân, cành và cuống, lá, bông hoặc quả tùy dáng. Bản chi tiết chứa vùng soi trong `extras`. Hai bản `-lod1` và `-lod2` giảm mặt lưới, số sợi tơ và chi tiết trong bông. Chọn góc soi sẽ nạp lại bản chi tiết.

Trình kiểm tra đối chiếu số bông và quả giữa các mức, chỉ mục, pháp tuyến, tọa độ ảnh và phạm vi soi. Với bản chi tiết, mỗi phiến lá hoặc lá chét phải có tam giác giao với phần thân, bẹ hoặc cuống. Phép thử này không kiểm tra hàn đỉnh hoặc loại trừ mọi giao cắt giữa các lá.

Mở `bui-hoa-360/?mon=hoa-mua-no` qua máy chủ HTTP để xem một mẫu. Trong bảng tùy chỉnh có các liên kết tải từng tệp và nút tạo ZIP gồm chín GLB của loài đang xem.
