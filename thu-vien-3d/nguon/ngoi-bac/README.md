# Nhà ngói 3 gian 2 chái Bắc Bộ · V2

Mẫu nhà dân gian minh họa trong thư viện Nông Bách Chí. Kích thước được chọn để dựng cảnh. Đơn vị mét.

Từ sân gạch nhìn vào, ba gian giữa rộng 3,5 m mỗi gian, buồng ngủ hai đầu rộng 3 m mỗi buồng. Khoảng cách giữa hai trục hồi là 16,5 m, lòng nhà sâu 6,5 m tính theo trục tường, hiên sâu 2,2 m tới hàng cột. Gian giữa thờ tổ tiên, hai bên kê trường kỷ và sập gụ. Phía sau gian kê sập có cửa hậu dẫn ra lối lát gạch. Bếp và kho thóc nằm trong nhà ngang phía sau, có cửa riêng, ngăn bằng tường. Cửa chính mở hai cánh, các ô song bên cạnh cố định. Cửa hậu dựng ở trạng thái mở.

- [Xem nhà 3D](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&v=ngoi2)
- [Mặt bằng](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=top&v=ngoi2)
- [Buồng trái](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=bed&v=ngoi2)
- [Buồng phải](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=second&v=ngoi2)
- [Cửa hậu](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=passage&v=ngoi2)
- [Bếp](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=kitchen&v=ngoi2)
- [Kho thóc](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=granary&v=ngoi2)
- [Bộ 72 mục](../../tep/ngoi-bac-v2-72-glb.zip)

Danh mục có 48 mục nội thất và 24 mục ngoại thất, bao gồm cả từng món và bộ ghép. Tệp Danh-muc.csv dùng trục Y đứng của GLB. Đặt tâm đáy từng mục tại tọa độ ghi trong bảng khi ghép vào cảnh khác. Chọn bộ hoặc món đơn để tránh trùng hình.

## Dựng bằng Blender

Dùng Blender 4.3.2, Python 3, NumPy, SciPy, Pillow và ImageMagick. Chạy trong thư mục này. Các hàm tạo vật dụng và xuất GLB dùng chung với thư mục ../hien-tre. Xem ../hien-tre/sources.txt về nguồn ảnh vật liệu CC0. Thư mục studio là nơi lưu dữ liệu làm việc.

```sh
export HOUSE=ngoi-bac STUDIO="$PWD/studio"
mkdir -p "$STUDIO" ../../tep
python ../hien-tre/surfaces.py
AO=12 RENDER=0 blender -b --factory-startup --python-exit-code 1 -P build.py
PARTS="$STUDIO/props" AO=9 blender -b --factory-startup --python-exit-code 1 -P parts.py
SAMPLES=9 blender -b --factory-startup --python-exit-code 1 -P icons.py
montage "$STUDIO"/items/item*.png -tile 8x9 -background none -geometry 191x191+0+0 -quality 94 do-dac-ngoi-bac.webp
BUILD=0 SAVE=0 SPP=12 SCALE=82 VIEWS=home,plan,front,inside,bed,second,passage,rear,kitchen,granary,wardrobe,altar,tea,roof,stove,shelf,daybed,porch,jar blender -b --factory-startup --python-exit-code 1 -P build.py
```

Tệp toàn cảnh nằm trong ../../tep. layout.json chứa vùng va chạm, trục cửa, thông số máy ảnh và danh mục. Mô hình trong Blender dùng trục Z đứng và hướng mặt tiền về −Y. Khi đưa vào trò chơi, giữ gốc bản lề Cua_trai và Cua_phai. Trượt Then_truot sang trái trước khi xoay cánh cửa. Các nhóm mái gồm Mai_thao_roi và Mai_bep.

Hoành phi đọc từ phải sang trái là 德流光. Đôi câu đối là 祖宗功德千年盛 và 子孫榮華萬代春. Các đường nét trong chu.json lấy từ Noto Serif CJK Bold theo giấy phép SIL Open Font License. Có thể xuất lại bằng chu.py nếu máy có fontTools và phông Noto Serif CJK.

