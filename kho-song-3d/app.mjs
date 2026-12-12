import {KEY,rows,rowNumbers,bins,misc,storage,rackOf,locationLabel,total,positive,forBin,variants,filterBins,searchStock,bayInventory,itemKey,exact,dropLegacySample,pick,transact,csv} from './data.mjs?v=17';
import {warehouse} from './scene.mjs?v=29';
import {MAX_BACKUP,stockMode,emptyStock,stockSummary,makeBackup,parseBackup} from './backup.mjs';
const $=id=>document.getElementById(id),detail=$('detail'),modal=$('modal'),body=$('dialog-body');
const bayWindow=$('bay-window'),bayBody=$('bay-window-body'),mapFace=$('map-face'),viewer=document.querySelector('.viewer');
const esc=v=>String(v??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
const n=x=>new Intl.NumberFormat('vi-VN').format(x);
const fields=[['code','Mã'],['size','Kích thước'],['material','Vật liệu']];
const itemText=i=>[i.code,i.size,i.material].join(' · ');
let selected='D1-1',selectedSpec=null,route=[],plan=null,drawerTimer,scene,state,blocked='',working=false;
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
let pane='map',searchLimit=24,quickSpec=null,quickBin=null,rackInspect=null;
function placeTitle(id){
 const p=rackOf(id);return p.misc?locationLabel(id):p.bay+' · Tầng '+p.tier;
}
function updateSheetTitle(){
 $('sheet-title').textContent=pane==='search'?'Vật tư':placeTitle(selected);
}
function showPane(next){
 pane=next;document.body.dataset.pane=next;
 $('location-ops').hidden=!(appScreen.matches&&next==='location');
 $('choose-location').hidden=next!=='location';
 updateSheetTitle();
 $('nav-map').toggleAttribute('data-active',next==='map'||next==='location');
 $('nav-search').setAttribute('aria-expanded',String(next==='search'));
 if(next==='search'||appScreen.matches)drawSearch();
 $('nav-map').setAttribute('aria-current',next==='map'||next==='location'?'page':'false');
 if(next==='location'||next==='search')$('work-panel').scrollTop=0;
}
$('nav-map').onclick=()=>showPane('map');
$('nav-search').onclick=()=>showPane(pane==='search'?'map':'search');
$('sheet-close').onclick=()=>{$('nav-map').focus();showPane('map');};
$('nav-history').onclick=()=>{showPane('map');$('history').click();};
document.addEventListener('keydown',e=>{
 if(e.key!=='Escape'||modal.open)return;
 if(appScreen.matches&&pane!=='map')showPane('map');
 else if(!bayWindow.hidden)closeBayWindow(true);
});
function setBayWindow(on){
 bayWindow.hidden=!on;mapFace.inert=on;viewer.toggleAttribute('data-list-open',on);
}
function openBayWindow(focus=false){
 setBayWindow(true);bayBody.scrollTop=0;
 if(focus)$('bay-window-title').focus({preventScroll:true});
}
function closeBayWindow(focus=false){
 setBayWindow(false);
 if(focus){if(rackInspect){rackInspect=null;quickSpec=null;quickBin=null;draw();}$('top').focus({preventScroll:true});}
}
function scrollDesktopTier(id){
 const row=[...bayBody.querySelectorAll('[data-row]')].find(x=>x.dataset.row===id);
 if(row)bayBody.scrollTop+=row.getBoundingClientRect().top-bayBody.getBoundingClientRect().top-45;
}
$('bay-window-close').onclick=()=>closeBayWindow(true);
appScreen.addEventListener('change',()=>{rackInspect=null;closeBayWindow();draw();showPane(appScreen.matches?'search':'map');});
function select(id,scroll=false,spec=null){
 if(!rackOf(id))return;
 selected=id;selectedSpec=spec&&forBin(state,id).some(i=>itemKey(i)===spec)?spec:null;draw();
 if(scroll){
  if(appScreen.matches)showPane('location');
  else openBayWindow(true);
 }
}
function fromRight(id,selector,jump=false){
 select(id);
 if(!appScreen.matches){openBayWindow();if(jump)scrollDesktopTier(id);}
 detail.querySelector(selector)?.focus({preventScroll:true});
}
function drawSearch(){
 const query=currentSearch(),found=filterBins(state,query),f=$('match'),isSearch=appScreen.matches&&pane==='search';
 const picked=!appScreen.matches&&rackInspect?forBin(state,rackInspect.bin).find(i=>itemKey(i)===rackInspect.key):null;
 if(rackInspect&&!picked){rackInspect=null;quickSpec=null;quickBin=null;}
 const hits=picked?[{...picked,locations:[picked.bin]}]:searchStock(state,query);
 const active=Boolean(picked)||found!==null;
 const extra=[query.size,query.material].filter(x=>x.trim()).length;
 $('active-filters').textContent=String(extra);$('active-filters').hidden=!extra;
 f.hidden=appScreen.matches?!isSearch:!active;
 $('work-panel').toggleAttribute('data-search-active',!appScreen.matches&&active);
 $('clear-filters').hidden=!active;$('clear-filters').textContent=picked?'Bỏ chọn':'Xóa lọc';
 if(f.hidden){f.replaceChildren();return;}
 const binsN=new Set(hits.flatMap(r=>r.locations)).size;
 if(!positive(state).length){
  f.innerHTML='<div class="inventory-empty"><svg class="icon" aria-hidden="true"><use href="#ic-box"/></svg><h3>Kho đang trống</h3><p>Bấm Nhập vật tư mới và chọn vị trí đặt hàng.</p></div>';
  return;
 }
 const openHit=hits.find(r=>itemKey(r)===quickSpec);
 if(!openHit){quickSpec=null;quickBin=null;}
 else if(!openHit.locations.includes(quickBin)){quickBin=openHit.locations.length===1?openHit.locations[0]:null;}
 f.innerHTML='<p class="search-count'+(picked?' selected-count':'')+'">'+(picked?'Vật tư đang chọn':(found===null?'Có trong kho':'Kết quả')+' · '+n(hits.length)+' quy cách · '+n(binsN)+' vị trí')+'</p>'+
 (hits.length?'<div class="search-list">'+hits.slice(0,searchLimit).map((r,index)=>{
  const spec=itemKey(r),open=spec===quickSpec,detailId='qa-result-'+index;
  const showKeys=!picked;
  const available=bin=>total(forBin(state,bin).filter(i=>itemKey(i)===spec));
  const keys=r.locations.map(id=>'<button type="button" class="quick-bin" data-found="'+esc(id)+'" data-spec="'+esc(spec)+'" aria-pressed="'+(open&&quickBin===id)+'">'+esc(locationLabel(id))+(open?'<small>'+n(available(id))+'</small>':'')+'</button>').join('');
  return '<article class="search-card'+(open?' is-expanded':'')+(picked?' is-picked':'')+'">'+(picked?'<div class="result-static">':'<button type="button" class="result-toggle" data-item="'+esc(spec)+'" aria-controls="'+detailId+'" aria-expanded="'+open+'">')+
   '<span class="result-name"><strong>'+esc(r.code)+'</strong><span class="result-size">'+esc(r.size)+'</span><span class="result-material">'+esc(r.material)+'</span></span>'+
   (picked?'</div>':'<span class="result-hint">'+(open?'Thu gọn':'Thao tác')+'</span></button>')+
   (showKeys?'<div class="search-locations" aria-label="Vị trí có hàng">'+keys+'</div>':'')+'<div id="'+detailId+'" class="quick-actions"'+(open?'':' hidden')+'>'+
   (open?'<p class="quick-destination">'+(quickBin?(showKeys?'':'<b class="destination-bin">'+esc(locationLabel(quickBin))+'</b>')+'<span class="destination-stock">Còn <strong>'+n(available(quickBin))+'</strong> đơn vị</span>':'<b>Chọn vị trí để thao tác</b>')+'</p>'+
    '<div class="quick-actions-row"><button class="primary" type="button" data-quick-action="in" '+(!quickBin||blocked?'disabled':'')+'>Nhập thêm</button>'+
    '<button class="base" type="button" data-quick-action="out" '+(!quickBin||blocked?'disabled':'')+'>Soạn xuất</button></div>'+
    (!picked&&quickBin?'<button class="quick-view" type="button" id="quick-view-position" aria-label="Xem danh sách tại '+esc(locationLabel(quickBin))+'">Xem danh sách tại kệ</button>':''):'')+
   '</div></article>';
 }).join('')+'</div>':'<div class="inventory-empty"><h3>Không tìm thấy vật tư</h3><p>Kiểm tra lại mã hoặc bớt điều kiện lọc.</p></div>')+
 (hits.length>searchLimit?'<button id="more-stock" type="button">Xem thêm ('+n(hits.length-searchLimit)+')</button>':'');
 const focusResult=(attr,key,bin=null)=>{
  const k=[...f.querySelectorAll('['+attr+']')].find(x=>x.getAttribute(attr)===key&&(!bin||x.dataset.spec===bin));
  k?.focus({preventScroll:true});
 };
 f.querySelectorAll('[data-item]').forEach(btn=>btn.onclick=()=>{
  const key=btn.dataset.item;quickSpec=quickSpec===key?null:key;quickBin=null;drawSearch();focusResult('data-item',key);
 });
 f.querySelectorAll('[data-found]').forEach(btn=>btn.onclick=()=>{
  const {spec,found:id}=btn.dataset;quickSpec=spec;quickBin=id;drawSearch();focusResult('data-found',id,spec);
 });
 f.querySelectorAll('[data-quick-action]').forEach(btn=>btn.onclick=()=>openQuick(btn.dataset.quickAction));
 $('quick-view-position')?.addEventListener('click',()=>select(quickBin,true,quickSpec));
 $('more-stock')?.addEventListener('click',()=>{searchLimit+=24;drawSearch();});
}
function draw(){
 const items=positive(state),found=filterBins(state,currentSearch());
 const mode=stockMode(state);$('stock-mode').dataset.mode=mode;$('stock-mode-label').textContent=blocked?'Lỗi bản lưu':mode==='live'?'Lưu trên máy':'Dữ liệu mẫu';$('search-mode').textContent=$('stock-mode-label').textContent;$('search-mode').dataset.mode=mode;
 $('n-units').textContent=n(total(items));$('n-bins').textContent=new Set(items.map(x=>x.bin)).size;$('n-alerts').textContent=variants(state).length;
 $('n-cap').textContent=bins.length;drawSearch();
 const slot=rackOf(selected);
 $('bay-window-title').textContent=slot.id===storage.id?'Kho · Văn phòng':slot.misc?locationLabel(slot.bay):'Kệ '+slot.bay;
 const label=locationLabel(selected);$('map-selection').textContent=label;updateSheetTitle();
 const tabs='<p class="selector-label">Khu kệ</p><div class="code-tabs" aria-label="Mã kệ">'+[...rows,storage.id].map(code=>'<button type="button" data-code="'+code+'" aria-pressed="'+(slot.row===code)+'">'+locationLabel(code)+'</button>').join('')+'</div>';
 const bayTabs=slot.misc?'':'<p class="selector-label">Hàng</p><div class="bay-tabs" aria-label="Chọn hàng">'+rowNumbers.map(h=>{
  const bay=slot.row+h;
  return '<button type="button" data-bay="'+bay+'" aria-pressed="'+(slot.bay===bay)+'">'+bay+'</button>';
 }).join('')+'</div>';
 const zoneTabs='<p class="selector-label">Khu tạm</p><div class="zone-tabs" aria-label="Khu Tùm lum">'+misc.map(z=>'<button type="button" data-zone="'+z.id+'" aria-pressed="'+(slot.id===z.id)+'">'+esc(z.display)+'</button>').join('')+'</div>';
 const note=slot.id===storage.id?'<p class="storage-note">Văn phòng làm việc · Có bàn riêng để đồ chờ xử lý.</p>':'';
 const tiers=slot.misc?'':'<p class="selector-label">Tầng</p><div class="quick-tiers" aria-label="Chọn tầng">'+[1,2,3,4,5].map(t=>'<button type="button" data-quick-tier="'+t+'" aria-pressed="'+(t===slot.tier)+'">Tầng '+t+'</button>').join('')+'</div>';
 const mobile=appScreen.matches;
 const list=bayInventory(state,slot.bay).map(({id,items})=>{
  const content=items.length?items.map(i=>{
   const spec=itemKey(i),lines='<strong>'+esc(i.code)+'</strong><span>'+esc(i.size)+'</span><span>'+esc(i.material)+'</span>';
   return mobile?'<div class="bay-item">'+lines+'</div>':'<button type="button" class="bay-item rack-item" data-left-spec="'+esc(spec)+'" data-left-bin="'+esc(id)+'" aria-pressed="'+(rackInspect?.key===spec&&rackInspect?.bin===id)+'">'+lines+'</button>';
  }).join(''):'<span class="bay-empty">Trống</span>';
  const location=mobile?'<button type="button" data-bin="'+id+'" aria-pressed="'+(id===selected)+'">'+esc(locationLabel(id))+'</button>':'<strong class="bay-bin-label">'+esc(locationLabel(id))+'</strong>';
  return '<section class="bay-row'+(id===selected?' is-current':'')+'" data-row="'+id+'">'+location+'<div class="bay-items">'+content+'</div></section>';
 }).join('');
 const stockList=note+'<div class="bay-legend'+(slot.misc?' flat':'')+'"><span>Vị trí</span><span>Mã · Kích thước · Vật liệu</span></div><div id="bay-stock" class="'+(slot.misc?'zone-stock':'')+'" aria-label="Vật tư tại '+esc(locationLabel(slot.bay))+'">'+list+'</div>';
 detail.innerHTML='<div class="detail-title"><div><p class="micro">CHỌN VỊ TRÍ</p><h3 id="shelf-h">'+esc(mobile?locationLabel(slot.bay):placeTitle(selected))+'</h3></div><span class="tier-count">'+(slot.misc?'1 vị trí':'5 tầng')+'</span></div>'+tabs+bayTabs+tiers+zoneTabs+(mobile?stockList:'');
 bayBody.innerHTML=mobile?'':stockList;
 bayBody.querySelectorAll('[data-left-spec]').forEach(btn=>btn.onclick=()=>{
  const {leftSpec:key,leftBin:bin}=btn.dataset;
  if(!forBin(state,bin).some(i=>itemKey(i)===key))return;
  rackInspect={key,bin};quickSpec=key;quickBin=bin;
  const y=bayBody.scrollTop;select(bin,false,key);bayBody.scrollTop=y;
  const again=[...bayBody.querySelectorAll('[data-left-spec]')].find(b=>b.dataset.leftSpec===key&&b.dataset.leftBin===bin);
  again?.focus({preventScroll:true});
 });
 detail.querySelectorAll('[data-code]').forEach(btn=>btn.onclick=()=>fromRight(btn.dataset.code===storage.id?storage.id:btn.dataset.code+(slot.misc?1:slot.number)+'-'+(slot.tier??1),'.code-tabs [aria-pressed=true]'));
 detail.querySelectorAll('[data-bay]').forEach(btn=>btn.onclick=()=>fromRight(btn.dataset.bay+'-'+slot.tier,'.bay-tabs [aria-pressed=true]'));
 detail.querySelectorAll('[data-zone]').forEach(btn=>btn.onclick=()=>fromRight(btn.dataset.zone,'.zone-tabs [aria-pressed=true]'));
 detail.querySelectorAll('[data-quick-tier]').forEach(btn=>btn.onclick=()=>{
  const id=slot.bay+'-'+btn.dataset.quickTier;
  fromRight(id,'.quick-tiers [aria-pressed=true]',true);
  if(mobile)detail.querySelector('[data-row="'+id+'"]')?.scrollIntoView({block:'nearest'});
 });
 detail.querySelectorAll('[data-bin]').forEach(btn=>btn.onclick=()=>fromRight(btn.dataset.bin,'#bay-stock [aria-pressed=true]'));
 $('receive').disabled=$('new-stock').disabled=Boolean(blocked);$('pick').disabled=Boolean(blocked)||!items.length;document.body.dataset.rev=state.rev;
 scene?.repaint(state,selected,appScreen.matches?null:found,route);drawRoute();
}
function resetSearch(){
 for(const [k] of fields)$('f-'+k).value='';
 $('more-filters').open=false;searchLimit=24;quickSpec=null;quickBin=null;rackInspect=null;draw();
}
$('clear-filters').onclick=()=>{resetSearch();$('f-code').focus({preventScroll:true});};
for(const [k] of fields){
 const input=$('f-'+k);
 input.addEventListener('beforeinput',()=>{input.dataset.lastValue=input.value;});
 input.addEventListener('input',()=>{
  const erased=k==='code'&&!input.value.trim()&&Boolean(input.dataset.lastValue?.trim());
  input.dataset.lastValue=input.value;
  if(erased&&!appScreen.matches){resetSearch();return;}
  if(rackInspect){rackInspect=null;quickSpec=null;quickBin=null;}
  searchLimit=24;draw();
 });
 input.addEventListener('keydown',e=>{if(e.key==='Enter'){input.blur();const hits=searchStock(state,currentSearch());if(hits.length===1){quickSpec=itemKey(hits[0]);quickBin=null;drawSearch();document.querySelector('#match [data-item]')?.focus({preventScroll:true});}}});
}
function open(title,kicker,html){clearTimeout(drawerTimer);$('toast').textContent='';$('dialog-title').textContent=title;$('dialog-kicker').textContent=kicker;body.innerHTML=html;if(!modal.open)modal.showModal();}
$('close').onclick=()=>modal.close();
function clearPlan(){plan=null;route=[];draw()}
const areas=[...misc,storage];
function positionField(initial,allowAll=false,heading='Vị trí'){
 return '<fieldset class="position-field"><legend>'+esc(heading)+'</legend><output class="position-summary">'+esc(placeTitle(initial))+'</output><div class="position-fields">'+
 '<label class="field">Khu<select data-pos-zone>'+rows.map(z=>'<option value="'+z+'">'+z+'</option>').join('')+areas.map(z=>'<option value="'+z.id+'">'+esc(z.display)+'</option>').join('')+
 (allowAll?'<option value="all">Cả kho</option>':'')+'</select></label>'+
 '<label class="field" data-pos-level>Hàng<select data-pos-row>'+rowNumbers.map(k=>'<option value="'+k+'">Hàng '+k+'</option>').join('')+'</select></label>'+
 '<label class="field" data-pos-level>Tầng<select data-pos-tier>'+[1,2,3,4,5].map(k=>'<option value="'+k+'">Tầng '+k+'</option>').join('')+'</select></label></div><input type="hidden" name="bin"></fieldset>';
}
function wirePosition(form,initial,change=()=>{}){
 const pos=form.querySelector('.position-field'),p=rackOf(initial);
 const zone=pos.querySelector('[data-pos-zone]'),row=pos.querySelector('[data-pos-row]'),tier=pos.querySelector('[data-pos-tier]');
 zone.value=p.row==='TL'?p.id:p.row;row.value=String(p.misc?1:p.number);tier.value=String(p.tier??1);
 const commit=()=>{
  const r=rows.includes(zone.value),value=r?zone.value+row.value+'-'+tier.value:zone.value==='all'?'':zone.value;
  pos.querySelectorAll('[data-pos-level]').forEach(el=>{el.hidden=!r;el.querySelector('select').disabled=!r;});
  form.elements.bin.value=value;pos.querySelector('output').textContent=value?placeTitle(value):'Cả kho';
  change();
 };
 pos.addEventListener('change',commit);commit();
}
$('choose-location').onclick=()=>{
 open('Chọn vị trí','KHO VẬT TƯ','<form id="go-position">'+positionField(selected)+'<button class="primary" type="submit">Mở vị trí</button></form>');
 const f=$('go-position');wirePosition(f,selected);f.onsubmit=e=>{
  e.preventDefault();select(f.elements.bin.value,true);modal.close();
 };
};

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
function openQuick(kind){
 if(blocked||!quickSpec||!quickBin)return;
 const bin=quickBin,key=quickSpec;
 const spec=forBin(state,bin).find(i=>itemKey(i)===key);
 if(!spec){inform('Vật tư không còn ở vị trí đã chọn.');draw();return;}
 const qty=total(forBin(state,bin).filter(i=>itemKey(i)===key));
 const fromSearch=pane==='search',fromBay=Boolean(rackInspect)&&!bayWindow.hidden;
 clearPlan();
 const out=kind==='out',formId=out?'quick-issue-form':'quick-receive-form';
 open(out?'Soạn xuất vật tư':'Nhập thêm vật tư',out?'PHIẾU XUẤT':'PHIẾU NHẬP',
  '<form id="'+formId+'"><div class="record locked-spec"><b>'+esc(spec.code)+'</b><small>'+esc(spec.size)+' · '+esc(spec.material)+'</small><small>'+esc(placeTitle(bin))+' · Còn '+n(qty)+' đơn vị</small></div>'+
   qtyInput(1)+'<p class="error" role="alert" hidden></p><button type="submit" class="primary">'+(out?'Xem lối lấy hàng':'Xác nhận nhập')+'</button></form>');
 const form=$(formId);
 form.onsubmit=e=>{
  e.preventDefault();
  const a={kind,bin,code:spec.code,size:spec.size,material:spec.material,qty:Number(form.elements.qty.value)};
  try{
   if(out){prepareIssue(a,fromSearch,fromBay);return;}
   const j=commit(a);if(!j)return;
   select(bin,false,key);modal.close();inform('Đã nhập thêm '+n(a.qty)+' vào '+locationLabel(bin)+' · '+j.id);
  }catch(ex){err(form,ex.message);}
 };
}
function prepareIssue(a,returnToSearch=false,returnToBay=false){
 sync();const lines=pick(state,a,a.qty,a.bin||null);
 plan={a,lines,returnToSearch,returnToBay};route=[...new Set(lines.map(l=>l.bin))];closeBayWindow();select(route[0]);
 if(appScreen.matches)showPane('map');
 scene?.setView(true);modal.close();
 if(!appScreen.matches)$('routebar').scrollIntoView({block:'nearest'});
}

function openReceipt(newSpec=false){
 clearPlan();
 const known=variants(state);
 const preset=!newSpec&&forBin(state,selected).length===1?forBin(state,selected)[0]:null;
 const fillFields=fields.map(([k,label],i)=>'<label class="field">'+label+'<input name="'+k+'" maxlength="'+[32,70,48][i]+'" value="'+esc(preset?.[k]??'')+'" placeholder="'+['VD: HOP-01','VD: 40 × 40 × 1.8 mm · dài 2 m','VD: Thép mạ kẽm'][i]+'" required autocomplete="off"></label>').join('');
 open(newSpec?'Nhập vật tư mới':'Nhập vật tư','PHIẾU NHẬP',
 '<form id="receive-form">'+positionField(selected,false,'Vị trí nhập')+
 (!newSpec&&known.length?'<label class="field">Dùng quy cách đã có<select id="preset"><option value="">Chọn hoặc nhập quy cách mới</option>'+known.map((i,k)=>'<option value="'+k+'">'+esc(itemText(i))+'</option>').join('')+'</select></label>':'')+
 fillFields+qtyInput()+'<p class="error" hidden></p><button type="submit" class="primary">Xác nhận nhập</button></form>');
 const f=$('receive-form');wirePosition(f,selected);
 if($('preset'))$('preset').onchange=e=>{const i=e.target.value===''?null:known[Number(e.target.value)];if(i)for(const [k] of fields)f.elements[k].value=i[k]};
 f.onsubmit=e=>{e.preventDefault();
  const a={...Object.fromEntries(new FormData(f)),kind:'in'};a.qty=Number(a.qty);
  try{const j=commit(a);if(!j)return;
   if(newSpec){
    rackInspect=null;
    for(const [k] of fields){const x=$('f-'+k);x.value=k==='code'?j.code:'';x.dataset.lastValue=x.value;}
    $('more-filters').open=false;searchLimit=24;quickSpec=itemKey(j);quickBin=a.bin;
    select(a.bin,false,quickSpec);
    if(appScreen.matches)showPane('search');
   }else select(a.bin,appScreen.matches);
   modal.close();inform('Đã nhập '+n(a.qty)+' đơn vị vào '+locationLabel(a.bin)+' · '+j.id);}
  catch(e){err(f,e.message)}
 };
}
$('receive').onclick=()=>openReceipt();
$('new-stock').onclick=()=>openReceipt(true);
$('pick').onclick=()=>{
 clearPlan();
 const where=selected,v=variants(state),stock=forBin(state,where);
 const def=selectedSpec&&stock.some(i=>itemKey(i)===selectedSpec)?v.findIndex(i=>itemKey(i)===selectedSpec):-1;
 if(!v.length){open('Soạn vật tư','PHIẾU XUẤT','<p class="message">Kho đang trống. Hãy nhập vật tư trước.</p>');return}
 open('Soạn vật tư','PHIẾU XUẤT',
 '<form id="pick-form">'+positionField(where,true,'Vị trí xuất')+'<label class="field">Mã · Kích thước · Vật liệu<select name="variant" required><option value="" '+(def<0?'selected':'')+'>Chọn đúng quy cách</option>'+v.map((i,k)=>'<option value="'+k+'" '+(k===def?'selected':'')+'>'+esc(itemText(i))+'</option>').join('')+'</select></label>'+
 qtyInput(1)+
 '<p class="message" id="available"></p><p class="error" hidden></p><button type="submit" class="primary">Xem lối lấy hàng</button></form>');
 const f=$('pick-form');
 function available(){const b=f.elements.bin.value,val=f.elements.variant.value,i=val===''?null:v[Number(val)],onHand=i?total(positive(state).filter(x=>exact(i,x)&&(!b||b===x.bin))):0;
  $('available').textContent=(b?'Xuất tại '+locationLabel(b)+'. ':'Soạn từ cả kho. ')+(i?'Còn '+n(onHand)+' đơn vị đúng quy cách.':'Chọn vật tư để xem tồn tại vị trí này.');}

 wirePosition(f,where,available);f.elements.variant.onchange=available;
 f.onsubmit=e=>{e.preventDefault();
  const chosen=f.elements.variant.value===''?null:v[Number(f.elements.variant.value)];
  if(!chosen){err(f,'Chọn mã, kích thước và vật liệu trước.');return;}
  const a={...chosen,kind:'out',qty:Number(f.elements.qty.value),bin:f.elements.bin.value};
  try{prepareIssue(a);}
  catch(e){err(f,e.message)}
 };
};
function drawRoute(){
 const bar=$('routebar');document.body.toggleAttribute('data-route-active',Boolean(plan));bar.hidden=!plan;if(!plan){bar.textContent='';return}
 bar.innerHTML='<div class="r-heading">Lối lấy hàng: Cửa kho → '+route.map(id=>esc(locationLabel(id))).join(' → ')+'</div><div class="linebox">'+plan.lines.map(i=>'<div class="record"><b>'+esc(locationLabel(i.bin))+' · '+n(i.qty)+' đơn vị</b><small>'+esc(itemText(i))+'</small></div>').join('')+'</div>'+
 '<div class="controls"><button type="button" class="primary" id="confirm-pick">Xác nhận xuất '+n(plan.a.qty)+'</button><button type="button" class="quiet" id="cancel-pick">Hủy lượt soạn</button></div><p class="error" hidden></p>';
 $('cancel-pick').onclick=()=>{const back=plan.returnToSearch,bay=plan.returnToBay;clearPlan();if(back&&appScreen.matches)showPane('search');else if(bay&&!appScreen.matches)openBayWindow();inform('Đã hủy. Tồn không đổi.');};
 $('confirm-pick').onclick=()=>{try{const j=commit({...plan.a,expected:plan.lines});if(j){const back=plan.returnToSearch,bay=plan.returnToBay;clearPlan();if(back&&appScreen.matches)showPane('search');else if(bay&&!appScreen.matches)openBayWindow();inform('Đã xuất '+n(j.qty)+' đơn vị · '+j.id);}}
 catch(e){err(bar,e.message);}};
}
$('history').onclick=()=>{
 try{sync()}catch(e){inform(e.message)}
 open('Nhật ký nhập xuất','PHIẾU ĐÃ XÁC NHẬN','<div class="journal-filters"><label class="field">Lọc theo mã<input id="j-code" type="search" placeholder="Mã vật tư"></label><label class="field">Lọc theo ngày<input id="j-date" type="date"></label></div>'+
 '<div class="controls"><button class="base" type="button" id="csv" '+(state.journal.length?'':'disabled')+'>Tải toàn bộ CSV</button><button class="base" type="button" id="data-tools">Sao lưu &amp; khôi phục</button></div><p class="message local-note">Chỉ lưu trên thiết bị này. Sao lưu JSON để giữ dữ liệu ngoài máy.</p><div id="journal-list" class="linebox" aria-live="polite"></div>');
 let limit=25;
 const drawJournal=()=>{
  const code=$('j-code').value.trim().toUpperCase(),date=$('j-date').value;
  const day=at=>{const t=new Date(at);return [t.getFullYear(),String(t.getMonth()+1).padStart(2,'0'),String(t.getDate()).padStart(2,'0')].join('-');};
  const hit=state.journal.filter(j=>j.code.toUpperCase().includes(code)&&(!date||day(j.at)===date));
  $('journal-list').innerHTML=hit.length?'<p class="journal-count">'+n(hit.length)+' phiếu</p>'+hit.slice(0,limit).map(j=>'<div class="record"><b><span class="journal-kind" data-kind="'+j.kind+'">'+(j.kind==='in'?'Nhập':'Xuất')+' '+n(j.qty)+'</span> '+esc(j.id)+'</b><small>'+esc(itemText(j))+'</small><small>'+esc(new Date(j.at).toLocaleString('vi-VN'))+' · '+j.lines.map(l=>esc(locationLabel(l.bin))+' ('+n(l.qty)+')').join(', ')+'</small></div>').join('')+(hit.length>limit?'<button class="base" id="j-more" type="button">Xem thêm</button>':''):'<p class="none">'+(state.journal.length?'Không có phiếu khớp bộ lọc.':'Chưa có phiếu nhập xuất.')+'</p>';
  $('j-more')?.addEventListener('click',()=>{limit+=25;drawJournal();});
 };
 for(const id of ['j-code','j-date'])$(id).addEventListener('input',()=>{limit=25;drawJournal();});
 drawJournal();$('data-tools').onclick=dataTools;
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
