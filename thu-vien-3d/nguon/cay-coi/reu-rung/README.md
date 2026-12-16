# Rêu rừng V1 · Thảm nền rừng nhiệt đới

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=reu-rung-dem&v=reu-1) · [Xoay 360°](https://holinhcz.github.io/bach-nong-chi/reu-rung-360/?v=reu-1) · [Tải cả bộ](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Reu-rung-V1.zip)

![Năm dạng rêu và chi tiết túi bào tử](Reu-rung-V1.jpg)

Các dáng mô phỏng cách mọc của rêu để ghép cảnh rừng ẩm. Tên mẫu mô tả hình thái. Mẫu 05 thể hiện giai đoạn sinh sản. Bộ này chưa định danh đến loài.

| Dáng | Ngang × cao × sâu (mm) | Tam giác chi tiết / vừa / xa | Gợi ý đặt mẫu |
|---|---|---|---|
| [Đệm](https://holinhcz.github.io/bach-nong-chi/reu-rung-360/?mon=reu-rung-dem&v=reu-1) | 89,5 × 30,8 × 68,4 | 90.920 / 25.828 / 3.730 | Gối rêu tròn ở hốc chân rễ |
| [Bò](https://holinhcz.github.io/bach-nong-chi/reu-rung-360/?mon=reu-rung-bo&v=reu-1) | 101,6 × 12,8 × 63,8 | 89.484 / 29.044 / 5.816 | Đường loang thấp dọc gỗ mục |
| [Sao](https://holinhcz.github.io/bach-nong-chi/reu-rung-360/?mon=reu-rung-sao&v=reu-1) | 77,6 × 23,5 × 63,7 | 31.892 / 10.868 / 3.560 | Chồi dạng sao ở rìa mảng đất ẩm |
| [Lông chim](https://holinhcz.github.io/bach-nong-chi/reu-rung-360/?mon=reu-rung-long-chim&v=reu-1) | 94,2 × 28,8 × 62,4 | 124.632 / 44.012 / 5.004 | Nhánh xòe hai bên trục ở chỗ râm |
| [Mang túi bào tử](https://holinhcz.github.io/bach-nong-chi/reu-rung-360/?mon=reu-rung-bao-tu&v=reu-1) | 96,4 × 46,1 × 60,7 | 79.188 / 25.068 / 6.934 | 37 túi xanh đến nâu đỏ để xem gần |

## Sử dụng

Kéo để xoay, chụm hai ngón hoặc lăn chuột để thu phóng. Dùng hai ngón hoặc Shift khi kéo để dịch hình. Phím 1–5 chọn dáng. Bảng tùy chỉnh có góc sát đất, chồi và nhìn từ trên. Mẫu cuối có thêm góc xem túi bào tử và công tắc ẩn cuống cùng túi.

GLB dùng mét, trục Y hướng lên. Đáy phẳng ở Y = 0. Giữ màu đỉnh COLOR_0 và vật liệu hai mặt khi nhập vào phần mềm khác. Trong Blender, các phần được tách thành đối tượng và hiển thị màu bằng chế độ xem vật liệu. Trên đá hoặc gỗ cong, uốn cả mảng cùng nhau theo mặt đỡ bằng lưới biến dạng Lattice. Tránh chỉ uốn riêng phần đệm gốc vì chồi dễ tách khỏi đệm.

Bản chi tiết dành cho tiền cảnh. Khi rải nhiều mảng, dùng LOD 1 hoặc LOD 2 kết hợp bản sao liên kết. Mức xa lược lá nhỏ, đơn giản hóa nhánh và giảm mật độ chồi. Chưa đo tốc độ trong cảnh rừng trên thiết bị thật.

Sau khi giải nén ZIP, chạy `python3 -m http.server 3000 --bind 127.0.0.1` tại thư mục chứa `reu-rung-360` và mở [trình xem cục bộ](http://127.0.0.1:3000/reu-rung-360/).

## Dựng lại

Chạy trong thư mục này với Python 3, NumPy, SciPy, Blender 4.3, Node.js, Playwright và Chromium. Có thể đặt biến CHROMIUM_PATH. Các lệnh dựng sẽ thay thế các tệp tương ứng.

```bash
python3 moss.py
python3 check.py
blender -b --factory-startup --python-exit-code 1 -P blend.py
node preview.cjs all details
node test.cjs standalone
```

Lệnh `python3 moss.py 0` chỉ dựng dáng đầu tiên ở ba mức. Các dáng đánh số 0–4 theo thứ tự trong bảng. Kiểm tra hình học xét kích thước, mặt suy biến, pháp tuyến, chỉ số mặt, độ kín của thân, túi và đệm. Tệp Blender được mở lại để đối chiếu tọa độ từng mặt với GLB. Trong kho mã, chạy thêm `node test.cjs` để thử thư viện và thanh tải tệp.
