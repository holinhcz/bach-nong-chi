# Chò chỉ V3 · Dầu rái V3 · Cây đa V11

Ba nhóm có 11 dáng, mỗi dáng gồm GLB chi tiết, LOD 1, LOD 2 và một tệp Blender. Đơn vị hình học là mét. Tán, màu và mùa ra hoa quả là mô phỏng minh họa.

- Bản chi tiết có phiến lá cong, gân, cuống và cổ cành. Chò chỉ và Dầu rái trưởng thành có cả hoa và quả để tiện quan sát. Dầu non chưa ra hoa. Hoa đa nằm bên trong cụm quả dạng sung nên không có lớp hoa ngoài.
- LOD 1 giữ vị trí cuống, gốc và chóp lá nhưng giảm số mặt. LOD 2 gộp lá theo chồi. Cả hai lược hoa và giữ quả ở vị trí cũ.
- Các nút soi dùng chỉ số tam giác của vật thể thật trong GLB chi tiết. Chọn **Hoa** rồi **Chùm** để chuyển từ một bông sang cả cụm. **Khớp cành** tách một cành mẹ và một nhánh con. Chọn **Toàn cây** để trở về.
- Trình xem đóng gói ZIP từ ba mức GLB của từng dáng. Tệp Blender tải riêng theo dáng.

## Dựng lại

Chạy từ thư mục này với Python có NumPy, SciPy, Pillow và Blender 4.3. Dữ liệu đầu vào là các GLB của 11 dáng tại commit `7b059724e12006f7fde117b41734af9951180e75`. Dùng một thư mục đầu vào riêng vì thuật toán đọc cấu trúc cành gốc của phiên bản trước. Các lệnh sau ghi vào thư mục tệp của thư viện trong bản làm việc hiện tại.

```sh
python cho_dau_da.py /tmp/nguon-cu/thu-vien-3d/tep ../../tep \
  cho-truong-thanh cho-dai-thu cho-ngan-nam \
  dau-non dau-truong-thanh dau-co-thu dau-moc-lech dau-rung-gia \
  da-lang da-ben da-rung
blender -b --python-exit-code 1 -P kiem_tra_cho_dau_da.py
for cay in cho-chi dau-rai cay-da
do
  blender -b --python-exit-code 1 -P "$cay/separate.py"
done
```

Phép thử dùng BVH để kiểm tra tiếp xúc bề mặt của các phần gỗ với cụm thân chính và từng cuống lá với gỗ trên bản chi tiết. Nó không chứng nhận các phần đã hàn đỉnh thành một khối kín. Mỗi tệp Blender giữ riêng các lớp để dễ chỉnh sửa.
