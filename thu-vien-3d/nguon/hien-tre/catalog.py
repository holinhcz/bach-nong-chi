"""Named mesh selections shared by the website and thumbnail renderer."""
import json
from pathlib import Path
def selection(name,keys,angle=24):
    return [name,keys.split(),angle]
def series(key,n):return ' '.join(key+'_'+str(i+1) for i in range(n))
cups=series('Chen',5)
dishes=series('Bat',5)
seasoning=series('Hu',4)
tools=series('Dung_cu',5)
armoire='Chan_bat Vo_1 Vo_2 Vo_3 '+dishes+' '+seasoning+' Ro_tre Lop_1 Lop_2 Day_ot'
bedset='Giuong_chieu Chieu_coi Goi_trai Goi_phai Chan_vai'
tea='Am_tra Khay_dong '+cups
kitchen='Bep_cui Lo_1 Lo_2 Than_1 Than_2 Noi_dat Chao'
catalog=[
    [selection('Bộ bàn trà','Ban_tra Ghe_ngoai Ghe_trong Dia_oi '+tea,-39),
     selection('Bàn gỗ','Ban_tra'),selection('Ghế băng','Ghe_trong'),
     selection('Ấm trà','Am_tra',-18),selection('Chén trà','Chen_3'),
     selection('Khay đồng','Khay_dong'),selection('Đĩa ổi','Dia_oi'),
     selection('Chiếu dưới bàn','Chieu_tra'),
     selection('Giường và màn',bedset+' Man_tuyn',53),
     selection('Khung giường','Giuong_chieu',43),selection('Màn tuyn','Man_tuyn',53),
     selection('Gối vải','Goi_trai'),selection('Chăn kẻ','Chan_vai',47),
     selection('Chiếu cói','Chieu_coi'),selection('Phên ngăn','Phen_ngan',71),
     selection('Rương áo','Ruong_ao'),selection('Chiếu ngồi','Dem_ngoi'),
     selection('Khăn treo','Khan_treo',68),
     selection('Chạn bát',armoire,17),selection('Chồng bát','Bat_3'),
     selection('Vò sành','Vo_2'),selection('Hũ men','Hu_1'),selection('Rổ tre','Ro_tre'),
     selection('Chùm ớt','Day_ot'),selection('Bếp đôi',kitchen,-21),
     selection('Bếp cà ràng','Lo_1'),selection('Nồi có nắp','Noi_dat'),selection('Chảo gang','Chao'),
     selection('Giá treo','Gia_treo '+tools),selection('Muôi gỗ','Dung_cu_1'),
     selection('Chảo nhỏ','Dung_cu_2'),selection('Bàn sơ chế','Ke_bep Cui_bep Thot Dao_bep Gia_vi',-66),
     selection('Củi bếp','Cui_bep',-48),selection('Thớt gỗ','Thot'),
     selection('Dao bếp','Dao_bep',-38),selection('Hũ gia vị','Gia_vi')],
    [selection('Sạp hiên','Sap_tre'),selection('Thúng bí','Thung_bi'),
     selection('Nón lá','Non_la',-31),selection('Đèn dầu','Den_dau'),
     selection('Lu và gáo','Lu_nuoc Gao_dua',-14),selection('Lu nước','Lu_nuoc'),
     selection('Gáo dừa','Gao_dua',-21),selection('Chum có nắp','Chum_nho'),
     selection('Chổi','Choi'),selection('Bụi môn','Mon_phai',29),
     selection('Chậu hoa cúc','Chau_phai'),selection('Củi bên hông','Cui_ngoai',63),
     selection('Cửa và then','Cua_trai Cua_phai Then_truot',16),
     selection('Mái lá','Mai_thao_roi'),selection('Khung và vách','Vach_dat_va_khung'),
     selection('Nền và bậc','Nen_dap'),
     selection('Giỏ cá','Gio_ca'),selection('Nia tre','Nia_tre',152),
     selection('Guốc mộc','Guoc_moc',-34),selection('Hành tím','Hanh_tim'),selection('Chùm bắp khô','Bap_kho',-15)]
]
def include_window_hardware(plan):
    for label,keys,angle in catalog[1]:
        if 'Vach_dat_va_khung' in keys:
            for i,ranges in enumerate(plan['openingRanges'][1:],1):
                keys.extend([f'Chop_{i}_L',f'Chop_{i}_R'])
                keys.extend(key for key,part,*_ in ranges if part==-1)

if __name__=='__main__':
    import os
    studio=Path(os.getenv('STUDIO',Path(__file__).parent/'studio'))
    plan=json.loads((studio/'plan.json').read_text())
    include_window_hardware(plan)
    plan['catalog']=catalog
    (studio/'hien-tre.json').write_text(json.dumps(plan,ensure_ascii=False,separators=(',',':')))
