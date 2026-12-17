'use strict';
const field=document.querySelector('canvas'),statusBox=document.querySelector('output');
async function forest(){
 let seed=192837;
 const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const variants=['co-ta-non','co-ta-truong-thanh','co-ta-lau-nam','dau-truong-thanh','dau-moc-lech','dau-rung-gia','co-ta-non','co-ta-truong-thanh','co-ta-lau-nam'];
 const grove=await Promise.all(variants.map(async (name,i)=>{
  const r=await fetch((location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+name+(i>=6?'-lod1.glb?v=ct-2':i<3?'-lod2.glb?v=ct-2':'-lod2.glb?v=dau-2'));
  if(!r.ok)throw Error('Chưa tải được cây. Thử tải lại trang.');
  return {bin:await r.arrayBuffer(),instances:[]};
 }));
 grove[3].atlas=await readGrain(grove[3].bin);
 grove[6].atlas=await readGrain(grove[6].bin);
 const places=[];
 const road=z=>2.83*Math.sin(z*.176);
 function plant(index,x,z,scale){
  const a=random()*Math.PI*2;
  const hue=(random()-.5)*.18+.052*Math.sin(x*.11-z*.045);
  grove[index<3&&Math.hypot(x,z)<10.25?index+6:index].instances.push([x,0,z,scale,Math.cos(a),Math.sin(a),.84+random()*.41,hue]);
  places.push({x,z,r:[1.07,1.97,2.12,2.2,2.2,2.2][index]*scale});
 }
 for(let i=0;i<24;i++){
  const a=(i%12)*Math.PI/6+(i<12?.4:.157);
  const r=(i<12?18.3:24)+random()*2.4;
  plant(3+i%3,r*Math.cos(a),r*Math.sin(a),.72+random()*.241);
 }
 plant(2,-4.48,-1.78,.946);plant(1,3.66,.717,1.07);plant(0,-2.31,.14,.89);
 for(let i=0;i<173;i++){
  const index=(i+Math.floor(random()*3))%3;
  const scale=.64+random()*.587;
  const radius=[1.07,1.97,2.12][index]*scale;
  let x,z;
  for(let trial=0;trial<2000;trial++){
   x=(random()-.5)*43;z=(random()-.5)*43;
   if(Math.abs(x-road(z))<1.25+radius*.616)continue;
   if(places.every(p=>Math.hypot(x-p.x,z-p.z)>(p.r+radius)*Math.max(.69,1.17-trial*.002)))break;
  }
  plant(index,x,z,scale);
 }
 const draw=studio(field,grove[0].bin,await readGrain(grove[0].bin),grove);
 let az,el,zoom,pending;
 const wind=document.querySelector("#wind");wind.onchange=render;
 function render(){
  if(pending)return;
  pending=requestAnimationFrame(()=>{
   pending=0;
   const d=Math.min(devicePixelRatio,1.7,1560/Math.max(innerWidth,innerHeight));
   const w=Math.round(innerWidth*d),h=Math.round(innerHeight*d);
   if(field.width!==w||field.height!==h){field.width=w;field.height=h}
   draw({az,el,breeze:wind.checked?performance.now()*.001:0,zoom:zoom*Math.max(h/16.8,w/20.1)/Math.min(h/16.8,w/20.1),y:3.55,pale:true});
   statusBox.hidden=true;if(wind.checked)render();
   field.dataset.ready=grove.reduce((n,a)=>n+a.instances.length,0);
  })
 }
 function reset(){az=-.23;el=.946;zoom=1.04;render()}
 function scale(factor){zoom=Math.max(.383,Math.min(2.3,zoom*factor));render()}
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
