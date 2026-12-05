export const MODELS={
 'xe-dap':{name:'Xe đạp đi chợ',note:'Khung thép thấp, giỏ trước, baga sau và chân chống đang mở.',mod:'bicycle',category:'phuong-tien',assetVersion:'xe-dap-1',angle:[3.3,2.45,7.8]},
 'chen-men':{name:'Chén men',note:'Men kem, viền lam, chân chén có vành kê.',mod:'tableware',angle:[3.4,4.7,5.9]},
 'dia-men':{name:'Dĩa men',note:'Dĩa lòng nông, men kem và viền lam đồng bộ với chén.',mod:'tableware',angle:[2.2,6.7,5.3]},
 'dua-tre':{name:'Đôi đũa tre',note:'Hai chiếc đũa tre, đầu gắp vuốt nhỏ.',mod:'tableware',angle:[2.1,5.9,6.1]},
 'thau-nhom':{name:'Thau nhôm',note:'Lòng thau rộng, miệng cuộn mép, bề mặt nhôm cũ.',mod:'washware',angle:[2.7,4.7,6]},
 'ro-tre-kin':{name:'Rổ tre đan mau',note:'Nan khít hơn rổ thoáng, cạp tre có dây quấn.',mod:'washware',angle:[2.7,4.7,6]},
 'thot-go':{name:'Thớt gỗ tròn',note:'Thớt gỗ lát ngang, có vân vòng và vết dùng nhẹ.',mod:'prep',angle:[2.5,5.9,6]},
 'dao-bep':{name:'Dao bếp cán gỗ',note:'Dao bếp kiểu gia dụng, cán gỗ có đinh tán.',mod:'prep',angle:[2.45,5.5,6.0]},
 'lu-nuoc':{name:'Lu nước',note:'Lu gốm miệng dày, lòng rỗng, thân phình.',mod:'waterware',angle:[2.8,3.7,6.1]},
 'gao-dua':{name:'Gáo dừa',note:'Gáo từ nửa gáo dừa, có cán tre và mối buộc.',mod:'waterware',angle:[2.0,5.4,6.5]},
 'ban-soan':{name:'Bàn soạn gỗ thấp',note:'Bàn bốn chân vuông, mặt ghép ván dày và giằng lùi sau.',mod:'prepTable',angle:[3.2,3.28,6.8]},
 'coi-da':{name:'Cối đá',note:'Cối đá lòng sâu, miệng dày bo nhẹ.',mod:'mortar',angle:[2.8,4.9,6.2]},
 'chay-go':{name:'Chày gỗ',note:'Thân gỗ thuôn, tay nắm nhỏ, đầu giã bo tròn.',mod:'grinding',angle:[1.4,4.9,6.5]},
 'va-canh':{name:'Vá canh',note:'Lòng vá kim loại, cán dài để múc canh.',mod:'serving',angle:[1.9,5.5,6.25]},
 'mam-nhom':{name:'Mâm nhôm tròn',note:'Lòng mâm rộng, vành cuốn thấp.',mod:'serving',angle:[2.45,6.2,5.7]},
 'kieng-noi-dat':{name:'Kiềng kê nồi đất',note:'Ba chân đặt lên chấu bếp, có vòng đỡ đáy nồi nhỏ.',mod:'stand',angle:[2.45,5.55,5.6]},
 'noi-dat':{name:'Nồi đất kho cá',note:'Thân gốm ám khói, hai tai đất và nắp rời.',mod:'claypot',angle:[3.1,3.8,6.2]},
 'tu-bep-go':{name:'Tủ bếp gỗ',note:'Bốn cánh có bản lề, hai cánh trên ghép nan thoáng.',mod:'cupboard',angle:[3.5,2.55,6.9]}
};
export async function makeModel(T,id,options){
 const m=MODELS[id];if(!m)throw new RangeError('Mẫu 3D không tồn tại: '+id);
 const folder={bicycle:()=>import('./bicycle.mjs?v=xe-dap-1'),mortar:()=>import('./mortar.mjs?v=da-mon-2'),tableware:()=>import('./tableware.mjs'),washware:()=>import('./washware.mjs'),cupboard:()=>import('./cupboard.mjs'),prep:()=>import('./prep.mjs'),waterware:()=>import('./waterware.mjs'),claypot:()=>import('./claypot.mjs'),stand:()=>import('./stand.mjs'),prepTable:()=>import('./prep-table.mjs?v=be-mat-6'),grinding:()=>import('./grinding.mjs?v=be-mat-6'),serving:()=>import('./serving.mjs?v=be-mat-6')};
 return (await folder[m.mod]()).build(T,id,options);
}
