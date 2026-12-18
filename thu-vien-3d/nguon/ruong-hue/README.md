# Nhà rường Huế · V1

Phỏng dựng nhà ở của một gia đình quan lại tại Huế thời Nguyễn. Bố trí phòng, kích thước và hoa văn do tác giả lựa chọn để minh họa, không dựa trên bản đo một di tích cụ thể.

[Tham quan](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ruong-hue&v=hue1) · [Mặt bằng](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ruong-hue&goc=top&v=hue1) · [Bình phong](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ruong-hue&goc=screen&v=hue1) · [Bộ vì kèo](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ruong-hue&goc=beam&v=hue1)

Từ sân gạch, đi vòng qua bình phong và bể cạn để lên hiên. Nhà chính rộng 16 m, sâu 8 m tính cả hiên, chưa kể phần mái đua. Gian giữa thờ gia tiên. Nhìn từ sân vào, bên trái có trường kỷ và tủ chè, bên phải đặt sập gụ và án thư. Hai chái dành cho phòng ngủ. Từ cửa hậu đi qua hành lang có mái che đến nhà ngang, nơi đặt bàn ăn và bếp củi. Sân nước, phòng tắm và nhà vệ sinh nằm phía sau bên trái.

Ba bộ cửa bảng khoa có bốn cánh mỗi bộ. Có thể mở cửa chính, cửa sổ và cửa phụ riêng. Trong **Nội thất** và **Ngoại thất**, chọn một trong 64 mục trong nhà hoặc 41 mục ngoài nhà rồi bấm **Soi gần**. Danh mục bao gồm cả bộ và từng món. Khi ráp cảnh, tránh đặt trùng những món đã có sẵn trong bộ.

[Nhà nguyên khối GLB](../../tep/nha-dat-ruong-hue.glb) · [Tệp Blender](../../tep/nha-dat-ruong-hue.blend) · [105 mục GLB riêng](../../tep/ruong-hue-v1-105-glb.zip)

## Dựng lại

`frame.py` dựng bộ khung, cửa, đèn lồng và từng hàng ngói. `court.py` dựng bình phong, non bộ, sen và án thư. `mosaic.py` vẽ long, lân, quy, phụng và tạo các bản đồ màu, độ nhám, pháp tuyến cho mảng khảm và ngói liệt.

Dùng Blender 4.3.2, Python 3 với NumPy, SciPy, Pillow, Inkscape và ImageMagick. Chạy từ thư mục này. Mô hình dùng lại các bộ phận, vật liệu và công cụ xuất từ [Hiên tre](../hien-tre/), [Nhà ngói Bắc Bộ](../ngoi-bac/) và [Nhà đại điền chủ Nam Kỳ](../co-nam-bo/). Xem [nguồn ảnh Poly Haven CC0](../hien-tre/sources.txt) và [nét chữ Noto Serif CJK Bold](../ngoi-bac/chu.json).
```sh
export HOUSE=ruong-hue STUDIO="$PWD/studio"
mkdir -p "$STUDIO" ../../tep
python3 ../hien-tre/surfaces.py
python3 ../co-nam-bo/decor.py
python3 mosaic.py
AO=6 blender -b --factory-startup --python-exit-code 1 -P build.py
python3 compact.py
PARTS="$STUDIO/props" STUDIO="$STUDIO/pieces" AO=6 blender -b --factory-startup --python-exit-code 1 -P parts.py
SAMPLES=6 blender -b --factory-startup --python-exit-code 1 -P ../ngoi-bac/icons.py
montage $(ls "$STUDIO"/items/item-*.png | sort -V) -tile 8x14 -background none -geometry 191x191+0+0 -quality 91 ../../../nha-dat-360/do-dac-ruong-hue.webp
python3 archive.py
VIEWS=home,plan,inside,screen,basin,porch,study,roof SCALE=76 SPP=8 blender -b ../../tep/nha-dat-ruong-hue.blend --python-exit-code 1 -P photos.py
```

Mô hình dùng mét, Blender hướng Z lên, GLB hướng Y lên. Tệp `layout.json` chứa trục xoay các cánh cửa, mặt bằng di chuyển và danh mục hiển thị. Khi cập nhật `nha-dat-360/mat-bang.json`, giữ trường `bundle` và `megabytes` khớp với tệp ZIP đã tạo. `Danh-muc.csv` ghi kích thước từng mục theo cm và tọa độ tâm đáy theo mét trong hệ GLB.
