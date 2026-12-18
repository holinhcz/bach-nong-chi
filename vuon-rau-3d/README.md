# Vườn rau 3D · Bản bàn giao

Bản xem thử hiện có: 7 loài, mỗi loài 3 dáng, cùng 70 ảnh dựng. Giữ nguyên hình học của bản Sites tại `571f5492248c845b811892b10c22091e951fa65d`.

## Mở và kiểm tra

Chạy từ thư mục này:

```sh
python3 -m http.server 8000 --directory dist
node verify.mjs
```

Mở http://localhost:8000. Trình xem cần WebGL để xoay 3D; nút **Tải GLB** xuất dáng đang chọn. Để xuất cả 21 dáng từ dòng lệnh:

```sh
export TMPDIR="$(mktemp -d)"
node build.mjs
```

Điểm đã ghi nhận, chưa sửa trong bản bàn giao: tán giàn dây leo còn thưa khi nhìn ngang; cần chỉnh dáng bí đỏ và khớp cuống.
