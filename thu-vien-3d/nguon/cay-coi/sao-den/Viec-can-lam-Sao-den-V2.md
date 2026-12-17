# Sao đen V2

[Ba dáng](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Sao-den-V2.jpg) · [Lá](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Sao-den-V2-la.jpg) · [Quả hai cánh](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Sao-den-V2-qua.jpg) · [Gốc và chạc](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Sao-den-V2-goc.jpg) · [Góc dàn trận](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Sao-den-V2-dan-tran.jpg) · [Rừng 90 cây](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Rung-sao-V2.jpg)

## Thay đổi

- Sao non có cành thấp lệch nhau, giảm lượng lộc vàng. Sao trưởng thành có thêm độ lệch của vòm. Sao cổ thụ có bốn cành khung bổ sung, sẹo và gốc cành gãy.
- Bạnh gốc, chạc và thân được dựng chung một lưới kín. Các gờ, rễ chìm, rêu, mùn, dương xỉ và cỏ mọc thành cụm. Vân vỏ bám theo đường cong thân.
- Thu nhỏ phiến lá và quả, giảm độ bóng, điều chỉnh gân, lá già, cuống, độ xoắn và màu của từng cặp cánh. LOD 1 giữ vị trí từng cuống. LOD 2 dùng tám cụm lá, có cỏ thấp và gốc chìm sâu hơn ở đầu rễ.
- Cảnh rừng có 30 cây mỗi dáng. Các cây con mọc thành nhóm theo khoảng trống, tầng cây thấp được vẽ theo cụm bằng WebGL.

## Đối chiếu V1 và V2

| Dáng | LOD 0 | LOD 1 | LOD 2 | Trung vị chiều dài phiến |
|---|---:|---:|---:|---:|
| Non | 196.616 → 175.396 | 54.100 → 49.041 | 3.828 → 3.888 | 22,1 → 19,1 cm |
| Trưởng thành | 354.430 → 295.945 | 93.609 → 81.547 | 5.053 → 5.093 | 33,3 → 27,1 cm |
| Cổ thụ | 373.294 → 357.749 | 99.268 → 97.394 | 5.620 → 6.500 | 38,3 → 30,7 cm |

Số tam giác tính riêng cho một mô hình. Mức xa tăng chi phí hình học do giữ thêm cành, bạnh gốc và cỏ. Có thể tắt cỏ riêng. Chỉ nên dùng bản chi tiết khi lên gần cây.

## Đã kiểm tra

- Kiểm tra lưới thân khép kín và tự giao, sự tiếp xúc từng cành khung và từng rễ phụ ở cả chín tệp. Kiểm tra hai đầu cuống lá ở LOD 0 và 1.
- Mở lại ba tệp Blender, kiểm tra màu đỉnh và họa tiết. Xem hướng dẫn dựng lại trong [README.txt](README.txt).
- [So V1 và V2 ở góc dàn trận](https://raw.githubusercontent.com/holinhcz/bach-nong-chi/a197a42fbd687fbee051e4ca9682a28372f818f2/thu-vien-3d/nguon/cay-coi/sao-den/Sao-den-V2-doi-chieu.jpg). Hàng trên là V1, hàng dưới là V2. Cả hai dùng LOD 2.

## Khi ghép vào bản đồ

- Chọn ngưỡng đổi LOD theo chiều cao cây trên màn hình và thử chuyển tiếp khi kéo camera. Tránh dùng cụm lá xa cho cảnh cận.
- Thử gốc trên dốc, đặt vùng va chạm quanh thân và bạnh chính, kiểm tra tán che quân.
- Đo thời gian dựng khung hình và bộ nhớ trong Unity với địa hình, bóng và 100 quân. Giữ màu đỉnh, lá hai mặt và ngưỡng cắt alpha. Gió hiện chạy trong trình xem WebGL, tệp GLB giữ tư thế tĩnh.
