'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const canvas=$('canvas'),statusBox=$('#status');
const variants=[["tre-lang","Tre làng","Lũy tre xanh, thân xòe quạt và măng non bên gốc.",6.08,13.65,12.75,-0.19],["tre-gai","Tre gai","Bụi thấp đan dày, gai móc mọc dọc các đốt dưới.",4.89,13.56,10.34,0.14],["tre-rung","Tre rừng","Thân cao xanh ngọc, dây leo và dương xỉ dưới tán.",7.7,13.34,16.1,0.14],["tre-ven-song","Tre ven sông","Ngọn cong vươn ra bờ nước, lá rủ trên ghềnh đá.",4.6,14.67,9.8,3.03],["tre-gia-kho","Tre già khô","Thân ngả màu mật, đốt gãy rỗng và lá khô.",4.62,10.1,9.86,-0.34]];
function keyLOD(){return new URLSearchParams(location.search).get('lod')}
const key=new URLSearchParams(location.search).get('mon');
let id=Math.max(0,variants.findIndex(v=>v[0]===key)),level=[1,2].includes(Number(keyLOD()))?Number(keyLOD()):0, rev=5, photoMode=false, closeLeaves=false;
const preview=$('#preview');
const nav=$('#variants');
const asset=(slug,lod,version=5)=>(version<5?'./v'+version+'/':'../thu-vien-3d/tep/')+slug+(lod?'-lod'+lod:'')+'.glb?v=tre-'+version;
const thumb=slug=>'../thu-vien-3d/anh/'+slug+'.webp?v=tre-5';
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
 document.title=title+' · Tre Việt V'+rev;
 preview.src=thumb(slug);
 preview.alt=title;
 picks.forEach((btn,i)=>btn.setAttribute('aria-pressed',id===i));
 $('#limbs').parentElement.lastChild.textContent=id===1?'Cành và gai':'Cành tre';
 $('#base').parentElement.lastChild.textContent=id===3?'Rễ, cỏ và đá':'Rễ và cỏ';
 $('#shoots').parentElement.lastChild.textContent=id===4?'Bẹ tre':'Măng và bẹ';
 $('#shoots').disabled=level===2||(rev<5&&level===1&&id===4);
 $('#full-glb').href=asset(slug,0,5);
 $('#blend-file').href='../thu-vien-3d/tep/'+slug+'.blend?v=tre-5';
 $('#compare').dataset.rev=rev;
 $('#compare').setAttribute('aria-pressed',String(rev===5));
 $('#compare').textContent='Lá V'+rev;
 $('#compare').setAttribute('aria-label','Đang xem V'+rev+' · Chuyển sang V'+(rev===5?4:rev===4?3:5));
 $('#base').disabled=level===2&&rev<5;
 for(const lod of [1,2]){
  const a=$('#lod'+lod);
  a.download=slug+'-lod'+lod+'.glb';a.href=asset(slug,lod);
 }
 const url=new URL(location.href);
 if(url.searchParams.get('mon')!==slug||Number(keyLOD())!==level){
  if(level)url.searchParams.set('lod',level);else url.searchParams.delete('lod');
  url.searchParams.set('mon',slug);
  history.replaceState(null,'',url);
 }
 if(parent!==window)parent.postMessage({type:'tre-viet-picked',slug},location.origin);
}
let spin=false,az=-.055,el=.17,zoom=1,dx=0,dy=0;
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
 const v=variants[id],tw=v[4],bottom=nav.offsetHeight+15;
 const th=Math.max(v[5],Math.abs(Math.sin(el))*tw*.99+Math.cos(el)*v[5]*.37);
 const scale=Math.min(width*.89/tw,Math.max(1,height-bottom-48)*.92/th);
 const unit=scale*zoom,dist=v[6];
 const hidden=[];
 for(const [box,names] of Object.entries({leaves:['Leaves'],limbs:['Thorns','Branches'],shoots:['Shoots','Sheaths'],base:['Rocks','Grass','Roots']}))
  if(!$('#'+box).checked)hidden.push(...names);
 active({az,el,zoom:unit/Math.min(width/20.1,height/16.8),y:closeLeaves?[10.58,7.22,12.75,8.02,6.8][id]:v[3],
  dx:dx+dist*Math.cos(az)*unit/width,
  dy:dy-dist*Math.sin(az)*Math.sin(el)*unit/height,offset:(bottom-48)*.5/height,hidden,pale:$('#bright').checked});
 if(spin)request();
}
function request(){if(!pending)pending=requestAnimationFrame(paint)}
function setSpin(flag){spin=flag;$('#auto').setAttribute('aria-pressed',spin);request()}
function resetCamera(){
 zoom=1;dx=dy=0;az=-.055;el=.17;closeLeaves=false;
 $('#leaf-view').setAttribute('aria-pressed','false');
 setSpin(false);
}
const qualities=all('[data-lod]');
let seq=0,errTimer,controller;
qualities.forEach((btn,i)=>btn.onclick=()=>loadTree(i,id));
function showPhoto(){
 const [slug,title]=variants[id];
 preview.src='./stills/'+slug+'-v'+rev+(closeLeaves?'-la':'-cay')+'.jpg';
 preview.alt=title+(closeLeaves?' · Cận lá':' · Toàn cây')+' · V'+rev;
 preview.hidden=false;
}
function enterPhotoMode(nextId,nextRev){
 photoMode=true;id=nextId;rev=nextRev;document.body.dataset.photo='';canvas.hidden=true;
 $('main').hidden=false;$('#status').hidden=true;$('#photo-notice').hidden=false;
 qualities.forEach(b=>b.hidden=true);
 for(const k of ['auto','plus','minus','reset'])$('#'+k).hidden=true;
 $('#settings').querySelectorAll('label').forEach(el=>el.hidden=true);
 reflectSelection();showPhoto();
}
async function loadTree(nextLevel=level,nextId=id,nextRev=rev){
 if(photoMode){id=nextId;rev=nextRev;reflectSelection();showPhoto();return}

 const change=++seq;
 controller?.abort();
 controller=new AbortController();
 clearTimeout(errTimer);
 statusBox.hidden=!!active;
 picks.forEach((b,i)=>b.setAttribute('aria-busy',i===nextId));
 qualities.forEach((b,k)=>b.setAttribute('aria-busy',k===nextLevel));
 try{
  if(!canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false}))throw Error('WebGL2');
  if(!active||nextLevel!==level||nextId!==id||nextRev!==rev){
   const res=await fetch(asset(variants[nextId][0],nextLevel,nextRev),{signal:controller.signal});
   if(!res.ok)throw Error('GLB');
   const buf=await res.arrayBuffer();
   if(change!==seq)return;
   const maps=await Promise.all([readSurface(buf,'Culms'),readSurface(buf,'Leaves'),readSurface(buf,'Leaves',true)]);
   if(change!==seq){maps.forEach(x=>x?.close());return}
   let next;
   try{ next=studio(canvas,buf,...maps) }finally{maps.forEach(x=>x?.close())}
   active?.dispose();
   active=next;
   id=nextId;level=nextLevel;rev=nextRev;
   $('main').hidden=false;
   reflectSelection();
   qualities.forEach((b,k)=>b.setAttribute('aria-pressed',level===k));
   preview.hidden=statusBox.hidden=true;
   request();
  }
 }catch(e){
  if(change!==seq)return;
  if(e.message==='WebGL2'){enterPhotoMode(nextId,nextRev);return}
  statusBox.hidden=false;
  statusBox.textContent=e.message==='WebGL2'?'Cần WebGL 2 để xoay cây.':'Chưa mở được mẫu tre này.';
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
$('#compare').onclick=()=>loadTree(level,id,rev===5?4:rev===4?3:5);
$('#leaf-view').onclick=()=>{
 if(photoMode){closeLeaves=!closeLeaves;$('#leaf-view').setAttribute('aria-pressed',String(closeLeaves));showPhoto();return}
 if(closeLeaves){resetCamera();return}
 closeLeaves=true;zoom=3.25;dx=dy=0;az=-.055;el=.43;setSpin(false);
 $('#leaf-view').setAttribute('aria-pressed','true');
};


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
// The stand-alone ZIP contains the current revision only.
if(location.hostname==='127.0.0.1'||location.hostname==='localhost'){
 fetch(asset('tre-lang',2,4),{method:'HEAD'}).then(response=>{
  if(!response.ok)$('#compare').disabled=true;
 }).catch(()=>{$('#compare').disabled=true});
}
