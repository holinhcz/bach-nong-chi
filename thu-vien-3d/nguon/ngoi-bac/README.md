# Nhà ngói 3 gian 2 chái Bắc Bộ · V3

Mẫu nhà dân gian minh họa trong thư viện Nông Bách Chí. Đơn vị mét. Khoảng cách giữa hai trục hồi là 16,5 m, lòng nhà sâu 6,5 m, hiên sâu 2,2 m đến hàng cột. Ba gian giữa rộng 3,5 m mỗi gian, hai buồng ngủ ở hai đầu rộng 3 m mỗi buồng. Kích thước dùng để dựng cảnh.

Từ sân trước nhìn vào, gian giữa thờ tổ tiên, gian trái kê trường kỷ và gian phải kê sập gụ. Cửa hậu ở gian phải luôn mở. Nhà ngang phía sau đã dịch sang trái 2,36 m để thẳng hàng với hồi phải của nhà chính. Bên trái sân sau là bình phong, phòng tắm và nhà vệ sinh có cửa riêng. Vật dụng trong nhà vệ sinh minh họa kiểu xí khô.

- [Toàn cảnh](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&v=ngoi3)
- [Mặt bằng](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=top&v=ngoi3)
- [Cửa bức bàn](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=door&v=ngoi3)
- [Cửa sổ hiên](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=window&v=ngoi3)
- [Sân sau](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=courtyard&v=ngoi3)
- [Phòng tắm](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=bath&v=ngoi3)
- [Nhà vệ sinh](https://holinhcz.github.io/bach-nong-chi/nha-dat-360/?mon=nha-dat-ngoi-bac&goc=wc&v=ngoi3)
- [Bộ 84 mục](../../tep/ngoi-bac-v3-84-glb.zip)

Nút Mở cửa điều khiển ba bộ cửa bức bàn, mỗi bộ gồm bốn cánh. Nút cửa sổ điều khiển 11 cặp chớp gỗ. Nút cửa phụ điều khiển hai cửa khu tắm và vệ sinh. Vào chế độ đi bộ sẽ mở cửa chính và hai cửa phụ. Chọn Tháo mái để xem cả ba khối nhà.

Danh mục có 54 mục nội thất và 30 mục ngoại thất, gồm từng món và bộ ghép. Danh-muc.csv dùng trục Y đứng của GLB. Đặt tâm đáy từng mục tại tọa độ ghi trong bảng khi ghép vào cảnh khác. Chọn bộ hoặc món đơn để tránh trùng hình.
## Dựng bằng Blender

Dùng Blender 4.3.2, Python 3, NumPy, SciPy, Pillow và ImageMagick. Chạy trong thư mục này. Các hàm tạo vật dụng và xuất GLB dùng chung với thư mục ../hien-tre. Xem ../hien-tre/sources.txt về nguồn ảnh vật liệu CC0. Thư mục studio là nơi lưu dữ liệu làm việc.

```sh
export HOUSE=ngoi-bac STUDIO="$PWD/studio"
mkdir -p "$STUDIO" ../../tep
python ../hien-tre/surfaces.py
AO=10 RENDER=0 blender -b --factory-startup --python-exit-code 1 -P build.py
PARTS="$STUDIO/props" AO=8 blender -b --factory-startup --python-exit-code 1 -P parts.py
SAMPLES=9 blender -b --factory-startup --python-exit-code 1 -P icons.py
montage "$STUDIO"/items/item*.png -tile 8x11 -background none -geometry 191x191+0+0 -quality 94 do-dac-ngoi-bac.webp
BUILD=0 SAVE=0 SPP=12 SCALE=82 VIEWS=home,plan,door,opened,window,shut,bath,wc,courtyard,wash,front,rear,kitchen,granary,passage,inside,bed,second,wardrobe,altar,tea,stove,daybed blender -b --factory-startup --python-exit-code 1 -P build.py
```

Tệp toàn cảnh nằm trong ../../tep. layout.json chứa vùng va chạm, trục cửa, thông số máy ảnh và danh mục. Mô hình trong Blender dùng trục Z đứng và hướng mặt tiền về −Y. Khi đưa vào trò chơi, giữ gốc bản lề của các cánh và thông số motion trong layout.json. Mỗi dòng ghi tên cánh, nhóm điều khiển, góc mở tính bằng radian và tên cánh dẫn nếu là cánh gấp. Trượt Then_truot sang trái trước khi xoay cánh cửa. Các nhóm mái gồm Mai_thao_roi, Mai_bep và Mai_tam.

Hoành phi đọc từ phải sang trái là 德流光. Đôi câu đối là 祖宗功德千年盛 và 子孫榮華萬代春. Các đường nét trong chu.json lấy từ Noto Serif CJK Bold theo giấy phép SIL Open Font License. Có thể xuất lại bằng chu.py nếu máy có fontTools và phông Noto Serif CJK.

