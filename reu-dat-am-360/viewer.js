'use strict';
const $=s=>document.querySelector(s);
const canvas=$('canvas'),nav=$('nav'),message=$('#status');
const buttons=[...nav.children];
// Target in metres, horizontal span, azimuth and elevation.
const views=[
 [0,.013,.014,.246,.03,.47],
 [-.077,.013,-.008,.102,-.37,.47],
 [.0475,.007,.045,.111,.15,.75],
 [-.0385,.012,.045,.088,-.36,.94],
 [.072,.016,-.01,.107,.38,.56],
 [0,.022,-.012,.103,.04,.28],
 [0,.015,-.014,.462,0,Math.PI/2],
 [0,.018,-.014,.571,-.55,.61]
];
let active=null,index=0,spin=false,pending=0,last=0,az=0,el=0,zoom=1,dx=0,dy=0;
const cap=(x,a,b)=>Math.max(a,Math.min(b,x));
function paint(now){
 pending=0;
 if(!active||!$('#original').hidden)return;
 if(spin)az+=Math.min(.05,(now-last)*.001)*.25;
 last=now;
 const width=canvas.clientWidth,height=canvas.clientHeight;
 if(!width||!height)return;
 const d=Math.min(devicePixelRatio||1,2,Math.sqrt(3100000/(width*height)));
 const w=Math.round(width*d),h=Math.round(height*d);
 if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
 const [x,y,z,span]=views[index];
 const cx=x*Math.cos(az)-z*Math.sin(az);
 const cy=y*Math.cos(el)-Math.sin(el)*(x*Math.sin(az)+z*Math.cos(az));
 const bottom=nav.offsetHeight+15;
 const scale=Math.min(width,(height-bottom-48)/(index===0?.53:index===7?.72:.86))/span*zoom;
 active({az,el,zoom:scale/Math.min(width/20.1,height/16.8),y:0,
  dx:dx-cx*scale/width,dy:dy-cy*scale/height,offset:(bottom-48)*.5/height,pale:false});
 if(spin)request();
}
function request(){if(!pending)pending=requestAnimationFrame(paint)}
function setSpin(on){spin=on;$('#auto').setAttribute('aria-pressed',spin);request()}
function choose(i){
 index=i;zoom=1;dx=dy=0;az=views[i][4];el=views[i][5];setSpin(false);
 buttons.forEach((b,j)=>b.setAttribute('aria-pressed',j===i));
}
buttons.forEach((b,i)=>b.onclick=()=>choose(i));
function resetCamera(){choose(0)}
let still=false;
function photo(enable){
 still=enable;
 $('#photo').setAttribute('aria-pressed',enable);
 $('#model').setAttribute('aria-pressed',!enable);
 $('#original').hidden=!enable&&!!active;
 nav.hidden=$('aside').hidden=enable||!active;
 message.hidden=enable||!!active;
 setSpin(false);
}
$('#photo').onclick=()=>photo(true);
$('#model').onclick=()=>{photo(false);if(!active&&!loading)load()};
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
  else{az-=(x-u)*5.6/Math.min(canvas.clientWidth,960);el=cap(el+(y-v)*.006,.025,Math.PI/2)}
 }
 request();
};
canvas.onpointercancel=canvas.onpointerup=canvas.onlostpointercapture=e=>pointers.delete(e.pointerId);
canvas.ondblclick=()=>resetCamera();
canvas.oncontextmenu=e=>e.preventDefault();
canvas.addEventListener('wheel',e=>{e.preventDefault();scale(Math.exp(-cap(e.deltaY*(e.deltaMode?15:1),-180,180)*.0013),e.clientX,e.clientY)},{passive:false});
window.addEventListener('keydown',e=>{
 if(e.key==='Escape')photo(false);
 if(e.target.matches('button,input,a'))return;
 if(e.key==='ArrowRight')az+=.12;
 else if(e.key==='ArrowLeft')az-=.12;
 else if(e.key==='ArrowUp')el=cap(el+.09,.025,Math.PI/2);
 else if(e.key==='ArrowDown')el=cap(el-.09,.025,Math.PI/2);
 else if(e.key==='+'||e.key==='=')scale(1.17);
 else if(e.key==='-')scale(1/1.17);
 else if(e.key===' ')setSpin(!spin);
 else if(e.key==='0')resetCamera();
 else if(/^[1-5]$/.test(e.key))choose(Number(e.key));
 else return;
 e.preventDefault();request()
});
let loading=false;
async function load(){
 loading=true;
 message.textContent='Đang tải cảnh 3D…';
 try{
  const response=await fetch((location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/reu-dat-am.glb?v=dat-am-1');
  if(!response.ok)throw Error('GLB');
  active=studio(canvas,await response.arrayBuffer());
  resetCamera();
 }catch(err){
  message.textContent='Chưa mở được cảnh 3D. Kiểm tra WebGL 2 rồi nhấn Xoay 3D để thử lại.';
  console.error(err);
 }finally{loading=false;photo(still)}
}
window.addEventListener('resize',request);
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();active=null;photo(still)});
canvas.addEventListener('webglcontextrestored',load);
load();
