# Nam nông dân Nam Bộ · Nhân vật 01

[Xem V2](https://holinhcz.github.io/bach-nong-chi/nam-nong-dan/) · [Đối chiếu V1](https://holinhcz.github.io/bach-nong-chi/nam-nong-dan/?v=1) · [Tải GLB V2](https://holinhcz.github.io/bach-nong-chi/nam-nong-dan/nam-nong-dan-v2.glb)

Mẫu tĩnh để duyệt tỷ lệ và trang phục, chưa rig, chưa có đi/chạy, chưa đưa vào game. Áo bà ba chàm có khuy và hai túi trước, khăn rằn vắt vai, quần xắn dưới gối, chân trần. Mô hình lấy trục Y hướng lên trong GLB và chiều cao khoảng 1,65 m.

## Chỉnh dáng V2

- Bớt khối phồng vai và ngực; chỉnh trục khuỷu và cổ tay để hai tay buông cách hông.
- Bàn tay bớt dài, ngón gập nhẹ theo từng đốt, ngón cái khép bớt mà vẫn còn khoảng giữa các ngón.
- Hai chân đứng so le nhẹ, bàn chân hướng ra và không đổi cao độ nền. Ống quần có độ dư quanh gối, không bó theo bắp đùi.
- Góc nhìn chiếu song song: trước, ngang, sau, cận tay và cận mặt. Bản V1 vẫn giữ nguyên.

## Nguồn hình học và cách tạo lại

Phần hình học nền và displacement sử dụng tài sản MakeHuman Core [CC0 1.0](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.md#c-the-license-for-the-bundled-assets). Không nhúng mã của MakeHuman. Quần áo, khăn, tóc, mắt, màu vật liệu và tư thế được dựng bằng Blender theo mẫu này.

Đặt `base.obj` từ `makehuman/data/3dobjs/` và ba target nguyên bản từ `makehuman/data/targets/macrodetails/` ở cạnh các script. Đổi tên `asian-male-young.target`, `african-male-young.target` và `caucasian-male-young.target` lần lượt thành `asian.target`, `african.target` và `west.target`. [Phiên bản nguồn](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data).

Chạy `blender -b --python build_character.py`. File tạo trong `out/nam-nong-dan-v2.glb`. Thêm `-- --preview` để cũng kết xuất các ảnh kiểm tra. Trang xem dùng chung thư viện 3D tại `../nha-tranh-glb/viewer-three.js`.
