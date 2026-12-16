# Kè rừng V2

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=ke-rung&v=ke-2) · [Rừng 90 cây](https://holinhcz.github.io/bach-nong-chi/ke-rung-360/rung.html?v=ke-2)

[GLB và mã nguồn](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Ke-rung-V2.zip) · [Blender non và hoa](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Ke-rung-Blender-non-hoa-V2.zip) · [Blender bụi quả](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Ke-rung-Blender-qua-V2.zip)

Ba dáng tầng tán thấp rừng nhiệt đới được dựng theo *Licuala spinosa*. Chiều cao đo từ mặt đất đến điểm cao nhất của mô hình chi tiết. Chọn Cận cảnh để xem phiến lá, nhánh hoa hoặc nhánh quả. Dùng Xem cả chùm để chuyển sang toàn bộ cụm hoa hoặc buồng quả.

| Dáng | Chiều cao | Tam giác bản gần | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|
| Kè non | 1,10 m | 15.722 | 4.492 | 1.042 |
| Kè trổ hoa | 2,81 m | 148.956 | 16.294 | 3.376 |
| Kè bụi có quả | 3,04 m | 233.954 | 42.991 | 9.424 |

## Những thay đổi ở V2

- Lá xếp nếp, đầu thùy gần bằng, có khía nông, vết rách và đốm nâu. Gai nằm dọc mép cuống.
- Thân chính mảnh khoảng 6 cm ở giữa thân. Bụi kè gồm sáu thân và chồi cao thấp khác nhau.
- Cụm hoa chia nhiều nhánh, có nụ, hoa nở và hoa tàn. Mô hình quả chi tiết có 1.126 quả trên hai buồng. Đường kính trung vị gần 12 mm.
- Bản tầm xa dùng các cụm giản lược. Trang rừng dùng 30 cây mỗi dáng ở LOD 2.

## Dựng lại

Chạy trong thư mục chứa mã. Tệp mới nằm trong thư mục `build` cạnh mã nguồn. Khi chạy lại, các tệp trùng tên ở đó sẽ được ghi đè. Gói GLB chứa đủ chín tệp để chạy kiểm tra và tạo các tệp Blender. Các gói Blender có thể mở trực tiếp.

```sh
python -m pip install numpy scipy pillow
python ke_rung.py
python check.py
blender -b --python-exit-code 1 -P blend.py
```

Đã thử với NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0 và Blender 4.3.2. GLB dùng mét, màu đỉnh, vật liệu hai mặt và kết cấu nhúng. Trong Blender, dùng Material Preview để xem màu. Trình xem web tạo gió, bóng đổ và ánh sáng riêng.

Tham khảo hình thái và kích thước từ [Monaco Nature Encyclopedia](https://www.monaconatureencyclopedia.com/licuala-spinosa/?lang=en) và [Useful Tropical Plants](https://tropical.theferns.info/viewtropical.php?id=Licuala+spinosa).

![Kè rừng V2](Ke-rung-V2.jpg)
