import {list,labels} from './plants.js'
import {prepare,glb} from './geometry.js?v=rau-2'
import {makeViewer} from './viewer.js'
const $=id=>document.getElementById(id)
const icons={
 help:'<circle cx="12" cy="12" r="9.5"/><path d="M9 9a3 3 0 1 1 5 2.2c-1.5 1.2-2 1.5-2 2.6M12 17h.01"/>',
 download:'<path d="M12 3v12m-5-5 5 5 5-5M4 15v4a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-4"/>',
 info:'<circle cx="12" cy="12" r="9.5"/><path d="M12 11v6m0-10v.2"/>',
 layers:'<path d="m12 3 10 5-10 5L2 8Zm-10 9 10 5 10-5M2 16l10 5 10-5"/>',
 rotate:'<path d="M10 6C5 6.6 2 8.7 2 12s4 6 10 6 10-2.8 10-6c0-2.3-2.2-4.4-5-5.2M7 3l3 3-3 3"/><path d="m11 10 4 2-4 2Z"/>',
 plus:'<path d="M12 5v14M5 12h14"/>',minus:'<path d="M5 12h14"/>',
 reset:'<path d="M3 5v6h6M4 10a8.6 8.6 0 1 1 .3 5"/>',
 expand:'<path d="M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5"/>',
 shrink:'<path d="M9 4v5H4m16 0h-5V4m0 16v-5h5M4 15h5v5"/>',
 close:'<path d="m6 6 12 12m0-12L6 18"/>'
}
const svg=k=>'<svg aria-hidden="true" viewBox="0 0 24 24">'+icons[k]+'</svg>'
for(let b of document.querySelectorAll('[data-icon]'))b.insertAdjacentHTML('afterbegin',svg(b.dataset.icon))
const stageNames=['Cây non','Ra hoa','Sai trái']
const embedded=document.documentElement.classList.contains('library-embed')
let lod=0
if(embedded)$('tools').append($('layers'))
for(const btn of $('quality').querySelectorAll('button'))btn.onclick=()=>{
 const next=Number(btn.dataset.lod)
 if(next!==lod){lod=next;select(plant,age)}
}

let plant=0,age=2,part='',hidden=new Set(),worker,model,viewer,sequence=0,stillZoom=1,rotate=false
const stateParams=new URLSearchParams(location.search)
const initial=list.findIndex(row=>row[0]===stateParams.get('cay'))
if(initial>=0)plant=initial
if(['0','1','2'].includes(stateParams.get('dang')))age=+stateParams.get('dang')
function make(where,html,attr,run){
 const b=document.createElement('button')
 b.innerHTML=html
 b.setAttribute('aria-pressed',attr)
 b.onclick=run
 $(where).append(b)
 return b
}
list.forEach(([slug,name,latin,type],i)=>{
 make('plants','<span class="specimen"><img alt="" src="pics/'+i+'-2-Leaf.webp"><img alt="" class="veg'+i+'" src="pics/'+i+'-2-Fruit.webp"></span><span>'+name+'<small>'+type+'</small></span>',false,()=>select(i,age))
})
function spin(enable){
 rotate=enable
 $('spin').setAttribute('aria-pressed',rotate)
 viewer?.spin(rotate)
}
function hidePanel(){
 $('settings').hidden=true
 $('layers').setAttribute('aria-expanded','false')
}
function buttons(){
 $('detail').replaceChildren()
 for(let k of age?['','Leaf','Bloom','Fruit']:['','Leaf']){
  make('detail',k?labels[k]:'Toàn cây',k===part,()=>{part=k;spin(false);hidePanel();show();buttons()})
 }
}
function show(){
 $('poster').src='pics/'+plant+'-'+age+(part?'-'+part:'')+'.webp'
 $('poster').alt=list[plant][1]+' · '+(labels[part]||stageNames[age])
 stillZoom=1;$('poster').style.transform=''
 if(!viewer||!model)return
 viewer.show(part,hidden)
}
function populate(){
 $('checks').replaceChildren()
 for(const k of Object.keys(model.parts)){
  const l=document.createElement('label'),check=document.createElement('input')
  check.type='checkbox';check.checked=!hidden.has(k)
  check.onchange=()=>{
   if(!check.checked&&hidden.size===Object.keys(model.parts).length-1){check.checked=true;return}
   if(check.checked)hidden.delete(k);else hidden.add(k)
   part='';buttons();show()
  }
  l.append(check,document.createTextNode(labels[k]));$('checks').append(l)
 }
}
function notify(t){$('status').textContent=t;$('status').hidden=!t}
function fallback(){
 viewer=null;spin(false);$('view').hidden=true;$('still').hidden=false
 $('layers').hidden=true;$('spin').hidden=true
 notify('Ảnh dựng sẵn · WebGL 2 không khả dụng')
}
function select(i,s){
 hidePanel();spin(false)
 plant=i;age=s;model=null;part='';hidden.clear()
 const seq=++sequence
 const [slug,name,latin]=list[i]
 const current=new URL(location.href)
 current.searchParams.set('cay',slug);current.searchParams.set('dang',s)
 history.replaceState(null,'',current)
 document.title=name+' · Vườn rau 3D'
 for(const b of $('quality').querySelectorAll('button')){
  b.setAttribute('aria-pressed',Number(b.dataset.lod)===lod)
  b.setAttribute('aria-busy',Number(b.dataset.lod)===lod)
 }
 $('name').textContent=name;$('latin').textContent=latin
 Array.from($('plants').children).forEach((b,j)=>b.setAttribute('aria-pressed',i===j))
 $('plants').children[i].scrollIntoView({block:'nearest',inline:'nearest'})
 $('stages').replaceChildren()
 stageNames.forEach((a,j)=>make('stages','<img src="pics/'+i+'-'+j+'.webp" alt=""><span>'+a+'</span>',s===j,()=>select(i,j)))
 $('save').disabled=true;$('layers').disabled=true
 $('view').hidden=true;$('still').hidden=false
 buttons();show();notify('Đang dựng mô hình…')
 function display(m){
  if(seq!==sequence)return
  model=m;$('save').disabled=false
  if(parent!==window)parent.postMessage({type:'vuon-rau-picked',slug:'rau-'+slug+'-'+['non','hoa','trai'][s]},location.origin)
  for(const b of $('quality').querySelectorAll('button'))b.removeAttribute('aria-busy')
  if(!viewer){fallback();return}
  try{
   viewer.load(model,i,s);populate()
   $('view').hidden=false;$('layers').disabled=false;show()
   requestAnimationFrame(()=>{if(seq===sequence&&viewer){$('still').hidden=true;notify('')}})
  }catch(err){console.error(err);fallback()}
 }
 function local(){
  if(seq!==sequence)return
  try{display(prepare(i,s,lod))}catch(e){notify('Chưa dựng được cây. Hãy chọn lại dáng.');console.error(e)}
 }
 worker?.terminate()
 try{
  worker=new Worker(new URL('./worker.js?v=rau-2',import.meta.url),{type:'module'})
  worker.onmessage=({data})=>{if(seq===sequence){worker.terminate();display(data)}}
  worker.onerror=()=>{if(seq===sequence){worker.terminate();local()}}
  worker.postMessage([i,s,lod])
 }catch{setTimeout(local,16)}
}
$('layers').onclick=()=>{
 $('settings').hidden=!$('settings').hidden
 $('layers').setAttribute('aria-expanded',!$('settings').hidden)
}
$('restore').onclick=()=>{hidden.clear();populate();part='';show();buttons();hidePanel()}
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#settings,#layers'))hidePanel()})
$('spin').onclick=()=>spin(!rotate)
$('reset').onclick=()=>{spin(false);show()}
$('view').ondblclick=$('reset').onclick
function zoom(f){
 if(viewer)viewer.zoom(f)
 else {stillZoom=Math.min(3.5,Math.max(.65,stillZoom*f));$('poster').style.transform='scale('+stillZoom+')'}
}
$('plus').onclick=()=>zoom(1.29);$('minus').onclick=()=>zoom(1/1.29)
$('expand').onclick=()=>{
 let on=document.body.classList.toggle('focus')
 $('expand').innerHTML=svg(on?'shrink':'expand')
 $('expand').title=on?'Thu gọn':'Toàn màn hình'
 $('expand').setAttribute('aria-label',$('expand').title)
 requestAnimationFrame(()=>viewer?.fit())
}
document.addEventListener('keydown',e=>{
 if($('modal').open)return
 if(e.key==='Escape'){if(!$('settings').hidden)hidePanel();else if(document.body.classList.contains('focus'))$('expand').click()}
 if(e.target!==$('view'))return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft')viewer?.turn(e.key==='ArrowRight'?.16:-.16)
 if(['+','='].includes(e.key))zoom(1.2)
 if(e.key==='-')zoom(1/1.2)
})
function modal(html){
 $('content').innerHTML=html
 $('modal').showModal()
}
$('info').onclick=()=>{
 let [,name,latin,type,note]=list[plant],stats=model?.stats
 modal('<h2>'+name+'</h2><em>'+latin+'</em><p>'+note+'</p><p class="data">'+type+' · '+stageNames[age]+(stats?'<br>'+stats.leaves+(plant===3?' lá chét':' lá')+' · '+stats.flowers+' hoa · '+stats.fruits+' quả':'')+'</p>')
}
$('guide').onclick=()=>modal('<h2>Khám phá vườn rau</h2><ul><li>Kéo một ngón để xoay cây. Chụm hai ngón hoặc cuộn chuột để thu phóng.</li><li>Kéo hai ngón hoặc giữ chuột phải để di chuyển khung nhìn. Chạm đúp để căn lại.</li><li>Chọn Lá, Hoa hay Quả để soi riêng một bộ phận. Chọn Hiển thị để ẩn giàn và từng lớp trên toàn cây.</li><li>Tải GLB lưu đủ các lớp của dáng hiện tại. Bạn có thể mở tệp trong Blender.</li></ul>')
$('close').onclick=()=>$('modal').close()
$('modal').onclick=e=>{if(e.target===$('modal'))$('modal').close()}
$('save').onclick=()=>{
 if(!model)return
 const bytes=glb(model,list[plant][1]+' · '+stageNames[age])
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([bytes],{type:'model/gltf-binary'}))
 a.download=list[plant][0]+'-'+['non','hoa','trai'][age]+(lod?'-lod'+lod:'')+'.glb'
 document.body.append(a);a.click();a.remove()
 setTimeout(()=>URL.revokeObjectURL(a.href),60000)
}
try{viewer=makeViewer($('view'))}catch(e){console.warn('WebGL 2',e.message)}
$('view').addEventListener('webglcontextlost',fallback)
select(plant,age)
