'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const canvas=$('canvas'),statusBox=$('#status');
const key=new URLSearchParams(location.search).get('mon')||'dc-01-1';
const typeIndex=types.findIndex((_,i)=>key.startsWith('dc-'+String(i+1).padStart(2,'0')+'-'));
const type=Math.max(0,typeIndex),family='dc-'+String(type+1).padStart(2,'0');
const [name,forms,zone]=types[type];
const variants=forms.map((form,j)=>[family+'-'+(j+1),form,name+' · '+form]);
let id=Math.max(0,variants.findIndex(v=>v[0]===key));
const preview=$('#preview'),nav=$('#variants');
const version=slug=>Number(slug.split('-')[1])>=49?'dc4':'dc2';
nav.style.setProperty('--cols',variants.length);
nav.style.setProperty('--wide',Math.min(910,variants.length*154)+'px');
nav.classList.toggle('many',variants.length>5);
// The V4 binaries stay in Git. Local builds read their own working tree.
const rockFiles=slug=>location.hostname==='holinhcz.github.io'&&version(slug)==='dc4'
 ? 'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/cda86b65203208205b1188baa119b06941f93036/thu-vien-3d/tep/' : (location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/';
const asset=slug=>rockFiles(slug)+slug+'.glb?v='+version(slug);
const thumb=slug=>'../thu-vien-3d/anh/'+slug+'.webp?v='+version(slug);
const picks=variants.map(([slug,title,desc],i)=>{
 const btn=document.createElement('button'),pic=document.createElement('img'),name=document.createElement('span');
 btn.dataset.model=slug;btn.type='button';btn.title=desc;btn.setAttribute('aria-label',title);
 pic.alt='';pic.src=thumb(slug);name.textContent=title;
 btn.append(pic,name);nav.append(btn);
 btn.onclick=()=>loadModel(i);
 return btn;
});
function reflectSelection(){
 const [slug,title]=variants[id];
 document.title=name+' · '+title+' — Đá & Địa chất';
 $('#label').textContent=name;
 const small=Math.max(...dimensions)<1;
 $('#size').textContent=zone+' · '+dimensions.map(v=>(small?v*100:v).toLocaleString('vi-VN',{maximumFractionDigits:2})).join(' × ')+(small?' cm':' m');
 preview.src=thumb(slug);
 picks.forEach((b,i)=>b.setAttribute('aria-pressed',id===i));
 nav.scrollLeft=picks[id].offsetLeft-(nav.clientWidth-picks[id].clientWidth)*.5;
 const android=location.hostname==='holinhcz.github.io'&&(/Android/i.test(navigator.userAgent)||navigator.userAgentData?.platform==='Android');
 for(const [id,ext] of [['near-file','glb'],['blend-file','blend']]){
  const a=document.getElementById(id);if(!a)continue;
  const file=slug+'.'+ext,cache='?v='+version(slug);
  a.href=version(slug)==='dc4'?rockFiles(slug)+file+cache:(android||location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/thu-vien-3d/tep/':'../thu-vien-3d/tep/')+file+cache;
  if(android)a.removeAttribute('download');else a.download=file;
 }
 const url=new URL(location.href);
 url.searchParams.set('mon',slug);
 history.replaceState(null,'',url);
 if(parent!==window)parent.postMessage({type:family+'-picked',slug},location.origin);
}
// Normalise only the local display buffer. Downloads remain in metres.
let dimensions,bounds;
function prepare(buffer){
 const len=new DataView(buffer).getUint32(12,true);
 const model=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,len)));
 const points=[];
 dimensions=model.extras.dimensions;
 const scale=1.38/Math.max(...dimensions);
 for(const mesh of model.meshes){
  const a=model.accessors[mesh.primitives[0].attributes.POSITION];
  const block=model.bufferViews[a.bufferView];
  const v=new Float32Array(buffer,28+len+block.byteOffset,a.count*3);
  for(let j=0;j<v.length;j++)v[j]*=scale;
  for(let j=0;j<v.length;j+=3)points.push(v[j],v[j+1],v[j+2]);
 }
 return new Float32Array(points);
}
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
function pose(k){
 if([67,72,77,87,89,90,91,92,96,97,98,99,100,102,111,114,116].includes(k+1))return [.26,.91];
 if([68,69,70,71,74,75,79,80,83,85,88,103,108,109,110,113,115,118,122,123].includes(k+1))return [.44,.62];
 if([78,93,117,119,120,124].includes(k+1))return [.31,.27];
 if([11,18,40,41,42].includes(k))return [.21,1.03];
 if(k===47)return [.17,1.04];
 if([8,9,10,12,15,20,21,31,32,33,43,47].includes(k))return [.41,.69];
 if([17,39,44,14,28].includes(k))return [.17,.17];
 return [.39,.36];
}
let spin=false,az=pose(type)[0],el=pose(type)[1],zoom=1,dx=0,dy=0;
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
 const scale=Math.min(width*(width<510?.82:.88)/tw,Math.max(1,height-bottom-48)*.908/th);
 const unit=scale*zoom;
 // Orthographic scale. prepare() fits the largest dimension to 1.38 units.
 if([77,96,97,98,99,100,114].includes(type+1)){
  const px=unit*1.38/Math.max(...dimensions)/1000;
  const mm=[.1,.2,.5,1,2,5,10,20,50,100,200,500,1000].filter(m=>m*px<=Math.min(124,width*.28)).pop()||.1;
  const ruler=$('#ruler');
  ruler.hidden=false;
  ruler.style.bottom=(bottom+10)+'px';
  ruler.querySelector('i').style.width=(px*mm)+'px';
  ruler.querySelector('span').textContent=mm>=10?mm/10+' cm':mm.toLocaleString('vi-VN')+' mm';
 }
 const clay=$('#clay').checked;
 active({az,el,clay,zoom:unit/Math.min(width/20.1,height/16.8),y:0,
  dx:dx-cx*unit/width,
  dy:dy-cy*unit/height,offset:(bottom-48)*.5/height,pale:$('#bright').checked});
 if(spin)request();
}
function request(){if(!pending)pending=requestAnimationFrame(paint)}
function setSpin(flag){spin=flag;$('#auto').setAttribute('aria-pressed',spin);request()}
function resetCamera(){
 zoom=1;dx=dy=0;[az,el]=pose(type);
 setSpin(false);
}
let seq=0,errTimer,controller,requestedId=id;
async function loadModel(nextId=requestedId){
 requestedId=nextId;
 const change=++seq;
 controller?.abort();
 controller=new AbortController();
 clearTimeout(errTimer);
 if(!active)statusBox.textContent='Đang tải đá…';
 statusBox.hidden=!!active;
 picks.forEach((b,i)=>b.setAttribute('aria-busy',i===nextId));

 try{
  if(!canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false}))throw Error('WebGL2');
  if(!active||nextId!==id){
   const res=await fetch(asset(variants[nextId][0]),{signal:controller.signal});
   if(!res.ok)throw Error('GLB');
   const buf=await res.arrayBuffer();
   if(change!==seq)return;
   const points=prepare(buf);
   const next=await studio(canvas,buf);
   if(change!==seq){next.dispose();return}
   bounds=points;
   active?.dispose();
   active=next;
   id=nextId;
   resetCamera();
   $('main').hidden=false;
   reflectSelection();
   preview.hidden=statusBox.hidden=true;
   request();
  }
 }catch(e){console.error(e);
  if(change!==seq)return;

  requestedId=id;
  statusBox.hidden=false;
  statusBox.textContent=e.message==='WebGL2'?'Cần WebGL 2 để xoay đá.':'Chưa mở được mẫu đá này.';
  if(!active){
   preview.hidden=false;
   const retry=document.createElement('button');
   retry.textContent='Thử lại';retry.onclick=()=>loadModel(nextId);
   statusBox.append(retry);
  }else errTimer=setTimeout(()=>statusBox.hidden=true,3000);
 }finally{
  if(change===seq)picks.forEach(b=>b.removeAttribute('aria-busy'));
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
function angle(a,e){resetCamera();az=a;el=e;openTray(false)}
$('#top').onclick=()=>angle(0,Math.PI/2);
$('#under').onclick=()=>angle(0,.08);
$('#foot').onclick=()=>angle(Math.PI,.19);
$('#whole').onclick=()=>{resetCamera();openTray(false)};
all('input').forEach(b=>b.onchange=request);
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
 else if(/^[1-8]$/.test(e.key)&&Number(e.key)<=variants.length){const i=Number(e.key)-1;loadModel(i)}
 else return;
 e.preventDefault();request()
});
window.addEventListener('resize',request);
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();controller?.abort();seq++;active=null;preview.hidden=false;statusBox.hidden=false;statusBox.textContent='Đang khôi phục đồ họa…'});
canvas.addEventListener('webglcontextrestored',()=>loadModel());
preview.src=thumb(variants[id][0]);
loadModel();
