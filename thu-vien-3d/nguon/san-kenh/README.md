# Nhà sàn ven kênh Nam Bộ V2

Mô hình minh họa cho thư viện Nông Bách Chí. Đơn vị mét. Trục đứng trong Blender là Z, trong GLB là Y. Sàn chính cao 1,815 m, mặt nước trung bình 0,33 m, sàn rửa 0,73 m. Cầu ván bên trái nối với bờ. Bảy bậc bên phải dẫn xuống bến.

Khi ghép vào bản đồ, có thể ẩn Mat_kenh, Bo_kenh, các nhóm bắt đầu bằng Dua_nuoc và Bong_sung nếu đã có bờ và mặt nước riêng. Giữ các trục xoay của Cua_trai và Cua_phai. Then_truot trượt sang trái trước khi mở cửa. Mai_thao_roi chứa phần mái chính và mái hiên.

## Dựng lại

Cần Blender 4.3.2, Python 3, NumPy, SciPy, Pillow và ImageMagick. Chạy trong thư mục này. Bộ dựng dùng chung thư viện hình học, các vật dụng và vật liệu ở ../hien-tre. Các hàm lợp mái dựa trên bộ dựng ở ../hai-nha. Xem ../hien-tre/sources.txt để biết nguồn ảnh CC0.

```sh
export HOUSE=san-kenh STUDIO="$PWD/studio"
mkdir -p "$STUDIO" ../../tep
python ../hien-tre/surfaces.py
AO=14 RENDER=0 blender -b --factory-startup --python-exit-code 1 -P build.py
SAMPLES=6 blender -b --factory-startup --python-exit-code 1 -P icons.py
montage "$STUDIO"/items/item*.png -tile 8x9 -background none -geometry 172x172+0+0 -quality 92 do-dac-san-kenh.webp
PARTS="$STUDIO/props" AO=10 blender -b --factory-startup --python-exit-code 1 -P parts.py
BUILD=0 SAVE=0 SPP=10 SCALE=94 VIEWS=home,boat,pier,bridge,hammock,plan,inside,net blender -b --factory-startup --python-exit-code 1 -P build.py
```

Tệp nhà chính nằm trong ../../tep. Trong studio, layout.json lưu mặt bằng, các vùng va chạm và danh mục. Danh-muc.csv trong props ghi kích thước và vị trí gốc từng món. Các tệp GLB rời đặt gốc ở tâm đáy. Một số bộ đã chứa các món đơn. Ảnh đại diện được khử nhiễu bằng Intel Open Image Denoise.

Đặt VIEWS=detail để xuất 20 góc kiểm tra cận cảnh. Mặt nước chừa khoảng trống theo thân xuồng. Nếu dời xuồng, cần dựng lại mặt nước.

Trình xem dùng nha-dat-360/?mon=nha-dat-san-kenh. Thêm &goc=boat, &goc=footbridge, &goc=landing, &goc=seat, &goc=lo, &goc=lily hoặc &goc=top để chọn góc vào.

