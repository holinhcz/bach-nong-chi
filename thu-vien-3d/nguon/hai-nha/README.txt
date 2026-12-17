Nhà tranh ba gian và nhà tranh có chái bếp • Nông Bách Chí • V6

Nhà ba gian có mái bốn dốc, hai buồng ngủ ngăn phên, tủ thờ ở gian giữa
và lan can hai bên hiên lát gạch. Có 29 mục nội thất và 22 mục ngoại thất.
Nhà có chái bếp giữ cửa thông bên phải, bếp đôi đặt ở vách sau chái,
lu nước ở phía trước. Có 39 mục nội thất và 19 mục ngoại thất.

Trên web, vào Nội thất hoặc Ngoại thất để xem riêng một món hay một bộ.
Chạm vào một điểm trên món để soi gần. Chọn Xem toàn món để đặt lại góc.
Cửa xoay quanh bản lề. Then trượt sang trái trước khi cửa mở ra ngoài.
Mai_thao_roi gộp cả mái phụ để xem được toàn bộ mặt bằng khi tháo mái.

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

Tệp nhà nằm trong ../../tep. layout.json chứa các vùng va chạm, tên nhóm
và điểm ngắm cho từng nhà. Khi cập nhật trang, giữ lại hai trường bundle
và megabytes trong nha-dat-360/mat-bang.json tương ứng với gói tải xuống.
Đơn vị dựng là mét. Trong Blender trục Z hướng lên, trong glTF trục Y hướng
lên. Các tệp ở props có tâm ở giữa đáy. Danh-muc.csv ghi vị trí để đặt lại
trong không gian glTF gốc. Một số bộ chứa cả những món đã tách rời.
Ảnh xem trước được khử nhiễu bằng Intel Open Image Denoise 2.5.1.

