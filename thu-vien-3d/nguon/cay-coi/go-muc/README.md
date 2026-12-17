# Gỗ mục trong rừng ẩm · V1

[Xem bộ gỗ mục trong thư viện](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=go-muc-than-gay&v=go-1) · [Tải ba mẫu](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Go-muc-V1.zip)

![Thân gãy, thân rỗng và gốc mục trong trình xem](Go-muc-V1.jpg)

| Mẫu | Kích thước phủ bì ở mức Chi tiết, dài × rộng × cao (m) | Số tam giác Chi tiết / LOD 1 / LOD 2 |
|---|---|---|
| [Thân gãy](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=go-muc-than-gay&v=go-1) | 1,82 × 0,56 × 0,66 | 133.812 / 52.704 / 15.620 |
| [Thân rỗng](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=go-muc-than-rong&v=go-1) | 1,46 × 0,66 × 0,59 | 182.168 / 71.980 / 21.892 |
| [Gốc mục](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=go-muc-goc-muc&v=go-1) | 1,18 × 1,03 × 0,84 | 207.020 / 80.784 / 23.744 |

## Xem và ghép cảnh

Thân gãy có ba cành cụt, lõi đặc với vết rạn theo thớ. Thân rỗng có cửa bên thông với hai đầu và cụm nấm bám ở một bên. Gốc đứng có sáu bạnh rễ, lòng sâu và đáy kín. Kích thước được chọn cho cảnh rừng ẩm, không dựa trên phép đo một loài cây cụ thể.

Kéo để xoay, cuộn hoặc chụm hai ngón để thu phóng, giữ Shift khi kéo để dịch. Chọn nút hình lớp để xem cận đầu gỗ, cấu trúc và chân gỗ. Có thể ẩn rêu và túi bào tử hoặc vỏ bong và nấm. Phím 1, 2 và 3 đổi mẫu. Phím 0 đưa góc máy về ban đầu.

GLB dùng mét, trục Y hướng lên và màu đỉnh COLOR_0. Đặt gốc tọa độ lên mặt đất. Dùng vật liệu hai mặt cho lá rêu và dải vỏ mỏng. Các bộ phận cắm vào thân tại điểm bám, phù hợp để ghép cảnh. Gỗ không phải một khối đặc duy nhất để in 3D. Blender dùng lưới Chi tiết, có đối tượng riêng theo từng bộ phận. Trình xem web thêm ánh sáng, bóng và vân nhỏ, nên màu sắc có thể khác trong Blender.

Sau khi giải nén, mở máy chủ cục bộ từ thư mục chứa go-muc-360 bằng lệnh `python3 -m http.server 3000 --bind 127.0.0.1`. Mở [trình xem](http://127.0.0.1:3000/go-muc-360/).

## Dựng lại và kiểm tra

Chạy trong thư mục này với Python 3, NumPy, Blender 4.3, Node.js, Playwright và Chromium. Lệnh dựng thay thế các tệp mẫu cùng tên.

```bash
python3 timber.py
python3 check.py
blender -b --factory-startup --python-exit-code 1 -P contact.py
blender -b --factory-startup --python-exit-code 1 -P blend.py
node preview.cjs all details
node test.cjs standalone
```

Chương trình kiểm tra đối chiếu mép nối phần gỗ sau khi ghép tọa độ ở độ chính xác 0,001 mm, kiểm tra tam giác, pháp tuyến và điểm chạm mặt đất. Kiểm tra trong Blender xét giao cắt của các tam giác không chung đỉnh trong từng phần gỗ, các điểm bám và phần bên trong hốc. Blender mở lại từng tệp để so lưới với GLB. Ở kho đầy đủ, chạy thêm `node test.cjs` để thử thư viện.
