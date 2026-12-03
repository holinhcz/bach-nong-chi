# Thân nam · Nông Bách Chí

[Xem 360°](https://holinhcz.github.io/bach-nong-chi/nam-than-goc/) · [Tải GLB](https://holinhcz.github.io/bach-nong-chi/nam-than-goc/nam-than-goc-v6.glb) · [Tải Blender](https://holinhcz.github.io/bach-nong-chi/nam-than-goc/nam-than-goc-v6.blend)

Bản nặn thân nam từ mẫu nam trước đó, chỉ để duyệt hình thể. Không tóc, trang phục, phụ kiện hay rig. Giữ nguyên mẫu nam mặc áo ở trang cũ. Chất liệu đất nặn, vùng chậu giản lược dạng ma-nơ-canh.

Thân gồm một lưới liền từ đầu tới chân (13.380 đỉnh trong Blender); hai mắt là hình học riêng. Đã kiểm tra không có cạnh hở dưới vùng cổ. Chiều cao 1,68 m; khoảng 7,4 chiều dài đầu theo mốc của mẫu này. Các mốc là điểm dựng của nhân vật, không phải kích thước chung cho mọi người. Đổi **Trước**, **Ngang**, **Sau**, **Góc ¾** để duyệt. **Lưới** hiện lưới tam giác của GLB; file Blender giữ topology gốc để nặn tiếp.

## Mẫu nặn 06

Dáng hai tay mở nhẹ theo mẫu ma-nơ-canh: nắn mặt trong bắp tay ở cả hai bên, đồng thời đưa khuỷu và cổ tay ra ngoài để không ép cánh tay sát sườn. Giữ thân, chân, đầu và lưới nguyên khối. Chọn **Trước**, **Cận trong nách** hoặc **So V5**.

## Mẫu thử 05

Dùng một cánh tay trái riêng để nắn lại tiết diện bắp tay phía trong. Sau đó ráp và hàn chung vòng lưới tại vai, với hõm nách được mở và bo lại cục bộ. Không thay đổi đường mép ngoài của bắp tay, không sửa tay phải để dễ đối chiếu. Chọn **Cận trong nách**, **Tay trái riêng** hoặc **So V4**. Tay riêng cũng có [GLB độc lập](./tay-trai-v5.glb). Đây là bản thử một bên, chưa áp dụng cho cả hai bên.

## Mẫu nặn 04

Nắn lại khối từ cơ vai xuống đầu bắp tay thay vì chỉ bồi giữa bắp. Tăng thể tích phía ngoài và theo chiều sâu ngay dưới vai, giữ hõm nách và thu dần về khuỷu. Dùng **Cận vai ¾**, **Cận vai trước** và **So V3** để đối chiếu cùng góc. V1–V3 vẫn có thể mở bằng `?v=1`, `?v=2`, `?v=3`.

## Mẫu nặn 03

Khôi phục bề ngang bắp tay trên giữa vai và khuỷu. Giữ hõm nách, cẳng tay dưới, bàn tay và chân; không sửa topology, rig hay trang phục. Nút **Cận vai** và **So V2** mở lại cùng góc để đối chiếu. V1 cũng còn tại `?v=1`.

## Mẫu nặn 02

Giảm thể tích bắp tay trên, đưa nếp hõm nách lên và làm mượt chuyển tiếp từ vai vào thân. Giữ nguyên topology, bàn tay, cẳng tay dưới, chân và các mốc tỷ lệ. Chọn **Cận vai** để xem và **Bản trước** để đối chiếu mẫu 01. Các tệp của mẫu 01 vẫn còn nguyên.

## Nguồn và dựng lại

Dựa trên hình học và các target [MakeHuman Core CC0](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.md#c-the-license-for-the-bundled-assets), theo cùng nền nam của Nông Bách Chí. Không lấy lưới, rig hay texture từ FBX Ch03.

Đặt `source.py` và `build_body.py` cạnh `base.obj` trong thư mục nguồn. Lấy `base.obj` từ `makehuman/data/3dobjs/`, và ba file `asian-male-young.target`, `african-male-young.target`, `caucasian-male-young.target` từ `makehuman/data/targets/macrodetails/`, đổi tên lần lượt thành `asian.target`, `african.target`, `west.target`. Dùng [phiên bản nguồn này](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data).

Chạy `blender -b --python-exit-code 2 --python build_body.py`; file kết quả nằm trong `out/`. Thêm `-- --preview` để kết xuất góc trước, ngang, sau và ¾.
