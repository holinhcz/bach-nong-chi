from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
groups=[
 ('nen-dy-dia-y','Địa y',[
 ('da','Địa y bám đá','Trên đá','Tản dạng vảy chia ô trên mặt đá, xen mảng xám bạc và đĩa quả sẫm.'),
 ('than','Địa y bám thân cây','Thân cây','Các thùy xanh xám xếp lớp theo vỏ cây, có viền nhăn và đĩa quả nâu.'),
 ('go','Địa y bám gỗ mục','Gỗ mục','Cuống rỗng hình chén và vảy nhỏ chen giữa các thớ gỗ đang phân rã.')]),
 ('nen-dy-dat-rung','Đất rừng',[
 ('mun','Đất mùn','Đất mùn','Mùn nâu sẫm lẫn lá phân hủy, sợi rễ nhỏ, mảnh gỗ và cành vụn.'),
 ('am','Đất ẩm','Đất ẩm','Vệt nước đọng ở chỗ trũng, bùn ướt sẫm màu, bờ đất và sỏi nhỏ.'),
 ('do','Đất đỏ','Đất đỏ','Nền đất đỏ phong hóa có khe co ngót, sạn kết von và vụn đất khô.'),
 ('xoi','Đất xói mòn','Xói mòn','Rãnh phụ nhập vào dòng xói chính, lộ rễ và sỏi tích tụ ở chân dốc.')])]
keys=[g+'-'+row[0] for g,_,rows in groups for row in rows]
names=[row[1] for _,_,rows in groups for row in rows]
scans=['lichen_rock','tree_bark_03','rough_wood','mud_forest','brown_mud_03','red_laterite_soil_stones','red_dirt_mud_01']
