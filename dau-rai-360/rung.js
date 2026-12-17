'use strict';
const field=document.querySelector('canvas'),statusBox=document.querySelector('output');
async function forest(){
 let seed=192837;
 const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const variants=['non','truong-thanh','co-thu','moc-lech','rung-gia'];
 const grove=await Promise.all(variants.map(async name=>{
  const r=await fetch((location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/dau-'+name+'-lod2.glb?v=dau-3');
  if(!r.ok)throw Error('Chưa tải được cây. Thử tải lại trang.');
  return {bin:await r.arrayBuffer(),instances:[]};
 }));
 // Scatter the canopy around two clearings, then plant smaller trees at its edges.
 const places=[];
 const road=z=>8*Math.sin(z*.069);
 for(let i=0;i<160;i++){
  let x,z;
  for(let trial=0;trial<5000;trial++){
   x=random()*150-75;
   z=random()*125-62.5;
   if(Math.abs(x-road(z))<7.6+1.47*Math.cos(z*.21))continue;
   if(Math.hypot(x+23,z-13)<11||Math.hypot(x-17,z+22)<13)continue;
   if(places.every(p=>Math.hypot(x-p.x,z-p.z)>Math.max(6.25,8.49-trial*.003)))break;
  }
  places.push({x,z});
 }
 const picks=Array.from({length:160},(_,i)=>1+i%4);
 function plant(index,x,z,scale){
  const a=random()*Math.PI*2;
  const hue=(random()-.5)*.38+.13*Math.cos(x*.11-z*.045);
  grove[index].instances.push([x,0,z,scale,Math.cos(a),Math.sin(a),.77+random()*.47,hue]);
 }
 for(const {x,z} of places){
  const index=picks.splice(Math.floor(random()*picks.length),1)[0];
  plant(index,x,z,.76+random()*.45);
 }
 for(let i=0;i<40;i++){
  const z=(i%2?-1:1)*(5+Math.floor(i/2)*2.91)+random()*3;
  const x=road(z)+(i%4<2?-1:1)*(4.74+random()*3.2);
  plant(0,x,z,.51+random()*.94);
 }
 const draw=studio(field,grove[0].bin,await readGrain(grove[0].bin),grove);
 let az,el,zoom,pending;
 function render(){
  if(pending)return;
  pending=requestAnimationFrame(()=>{
   pending=0;
   const d=Math.min(devicePixelRatio,1.7,1560/Math.max(innerWidth,innerHeight));
   const w=Math.round(innerWidth*d),h=Math.round(innerHeight*d);
   if(field.width!==w||field.height!==h){field.width=w;field.height=h}
   draw({az,el,zoom:zoom*Math.max(h/16.8,w/20.1)/Math.min(h/16.8,w/20.1),y:6,pale:true});
   statusBox.hidden=true;
   field.dataset.ready=grove.reduce((n,a)=>n+a.instances.length,0);
  })
 }
 function reset(){az=-.29;el=.77;zoom=.207;render()}
 function scale(factor){zoom=Math.max(.125,Math.min(.61,zoom*factor));render()}
 const pts=new Map();
 const dist=()=>{const [a,b]=pts.values();return Math.max(1,Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY))};
 field.onpointerdown=e=>{field.setPointerCapture(e.pointerId);pts.set(e.pointerId,e)};
 field.onpointermove=e=>{
  const p=pts.get(e.pointerId);
  if(!p)return;
  const old=pts.size===2?dist():0;
  pts.set(e.pointerId,e);
  if(old)scale(dist()/old);
  else if(pts.size===1){
   az-=(e.clientX-p.clientX)*.007;
   el=Math.max(.42,Math.min(1.48,el+(e.clientY-p.clientY)*.006));
   render()
  }
 };
 field.onlostpointercapture=field.onpointercancel=field.onpointerup=e=>pts.delete(e.pointerId);
 field.onwheel=e=>{e.preventDefault();scale(Math.exp(-e.deltaY*.0013))};
 document.querySelector('#minus').onclick=()=>scale(.79);
 document.querySelector('#plus').onclick=()=>scale(1/.79);
 document.querySelector('#reset').onclick=reset;
 window.addEventListener('resize',render);
 reset()
}
forest().catch(e=>{console.error(e);statusBox.textContent=e.message});
