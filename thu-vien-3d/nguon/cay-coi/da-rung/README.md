# Đá rừng nhiệt đới · V2

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=da-rung-tang&v=da-2) · [Tải bộ bốn mẫu](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Da-rung-V2.zip)

![Bốn dáng đá chụp từ trình xem web](Da-rung-V2.jpg)

| Mẫu | Dài × rộng × cao ở mức Chi tiết (m) | Số tam giác ở mức Chi tiết / LOD 1 / LOD 2 |
|---|---|---|
| [Đá tảng](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=da-rung-tang&v=da-2) | 1,33 × 0,96 × 0,66 | 149.370 / 54.474 / 18.694 |
| [Đá phiến](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=da-rung-phien&v=da-2) | 1,45 × 0,95 × 0,41 | 130.660 / 50.644 / 18.796 |
| [Đá vôi](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=da-rung-voi&v=da-2) | 1,15 × 0,78 × 1,01 | 139.814 / 52.830 / 23.578 |
| [Cuội suối](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=da-rung-cuoi&v=da-2) | 0,93 × 0,62 × 0,14 | 73.982 / 27.902 / 12.542 |

## Ghép cảnh

Đá tảng có khe nứt sâu khép dần ở chân, hợp đặt cạnh cây đổ. Phiến phân lớp có phần gờ bị xói và vài mảng rêu bám theo chỗ lõm. Mỏm đá vôi có hốc xuyên và các rãnh dọc. Cụm cuội gồm 14 viên có độ mài mòn khác nhau, mỗi viên là đối tượng riêng. Trong Blender, tâm xoay của từng viên nằm ở mặt đất. Bảng ghi kích thước bao ngoài của cả cụm.

Các mẫu được dựng theo tham số cho cảnh rừng ẩm. Kích thước và loại đá là lựa chọn tạo hình. Các hốc lớn và đường nứt chính được dựng trong lưới. Vân khoáng nhỏ, địa y và lớp rêu nền có trong vật liệu. Chồi rêu và túi bào tử có lưới riêng. Mức chi tiết thấp có thể đổi nhẹ mép vỡ và số chồi rêu.

GLB tính bằng mét với trục Y hướng lên. Blender dùng trục Z hướng lên. Đặt gốc mẫu trên nền, có thể vùi nhẹ chân đá vào đất dốc. Giữ màu đỉnh, ảnh màu sRGB, bản đồ độ nhám (kênh G, dữ liệu tuyến tính) và bản đồ pháp tuyến tiếp tuyến khi chuyển sang phần mềm khác. Web và Blender dùng chung lưới ở mức Chi tiết. Đèn và cách hiển thị màu có thể khác nhau.

## Thay đổi trong V2

Mỗi khối đá lớn dùng chung một bề mặt gốc cho cả ba mức chi tiết. Đá tảng có mặt vỡ vát cạnh tại miệng khe nứt. Đá phiến lộ các vỉa dày mỏng khác nhau với phần lõm kéo dài dưới gờ. Rãnh xói dọc trên đá vôi dẫn xuống hốc chính. Riêng LOD 2 của đá vôi giữ 20.500 tam giác ở phần thân để bảo toàn hốc xuyên.

Cụm cuội có thêm bề mặt bẹt và cạnh vát. Độ nhám thay đổi theo vùng ẩm ở chân đá và theo vệt nước. Màu rêu nền tập trung ở vùng lõm và ẩm. Ở khoảng cách gần, chồi rêu nhô lên từ lớp nền.

Lớp **Đá vụn và sỏi nhỏ** bật hoặc tắt riêng trong mục Tùy chỉnh. Lớp này có 31 mảnh ở đá tảng, 45 ở đá phiến, 31 ở đá vôi và 54 ở cuội suối. Cả ba mức chi tiết dùng cùng vị trí mảnh vụn. Trong Blender, các mảnh nằm trong một đối tượng riêng của từng mẫu.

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
