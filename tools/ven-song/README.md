# Thực vật ven sông

Bảy loài, mỗi loài có ba dáng riêng. Ba mức chi tiết của một dáng dùng cùng hệ tọa độ và cùng bố cục. Mô hình dùng đơn vị mét. Trong GLB, trục Y hướng lên. Với rau mác, rau muống nước và lục bình, mặt nước tham chiếu ở Y = 0. Trong Blender, trục đứng là Z. Hiệu ứng nước chỉ có trong trình xem `ven-song-360`.

## Dựng lại

Đã chạy với Blender 4.3.2 có NumPy và Pillow trong môi trường Python của Blender. Chạy tại thư mục gốc kho mã. Các lệnh sẽ ghi lại tệp mô hình của những loài trong vòng lặp.

```sh
set -e
mkdir -p thu-vien-3d/tep
for loai in lau-bai say-song co-nen rau-mac rau-muong-nuoc luc-binh dien-dien
do
  blender -b -t 2 --python-exit-code 1 -P tools/ven-song/build.py -- "$loai"
  blender -b -t 2 --python-exit-code 1 -P tools/ven-song/blend.py -- "$loai"
done
blender -b -t 2 --python-exit-code 1 -P tools/ven-song/check.py
```

Tệp GLB chính có độ chi tiết cao nhất. Hai bản `-lod1` và `-lod2` giảm số tam giác khi nhìn xa. Mỗi tệp Blender chứa bản chi tiết cao. Script chuyển đổi mở lại tệp đã lưu để kiểm tra.

## Kiểm tra

Mỗi dòng GLB trong báo cáo ghi mã dáng, chiều cao trên mốc 0 theo mét, số bông hoặc hoa nở, số quả, số lá hoặc lá chét và số tam giác ở từng mức chi tiết. Phép thử tiếp xúc hình học của lá với thân, bẹ hoặc cuống không yêu cầu hàn chung đỉnh.

Sau khi thay đổi hình dáng, kiểm tra lại góc soi và cập nhật ảnh thu nhỏ trong `thu-vien-3d/anh` cùng thông tin trong danh mục.
