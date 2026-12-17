"""Tuples are keyed by permanent library number, starting at dc-49."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
zones=['Đá tự nhiên Việt Nam','Nông thôn và đồng bằng','Miền núi Việt Nam','Đô thị và xây dựng','Sông nước và ven biển','Kiến trúc cổ Việt Nam']
types={}
def register(start,zone,items):
 for i,line in enumerate(items.strip().splitlines(),start):
  name,color,forms=line.split('|')
  types[i]=(name,color,forms.split(','),zones[zone])
register(49,0,"""
Đá xanh Thanh Hóa|647177|Khối xanh,Phiến ngang,Mặt chẻ,Vỉa vát,Tảng nứt
Đá trắng Nghệ An|dbd7ce|Đỉnh trắng,Phiến sữa,Mặt vỡ,Gân chéo,Vân xám
Đá ong Đường Lâm|b6683e|Tảng ong,Phiến thấp,Mặt cắt,Góc sứt,Lõi đỏ
Bazan phong hóa Tây Nguyên|955f51|Lõi đen,Tảng bè,Mặt tách,Cạnh gãy,Khối đỏ
Đá vôi xám Hà Giang|777b78|Sống cao,Lưỡi dẹt,Chóp cụt,Gân xiên,Sống kép
Đá vôi Ninh Bình|afa994|Khối tai,Phiến chân,Mỏm vỡ,Lưng dốc,Cụm karst
Granit Bình Định|bd9282|Tảng hồng,Phiến lớn,Mặt thô,Cạnh vát,Đỉnh gãy
Đá tổ ong xám|888b81|Khối rỗ,Phiến dẹt,Mặt rỗ,Góc nghiêng,Hốc sâu
Đá phiến sét|65636a|Vỉa dày,Lá mỏng,Đứt lớp,Lớp xiên,Bậc chồng
Đá gneiss|ac9c91|Gân uốn,Phiến vân,Mặt gãy,Vân xiên,Vân dải
Đá cuội kết|a78d72|Tảng cuội,Phiến cuội,Lõi vỡ,Sườn lộ,Cuội thô
Đá silic|927564|Khối đặc,Phiến nâu,Mặt vỡ,Góc nhọn,Lưng gãy
Mạch thạch anh|827671|Mạch đứng,Mạch ngang,Mạch đôi,Mạch xiên,Đới vỡ
Sa thạch Việt Nam|ce9966|Tảng cát,Phiến cát,Mặt chẻ,Vân dốc,Bậc mòn
Than đá Quảng Ninh|34343c|Khối than,Phiến than,Mặt vỡ,Vỉa xiên,Lớp giòn
""")
register(64,1,"""
Đá bờ ruộng|8b826a|Bờ ngắn,Góc ruộng,Hai hàng,Bờ cong,Bờ thấp
Đá bờ ao|81836a|Bờ thẳng,Góc ao,Kè đôi,Bờ cong,Bãi thoải
Đá chân đê|918670|Mái ngắn,Mái rộng,Chân kép,Đê cong,Mái dài
Đá lẫn đất bùn|796857|Bùn non,Bãi bùn,Ổ trũng,Dải ngập,Đám đá
Đá kê chân cột nhà|8d877c|Kê vuông,Kê tròn,Đế kép,Chân loe,Kê thấp
Đá kê bếp|645849|Ba hòn,Bếp dài,Bệ cao,Bếp thấp,Bếp đôi
Bậc đá xuống ao|898976|Ba bậc,Năm bậc,Lệch trái,Lối hẹp,Bậc rộng
Đá giếng làng|958976|Giếng tròn,Miệng rộng,Thành cao,Giếng thấp,Vành kép
Đá lát sân quê|a08972|So le,Hàng ngang,Ô vuông,Lối nhỏ,Sân rộng
Đá xếp hàng rào|8a8172|Hai lớp,Ba lớp,Chân rộng,Vạt cong,Bốn lớp
Đá mài dao|78756b|Thỏi dài,Viên bầu,Lòng mòn,Cạnh vát,Phiến rộng
Cối đá cổ|88847a|Cối tròn,Cối sâu,Miệng loe,Thân bầu,Cối thấp
Đá chặn cổng|837a68|Tảng đơn,Cặp chặn,Trụ thấp,Đầu tròn,Khối vuông
Đá rải đường làng|a59176|Dải hẹp,Vệt đôi,Cụm nhỏ,Mặt đường,Rìa đường,Thưa hạt,Đám dày,Dải cong
""")
register(78,2,"""
Tường đá người Mông|797a72|Tường thấp,Tường cao,Chân rộng,Tường uốn,Đầu hồi
Đá bậc ruộng vùng cao|907b5c|Một tầng,Hai tầng,Ba tầng,Bờ uốn,Bờ cao
Đá sạt lở ven đèo|867366|Vạt sạt,Dải trượt,Chân dốc,Vệt nhỏ,Đám lớn
Đá phiến dựng nghiêng|737778|Vỉa đơn,Song phiến,Chùm ba,Dãy xiên,Sống dài
Đá karst rãnh sâu|858781|Sống đơn,Hai chóp,Cụm nhọn,Đỉnh lệch,Rừng đá
Đá chân thác phủ rêu|646e54|Tảng thấp,Bệ đôi,Bậc thác,Dải ướt,Chân rộng
Đá ven đường mòn|897965|Gờ thấp,Cụm bên,Rìa dốc,Lối đi,Dải gãy
Đá xen rễ đại thụ|757464|Rễ ôm,Rễ kép,Rễ xiên,Rễ tràn,Rễ nổi
Đá vỡ do phong hóa|a48670|Tảng sứt,Đôi mảnh,Cụm tách,Sườn vỡ,Mảng vụn
Đá lẫn đất đỏ bazan|834431|Gò thấp,Bãi đá,Rãnh cạn,Vệt dài,Cụm lớn
""")
register(88,3,"""
Đá bó vỉa hè|a3a39d|Đoạn thẳng,Góc phố,Đoạn cong,Đoạn dốc,Mép vát
Đá lát vỉa hè|a6a39b|So le,Song song,Ô vuông,Lối hẹp,Mảng lớn
Đá lát đường cổ|887f73|Lát lệch,Hàng dọc,Ô nhỏ,Ngõ hẹp,Phố rộng
Granit đánh bóng|787577|Tấm đơn,Tấm đôi,Tấm vuông,Dải dài,Bốn tấm
Đá hoa cương nhám|b9a299|Khổ lớn,Chữ nhật,Ô vuông,Lối dọc,Khổ nhỏ
Đá ốp tường|ad967d|Thanh dài,Hàng lệch,Viên ngắn,Nẹp cong,Bản lớn
Đá chẻ xây móng|8a847b|Một hàng,Hai hàng,Chân dày,Móng cong,Bốn hàng
Đá hộc công trình|81807d|Khối đơn,Cặp hộc,Cụm ba,Hàng hộc,Mảng hộc
Đá dăm 1×2|9f9b90|Dải ngắn,Vệt đôi,Ổ đá,Mảng rộng,Ven mép,Rải thưa,Rải dày,Dải cong
Đá dăm 2×4|969592|Dải ngắn,Vệt đôi,Ổ đá,Mảng rộng,Ven mép,Rải thưa,Rải dày,Dải cong
Đá dăm 4×6|8d8983|Dải ngắn,Vệt đôi,Ổ đá,Mảng rộng,Ven mép,Rải thưa,Rải dày,Dải cong
Đá cấp phối|998d7a|Dải hẹp,Vệt đôi,Ổ đá,Mảng rộng,Ven mép,Rải thưa,Rải dày,Dải cong
Đá mi|aca699|Dải hẹp,Vệt đôi,Ổ đá,Mảng rộng,Ven mép,Rải thưa,Rải dày,Dải cong
Đá kè taluy|797a76|Dốc thấp,Sườn dài,Giật cấp,Cung cong,Mái cao
Đá lát công viên|b4a492|Hàng lệch,Hàng dọc,Ô vuông,Lối hẹp,Sân rộng
Đá bậc tam cấp|a9a79e|Cấp thẳng,Chiếu rộng,Cấp lệch,Bậc hẹp,Hai má
Đá trang trí sân vườn|88877a|Chủ đơn,Song thạch,Ba tảng,Bốn tảng,Tiểu cảnh
""")
register(105,4,"""
Đá kè bờ sông|7a7766|Kè thấp,Góc kè,Hai tầng,Bờ uốn,Mái dài
Đá kè biển|706f69|Chắn sóng,Bờ dài,Mái đôi,Đê cong,Chân rộng
Đá chân cầu|80796c|Trụ đơn,Trụ dài,Trụ đôi,Mũi trụ,Bệ rộng
Đá ngập nửa nước|656d63|Tảng đơn,Cặp đá,Bãi ba,Cụm thấp,Bãi ngập
Đá phủ tảo xanh|63704a|Bầu tròn,Lưng đôi,Cụm ba,Bãi thấp,Dải dài
Đá bám hà lâu năm|716d5e|Mảng hà,Hà non,Vệt xiên,Dải bám,Ổ dày
Đá lẫn vỏ sò|ad9278|Bãi vỏ,Đám cuội,Ổ vỏ,Vệt triều,Dải dài
Đá bị muối biển ăn mòn|b09e86|Tảng muối,Lưng phẳng,Gờ vỡ,Vách vát,Hốc xói
Đá bãi triều|827c6d|Bãi thấp,Gành đôi,Bãi ba,Rãnh triều,Sống dài
Sỏi lẫn cát bùn|96836a|Bãi hẹp,Vệt đôi,Ổ sỏi,Bãi rộng,Mép cát,Thưa sỏi,Dày sỏi,Vệt cong
""")
register(115,5,"""
Chân tảng đình chùa|88877b|Đài sen,Đế tròn,Đế kép,Bát giác,Đế vuông
Đá lát sân đình|9f907d|Lát so le,Hàng ngang,Ô vuông,Đường thần,Sân lớn
Đá thành cổ|958470|Tường thấp,Lớp dày,Chân xoè,Tường cong,Bốn lớp
Đá bậc thềm cổ|968d7c|Ba bậc,Năm bậc,Lệch vai,Lối nhỏ,Thềm rộng
Bia đá phong hóa|8c8c81|Trán tròn,Bia cao,Trán vòm,Bia thấp,Đế kép
Lan can đá|989687|Một nhịp,Hai nhịp,Trụ cao,Bản thấp,Ba nhịp
Trụ đá cổ|949184|Trụ vuông,Trụ tròn,Trụ cao,Bát giác,Đầu búp
Đá cầu cổ|888577|Một nhịp,Hai nhịp,Mặt ghép,Nhịp hẹp,Ba nhịp
Đá xây mộ|89857b|Mộ đơn,Viền cao,Mộ đôi,Bậc thấp,Nắp kín
Đá cổng làng|978a76|Cổng đơn,Trụ cao,Ba cửa,Mái bằng,Cổng rộng
""")
assert list(types)==list(range(49,125))
def slug(k,j):return f'dc-{k:02d}-{j+1}'
def selections():
 return [(k,j) for k,row in types.items() for j in range(len(row[2]))]
