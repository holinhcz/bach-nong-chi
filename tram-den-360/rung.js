'use strict';
const field=document.querySelector('canvas'),statusBox=document.querySelector('output');
async function forest(){
 let seed=192837;
 const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const variants=['than-thang','tan-rong','don-sang'];
 const grove=await Promise.all(variants.map(async name=>{
  const r=await fetch((location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/tram-'+name+'-lod2.glb?v=tram-3');
  if(!r.ok)throw Error('Chưa tải được cây. Thử tải lại trang.');
  return {bin:await r.arrayBuffer(),instances:[]};
 }));
 // Keep a winding footpath open and vary plant spacing on both banks.
 const road=z=>3.2*Math.sin(z*.167);
 const places=[];

 for(let i=0;i<90;i++){
  const jitter=random();
  const scale=.76+.37*random();
  const angle=random()*Math.PI*2;
  const hue=(random()-.5)*.3;
  let x,z;
  for(let trial=0;;trial++){
   if(trial===5000)throw Error('Không đủ chỗ trồng cây.');
   x=random()*112-56;z=random()*85-42.5;
   if(Math.abs(x-road(z))<6.4+.62*Math.sin(z*.32))continue;
   if(places.every(p=>Math.hypot(x-p.x,z-p.z)>Math.max(6.8,9.3-trial*.011)))break;
  }
  places.push({x,z,score:Math.abs(x-road(z))+jitter*16,
   transform:[x,0,z,scale,Math.cos(angle),Math.sin(angle),.84+random()*.27,hue]});
 }
 // Tall clear boles border the trail. Mix the remaining trees beyond the first row.
 places.sort((a,b)=>a.score-b.score);
 const rest=[...Array(15).fill(0),...Array(30).fill(2),...Array(30).fill(1)];
 for(let i=0;i<places.length;i++){
  const index=i<15?0:rest.splice(Math.floor(random()*rest.length),1)[0];
  const {x,z,transform}=places[i];
  if(index===2 && Math.abs(x-road(z))<13){
   // Tilt the long side of the crown away from the trail.
   const heading=(x>road(z)?0:Math.PI)+.45*transform[5];
   transform[4]=Math.cos(heading);
   transform[5]=Math.sin(heading);
  }
  grove[index].instances.push(transform);
 }
 if(grove.some(item=>item.instances.length!==30))throw Error("Số lượng cây không đúng.");
 const bitmap=await readGrain(grove[0].bin);
 let draw;
 try{draw=studio(field,grove[0].bin,bitmap,grove)}finally{bitmap.close?.()}
 let az,el,zoom,pending,tap,peek;
 const canopy=document.querySelector("#canopy");
 function render(){
  if(pending)return;
  pending=requestAnimationFrame(()=>{
   pending=0;
   const d=Math.min(devicePixelRatio,1.7,1560/Math.max(innerWidth,innerHeight));
   const w=Math.round(innerWidth*d),h=Math.round(innerHeight*d);
   if(field.width!==w||field.height!==h){field.width=w;field.height=h}
   draw({az,el,reveal:peek,hidden:canopy.checked?[]:['Leaves'],zoom:zoom*Math.max(h/16.8,w/20.1)/Math.min(h/16.8,w/20.1),y:4.4,pale:true});
   statusBox.hidden=true;
   field.dataset.ready=grove.reduce((n,a)=>n+a.instances.length,0);
  })
 }
 function reset(){peek=null;az=-.29;el=.77;zoom=.319;render()}
 function scale(factor){peek=null;zoom=Math.max(.112,Math.min(1.41,zoom*factor));render()}
 const pts=new Map();
 const dist=()=>{const [a,b]=pts.values();return Math.max(1,Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY))};
 field.onpointerdown=e=>{field.setPointerCapture(e.pointerId);pts.set(e.pointerId,e);tap=pts.size===1?e:null};
 field.onpointermove=e=>{
  const p=pts.get(e.pointerId);
  if(!p)return;
  if(tap && Math.hypot(e.clientX-tap.clientX,e.clientY-tap.clientY)<6)return;
  tap=peek=null;
  const old=pts.size===2?dist():0;
  pts.set(e.pointerId,e);
  if(old)scale(dist()/old);
  else if(pts.size===1){
   az-=(e.clientX-p.clientX)*.007;
   el=Math.max(.42,Math.min(1.48,el+(e.clientY-p.clientY)*.006));
   render()
  }
 };
 field.onpointerup=e=>{
  if(tap && canopy.checked && pts.has(e.pointerId)){
   const rect=field.getBoundingClientRect();
   const x=(e.clientX-rect.left)/rect.width,y=(e.clientY-rect.top)/rect.height;
   const close=peek && Math.hypot((peek[0]-x)*rect.width,(peek[1]-y)*rect.height)<.2*Math.min(rect.width,rect.height);
   peek=close?null:[x,y];
   render();
  }
  pts.delete(e.pointerId);
  tap=null;
 };
 field.onlostpointercapture=field.onpointercancel=e=>{pts.delete(e.pointerId);tap=null};
 field.onwheel=e=>{e.preventDefault();scale(Math.exp(-e.deltaY*.0013))};
 document.querySelector('#minus').onclick=()=>scale(.79);
 document.querySelector('#plus').onclick=()=>scale(1/.79);
 document.querySelector('#reset').onclick=reset;
 document.querySelector('#tactical').onclick=()=>{peek=null;az=-.52;el=56*Math.PI/180;zoom=.32;render()};
 canopy.onchange=()=>{peek=null;render()};
 window.addEventListener('resize',render);
 reset()
}
forest().catch(e=>{console.error(e);statusBox.textContent=e.message});
