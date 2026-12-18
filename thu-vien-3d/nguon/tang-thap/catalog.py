from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
groups=[
 ('tang-duong-xi','Dương xỉ',[
 ('non','Lá non cuộn','Đọt non','Đọt cuộn xoắn, vảy nâu bám cuống, các lá chét đang mở.'),
 ('bui','Bụi trưởng thành','Bụi xanh','Lá lược vươn nhiều tầng, lá chét có răng cưa và gân giữa.'),
 ('gia','Lá già','Lá già','Lá ngoài rủ xuống, lẫn lá khô, mép sứt và ổ túi bào tử ở mặt dưới.')]),
 ('tang-than-thao','Cỏ rừng và cây thân thảo',[
 ('co','Cỏ rừng','Cỏ rừng','Bụi cỏ lá hẹp có bẹ, lá già ngả rạp và bông thưa phân nhánh.'),
 ('ray','Ráy','Ráy','Phiến lá mũi tên có hai thùy gốc, gân bên nổi và cuống sát khe lá.'),
 ('mon','Môn rừng','Môn','Cuống đính phía trong phiến hình khiên, chóp rủ, gân tỏa từ điểm đính.'),
 ('dong','Dong rừng','Dong','Lá thuôn rộng với gân xiên dày, bẹ lá ôm nhau và lá non cuộn ống.')]),
 ('tang-qua-hat','Quả và hạt rụng',[
 ('tram','Quả trám đen','Trám','Quả thuôn hai đầu, vỏ tím đen có phấn, bên cạnh là hạch cứng có gờ.'),
 ('lim','Hạt lim xanh','Lim','Hạt dẹt nâu sẫm có rốn hạt, xen mảnh vỏ quả gỗ nứt dọc.'),
 ('muc','Quả rừng mục','Quả mục','Vỏ nhăn sụp, vết hở lộ thịt quả sẫm và hạt, mảnh vỏ rời quanh gốc quả.')])]
keys=[g+'-'+row[0] for g,_,rows in groups for row in rows]
names=[row[1] for _,_,rows in groups for row in rows]
