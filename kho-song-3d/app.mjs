import {KEY,rows,rowNumbers,bins,misc,storage,rackOf,locationLabel,total,positive,forBin,variants,filterBins,searchStock,bayInventory,itemKey,exact,dropLegacySample,pick,transact,csv} from './data.mjs?v=17';
import {warehouse} from './scene.mjs';
import {MAX_BACKUP,stockMode,emptyStock,stockSummary,makeBackup,parseBackup} from './backup.mjs';
const $=id=>document.getElementById(id),detail=$('detail'),modal=$('modal'),body=$('dialog-body');
const esc=v=>String(v??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
const n=x=>new Intl.NumberFormat('vi-VN').format(x);
const fields=[['code','Mã'],['size','Kích thước'],['material','Vật liệu']];
const itemText=i=>[i.code,i.size,i.material].join(' · ');
let selected='D1-1',route=[],plan=null,drawerTimer,scene,state,blocked='',working=false;
function read(){
 const raw=localStorage.getItem(KEY);if(!raw)return null;
 const s=JSON.parse(raw);
 if(!s||s.version!==3||!Number.isSafeInteger(s.rev)||!Array.isArray(s.items)||!Array.isArray(s.journal))throw Error('Không đọc được dữ liệu kho sắt đã lưu. Bản lưu chưa bị ghi đè.');
 const clean=dropLegacySample(s);
 if(clean!==s)localStorage.setItem(KEY,JSON.stringify(clean));
 return clean;
}
try{state=read()||emptyStock();if(!localStorage.getItem(KEY))localStorage.setItem(KEY,JSON.stringify(state));}
catch(e){state=emptyStock();blocked=e.message;}
try{scene=warehouse(select)}catch(e){$('load-label').textContent='Chưa hiển thị được 3D trên máy này. Vẫn dùng được danh sách kệ.';console.warn(e)}
function inform(text){clearTimeout(drawerTimer);$('toast').textContent=text;drawerTimer=setTimeout(()=>$('toast').textContent='',4600);}
function currentSearch(){return Object.fromEntries(fields.map(([k])=>[k,$('f-'+k).value]));}
const appScreen=matchMedia('(max-width:730px), (pointer:coarse) and (max-height:590px) and (max-width:1100px)');
let pane='map',searchLimit=24;
function showPane(next){
 pane=next;document.body.dataset.pane=next;
 $('sheet-title').textContent=next==='search'?'Tra cứu vật tư':next==='actions'?'Nhập và xuất kho':'Vật tư tại '+locationLabel(rackOf(selected).bay);
 $('nav-map').toggleAttribute('data-active',next==='map'||next==='location');
 $('nav-search').setAttribute('aria-expanded',String(next==='search'));
 if(next==='search')drawSearch();
 $('nav-actions').setAttribute('aria-expanded',String(next==='actions'));
 $('nav-map').setAttribute('aria-current',next==='map'||next==='location'?'page':'false');
 if(next==='location'||next==='search'||next==='actions')$('work-panel').scrollTop=0;
}
$('nav-map').onclick=()=>showPane('map');
$('nav-search').onclick=()=>showPane(pane==='search'?'map':'search');
$('nav-actions').onclick=()=>showPane(pane==='actions'?'map':'actions');
$('sheet-close').onclick=()=>{$('nav-map').focus();showPane('map');};
$('nav-history').onclick=()=>{showPane('map');$('history').click();};
document.addEventListener('keydown',e=>{if(appScreen.matches&&e.key==='Escape'&&!modal.open&&pane!=='map')showPane('map');});
appScreen.addEventListener('change',()=>showPane('map'));
function select(id,scroll=false){
 if(!rackOf(id))return;selected=id;draw();
 if(scroll){
  if(appScreen.matches)showPane('location');
  else {const h=$('shelf-h');if(h.getBoundingClientRect().bottom>innerHeight-24)h.scrollIntoView({block:'start'});}
 }
}
function drawSearch(){
 const query=currentSearch(),hits=searchStock(state,query),found=filterBins(state,query),f=$('match'),isSearch=appScreen.matches&&pane==='search';
 f.hidden=!isSearch&&found===null;$('clear-filters').hidden=found===null;
 if(f.hidden)return;
 const binsN=new Set(hits.flatMap(r=>r.locations)).size;
 f.innerHTML='<p class="search-count">'+(found===null?'Vật tư trong kho':'Kết quả')+' · '+n(hits.length)+' quy cách · '+n(binsN)+' vị trí</p>'+
 (hits.length?'<div class="search-list">'+hits.slice(0,searchLimit).map(r=>'<article class="search-card"><div class="search-spec"><strong>'+esc(r.code)+'</strong><p>'+esc(r.size)+'</p><span>'+esc(r.material)+'</span></div><div class="search-locations" aria-label="Vị trí">'+
 r.locations.map(id=>'<button type="button" data-found="'+esc(id)+'">'+esc(locationLabel(id))+'</button>').join('')+'</div></article>').join('')+'</div>':'<p class="search-empty">'+(found===null?'Kho chưa có vật tư.':'Không có quy cách nào khớp bộ lọc.')+'</p>')+
 (hits.length>searchLimit?'<button id="more-stock" type="button">Xem thêm ('+n(hits.length-searchLimit)+')</button>':'');
 f.querySelectorAll('[data-found]').forEach(btn=>btn.onclick=()=>select(btn.dataset.found,true));
 $('more-stock')?.addEventListener('click',()=>{searchLimit+=24;drawSearch();});
}
function draw(){
 const items=positive(state),found=filterBins(state,currentSearch());
 const mode=stockMode(state);$('stock-mode').dataset.mode=mode;$('stock-mode-label').textContent=blocked?'Lỗi bản lưu':mode==='live'?'Kho làm việc':'Dữ liệu mẫu';$('search-mode').textContent=$('stock-mode-label').textContent;$('search-mode').dataset.mode=mode;
 $('n-units').textContent=n(total(items));$('n-bins').textContent=new Set(items.map(x=>x.bin)).size;$('n-alerts').textContent=variants(state).length;
 $('n-cap').textContent=bins.length;drawSearch();
 const slot=rackOf(selected);
 const label=locationLabel(selected);$('map-selection').textContent=label;$('operation-location').textContent=label;
 const tabs='<div class="code-tabs" aria-label="Mã kệ">'+[...rows,storage.id].map(code=>'<button type="button" data-code="'+code+'" aria-pressed="'+(slot.row===code)+'">'+locationLabel(code)+'</button>').join('')+'</div>';
 const bayTabs=slot.misc?'':'<div class="bay-tabs" aria-label="Chọn hàng">'+rowNumbers.map(h=>{
  const bay=slot.row+h;
  return '<button type="button" data-bay="'+bay+'" aria-pressed="'+(slot.bay===bay)+'">'+bay+'</button>';
 }).join('')+'</div>';
 const zoneTabs='<div class="zone-tabs" aria-label="Khu Tùm lum">'+misc.map(z=>'<button type="button" data-zone="'+z.id+'" aria-pressed="'+(slot.id===z.id)+'">'+esc(z.display)+'</button>').join('')+'</div>';
 const note=slot.id===storage.id?'<p class="storage-note">Văn phòng làm việc · Có bàn riêng để đồ chờ xử lý.</p>':'';
 const tiers=slot.misc?'':'<div class="quick-tiers" aria-label="Chọn tầng">'+[1,2,3,4,5].map(t=>'<button type="button" data-quick-tier="'+t+'" aria-pressed="'+(t===slot.tier)+'">Tầng '+t+'</button>').join('')+'</div>';
 const list=bayInventory(state,slot.bay).map(({id,items})=>{
  const detail=items.length?items.map(i=>'<div class="bay-item"><strong>'+esc(i.code)+'</strong><span>'+esc(i.size)+'</span><span>'+esc(i.material)+'</span></div>').join(''):'<span class="bay-empty">Trống</span>';
  return '<section class="bay-row'+(id===selected?' is-current':'')+'" data-row="'+id+'"><button type="button" data-bin="'+id+'" aria-pressed="'+(id===selected)+'">'+esc(locationLabel(id))+'</button><div class="bay-items">'+detail+'</div></section>';
 }).join('');
 detail.innerHTML='<div class="detail-title"><div><p class="micro">KỆ VÀ VẬT TƯ</p><h3 id="shelf-h">'+esc(slot.id===storage.id?'Kho · Văn phòng':locationLabel(slot.bay))+'</h3></div><span class="tier-count">'+(slot.misc?'1 vị trí':'5 tầng')+'</span></div>' +tabs+bayTabs+zoneTabs+note+tiers+'<div class="bay-legend'+(slot.misc?' flat':'')+'"><span>Vị trí</span><span>Mã · Kích thước · Vật liệu</span></div><div id="bay-stock" class="'+(slot.misc?'zone-stock':'')+'" aria-label="Vật tư tại '+esc(locationLabel(slot.bay))+'">'+list+'</div>';
 detail.querySelectorAll('[data-code]').forEach(btn=>btn.onclick=()=>{select(btn.dataset.code===storage.id?storage.id:btn.dataset.code+(slot.misc?1:slot.number)+'-'+(slot.tier??1));detail.querySelector('.code-tabs [aria-pressed=true]').focus()});
 detail.querySelectorAll('[data-bay]').forEach(btn=>btn.onclick=()=>{select(btn.dataset.bay+'-'+slot.tier);detail.querySelector('.bay-tabs [aria-pressed=true]').focus()});
 detail.querySelectorAll('[data-zone]').forEach(btn=>btn.onclick=()=>{select(btn.dataset.zone);detail.querySelector('.zone-tabs [aria-pressed=true]').focus()});
 detail.querySelectorAll('[data-quick-tier]').forEach(btn=>btn.onclick=()=>{
  const id=slot.bay+'-'+btn.dataset.quickTier;select(id);
  detail.querySelector('.quick-tiers [aria-pressed=true]').focus({preventScroll:true});
  detail.querySelector('[data-row="'+id+'"]').scrollIntoView({block:'nearest'});
 });
 detail.querySelectorAll('[data-bin]').forEach(btn=>btn.onclick=()=>{select(btn.dataset.bin);detail.querySelector('#bay-stock [aria-pressed=true]').focus()});
 $('receive').disabled=$('pick').disabled=Boolean(blocked);document.body.dataset.rev=state.rev;
 scene?.repaint(state,selected,found,route);drawRoute();
}
$('clear-filters').onclick=()=>{for(const [k] of fields)$('f-'+k).value='';searchLimit=24;draw();$('f-code').focus();};
for(const [k] of fields){
 const input=$('f-'+k);input.addEventListener('input',()=>{searchLimit=24;draw();});
 input.addEventListener('keydown',e=>{if(e.key==='Enter'){const found=filterBins(state,currentSearch());if(found?.length){input.blur();select(found[0],true);}}});
}
function open(title,kicker,html){$('dialog-title').textContent=title;$('dialog-kicker').textContent=kicker;body.innerHTML=html;if(!modal.open)modal.showModal();}
$('close').onclick=()=>modal.close();
function clearPlan(){plan=null;route=[];draw()}
function options(id,all=false){
 const opt=b=>'<option value="'+b.id+'" '+(b.id===id?'selected':'')+'>'+esc(b.misc?b.display:b.id+' · Hàng '+b.number+' · Tầng '+b.tier)+'</option>';
 return (all?'<option value="">Cả kho</option>':'')+rows.map(code=>'<optgroup label="Mã '+code+'">'+bins.filter(b=>b.row===code).map(opt).join('')+'</optgroup>').join('')+'<optgroup label="Khu Tùm lum">'+misc.map(opt).join('')+'</optgroup>'+opt(storage);
}

function err(el,msg){const e=el.querySelector('.error');e.textContent=msg;e.hidden=false;}
function sync(){
 if(blocked)throw Error(blocked);const latest=read();
 if(latest&&JSON.stringify(latest)!==JSON.stringify(state)){state=latest;draw();}
}
function commit(a){
 if(working)return null;
 working=true;
 try{sync();const next=transact(state,a);localStorage.setItem(KEY,JSON.stringify(next));state=next;return next.journal[0];}
 finally{working=false;}
}
const qtyInput=(d=1)=>'<label class="field">Số lượng<input name="qty" type="number" step="1" min="1" max="999999" required value="'+d+'" inputmode="numeric"></label>';
$('receive').onclick=()=>{
 clearPlan();
 const known=variants(state);
 const preset=forBin(state,selected).length===1?forBin(state,selected)[0]:null;
 const fillFields=fields.map(([k,label],i)=>'<label class="field">'+label+'<input name="'+k+'" maxlength="'+[32,70,48][i]+'" value="'+esc(preset?.[k]??'')+'" placeholder="'+['VD: HOP-01','VD: 40 × 40 × 1.8 mm · dài 2 m','VD: Thép mạ kẽm'][i]+'" required autocomplete="off"></label>').join('');
 open('Nhập vật tư','PHIẾU NHẬP',
 '<form id="receive-form"><label class="field">Điền nhanh quy cách đã có<select id="preset"><option value="">Nhập quy cách mới hoặc chọn mẫu</option>'+known.map((i,k)=>'<option value="'+k+'">'+esc(itemText(i))+'</option>').join('')+'</select></label>'+fillFields+'<div class="pair">'+qtyInput()+'<label class="field">Vị trí nhận<select name="bin">'+options(selected)+'</select></label></div><p class="error" hidden></p><button type="submit" class="primary">Xác nhận nhập</button></form>');
 const f=$('receive-form');$('preset').onchange=e=>{const i=e.target.value===''?null:known[Number(e.target.value)];if(i)for(const [k] of fields)f.elements[k].value=i[k]};
 f.onsubmit=e=>{e.preventDefault();
  const a={...Object.fromEntries(new FormData(f)),kind:'in'};a.qty=Number(a.qty);
  try{const j=commit(a);if(!j)return;select(a.bin,appScreen.matches);modal.close();inform('Đã nhập '+n(a.qty)+' đơn vị vào '+locationLabel(a.bin)+' · '+j.id);}
  catch(e){err(f,e.message)}
 };
};
$('pick').onclick=()=>{
 clearPlan();
 const where=selected,v=variants(state),stock=forBin(state,where),def=v.findIndex(i=>stock.some(s=>exact(s,i)));
 if(!v.length){open('Soạn vật tư','PHIẾU XUẤT','<p class="message">Kho đang trống. Hãy nhập vật tư trước.</p>');return}
 open('Soạn vật tư','PHIẾU XUẤT',
 '<form id="pick-form"><label class="field">Mã · Kích thước · Vật liệu<select name="variant" required><option value="" '+(def<0?'selected':'')+'>Chọn đúng quy cách</option>'+v.map((i,k)=>'<option value="'+k+'" '+(k===def?'selected':'')+'>'+esc(itemText(i))+'</option>').join('')+'</select></label>'+
 '<div class="pair">'+qtyInput(1)+'<label class="field">Vị trí xuất<select name="bin">'+options(where,true)+'</select></label></div>'+
 '<p class="message" id="available"></p><p class="error" hidden></p><button type="submit" class="primary">Xem lối lấy hàng</button></form>');
 const f=$('pick-form');
 function available(){const b=f.elements.bin.value,val=f.elements.variant.value,i=val===''?null:v[Number(val)],onHand=i?total(positive(state).filter(x=>exact(i,x)&&(!b||b===x.bin))):0;
  $('available').textContent=(b?'Xuất tại '+locationLabel(b)+'. ':'Soạn từ cả kho. ')+(i?'Còn '+n(onHand)+' đơn vị đúng quy cách.':'Chọn vật tư để xem tồn tại vị trí này.');}

 f.onchange=available;available();
 f.onsubmit=e=>{e.preventDefault();
  if(!f.elements.variant.value){err(f,'Chọn mã, kích thước và vật liệu trước.');return;}
  const a={...v[Number(f.elements.variant.value)],kind:'out',qty:Number(f.elements.qty.value),bin:f.elements.bin.value};
  try{sync();const lines=pick(state,a,a.qty,a.bin||null);plan={a,lines};route=[...new Set(lines.map(l=>l.bin))];select(route[0]);if(appScreen.matches)showPane('map');scene?.setView(true);modal.close();if(!appScreen.matches)$('routebar').scrollIntoView({block:'nearest'});}
  catch(e){err(f,e.message)}
 };
};
function drawRoute(){
 const bar=$('routebar');bar.hidden=!plan;if(!plan){bar.textContent='';return}
 bar.innerHTML='<div class="r-heading">Lối lấy hàng: Cửa kho → '+route.map(id=>esc(locationLabel(id))).join(' → ')+'</div><div class="linebox">'+plan.lines.map(i=>'<div class="record"><b>'+esc(locationLabel(i.bin))+' · '+n(i.qty)+' đơn vị</b><small>'+esc(itemText(i))+'</small></div>').join('')+'</div>'+
 '<div class="controls"><button type="button" class="primary" id="confirm-pick">Xác nhận xuất '+n(plan.a.qty)+'</button><button type="button" class="quiet" id="cancel-pick">Hủy lượt soạn</button></div><p class="error" hidden></p>';
 $('cancel-pick').onclick=()=>{clearPlan();inform('Đã hủy. Tồn không đổi.');};
 $('confirm-pick').onclick=()=>{try{const j=commit({...plan.a,expected:plan.lines});if(j){clearPlan();inform('Đã xuất '+n(j.qty)+' đơn vị · '+j.id);}}
 catch(e){err(bar,e.message);}};
}
$('history').onclick=()=>{
 try{sync()}catch(e){inform(e.message)}
 open('Nhật ký nhập xuất','PHIẾU ĐÃ XÁC NHẬN','<p class="message">Lưu trên trình duyệt này. CSV dùng để đối chiếu, không dùng để khôi phục.</p><div class="controls"><button class="base" type="button" id="csv" '+(state.journal.length?'':'disabled')+'>Tải nhật ký CSV</button><button class="primary" type="button" id="data-tools">Sao lưu &amp; khôi phục</button></div><div class="linebox">'+
 (state.journal.length?state.journal.slice(0,35).map(j=>'<div class="record"><b>'+j.id+' · '+(j.kind==='in'?'Nhập ':'Xuất ')+n(j.qty)+'</b><small>'+esc(itemText(j))+'</small><small>'+esc(new Date(j.at).toLocaleString('vi-VN'))+' · '+j.lines.map(l=>esc(locationLabel(l.bin))+' ('+n(l.qty)+')').join(', ')+'</small></div>').join(''):'<p class="none">Chưa có phiếu nhập xuất.</p>')+'</div>');
 $('data-tools').onclick=dataTools;
 $('csv').onclick=()=>{const a=document.createElement('a'),url=URL.createObjectURL(new Blob([csv(state)],{type:'text/csv;charset=utf-8'}));a.href=url;a.download='nhat-ky-kho-sat.csv';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);};
};
const PREVIOUS=KEY+'-before-replace';
function downloadBackup(data,name){
 const a=document.createElement('a'),url=URL.createObjectURL(new Blob([data],{type:'application/json;charset=utf-8'}));
 a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
function summary(s){
 const d=stockSummary(s);
 return (d.mode==='live'?'Kho làm việc':'Dữ liệu mẫu')+' · '+n(d.units)+' đơn vị · '+n(d.positions)+' vị trí có hàng · '+n(d.journals)+' phiếu';
}
function dataTools(){
 if(!blocked)try{sync();}catch(e){inform(e.message);}
 let previous=false;try{previous=Boolean(localStorage.getItem(PREVIOUS));}catch{}
 open('Sao lưu & khôi phục','DỮ LIỆU KHO',
  '<p class="message">Dữ liệu ở trình duyệt này, chưa đồng bộ. Tải tệp JSON và giữ một bản ngoài thiết bị.</p>'+
  '<div class="record"><b>Bản đang dùng</b><small>'+esc(blocked?'Bản lưu có lỗi. Vẫn có thể chọn bản sao hợp lệ để khôi phục.':summary(state))+'</small></div>'+
  '<div class="backup-tools"><button class="base" id="backup-download" type="button" '+(blocked?'disabled':'')+'>Tải bản sao JSON</button><button class="base" id="backup-choose" type="button">Chọn tệp khôi phục</button>'+
  (previous?'<button class="base" type="button" id="backup-previous">Tải bản trước thay đổi</button><button class="base" type="button" id="backup-undo">Mở lại bản trước</button>':'')+
  (!blocked&&stockMode(state)==='demo'?'<button class="base" id="backup-empty" type="button">Bắt đầu kho trống</button>':'')+'</div>'+
  '<input class="visually-hidden" id="backup-file" type="file" accept=".json,application/json"><div id="backup-preview"></div><p id="backup-status" class="error" role="status" hidden></p>');
 const status=$('backup-status'),file=$('backup-file'),preview=$('backup-preview');
 const error=e=>{status.hidden=false;status.textContent=e.message;};
 $('backup-download').onclick=()=>{try{sync();downloadBackup(makeBackup(state),'kho-song-'+new Date().toISOString().slice(0,10)+'.json');}catch(e){error(e);}};
 $('backup-choose').onclick=()=>file.click();
 $('backup-previous')?.addEventListener('click',()=>{try{const old=localStorage.getItem(PREVIOUS);if(!old)throw Error('Không còn bản trước thay đổi.');downloadBackup(old,'kho-song-truoc-thay-doi.json');}catch(e){error(e);}});
 function review(next,kind,date){
  next=dropLegacySample(next);
  status.hidden=true;
  const check=localStorage.getItem(KEY);
  preview.innerHTML='<section class="backup-review"><b>'+(kind==='empty'?'Bắt đầu một kho trống?':'Thay dữ liệu bằng bản sao này?')+'</b><p>'+esc(summary(next))+(date?' · '+esc(new Date(date).toLocaleString('vi-VN')):'')+'</p><p>Bản đang dùng được giữ lại trên trình duyệt trước khi thay. Nên tải bản sao về máy trước.</p><div class="controls"><button class="base" id="backup-cancel" type="button">Hủy</button><button class="primary" id="backup-confirm" type="button">'+(kind==='empty'?'Xác nhận kho trống':'Xác nhận khôi phục')+'</button></div></section>';
  $('backup-cancel').onclick=()=>{preview.textContent='';file.value='';};
  $('backup-confirm').onclick=()=>{
   try{
    if(localStorage.getItem(KEY)!==check)throw Error('Kho vừa thay đổi ở tab khác. Mở lại Bản sao và thử lại.');
    if(check!==null){
     const old=blocked?check:makeBackup(JSON.parse(check));
     localStorage.setItem(PREVIOUS,old);
    }
    localStorage.setItem(KEY,JSON.stringify(next));
    state=next;blocked='';clearPlan();dataTools();inform(kind==='empty'?'Đã mở kho trống. Bản cũ vẫn được giữ.':'Đã khôi phục từ bản sao.');
   }catch(e){error(e);}
  };
 }
 $('backup-undo')?.addEventListener('click',()=>{try{
  const old=parseBackup(localStorage.getItem(PREVIOUS));review(old.stock,'restore',old.createdAt);
 }catch(e){error(e);}});
 $('backup-empty')?.addEventListener('click',()=>{try{review(emptyStock(),'empty');}catch(e){error(e);}});
 file.onchange=async()=>{const chosen=file.files?.[0];if(!chosen)return;preview.textContent='';status.hidden=true;
  try{
   if(chosen.size>MAX_BACKUP)throw Error('Tệp vượt quá 8 MB. Chưa thay đổi dữ liệu kho.');
   const parsed=parseBackup(await chosen.text());
   if($('backup-file')!==file)return;
   review(parsed.stock,'restore',parsed.createdAt);
  }catch(e){if($('backup-file')===file)error(e);}finally{file.value='';}
 };
}
window.addEventListener('storage',e=>{if(e.key===KEY)try{sync()}catch(ex){inform(ex.message)}});
if(blocked)inform(blocked);
draw();showPane(appScreen.matches?'search':'map');
