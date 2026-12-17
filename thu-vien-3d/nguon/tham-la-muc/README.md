# Thảm lá mục V1

[Mở thảm lá mục](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=la-muc-kho-day&v=la1)

| Mã | Dạng | Lá nguyên phiến hoặc còn khung |
|---|---|---:|
| la-muc-kho-thua | Lá khô rải thưa | 11 |
| la-muc-kho-day | Lá khô phủ dày | 63 |
| la-muc-sau-mua | Lá ẩm sau mưa | 25 |
| la-muc-lo-gan | Lá mục lộ gân | 16 |
| la-muc-mun-canh | Lá mục xen cành và mùn | 33 |

Bốn dạng đầu ghép trực tiếp lên mặt đất có sẵn. Mẫu cuối kèm mảng đất mùn, hạt đất và ba cành gãy. Mỗi mảng rộng khoảng 60–65 cm, dùng mét. Có thể xoay từng mảng quanh trục thẳng đứng và xếp lệch nhau. Nên điều chỉnh các mép khi đặt trên đất dốc.

Phiến lá là lưới hai mặt có UV. Giữ chế độ cắt theo alpha để thấy phần lá mất mô và lỗ sâu ăn. Cuống, gân giữa và một số gân bên lộ ra là lưới riêng. Gân nhỏ, sắc tố và nếp lấm tấm dùng ảnh vật liệu tạo theo thuật toán. Độ cao tiếp xúc lấy theo mặt đỡ trên lưới 1 mm, có thể còn giao nhau ở các mép. Hình lá gợi tả tán rừng nhiệt đới, không dùng để định danh loài. Giọt nước trong trình xem dùng phản sáng gần đúng. Blender dùng vật liệu truyền sáng, có thể khác màu khi đổi môi trường.

## Tạo lại

Tại thư mục nguồn này, dùng Python với NumPy, SciPy, Pillow và Blender 4.3.2. Tệp đầu ra cùng tên được cập nhật khi chạy. Ảnh vật liệu trung gian được ghi trong thư mục làm việc.

```sh
python3 -B atlas.py
python3 -B build.py
blender -b --factory-startup --python-exit-code 1 -P blender.py
python3 -B register.py
```

Blender mở lại các tệp sau khi lưu và kiểm tra đỉnh, số mặt, UV, màu đỉnh và ảnh đã nhúng. Tệp GLB và Blender được lưu trong thư mục tep. Bản công khai tải từ GitHub, tách khỏi gói Pages. Ảnh thu nhỏ lấy từ chính trình xem WebGL.
