'use strict';
const field=document.querySelector('canvas'),statusBox=document.querySelector('output');
async function forest(){
 let seed=192837;
 const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const variants=['non','truong-thanh','co-thu','moc-lech','rung-gia'];
 const grove=await Promise.all(variants.map(async name=>{
  const r=await fetch('../thu-vien-3d/tep/dau-'+name+'-lod2.glb?v=dau-1');
  if(!r.ok)throw Error('Chưa tải được cây. Thử tải lại trang.');
  return {bin:await r.arrayBuffer(),instances:[]};
 }));
 const picks=Array.from({length:200},(_,i)=>i%5);
 for(let r=0;r<14;r++)for(let c=0;c<15;c++){
  if((r===0||r===13)&&(c<3||c>12))continue;
  const z=(r-6.5)*9.4+(random()-.5)*7.3;
  const side=c<7?-1:c===7?(r%2?1:-1):1;
  const x=side*(7+(Math.abs(c-7)-(side===(r%2?1:-1)?0:1))*9.1+random()*6)+8*Math.sin(z*.069);
  const index=picks.splice(Math.floor(random()*picks.length),1)[0];
  const a=random()*Math.PI*2;
  grove[index].instances.push([x,0,z,.81+random()*.49,Math.cos(a),Math.sin(a),.81+random()*.39,1]);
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
