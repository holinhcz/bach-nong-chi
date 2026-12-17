'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const canvas=$('canvas'),statusBox=$('#status');
const variants=[["sung-rung-non", "Sung non", "Lá đơn mọc so le, cuống và gân nổi, đọt non ánh đồng."], ["sung-rung-xanh", "Sung quả xanh", "Sung trưởng thành ven suối, lá gân nổi và 84 chùm quả xanh trên thân và cành già."], ["sung-rung-chin", "Sung cổ thụ", "Tán lá nhiều tầng, bạnh rễ nổi, 158 chùm sung từ xanh đến đỏ sẫm trên thân và chạc già."]];
const key=new URLSearchParams(location.search).get('mon');
let id=Math.max(0,variants.findIndex(v=>v[0]===key)),level=Number(new URLSearchParams(location.search).get('lod'))||0;
if(![0,1,2].includes(level))level=0;
$('#release').hidden=window.parent!==window;
const preview=$('#preview');
const nav=$('#variants');
const asset=(slug,lod)=>(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+slug+(lod?'-lod'+lod:'')+'.glb?v=sung-3';
const thumb=slug=>'../thu-vien-3d/anh/'+slug+'.webp?v=sung-3';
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
 document.title=title+' · Sung rừng V3';
 preview.src=thumb(slug);
 preview.alt=title;
 $('#flowers').disabled=id===0;
 $('#base').disabled=false;
 $('#litter').disabled=level!==0;
 picks.forEach((btn,i)=>btn.setAttribute('aria-pressed',id===i));
 const android=location.hostname==='holinhcz.github.io'&&(/Android/i.test(navigator.userAgent)||navigator.userAgentData?.platform==='Android');
 for(const [id,ext] of [['near-file','glb'],['blend-file','blend']]){
  const a=document.getElementById(id);if(!a)continue;
  const file=slug+'.'+ext,cache='?v=sung-3';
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
 if(parent!==window)parent.postMessage({type:'sung-rung-picked',slug},location.origin);
}
// Track the projected outline of the tree, including asymmetric crowns.
function outline(buffer,close=false){
 const bytes=new DataView(buffer),len=bytes.getUint32(12,true);
 const model=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,len)));
 const points=[];
 for(const mesh of model.meshes){
  if(mesh.name.startsWith('Cluster'))continue;
  if(close===4&&!['ShowLeaf','ShowStalk'].includes(mesh.name))continue;
  if(close===true&&['ShowLeaf','ShowStalk'].includes(mesh.name))continue;
  if(close===3 ? mesh.name!=='Cut' : mesh.name==='Cut')continue;
  if(close===2 && mesh.name!=='Detail')continue;
  if(close && close!==3 && !['Specimen','ShowLeaf','ShowStalk','Detail'].includes(mesh.name))continue;
  const a=model.accessors[mesh.primitives[0].attributes.POSITION];
  const block=model.bufferViews[a.bufferView];
  const v=new Float32Array(buffer,28+len+block.byteOffset,a.count*3);
  if(mesh.name.startsWith('Leaves')){
   const lo=a.min,hi=a.max;
   for(const node of model.nodes)if(model.meshes[node.mesh]===mesh){
    const [x,y,z]=node.translation,[,r,,u]=node.rotation,k=node.scale[0];
    const c=1-2*r*r,s=-2*r*u;
    for(const b of [lo[0],hi[0]])for(const h of [lo[1],hi[1]])for(const d of [lo[2],hi[2]])
     points.push(x+k*(c*b-s*d),y+k*h,z+k*(s*b+c*d));
   }
   continue;
  }
  const stride=3*Math.max(1,Math.floor(a.count/4600));
  for(let j=0;j<v.length;j+=stride)points.push(v[j],v[j+1],v[j+2]);
 }
 return new Float32Array(points);
}
let bounds,treeBounds,detailBounds,isolate=false;
let twig=false,twigBounds=null;
let cut=false,cutBounds=null,leaf=false,leafBounds=null;
const leafButton=$('#leafView');
leafButton.onclick=()=>toggleDetail(true,true);
const slice=$('#cut');
function section(flag){
 cut=!!(flag&&isolate&&!leaf&&id>0&&cutBounds?.length);
 bounds=leaf?leafBounds:cut?cutBounds:twig?twigBounds:isolate?detailBounds:treeBounds;
 slice.hidden=!isolate||leaf||!id;
 slice.textContent=cut?'Quả nguyên':'Hoa bên trong';
 slice.setAttribute('aria-pressed',String(cut));
 $('#cut-note').hidden=!cut;
 sprig.hidden=cut||!isolate||leaf||!id;
 const url=new URL(location.href);
 if(cut)url.searchParams.set('bo','1');else url.searchParams.delete('bo');
 if(location.protocol!=='file:')history.replaceState(null,'',url);
 resetCamera();
}
slice.onclick=()=>section(!cut);
const sprig=$('#sprig');
sprig.onclick=()=>showTwig(!twig);
function showTwig(flag){
 twig=!!(flag&&isolate&&!leaf&&id&&twigBounds?.length);
 bounds=leaf?leafBounds:twig?twigBounds:isolate?detailBounds:treeBounds;
 sprig.hidden=!isolate||leaf||!id;
 sprig.textContent=twig?'Xem cả chùm':id===1?'Soi quả xanh':'Soi quả chín';
 sprig.setAttribute('aria-pressed',String(twig));
 resetCamera();
}
let sites=[],site=-1,crop=false;
const cropButton=$('#crop'), startCrop=new URLSearchParams(location.search).get('than')==='1';
cropButton.onclick=()=>setSite(-1,!crop);
const locate=$('#locate'),nextsite=$('#nextsite');
const initialSite=Number(new URLSearchParams(location.search).get('canh'))||0;
function setSite(n,wide=false){
 crop=Boolean(wide&&sites.length&&!forkView&&!isolate);
 cropButton.hidden=n>=0;
 cropButton.textContent=crop?'Xem toàn cây':'Thân sai quả';
 cropButton.setAttribute('aria-pressed',String(crop));
 site=n>=0&&sites.length&&!forkView&&!isolate?n%sites.length:-1;
 const enabled=site>=0;
 $('#sitebar').hidden=!sites.length||forkView||isolate;
 locate.textContent=enabled?'Xem toàn cây':'Soi chùm trên thân';
 locate.setAttribute('aria-pressed',String(enabled));
 nextsite.hidden=!enabled;
 const url=new URL(location.href);
 if(crop){url.searchParams.set('than','1');$('#flowers').checked=true}
 else url.searchParams.delete('than');
 if(enabled){url.searchParams.set('canh',site+1);$('#flowers').checked=true}
 else url.searchParams.delete('canh');
 if(location.protocol!=='file:')history.replaceState(null,'',url);
 resetCamera();
}
locate.onclick=()=>setSite(site<0?0:-1);
nextsite.onclick=()=>setSite(site+1);
function pickSites(buf){
 const data=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,new DataView(buf).getUint32(12,true))));
 const a=data.meshes.find(m=>m.name==='Cluster')?.extras.sites||[];
 // Skip the low cluster hidden behind a buttress on the old tree.
 return id===2&&a.length>15?[0,1,2,3,4,5,6,15].map(i=>a[i]):a.slice(0,8);
}
const macro=$('#macro'),forkButton=$('#fork');
let forkView=new URLSearchParams(location.search).get('khop')==='1';
function displayFork(enabled){
 forkView=enabled&&!isolate;
 forkButton.hidden=isolate;
 forkButton.setAttribute('aria-pressed',String(forkView));
 forkButton.textContent=forkView?'Xem toàn cây':'Soi chạc cành';
 const url=new URL(location.href);
 if(forkView)url.searchParams.set('khop','1');else url.searchParams.delete('khop');
 if(location.protocol!=='file:')history.replaceState(null,'',url);
 for(const name of ['leaves','flowers','litter','wind'])$('#'+name).closest('label').hidden=isolate||forkView;
 setSite(-1);
}
forkButton.onclick=()=>displayFork(!forkView);
function toggleDetail(on,foliage=false){
 leaf=Boolean(on&&(id===0||foliage)&&level===0&&leafBounds?.length);
 isolate=leaf||!!(on&&detailBounds.length&&level===0);
 leafButton.hidden=level!==0||isolate||id===0;
 bounds=isolate?detailBounds:treeBounds;
 macro.hidden=level!==0;
 macro.textContent=isolate?'Xem toàn cây':id===0?'Cận cảnh lá':'Cận cảnh chùm';
 macro.setAttribute('aria-pressed',String(isolate));
 for(const box of ['base','flowers','leaves','litter','wind'])$('#'+box).closest('label').hidden=isolate;
 const url=new URL(location.href);
 if(leaf)url.searchParams.set('la','1');else url.searchParams.delete('la');
 if(isolate)url.searchParams.set('can','1');else url.searchParams.delete('can');
 if(location.protocol!=='file:')history.replaceState(null,'',url);
 const split=new URLSearchParams(location.search).get('bo')==='1';showTwig(false);section(split);displayFork(forkView);
}
macro.onclick=()=>toggleDetail(!isolate);

function framing(az,el){
 const ca=Math.cos(az),sa=Math.sin(az),ce=Math.cos(el),se=Math.sin(el);
 if(site>=0){
  const [,,x,y,z]=sites[site],r=.155;
  return [2*r,2*r,x*ca-z*sa,y*ce-se*(x*sa+z*ca)];
 }
 if(crop){
  const [x,y,z,r]=id===1?[.012,1.92,.04,.94]:[.169,2.14,.112,1.17];
  return [2*r,3.97,x*ca-z*sa,y*ce-se*(x*sa+z*ca)];
 }
 if(forkView){
  const [x,y,z,r]=[[.06,.99,0,.45],[.18,3.4,.15,1.51],[.18,3.16,.2,2.25]][id];
  return [2*r,2*r,x*ca-z*sa,y*ce-se*(x*sa+z*ca)];
 }
 let l=Infinity,r=-Infinity,b=Infinity,t=-Infinity;
 for(let i=0;i<bounds.length;i+=3){
  const x=bounds[i],y=bounds[i+1],z=bounds[i+2];
  const u=x*ca-z*sa,v=y*ce-se*(x*sa+z*ca);
  if(u<l)l=u;if(u>r)r=u;if(v<b)b=v;if(v>t)t=v;
 }
 return [r-l,t-b,(l+r)*.5,(b+t)*.5];
}
let spin=false,az=-.04,el=.235,zoom=1,dx=0,dy=0;
let pending=0,last=0,active=null,renderFence=null,restTimer=0,submitted=0;
function moving(){return spin||(site<0&&!crop&&!isolate&&!forkView&&$("#wind").checked)}
// Give pointer events time to reach the UI after a slow software-rendered frame.
function resumeMotion(now){
 pending=0;
 if(!active||!moving())return;
 const gl=canvas.getContext('webgl2');
 if(renderFence){
  if(gl.clientWaitSync(renderFence,0,0)===gl.TIMEOUT_EXPIRED){
   pending=requestAnimationFrame(resumeMotion);return;
  }
  gl.deleteSync(renderFence);renderFence=null;
 }
 if(performance.now()-submitted>95){
  restTimer=setTimeout(()=>{restTimer=0;if(moving())request()},240);
 }else paint(now);
}
const cap=(x,a,b)=>Math.max(a,Math.min(b,x));
function paint(now){
 pending=0;
 if(!active)return;
 // Keep at most one moving frame in flight on slower mobile GPUs.
 const gl=canvas.getContext('webgl2');
 if(renderFence){
  const status=gl.clientWaitSync(renderFence,0,0);
  if(status===gl.TIMEOUT_EXPIRED){request();return}
  gl.deleteSync(renderFence);renderFence=null;
 }
 if(spin)az+=Math.min(.15,Math.max(0,(now-last)*.001))*.265;
 last=now;
 const width=canvas.clientWidth,height=canvas.clientHeight;
 if(!width||!height)return;
 const density=Math.min(devicePixelRatio||1,2,Math.sqrt(3500000/(width*height)));
 const w=Math.round(width*density),h=Math.round(height*density);
 if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
 const bottom=nav.offsetHeight+15+(!$("#sitebar").hidden?42:0);
 const [tw,th,cx,cy]=framing(az,el);
 const top=width<=530&&height>350?94:48;
 const scale=Math.min(width*(width<510?.82:.88)/tw,Math.max(1,height-bottom-top)*.908/th);
 const unit=scale*zoom;
 const hidden=forkView?['Leaves','Blade','ShowLeaf','ShowStalk','Detail','Specimen','Cluster','Litter']:[];
 for(const [box,names] of Object.entries({leaves:['Leaves','Blade','ShowLeaf','Petiole','ShowStalk'],flowers:['Specimen','Cluster','Detail'],base:['Roots'],litter:['Litter']}))
  if(!$('#'+box).checked)hidden.push(...names);
 submitted=performance.now();
 active({az,el,isolate,leaf,twig,cut,breeze:site<0&&!crop&&!isolate&&!forkView&&$("#wind").checked?now*.001:0,zoom:unit/Math.min(width/20.1,height/16.8),y:0,
  dx:dx-cx*unit/width,
  dy:dy-cy*unit/height,offset:(bottom-top)*.5/height,hidden,pale:!isolate&&$('#bright').checked});
 if(moving()){
  renderFence=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
  gl.flush();pending=requestAnimationFrame(resumeMotion);
 }
}
function request(){
 if(restTimer){clearTimeout(restTimer);restTimer=0}
 if(pending)cancelAnimationFrame(pending);
 pending=requestAnimationFrame(paint);
}
function setSpin(flag){spin=flag;$('#auto').setAttribute('aria-pressed',spin);request()}
function resetCamera(){
 zoom=1;dx=dy=0;az=twig?[0,1.28,1.28][id]:isolate?[.39,.4,.4][id]:[-.43,.36,.27][id];el=twig?[0,-.09,-.09][id]:isolate?[1.04,-.061,-.061][id]:[.19,.13,.19][id];
 if(forkView){az=[-.22,-.27,-.18][id];el=.15}
 if(site>=0){
  const [,,x,y,z,u,v,w]=sites[site];
  az=Math.atan2(u,w)+.09;el=-.05;
 }
 if(crop){az=.33;el=.044}
 if(leaf){az=.08;el=1.33}
 if(cut){az=.07;el=.08}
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
 if(!active)statusBox.textContent='Đang tải cây sung rừng…';
 statusBox.hidden=!!active;
 picks.forEach((b,i)=>b.setAttribute('aria-busy',i===nextId));
 qualities.forEach((b,k)=>b.setAttribute('aria-busy',k===nextLevel));
 try{
  if(!canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false}))throw Error('WebGL2');
  if(active&&nextLevel===level&&nextId===id&&isolate)toggleDetail(false);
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
   const firstLoad=!active;
   const startLeaf=!active&&new URLSearchParams(location.search).get('la')==='1';
   const startClose=!active&&new URLSearchParams(location.search).get('can')==='1';
   leafBounds=outline(buf,4);treeBounds=outline(buf);detailBounds=outline(buf,true);twigBounds=outline(buf,2);cutBounds=outline(buf,3);
   active?.dispose();
   active=next;
   if(id!==nextId)resetCamera();
   id=nextId;level=nextLevel;
   $('main').hidden=false;
   sites=pickSites(buf);
   reflectSelection();toggleDetail(startClose||startLeaf,startLeaf);
   if(firstLoad&&startCrop)setSite(-1,true);
   else if(firstLoad&&initialSite>0&&Number.isInteger(initialSite))setSite(initialSite-1);
   qualities.forEach((b,k)=>b.setAttribute('aria-pressed',level===k));
   preview.hidden=statusBox.hidden=true;
   request();
  }
 }catch(e){
  if(change!==seq)return;
  requestedLevel=level;
  requestedId=id;
  statusBox.hidden=false;
  statusBox.textContent=e.message==='WebGL2'?'Cần WebGL 2 để xoay cây.':'Chưa mở được mẫu sung rừng này.';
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
 const fy=y==null?0:.5-(y-r.top)/h-(nav.offsetHeight+15+(!$("#sitebar").hidden?42:0)-(w<=530&&h>350?94:48))*.5/h;
 zoom=next;
 dx=panLimit(fx+(dx-fx)*ratio);
 dy=panLimit(fy+(dy-fy)*ratio);
 request();
}
$('#plus').onclick=()=>scale(1.22);
$('#minus').onclick=()=>scale(1/1.22);
$('#auto').onclick=()=>setSpin(!spin);
$('#reset').onclick=()=>site>=0||crop?setSite(-1):resetCamera();


all('input').forEach(b=>b.onchange=()=>{request()});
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
 if(e.key==='Escape'){if(tray.hidden&&(site>=0||crop))setSite(-1);else if(tray.hidden&&forkView)displayFork(false);else if(tray.hidden&&isolate)toggleDetail(false);openTray(false)}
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
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();controller?.abort();seq++;active=null;renderFence=null;preview.hidden=false;statusBox.hidden=false;statusBox.textContent='Đang khôi phục đồ họa…'});
canvas.addEventListener('webglcontextrestored',()=>loadTree());
preview.src=thumb(variants[id][0]);
loadTree();
