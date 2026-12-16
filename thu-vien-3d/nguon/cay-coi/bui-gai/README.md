# Bụi gai V1

[Thư viện 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=bui-gai&v=gai-1) · [Lối rừng với 90 bụi gai](https://holinhcz.github.io/bach-nong-chi/bui-gai-360/rung.html?v=gai-1)

[GLB và mã nguồn](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Bui-gai-V1.zip) · [Blender](https://github.com/holinhcz/bach-nong-chi/raw/refs/heads/main/thu-vien-3d/nguon/cay-coi/_goi/Bui-gai-Blender-V1.zip)

Ba dáng sát nền rừng nhiệt đới lấy cảm hứng từ mâm xôi rừng *Rubus rosifolius*. Chiều cao tính từ mặt đất đến đỉnh mô hình. Dùng nút Cận cảnh trong bản Chi tiết để quan sát gai cong, lá kép răng cưa, hoa năm cánh hoặc quả tụ. Chọn Soi gai để tách đoạn cành. Có thể xoay cả cụm hoa hoặc quả bằng nút Xem cả cụm.

| Dáng | Chiều cao | Tam giác bản gần | LOD 1 | LOD 2 |
|---|---:|---:|---:|---:|
| Gai bò thấp | 0,35 m | 43.063 | 12.092 | 2.816 |
| Gai trổ hoa | 0,91 m | 77.013 | 19.322 | 5.366 |
| Gai mang quả | 0,95 m | 138.204 | 23.868 | 6.876 |

Bản gần có gai, nhị và các quả hạch nhỏ tạo thành quả tụ. Hai mức xa giản lược những phần này. Cảnh ven lối dùng 30 bụi mỗi dáng ở LOD 2.

## Dựng lại

Chạy trong thư mục chứa mã. Kết quả sẽ ghi vào thư mục `build` cạnh mã nguồn và thay thế các tệp trùng tên khi chạy lại. Gói GLB có đủ chín tệp để chạy kiểm tra và tạo các tệp Blender. Có thể mở trực tiếp các tệp trong gói Blender.

```sh
python -m pip install numpy scipy pillow
python bui_gai.py
python check.py
blender -b --python-exit-code 1 -P blend.py
```

GLB dùng mét, màu đỉnh, vật liệu hai mặt và kết cấu nhúng. Dùng Material Preview trong Blender để xem màu. Trình xem web tạo thêm gió, ánh sáng và bóng đổ.

![Bụi gai V1](Bui-gai-V1.jpg)
