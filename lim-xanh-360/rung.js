'use strict';
const field=document.querySelector('canvas'),statusBox=document.querySelector('output');
async function forest(){
 let seed=192837;
 const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const variants=['than-tru','tan-o','song-than'];
 const grove=await Promise.all(variants.map(async name=>{
  const r=await fetch((location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/lim-'+name+'-lod2.glb?v=lim-3');
  if(!r.ok)throw Error('Chưa tải được cây. Thử tải lại trang.');
  return {bin:await r.arrayBuffer(),instances:[]};
 }));
 // Keep a winding footpath open and vary plant spacing on both banks.
 const road=z=>8*Math.sin(z*.069);
 const places=[];

 for(let i=0;i<90;i++){
  const jitter=random();
  const scale=.76+.37*random();
  const angle=random()*Math.PI*2;
  const hue=(random()-.5)*.3;
  let x,z;
  for(let trial=0;;trial++){
   if(trial===5000)throw Error('Không đủ chỗ trồng cây.');
   x=random()*274-137;z=random()*215-107.5;
   if(Math.abs(x-road(z))<16.4+1.55*Math.sin(z*.32))continue;
   if(places.every(p=>Math.hypot(x-p.x,z-p.z)>Math.max(17.3,23.5-trial*.029)))break;
  }
  places.push({x,z,score:Math.abs(x-road(z))+jitter*43,
   transform:[x,0,z,scale,Math.cos(angle),Math.sin(angle),.84+random()*.27,hue]});
 }
 // Tall clear boles border the trail. Mix the remaining trees beyond the first row.
 places.sort((a,b)=>a.score-b.score);
 const rest=[...Array(15).fill(0),...Array(30).fill(2),...Array(30).fill(1)];
 for(let i=0;i<places.length;i++){
  const index=i<15?0:rest.splice(Math.floor(random()*rest.length),1)[0];
  grove[index].instances.push(places[i].transform);
 }
 if(grove.some(item=>item.instances.length!==30))throw Error("Số lượng cây không đúng.");
 const bitmap=await readGrain(grove[0].bin);
 let draw;
 try{draw=studio(field,grove[0].bin,bitmap,grove)}finally{bitmap.close?.()}
 let az,el,zoom,pending;
 const canopy=document.querySelector("#canopy");
 function render(){
  if(pending)return;
  pending=requestAnimationFrame(()=>{
   pending=0;
   const d=Math.min(devicePixelRatio,1.7,1560/Math.max(innerWidth,innerHeight));
   const w=Math.round(innerWidth*d),h=Math.round(innerHeight*d);
   if(field.width!==w||field.height!==h){field.width=w;field.height=h}
   draw({az,el,hidden:canopy.checked?[]:['Leaves'],zoom:zoom*Math.max(h/16.8,w/20.1)/Math.min(h/16.8,w/20.1),y:12.5,pale:true});
   statusBox.hidden=true;
   field.dataset.ready=grove.reduce((n,a)=>n+a.instances.length,0);
  })
 }
 function reset(){az=-.29;el=.77;zoom=.118;render()}
 function scale(factor){zoom=Math.max(.043,Math.min(.49,zoom*factor));render()}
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
 document.querySelector('#tactical').onclick=()=>{az=-.52;el=56*Math.PI/180;zoom=.11;render()};
 canopy.onchange=render;
 window.addEventListener('resize',render);
 reset()
}
forest().catch(e=>{console.error(e);statusBox.textContent=e.message});
