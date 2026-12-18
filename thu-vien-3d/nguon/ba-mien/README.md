# Ba nhà Việt trong thư viện Nông Bách Chí

Các mẫu là phương án minh họa cho bản đồ 3D. Các kích thước, công năng và hoa văn được chọn theo từng mẫu, không lấy từ bản đo di tích.

| Mẫu | Ngang nhà chính | Buồng ngủ | Trong nhà | Ngoài nhà |
| --- | ---: | ---: | ---: | ---: |
| [Bắc Bộ V5](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=top&v=ngoi5) | 16,5 m | 2 | 57 | 32 |
| [Nam Bộ V5](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-co-nam-bo&goc=top&v=nambo5) | 20 m | 3 | 76 | 39 |
| [Huế V4](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ruong-hue&goc=top&v=hue4) | 24 m | 4 | 79 | 47 |

Nhìn từ sân vào, Bắc Bộ giữ hai buồng ở hai chái. Nam Bộ có buồng chính phía trái, phòng sổ sách phía phải và hai buồng dọc hành lang phải. Sân sau lát gạch rộng 9,35 × 9 m. Dãy tắm giặt và vệ sinh nằm khuất sau vách lam bên trái. Nhà dưới có kho lúa mở được từ hai phía, gian ăn và bếp củi. Nhà rường Huế đặt thư phòng và trà thất ở hai đầu nhà chính, bốn buồng ngủ dọc hai bên sân trong rộng 10 × 10 m. Nhà ngang nối hai dãy ở cuối sân, có kho, bếp, gian ăn và hai khu tắm.

Ở Nam Bộ và Huế, bốn máng xối nối hai mái dọc với mái trước và mái sau. Chọn `goc=aerial` để xem toàn mái, `goc=seams` hoặc `goc=eaves` để xem sát mép ngói.

## Nội thất

- Bắc Bộ giữ trường kỷ gỗ, sập gụ, tủ chè và khay trầu. Đôi bình thờ cắm cúc vàng. Bộ ấm chén hoa lam đi cùng hũ trà men rêu.
- Nam Bộ có trường kỷ lưng mây đan, bàn khảm, ấm men ngọc và ván ngựa. Giường chính có diềm ca rô. Buồng thứ ba đặt rương dọc tường ngoài.
- Huế dùng trường kỷ chạm sen, sứ men lam và diềm gấm. Hai buồng phía đông có thêm rương áo, tủ buồng phía tây mở về phía giường.

Chọn **Nội thất** để xem từng món. Hũ trà và muỗng tre thuộc bộ trường kỷ, có thể chọn riêng.

## Dựng lại

Chạy trong thư mục này với Blender 4.3.2, Python 3, NumPy, SciPy, Pillow, Inkscape và ImageMagick. Bộ dựng lấy chi tiết gỗ, gốm, đồ dùng, hình khảm và [vật liệu Poly Haven](../hien-tre/sources.txt) từ các thư mục cùng cấp. Chữ Hán dùng đường nét từ [Noto Serif CJK Bold](../ngoi-bac/chu.json), giấy phép SIL Open Font License.

```sh
set -eu
export HOUSE=ruong-hue
export STUDIO="$PWD/studio/$HOUSE"
case "$HOUSE" in
  ngoi-bac) export VERSION=5 TITLE='Nhà ngói Bắc Bộ' ;;
  co-nam-bo) export VERSION=5 TITLE='Nhà đại điền chủ Nam Kỳ' ;;
  ruong-hue) export VERSION=4 TITLE='Phủ đệ nhà rường Huế' ;;
esac
mkdir -p "$STUDIO/pieces" ../../tep
python3 ../hien-tre/surfaces.py
python3 ../co-nam-bo/decor.py
python3 ../ruong-hue/mosaic.py
python3 finishes.py
AO=6 RENDER=0 blender -b --factory-startup --python-exit-code 1 -P build.py
STUDIO="$STUDIO/pieces" python3 compact.py
PARTS="$STUDIO/props" STUDIO="$STUDIO/pieces" AO=6 RENDER=0 blender -b --factory-startup --python-exit-code 1 -P parts.py
SAMPLES=4 blender -b --factory-startup --python-exit-code 1 -P ../ngoi-bac/icons.py
montage $(ls "$STUDIO"/items/item-*.png | sort -V) -tile 8x -background none -geometry 191x191+0+0 -quality 92 "../../../nha-dat-360/do-dac-$HOUSE.webp"
python3 archive.py
VIEWS=home,plan,inside SCALE=76 SPP=8 blender -b "../../tep/nha-dat-$HOUSE.blend" --python-exit-code 1 -P photos.py
```

Đổi `HOUSE` cho từng mẫu. Mỗi mẫu dùng một thư mục `tex` độc lập vì vải và men sứ có cùng tên tệp nhưng khác họa tiết. Khi thay danh mục, dùng thư mục xuất trống cho các món riêng và ảnh thu nhỏ. Kiểm tra kích thước, vị trí và bộ đệm hình học bằng `archive.py`. Mô hình dùng mét. Trục đứng của Blender là Z, mặt tiền hướng về −Y. GLB dùng trục đứng Y. Tâm đáy và kích thước các bộ riêng nằm trong `Danh-muc.csv` của gói ZIP. Các bộ lớn có thể chứa những món được tách riêng trong cùng danh mục.

Khi cập nhật `nha-dat-360/mat-bang.json`, ghép dữ liệu từ `layout.json` vào mẫu tương ứng. Giữ các điểm nhìn `estate.rooms`, `estate.angles` và cập nhật `bundle`, `megabytes`. Mỗi phần tử `motion` ghi tên cánh, nhóm điều khiển, góc mở theo radian và cánh dẫn nếu có. Tháo cả `Mai_thao_roi` và các nhóm trong `extraRoofs` để xem mặt bằng.
