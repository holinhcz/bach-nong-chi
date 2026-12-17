# Phượng vĩ V2 · Bằng lăng rừng V3 · Si Việt V3

Chạy trong thư mục `thu-vien-3d/nguon/cay-coi` ở một bản sao riêng. Các lệnh tạo lại 27 GLB và ghi đè 9 tệp Blender trong `../../tep`. Đặt các GLB đầu vào của cả ba mức chi tiết từ commit `2c2c3c811f3bafd3e43424a920a9818164351ff9` vào `/tmp/cu/thu-vien-3d/tep`. Không dùng bản mới làm đầu vào lần nữa.

```bash
python -m pip install numpy pillow scipy libigl
python phuong_bang_lang_si.py /tmp/cu/thu-vien-3d/tep ../../tep \
  phuong-non phuong-tan-xanh phuong-do \
  bang-lang-than-thang bang-lang-than-doi bang-lang-than-nghieng \
  si-non si-co-thu si-om-da
blender -b --python-exit-code 1 -P kiem_tra_phuong_bang_lang_si.py
for script in phuong-vi/separate.py bang-lang-rung/blend.py si-viet/separate.py
do
  blender -b --python-exit-code 1 -P "$script" || exit 1
done
```

Đã dùng Python 3.12 và Blender 4.3.2. Trình kiểm tra dùng giao bề mặt trên bản cận cảnh để tìm cụm gỗ rời, cuống lá hở và cuống chính của chùm hoa hoặc quả không chạm gỗ. Các bộ phận vẫn là vật thể riêng để chỉnh sửa trong Blender.

Mỗi dáng thể hiện một trạng thái sinh trưởng. Phượng non và Si non chưa mang quả. Phượng tán xanh giữ quả đậu già. Phượng đỏ và Bằng lăng có cả hoa và quả để quan sát. Hoa Si nằm trong cụm hoa dạng quả nên trên cây chỉ thấy phần ngoài của quả.

Các góc soi lấy phạm vi hình học từ `extras` của GLB. Khi xem chi tiết, trình xem nạp bản cận cảnh và chuyển máy ảnh tới mẫu. Hai mức xa giảm độ phức tạp hình học.
