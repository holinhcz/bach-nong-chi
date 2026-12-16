'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const canvas=$('canvas'),statusBox=$('#status');
const variants=[
 ['da-lang','Đa làng','Tán rộng, thân xoắn',5.72,24,13.4,.76],
 ['da-ben','Đa bến nước','Thân nghiêng, tán vươn ngang',4.46,24.1,12.6,4.66],
 ['da-rung','Đa rừng','Thân vươn cao, rễ buông dài',7.22,20.6,16.6,-.38]
];
const key=new URLSearchParams(location.search).get('mon');
const id=Math.max(0,variants.findIndex(v=>v[0]===key));
const [slug,title]=variants[id];
const newest=9,angleKey=new URLSearchParams(location.search).get('goc');
const firstView=id===2&&angleKey==='day-leo'?4:angleKey==='la'?3:0;
if(id===2){
 document.body.dataset.ivy='';
 const b=document.createElement('button');
 b.type='button';b.dataset.view='';b.textContent='Soi dây leo';
 $('#view-controls').insertBefore(b,$('#auto'));
}
const leafFocus=[[1.725, 9.284, 5.533, 0.0, 0.95], [-4.155, 7.418, 5.527, 0.0, 0.95], [-3.979, 12.556, 2.388, 0.0, 0.68]];
let rev=newest,currentLevel=0,photoMode=false;
document.title=title+' · V'+rev;
const preview=$('#preview');
preview.src='https://raw.githubusercontent.com/holinhcz/bach-nong-chi/263e362d4a1e05d6805cc65c8cc61681d16fe501/cay-da-360/stills/'+slug+'-v7-cay.jpg';
preview.alt=title;
const nav=$('#tree-variants');
for(const [code,name] of variants){
 const button=document.createElement('button'),pic=document.createElement('img'),label=document.createElement('span');
 button.type='button';button.dataset.tree=code;button.setAttribute('aria-pressed',String(code===slug));
 pic.alt='';pic.src='https://raw.githubusercontent.com/holinhcz/bach-nong-chi/263e362d4a1e05d6805cc65c8cc61681d16fe501/thu-vien-3d/anh/'+code+'.webp?v=da-7';label.textContent=name;
 button.append(pic,label);nav.append(button);
 button.onclick=()=>{if(code!==slug){const u=new URL(location.href);u.searchParams.set('mon',code);location.replace(u.href)}};
}
let announced=false;
function announce(){if(!announced&&parent!==window){announced=true;parent.postMessage({type:'da-viet-picked',slug},location.origin)}}

const assetRev=id===2?'da-ivy-1':'da-8';
$('#full-glb').href='https://raw.githubusercontent.com/holinhcz/bach-nong-chi/263e362d4a1e05d6805cc65c8cc61681d16fe501/thu-vien-3d/tep/'+slug+'.glb?v='+assetRev;
$('#blend-file').href='https://raw.githubusercontent.com/holinhcz/bach-nong-chi/263e362d4a1e05d6805cc65c8cc61681d16fe501/thu-vien-3d/tep/'+slug+'.blend?v='+assetRev;
if(id===2)$('#model-label').textContent='Tải mô hình cập nhật lá dây leo';
$('#bank').parentElement.lastChild.textContent=['Cây dưới gốc','Đá và cỏ','Cây dưới gốc'][id];
if(id===2)$('#roots').parentElement.lastChild.textContent='Rễ và dây leo';
$('#cloth').hidden=id!==0;
if(id!==0)$('#cloth').parentElement.style.display='none';
for(const lod of [1,2]){
 const a=$('#lod'+lod),file=slug+'-lod'+lod+'.glb';
 a.download=file;
 a.href='https://raw.githubusercontent.com/holinhcz/bach-nong-chi/263e362d4a1e05d6805cc65c8cc61681d16fe501/thu-vien-3d/tep/'+file+'?v=da-7';
}
let view=0,spin=false,az=0,el=.17,zoom=1,dx=0,dy=0;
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
 const v=variants[id],root=view===1,ivyView=view===4,close=view===3&&rev>=9;
 let tw=ivyView?1.85:close?1.92:view===3?6.8:root?11.3:v[4],th=ivyView?2.5:close?2.1:view===3?4.8:root?(id===1?7.5:6.94):v[5];
 if(!root&&view!==3&&!ivyView){
  const top=Math.abs(Math.sin(el));
  th=Math.max(th,top*[21.1,21.6,18.5][id]+Math.cos(el)*[5,4,6.2][id]);
 }
 const controls=$('#view-controls');
 const margin=Math.max(60,height-controls.getBoundingClientRect().top+6);
 const scale=Math.min(width*.90/tw,Math.max(1,height-margin-10)*.90/th);
 const unit=scale*zoom,dist=(close||ivyView)?0:view===3?(id===1?3.8:0):root?(id===1?1.8:0):v[6];
 const hidden=[];
 for(const [box,names] of Object.entries({leaves:['Leaves','Twigs'],roots:['Air','Ivy'],bank:['Bank','Herbs'],cloth:['Silk']}))
  if(!$('#'+box).checked)hidden.push(...names);
 active({az,el,focus:ivyView?[.86,4.74,4.60]:close?leafFocus[id].slice(0,3):null,close,zoom:unit/Math.min(width/20.1,height/16.8),y:view===3?[9.52,7.95,11.9][id]:root?[2.32,1.78,2.5][id]:v[3],
  dx:dx+dist*Math.cos(az)*unit/width,
  dy:dy-dist*Math.sin(az)*Math.sin(el)*unit/height,offset:margin*.40/height,hidden,pale:$('#bright').checked});
 if(spin)request();
}
function request(){if(!pending)pending=requestAnimationFrame(paint)}
function setSpin(flag){spin=flag;$('#auto').setAttribute('aria-pressed',spin);request()}
function preset(j){
 view=j;zoom=1;dx=dy=0;az=[0,-.145,-.54,-.09][j];el=[.17,.145,.86,.39][j];
 if(j===3&&rev>=9){az=leafFocus[id][3];el=leafFocus[id][4]}
 if(j===4){az=-.23;el=-.07;$('#roots').checked=true}
 setSpin(false);all('[data-view]').forEach((b,i)=>b.setAttribute('aria-pressed',j===i));if(photoMode){if(j!==0&&currentLevel!==0){currentLevel=0;reflect()};showPhoto();return}if((j===3||j===4)&&currentLevel){loadTree(0,rev);return}request();
}
const qualities=all('[data-lod]'),drawers=new Map();
let seq=0,errTimer;
qualities.forEach((btn,i)=>btn.onclick=()=>loadTree(i));
function reflect(){
 $('#compare').setAttribute('aria-pressed',String(rev===newest));
 $('#compare').textContent='V'+rev;
 qualities.forEach((b,k)=>{b.setAttribute('aria-pressed',currentLevel===k);b.removeAttribute('aria-busy')});
}
function showPhoto(){
 if(view===4){
  preview.src='https://raw.githubusercontent.com/holinhcz/bach-nong-chi/263e362d4a1e05d6805cc65c8cc61681d16fe501/cay-da-360/stills/da-rung-ivy-'+(rev===9?'new':'old')+'.jpg';preview.alt='Soi dây leo · Đa rừng';preview.hidden=false;return;
 }
 const angle=currentLevel?'lod'+currentLevel:({1:'re',3:'la'}[view]??'cay');
 const photoRev=rev<8?rev:(angle==='la'?rev:7);
 preview.src='https://raw.githubusercontent.com/holinhcz/bach-nong-chi/263e362d4a1e05d6805cc65c8cc61681d16fe501/cay-da-360/stills/'+slug+'-v'+photoRev+'-'+angle+'.jpg';
 preview.alt=title+' · V'+photoRev+' · '+({re:'Cận gốc',la:'Cận lá',cay:'Toàn cây',lod1:'Tầm trung',lod2:'Tầm xa'}[angle]);
 preview.hidden=false;
}
function enterPhotoMode(){
 photoMode=true;document.body.dataset.photo='';canvas.hidden=true;
 $('main').hidden=false;$('#status').hidden=true;$('#photo-notice').hidden=false;
 for(const k of ['auto','plus','minus','reset'])$('#'+k).hidden=true;
 all('[data-view]')[2].hidden=true;
 $('#settings').querySelectorAll('label').forEach(el=>el.hidden=true);
 reflect();preset(firstView);announce();
}
$('#compare').onclick=()=>loadTree(currentLevel,rev===9?8:rev===8?7:rev===7?6:9);
async function loadTree(level=0,version=rev){
 if(photoMode){rev=version;currentLevel=level;if(level)preset(0);reflect();showPhoto();return}

 const change=++seq,initial=!active,reframe=rev!==version&&view===3;
 clearTimeout(errTimer);
 if(!initial)statusBox.hidden=true;
 qualities.forEach((b,k)=>b.setAttribute('aria-busy',k===level));
 try{
  if(!canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false}))throw Error('WebGL2');
  const cache=version+":"+level;
  if(!drawers.has(cache)){
   const ivyNew=id===2&&version===9&&!level;
   const oldForest=id===2&&version===8&&!level;
   const versionDir=oldForest?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/dc90d7a4b239a2e588dc2bfc4ed8761a5f4f2839/thu-vien-3d/tep/':version===6?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/263e362d4a1e05d6805cc65c8cc61681d16fe501/cay-da-360/v6/':version===7&&!level?"https://raw.githubusercontent.com/holinhcz/bach-nong-chi/fa2a4c41c5799e153b4c03c3727dae79137c4808/thu-vien-3d/tep/":'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/263e362d4a1e05d6805cc65c8cc61681d16fe501/thu-vien-3d/tep/';
   const url=versionDir+slug+(level?'-lod'+level:'')+'.glb?v='+(ivyNew?assetRev:'da-'+(version>=8?(level?7:8):version));
   const res=await fetch(url);
   if(!res.ok)throw Error('GLB');
   const buf=await res.arrayBuffer();
   if(change!==seq)return;
   const maps=await Promise.all(['Wood','Leaves','Ivy'].map(n=>daSurface(buf,n)));
   try{if(change!==seq)return;drawers.set(cache,studio(canvas,buf,...maps,version));}
   finally{maps.forEach(m=>m?.close())}
  }
  active=drawers.get(cache);
  drawers.delete(cache);drawers.set(cache,active);
  if(drawers.size>2){const stale=drawers.keys().next().value;drawers.get(stale)?.dispose();drawers.delete(stale);}
  rev=version;currentLevel=level;reflect();
  $('#roots').disabled=level===2;
  $('#bank').disabled=level===2&&id!==1;
  $('main').hidden=false;
  paint(performance.now());
  preview.hidden=statusBox.hidden=true;
  announce();
  if(initial)preset(firstView);else if(reframe)preset(3);
 }catch(e){
  if(change!==seq)return;
  if(e.message==='WebGL2'){enterPhotoMode();return}
  qualities.forEach(b=>b.removeAttribute('aria-busy'));
  if(!initial){
   statusBox.textContent='Chưa tải được mức chi tiết này. Chọn lại LOD để thử lại.';
   statusBox.hidden=false;
   errTimer=setTimeout(()=>statusBox.hidden=true,3200);
   return;
  }
  active=null;
  preview.hidden=statusBox.hidden=false;
  $('main').hidden=true;
  statusBox.textContent=e.message==='WebGL2'?'Ảnh xem trước. Cần WebGL 2 để xoay cây.':'Chưa tải được mô hình 3D.';
  const retry=document.createElement('button');
  retry.textContent='Thử lại';
  retry.onclick=()=>location.reload();
  statusBox.append(retry);
 }
}
const tray=$('#settings');
function openTray(flag){tray.hidden=!flag;$('#layers').setAttribute('aria-expanded',flag)}
$('#layers').onclick=()=>openTray(tray.hidden);
document.addEventListener('pointerdown',e=>{if(!tray.contains(e.target)&&!$('#layers').contains(e.target))openTray(false)});
function scale(f){zoom=cap(zoom*f,.43,4.8);request()}
$('#plus').onclick=()=>scale(1.22);
$('#minus').onclick=()=>scale(1/1.22);
$('#auto').onclick=()=>setSpin(!spin);
$('#reset').onclick=()=>preset(0);

all('[data-view]').forEach((b,i)=>b.onclick=()=>preset(i));
all('input').forEach(b=>b.onchange=()=>{request()});
const pointers=new Map();
function fingers(){
 const [[x,y],[u,v]]=[...pointers.values()];
 return [(x+u)/2,(y+v)/2,Math.hypot(x-u,y-v)];
}
function pan(x,y){
 dx=cap(dx+x/canvas.clientWidth,-1.65,1.65);
 dy=cap(dy-y/canvas.clientHeight,-1.65,1.65);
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
  if(old[2]>4&&p[2]>4)scale(p[2]/old[2]);
 }else if(pointers.size===1){
  if(e.shiftKey||e.buttons===2)pan(x-u,y-v);
  else{az-=(x-u)*5.6/Math.min(canvas.clientWidth,960);el=cap(el+(y-v)*.006,-.24,1.52)}
 }
 request();
};
canvas.onpointercancel=canvas.onpointerup=canvas.onlostpointercapture=e=>pointers.delete(e.pointerId);
canvas.ondblclick=()=>preset(0);
canvas.oncontextmenu=e=>e.preventDefault();
canvas.addEventListener('wheel',e=>{e.preventDefault();scale(Math.exp(-cap(e.deltaY*(e.deltaMode?15:1),-180,180)*.0013))},{passive:false});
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
 else if(e.key==='0')preset(0);
 else if(['1','2','3'].includes(e.key))preset(+e.key-1);
 else return;
 e.preventDefault();request()
});
window.addEventListener('resize',request);
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();drawers.clear();seq++;active=null;preview.hidden=false;statusBox.hidden=false;statusBox.textContent='Đang khôi phục đồ họa…'});
canvas.addEventListener('webglcontextrestored',()=>loadTree());
loadTree(firstView>=3?0:1);
