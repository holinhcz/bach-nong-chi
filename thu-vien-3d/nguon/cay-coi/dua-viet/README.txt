DỪA VIỆT · V3 | Nông Bách Chí
5 mẫu: dừa non, dừa trưởng thành, dừa sai quả, dừa già và dừa mọc cụm.
Mỗi mẫu có Blender và 3 mức GLB. V3 giữ dáng thân chính của V2, thêm phiến liền ở vài tàu non, thay đổi độ rủ/xoắn của lá chét, giảm kích thước quả và bó gọn buồng, gom rễ theo mảng và tách nhẹ ba gốc ở mẫu mọc cụm.
Xem https://holinhcz.github.io/bach-nong-chi/dua-viet-360/?v=dua-3
Chỉnh sửa trong Blender bằng tệp .blend, bật Material Preview để xem bề mặt thân. LOD1 / LOD2 dùng để xem từ xa; LOD2 lược bỏ rễ và cỏ.
Tạo lại với Python 3, NumPy, SciPy và Pillow: python coconut.py 2 0 (mẫu 0–4, LOD 0–2).
blender -b --python-exit-code 1 -P verify_fruit.py
blender -b --python-exit-code 1 -P separate.py
python bank.py dựng lại cảnh Bến dừa minh họa từ 5 tệp LOD1. Cảnh này không phải bản tích hợp vào game.
