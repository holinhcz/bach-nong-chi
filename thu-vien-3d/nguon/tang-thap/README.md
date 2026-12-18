# Tầng thấp rừng nhiệt đới V1

Mười mẫu dùng trong cảnh rừng Việt Nam. Kích thước tham khảo theo mét, trục đứng Z trong Blender, Y trong GLB. Gốc nằm ở giữa khung bao theo mặt đất. Mỗi nhóm quả gồm nhiều chi tiết có thể tách bằng Separate by Loose Parts trong Blender.

| Nhóm | Thành phần |
| --- | --- |
| [Dương xỉ](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=tang-duong-xi-bui&v=tt1) | Đọt non cuộn, bụi trưởng thành và bụi có lá già |
| [Cỏ rừng và cây thân thảo](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=tang-than-thao-co&v=tt1) | Bụi cỏ có bông, ráy, môn rừng và dong rừng |
| [Quả và hạt rụng](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=tang-qua-hat-tram&v=tt1) | Quả trám đen và hạch, hạt lim xanh và mảnh vỏ quả, quả rừng mục minh họa |

Các mẫu được dựng bằng đường cong, mặt lưới, bản đồ màu, pháp tuyến và độ nhám sinh bằng mã. Dương xỉ lấy dạng lá lược, lá già có ổ túi bào tử ở mặt dưới. Ráy có khe gốc lá mở. Môn có cuống đính vào mặt dưới phiến. Tỉ lệ và màu mang tính minh họa. Các mặt lá mỏng hiển thị hai phía, phù hợp ghép cảnh. Khi đặt trên nền dốc cần căn theo mặt đất. Ánh sáng Blender và WebGL có thể khác nhau.

## Dựng lại

Dùng Python 3 với NumPy, SciPy, Pillow và Blender 4.3. Chạy từ thư mục này.

```sh
python3 -B build.py
blender -b --factory-startup --python-exit-code 1 -P blender.py
python3 -B register.py
```

Có thể truyền chỉ số từ 0 tới 9 cho build.py để chỉ tạo lại một mẫu. Blender mở lại từng tệp để đối chiếu đỉnh, số tam giác, UV, màu và ảnh nhúng. Các ảnh đại diện trong thu-vien-3d/anh được chụp từ góc mở của trình xem tang-thap-360 rồi thu về 780 × 480. Khi thay tài sản, cập nhật mã phiên bản trong register.py và trình xem.
