# Phượng vĩ V1 · Delonix regia

[Ba dáng cây](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/phuong-vi/Phuong-Vi-V1.jpg) · [Bốn góc xoay](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/phuong-vi/Phuong-V1-bon-goc.jpg) · [Lá, quả, hoa và gốc](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/phuong-vi/Phuong-V1-chi-tiet.jpg) · [So sánh LOD](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/phuong-vi/Phuong-V1-LOD.jpg) · [Hàng phượng](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/phuong-vi/Hang-phuong-V1.jpg)

| Dáng | Đặc điểm | Tam giác ở mức gần | LOD 1 | LOD 2 |
|---|---|---:|---:|---:|
| Phượng non | Thân thon, chồi xanh cốm, tán hở | 16.585 | 5.975 | 2.170 |
| Phượng tán xanh | Tán ô, quả dài dưới cành | 58.085 | 23.379 | 7.110 |
| Phượng đỏ | Gốc bè, cành ngang, hoa năm cánh và nụ | 132.021 | 33.043 | 13.034 |

Các lá kép mọc trên lưới cong hai mặt. Hàm dựng vật liệu tạo hình từng lá chét qua kênh alpha. Ở mức gần, hoa có cánh cờ vàng điểm đỏ, bốn cánh đỏ, nhị và nụ bên cạnh. Mẫu đỏ cho phép ẩn hoa riêng. Mức xa dùng hoa giản lược, bỏ quả và chi tiết sát đất. Kích thước của lá kép và hoa đã được tăng để nhìn rõ ở góc dàn trận.

[Dùng mã kiểm tra](verify_phuong.py) để kiểm tra lưới, vật liệu và điểm mọc lá của chín GLB. [Cảnh thử](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/phuong-vi/Hang-phuong-V1.glb) dùng sáu cây LOD 1. [Mẫu cũ](https://holinhcz.github.io/bach-nong-chi/thu-vien-3d/?nhom=cay-xanh&mon=cay-phuong) vẫn mở qua liên kết riêng.

## Khi đưa vào game

- Đo hiệu năng với 100 quân và nhiều tán cây chồng lên nhau. So sánh chi phí đổ bóng và phần trong suốt của lá.
- Thử hiện tượng nhấp nháy của lá nhỏ khi kéo camera. Chọn ngưỡng đổi LOD theo kích thước tán trên màn hình.
- Thử rễ và cánh rụng trên địa hình dốc. Giới hạn vùng chặn di chuyển theo gốc cây.
- Các mẫu hiện đứng yên. Khi thêm gió, giữ cuống bám vào cành và cho quả đung đưa nhẹ.
