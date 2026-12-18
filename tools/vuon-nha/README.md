# Vườn nhà · Khóm, lá dứa thơm và nha đam

Mỗi loài có 3 dáng. Các tên tệp dùng hậu tố non, no và gia theo thứ tự của trình xem. Khóm có dáng trổ hoa và quả chín. Lá dứa thơm có dáng cây đơn, bụi nhiều nhánh và cây già lộ thân. Nha đam có dáng non, bụi mẹ con và ngồng hoa. Kích thước tính bằng mét.

## Dựng lại

Chạy từ thư mục gốc của kho với Blender 4.3 có NumPy và Pillow.

```sh
blender -b --python-exit-code 1 -P tools/vuon-nha/build.py -- khom la-dua nha-dam
blender -b --python-exit-code 1 -P tools/vuon-nha/check.py
blender -b --python-exit-code 1 -P tools/vuon-nha/blend.py -- khom la-dua nha-dam
```

GLB và tệp Blender được ghi vào thu-vien-3d/tep. Để xem trực tiếp từ kho, mở thư mục vuon-nha-360 qua HTTP với tham số ?mon=khom-gia, ?mon=la-dua-no hoặc ?mon=nha-dam-gia. Thư viện trên GitHub Pages lấy tệp 3D từ nhánh main.

## Hình học

- Lá phát triển theo trục riêng của từng chồi. Lần lượt thử các góc mọc và độ rộng bẹ trên cả ba mức chi tiết. Răng lá dựa vào cạnh thật của lưới. Mức xa bỏ các răng rất nhỏ.
- Mắt khóm được chia theo ô Voronoi trên mặt trụ trải phẳng, rồi uốn theo thân quả. Cụm hoa có lá bắc, hoa tím và nụ. Lá dứa thơm có gân dọc, sẹo bẹ và rễ phụ. Nha đam có hai mặt lá nối kín, chồi thân ngầm và các hoa ống rủ dần theo tuổi.
- Trình kiểm tra đọc lại dữ liệu GLB, đo tiếp xúc lá với thân, giao nhau giữa các phiến độc lập, độ cao tối thiểu của lá và các vùng cận cảnh. Phép thử không xét mọi va chạm giữa gai, nhị, rễ và các chi tiết phụ.

## Bản V2

Dáng khóm chín có 122 mắt, tán gọn, cuống thấp và chồi đỉnh ngắn hơn. Nút **Trên cây** đưa máy ảnh đến gần trái và giữ nguyên cây xung quanh. Nút **Quả** tách phần quả, lá ngọn và trục nối để xoay. Cả hai góc đều giữ tỷ lệ mô hình.

Các sẹo bẹ lá dứa thơm bao một phần thân, chồi non bám theo đường cong từ gốc. Nha đam có các đốm nhạt theo tuổi lá, răng mép lá thưa dày khác nhau và hoa tàn phía dưới ngồng. Phép thử bổ sung kiểm tra phần nối của chồi khóm trong góc xem quả.
