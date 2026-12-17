'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const canvas=$('canvas'),statusBox=$('#status');
const variants=[["nam-rung-mu-do", "Mũ đỏ", "Mũ đỏ san hô, phiến màu kem, cuống trắng ngà và hai mũ non."], ["nam-rung-chuong-nau", "Chuông nâu", "Cụm chín nấm nhỏ, mũ xếp nếp dọc trên cuống mảnh."], ["nam-rung-pheu-vang", "Phễu vàng", "Miệng phễu uốn lượn, nếp vàng chạy dọc xuống cuống."], ["nam-rung-o-vay", "Ô vảy", "Mũ ô rộng có vảy nâu và vòng cuống rủ."], ["nam-rung-mu-tim", "Mũ tím", "Năm mũ tím non và già với các phiến thưa bên dưới."], ["nam-rung-tai-nau", "Tai nâu", "Các tai nâu đỏ cuộn mép, lòng có nếp gấp sâu."], ["nam-rung-van-chi", "Vân chi", "Mũ quạt mỏng xếp tầng với dải vân đồng tâm và mép sáng."], ["nam-rung-so-xam", "Sò xám", "Mũ xám ngà mọc thành cụm, phiến tỏa về phía cuống lệch."], ["nam-rung-son-do", "Sơn đỏ", "Mũ nâu đỏ bóng, rìa vàng nhạt và cuống sẫm màu."]];
const key=new URLSearchParams(location.search).get('mon');
let id=Math.max(0,variants.findIndex(v=>v[0]===key)),level=Number(new URLSearchParams(location.search).get('lod'))||0;
if(![0,1,2].includes(level))level=0;
$('#release').hidden=window.parent!==window;
const preview=$('#preview');
const nav=$('#variants');
const asset=(slug,lod)=>(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+slug+(lod?'-lod'+lod:'')+'.glb?v=nam-2';
const thumb=slug=>'../thu-vien-3d/anh/'+slug+'.webp?v=nam-2';
const picks=variants.map(([slug,title,desc],i)=>{
 const btn=document.createElement('button'),pic=document.createElement('img'),name=document.createElement('span');
 btn.dataset.tree=slug;btn.type='button';btn.title=desc;btn.setAttribute('aria-label',title);
 pic.alt='';pic.src=thumb(slug);name.textContent=title;
 btn.append(pic,name);nav.append(btn);
 btn.onclick=()=>loadTree(undefined,i);
 return btn;
});
function reflectSelection(){
 const [slug,title]=variants[id];
 document.title=title+' · Nấm rừng V2';
 preview.src=thumb(slug);
 preview.alt=title;
 const wood=id>=5;
 picks.forEach((b,i)=>b.hidden=(i>=5)!==wood);
 nav.style.setProperty('--count',wood?4:5);
 nav.style.setProperty('--panel',wood?'530px':'660px');
 $('#switch').hidden=parent!==window;
 $('#switch').textContent=wood?'Xem nấm mọc trên đất':'Xem nấm bám gỗ';
 picks.forEach((btn,i)=>btn.setAttribute('aria-pressed',id===i));
 const android=location.hostname==='holinhcz.github.io'&&(/Android/i.test(navigator.userAgent)||navigator.userAgentData?.platform==='Android');
 for(const [id,ext] of [['near-file','glb'],['blend-file','blend']]){
  const a=document.getElementById(id);if(!a)continue;
  const file=slug+'.'+ext,cache='?v=nam-2';
  a.href=(android||location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/thu-vien-3d/tep/':'../thu-vien-3d/tep/')+file+cache;
  if(android)a.removeAttribute('download');else a.download=file;
 }
 for(const lod of [1,2]){
  const a=$('#lod'+lod);
  a.download=slug+'-lod'+lod+'.glb';a.href=asset(slug,lod);
 }
 const url=new URL(location.href);
 if(url.searchParams.get('mon')!==slug||Number(url.searchParams.get('lod'))!==level){
  if(level)url.searchParams.set('lod',level);else url.searchParams.delete('lod');
  url.searchParams.set('mon',slug);
  history.replaceState(null,'',url);
 }
 if(parent!==window)parent.postMessage({type:wood?'nam-go-picked':'nam-dat-picked',slug},location.origin);
}
// Fit the projected outline to the current camera.
function outline(buffer){
 const bytes=new DataView(buffer),len=bytes.getUint32(12,true);
 const model=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,len)));
 const points=[];
 pointsOfInterest=model.extras.focus;
 for(const mesh of model.meshes){
  const a=model.accessors[mesh.primitives[0].attributes.POSITION];
  const block=model.bufferViews[a.bufferView];
  const v=new Float32Array(buffer,28+len+block.byteOffset,a.count*3);
  const stride=3*Math.max(1,Math.floor(a.count/4600));
  for(let j=0;j<v.length;j+=stride)points.push(v[j],v[j+1],v[j+2]);
 }
 return new Float32Array(points);
}
let bounds,pointsOfInterest,focus=null;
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
const lowViews=[-.77,-1.18,-.64,-.58,-.71,-.88,-.74,-.72,-.69];
const poses=[[-.25,.33],[.28,.28],[-.25,.54],[-.33,.25],[.20,.39],[.35,.81],[-.34,.69],[.32,.56],[-.38,.57]];
let spin=false,az=poses[id][0],el=poses[id][1],zoom=1,dx=0,dy=0;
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
 let [tw,th,cx,cy]=framing(az,el);
 if(focus){
  const [x,y,z,span]=focus;
  cx=x*Math.cos(az)-z*Math.sin(az);
  cy=y*Math.cos(el)-Math.sin(el)*(x*Math.sin(az)+z*Math.cos(az));
  tw=th=span;
 }
 const scale=Math.min(width*(width<510?.82:.88)/tw,Math.max(1,height-bottom-48)*.908/th);
 const unit=scale*zoom;
 const hidden=[];
 if(!$('#base').checked||focus===pointsOfInterest.gill)hidden.push('Humus','Bark','Heartwood','Moss','Litter');
 if(!$('#decor').checked)hidden.push('Moss','Litter');
 active({az,el,single:focus===pointsOfInterest.gill,zoom:unit/Math.min(width/20.1,height/16.8),y:0,
  dx:dx-cx*unit/width,
  dy:dy-cy*unit/height,offset:(bottom-48)*.5/height,hidden,pale:$('#bright').checked});
 if(spin)request();
}
function request(){if(!pending)pending=requestAnimationFrame(paint)}
function setSpin(flag){spin=flag;$('#auto').setAttribute('aria-pressed',spin);request()}
function resetCamera(){
 focus=null;zoom=1;dx=dy=0;[az,el]=poses[id];
 setSpin(false);
}
const qualities=all('[data-lod]');
let seq=0,errTimer,controller;
// Keep both selections while the previous GLB is still on screen.
let requestedLevel=level,requestedId=id;
qualities.forEach((btn,i)=>btn.onclick=()=>loadTree(i));
async function loadTree(nextLevel=requestedLevel,nextId=requestedId){
 requestedLevel=nextLevel;
 requestedId=nextId;
 const change=++seq;
 controller?.abort();
 controller=new AbortController();
 clearTimeout(errTimer);
 if(!active)statusBox.textContent='Đang tải nấm rừng…';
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
   const next=studio(canvas,buf);
   bounds=outline(buf);
   active?.dispose();
   active=next;
   const reset=id!==nextId||focus;
   id=nextId;level=nextLevel;
   if(reset)resetCamera();
   $('main').hidden=false;
   reflectSelection();
   qualities.forEach((b,k)=>b.setAttribute('aria-pressed',level===k));
   preview.hidden=statusBox.hidden=true;
   request();
  }
 }catch(e){
  if(change!==seq)return;
  requestedLevel=level;
  requestedId=id;
  statusBox.hidden=false;
  statusBox.textContent=e.message==='WebGL2'?'Cần WebGL 2 để xoay nấm.':'Chưa mở được mẫu nấm rừng này.';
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
const panLimit=value=>cap(value,-24,24);
function scale(f,x,y){
 const w=canvas.clientWidth,h=canvas.clientHeight;
 const next=cap(zoom*f,.43,55),ratio=next/zoom;
 const r=canvas.getBoundingClientRect();
 const fx=x==null?0:(x-r.left)/w-.5;
 const fy=y==null?0:.5-(y-r.top)/h-(nav.offsetHeight+15-48)*.5/h;
 zoom=next;
 dx=panLimit(fx+(dx-fx)*ratio);
 dy=panLimit(fy+(dy-fy)*ratio);
 request();
}
$('#plus').onclick=()=>scale(1.22);
$('#minus').onclick=()=>scale(1/1.22);
$('#auto').onclick=()=>setSpin(!spin);
$('#reset').onclick=()=>resetCamera();
function detail(point,angle,elevation){
 resetCamera();
 focus=point;az=angle;el=elevation;
 openTray(false);
}
$('#cap').onclick=()=>detail(pointsOfInterest.cap,poses[id][0],1.13);
$('#under').onclick=()=>detail(pointsOfInterest.gill,poses[id][0],lowViews[id]);
$('#foot').onclick=()=>detail(pointsOfInterest.base,0,.11);
$('#whole').onclick=()=>{resetCamera();openTray(false)};
$('#switch').onclick=()=>{openTray(false);loadTree(level,id<5?5:0)};
all('input').forEach(b=>b.onchange=()=>{
 if(focus===pointsOfInterest.gill)resetCamera();
 request();
});
const pointers=new Map();
function fingers(){
 const [[x,y],[u,v]]=[...pointers.values()];
 return [(x+u)/2,(y+v)/2,Math.hypot(x-u,y-v)];
}
function pan(x,y){
 dx=panLimit(dx+x/canvas.clientWidth);
 dy=panLimit(dy-y/canvas.clientHeight);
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
  else{az-=(x-u)*5.6/Math.min(canvas.clientWidth,960);el=cap(el+(y-v)*.006,-1.47,Math.PI/2)}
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
 else if(e.key==='ArrowUp')el=cap(el+.09,-1.47,Math.PI/2);
 else if(e.key==='ArrowDown')el=cap(el-.09,-1.47,Math.PI/2);
 else if(e.key==='+'||e.key==='=')scale(1.17);
 else if(e.key==='-')scale(1/1.17);
 else if(e.key===' ')setSpin(!spin);
 else if(e.key==='0')resetCamera();
 else if(/^[1-5]$/.test(e.key)){const i=Number(e.key)-1+(id>=5?5:0);if(i<9)loadTree(undefined,i)}
 else return;
 e.preventDefault();request()
});
window.addEventListener('resize',request);
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();controller?.abort();seq++;active=null;preview.hidden=false;statusBox.hidden=false;statusBox.textContent='Đang khôi phục đồ họa…'});
canvas.addEventListener('webglcontextrestored',()=>loadTree());
preview.src=thumb(variants[id][0]);
loadTree();
