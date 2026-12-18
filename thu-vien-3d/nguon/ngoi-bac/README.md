# Nhà ngói 3 gian 2 chái Bắc Bộ · V1

Mẫu nhà dân gian minh họa cho thư viện Nông Bách Chí. Đơn vị mét. Đây là một phương án dựng cảnh, không phải bản đo đạc một ngôi nhà cụ thể.

Ba gian giữa gồm bộ trường kỷ, gian thờ và sập gụ cùng tủ chè. Hai chái là buồng ngủ và chỗ chứa thóc. Từ cổng nhìn vào, kho và chuồng gà bên trái, bếp bên phải. Mái chính và ba mái phụ có thể tháo đồng thời. Cửa giữa mở hai cánh, các ô song bên cạnh cố định.

## Xem và tải

- [Xem nhà 3D](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&v=ngoi1)
- [Mặt bằng](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=top&v=ngoi1)
- [Bộ 76 mục](../../tep/ngoi-bac-v1-76-glb.zip)

Danh mục có 46 mục nội thất, 30 mục ngoại thất, bao gồm cả từng món và bộ ghép. Vị trí gốc trong Danh-muc.csv dùng trục Y đứng của GLB. Đặt tâm đáy từng mục tại tọa độ ghi trong bảng khi ghép vào cảnh khác. Không đặt cả bộ và món lẻ trùng nhau. Tệp ngôi nhà đầy đủ có cả những cây cau lặp lại và cỏ dại ven tường.

## Dựng bằng Blender

Dùng Blender 4.3.2, Python 3, NumPy, SciPy, Pillow và ImageMagick. Chạy trong thư mục này. Các hàm tạo vật dụng và xuất GLB dùng chung với thư mục ../hien-tre. Xem ../hien-tre/sources.txt về nguồn ảnh vật liệu CC0. Thư mục studio là nơi lưu dữ liệu làm việc.

```sh
export HOUSE=ngoi-bac STUDIO="$PWD/studio"
mkdir -p "$STUDIO" ../../tep
python ../hien-tre/surfaces.py
AO=12 RENDER=0 blender -b --factory-startup --python-exit-code 1 -P build.py
PARTS="$STUDIO/props" AO=9 blender -b --factory-startup --python-exit-code 1 -P parts.py
SAMPLES=9 blender -b --factory-startup --python-exit-code 1 -P icons.py
montage "$STUDIO"/items/item*.png -tile 8x10 -background none -geometry 191x191+0+0 -quality 94 do-dac-ngoi-bac.webp
BUILD=0 SAVE=0 SPP=12 SCALE=82 VIEWS=home,front,altar,tea,kitchen,plan,roof,well,granary,bed,stove,coop,gate,daybed,shed,porch,jar,inside blender -b --factory-startup --python-exit-code 1 -P build.py
```

Tệp toàn cảnh nằm trong ../../tep. layout.json chứa vùng va chạm, trục cửa, thông số máy ảnh và danh mục. Mô hình trong Blender dùng trục Z đứng và hướng mặt tiền về −Y. Khi đưa vào trò chơi, giữ gốc bản lề Cua_trai và Cua_phai. Trượt Then_truot sang trái trước khi xoay cánh cửa. Các nhóm mái gồm Mai_thao_roi, Mai_bep, Mai_kho và Mai_cong.

Hoành phi đọc từ phải sang trái là 德流光. Đôi câu đối là 祖宗功德千年盛 và 子孫榮華萬代春. Các đường nét trong chu.json lấy từ Noto Serif CJK Bold theo giấy phép SIL Open Font License. Có thể xuất lại bằng chu.py nếu máy có fontTools và phông Noto Serif CJK.

