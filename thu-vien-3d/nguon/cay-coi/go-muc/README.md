# Gỗ mục trong rừng ẩm · V3

[Xem bộ gỗ mục trong thư viện](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=go-muc-than-gay&v=go-3) · [Tải ba mẫu](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Go-muc-V3.zip)

![Thân gãy, thân rỗng và gốc mục trong trình xem](Go-muc-V3.jpg)

| Mẫu | Kích thước phủ bì ở mức Chi tiết, dài × rộng × cao (m) | Số tam giác Chi tiết / LOD 1 / LOD 2 |
|---|---|---|
| [Thân gãy](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=go-muc-than-gay&v=go-3) | 1,77 × 0,69 × 0,61 | 265.178 / 97.054 / 25.044 |
| [Thân rỗng](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=go-muc-than-rong&v=go-3) | 1,49 × 0,78 × 0,54 | 292.384 / 107.050 / 28.270 |
| [Gốc mục](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=go-muc-goc-muc&v=go-3) | 1,34 × 1,01 × 0,76 | 266.972 / 98.726 / 25.330 |

## Bề mặt V3

Khối gỗ có bản đồ màu và pháp tuyến tiếp tuyến nhúng trong GLB, kết hợp với màu đỉnh để giữ sắc gỗ mục và độ tối trong khe. Ảnh vân ở ba mức có cạnh 3.072, 1.536 và 768 px. Bản đồ pháp tuyến có cạnh 2.048, 1.024 và 512 px. Vân chạy dọc thân, đổi hướng ở cổ cành, tỏa theo bạnh rễ và chuyển sang vòng tăng trưởng tại mặt gãy. Màu vỏ bong lấy từ điểm bám. Chồi rêu dài ở hai mức gần có thêm lá hai bên.

Hai bộ ảnh nguồn [Bark Brown 02](https://polyhaven.com/a/bark_brown_02) và [Rough Wood](https://polyhaven.com/a/rough_wood) do Rob Tuytel thực hiện, được Poly Haven phát hành theo [CC0](https://polyhaven.com/license). Thư mục `surfaces` chứa ảnh màu và ảnh pháp tuyến OpenGL có hậu tố `-n` ở độ phân giải 1K. Ba hình khối được dựng theo tham số, không phải bản quét của cây thật.

## Xem và ghép cảnh

Ở V3, thân, cổ cành và bạnh rễ tạo thành một khối liên tục. Thân gãy có thớ xé lệch và các bó dăm có độ dài khác nhau. Thân rỗng có lòng gỗ cong, chỗ thắt và cửa bên bị sập. Gốc mục còn một phía cao, các rễ hạ thấp, uốn và phân nhánh. Mùn gỗ và lá khô nằm trong hốc hoặc ở chỗ trũng. Kích thước được chọn cho cảnh rừng ẩm, không dựa trên phép đo một loài cây cụ thể.

Kéo để xoay, cuộn hoặc chụm hai ngón để thu phóng, giữ Shift khi kéo để dịch. Chọn nút hình lớp để xem cận đầu gỗ, cấu trúc và chân gỗ. Có thể ẩn rêu, lá khô, mùn hoặc vỏ bong và nấm. Bật **Chỉ xem hình khối** để bỏ màu và các lớp phủ sinh vật. Vỏ bong và xơ gãy vẫn hiện để dễ kiểm tra đường viền. Phím 1, 2 và 3 đổi mẫu. Phím 0 đưa góc máy về ban đầu.

GLB dùng mét, trục Y hướng lên và màu đỉnh COLOR_0. Đặt gốc tọa độ lên mặt đất. Dùng vật liệu hai mặt cho lá rêu và dải vỏ mỏng. Các bộ phận cắm vào thân tại điểm bám, phù hợp để ghép cảnh. Gỗ không phải một khối đặc duy nhất để in 3D. Blender dùng lưới Chi tiết, có đối tượng riêng theo từng bộ phận. Blender và trình xem web dùng cùng hình học ở mức Chi tiết. Cả hai dùng chung ảnh vân và bản đồ pháp tuyến của khối gỗ. Đèn, bóng đổ, cách hiển thị màu và độ phản sáng của lớp phủ phụ có thể khác nhau. Hai bản xa được lấy mẫu lại từ cùng một khối, có thể thay đổi hình dạng dăm nhỏ, rêu và đầu rễ.

Sau khi giải nén, mở máy chủ cục bộ từ thư mục chứa go-muc-360 bằng lệnh `python3 -m http.server 3000 --bind 127.0.0.1`. Mở [trình xem](http://127.0.0.1:3000/go-muc-360/).

## Dựng lại và kiểm tra

Chạy trong thư mục này trên Linux. Môi trường đã kiểm tra gồm g++ với C++17, Python 3, NumPy 2.3.5, SciPy 1.17.0, VTK 9.3.1, xatlas 0.0.11, Pillow 13.0.0, Blender 4.3, Node.js, Playwright và Chromium. timber.py biên dịch surface.cpp và wood.cpp trong thư mục tạm. Có thể đặt CXX để chọn trình biên dịch. Lệnh dựng thay thế các tệp mẫu cùng tên.

```bash
export VTK_SMP_MAX_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B timber.py
python3 check.py
blender -b --factory-startup --python-exit-code 1 -P contact.py
blender -b --factory-startup --python-exit-code 1 -P blend.py
node preview.cjs all details
node test.cjs standalone
```

Có thể tạo thêm tệp Blender chung trong thư mục hiện hành. Ba mẫu ở cùng tỷ lệ và có từng nhóm riêng. Chọn đối tượng trống mang tên mẫu để di chuyển cả nhóm.

```bash
WIDTH=1920 SAMPLES=110 blender -b --factory-startup --python-exit-code 1 -P scene.py
```

check.py kiểm tra tọa độ, pháp tuyến, diện tích tam giác và các mép nối của gỗ, nấm, dăm và vỏ bong. contact.py kiểm tra từng điểm bám theo từng cụm lưới, phần tiếp đất ở cả hai phía của gốc tọa độ và giao cắt xuyên giữa các tam giác không chung đỉnh của khối gỗ. Các tiếp xúc giữa vỏ bong, rêu, dăm và thân là có chủ đích. Blender mở lại từng tệp để so lưới với GLB. Trong kho mã, chạy thêm `node test.cjs` để kiểm tra trang thư viện và menu tải về.
