export const KEY='kho-song-vat-tu-sat-bcd-v3';
export const rows=['B','C','D'];
export const rowNumbers=[1,2,3,4,5,6];
export const levels=[1,2,3,4,5];
export const layout=Object.freeze({halfWidth:11.10,halfDepth:12.40,gate:11.93,front:6.23,rear:-8.30,aisle:3.32});
export const bays=rows.flatMap((row,i)=>rowNumbers.map(number=>({
 id:row+number,row,number,x:(i-1)*6.65,z:4.55-2.18*(number-1),face:row==='D'?-1:1,turn:0
})));
export const misc=[1,2,3].map((n,i)=>({id:'TL'+n,bay:'TL'+n,display:'Tùm lum '+n,row:'TL',number:n,tier:null,x:(i-1)*6.65,z:-10.44,face:-1,y:.19,misc:true}));
export const storage={id:'KHO',bay:'KHO',display:'Kho',row:'KHO',tier:null,x:-6.65,z:9.26,face:1,y:.19,misc:true};
export const office={width:4.53,depth:4.704,door:1.16*1.12,scaleX:1.5,scaleZ:1.12};
export const facePoint=(b,d=.94)=>[b.x+b.face*d,b.z];
// From the center entry, stock traffic uses the two lanes beside C.
export function accessPath(b){
 if(b.id===storage.id)return [[0,b.z],[b.x+office.width/2+.18,b.z]];
 const lane=b.x<0?-layout.aisle:layout.aisle;
 if(b.misc)return [[0,layout.front],[lane,layout.front],[lane,layout.rear],[b.x,layout.rear],[b.x,b.z+1.30]];
 return [[0,layout.front],[lane,layout.front],[lane,b.z],facePoint(b)];
}
function accessCost(b){
 let px=0,pz=layout.gate,cost=0;
 for(const [x,z] of accessPath(b)){cost+=Math.abs(x-px)+Math.abs(z-pz);px=x;pz=z;}
 return cost;
}
export const bins=[...bays.flatMap(bay=>levels.map(tier=>({...bay,bay:bay.id,id:bay.id+'-'+tier,tier,y:.18+.63*(tier-1)}))),...misc,storage];
const byID=new Map(bins.map(b=>[b.id,b]));
export const rackOf=id=>byID.get(id);
export const locationLabel=id=>rackOf(id)?.display??id;
export const total=items=>items.reduce((a,b)=>a+b.qty,0);
export const positive=(s)=>s.items.filter(i=>i.qty>0);
export const forBin=(s,b)=>positive(s).filter(i=>i.bin===b);
export function bayInventory(s,bay){
 const ids=rackOf(bay)?.misc?[bay]:levels.map(t=>bay+'-'+t).filter(id=>rackOf(id));
 return ids.map(id=>({id,items:forBin(s,id).map(({code,size,material})=>({code,size,material}))}));
}
export const fold=v=>String(v??'').normalize('NFD').replace(/\p{Diacritic}/gu,'').replaceAll('đ','d').replaceAll('Đ','D').toLowerCase().trim();
const norm=v=>String(v??'').normalize('NFC').trim().replace(/\s+/gu,' ');
export const itemKey=i=>JSON.stringify([norm(i.code).toUpperCase(),fold(norm(i.size)).replace(/[×x]/g,'x').replace(/\s/g,''),fold(norm(i.material))]);
export const exact=(a,b)=>itemKey(a)===itemKey(b);
// Initial quantities of legacy demo lot IDs, used only to subtract their unspent units.
const legacyOpening=[12,32,20,16,22,18,25,11,14,9,40,15];
export function dropLegacySample(s){
 const seedLots=s.items.filter(i=>typeof i?.id==='string'&&i.id.startsWith('seed-'));
 if(!seedLots.length)return s.mode==='live'?s:{...s,mode:'live'};
 const ids=new Set(s.items.map(i=>i.id)),journal=s.journal;
 const remove=new Set(),rewrite=new Map(),retained=new Map();
 const balanceError=()=>{throw Error('Không tách được mẫu khỏi bản lưu cũ. Bản lưu vẫn nguyên vẹn.');};
 for(const lot of seedLots){
  const m=/^seed-(0|[1-9]\d*)$/.exec(lot.id),opening=m&&legacyOpening[Number(m[1])];
  if(!opening||!rackOf(lot.bin)||!Number.isSafeInteger(lot.qty)||lot.qty<0)balanceError();
  let received=0,issued=0,touched=false;
  for(const j of journal){
   if(!Array.isArray(j?.lines)||!['in','out'].includes(j.kind))balanceError();
   for(const l of j.lines){
    const applies=j.kind==='in'?l.bin===lot.bin&&exact(l,lot):l.id===lot.id;
    if(!applies)continue;
    if(!Number.isSafeInteger(l.qty)||l.qty<1||l.bin!==lot.bin||!exact(l,lot))balanceError();
    if(j.kind==='in')received+=l.qty;
    else {issued+=l.qty;touched=true;}
   }
  }
  if(!Number.isSafeInteger(received)||!Number.isSafeInteger(issued)||opening+received-issued!==lot.qty)balanceError();
  const qty=lot.qty-Math.max(0,opening-issued);
  if(qty<0)balanceError();
  if(!qty&&!touched){remove.add(lot.id);continue;}
  let suffix=Number(m[1])+1,id='item-0'+suffix;
  while(ids.has(id)){suffix+=legacyOpening.length;id='item-0'+suffix;}
  ids.add(id);rewrite.set(lot.id,id);retained.set(lot.id,{...lot,id,qty});
 }
 return {...s,mode:'live',items:s.items.filter(i=>!remove.has(i.id)).map(i=>retained.get(i.id)||i),
  journal:rewrite.size?journal.map(j=>j.kind==='out'?{...j,lines:j.lines.map(l=>rewrite.has(l.id)?{...l,id:rewrite.get(l.id)}:l)}:j):journal};
}
export function normalize(i){
 const code=norm(i.code).toUpperCase(),size=norm(i.size),material=norm(i.material);
 if(!code||!size||!material||code.length>32||size.length>70||material.length>48)throw Error('Nhập đủ Mã, Kích thước và Vật liệu (không vượt độ dài cho phép).');
 return {code,size,material};
}
function checkQty(q){if(!Number.isSafeInteger(q)||q<1||q>999999)throw Error('Số lượng phải là số nguyên từ 1 đến 999.999.');}
export function variants(s){
 const v=new Map();for(const i of positive(s)){const k=itemKey(i);if(!v.has(k))v.set(k,{code:i.code,size:i.size,material:i.material,qty:0});v.get(k).qty+=i.qty}
 return [...v.values()].sort((a,b)=>a.code.localeCompare(b.code)||a.size.localeCompare(b.size,'vi',{numeric:true})||a.material.localeCompare(b.material));
}
export function sizeSearch(v){
 return fold(v).replace(/\s*[×x*]\s*/gu,'x').replace(/\s+/gu,'');
}
function searchTerms(f){return {code:fold(f.code),size:sizeSearch(f.size),material:fold(f.material)};}
function matches(i,q){return fold(i.code).includes(q.code)&&sizeSearch(i.size).includes(q.size)&&fold(i.material).includes(q.material);}
const locationOrder=new Map(bins.map((b,i)=>[b.id,i]));
export function filterBins(s,f){
 const q=searchTerms(f);
 return !Object.values(q).some(Boolean)?null:[...new Set(positive(s).filter(i=>matches(i,q)).map(i=>i.bin))].sort((a,b)=>locationOrder.get(a)-locationOrder.get(b));
}
export function searchStock(s,f){
 const q=searchTerms(f),out=new Map();
 for(const i of positive(s)){
  if(!matches(i,q))continue;
  const k=itemKey(i);
  if(!out.has(k))out.set(k,{code:i.code,size:i.size,material:i.material,locations:[]});
  const row=out.get(k);if(!row.locations.includes(i.bin))row.locations.push(i.bin);
 }
 for(const r of out.values())r.locations.sort((a,b)=>locationOrder.get(a)-locationOrder.get(b));
 return [...out.values()].sort((a,b)=>a.code.localeCompare(b.code,'vi',{numeric:true})||a.size.localeCompare(b.size,'vi',{numeric:true})||a.material.localeCompare(b.material,'vi'));
}
export const samePlan=(a,b)=>a.map(l=>l.id+':'+l.qty).join('|')===b.map(l=>l.id+':'+l.qty).join('|');
export function pick(s,item,qty,bin=null){
 checkQty(qty);const key=itemKey(normalize(item));
 if(bin&&!rackOf(bin))throw Error('Kệ không hợp lệ.');
 const eligible=positive(s).filter(i=>itemKey(i)===key&&(!bin||i.bin===bin))
 .sort((a,b)=>accessCost(rackOf(a.bin))-accessCost(rackOf(b.bin))||a.bin.localeCompare(b.bin));
 const available=total(eligible);if(available<qty)throw Error('Chỉ còn '+available+' đơn vị đúng mã, kích thước và vật liệu'+(bin?' ở '+locationLabel(bin):'')+'.');
 let left=qty;const lines=[];
 for(const i of eligible){const count=Math.min(i.qty,left);lines.push({...i,qty:count});left-=count;if(!left)break}
 return lines;
}
export function transact(s,a,stamp=new Date().toISOString()){
 const item=normalize(a),qty=a.qty;checkQty(qty);
 const next=structuredClone(s);
 let lines;
 if(a.kind==='in'){
  if(!rackOf(a.bin))throw Error('Chọn kệ nhập.');
  const v=next.items.find(x=>x.bin===a.bin&&exact(x,item));
  if(v){if(!Number.isSafeInteger(v.qty+qty))throw Error('Vượt giới hạn lưu số lượng.');v.qty+=qty;}
  else next.items.push({id:'item-'+(next.rev+1),bin:a.bin,...item,qty});
  lines=[{bin:a.bin,...item,qty}];
 }else if(a.kind==='out'){
  lines=pick(next,item,qty,a.bin||null);
  if(a.expected&&!samePlan(a.expected,lines))throw Error('Tồn đã đổi. Xem lại lối lấy hàng trước khi xuất.');
  for(const l of lines)next.items.find(i=>i.id===l.id).qty-=l.qty;
 }else throw Error('Phiếu không hợp lệ.');
 next.rev++;next.journal.unshift({id:'P'+String(next.rev).padStart(4,'0'),kind:a.kind,qty,at:stamp,...item,lines});
 return next;
}
export function csv(s){
 const cols=['Phiếu','Thời điểm ISO','Loại','Mã','Kích thước','Vật liệu','Vị trí','Số lượng'];
 const rows=s.journal.slice().reverse().flatMap(j=>j.lines.map(i=>[j.id,j.at,j.kind==='in'?'Nhập':'Xuất',i.code,i.size,i.material,locationLabel(i.bin),i.qty]));
 const cell=v=>{let t=String(v??'');if(/^[=+\-@\t\r\n]|^\s+[=+\-@]/u.test(t))t="'"+t;return '"'+t.replaceAll('"','""')+'"'};
 return '\ufeff'+[cols,...rows].map(r=>r.map(cell).join(',')).join('\r\n')+'\r\n';
}
