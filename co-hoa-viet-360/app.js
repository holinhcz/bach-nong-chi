import catalog from './plants.js';
const $=q=>document.querySelector(q);
const picker=$('#catalog'), model=$('#model'), stage=$('#stage'), state=$('#state'), still=$('#still');
const tiles=new Map(), controls=[...document.querySelectorAll('[data-orbit]')], spin=$('#spin');
const groups=new Map();for(const r of catalog){if(!groups.has(r[2]))groups.set(r[2],[]);groups.get(r[2]).push(r);}
let current='', loadTimer=0, fallback=false, angle=0;
try{
 const ctx=document.createElement('canvas').getContext('webgl2');
 fallback=!ctx;
 ctx?.getExtension('WEBGL_lose_context')?.loseContext();
}catch{fallback=true;}
if(fallback) photoMode();
else import('./model-viewer.min.js').catch(photoMode);
function photoMode(){
 fallback=true;stage.classList.remove('ready');
 state.hidden=false;state.textContent='Ảnh từ mô hình · thiết bị chưa mở được 3D';
 spin.hidden=true;
 $('#stage').dataset.photos='';
}
function photo(slug=current){
 if(!slug)return;
 const suffix=fallback?['','-top','-below'][angle]:'';
 still.src='./thumbs/'+slug+suffix+'.webp';
}
for(const [group,rows] of groups){
 const bucket=document.createElement('section');bucket.className='bucket';
 const title=document.createElement('h3');title.textContent=group;bucket.append(title);
 const row=document.createElement('div');row.className='tiles';bucket.append(row);
 for(const [id,name] of rows){
  const button=document.createElement('button');button.className='tile';button.type='button';button.dataset.plant=id;
  const img=document.createElement('img');img.alt='';img.src='./thumbs/'+id+'.webp';img.loading='lazy';
  const label=document.createElement('span');label.textContent=name;
  button.append(img,label);button.addEventListener('click',()=>select(id,true));row.append(button);tiles.set(id,button);
 }
 picker.append(bucket);
}
function select(id,setUrl=false){
 const [slug,name,group,info]=catalog.find(r=>r[0]===id)||catalog[0];
 if(current===slug)return;
 current=slug;
 if(parent!==window)parent.postMessage({type:'co-hoa-viet-picked',slug},location.origin);
 tiles.forEach((tile,k)=>tile.setAttribute('aria-pressed',k===slug));
 angle=0;photo(slug);still.alt='Ảnh dựng 3D '+name;
 $('#name').textContent=name;$('#group').textContent=group;$('#info').textContent=info;
 $('#glb').href=(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+slug+'.glb?v=co-hoa-1';$('#blend').href=(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+slug+'.blend?v=co-hoa-1';
 stage.classList.remove('ready');
 if(!fallback){state.hidden=false;state.textContent='Đang mở 3D…';}
 model.alt='Mô hình 3D '+name;
 if(!fallback)model.setAttribute('src',(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+slug+'.glb?v=co-hoa-1');
 model.removeAttribute('auto-rotate');spin.setAttribute('aria-pressed','false');
 view(controls[0]);
 if(setUrl){const u=new URL(location.href);u.searchParams.set('mau',slug);history.replaceState(null,'',u);}
 clearTimeout(loadTimer);
 if(!fallback)loadTimer=setTimeout(()=>{if(!stage.classList.contains('ready')){photoMode();photo();}},14000);
}
function view(btn){
 angle=controls.indexOf(btn);if(fallback)photo();
 model.setAttribute('camera-orbit',btn.dataset.orbit);
 model.setAttribute('field-of-view','auto');
 controls.forEach(x=>x.setAttribute('aria-pressed',x===btn));
}
controls.forEach(b=>b.onclick=()=>view(b));
spin.onclick=()=>{const on=!model.hasAttribute('auto-rotate');model.toggleAttribute('auto-rotate',on);spin.setAttribute('aria-pressed',on);};
model.addEventListener('load',()=>{clearTimeout(loadTimer);stage.classList.add('ready');state.hidden=true;});
model.addEventListener('error',()=>{photoMode();photo();});
if(parent!==window)document.body.dataset.embed='';
select(new URLSearchParams(location.search).get('mau')||'muoi-gio');
