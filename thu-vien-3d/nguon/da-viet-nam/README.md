# Đá Việt Nam · V4

[Mở thư viện](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=dia-chat&v=dc4). Gõ V4 để lọc bộ này, hoặc tìm theo tên, ví dụ “giếng làng”, “đá ong”, “đá dăm 1x2”. Trong khung 3D, vuốt hàng ảnh để tìm dáng, chạm để đổi, dùng hai ngón để phóng to. Có thể dùng phím 1–8 để chọn dáng và phím 0 để trở về góc ban đầu.

| Nhóm | Mã | Loại | Dáng |
| --- | --- | ---: | ---: |
| Đá tự nhiên Việt Nam | 49–63 | 15 | 75 |
| Nông thôn và đồng bằng | 64–77 | 14 | 73 |
| Miền núi Việt Nam | 78–87 | 10 | 50 |
| Đô thị và xây dựng | 88–104 | 17 | 100 |
| Sông nước và ven biển | 105–114 | 10 | 53 |
| Kiến trúc cổ Việt Nam | 115–124 | 10 | 50 |

V4 dựng lại 401 dáng thuộc 76 loại. Các mã 01–48 giữ nguyên 144 dáng [V2](../dia-chat/). Mỗi tệp có một mức chi tiết. Đơn vị trong GLB và Blender là mét. Kích thước hiển thị là hộp bao toàn mẫu, kể cả khi mẫu là cụm nhiều viên.

Đây là mô hình tạo theo tham số để ghép cảnh. Địa danh, cỡ đá và kiểu kiến trúc mang tính gợi tả. Không dùng để nhận diện khoáng vật, xác thực nguồn gốc đá hay đo đạc di tích. Các chi tiết như vệt nước, tảo, rêu và rỗ nhỏ được thể hiện trên bề mặt. Từng bộ phận là một khối kín. Các khối ghép có thể ăn vào nhau ở chỗ tiếp xúc, ví dụ đá và vữa, rễ và tảng đá. Chưa mô phỏng tải trọng hoặc dòng nước.

Ảnh xem trước dùng chính GLB và trình xem WebGL của trang. Blender có thể cho độ sáng và màu khác tùy môi trường và quản lý màu. Các ảnh vật liệu nguồn CC0 của Poly Haven và tác giả được ghi trong [tài liệu nguồn](../dia-chat/README.md#nguồn-và-kiểm-tra).

## Các điểm thay đổi trong V4

- Mã và đường dẫn của 401 dáng được giữ nguyên. Hình bao và vị trí chi tiết có thay đổi. Nếu đã dùng V3 trong cảnh, kiểm tra lại mặt đất, khoảng cách và vị trí tiếp giáp khi thay tệp.
- Tách hình học vỉa sét, nếp gneiss, than vỡ và đá vôi. Cuội kết có các viên lộ trên khối mẹ. Tường xếp khan có đá chèn. Kè biển và mái đê có tiết diện riêng.
- Nền bùn, cát và đá nghiền dùng mặt lưới có cao độ biến thiên. Chân viên đá được đặt theo tam giác nền tại chỗ. Vỏ sò có mặt lõm. Trình xem có thước tỷ lệ tự thay đổi theo mức thu phóng ở nhóm đá rải, sỏi và đá dăm. Cỡ hạt là danh nghĩa.
- Hoa trán bia được tạo trực tiếp trên lưới của mặt bia. Góc bờ, bậc ao, rãnh dây giếng, khớp vòm cổng và hai đầu cầu có hình học mới. Khi ghép giếng, cần khoét nền bên dưới lòng giếng.
- Mỗi tệp dùng ba ảnh vật liệu và màu đỉnh. Sắc thái thay đổi theo ánh sáng. Các dáng là tài sản dựng cảnh độc lập, chưa đóng gói bộ địa hình, nước hoặc cảnh hoàn chỉnh.

## Dựng và kiểm tra

Dùng các phụ thuộc của V2, chạy từ thư mục này. Các lệnh dựng ghi đè tệp cùng tên. Để dựng riêng một loại, thêm mã số như 71 sau tên chương trình Python hoặc preview.cjs. Với Blender, thêm hai dấu gạch ngang rồi đến số loại. Chạy catalogue.py sau khi thay đổi tên hoặc danh sách trong vietnam.py.

```bash
export OPENBLAS_NUM_THREADS=1 VTK_SMP_MAX_THREADS=1
python3 -B build.py
python3 -B check_vn.py
blender -b --factory-startup --python-exit-code 1 -P folds.py
blender -b --factory-startup --python-exit-code 1 -P blender_vn.py
python3 -B catalogue.py
node preview.cjs
node test.cjs
```

check_vn.py kiểm tra lưới, thể tích có hướng, kích thước và mặt nền. folds.py kiểm tra giao cắt bên trong mỗi bộ phận, bỏ qua các tiếp điểm và mặt gần đồng phẳng. blender_vn.py mở lại tệp, kiểm tra ba ảnh được đóng gói và đối chiếu vị trí đỉnh của từng tam giác với GLB. test.cjs thử bộ lọc, các nút đổi dáng và tải tệp trên một số mẫu. Dùng đối số live để thử trên GitHub Pages.

## Phát hành V4 trên GitHub Pages

Git giữ đủ 401 cặp GLB và Blender. Để giảm dung lượng trang, `_config.yml` loại các cặp này khỏi gói Jekyll. Trên holinhcz.github.io, trình xem và nút tải lấy tệp từ commit `cda86b65203208205b1188baa119b06941f93036` qua raw.githubusercontent.com. Nút dự phòng dùng nhánh main. Các địa chỉ trang xem vẫn giữ mã mẫu cũ. Đường dẫn nhị phân trực tiếp dưới Pages cho mã 49–124 được thay bằng đường dẫn GitHub. Máy dựng cục bộ vẫn đọc thư mục tep.

Khi phát hành mô hình thay thế, đẩy các tệp lên Git trước, sau đó cập nhật mã commit trong thu-vien-3d/index.html và dia-chat-360/viewer.js. Đổi phiên bản script để tránh dùng bộ nhớ đệm cũ.
