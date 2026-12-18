# Nhà cổ Nam Bộ · V1

Mô hình minh họa một nhà gỗ chữ Đinh ở Nam Bộ. Nhà chính có ba gian và hai chái, rộng 16 m, sâu 8 m tính cả hiên 2 m. Nhà dưới rộng 5 m, sâu 9 m, thẳng mép phải của nhà chính. Kích thước tính theo trục, chưa cộng phần đua mái và viền nền.

Từ hiên nhìn vào, chính giữa là gian thờ, bên trái đặt trường kỷ, bên phải kê bộ ván ngựa. Hai chái là buồng ngủ. Đi qua cửa hậu ở gian phải và hành lang có mái che để xuống bàn ăn, chạn và bếp củi. Bên trái là sân nước với sàn rửa, đôi lu, phòng tắm và nhà vệ sinh sau bình phong.

- [Xem toàn cảnh](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-co-nam-bo&v=nambo1)
- [Mặt bằng tháo mái](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-co-nam-bo&goc=top&v=nambo1)
- [Gian thờ](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-co-nam-bo&goc=altar&v=nambo1)
- [Nhà dưới](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-co-nam-bo&goc=granary&v=nambo1)
- [Sân nước](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-co-nam-bo&goc=courtyard&v=nambo1)
- [GLB](../../tep/nha-dat-co-nam-bo.glb) · [Blender](../../tep/nha-dat-co-nam-bo.blend) · [Bộ 92 mục](../../tep/co-nam-bo-v1-92-glb.zip)

**Mở cửa** điều khiển ba bộ cửa gập, mỗi bộ bốn cánh. **Cửa sổ** điều khiển 11 đôi cánh. **Cửa phụ** điều khiển hai cửa buồng, cửa hậu, cửa tắm và cửa vệ sinh. Khi vào nhà, các cửa phụ mở để đi lại. Có thể chọn **Nội thất** hoặc **Ngoại thất**, chọn món rồi nhấn **Soi gần**. Có 59 mục trong nhà và 33 mục ngoài nhà, gồm cả bộ và món lẻ. Khi ráp cảnh, tránh đặt trùng các món đã có trong bộ.

## Dựng lại

Dùng Blender 4.3.2, Python 3 với NumPy, SciPy, Pillow và ImageMagick. Chạy trong thư mục này. Bộ dựng dùng chung vật liệu, đồ dùng và cơ cấu bản lề từ [Hiên tre](../hien-tre/) và [Nhà ngói Bắc Bộ](../ngoi-bac/). Nguồn vân bề mặt nằm trong [danh sách ảnh Poly Haven CC0](../hien-tre/sources.txt). Chữ trên hoành phi và câu đối dùng đường nét Noto Serif CJK Bold từ [chu.json](../ngoi-bac/chu.json).

```sh
export HOUSE=co-nam-bo STUDIO="$PWD/studio"
mkdir -p "$STUDIO" ../../tep
python3 ../hien-tre/surfaces.py
AO=8 blender -b --factory-startup --python-exit-code 1 -P build.py
PARTS="$STUDIO/props" AO=6 blender -b --factory-startup --python-exit-code 1 -P parts.py
SAMPLES=8 blender -b --factory-startup --python-exit-code 1 -P ../ngoi-bac/icons.py
montage "$STUDIO"/items/item-*.png -tile 8x12 -background none -geometry 191x191+0+0 -quality 92 ../../../nha-dat-360/do-dac-co-nam-bo.webp
python3 archive.py
VIEWS=home,plan,altar,inside,door,detail,hall,kitchen SCALE=82 SPP=11 blender -b ../../tep/nha-dat-co-nam-bo.blend --python-exit-code 1 -P photos.py
```

Mô hình dùng mét, Blender hướng Z lên, GLB hướng Y lên. Tệp `layout.json` chứa trục xoay các cánh cửa, mặt bằng di chuyển và danh mục hiển thị. Khi cập nhật `nha-dat-360/mat-bang.json`, giữ trường `bundle` và `megabytes` khớp với tệp ZIP đã tạo. `Danh-muc.csv` ghi kích thước từng mục theo cm và tọa độ tâm đáy theo mét trong hệ GLB.
