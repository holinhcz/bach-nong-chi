# Sung rừng V1 · *Ficus racemosa* L.

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=sung-rung&v=sung-1) · [Đọt non](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-non&can=1&v=sung-1) · [Chùm xanh trên thân](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-xanh&canh=1&v=sung-1) · [Sung chín](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-chin&canh=1&v=sung-1) · [Mặt cắt](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-chin&can=1&bo=1&v=sung-1) · [Chạc cành](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/?mon=sung-rung-chin&khop=1&v=sung-1) · [Cảnh 90 cây](https://holinhcz.github.io/bach-nong-chi/sung-rung-360/rung.html?v=sung-1)

[GLB non và xanh](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Sung-rung-GLB-Non-Xanh-V1.zip) · [GLB cổ thụ](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Sung-rung-GLB-Chin-V1.zip) · [Blender non và xanh](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Sung-rung-Blender-Non-Xanh-V1.zip) · [Blender cổ thụ](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Sung-rung-Blender-Chin-V1.zip)

## Quan sát

Ba dáng cây ven suối được dựng theo mô tả trong [Flora of China, tập 5, mục 28](https://www.iplant.cn/foc/pdf/Ficus.pdf). Lá mọc so le, mép nguyên, đầu vuốt nhọn. Các nhánh ngắn trên thân già mang từng chùm sung. Quả dạng lê, đường kính tham chiếu khoảng 2–2,5 cm, chín đỏ cam. Chiều cao dưới đây là của từng mẫu dựng. Ngoài tự nhiên cây có thể đạt 25–30 m.

* **Soi chạc cành** tạm ẩn tán để xem gốc, rễ và chỗ phân nhánh.
* **Soi chùm trên thân** đưa máy ảnh tới sát vỏ cây. Chọn **Chùm tiếp theo** để xem tám vị trí trên mỗi cây có quả. Quả giữ nguyên tỉ lệ với thân khi đổi khoảng nhìn.
* **Cận cảnh chùm** cho phép xoay cả chùm, xem riêng một quả hoặc chọn **Hoa bên trong**. Mặt cắt là hình minh họa cấu tạo, với hoa nhỏ trên mặt trong của đế cụm hoa và hoa đực gần lỗ đỉnh. Số lượng và giai đoạn nở được giản lược.

## Thông số

| Mẫu | Chiều cao | Chùm ở bản gần | Tam giác bản gần | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|---:|
| Sung non | 4,41 m | 0 | 28.273 | 7.356 | 2.881 |
| Sung quả xanh | 12,17 m | 16 | 182.736 | 38.492 | 14.034 |
| Sung cổ thụ | 16,47 m | 27 | 229.547 | 56.450 | 20.013 |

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

![Sung rừng V1](Sung-rung-V1.jpg)
