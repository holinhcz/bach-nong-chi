# Đình làng ba gian · Cấp 1

Mô hình minh họa, đơn vị mét, cửa quay về −Y trong Blender và +Z trong glTF.
Nền 12 × 9 m gồm hiên sâu 2 m. Gian giữa rộng 4,2 m tính theo tim cột.
Cột cái và cột quân nằm trên bốn trục vì. Nhóm tên Mai_ dùng để tháo lớp lợp, hoành, rui và mè.
Các cấu kiện lặp dùng chung mesh. Dùng Make Single User trước khi sửa riêng một cấu kiện.

## Dựng lại

Mở ../../tep/dinh-lang.blend bằng Blender 4.3, giải nén tài nguyên vào thư mục textures cạnh tệp Blend bằng File > External Data > Unpack Resources > Write files to current directory.
Có thể đặt biến môi trường TEX trỏ tới thư mục ảnh đã giải nén.
Chạy từ thư mục chứa tập lệnh để ghi đè hai bản xuất trong ../../tep.

    blender -b --factory-startup --python-exit-code 1 -P build.py

Ảnh vật liệu dùng lại từ bộ nhà tranh trong ../hien-tre, gồm các vân tạo bằng mã và ảnh CC0 của Poly Haven. Xem danh mục nguồn và tác giả trong ../hien-tre/sources.txt.
