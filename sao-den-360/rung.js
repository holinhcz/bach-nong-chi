'use strict';
const field=document.querySelector('canvas'),statusBox=document.querySelector('output');
async function forest(){
 let seed=448227;
 const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const variants=['non','truong-thanh','co-thu'];
 const grove=await Promise.all(variants.map(async name=>{
  const r=await fetch((location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/sao-'+name+'-lod2.glb?v=sao-3');
  if(!r.ok)throw Error('Chưa tải được cây. Thử tải lại trang.');
  return {bin:await r.arrayBuffer(),instances:[]};
 }));
 // Scatter the canopy around two clearings, then plant smaller trees at its edges.
 const places=[];
 const road=z=>8*Math.sin(z*.069);
 for(let i=0;i<60;i++){
  let x,z;
  for(let trial=0;trial<5000;trial++){
   x=random()*212-106;
   z=random()*175-87.5;
   if(Math.abs(x-road(z))<16.1+1.47*Math.cos(z*.21))continue;
   if(Math.hypot(x+23,z-13)<11||Math.hypot(x-17,z+22)<13)continue;
   if(places.every(p=>Math.hypot(x-p.x,z-p.z)>Math.max(14.51,20.07-trial*.003)))break;
  }
  places.push({x,z});
 }
 const picks=Array.from({length:60},(_,i)=>1+i%2);
 function plant(index,x,z,scale){
  const a=random()*Math.PI*2;
  const hue=(random()-.5)*.19+.158*Math.cos(x*.118-z*.065);
  grove[index].instances.push([x,0,z,scale,Math.cos(a),Math.sin(a),.77+random()*.47,hue]);
 }
 for(const {x,z} of places){
  const index=picks.splice(Math.floor(random()*picks.length),1)[0];
  plant(index,x*.773,z*.793,.856+random()*.429);
 }
 // Seedlings occur in groups within canopy gaps. Keep the trail clear.
 const saplings=[];
 for(let k=0;k<12;k++){
  const z0=(k-5.65)*11.44+random()*4.21;
  const side=k%2?1:-1;
  for(let j=0;j<(k%2?3:2);j++){
   for(let trial=0;trial<200;trial++){
    const z=z0+random()*11.-5.5;
    const x=road(z)+side*(5.87+random()*(trial<60?12:29));
    if(saplings.some(([a,b])=>Math.hypot(x-a,z-b)<4.84))continue;
    if(places.some(p=>Math.hypot(x-p.x*.773,z-p.z*.793)<4.1))continue;
    plant(0,x,z,.53+random()*.562);
    saplings.push([x,z]);break;
   }
  }
 }
 grove.understory=[];
 for(const tree of grove){
  for(const [x0,,z0,scale] of tree.instances){
   if(random()<.21)continue;
   let a=random()*Math.PI*2;
   const span=.55+random()*2.1;
   for(let k=0;k<7;k++){
    const d=(tree===grove[0]?1.2:2.47)*scale+random()*span;
    const x=x0+Math.cos(a)*d,z=z0+Math.sin(a)*d;
    if(Math.abs(x-road(z))>4.6)grove.understory.push([x,0,z,.54+1.26*random(),Math.cos(a),Math.sin(a),.67+random()*.61,.21*Math.cos(z*.16)]);
    a+=.21+random()*.93;
   }
  }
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
   draw({az,el,zoom:zoom*Math.max(h/16.8,w/20.1)/Math.min(h/16.8,w/20.1),y:9,pale:true});
   statusBox.hidden=true;
   field.dataset.ready=grove.reduce((n,a)=>n+a.instances.length,0);
  })
 }
 function reset(){az=-.22;el=.804;zoom=.183;render()}
 function scale(factor){zoom=Math.max(.084,Math.min(.61,zoom*factor));render()}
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
