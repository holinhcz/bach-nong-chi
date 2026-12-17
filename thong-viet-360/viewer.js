'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const canvas=$('canvas'),statusBox=$('#status');
const variants=[["thong-non", "Thông non", "Thân mảnh, tầng cành thấp và ngọn non màu xanh sáng."], ["thong-truong-thanh", "Thông trưởng thành", "Thân cao thẳng, vỏ nâu đỏ và chùm nón gỗ giữa tán kim."], ["thong-don-gio", "Thông đón gió", "Thân nghiêng theo sườn đồi, cành vươn dài về một phía."], ["thong-co-thu", "Thông cổ thụ", "Gốc sần, rễ nổi và cành lớn đỡ những tầng tán rộng."], ["thong-song-doi", "Thông song đôi", "Hai thân cùng gốc, một ngọn cao và một ngọn thấp."]];
const key=new URLSearchParams(location.search).get('mon');
let id=Math.max(0,variants.findIndex(v=>v[0]===key)),level=[1,2].includes(+new URLSearchParams(location.search).get('lod'))?+new URLSearchParams(location.search).get('lod'):0;
const preview=$('#preview');
const nav=$('#variants');
const versionOf=()=>'thong-32';
const asset=(slug,lod)=>(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+slug+(lod?'-lod'+lod:'')+'.glb?v='+versionOf(slug);
const thumb=slug=>'../thu-vien-3d/anh/'+slug+'.webp?v='+versionOf(slug);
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
 document.title=title+' · Thông Việt V3.2';
 preview.src=thumb(slug);
 preview.alt=title;
 $('#detail-photo').href='./stills/'+slug+'-detail.jpg?v='+versionOf(slug);
 $('#leaf-macro').href='./stills/'+slug+'-leaf.jpg?v=thong-32';
 $('#glb-full').href=asset(slug,0);
 $('#blend-file').href=(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+slug+'.blend?v='+versionOf(slug);
 picks.forEach((btn,i)=>btn.setAttribute('aria-pressed',id===i));
 $('#cones').parentElement.hidden=id===0;
 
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
 if(parent!==window)parent.postMessage({type:'thong-viet-picked',slug},location.origin);
}
// Track the projected outline of the tree, including the leaning and twin trunks.
function outline(buffer){
 const bytes=new DataView(buffer),len=bytes.getUint32(12,true);
 const model=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,len)));
 const points=[];
 for(const mesh of model.meshes){
  if(mesh.name==='Candles'){
   for(const n of model.nodes.filter(n=>n.name==='Candles')){
    const m=n.matrix;
    for(let j=0;j<3;j++)points.push(m[12+j]+m[j]*.9+m[4+j]*4.2);
   }
   continue;
  }
  const a=model.accessors[mesh.primitives[0].attributes.POSITION];
  const block=model.bufferViews[a.bufferView];
  const v=new Float32Array(buffer,28+len+block.byteOffset,a.count*3);
  const stride=3*Math.max(1,Math.floor(a.count/4600));
  for(let j=0;j<v.length;j+=stride)points.push(v[j],v[j+1],v[j+2]);
 }
 return new Float32Array(points);
}
let bounds,bud,closeUp=false;
let startClose=new URLSearchParams(location.search).get('choi')==='1';
function focusBud(bin,lod,tree){
 const n=new DataView(bin).getUint32(12,true);
 const m=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,20,n)));
 const nodes=m.nodes.filter(n=>n.name==='Candles');
 const M=nodes[[100,88,129,111,59][tree]].matrix;
 const p=[0,1,2].map(j=>M[12+j]+M[j]*.27+M[4+j]*2.12-M[8+j]*.08);
 return [...p,4.14*Math.hypot(M[4],M[5],M[6])];
}
$('#bud').onclick=()=>{
 if(closeUp){resetCamera();return}
 resetCamera();closeUp=true;az=0;el=.17;
 $('#candles').checked=true;$('#bud').setAttribute('aria-pressed','true');
 request();
};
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
 const scale=Math.min(width*.88/tw,Math.max(1,height-bottom-48)*.908/th);
 let unit=scale*zoom;
 if(closeUp&&bud){
  const [x,y,z,len]=bud;
  cx=x*Math.cos(az)-z*Math.sin(az);
  cy=y*Math.cos(el)-Math.sin(el)*(x*Math.sin(az)+z*Math.cos(az));
  unit=.61*Math.min(width,height-bottom-40)*zoom/len;
 }
 const hidden=[];
 for(const [box,names] of Object.entries({leaves:['Leaves'],candles:['Candles'],cones:['Cones'],base:['Roots'],grass:['Grass','Litter']}))
  if(!$('#'+box).checked)hidden.push(...names);
 active({az,el,zoom:unit/Math.min(width/20.1,height/16.8),y:0,
  dx:dx-cx*unit/width,
  dy:dy-cy*unit/height,offset:(bottom-48)*.5/height,hidden,pale:$('#bright').checked});
 if(spin)request();
}
function request(){if(!pending)pending=requestAnimationFrame(paint)}
function setSpin(flag){spin=flag;$('#auto').setAttribute('aria-pressed',spin);request()}
function resetCamera(){
 closeUp=false;$('#bud').setAttribute('aria-pressed','false');
 zoom=1;dx=dy=0;az=-.055;el=.13;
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
   const maps=await Promise.all([readGrain(buf),readGrain(buf,1)]);
   if(change!==seq){maps.forEach(x=>x?.close?.());return}
   let next;
   try{ next=studio(canvas,buf,...maps) }finally{maps.forEach(x=>x?.close?.())}
   bounds=outline(buf);bud=focusBud(buf,nextLevel,nextId);
   active?.dispose();
   active=next;
   if(id!==nextId&&!closeUp)resetCamera();
   id=nextId;level=nextLevel;
   $('main').hidden=false;
   reflectSelection();
   document.body.classList.remove('photo');
   qualities.forEach((b,k)=>b.setAttribute('aria-pressed',level===k));
   preview.hidden=statusBox.hidden=true;
   if(startClose){startClose=false;$('#bud').click()}
   request();
  }
 }catch(e){
  if(change!==seq)return;
  statusBox.hidden=false;
  statusBox.textContent=e.message==='WebGL2'?'Cần WebGL 2 để xoay cây.':'Chưa mở được mẫu thông này.';
  if(!active){
   id=nextId;
   reflectSelection();
   $('main').hidden=false;
   document.body.classList.add('photo');
   preview.src='./stills/'+variants[id][0]+'-full.jpg?v=thong-32';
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


all('input').forEach(b=>b.onchange=()=>{request()});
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
 else if(/^[1-5]$/.test(e.key))loadTree(level,Number(e.key)-1);
 else return;
 e.preventDefault();request()
});
window.addEventListener('resize',request);
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();controller?.abort();seq++;active=null;preview.hidden=false;statusBox.hidden=false;statusBox.textContent='Đang khôi phục đồ họa…'});
canvas.addEventListener('webglcontextrestored',()=>loadTree());
preview.src=thumb(variants[id][0]);
loadTree();
