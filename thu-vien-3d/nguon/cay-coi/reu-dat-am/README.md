# Rêu trên đất ẩm

[Xoay cảnh 3D](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=tham-nen&mon=reu-dat-am&v=dat-am-1) · [Ảnh gốc](../../../anh/reu-dat-am.jpg) · [GLB](../../../tep/reu-dat-am.glb) · [Blender](../../../tep/reu-dat-am.blend)

Cảnh ghép năm dạng rêu với đất mùn, sỏi, cành khô và lá mục. Tệp Blender giữ bố cục, máy ảnh, nguồn sáng, vật liệu và các mảng rêu gốc. Nhóm 01–05 chứa năm mảng chính. Chọn đối tượng cha trong mỗi nhóm để di chuyển cả mảng.

Bản GLB để xoay trên web dùng mét, trục Y hướng lên và màu đỉnh. Các mảng chính dùng LOD 1, mảng phụ dùng LOD 2. Đất có thêm thành và đáy để nhìn từ nhiều phía. Một số hạt sỏi nhỏ được lược bỏ. Nút Ảnh gốc mở ảnh kết xuất từ Blender.

Để tạo lại GLB từ thư mục này trong kho mã với Blender 4.3, chạy lệnh sau. Lệnh ghi đè tệp reu-dat-am.glb và cần các GLB rêu rừng V1 ở mức 1 và 2.

```bash
blender -b ../../../tep/reu-dat-am.blend --python-exit-code 1 -P export.py
node test.cjs
```

Bài thử dùng Playwright và Chromium, kiểm tra mục trong thư viện, 8 góc nhìn, ảnh gốc và đường dẫn tải.
