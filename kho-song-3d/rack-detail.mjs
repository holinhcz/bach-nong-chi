import * as T from 'three';
import {fold} from './data.mjs';
import {profileSpec} from './steel-spec.mjs';

export function steelWorkshop({box,cyl,between,mat}){
 const cache=new Map();
 const random=(()=>{let q=19403;return ()=>((q=(q*1664525+1013904223)>>>0)/4294967296);})();
 function grain(name,rgb,striation,rough,metal){
  const c=document.createElement('canvas');c.width=c.height=128;
  const ctx=c.getContext('2d'),pixels=ctx.createImageData(128,128);
  const bands=Array.from({length:128},()=>random()*2-1);
  for(let y=0;y<128;y++)for(let x=0;x<128;x++){
   const texel=(y*128+x)*4;
   const delta=(random()-.5)*12+Math.sin(x*.12+y*.04)*2+striation*bands[y];
   for(let k=0;k<3;k++)pixels.data[texel+k]=rgb[k]+delta;
   pixels.data[texel+3]=255;
  }
  ctx.putImageData(pixels,0,0);
  for(let j=0;j<44;j++){
   ctx.globalAlpha=.035+random()*.14;ctx.fillStyle=j%3?'#f4f4e9':'#2c2c26';
   ctx.fillRect(random()*128,random()*128,2+random()*23,.4+random()*1.1);
  }
  ctx.globalAlpha=1;
  const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.wrapS=map.wrapT=T.RepeatWrapping;map.anisotropy=4;
  return new T.MeshStandardMaterial({name,color:0xffffff,map,roughness:rough,metalness:metal});
 }
 const upright=grain('Thép sơn xanh, mép mòn',[43,72,92],3,.58,.22);
 const beam=grain('Dầm sơn cam công nghiệp',[160,96,47],4,.54,.25);
 const raw=grain('Thép đen, vân cán',[56,66,73],10,.51,.40);
 const zinc=grain('Thép mạ kẽm',[139,154,157],9,.44,.42);
 const inox=grain('Inox xước',[158,175,182],11,.33,.50);
 const edge=mat('#a0aeb6',.41,.45),inside=mat('#2b4251',.70,.20),dark=mat('#262f37',.78,.14),safety=mat('#e4b63f',.54,.15),white=mat('#e8e9d7',.68,.08);
 const mesh=(parent,g,m,x=0,y=0,z=0)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);parent.add(o);return o;};
 function pathRect(x,y,w,h,r=0){
  const p=new T.Shape();p.moveTo(x+r,y);p.lineTo(x+w-r,y);p.quadraticCurveTo(x+w,y,x+w,y+r);
  p.lineTo(x+w,y+h-r);p.quadraticCurveTo(x+w,y+h,x+w-r,y+h);p.lineTo(x+r,y+h);
  p.quadraticCurveTo(x,y+h,x,y+h-r);p.lineTo(x,y+r);p.quadraticCurveTo(x,y,x+r,y);p.closePath();return p;
 }
 function surface(shape,depth){
  return new T.ExtrudeGeometry(shape,{depth,steps:1,bevelEnabled:false,curveSegments:8});
 }
 // Slots are actual openings through a 2.6 mm wall, not printed dots.
 const ht=3.38,L=1.047,W=.718,web=pathRect(-.047,.064,.094,ht,.003);
 for(let j=0;j<46;j++){
  const y=.125+j*.070;
  const hole=new T.Path();
  hole.moveTo(-.012,y+.015);hole.lineTo(-.012,y+.001);hole.lineTo(-.006,y-.006);
  hole.lineTo(.006,y-.006);hole.lineTo(.012,y+.001);hole.lineTo(.012,y+.015);
  hole.lineTo(.006,y+.020);hole.lineTo(-.006,y+.020);hole.closePath();web.holes.push(hole);
 }
 const postFace=surface(web,.0026),shelfLabel=new Map();
 const foot=(p,x,z)=>{
  box(p,x,.037,z,.188,.018,.202,dark);
  box(p,x,.051,z,.178,.013,.192,upright);
  for(const dx of [-.066,.066])for(const dz of [-.074,.074]){
   cyl(p,x+dx,.062,z+dz,.013,.007,.013,zinc);
   const hex=new T.CylinderGeometry(.010,.010,.012,6);
   mesh(p,hex,edge,x+dx,.071,z+dz);
  }
 };
 function rack(p,face){
  for(const x of [-W,W])for(const z of [-L,L]){
   foot(p,x,z);
   mesh(p,postFace,upright,x,.004,z+Math.sign(z)*.049);
   const side=mesh(p,postFace,upright,x+Math.sign(x)*.049,.004,z);side.rotation.y=Math.PI/2;
   box(p,x-Math.sign(x)*.043,ht/2+.055,z,.006,ht,.088,inside);
   box(p,x,ht/2+.055,z-Math.sign(z)*.045,.087,ht,.006,upright);
   box(p,x,3.478,z,.095,.024,.096,dark);
  }
  for(const z of [-L,L]){
   for(const y of [.52,1.42,2.56,3.26])between(p,[-W,y,z],[W,y,z],.033,upright);
   for(const [a,b] of [[.52,1.42],[1.42,2.56],[2.56,3.26]])between(p,[-W,a,z],[W,b,z],.031,upright);
  }
  const back=-face*W;
  between(p,[back,.28,-L],[back,3.26,L],.032,upright);
  between(p,[back,3.26,-L],[back,.28,L],.028,upright);
  // A short loading-side bollard mounted to each front foot.
  for(const z of [-L,L]){
   box(p,face*.792,.157,z,.041,.25,.152,safety);
   box(p,face*.799,.077,z,.079,.019,.190,dark);
   for(const y of [.114,.197])box(p,face*.815,y,z,.007,.035,.143,dark);
  }
 }
 function label(text){
  if(shelfLabel.has(text))return shelfLabel.get(text);
  const c=document.createElement('canvas');c.width=256;c.height=96;
  const ctx=c.getContext('2d');ctx.fillStyle='#dcddd4';ctx.fillRect(0,0,256,96);
  ctx.fillStyle='#1d2c38';ctx.font='bold 49px sans-serif';ctx.fillText(text,17,59);
  for(let j=0;j<25;j++)ctx.fillRect(17+j*9,70,2+(j*7)%5,12);
  const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;
  const m=new T.MeshBasicMaterial({map,side:T.DoubleSide});shelfLabel.set(text,m);return m;
 }
 function shelf(p,y,face,id){
  for(const x of [-W,W]){
   box(p,x,y-.005,0,.098,.117,2.066,beam);
   box(p,x,y+.048,0,.104,.022,2.071,beam);
   box(p,x+Math.sign(x)*.050,y-.009,0,.008,.010,2.017,dark);
   for(const z of [-1.019,1.019]){
    box(p,x+Math.sign(x)*.057,y-.014,z,.008,.158,.082,beam);
    for(const h of [-.059,.030]){
     const o=cyl(p,x+Math.sign(x)*.066,y+h,z,.011,.012,.011,edge);o.rotation.z=Math.PI/2;
    }
   }
  }
  // Decks are removable galvanised panels with folds and raised ribs.
  for(let j=0;j<6;j++){
   const z=-.841+j*.337;
   box(p,0,y+.068,z,1.326,.014,.331,zinc).userData.fineTexture=true;
   for(const dz of [-.159,.159])box(p,0,y+.064,z+dz,1.334,.025,.012,edge);
   for(const x of [-.42,-.14,.14,.42])box(p,x,y+.078,z,.020,.007,.312,zinc);
  }
  const sticker=mesh(p,new T.PlaneGeometry(.249,.071),label(id),face*.777,y-.003,-.690);sticker.rotation.y=face*Math.PI/2;
  box(p,face*.778,y+.001,.76,.003,.034,.087,white);
 }
 function profileGeometry(spec){
  const key=JSON.stringify(spec);if(cache.has(key))return cache.get(key);
  const {type,length,width:w,height:h,wall:t}=spec;
  let shape,geo;
  if(type==='plate')geo=new T.BoxGeometry(w,h,length);
  else {
   if(type==='rod'||type==='pipe'){
    shape=new T.Shape();shape.absarc(0,0,w/2,0,Math.PI*2,false);
    if(type==='pipe'){const hole=new T.Path();hole.absarc(0,0,w/2-t,0,Math.PI*2,true);shape.holes.push(hole);}
   }else if(type==='box'){
    shape=pathRect(-w/2,-h/2,w,h,Math.min(t*1.2,.003));
    const hole=new T.Path();hole.moveTo(-w/2+t,-h/2+t);hole.lineTo(-w/2+t,h/2-t);hole.lineTo(w/2-t,h/2-t);hole.lineTo(w/2-t,-h/2+t);hole.closePath();shape.holes.push(hole);
   }else{
    shape=new T.Shape();shape.moveTo(-w/2,-h/2);shape.lineTo(w/2,-h/2);shape.lineTo(w/2,-h/2+t);shape.lineTo(-w/2+t,-h/2+t);shape.lineTo(-w/2+t,h/2);shape.lineTo(-w/2,h/2);shape.closePath();
   }
   geo=surface(shape,length);geo.translate(0,0,-length/2);
  }
  if(cache.size<120)cache.set(key,geo);
  return geo;
 }
 function stock(parent,items){
  let cursor=-.525;
  for(const i of items){
   const s=profileSpec(i),name=fold(i.material),m=name.includes('inox')?inox:name.includes('kem')?zinc:raw;
   if(!s||cursor+s.width>.620)continue;
   const g=profileGeometry(s),count=s.type==='plate'?Math.min(i.qty,3):Math.min(i.qty,12);
   const columns=s.type==='plate'?1:Math.min(4,Math.max(1,Math.floor(.30/(s.width+.005))),Math.max(1,count));
   const width=(s.width+.007)*columns;
   if(cursor+width>.645)continue;
   for(let k=0;k<count;k++){
    const layer=Math.floor(k/columns),x=cursor+s.width/2+(k%columns)*(s.width+.007),y=.092+s.height/2+layer*(s.height+.004);
    const o=mesh(parent,g,s.type==='plate'?m:[edge,m],x,y,0);
    o.name=i.code+' · '+i.size;
   }
   cursor+=width+.029;
  }
 }
 return {rack,shelf,stock};
}
