# Thân nam · Nông Bách Chí

[Xem 360°](https://holinhcz.github.io/bach-nong-chi/nam-than-goc/) · [Tải GLB](https://holinhcz.github.io/bach-nong-chi/nam-than-goc/nam-than-goc-v6.glb) · [Tải Blender](https://holinhcz.github.io/bach-nong-chi/nam-than-goc/nam-than-goc-v6.blend)

Bản nặn thân nam từ mẫu nam trước đó, chỉ để duyệt hình thể. Không tóc, trang phục, phụ kiện hay rig. Giữ nguyên mẫu nam mặc áo ở trang cũ. Chất liệu đất nặn, vùng chậu giản lược dạng ma-nơ-canh.

Thân gồm một lưới liền từ đầu tới chân (13.380 đỉnh trong Blender); hai mắt là hình học riêng. Đã kiểm tra không có cạnh hở dưới vùng cổ. Chiều cao 1,68 m; khoảng 7,4 chiều dài đầu theo mốc của mẫu này. Các mốc là điểm dựng của nhân vật, không phải kích thước chung cho mọi người. Đổi **Trước**, **Ngang**, **Sau**, **Góc ¾** để duyệt. **Lưới** hiện lưới tam giác của GLB; file Blender giữ topology gốc để nặn tiếp.

## Mẫu nặn 06

Dáng hai tay mở nhẹ theo mẫu ma-nơ-canh: nắn mặt trong bắp tay ở cả hai bên, đồng thời đưa khuỷu và cổ tay ra ngoài để không ép cánh tay sát sườn. Giữ thân, chân, đầu và lưới nguyên khối. Dùng **Cận trong nách**, **Cận vai ¾** và **Cận vai trước** để xem chi tiết.

## Nguồn và dựng lại

Dựa trên hình học và các target [MakeHuman Core CC0](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.md#c-the-license-for-the-bundled-assets), theo cùng nền nam của Nông Bách Chí. Không lấy lưới, rig hay texture từ FBX Ch03.

Đặt `source.py` và `build_body.py` cạnh `base.obj` trong thư mục nguồn. Lấy `base.obj` từ `makehuman/data/3dobjs/`, và ba file `asian-male-young.target`, `african-male-young.target`, `caucasian-male-young.target` từ `makehuman/data/targets/macrodetails/`, đổi tên lần lượt thành `asian.target`, `african.target`, `west.target`. Dùng [phiên bản nguồn này](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data).

Chạy `blender -b --python-exit-code 2 --python build_body.py`; file kết quả nằm trong `out/`. Thêm `-- --preview` để kết xuất góc trước, ngang, sau và ¾.
