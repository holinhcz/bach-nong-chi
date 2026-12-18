# Địa y và đất rừng · V1

Trong [Thảm nền](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&v=dy1), chọn mẫu rồi kéo để xoay, chụm hai ngón để xem chi tiết. Mỗi tệp GLB dùng mét và chứa màu đỉnh, bản đồ màu, pháp tuyến và độ nhám. Tệp Blender kèm máy ảnh và hai đèn. Ánh sáng, bóng đổ và phản chiếu thay đổi theo trình xem.

## [Địa y](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=nen-dy-dia-y-than&v=dy1)

- **Đá** có tản dạng vảy, nứt thành ô, xen đĩa quả nhỏ.
- **Thân cây** có tản dạng lá với thùy chồng lên nhau, mép nhăn và đĩa quả nâu.
- **Gỗ mục** có cụm địa y hình chén, cuống rỗng, vảy gốc và đầu quả màu đỏ.

Mô hình minh họa hình thái, chưa định danh đến loài. Giá thể là một phần của mỗi mẫu.

## [Đất rừng](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=nen-dy-dat-rung-am&v=dy1)

Mỗi mẫu là một mảng địa hình độc lập, mép tự nhiên. Khi ghép cảnh, cho phần rìa chìm vào nền hoặc chồng mép giữa các mảng.

- **Đất mùn** lẫn lá đang phân hủy, gỗ vụn, rễ và chồi nhỏ.
- **Đất ẩm** có hai hõm đọng nước, gợn tĩnh trên lưới. Trình xem web mô phỏng bóng tán cây theo góc nhìn.
- **Đất đỏ** có sạn kết von và khe nứt do khô mặt.
- **Đất xói mòn** có hai nhánh nhập rãnh chính, rễ lộ ra và sỏi dồn ở chân dốc.

## Dựng lại từ mã nguồn

Trong [kho mã](https://github.com/holinhcz/bach-nong-chi/tree/main/thu-vien-3d/nguon/dia-y-dat), dùng Python 3 với NumPy, SciPy, Pillow và Blender 4.3. Từ thư mục gốc của kho, dùng thư mục tạm riêng cho các ảnh nguồn.

```sh
src="$PWD/thu-vien-3d/nguon/dia-y-dat"
mkdir -p /tmp/bnc-dia-y-dat
cd /tmp/bnc-dia-y-dat
python3 "$src/prepare.py"
python3 "$src/build.py"
blender -b --factory-startup --python-exit-code 1 -P "$src/blender.py"
python3 "$src/register.py"
```

Có thể thêm chỉ số 0–6 sau build.py để dựng từng GLB theo thứ tự trên. Blender tạo lại các tệp .blend của bộ này, mở lại và kiểm tra hình học cùng ảnh nhúng. Ảnh thẻ lấy từ góc toàn cảnh của trình xem dia-y-dat-360.

## Nguồn vật liệu

Các ảnh quét dưới đây do [Poly Haven phát hành theo CC0](https://polyhaven.com/license). Tên tệp, địa chỉ và mã kiểm tra nằm trong scans.json. Mã dựng điều chỉnh màu, độ nổi, độ nhám và thêm vân cho các chi tiết nhỏ.

- Rico Cilliers — [Lichen Rock](https://polyhaven.com/a/lichen_rock)
- Rob Tuytel — [Tree Bark 03](https://polyhaven.com/a/tree_bark_03), [Rough Wood](https://polyhaven.com/a/rough_wood), [Brown Mud 03](https://polyhaven.com/a/brown_mud_03), [Red Dirt Mud 01](https://polyhaven.com/a/red_dirt_mud_01)
- eye-candy.xyz — [Mud Forest](https://polyhaven.com/a/mud_forest)
- Amal Kumar — [Red Laterite Soil Stones](https://polyhaven.com/a/red_laterite_soil_stones)
