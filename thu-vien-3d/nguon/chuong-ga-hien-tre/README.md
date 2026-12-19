# Chuồng gà hiên tre

Khung 3,2 × 2 m, sàn nứa cao 46 cm. Chừa 1,3 m phía trước cho thang và cửa phên.

Hai mặt mái, vì kèo, đòn nóc và dây buộc dùng chung hàm `roof(with_porch=False)` trong `../hien-tre/house.py`. Mái chính được thu theo khoảng cột của chuồng. Nhà hiên tre vẫn giữ mái hiên phụ theo mặc định.

Trong GLB, xoay Chot quanh Z tới π/2 trước khi xoay Cua_phen quanh Y từ 0 đến −1,49 rad để mở cửa. Ẩn Mai_la để nhìn vào trong. Trong Blender, trục đứng là Z.

Chạy từ thư mục này với Blender 4.3, NumPy, SciPy, Pillow và bộ công cụ hiên tre dùng chung. Ảnh bề mặt gốc dùng giấy phép CC0 của Poly Haven.

```sh
export STUDIO="$PWD/studio"
python3 ../hien-tre/surfaces.py
AO=10 blender -b --factory-startup --python-exit-code 1 -P build.py
```

## Bản game

Giữ thư mục studio của V3 để dùng các ảnh gốc. Dựng bản game bằng lệnh sau trong thư mục nguồn của chuồng.

```sh
python3 maps.py "$STUDIO/tex" "$PWD/game-studio/tex"
STUDIO="$PWD/game-studio" AO=12 blender -b --factory-startup --python-exit-code 1 -P game.py
```

Tệp `chuong-ga-hien-tre-360/chuong-ga-hien-tre-game.glb` chứa toàn bộ vật liệu, không cần bộ giải nén. Nút `Khung_chuong` gom các bộ phận tĩnh. Giữ nguyên trục xoay của `Cua_phen` và có thể ẩn `Mai_la`. Bản game dùng 56.374 tam giác kể cả cửa và chốt. Dung lượng tối đa là 3.000.000 byte. Bước tạo vật liệu cần thêm SciPy.

Để mở, xoay nút `Chot` từ 0 tới π/2 quanh Z cục bộ của GLB. Sau đó xoay `Cua_phen` từ 0 tới −1,49 rad quanh Y. Đóng cửa theo thứ tự ngược lại. Chọn góc Chốt cửa hoặc Thang tre để kiểm tra cận cảnh.

Khi nhìn gần sẽ thấy ít sợi rạ, mối buộc đơn giản và các thanh tre ít cạnh hơn.

Trên thư viện, thêm `&ban=so-sanh` vào liên kết của chuồng để đối chiếu hai mẫu. Thêm `&ban=game` để chỉ tải GLB game. Trang so sánh dùng chung camera và áp cùng thiết lập chiếu sáng.

### Cảnh thử LOD

Mở chuồng trong Thư viện 3D với tham số `&ban=lod`. Bấm **Chạy thử** để đi từ 6 m ra 44 m rồi trở về trong khoảng 16 giây. Có thể xoay, thu phóng hoặc kéo thanh khoảng cách. Các nút LOD khóa mẫu ở cùng góc máy. Ẩn nhà để xoay đủ vòng.

| Mức tự động | Khoảng cách tới tâm chuồng | Tam giác | Byte |
|---|---|---:|---:|
| LOD 0 | đến 12 m | 56.374 | 2.968.728 |
| LOD 1 | từ 18 đến 32 m | 17.568 | 928.976 |
| LOD 2 | từ 42 m | 8.915 | 425.596 |

Trong khoảng 12–18 m và 32–42 m, hai mẫu chia nhau điểm ảnh theo mặt nạ cố định (dithering). Tỉ lệ chuyển phụ thuộc kích thước chiếu tương đối trên cạnh ngắn màn hình. Chỉ số phần trăm cho biết mức đóng góp của mẫu nhẹ hơn. Nút tải GLB chọn mẫu chiếm tỉ lệ lớn hơn. Khi khóa LOD, mẫu được chọn hiện ngay.

Cảnh tải sẵn ba GLB và dùng chung bóng đổ từ LOD 0. Góc cửa và chốt được đồng bộ giữa các mẫu. Nhà hiên tre tải riêng và giữ nguyên độ chi tiết.

Sau khi tạo vật liệu bản game, chạy trong thư mục nguồn với cùng biến môi trường của bước dựng bản game.

```sh
for i in 1 2; do
  python3 lod_maps.py "$PWD/game-studio/tex" "$PWD/lod$i/tex" "$i"
  COOP_LOD="$i" STUDIO="$PWD/lod$i" AO=12 blender -b --factory-startup --python-exit-code 1 -P game.py
done
```
