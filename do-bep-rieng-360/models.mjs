export const MODELS={
 'chen-men':{name:'Chén men',note:'Men kem, viền lam, chân chén có vành kê.',mod:'tableware',angle:[3.4,4.7,5.9]},
 'dia-men':{name:'Dĩa men',note:'Dĩa lòng nông, men kem và viền lam đồng bộ với chén.',mod:'tableware',angle:[2.2,6.7,5.3]},
 'dua-tre':{name:'Đôi đũa tre',note:'Hai chiếc đũa tre, đầu gắp vuốt nhỏ.',mod:'tableware',angle:[2.1,5.9,6.1]},
 'thau-nhom':{name:'Thau nhôm',note:'Lòng thau rộng, miệng cuộn mép, bề mặt nhôm cũ.',mod:'washware',angle:[2.7,4.7,6]},
 'ro-tre-kin':{name:'Rổ tre đan mau',note:'Nan khít hơn rổ thoáng, cạp tre có dây quấn.',mod:'washware',angle:[2.7,4.7,6]},
 'tu-bep-go':{name:'Tủ bếp gỗ',note:'Bốn cánh có bản lề, hai cánh trên ghép nan thoáng.',mod:'cupboard',angle:[3.5,2.55,6.9]}
};
export async function makeModel(T,id,options){
 const m=MODELS[id];if(!m)throw new RangeError('Mẫu 3D không tồn tại: '+id);
 const folder={tableware:()=>import('./tableware.mjs'),washware:()=>import('./washware.mjs'),cupboard:()=>import('./cupboard.mjs')};
 return (await folder[m.mod]()).build(T,id,options);
}
