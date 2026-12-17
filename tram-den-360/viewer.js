'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const canvas=$('canvas'),statusBox=$('#status');
const variants=[["tram-than-thang", "Thân thẳng", "Thân cao, gọn, tán bầu vươn lên giữa rừng."], ["tram-tan-rong", "Tán rộng", "Thân phân cành thấp, tán tròn xòe ngang trên khoảng đất thoáng."], ["tram-don-sang", "Đón sáng", "Thân cong nghiêng, tán vươn theo ánh sáng, rễ dài về phía đối diện."]];
const key=new URLSearchParams(location.search).get('mon');
let id=Math.max(0,variants.findIndex(v=>v[0]===key)),level=Number(new URLSearchParams(location.search).get('lod'))||0;
if(![0,1,2].includes(level))level=0;
$('#release').hidden=window.parent!==window;
const preview=$('#preview');
const nav=$('#variants');
const asset=(slug,lod)=>(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+slug+(lod?'-lod'+lod:'')+'.glb?v=tram-3';
const thumb=slug=>'../thu-vien-3d/anh/'+slug+'.webp?v=tram-3';
const picks=variants.map(([slug,title,desc],i)=>{
 const btn=document.createElement('button'),pic=document.createElement('img'),name=document.createElement('span');
 btn.dataset.tree=slug;btn.type='button';btn.title=desc;btn.setAttribute('aria-label',title);
 pic.alt='';pic.src=thumb(slug);name.textContent=title;
 btn.append(pic,name);nav.append(btn);
 btn.onclick=()=>loadTree(undefined,i);
 return btn;
});
function reflectSelection(){
 $('#blossoms').closest('label').hidden=!studies.flowerStudy;
 $('#blade').disabled=$('#leafStudy').disabled=!studies.leafStudy;
 $('#flowerStudy').disabled=!studies.flowerStudy;
 $('#fruitStudy').disabled=!fruitPoint;
 $('#flowerStudy').hidden=variants[id][0]==='sao-non';
 $('#fruitStudy').hidden=variants[id][0]==='sao-non';
 const [slug,title]=variants[id];
 document.title=title+' · Trám đen tầm trung V3';
 preview.src=thumb(slug);
 preview.alt=title;
 $('#base').disabled=level===2;
 $('#pod').disabled=$('#fruit').disabled=level===2;
 $('#grass').disabled=level===2;
 picks.forEach((btn,i)=>btn.setAttribute('aria-pressed',id===i));
 const android=location.hostname==='holinhcz.github.io'&&(/Android/i.test(navigator.userAgent)||navigator.userAgentData?.platform==='Android');
 for(const [id,ext] of [['near-file','glb'],['blend-file','blend']]){
  const a=document.getElementById(id);if(!a)continue;
  const file=slug+'.'+ext,cache='?v=tram-3';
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
 if(parent!==window)parent.postMessage({type:'tram-den-picked',slug},location.origin);
}
// Track the projected outline of the tree, including asymmetric crowns.
let studies={},ranges=null;
function outline(buffer){
 const bytes=new DataView(buffer),len=bytes.getUint32(12,true);
 const model=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,len)));
 const points=[];
 studies=model.extras;
 fruitPoint=null;
 for(const mesh of model.meshes){
  const a=model.accessors[mesh.primitives[0].attributes.POSITION];
  const block=model.bufferViews[a.bufferView];
  const v=new Float32Array(buffer,28+len+block.byteOffset,a.count*3);
  if(mesh.name==='Leaves'){
   let front=-Infinity;
   for(let i=0;i<v.length;i+=3)if(v[i+2]>front){
    front=v[i+2];leafPoint=[v[i],v[i+1],front];
   }
  }
  if(mesh.name==='Fruit'){
   let best=-Infinity;
   for(let i=0;i<v.length;i+=3){
    const score=v[i+2]-.28*v[i+1];
    if(score>best){
     best=score;
     fruitPoint=[v[i],v[i+1]+.068,v[i+2]];
    }
   }
  }
  const stride=3*Math.max(1,Math.floor(a.count/4600));
  for(let j=0;j<v.length;j+=stride)points.push(v[j],v[j+1],v[j+2]);
 }
 return new Float32Array(points);
}
let bounds,fruitPoint,leafPoint,focus=null;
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
let spin=false,az=-.055,el=.13,zoom=1,dx=0,dy=0;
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
 for(const [box,names] of Object.entries({leaves:['Leaves','Petioles'],blossoms:['Blossoms'],fruit:['Fruit'],base:['Roots'],grass:['Grass','Litter']}))
  if(!$('#'+box).checked)hidden.push(...names);
 active({az,el,ranges,breeze:ranges?0:$("#wind").checked?now*.001:0,zoom:unit/Math.min(width/20.1,height/16.8),y:0,
  dx:dx-cx*unit/width,
  dy:dy-cy*unit/height,offset:(bottom-48)*.5/height,hidden,pale:$('#bright').checked});
 if(spin||(!ranges&&$("#wind").checked))request();
}
function request(){if(!pending)pending=requestAnimationFrame(paint)}
function setSpin(flag){spin=flag;$('#auto').setAttribute('aria-pressed',spin);request()}
function resetCamera(){
 ranges=null;
 for(const b of all('#study button'))b.setAttribute('aria-pressed',b.id==='exitStudy');
 focus=null;zoom=1;dx=dy=0;az=-.055;el=.13;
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
 if(!active)statusBox.textContent='Đang tải cây trám đen…';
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
   let next;
   try{
    if(change!==seq)return;
    next=studio(canvas,buf,bitmap);
   }finally{bitmap.close?.()}
   bounds=outline(buf);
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
  requestedLevel=level;
  requestedId=id;
  statusBox.hidden=false;
  statusBox.textContent=e.message==='WebGL2'?'Cần WebGL 2 để xoay cây.':'Chưa mở được mẫu trám đen này.';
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
$('#foot').onclick=()=>detail([0,.52,0,3.4],.31,.2);
$('#fork').onclick=()=>detail([[.1,4.25,0,3.7],[0,2.69,0,3.5],[1.36,3.82,0,3.8]][id],-.11,.09);
$('#blade').onclick=()=>$('#leafStudy').click();
$('#pod').onclick=()=>{
 if(!fruitPoint)return;
 $('#fruit').checked=true;
 detail([...fruitPoint,.52],0,-.28);
};
$('#whole').onclick=()=>{resetCamera();openTray(false)};


all('input').forEach(b=>b.onchange=()=>{
 if(ranges&&['leaves','blossoms'].includes(b.id))resetCamera();
 request()
});
function selectStudy(key){
 const target=studies[key];
 if(key==='fruitStudy'){
  if(!fruitPoint)return;
  $('#fruit').checked=true;
  if($('#pod'))$('#pod').click();else detail(fruitPoint,0,-.18);
 }else{
  if(!target)return;
  $(key==='leafStudy'?'#leaves':'#blossoms').checked=true;
  detail(target.point,target.az,target.el);
  ranges=target.ranges;
 }
 for(const b of all('#study button'))b.setAttribute('aria-pressed',b.id===key);
 request();
}
for(const k of ['leafStudy','flowerStudy','fruitStudy'])$('#'+k).onclick=()=>selectStudy(k);
$('#exitStudy').onclick=()=>resetCamera();
bindTreeZip($('#bundle'),variants,asset,'tram-den-V3');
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
  else{az-=(x-u)*5.6/Math.min(canvas.clientWidth,960);el=cap(el+(y-v)*.006,-1.03,1.52)}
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
 else if(e.key==='ArrowUp')el=cap(el+.09,-1.03,1.52);
 else if(e.key==='ArrowDown')el=cap(el-.09,-1.03,1.52);
 else if(e.key==='+'||e.key==='=')scale(1.17);
 else if(e.key==='-')scale(1/1.17);
 else if(e.key===' ')setSpin(!spin);
 else if(e.key==='0')resetCamera();
 else if(/^[1-3]$/.test(e.key))loadTree(undefined,Number(e.key)-1);
 else return;
 e.preventDefault();request()
});
window.addEventListener('resize',request);
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();controller?.abort();seq++;active=null;preview.hidden=false;statusBox.hidden=false;statusBox.textContent='Đang khôi phục đồ họa…'});
canvas.addEventListener('webglcontextrestored',()=>loadTree());
preview.src=thumb(variants[id][0]);
loadTree();
