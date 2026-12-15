# Chuối Việt V2

[So V1 và V2](Chuoi-V2-doi-chieu.jpg) · [Năm mẫu](Chuoi-Viet-V2.jpg) · [Bốn góc](Chuoi-V2-bon-goc.jpg) · [Chi tiết](Chuoi-V2-chi-tiet.jpg) · [Ba mức](Chuoi-V2-LOD.jpg) · [Vườn chuối](Vuon-chuoi-V2.jpg)

Ảnh căn từng cây vừa khung. Mở Vuon-chuoi-V2.glb để so kích thước khi đặt tám cụm trên cùng địa hình.

## Mô hình

- Lá non cuộn hé, thân cây con thon hơn. Mép lá già rách lệch theo gân, có vệt vàng và khô nâu. Màu tán thay đổi theo tuổi lá và từng cây.
- Bẹ ôm ở chân cuống, có vết cắt, xơ và mép bong. Mầm và lá mục xen kẽ cỏ thưa. Bụi chuối có thân ngầm nối hai cây con với cây mẹ. Khi đặt lên đất, giữ cao độ gốc ở 0 để phần ngầm nằm dưới đất.
- Bắp thuôn, nhiều lớp lá bắc đỏ tím và các hàng hoa rủ. Quả cong lên, hai hàng so le trên nải, thưa dần và nhỏ hơn ở dưới. Mẫu trĩu buồng có 8 nải với 97 quả. Bụi mẹ con có 6 nải với 75 quả.
- Mức gần và trung giữ từng quả. Mức xa gộp theo nải và bỏ cỏ, lá mục.

| Mẫu | Tam giác gần V1 | Gần V2 | Trung V2 | Xa V2 |
|---|---:|---:|---:|---:|
| Chuối non | 36.980 | 17.606 | 4.450 | 1.202 |
| Chuối trưởng thành | 66.014 | 33.434 | 8.042 | 2.150 |
| Chuối trổ hoa | 69.064 | 37.656 | 9.070 | 2.200 |
| Chuối trĩu buồng | 82.153 | 48.713 | 13.479 | 2.756 |
| Bụi chuối | 149.083 | 73.131 | 20.829 | 5.058 |

## Kiểm tra trước khi xuất

Chạy các lệnh trong README.txt. Mã check_contacts.py dùng Blender kiểm tra lưới tam giác của cả 15 GLB do banana.py tạo. Phép thử dựa vào thứ tự mặt và dữ liệu extras của bộ dựng. Nếu chỉnh tay rồi xuất lại bằng phần mềm khác, cần giữ hoặc tạo lại các chỉ mục tương ứng.

- Ở mức gần và trung, mọi quả đều chạm phần cuống. Không phát hiện giao cắt giữa hai quả khác nhau, tính cả đầu hoa khô.
- Cả ba mức đều qua kiểm tra giữa các phiến lá, giữa phiến lá với cuống buồng, bắp và quả. Đọt cuộn được tính như một lá riêng. Bẹ khô gắn vào thân.
- Cuống lá, bẹ và các lớp ở gốc được dựng chồng vào thân để có thể chỉnh từng bộ phận trong Blender. Ở mức xa, chương trình kiểm tra cả việc từng nải chạm cuống và các nải tách nhau. Chỉ những cặp bề mặt đã nêu được kiểm tra.

## Khi đưa vào game

- Các cây đang đứng yên. Khi thêm gió, giữ gốc cố định, cho mép lá rách uốn nhiều hơn gân và kiểm tra lại các tư thế cực đại.
- Thử đổi mức khi cuộn camera, theo dõi mép lá và nải xa. Cân chỉnh ngưỡng chuyển theo chiều cao cây trên màn hình.
- Đo thời gian khung hình với nhiều bụi và 100 quân. Kiểm tra chọn quân dưới tán, đường đi quanh chân bụi và độ bám đất trên dốc.
