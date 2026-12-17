Nhà tranh ba gian V7 và nhà tranh có chái bếp V6 • Nông Bách Chí

Nhà ba gian có mái bốn dốc, hai buồng ngủ ngăn phên, tủ thờ ở gian giữa
và lan can hai bên hiên lát gạch. Từ cửa chính, rẽ phải trước bộ
bàn trà rồi đi dọc phên buồng đông. Qua cửa sau và lối gạch có mái là
bếp phụ 5,5 × 3,7 m. Chỗ rửa bên trái, bếp đôi dưới ô thoát khói bên phải.
Có 49 mục nội thất và 27 mục ngoại thất. Nút Bếp sau mở thẳng vào bếp.
Có thể thêm &goc=kitchen, &goc=passage hoặc &goc=outside vào địa chỉ
nha-dat-360/?mon=nha-dat-ba-gian để mở góc tương ứng.
Nhà có chái bếp giữ cửa thông bên phải, bếp đôi đặt ở vách sau chái,
lu nước ở phía trước. Có 39 mục nội thất và 19 mục ngoại thất.

Trên web, vào Nội thất hoặc Ngoại thất để xem riêng một món hay một bộ.
Chạm vào một điểm trên món để soi gần. Chọn Xem toàn món để đặt lại góc.
Cửa xoay quanh bản lề. Then trượt sang trái trước khi cửa mở ra ngoài.
Ở nhà ba gian, rear.py dựng bếp và lối đi. Mai_thao_roi, Mai_loi và
Mai_bep cùng ẩn khi tháo mái. Có thể xem từng mái trong Ngoại thất.

Dựng lại trong thư mục này bằng Blender 4.3.2, Python 3 và ImageMagick.
Dùng chung vật liệu CC0 và các hàm dựng đồ gia dụng ở ../hien-tre.
Danh sách nguồn ảnh và tác giả nằm trong ../hien-tre/sources.txt.
Cần NumPy, SciPy, Pillow. Lần tạo vân đầu tiên cần có mạng.

    for HOUSE in ba-gian chai-bep; do
        export HOUSE STUDIO="$PWD/studio/$HOUSE"
        mkdir -p "$STUDIO"
        python ../hien-tre/surfaces.py
        AO=24 RENDER=0 blender -b --factory-startup --python-exit-code 1 -P build.py
        SAMPLES=8 blender -b --factory-startup --python-exit-code 1 -P icons.py
        montage "$STUDIO"/items/item*.png -tile 8x -background none -geometry 172x172+0+0 -quality 92 "do-dac-$HOUSE.webp"
        PARTS="$STUDIO/props" AO=24 blender -b --factory-startup --python-exit-code 1 -P parts.py
        BUILD=0 SAVE=0 SPP=12 SCALE=94 VIEWS=home,plan,focus,inside,front,side,bed blender -b --factory-startup --python-exit-code 1 -P build.py
    done

Để kết xuất riêng các góc bếp, đặt HOUSE=ba-gian và STUDIO tương ứng,
rồi chạy lại dòng BUILD=0 với VIEWS=kitchen,passage,outside,hearth,sink.

Tệp nhà nằm trong ../../tep. layout.json chứa các vùng va chạm, tên nhóm
và điểm ngắm cho từng nhà. Khi cập nhật trang, giữ lại hai trường bundle
và megabytes trong nha-dat-360/mat-bang.json tương ứng với gói tải xuống.
Đơn vị dựng là mét. Trong Blender trục Z hướng lên, trong glTF trục Y hướng
lên. Các tệp ở props có tâm ở giữa đáy. Danh-muc.csv ghi vị trí để đặt lại
trong không gian glTF gốc. Một số bộ chứa cả những món đã tách rời.
Ảnh xem trước được khử nhiễu bằng Intel Open Image Denoise 2.5.1.

