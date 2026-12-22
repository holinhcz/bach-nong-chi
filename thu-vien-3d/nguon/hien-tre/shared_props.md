# Đồ dùng chung cho ba nhà tranh

Ba tệp glTF trong `thu-vien-3d/tep` tham chiếu cùng `nha-tranh-do-chung.bin`. Mỗi tệp có thêm một bộ đệm riêng cho hình học đặc thù. Giữ các tệp này cùng thư mục. Các bản tải Blender, GLB đầy đủ và ZIP vẫn tự chứa dữ liệu.

## Sửa một món dùng chung

Dựng từ nguồn của nhà ba gian với các hàm trong `hien-tre/house.py`. Các tọa độ đích trong `offsets()` là mét trên mặt bằng Blender. Khi thay đổi bố cục gốc, cập nhật cả các mốc dịch chuyển. Giữ tên node ổn định và cập nhật nhóm con trong `mat-bang.json` nếu tách thêm chi tiết.

Từ thư mục gốc, đặt STUDIO tới thư mục làm việc có tex của nhà ba gian. Lệnh sau xuất đồ dùng một lần và giữ nguyên GLB kiến trúc.

```sh
export STUDIO=/path/to/ba-gian/studio
python3 thu-vien-3d/nguon/hien-tre/detail_maps.py
PROPS_ONLY=1 RENDER=0 SAVE=0 blender -b --factory-startup --python-exit-code 1 -P thu-vien-3d/nguon/ba-gian/run.py
python3 thu-vien-3d/nguon/hien-tre/shared_props.py --master "$STUDIO/nha-dat-ba-gian-do-dac.glb"
```

Tham số `--master` lấy lại phên nhỏ và nền cỏ từng nhà từ bộ hiện hành. Khi cần thay cả các phần này, dùng `--pack DIR` với ba GLB nguồn trong DIR. Dùng `--unpack DIR` để xuất ba GLB tạm cho các công cụ khác.

Để tạo lại bản tải, chạy run.py từng nhà với BUILD=0 SAVE=1 RENDER=0, sau đó dựng thumbnail và chạy catalogue.py cho hai nhà có ZIP. Khi phát hành, trỏ revision của trình xem đến cùng commit chứa các glTF, BIN và tệp tải. Không đưa GLB đồ đạc tạm vào kho.
