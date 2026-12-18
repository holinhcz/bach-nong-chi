# Vườn miệt V3

[Mở nhóm Cây ăn trái](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&v=miet-3). Chọn dáng cây ở dưới và mức chi tiết ở trên. Khi cây có trái, **Soi quả** đưa máy ảnh đến một trong năm trái trên cây. **Quả tiếp** chuyển trái, **Toàn cây** trả máy ảnh về vị trí cũ.

| Loài | Cây con | Trưởng thành | Dáng nghiêng | Chi tiết |
|---|---|---|---|---|
| [Vú sữa Lò Rèn](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&mon=vu-sua-lo-ren) | 3 | 0 | 6 | Mặt dưới lá màu đồng, quả tròn xanh sữa phớt hồng, sẹo nhụy hình sao |
| [Mãng cầu xiêm](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&mon=mang-cau-xiem) | 4 | 1 | 7 | Trái bất đối xứng trên thân và cành già, gai mềm cong trên từng ô |
| [Sa pô chê](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-an-trai&mon=sa-po-che) | 5 | 2 | 8 | Lá mọc dày ở ngọn, vỏ trái nâu nhám, hai vòng lá đài |

Các số trong bảng là chỉ số mẫu trong `variants.json`. Cả chín dáng đều dùng mét. GLB dùng trục Y hướng lên, Blender dùng trục Z hướng lên. Đặt gốc cây ở mặt đất để rễ chìm một phần. Ảnh vân thân và lá được nhúng trong tệp. Giữ chế độ cắt alpha cho lá khi nhập vào game. Nền và ánh sáng do trình xem tạo.

GLB không hậu tố và tệp Blender dùng lưới chi tiết. Bản `-lod1` dành cho tầm trung và `-lod2` dành cho tầm xa. Các mức nhẹ giữ vị trí quả và giảm số lá, nhánh nhỏ cùng chi tiết vỏ. Nút ZIP trong trình xem đóng gói chín GLB của một loài. Tải Blender riêng ở thanh thư viện.

## Thay đổi trong V3

Cả chín cây đều được dựng lại. Các rễ nổi có độ chìm khác nhau và phần gốc loe theo hướng cây nghiêng. Mắt cành, sẹo cũ, rêu và vết nứt thay đổi theo dáng và tuổi. Cây con có chồi bên và ngọn riêng theo từng loài.

Mỗi cành chính ở cây lớn có 5–8 nhánh, mỗi nhánh có 2–5 nhánh nhỏ. Tán có thêm chồi trong, vài đoạn cành tàn và các đầu cành trĩu xuống. Tầng thấp của mãng cầu xiêm được hạ xuống. Vú sữa bớt ánh đồng. Lá sa pô chê tập trung ở đầu chồi.

Mã dựng giữ thang kích thước phiến lá V2. Vị trí, số lá, góc xoay và độ rủ thay đổi. Hai mức nhẹ giảm bớt lá và số mặt nhưng bỏ hệ số phóng đại lá cũ, nên tán ở xa có thể thưa hơn.

Vẫn có 163 quả. So với V1, hệ số tăng kích thước vú sữa là 18%, mãng cầu xiêm 12% và sa pô chê 25% để dễ quan sát. Một số quả vượt khoảng kích thước thường gặp. Các chi tiết mới gồm cuống thay đổi theo tải, sẹo nhụy nhỏ, gai không đều và lớp vỏ nâu mờ. Kích thước quả danh định giữ theo V2.

Ở mức **V3 · Chi tiết**, chọn **Soi hoa** để xem hoa và nụ. Các cây mang quả có một hoặc nhiều góc cận hoa tùy độ che khuất. Hoa nhỏ được lược ở hai mức nhẹ. Dùng **Toàn cây** để quay lại. Cây con chưa ra hoa, kết quả.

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
