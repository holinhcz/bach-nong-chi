'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const canvas=$('canvas'),statusBox=$('#status');
const plants=[["sa-chanh","Sả chanh","Bờ vườn","Chồi mới","Bụi đẻ nhánh","Bụi già","Các tép mọc sát thành bụi. Lá giữa vươn cao, lớp ngoài cong rủ. Chọn Bẹ để soi cả cụm gốc."],["gung","Gừng","Luống đất tơi","Mầm trên củ","Bụi xanh","Cụm hoa sát gốc","Lá hẹp mọc hai dãy dọc thân giả. Cụm hoa mọc riêng từ thân rễ. Chọn Củ để xem các nhánh củ và mắt mầm."],["nghe","Nghệ vàng","Luống đất ẩm","Chồi non","Bụi lá lớn","Trổ hoa","Bẹ tạo thân giả, phiến rộng với gân xiên. Cụm hoa có lá bắc xanh, chóp trắng hồng và hoa vàng. Chọn Củ để xem củ cái và củ nhánh."],["ot-hiem","Ớt hiểm","Vườn nắng","Cây con","Hoa và trái xanh","Trái chín","Chồi nách tạo nhiều tầng cành. Hoa trắng và trái hướng lên. Chọn Khung cành để soi chạc và các nhánh phụ."],["tia-to","Tía tô","Vườn rau","Cặp lá non","Tán tím xanh","Ra bông","Thân bốn cạnh, lá mọc đối chéo nhau. Phiến nhăn, mép răng cưa, mặt dưới tím. Cụm hoa nhỏ mọc ở ngọn."],["la-lot","Lá lốt","Góc râm ẩm","Ngọn bò","Thảm lá","Ra bông","Thân bò bén rễ ở đốt. Lá hình tim có nhiều gân từ gốc. Cụm hoa dạng bông nhỏ mọc đối diện lá."],["dau-biec","Đậu biếc","Bờ rào","Dây non","Hoa xanh","Mang quả","Thân quấn cọc tre. Lá kép có lá chét tận cùng. Hoa cánh cờ xanh tím, họng trắng vàng. Quả dẹt, nổi gờ hạt."]];
const key=new URLSearchParams(location.search).get('mon');
const plant=plants.find(([keyName])=>key?.startsWith(keyName+'-'))||plants[0];
const [species,commonName,place,small,bloom,old,description]=plant;
const aquatic=false;
const elevation=({'sa-chanh':.19,'ot-hiem':.32,'la-lot':.61,'tia-to':.32,'dau-biec':.14})[species]||.205;
$('#base').checked=false;
$('#stake').closest('label').hidden=species!=='dau-biec';
if(['nghe','la-lot'].includes(species))$('#bright').checked=false;
const variants=['non','no','gia'].map((suffix,i)=>[species+'-'+suffix,[small,bloom,old][i],description]);
$('#floretStudy').textContent=['tia-to','la-lot'].includes(species)?'Bông':'Hoa';
let id=Math.max(0,variants.findIndex(v=>v[0]===(key||species+"-no"))),level=0;
$('#release').hidden=window.parent!==window;
const preview=$('#preview');
const nav=$('#variants');
const asset=(slug,lod)=>(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+slug+(lod?'-lod'+lod:'')+'.glb?v=gv-2';
const thumb=slug=>'../thu-vien-3d/anh/'+slug+'.webp?v=gv-2';
const picks=variants.map(([slug,title,desc],i)=>{
 const btn=document.createElement('button'),pic=document.createElement('img'),name=document.createElement('span');
 btn.dataset.tree=slug;btn.type='button';btn.title=desc;btn.setAttribute('aria-label',title);
 pic.alt='';pic.src=thumb(slug);name.textContent=title;
 btn.append(pic,name);nav.append(btn);
 btn.onclick=()=>loadTree(level,i);
 return btn;
});
function reflectSelection(){
 const [slug,title]=variants[id];
 document.title=commonName+' · '+title+' · Nông Bách Chí';
 preview.src=thumb(slug);
 preview.alt=document.title;
 $('#info').textContent=commonName+' · '+place+' · '+Math.round(studies.height*100)+' cm'+(aquatic?' trên mặt nước':'')+'. '+description;
 $('#base').closest('label').hidden=false;
 $('#figs').closest('label').hidden=!studies.fruitCount;
 if($('#blossoms'))$('#blossoms').closest('label').hidden=!studies.bloomCount;
 $('#floretStudy').hidden=!studies.bloomCount;
 $('#fruitStudy').hidden=!studies.fruitCount;
 $('#rootStudy').hidden=false;
 $('#grainStudy').hidden=!studies.spikeCount;
 $('#budStudy').hidden=!studies.budCount;
 $('#nodeStudy').hidden=!studies.nodeCount;
 $('#rootStudy').textContent=['gung','nghe'].includes(species)?'Củ':'Rễ';
 $('#grainStudy').textContent='Cụm hoa';
 $('#nodeStudy').textContent=({'ot-hiem':'Khung cành','dau-biec':'Dây quấn','la-lot':'Đốt','tia-to':'Đốt'})[species]||'Bẹ';
 for(const b of all('#study button'))b.title=level&&b.id!=='whole'?'Mở bản chi tiết để xem cận cảnh':b.textContent;
 picks.forEach((btn,i)=>btn.setAttribute('aria-pressed',id===i));




 const android=/Android/i.test(navigator.userAgent)||navigator.userAgentData?.platform==='Android';
 for(const [id,ext] of [['near-file','glb'],['blend-file','blend']]){
  const a=document.getElementById(id);if(!a)continue;
  const file=slug+'.'+ext,cache='?v='+'gv-2';
  a.href=(android||location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/thu-vien-3d/tep/':'../thu-vien-3d/tep/')+file+cache;
  if(android)a.removeAttribute('download');else a.download=file;
 }
 for(const lod of [1,2]){
  const a=$('#lod'+lod);
  a.download=slug+'-lod'+lod+'.glb';a.href=asset(slug,lod);
 }
 const url=new URL(location.href);
 if(url.searchParams.get('mon')!==slug){
  url.searchParams.set('mon',slug);
  history.replaceState(null,'',url);
 }
 if(parent!==window)parent.postMessage({type:species+'-picked',slug},location.origin);
}
// Track the projected outline of the tree, including asymmetric crowns.
function outline(buffer){
 const bytes=new DataView(buffer),len=bytes.getUint32(12,true);
 const model=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,len)));
 studies=model.extras||{};
 const points=[],roots=[];
 for(const mesh of model.meshes){
  const a=model.accessors[mesh.primitives[0].attributes.POSITION];
  const block=model.bufferViews[a.bufferView];
  const v=new Float32Array(buffer,28+len+block.byteOffset,a.count*3);
  const stride=3*Math.max(1,Math.floor(a.count/10000));
  const target=mesh.name==='Roots'?roots:points;
  for(let j=0;j<v.length;j+=stride)target.push(v[j],v[j+1],v[j+2]);
 }
 return {canopy:new Float32Array(points),all:new Float32Array(points.concat(roots))};
}
let outlinePoints,studies={},ranges=null,focus=null;
function framing(az,el){
 const bounds=$('#base').checked?outlinePoints.all:outlinePoints.canopy;
 const ca=Math.cos(az),sa=Math.sin(az),ce=Math.cos(el),se=Math.sin(el);
 let l=Infinity,r=-Infinity,b=Infinity,t=-Infinity;
 for(let i=0;i<bounds.length;i+=3){
  const x=bounds[i],y=bounds[i+1],z=bounds[i+2];
  const u=x*ca-z*sa,v=y*ce-se*(x*sa+z*ca);
  if(u<l)l=u;if(u>r)r=u;if(v<b)b=v;if(v>t)t=v;
 }
 return [r-l,t-b,(l+r)*.5,(b+t)*.5];
}
let spin=false,az=.32,el=elevation,zoom=1,dx=0,dy=0;
let pending=0,last=0,active=null;
const cap=(x,a,b)=>Math.max(a,Math.min(b,x));
function paint(now){
 pending=0;
 if(!active)return;
 if(spin)az+=Math.min(.048,Math.max(0,(now-last)*.001))*.265;
 last=now;
 const width=canvas.clientWidth,height=canvas.clientHeight;
 if(!width||!height)return;
 const density=Math.min(Math.max(devicePixelRatio||1,1.6),2,Math.sqrt(3500000/(width*height)));
 const w=Math.round(width*density),h=Math.round(height*density);
 if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
 const bottom=nav.offsetHeight+15;
 const top=$('#study').getBoundingClientRect().bottom;
 let [tw,th,cx,cy]=focus?[0,0,0,0]:framing(az,el);
 if(focus){
  const [x,y,z,span]=focus;
  cx=x*Math.cos(az)-z*Math.sin(az);
  cy=y*Math.cos(el)-Math.sin(el)*(x*Math.sin(az)+z*Math.cos(az));
  tw=th=span;
 }
 const scale=Math.min(width*.89/tw,Math.max(1,height-bottom-top)*.908/th);
 const unit=scale*zoom;
 const hidden=[];
 for(const [box,names] of Object.entries({leaves:['Leaves','Veins'],candles:['Twigs'],figs:['Fruit'],blossoms:['Blossoms'],base:['Roots'],stake:['Trunk']}))
  if(!$('#'+box).checked&&!ranges)hidden.push(...names);
 active({az,el,ranges,water:aquatic&&!ranges&&$('#water').checked&&el>.02,zoom:unit/Math.min(width/20.1,height/16.8),y:0,
  dx:dx-cx*unit/width,
  dy:dy-cy*unit/height,offset:(bottom-top)*.5/height,hidden,pale:$('#bright').checked});
 if(spin)request();
}
function request(){if(!pending)pending=requestAnimationFrame(paint)}
function setSpin(flag){spin=flag;$('#auto').setAttribute('aria-pressed',spin);request()}
function markStudy(id){
 for(const b of all('#study button'))b.setAttribute('aria-pressed',b.id===id);
}
$('#whole').onclick=resetCamera;
markStudy('whole');
for(const b of all('#study button:not(#whole)'))b.onclick=async()=>{
 const nextId=id;
 if(level)await loadTree(0,id);
 const sample=studies[b.id];
 if(!sample||level||nextId!==id)return;
 resetCamera();
 focus=sample.point;ranges=sample.ranges;az=sample.az;el=sample.el;
 for(const [name,box] of Object.entries({Leaves:'leaves',Veins:'leaves',Roots:'base',Trunk:'stake',Twigs:'candles',Blossoms:'blossoms',Fruit:'figs'})){
  if(ranges[name]&&box!=='base')$('#'+box).checked=true;
 }
 markStudy(b.id);openTray(false);request();
};
function resetCamera(){
 focus=ranges=null;markStudy('whole');
 zoom=1;dx=dy=0;az=.32;el=elevation;
 setSpin(false);
}
const qualities=all('[data-lod]');
let seq=0,errTimer,controller;
qualities.forEach((btn,i)=>btn.onclick=()=>loadTree(i,id));
async function loadTree(nextLevel=level,nextId=id){
 const change=++seq;
 controller?.abort();
 controller=new AbortController();
 clearTimeout(errTimer);
 statusBox.hidden=!!active;
 picks.forEach((b,i)=>b.setAttribute('aria-busy',i===nextId));
 qualities.forEach((b,k)=>b.setAttribute('aria-busy',k===nextLevel));
 try{
  if(!canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false}))throw Error('WebGL2');
  if(!active||nextLevel!==level||nextId!==id){
   const res=await fetch(asset(variants[nextId][0],nextLevel),{signal:controller.signal});
   if(!res.ok)throw Error('GLB');
   const buf=await res.arrayBuffer();
   if(change!==seq)return;
   const bitmap=await readGrain(buf);
   if(change!==seq){bitmap?.close?.();return}
   let next;
   try{ next=studio(canvas,buf,bitmap) }finally{bitmap?.close?.()}
   outlinePoints=outline(buf);
   active?.dispose();
   active=next;
   if(id!==nextId||focus)resetCamera();
   id=nextId;level=nextLevel;
   $('main').hidden=false;
   reflectSelection();
   qualities.forEach((b,k)=>b.setAttribute('aria-pressed',level===k));
   preview.hidden=statusBox.hidden=true;
   request();
  }
 }catch(e){
  if(change!==seq)return;
  statusBox.hidden=false;
  statusBox.textContent=e.message==='WebGL2'?'Cần WebGL 2 để xoay cây.':'Chưa mở được mẫu cây này.';
  if(!active){
   preview.hidden=false;
   const retry=document.createElement('button');
   retry.textContent='Thử lại';retry.onclick=()=>loadTree(nextLevel,nextId);
   statusBox.append(retry);
  }else errTimer=setTimeout(()=>statusBox.hidden=true,3000);
 }finally{
  if(change===seq)[...qualities,...picks].forEach(b=>b.removeAttribute('aria-busy'));
 }
}
const tray=$('#settings');
function openTray(flag){tray.hidden=!flag;$('#layers').setAttribute('aria-expanded',flag)}
$('#layers').onclick=()=>openTray(tray.hidden);
document.addEventListener('pointerdown',e=>{if(!tray.contains(e.target)&&!$('#layers').contains(e.target))openTray(false)});
function scale(f,x,y){
 const w=canvas.clientWidth,h=canvas.clientHeight;
 const next=cap(zoom*f,.43,16),ratio=next/zoom;
 const r=canvas.getBoundingClientRect();
 const fx=x==null?0:(x-r.left)/w-.5;
 const fy=y==null?0:.5-(y-r.top)/h-(nav.offsetHeight+15-$('#study').getBoundingClientRect().bottom)*.5/h;
 zoom=next;
 dx=cap(fx+(dx-fx)*ratio,-8,8);
 dy=cap(fy+(dy-fy)*ratio,-8,8);
 request();
}
$('#plus').onclick=()=>scale(1.22);
$('#minus').onclick=()=>scale(1/1.22);
$('#auto').onclick=()=>setSpin(!spin);
$('#reset').onclick=()=>resetCamera();


all('input').forEach(b=>b.onchange=()=>{if(focus&&!['bright','wind'].includes(b.id))resetCamera();request()});
const pointers=new Map();
function fingers(){
 const [[x,y],[u,v]]=[...pointers.values()];
 return [(x+u)/2,(y+v)/2,Math.hypot(x-u,y-v)];
}
function pan(x,y){
 dx=cap(dx+x/canvas.clientWidth,-8,8);
 dy=cap(dy-y/canvas.clientHeight,-8,8);
}
canvas.onpointerdown=e=>{
 setSpin(false);canvas.setPointerCapture(e.pointerId);
 pointers.set(e.pointerId,[e.clientX,e.clientY]);
};
canvas.onpointermove=e=>{
 if(!pointers.has(e.pointerId))return;
 const x=e.clientX,y=e.clientY;
 const [u,v]=pointers.get(e.pointerId);
 const old=pointers.size===2?fingers():null;
 pointers.set(e.pointerId,[x,y]);
 if(old){
  const p=fingers();pan(p[0]-old[0],p[1]-old[1]);
  if(old[2]>4&&p[2]>4)scale(p[2]/old[2],p[0],p[1]);
 }else if(pointers.size===1){
  if(e.shiftKey||e.buttons===2)pan(x-u,y-v);
  else{az-=(x-u)*5.6/Math.min(canvas.clientWidth,960);el=cap(el+(y-v)*.006,-.24,1.52)}
 }
 request();
};
canvas.onpointercancel=canvas.onpointerup=canvas.onlostpointercapture=e=>pointers.delete(e.pointerId);
canvas.ondblclick=()=>resetCamera();
canvas.oncontextmenu=e=>e.preventDefault();
canvas.addEventListener('wheel',e=>{e.preventDefault();scale(Math.exp(-cap(e.deltaY*(e.deltaMode?15:1),-180,180)*.0013),e.clientX,e.clientY)},{passive:false});
window.addEventListener('keydown',e=>{
 if(e.key==='Escape')openTray(false);
 if(e.target.matches('button,input,a'))return;
 if(e.key==='ArrowRight')az+=.12;
 else if(e.key==='ArrowLeft')az-=.12;
 else if(e.key==='ArrowUp')el=cap(el+.09,-.24,1.52);
 else if(e.key==='ArrowDown')el=cap(el-.09,-.24,1.52);
 else if(e.key==='+'||e.key==='=')scale(1.17);
 else if(e.key==='-')scale(1/1.17);
 else if(e.key===' ')setSpin(!spin);
 else if(e.key==='0')resetCamera();
 else if(/^[1-3]$/.test(e.key))loadTree(level,Number(e.key)-1);
 else return;
 e.preventDefault();request()
});
window.addEventListener('resize',request);
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();controller?.abort();seq++;active=null;preview.hidden=false;statusBox.hidden=false;statusBox.textContent='Đang khôi phục đồ họa…'});
canvas.addEventListener('webglcontextrestored',()=>loadTree());
preview.src=thumb(variants[id][0]);
loadTree();

bindTreeZip($('#bundle'),variants,asset,species+'-V2');
