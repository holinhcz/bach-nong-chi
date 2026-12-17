# Đá rừng nhiệt đới · V1

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=da-rung-tang&v=da-1) · [Tải bộ bốn mẫu](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Da-rung-V1.zip)

![Bốn dáng đá chụp từ trình xem web](Da-rung-V1.jpg)

| Mẫu | Dài × rộng × cao ở mức Chi tiết (m) | Số tam giác ở mức Chi tiết / LOD 1 / LOD 2 |
|---|---|---|
| [Đá tảng](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=da-rung-tang&v=da-1) | 1,25 × 0,94 × 0,67 | 123.408 / 44.992 / 12.678 |
| [Đá phiến](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=da-rung-phien&v=da-1) | 1,43 × 1,01 × 0,43 | 103.672 / 40.344 / 12.180 |
| [Đá vôi](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=da-rung-voi&v=da-1) | 1,08 × 0,71 × 1,00 | 113.312 / 43.168 / 12.536 |
| [Cuội suối](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=da-rung-cuoi&v=da-1) | 0,89 × 0,58 × 0,19 | 71.680 / 25.600 / 10.240 |

## Ghép cảnh

Đá tảng có khe nứt sâu khép dần ở chân, hợp đặt cạnh cây đổ. Phiến phân lớp có phần gờ bị xói và vài mảng rêu bám theo chỗ lõm. Mỏm đá vôi có hốc xuyên và các rãnh dọc. Cụm cuội gồm 14 viên mài tròn, mỗi viên là đối tượng riêng. Trong Blender, tâm xoay của từng viên nằm ở mặt đất. Bảng ghi kích thước bao ngoài của cả cụm.

Các mẫu được dựng theo tham số cho cảnh rừng ẩm. Kích thước và loại đá là lựa chọn tạo hình. Các hốc lớn và đường nứt chính được dựng trong lưới. Vân khoáng nhỏ, địa y và lớp rêu nền có trong vật liệu. Chồi rêu và túi bào tử có lưới riêng. Mức chi tiết thấp có thể đổi nhẹ mép vỡ và số chồi rêu.

GLB tính bằng mét với trục Y hướng lên. Blender dùng trục Z hướng lên. Đặt gốc mẫu trên nền, có thể vùi nhẹ chân đá vào đất dốc. Giữ màu đỉnh, ảnh màu sRGB và bản đồ pháp tuyến tiếp tuyến khi chuyển sang phần mềm khác. Web và Blender dùng chung lưới ở mức Chi tiết. Đèn và cách hiển thị màu có thể khác nhau.

## Xem mẫu

Kéo để xoay, cuộn hoặc chụm hai ngón để thu phóng. Giữ Shift khi kéo để dịch khung. Phím 1 đến 4 đổi mẫu. Phím 0 đưa góc nhìn về ban đầu. Nút hình lớp mở các góc cận và chế độ chỉ xem hình khối. Với cuội suối, có thể ẩn nhóm cuội vừa hoặc nhỏ.

Sau khi giải nén, chạy `python3 -m http.server 3000 --bind 127.0.0.1` từ thư mục chứa da-rung-360 rồi mở [trình xem](http://127.0.0.1:3000/da-rung-360/).

## Nguồn vật liệu

Ảnh màu và pháp tuyến OpenGL 1K do Poly Haven phát hành theo [CC0](https://polyhaven.com/license). [Rock 05](https://polyhaven.com/a/rock_05) và [Mossy Rock](https://polyhaven.com/a/mossy_rock) của Rob Tuytel. [Dark Rock 02](https://polyhaven.com/a/dark_rock_02) của Amal Kumar. Ảnh trong thư mục `surfaces` được chiếu theo ba mặt phẳng, phối với vệt khoáng và vùng ẩm trước khi ghi vào bản đồ UV riêng của mỗi mẫu.

## Dựng lại và kiểm tra

Chạy trong thư mục này với g++ hỗ trợ C++17, Python 3.12, NumPy, SciPy, VTK 9.3.1, Pillow, xatlas 0.0.11, Blender 4.3, Node.js, Playwright và Chromium. Các lệnh dựng ghi lại tệp cùng tên. Bố cục các mảnh UV có thể thay đổi giữa các lần chạy xatlas.

```bash
export OPENBLAS_NUM_THREADS=1 VTK_SMP_MAX_THREADS=1
python3 -B rocks.py
python3 -B check.py
blender -b --factory-startup --python-exit-code 1 -P contact.py
blender -b --factory-startup --python-exit-code 1 -P blend.py
node preview.cjs all details
node test.cjs standalone
```

Dùng `node test.cjs` trong kho mã để kiểm tra thư viện. Chạy `blender -b --factory-startup --python-exit-code 1 -P scene.py` để tạo cảnh chung bốn dáng theo cùng tỷ lệ, kèm máy ảnh và đèn.
