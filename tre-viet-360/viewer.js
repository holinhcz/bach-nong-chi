'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const canvas=$('canvas'),statusBox=$('#status');
const variants=[["tre-lang","Tre làng","Lũy tre xanh, thân xòe quạt và măng non bên gốc.",6.08,13.65,12.75,-0.19],["tre-gai","Tre gai","Bụi thấp đan dày, gai móc mọc dọc các đốt dưới.",4.89,13.56,10.34,0.14],["tre-rung","Tre rừng","Thân cao xanh ngọc, dây leo và dương xỉ dưới tán.",7.7,13.34,16.1,0.14],["tre-ven-song","Tre ven sông","Ngọn cong vươn ra bờ nước, lá rủ trên ghềnh đá.",4.6,14.67,9.8,3.03],["tre-gia-kho","Tre già khô","Thân ngả màu mật, đốt gãy rỗng và lá khô.",4.62,10.1,9.86,-0.34]];
const key=new URLSearchParams(location.search).get('mon');
const id=Math.max(0,variants.findIndex(v=>v[0]===key));
const [slug,title]=variants[id];
document.title=title+' · Thư viện 3D';
const preview=$('#preview');
preview.src='../thu-vien-3d/anh/'+slug+'.webp?v=tre-1';
preview.alt=title;
$('#limbs').parentElement.lastChild.textContent=id===1?'Cành và gai':'Cành tre';
$('#base').parentElement.lastChild.textContent=id===3?'Rễ, cỏ và đá':'Rễ và cỏ';
if(id===4)$('#shoots').parentElement.lastChild.textContent='Bẹ tre';
for(const lod of [1,2]){
 const a=$('#lod'+lod),file=slug+'-lod'+lod+'.glb';
 a.download=file;
 a.href='../thu-vien-3d/tep/'+file+'?v=tre-1';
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
 const v=variants[id],root=view===1;
 let tw=root?6.7:v[4],th=root?4.56:v[5];
 const tilt=Math.abs(Math.sin(el));
 if(!root)th=Math.max(th,tilt*tw*.99+Math.cos(el)*v[5]*.37);
 const scale=Math.min(width*.89/tw,Math.max(1,height-97)*.91/th);
 const unit=scale*zoom,dist=root?0:v[6];
 const hidden=[];
 for(const [box,names] of Object.entries({leaves:['Leaves'],limbs:['Thorns','Branches'],shoots:['Shoots','Sheaths'],base:['Rocks','Grass','Roots']}))
  if(!$('#'+box).checked)hidden.push(...names);
 active({az,el,zoom:unit/Math.min(width/20.1,height/16.8),y:root?1.83:v[3],
  dx:dx+dist*Math.cos(az)*unit/width,
  dy:dy-dist*Math.sin(az)*Math.sin(el)*unit/height,offset:5/height,hidden,pale:$('#bright').checked});
 if(spin)request();
}
function request(){if(!pending)pending=requestAnimationFrame(paint)}
function setSpin(flag){spin=flag;$('#auto').setAttribute('aria-pressed',spin);request()}
function preset(j){
 view=j;zoom=1;dx=dy=0;az=[-.055,.13,-.54][j];el=[.17,.145,.86][j];
 setSpin(false);all('[data-view]').forEach((b,i)=>b.setAttribute('aria-pressed',j===i));request();
}
const qualities=all('[data-lod]'),drawers=new Map();
let seq=0,errTimer;
qualities.forEach((btn,i)=>btn.onclick=()=>loadTree(i));
async function loadTree(level=0){
 const change=++seq,initial=!active;
 clearTimeout(errTimer);
 if(!initial)statusBox.hidden=true;
 qualities.forEach((b,k)=>b.setAttribute('aria-busy',k===level));
 try{
  if(!canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false}))throw Error('WebGL2');
  if(!drawers.has(level)){
   const url=level?$('#lod'+level).href:'../thu-vien-3d/tep/'+slug+'.glb?v=tre-1';
   const res=await fetch(url);
   if(!res.ok)throw Error('GLB');
   const buf=await res.arrayBuffer();
   if(change!==seq)return;
   drawers.set(level,studio(canvas,buf));
  }
  active=drawers.get(level);
  qualities.forEach((b,k)=>{b.setAttribute('aria-pressed',level===k);b.removeAttribute('aria-busy')});
  $('#shoots').disabled=level!==0;
  $('#base').disabled=level===2;
  paint(performance.now());
  preview.hidden=statusBox.hidden=true;
  $('main').hidden=false;
  if(initial)preset(0);
 }catch(e){
  if(change!==seq)return;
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
loadTree();
