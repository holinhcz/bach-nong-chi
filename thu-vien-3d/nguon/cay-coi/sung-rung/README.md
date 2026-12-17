# Sung rừng V2 · *Ficus racemosa* L.

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=sung-rung&v=sung-2) · [Đọt non](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-non&can=1&v=sung-2) · [Chùm xanh trên thân](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-xanh&canh=1&v=sung-2) · [Sung chín](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-chin&canh=1&v=sung-2) · [Mặt cắt](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-chin&can=1&bo=1&v=sung-2) · [Chạc cành](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-chin&khop=1&v=sung-2) · [Cảnh 90 cây](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/rung.html?v=sung-2)

[GLB non và xanh](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Sung-rung-GLB-Non-Xanh-V2.zip) · [GLB cổ thụ](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Sung-rung-GLB-Chin-V2.zip) · [Blender non và xanh](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Sung-rung-Blender-Non-Xanh-V2.zip) · [Blender cổ thụ](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Sung-rung-Blender-Chin-V2.zip)

## Quan sát

Ba dáng cây ven suối được dựng theo mô tả trong [Flora of China, tập 5, mục 28](https://www.iplant.cn/foc/pdf/Ficus.pdf). Lá mọc so le, mép nguyên, đầu vuốt nhọn. Các nhánh ngắn trên thân già mang từng chùm sung. Quả dạng lê, đường kính tham chiếu khoảng 2–2,5 cm, chín đỏ cam. Chiều cao dưới đây là của từng mẫu dựng. Ngoài tự nhiên cây có thể đạt 25–30 m.

* **Thân sai quả** mở góc nhìn từ bạnh rễ lên chạc. [Xem cây trưởng thành](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-xanh&than=1&v=sung-2) · [Xem cây cổ thụ](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-chin&than=1&v=sung-2)
* **Soi chạc cành** tạm ẩn tán để xem gốc, rễ và chỗ phân nhánh.
* **Soi chùm trên thân** đưa máy ảnh tới sát vỏ cây. Chọn **Chùm tiếp theo** để xem tám vị trí trên mỗi cây có quả. Quả giữ nguyên tỉ lệ với thân khi đổi khoảng nhìn.
* **Cận cảnh chùm** cho phép xoay cả chùm, xem riêng một quả hoặc chọn **Hoa bên trong**. Mặt cắt là hình minh họa cấu tạo, với hoa nhỏ trên mặt trong của đế cụm hoa và hoa đực gần lỗ đỉnh. Số lượng và giai đoạn nở được giản lược.

## Thông số

| Mẫu | Chiều cao | Chùm / quả trên cây | Tam giác bản gần | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|---:|
| Sung non | 4,37 m | 0 | 30.548 | 7.734 | 3.049 |
| Sung quả xanh | 12,16 m | 84 / 3.489 | 610.651 | 214.816 | 56.407 |
| Sung cổ thụ | 16,53 m | 158 / 6.921 | 1.091.107 | 386.190 | 105.704 |

Số chùm và quả mô tả một mùa sai trái được chọn cho cảnh 3D, không phải số liệu điều tra thực địa. Cả ba mức chi tiết giữ số chùm và số quả trên cây. Số quả rụng dưới gốc ở bản chi tiết được tính riêng, 12 ở mẫu quả xanh và 52 ở mẫu cổ thụ. Các chùm sử dụng chung một số mẫu hình học với góc xoay và kích thước khác nhau.

Số tam giác tính cả mẫu cận cảnh và mặt cắt nếu có. Tán cây dùng các cụm lá trên nền trong suốt. Hai mức xa giản lược cành, lá và quả. Cảnh rừng dùng bản LOD 2.

## Dựng lại

Chạy trong thư mục chứa mã. Kết quả sẽ ghi vào thư mục `build` cạnh mã nguồn và thay thế các tệp trùng tên khi chạy lại. Gộp thư mục build từ hai gói GLB để đủ chín tệp khi chạy kiểm tra và tạo các tệp Blender. Có thể mở trực tiếp các tệp trong gói Blender.

```sh
python -m pip install numpy scipy pillow manifold3d==4.0.0 libigl==2.6.3 pymeshlab==2025.7.post1
python sung_rung.py
python check.py
blender -b --python-exit-code 1 -P blend.py
```

GLB dùng mét, màu đỉnh, vật liệu hai mặt và kết cấu nhúng. Dùng Material Preview trong Blender để xem màu. Trình xem web tạo thêm gió, ánh sáng và bóng đổ.

![Sung rừng V2](Sung-rung-V2.jpg)
