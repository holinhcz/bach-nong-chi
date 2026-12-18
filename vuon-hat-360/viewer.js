'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const canvas=$('canvas'),statusBox=$('#status');
const catalog=[
 [
  "dieu",
  "Điều",
  "Tán xòe thấp, lá hình trứng ngược. Quả giả vàng, cam hoặc đỏ mang hạt cong hình thận ở đầu."
 ],
 [
  "ca-cao",
  "Ca cao",
  "Hoa nhỏ trên đệm hoa ở thân và cành già. Quả có mười gờ dọc, vỏ chuyển từ xanh, tím sang vàng cam."
 ],
 [
  "ca-phe",
  "Cà phê vối",
  "Robusta có lá mọc đối, mép lượn sóng. Chùm quả xanh đến đỏ chín ôm các đốt cành ngang."
 ],
 [
  "dieu-con",
  "Điều con",
  "Đọt non ánh đồng, lá đầu tròn, gân nổi, cành bên mở sớm."
 ],
 [
  "ca-cao-con",
  "Ca cao con",
  "Thân thẳng mảnh, phiến dài rủ xuống. Đợt lá non màu đồng đỏ."
 ],
 [
  "ca-phe-con",
  "Cà phê vối con",
  "Các cặp lá mọc đối, tầng lá trên xoay góc so với tầng dưới."
 ],
 [
  "dieu-nghieng",
  "Điều nghiêng",
  "Bạnh rễ lệch, thân uốn và cành dài mang chùm hoa cùng quả ở đầu tán."
 ],
 [
  "ca-cao-nghieng",
  "Ca cao nghiêng",
  "Thân cong, chạc xòe và quả nhiều màu mọc sát gỗ già."
 ],
 [
  "ca-phe-nghieng",
  "Cà phê vối nghiêng",
  "Thân nghiêng, đầu ngọn vươn lên, chùm quả rủ dọc cành mang trái."
 ]
];
const key=(new URLSearchParams(location.search).get('mon')||'').replace(/-to$/,'-con');
const requested=catalog.findIndex(v=>v[0]===key);
const sp=Number($('meta[name=orchard]')?.content??(Math.max(0,requested)%3));
const variants=[catalog[3+sp],catalog[sp],catalog[6+sp]];
let id=variants.findIndex(v=>v[0]===key),level=0;
if(id<0)id=1;
const preview=$('#preview');
const nav=$('#variants');
const asset=(slug,lod)=>(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+slug+(lod?'-lod'+lod:'')+'.glb?v=hat-2';
const thumb=slug=>'../thu-vien-3d/anh/'+slug+'.webp?v=hat-2';
bindTreeZip($('#package'),variants,asset,variants[1][1]+' V2');
const names=['Cây con','Trưởng thành','Dáng nghiêng'];
const picks=variants.map(([slug,title,desc],i)=>{
 const btn=document.createElement('button'),pic=document.createElement('img'),name=document.createElement('span');
 btn.dataset.tree=slug;btn.type='button';btn.title=desc;btn.setAttribute('aria-label',title);
 pic.alt='';pic.src=thumb(slug);name.textContent=names[i];
 btn.append(pic,name);$('#shapes').append(btn);
 btn.onclick=()=>loadTree(level,i);
 return btn;
});
function reflectSelection(){
 const [slug,title]=variants[id];
 document.title=title+' · Vườn hạt V2';
 preview.src=thumb(slug);
 preview.alt=title;
 const hasFruit=extra.fruit.length>0;
 $('#look').hidden=!hasFruit;
 $('#bloom').hidden=!extra.flowerViews?.length;
 $('#fruit').closest('label').hidden=!hasFruit;
 nav.setAttribute('aria-label',variants[1][1]);
 picks.forEach((btn,i)=>btn.setAttribute('aria-pressed',id===i));
 $('#packageName').textContent='Tải bộ '+variants[1][1];

 $('#grass').disabled=level===2;

 for(const lod of [1,2]){
  const a=$('#lod'+lod);
  a.download=slug+'-lod'+lod+'.glb';a.href=asset(slug,lod);
 }
 const url=new URL(location.href);
 if(url.searchParams.get('mon')!==slug){
  url.searchParams.set('mon',slug);
  history.replaceState(null,'',url);
 }
 if(parent!==window)parent.postMessage({type:'bo-'+variants[1][0]+'-picked',slug},location.origin);
}
// Track the projected outline of the tree, including asymmetric crowns.
function outline(buffer){
 const bytes=new DataView(buffer),len=bytes.getUint32(12,true);
 const model=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,len)));
 const points=[];
 for(const mesh of model.meshes){
  const a=model.accessors[mesh.primitives[0].attributes.POSITION];
  const block=model.bufferViews[a.bufferView];
  const v=new Float32Array(buffer,28+len+block.byteOffset,a.count*3);
  const stride=3*Math.max(1,Math.floor(a.count/4600));
  for(let j=0;j<v.length;j+=stride)points.push(v[j],v[j+1],v[j+2]);
 }
 return new Float32Array(points);
}
let bounds,extra,point=-1,flower=-1;
function fruitTarget(model,n){return model.fruit[n]}
function target(){
 const [x,y,z,h]=flower>=0?extra.flowerViews[flower]:fruitTarget(extra,extra.focus[point]);
 const side=x*Math.cos(az)-z*Math.sin(az),high=y*Math.cos(el)-Math.sin(el)*(x*Math.sin(az)+z*Math.cos(az));
 const span=flower>=0?h:h*[1.68,1.77,14.3][sp];
 return [span,span,side,high]
}
function pickFruit(){
 if(!extra?.focus.length)return;
 flower=-1;$('#bloom').textContent='Soi hoa';
 $('#bloom').setAttribute('aria-pressed','false');$('#pick').setAttribute('aria-pressed','true');
 point=(point+1)%extra.focus.length;
 const [x,y,z]=fruitTarget(extra,extra.focus[point]);
 [az,el]=extra.views?.[point]||[Math.atan2(x,z),-.15];dx=dy=0;zoom=1;
 $('#fruit').checked=true;$('#pick').textContent='Quả tiếp';$('#whole').hidden=false;
 setSpin(false);
}
$('#pick').onclick=pickFruit;
function pickFlower(){
 if(!extra?.flowerViews?.length)return;
 point=-1;flower=(flower+1)%extra.flowerViews.length;
 [az,el]=extra.flowerViews[flower].slice(4);
 dx=dy=0;zoom=1;
 $('#fruit').checked=true;$('#pick').textContent='Soi quả';
 $('#bloom').textContent=extra.flowerViews.length>1?'Hoa tiếp':'Soi hoa';$('#whole').hidden=false;
 $('#pick').setAttribute('aria-pressed','false');$('#bloom').setAttribute('aria-pressed','true');
 setSpin(false);
}
$('#bloom').onclick=pickFlower;
$('#whole').onclick=()=>resetCamera();
function framing(az,el){
 const ca=Math.cos(az),sa=Math.sin(az),ce=Math.cos(el),se=Math.sin(el);
 let l=Infinity,r=-Infinity,b=Infinity,t=-Infinity;
 for(let i=0;i<bounds.length;i+=3){
  const x=bounds[i],y=bounds[i+1],z=bounds[i+2];
  const u=x*ca-z*sa,v=y*ce-se*(x*sa+z*ca);
  if(u<l)l=u;if(u>r)r=u;if(v<b)b=v;if(v>t)t=v;
 }
 return [r-l,t-b,(l+r)*.5,(b+t)*.5];
}
let spin=false,az=-.055,el=.198,zoom=1,dx=0,dy=0;
let pending=0,last=0,active=null;
const cap=(x,a,b)=>Math.max(a,Math.min(b,x));
function paint(now){
 pending=0;
 if(!active)return;
 if(spin)az+=Math.min(.048,Math.max(0,(now-last)*.001))*.265;
 last=now;
 const width=canvas.clientWidth,height=canvas.clientHeight;
 if(!width||!height)return;
 const density=Math.min(devicePixelRatio||1,2,Math.sqrt(3500000/(width*height)));
 const w=Math.round(width*density),h=Math.round(height*density);
 if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
 const bottom=nav.offsetHeight+15;
 const [tw,th,cx,cy]=(point>=0||flower>=0)?target():framing(az,el);
 const scale=Math.min(width*(width<510?.82:.88)/tw,Math.max(1,height-bottom-48)*.908/th);
 const unit=scale*zoom;
 const hidden=[];
 for(const [box,names] of Object.entries({leaves:['Leaves','Petioles'],fruit:['Fruit','Calyx','Peduncle','Blossoms','Nuts'],base:['Roots'],grass:['Grass','Litter']}))
  if(!$('#'+box).checked)hidden.push(...names);
 active({az,el,zoom:unit/Math.min(width/20.1,height/16.8),y:0,
  dx:dx-cx*unit/width,
  dy:dy-cy*unit/height,offset:(bottom-48)*.5/height,hidden,pale:$('#bright').checked});
 if(spin)request();
}
function request(){if(!pending)pending=requestAnimationFrame(paint)}
function setSpin(flag){spin=flag;$('#auto').setAttribute('aria-pressed',spin);request()}
function resetCamera(){
 point=flower=-1;$('#pick').textContent='Soi quả';$('#whole').hidden=true;
 $('#bloom').textContent='Soi hoa';
 $('#pick').setAttribute('aria-pressed','false');$('#bloom').setAttribute('aria-pressed','false');
 zoom=1;dx=dy=0;az=-.055;el=.198;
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
   bounds=outline(buf);
   extra=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,new DataView(buf).getUint32(12,true)))).extras;
   // Open on the unobstructed coffee cluster and keep camera pairs together.
   if(sp===2 && extra.focus.length>1)for(const list of [extra.focus,extra.views])list.push(list.shift());
   active?.dispose();
   active=next;
   if(id!==nextId || (flower>=0 && nextLevel!==0))resetCamera();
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
 const fy=y==null?0:.5-(y-r.top)/h-(nav.offsetHeight+15-48)*.5/h;
 zoom=next;
 dx=cap(fx+(dx-fx)*ratio,-8,8);
 dy=cap(fy+(dy-fy)*ratio,-8,8);
 request();
}
$('#plus').onclick=()=>scale(1.22);
$('#minus').onclick=()=>scale(1/1.22);
$('#auto').onclick=()=>setSpin(!spin);
$('#reset').onclick=()=>resetCamera();


all('input').forEach(b=>b.onchange=()=>{if(!$('#fruit').checked&&(point>=0||flower>=0))resetCamera();request()});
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
  else{az-=(x-u)*5.6/Math.min(canvas.clientWidth,960);el=cap(el+(y-v)*.006,(point>=0||flower>=0)?-1.45:-.24,1.52)}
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
 else if(e.key==='ArrowUp')el=cap(el+.09,(point>=0||flower>=0)?-1.45:-.24,1.52);
 else if(e.key==='ArrowDown')el=cap(el-.09,(point>=0||flower>=0)?-1.45:-.24,1.52);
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
