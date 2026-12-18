# Vườn miệt V1

[Mở nhóm Cây ăn trái](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&v=miet-1). Chọn dáng cây ở dưới và mức chi tiết ở trên. Khi cây có trái, **Soi quả** đưa máy ảnh đến một trong năm trái trên cây. **Quả tiếp** chuyển trái, **Toàn cây** trả máy ảnh về vị trí cũ.

| Loài | Cây con | Trưởng thành | Dáng nghiêng | Chi tiết |
|---|---|---|---|---|
| [Vú sữa Lò Rèn](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&mon=vu-sua-lo-ren) | 3 | 0 | 6 | Mặt dưới lá màu đồng, quả tròn xanh sữa phớt hồng, sẹo nhụy hình sao |
| [Mãng cầu xiêm](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&mon=mang-cau-xiem) | 4 | 1 | 7 | Trái bất đối xứng trên thân và cành già, gai mềm cong trên từng ô |
| [Sa pô chê](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&mon=sa-po-che) | 5 | 2 | 8 | Lá mọc dày ở ngọn, vỏ trái nâu nhám, hai vòng lá đài |

Các số trong bảng là chỉ số mẫu trong `variants.json`. Cả chín dáng đều dùng mét. GLB dùng trục Y hướng lên, Blender dùng trục Z hướng lên. Đặt gốc cây ở mặt đất để rễ chìm một phần. Ảnh vân thân và lá được nhúng trong tệp. Giữ chế độ cắt alpha cho lá khi nhập vào game. Nền và ánh sáng do trình xem tạo.

GLB không hậu tố và tệp Blender dùng lưới chi tiết. Bản `-lod1` dành cho tầm trung và `-lod2` dành cho tầm xa. Các mức nhẹ giữ vị trí quả và giảm số lá, nhánh nhỏ cùng chi tiết vỏ. Nút ZIP trong trình xem đóng gói chín GLB của một loài. Tải Blender riêng ở thanh thư viện.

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
blender -b --factory-startup --python-exit-code 1 -P "$src/focus.py"
python3 "$src/check.py"
blender -b --factory-startup --python-exit-code 1 -P "$src/contacts.py"
blender -b --factory-startup --python-exit-code 1 -P "$src/separate.py"
```

Kết quả ở `output/patch/thu-vien-3d/tep/`. Mã dựng kế thừa cách nối chạc và xuất lưới của [Vườn xanh V2](../vuon-xanh/). Bước chọn góc soi dùng phép dò tia trên lưới chi tiết. Bước kiểm tra đo liên kết cuống với cành và quả, kiểm tra va chạm quả, vị trí và số tam giác theo mức chi tiết.
