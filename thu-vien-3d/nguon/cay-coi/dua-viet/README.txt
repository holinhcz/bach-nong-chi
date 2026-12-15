DỪA VIỆT · V7 | Nông Bách Chí
5 mẫu: dừa non, dừa trưởng thành, dừa sai quả, dừa già và dừa mọc cụm.
Mỗi mẫu có Blender và 3 mức GLB. V3 giữ dáng thân chính của V2, thêm phiến liền ở vài tàu non, thay đổi độ rủ/xoắn của lá chét, giảm kích thước quả và bó gọn buồng, gom rễ theo mảng và tách nhẹ ba gốc ở mẫu mọc cụm. V4 làm riêng lá chét xem cận: lưới dày hơn, sườn lá có gân nổi, phiến cong và bản đồ màu/normal cho mặt lá. Ba mức GLB giữ nguyên mọi phần ngoài lá; LOD1 và LOD2 giữ hình học cũ để chạy cảnh rộng.
V5 trả hình dáng, kích cỡ và cách xếp buồng quả về V2; lá, thân, bẹ, rễ và địa hình giữ nguyên từ V4.
V6 chỉ bổ sung 12 trái vào bốn buồng mẫu dừa sai quả (24 lên 36), cỡ trái vẫn theo V2. Các cây khác giữ nguyên file V5.
V7 xếp lại 36 trái thành bốn quầy sít, mỗi quầy có chín trái nằm xen hai lớp; thu ngắn cuống trái, giữ nguyên cỡ trái, thân, lá và bốn mẫu dừa còn lại.
Xem https://holinhcz.github.io/bach-nong-chi/dua-viet-360/?v=dua-7
Chỉnh sửa trong Blender bằng tệp .blend, bật Material Preview để xem bề mặt thân. LOD1 / LOD2 dùng để xem từ xa; LOD2 lược bỏ rễ và cỏ.
Tạo lại với Python 3, NumPy, SciPy và Pillow: python coconut.py 2 0 (mẫu 0–4, LOD 0–2).
blender -b --python-exit-code 1 -P verify_fruit.py
blender -b --python-exit-code 1 -P separate.py
python bank.py dựng lại cảnh Bến dừa minh họa từ 5 tệp LOD1. Cảnh này không phải bản tích hợp vào game.

Kiểm tra V7: đủ 36 trái ở cả 3 LOD, giữ chiều dài từng trái như V6. Ở bản cận, khoảng cách gần nhất tới trái khác trong cùng quầy (trung vị, đo trên lưới) giảm từ khoảng 14,6 cm còn 3,5 cm. Không phát hiện trái xuyên nhau hoặc xuyên lá, sống lá, bẹ hay thân.
