# Vườn hạt V2

Chọn dáng cây trong [nhóm Cây ăn trái](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&v=hat-2). Trên hai dáng trưởng thành, **Soi quả** chuyển giữa năm góc và **Soi hoa** chuyển giữa bốn góc. **Toàn cây** đưa máy ảnh về tán cây.

Các số dưới đây là chỉ số đầu vào của `garden.py`. Dùng LOD 0 khi cần xem hoa, nụ và gân lá, LOD 1 ở tầm trung, LOD 2 ở xa.

| Loài | Cây con | Trưởng thành | Dáng nghiêng | Đặc điểm |
|---|---|---|---|---|
| Điều · *Anacardium occidentale* | 3 | 0 | 6 | Chạc thấp, lá hình trứng ngược, hoa đầu cành, quả thật hình thận nằm bên ngoài quả giả. |
| Ca cao · *Theobroma cacao* | 4 | 1 | 7 | Chạc xòe, lá non màu đồng, hoa và quả có gờ dọc mọc trên thân và cành già. |
| Cà phê vối · *Coffea canephora* | 5 | 2 | 8 | Cặp cành ngang, lá mọc đối, hoa trắng và quả thành chùm ở đốt. |

## Kích thước trong tệp GLB

Đơn vị mét, mặt đất ở Y = 0. Blender chuyển sang trục Z hướng lên. Chiều cao lấy tới đỉnh lá cao nhất ở LOD 0. Chiều dài quả xấp xỉ theo trục chính của từng khối quả, gộp hai dáng trưởng thành.

| Cây | Con | Trưởng thành | Nghiêng | Số quả theo dáng trưởng thành / nghiêng | Chiều dài |
|---|---:|---:|---:|---:|---|
| Điều | 0,92 m | 4,99 m | 4,87 m | 31 / 29 | Quả giả 6,2–9,2 cm, hạt còn vỏ 3,8–4,6 cm |
| Ca cao | 0,85 m | 4,29 m | 4,27 m | 17 / 16 | 14,2–25,5 cm |
| Cà phê vối | 0,69 m | 2,57 m | 2,56 m | 318 / 284 | 1,2–1,6 cm |

Cây được dựng bằng tham số để minh họa hình thái. Hoa và nhiều độ chín cùng xuất hiện để tiện đối chiếu. Số quả phục vụ quan sát và không dùng để ước tính năng suất vườn. Lá dùng vật liệu cắt alpha. Giữ chế độ này khi chuyển sang phần mềm khác.

## Chi tiết V2

- Điều có chạc thấp, bạnh rễ thu gọn, cành trĩu và hạt cong gắn lệch một vai quả giả.
- Ca cao có hai kiểu chạc. Tổng cộng 71 đệm hoa, gồm 27 trên thân và 44 trên cành già.
- Cà phê có 128 đốt mang quả. Lóng cành thay đổi chiều dài, xen đốt trống và đọt mới. Màu chín thay đổi theo chùm.
- Giữ dải kích thước lá ở V1, thêm cuống nổi, mắt cành và sẹo thân. LOD 0 có nhiều tam giác, đặc biệt ở hoa, cuống và hai mặt lá.
- Lưới gỗ có thể tự giao cục bộ tại vài chạc. Tệp dành cho hiển thị. Nếu in 3D, cần xử lý khối trước khi cắt lớp.

## Dựng lại

Cần Python 3 có NumPy, SciPy và Blender 4.3 trên PATH. Từ thư mục chứa mã này, chạy các lệnh sau trong một thư mục đầu ra riêng. Các tệp cùng tên trong thư mục đầu ra sẽ được tạo lại.

```sh
set -e
src="$PWD"
mkdir -p output
cd output
for i in 0 1 2 3 4 5 6 7 8; do
  for level in 0 1 2; do
    python3 "$src/garden.py" "$i" "$level"
  done
done
blender -b --factory-startup --python-exit-code 1 -P "$src/refine.py"
blender -b --factory-startup --python-exit-code 1 -P "$src/focus.py"
python3 "$src/check.py"
blender -b --factory-startup --python-exit-code 1 -P "$src/contacts.py"
blender -b --factory-startup --python-exit-code 1 -P "$src/separate.py"
```

Kết quả ở `output/patch/thu-vien-3d/tep/`. Mã dựng kế thừa cách nối chạc và xuất lưới của [Vườn miệt V3](../vuon-miet/). Bước chọn góc soi dùng phép dò tia trên lưới chi tiết. Bước kiểm tra đo liên kết cuống với cành và quả, kiểm tra va chạm quả, vị trí và số tam giác theo mức chi tiết.
