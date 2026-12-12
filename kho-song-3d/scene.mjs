import * as T from 'three';
import {PenRaster} from './raster.mjs';
import {steelWorkshop} from './rack-detail.mjs';
import {bays,bins,misc,storage,office,layout,facePoint,accessPath,total,forBin,rackOf,fold} from './data.mjs';
export function warehouse(onPick){
 const stage=document.getElementById('stage'),root=document.getElementById('viewport'),overlay=document.getElementById('labels'),msg=document.getElementById('load-label');
 const scene=new T.Scene();scene.background=new T.Color('#313b43');
 const cam=new T.OrthographicCamera(-1,1,1,-1,.03,95),target=new T.Vector3(0,.30,.15);
 let r,mode;
 try{r=new T.WebGLRenderer({antialias:true,powerPreference:'low-power',alpha:false});r.setPixelRatio(Math.min(devicePixelRatio||1,1.55));r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.22;mode='webgl'}
 catch{r=new PenRaster(T);r.sunStyle={value:true};r.maxSide=690;mode='canvas'}
 root.append(r.domElement);
 scene.add(new T.HemisphereLight('#edf6ff','#a29c93',2.50));
 for(const [xyz,col,power] of [[[-4,12,5],'#fff1da',2.25],[[5,7,-8],'#e6e9ed',1.08]]){
  const l=new T.DirectionalLight(col,power);l.position.set(...xyz);scene.add(l);
 }
 const paint=new Map();
 function mat(col,rough=.72,metal=0){
  const id=col+rough+metal;if(!paint.has(id))paint.set(id,new T.MeshStandardMaterial({color:col,roughness:rough,metalness:metal}));return paint.get(id);
 }
 const cube=new T.BoxGeometry(),ball=new T.SphereGeometry(1,10,7),roll=new T.CylinderGeometry(1,1,1,12);
 const steel=mat('#424d50',.62,.24),outer=mat('#717571'),beam=mat('#bb6634',.56,.15),deck=mat('#939998',.53,.23),edge=mat('#565e5c'),dark=mat('#363e3e');
 function put(g,k,x,y,z,a,b,c,m){
  const o=new T.Mesh(k,m);o.scale.set(a,b,c);o.position.set(x,y,z);g.add(o);return o;
 }
 const box=(g,...args)=>put(g,cube,...args);
 const cyl=(g,...args)=>put(g,roll,...args);
 const round=(g,...args)=>put(g,ball,...args);
 const floor=new T.Group();scene.add(floor);
 const {halfWidth:W0,halfDepth:L0,gate:gateZ,front,rear}=layout;
 box(floor,0,-.19,0,2*W0,.38,2*L0,mat('#656360'));
 let random=89;const rand=()=>((random=(random*1664525+1013904223)>>>0)/4294967296);
 const surface=document.createElement('canvas');surface.width=surface.height=256;const ctx=surface.getContext('2d');
 const grain=ctx.createImageData(256,256);
 for(let i=0;i<65536;i++){const t=(rand()-.5)*25+(rand()>.998?-24:0);grain.data.set([191+t,194+t,188+t,255],i*4);}
 ctx.putImageData(grain,0,0);
 for(let i=0;i<125;i++){ctx.fillStyle=i%2?'#44403813':'#f3e7cd24';ctx.beginPath();ctx.ellipse(rand()*256,rand()*256,1+rand()*8,.25+rand()*2,rand()*Math.PI,0,2*Math.PI);ctx.fill();}
 const texture=new T.CanvasTexture(surface);texture.colorSpace=T.SRGBColorSpace;texture.wrapS=texture.wrapT=T.RepeatWrapping;texture.repeat.set(4,4);
 const concrete=new T.MeshStandardMaterial({color:'#c5c9c4',map:texture,roughness:.94});
 box(floor,0,-.009,0,2*W0-.07,.025,2*L0-.07,concrete).userData.fineTexture=true;
 const joint=mat('#a3a7a3');
 for(const x of [-8,-4,0,4,8])box(floor,x,.005,0,.018,.005,2*L0-.10,joint);
 for(const z of [-9.6,-4.8,0,4.8,9.6])box(floor,0,.005,z,2*W0-.10,.005,.018,joint);
 const goldLine=mat('#b88d3d'),aisleColor=mat('#b6bdbb');
 const laneLo=rear,laneHi=front,roadW=2.18;
 box(floor,0,.019,(front+gateZ)/2,2.74,.012,gateZ-front+.16,aisleColor);
 for(const x of [-1.39,1.39])box(floor,x,.029,(front+gateZ)/2,.045,.011,gateZ-front,goldLine);
 for(const side of [-1,1]){
  const x=side*layout.aisle,mid=(laneLo+laneHi)/2,len=laneHi-laneLo;
  box(floor,x,.019,mid,roadW,.012,len,aisleColor);
  for(const off of [-roadW/2,roadW/2])box(floor,x+off,.029,mid,.046,.010,len,goldLine);
  for(let k=0;k<8;k++)box(floor,x,.030,laneLo+.92+k*1.81,.061,.009,.58,goldLine);
 }
 for(const z of [front,rear]){
  box(floor,0,.020,z,17.02,.012,1.30,aisleColor);
  for(const off of [-.64,.64])for(let k=0;k<22;k++)box(floor,-8.12+k*.77,.031,z+off,.46,.010,.038,goldLine);
 }
 const lanePalette={B:mat('#9aa7a1'),C:mat('#98a5ae'),D:mat('#b3a192')};
 for(const [index,key] of ['B','C','D'].entries())box(floor,(index-1)*6.65,.018,-.90,2.23,.012,13.12,lanePalette[key]);
 for(const m of misc){
  box(floor,m.x,.019,m.z,3.70,.012,2.65,mat('#b49d76'));
  for(const x of [-1.78,1.78])box(floor,m.x+x,.029,m.z,.039,.011,2.47,goldLine);
 }
 // The opposite front corner is kept clear for unloading, not a fourth Tùm lum.
 box(floor,6.65,.020,9.26,4.53,.012,4.70,mat('#888a83'));
 for(const x of [4.42,8.88])for(let j=0;j<6;j++)box(floor,x,.031,7.32+j*.77,.049,.010,.43,goldLine);
 for(const z of [6.96,11.56])for(let j=0;j<6;j++)box(floor,4.76+j*.75,.031,z,.43,.010,.049,goldLine);
 for(const side of [-1,1]){
  box(floor,side*(W0-.095),.28,0,.18,.56,2*L0-.20,outer);
  box(floor,side*(W0+1.50)/2,.20,L0-.11,W0-1.60,.40,.16,outer);
  for(const x of [1.46,W0-.12])box(floor,side*x,.50,L0-.13,.15,1,.19,steel);
 }
 box(floor,0,.62,-L0+.14,2*W0-.1,1.24,.20,outer);
 for(let k=0;k<19;k++){
  const x=-10.74+k*1.19;
  box(floor,x,.63,-L0+.26,.076,1.25,.076,edge);
  if(k<18){box(floor,x+.595,.55,-L0+.25,1.05,.73,.030,mat('#858982'));for(let j=0;j<6;j++)box(floor,x+.20+j*.15,.55,-L0+.222,.023,.70,.012,edge);}
 }
 for(let j=0;j<12;j++)box(floor,-1.15+j*.21,.031,gateZ,.105,.011,.57,goldLine);
 for(const x of [-1.37,1.37]){
  box(floor,x,1.14,L0-.09,.14,2.27,.16,steel);
  box(floor,x,.24,L0-.40,.20,.47,.20,beam);
 }
 box(floor,0,2.28,L0-.09,2.87,.14,.18,steel);
 const stateMat={ok:mat('#71958a'),empty:mat('#85857d'),selected:mat('#f49b38'),path:mat('#39a8de')};
 const content=new T.Group(),routes=new T.Group();scene.add(content,routes);
 const flatAreas=[...misc,storage],footprints=[...bays,...flatAreas];
 const records={},bayRecords={},hits=[];let active=bins[60];
 function between(g,a,b,width,m){
  const A=new T.Vector3(...a),B=new T.Vector3(...b),dir=B.clone().sub(A);const o=box(g,...A.addScaledVector(dir,.5).toArray(),width,dir.length(),width,m);
  o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),dir.normalize());return o;
 }
 const workshop=steelWorkshop({box,cyl,between,mat});
 for(const bay of bays){
  const part=new T.Group();part.position.set(bay.x,0,bay.z);part.rotation.y=bay.turn;scene.add(part);
  const tile=box(part,0,.027,0,1.80,.025,2.19,stateMat.empty);
  const W=.72,L=1.05,height=3.52,detailed=bay.id==='D2';
  if(detailed)workshop.rack(part,bay.face);else {
  for(const x of [-W,W])for(const z of [-L,L]){
   box(part,x,height/2,z,.082,height,.082,steel);
   box(part,x,.032,z,.18,.034,.18,edge);
   for(const dz of [-.054,.054])box(part,x+.055,.054,z+dz,.025,.023,.025,dark);
   box(part,x+Math.sign(x)*.038,height/2,z,.012,height,.048,edge);
   box(part,x,height+.025,z,.101,.053,.101,dark);
   for(let j=0;j<5;j++)box(part,x+(x>0?.044:-.044),.40+.63*j,z,.010,.044,.028,dark);
  }
  for(const z of [-L,L]){
    for(const y of [.42,1.39,2.40,3.34])box(part,0,y,z,1.42,.030,.035,edge);
    for(const [v,w] of [[.42,1.39],[1.39,2.40],[2.40,3.34]])between(part,[-W,v,z],[W,w,z],.033,steel);
  }
  // A high rear stiffener, leaving the service face open.
  between(part,[-bay.face*W,.18,-L],[-bay.face*W,3.42,L],.050,steel);}
  const tag=document.createElement('button');tag.className='bintag rack-tag';tag.dataset.zone=bay.row;tag.type='button';
  tag.onclick=()=>onPick(bay.id+'-'+(active?.tier??1),true);overlay.append(tag);tag.textContent=bay.id;
  bayRecords[bay.id]={tile,tag};
  for(const b of bins.filter(b=>b.bay===bay.id)){
   const y=b.y;
   if(detailed)workshop.shelf(part,y,b.face,b.id);else {
   for(const x of [-W,W])box(part,x,y,0,.094,.10,2.11,beam);
   for(const z of [-L,L])box(part,0,y,z,1.44,.093,.12,steel);
   for(let j=0;j<4;j++)box(part,0,y+.057,-.78+j*.52,1.36,.030,.509,deck);
   for(const z of [-.68,0,.68])box(part,0,y+.024,z,1.39,.034,.047,edge);}
   const baton=box(part,b.face*.775,y+.02,0,.028,.086,.55,stateMat.empty);
   const selection=detailed?box(part,b.face*.822,y+.040,0,.010,.026,1.95,stateMat.selected):box(part,0,y+.086,0,1.31,.016,2.01,stateMat.selected);selection.visible=false;
   const h=box(new T.Group(),b.x,y+.275,b.z,1.67,.55,2.10,steel);h.rotation.y=bay.turn;h.updateMatrixWorld(true);h.userData.id=b.id;hits.push(h);
   const stock=new T.Group();stock.position.set(b.x,y,b.z);stock.rotation.y=bay.turn;content.add(stock);
   records[b.id]={baton,selection,stock,detailed};
  }
 }
 // Three separately selectable one-deck stands. No hidden tiers or generated subdivisions.
 for(const b of misc){
  const part=new T.Group();part.position.set(b.x,0,b.z);scene.add(part);
  const tile=box(part,0,.028,0,2.27,.025,2.40,mat('#aa9975'));
  for(const x of [-.84,.84])for(const z of [-1.02,1.02]){
   box(part,x,.47,z,.105,.94,.10,steel);box(part,x,.045,z,.18,.067,.17,edge);
  }
  for(const x of [-.84,.84])box(part,x,b.y,0,.105,.119,2.11,beam);
  for(const z of [-1.02,1.02])box(part,0,b.y,z,1.67,.13,.107,beam);
  for(let j=0;j<7;j++)box(part,0,b.y+.067,-.91+j*.302,1.60,.046,.273,deck);
  const baton=box(part,-.903,b.y+.06,0,.026,.098,.57,stateMat.empty);
  const selection=box(part,0,b.y+.094,0,1.55,.016,2.00,stateMat.selected);selection.visible=false;
  const h=box(new T.Group(),b.x,.45,b.z,1.94,.90,2.16,steel);h.updateMatrixWorld(true);h.userData.id=b.id;hits.push(h);
  const tag=document.createElement('button');tag.className='bintag misc-tag';tag.type='button';tag.onclick=()=>onPick(b.id,true);tag.textContent=b.display;overlay.append(tag);
  bayRecords[b.id]={tile,tag};const stock=new T.Group();stock.position.set(b.x,b.y,b.z);content.add(stock);
  records[b.id]={baton,selection,stock};
 }
 // Roof-off private office: low walls by the viewer, taller window wall along the perimeter.
 const b=storage,room=new T.Group(),hw=office.width/office.scaleX/2,hd=office.depth/office.scaleZ/2,door=office.door/office.scaleZ;
 room.position.set(b.x,0,b.z);room.rotation.y=Math.PI;room.scale.set(office.scaleX,1,office.scaleZ);scene.add(room);
 const plaster=mat('#c2d0ca'),frame=mat('#316271',.53,.18),sill=mat('#769298'),wood=mat('#b47e4f',.55),shadeWood=mat('#855b40');
 const screen=mat('#182f39',.43),blue=mat('#426575'),paper=mat('#eef4e5'),gold=mat('#d4a258'),gray=mat('#314b4e');
 const tile=box(room,-hw-.13,.043,0,.36,.026,door-.04,stateMat.empty);
 box(room,0,.039,0,2*hw,.079,2*hd,frame);
 for(let j=0;j<11;j++) box(room,0,.083,-1.91+j*.382,2.88,.025,.370,mat(j%3===0?'#c9b48f':j%3===1?'#bda47f':'#c2ae88'));
 const doorWall=(hd-door/2);
 for(const sign of [-1,1]){
  box(room,-hw,.31,sign*(door/2+doorWall/2),.10,.51,doorWall,plaster);
  box(room,-hw,.79,sign*door/2,.10,1.43,.085,frame);
 }
 // Rear partition shields the office from the small-material stands.
 box(room,0,.56,-hd,2*hw,1.01,.105,plaster);
 box(room,0,1.071,-hd,2*hw,.052,.13,sill);
 // Low front cutaway keeps the chair visible. Side wall has actual open panes.
 box(room,0,.30,hd,2*hw,.44,.095,plaster);
 box(room,0,.53,hd,2*hw,.045,.13,sill);
 box(room,hw,.43,0,.11,.71,2*hd,plaster);
 for(const z of [-hd,-1.02,.02,1.06,hd])box(room,hw,1.11,z,.105,.72,.070,frame);
 for(const y of [.80,1.11,1.48]) box(room,hw,y,0,.12,.038,2*hd,frame);
 // Work desk with monitor, keyboard, drawers and room to pull out the chair.
 box(room,1.00,.858,.76,.78,.062,1.59,wood);
 for(const z of [.06,1.43]) box(room,1.04,.45,z,.66,.71,.035,gray);
 box(room,1.06,.46,1.17,.62,.68,.43,shadeWood);
 for(let j=0;j<3;j++)box(room,.735,.235+j*.183,1.17,.025,.151,.388,wood);
 box(room,1.19,.907,.73,.25,.026,.28,screen);
 box(room,1.26,1.005,.73,.054,.184,.050,screen);
 box(room,1.26,1.19,.73,.045,.335,.57,screen);
 box(room,1.234,1.19,.73,.008,.29,.52,mat('#587c8c'));
 for(let j=0;j<3;j++)box(room,1.227,1.25-j*.054,.73,.005,.016,.34-j*.04,mat('#9ad4cf'));
 box(room,.88,.902,.73,.155,.022,.425,gray);
 box(room,.87,.899,1.02,.094,.021,.055,gray);
 box(room,.91,.899,.22,.23,.012,.18,paper);
 box(room,.89,.907,.22,.14,.008,.013,blue);
 const chairX=.31,chairZ=.78;
 cyl(room,chairX,.35,chairZ,.058,.43,.058,gray);
 for(let j=0;j<5;j++){
  const a=j*Math.PI*2/5;const end=[chairX+Math.cos(a)*.27,.155,chairZ+Math.sin(a)*.27];
  between(room,[chairX,.176,chairZ],end,.031,gray);
  cyl(room,end[0],.117,end[2],.033,.055,.033,gray);
 }
 box(room,chairX,.55,chairZ,.50,.090,.51,blue);
 box(room,chairX-.24,.77,chairZ,.085,.42,.47,blue);
 for(const z of [.50,1.06]){box(room,chairX,.66,z,.36,.038,.052,gray);box(room,chairX+.079,.60,z,.038,.13,.030,gray)}
 // Low cabinet and separate bench for small jobs, away from the chair and desk.
 box(room,.74,.48,-1.72,1.23,.78,.49,shadeWood);
 for(const x of [.43,1.05]) {
  box(room,x,.48,-1.46,.56,.72,.028,wood);
  box(room,x,.58,-1.44,.129,.017,.016,gray);
 }
 box(room,-.64,.74,-1.51,1.04,.048,.73,wood);
 for(const x of [-1.10,-.175])for(const z of [-1.81,-1.21])box(room,x,.41,z,.048,.64,.048,gray);
 for(const z of [-1.74,-1.28]){
  box(room,-.75,.782,z,.59,.040,.33,frame);
  for(const x of [-1.03,-.47])box(room,x,.832,z,.024,.095,.32,frame);
  for(const dz of [-.155,.155])box(room,-.75,.832,z+dz,.59,.095,.021,frame);
 }
 box(room,.97,.884,-1.70,.46,.052,.33,gray);
 for(let j=0;j<3;j++)box(room,.90-j*.08,.966,-1.73,.054,.17,.245,j===1?gold:paper);
 const baton=box(room,-hw-.055,.108,-door/2-.04,.052,.085,.23,stateMat.empty);
 const selection=box(room,-hw-.13,.060,0,.33,.012,door-.09,stateMat.selected);selection.visible=false;
 const hit=box(new T.Group(),b.x,.73,b.z,office.width,1.36,office.depth,steel);hit.updateMatrixWorld(true);hit.userData.id=b.id;hits.push(hit);
 const officeTag=document.createElement('button');officeTag.className='bintag misc-tag storage-tag';officeTag.type='button';officeTag.onclick=()=>onPick(b.id,true);officeTag.textContent='KHO · VP';overlay.append(officeTag);
 bayRecords[b.id]={tile,tag:officeTag};
 const officeStock=new T.Group();officeStock.position.set(b.x+.75*office.scaleX,.82,b.z+1.51*office.scaleZ);officeStock.rotation.y=Math.PI;officeStock.scale.set(office.scaleX,1,office.scaleZ);content.add(officeStock);
 records[b.id]={baton,selection,stock:officeStock};
 const tierTag=document.createElement('button');tierTag.className='bintag tier-tag';tierTag.type='button';
 overlay.append(tierTag);tierTag.onclick=()=>onPick(active.id,true);
 const zoneLabels=Object.fromEntries(['B','C','D'].map((k,i)=>{
  const el=document.createElement('span');el.className='map-zone';el.dataset.zone=k;el.textContent='DÃY '+k;overlay.append(el);
  return [k,{el,x:(i-1)*6.65}];
 }));
 const loading=document.createElement('span');loading.className='map-zone load-zone';loading.textContent='NHẬN HÀNG';overlay.append(loading);
 const gate=document.createElement('span');gate.className='gatelabel';gate.textContent='CỬA KHO';overlay.append(gate);
 const pickRay=new T.Raycaster(),cursor=new T.Vector2();
 const narrow=matchMedia('(max-width: 550px)');
 const defaultAngle=()=>narrow.matches?[-.17,.70]:[-.29,.78];
 let [yaw,polar]=defaultAngle();
 let zoom=1,top=true,pending=0,prevW=0,prevH=0,did=false,shown='';
 const points=new Map();let clickStart=null;
 const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
 function draw(){
  pending=0;const w=root.clientWidth,h=root.clientHeight;if(!w||!h)return;
  const ar=w/h,size=Math.max(top?13.20:12.85,(top?11.54:narrow.matches?12.64:14.26)/ar)/zoom;
  cam.left=-size*ar;cam.right=size*ar;cam.top=size;cam.bottom=-size;
  const ang=top?0:yaw,phi=top?.004:polar;
  cam.position.setFromSphericalCoords(22,phi,ang).add(target);cam.lookAt(target);cam.updateProjectionMatrix();cam.updateMatrixWorld();
  if(w!==prevW||h!==prevH){r.setSize(w,h,false);prevW=w;prevH=h;}
  try{r.render(scene,cam);msg.hidden=true;stage.dataset.ready='true';stage.dataset.renderer=mode;}
  catch(e){stage.dataset.ready='error';msg.hidden=false;msg.textContent='Không hiển thị được 3D. Vẫn có thể chọn vị trí ở danh sách.';console.warn(e);}
  stage.dataset.yaw=yaw.toFixed(3);stage.dataset.zoom=zoom.toFixed(3);
  function tag(el,x,y,z){const v=new T.Vector3(x,y,z).project(cam);el.hidden=Math.abs(v.x)>1.02||Math.abs(v.y)>1.02;el.style.left=((v.x*.5+.5)*w)+'px';el.style.top=((.5-v.y*.5)*h)+'px';}
  for(const bay of footprints){
   const el=bayRecords[bay.id].tag;
   tag(el,top||bay.misc?bay.x:bay.x+(bay.face||1)*1.08,top?0:bay===storage?1.66:bay.misc?1.24:1.16,bay.z);
  }
  if(active&&!active.misc&&!top){tierTag.textContent=active.id;const [tx,tz]=facePoint(active);tag(tierTag,tx,active.y+.27,tz);}
  else tierTag.hidden=true;
  for(const {el,x} of Object.values(zoneLabels)){if(top)tag(el,x,.06,6.12);else el.hidden=true;}
  if(top)tag(loading,6.65,.06,9.62);else loading.hidden=true;
  tag(gate,0,.18,gateZ);
 }
 function dirt(){if(!pending)pending=requestAnimationFrame(draw)}
 function setView(plan){top=plan;[yaw,polar]=defaultAngle();zoom=1;target.set(0,.30,.15);document.getElementById('iso').setAttribute('aria-pressed',String(!plan));document.getElementById('top').setAttribute('aria-pressed',String(plan));document.getElementById('office').setAttribute('aria-pressed','false');dirt();}
 const officeButton=document.getElementById('office');
 function focusOffice(){
  setView(false);target.set(storage.x,.47,storage.z);yaw=.70;polar=.72;zoom=3.8;
  document.getElementById('iso').setAttribute('aria-pressed','false');
  officeButton.setAttribute('aria-pressed','true');onPick(storage.id,false);dirt();
 }
 const scale=f=>{zoom=clamp(zoom*f,.73,6.0);dirt()};
 document.getElementById('iso').onclick=()=>setView(false);document.getElementById('top').onclick=()=>setView(true);document.getElementById('home').onclick=()=>setView(top);officeButton.onclick=focusOffice;
 document.getElementById('plus').onclick=()=>scale(1.22);document.getElementById('minus').onclick=()=>scale(1/1.22);
 function vector(){const [a,b]=points.values();return b?{d:Math.hypot(a.x-b.x,a.y-b.y),x:(a.x+b.x)/2,y:(a.y+b.y)/2}:null}
 function pan(dx,dy){const fac=(cam.top-cam.bottom)/Math.max(1,root.clientHeight),q=new T.Vector3(-dx*fac,dy*fac,0).applyQuaternion(cam.quaternion);target.add(q);target.x=clamp(target.x,-W0,W0);target.y=clamp(target.y,-2,5);target.z=clamp(target.z,-L0,L0);dirt()}
 root.onpointerdown=e=>{if(e.button!==0&&e.button!==2)return;clickStart=points.size?null:[e.clientX,e.clientY];if(points.size)did=true;else did=false;points.set(e.pointerId,{x:e.clientX,y:e.clientY});root.setPointerCapture(e.pointerId)};
 root.onpointermove=e=>{
  const prev=points.get(e.pointerId);if(!prev)return;const vec=vector(),dx=e.clientX-prev.x,dy=e.clientY-prev.y;
  points.set(e.pointerId,{x:e.clientX,y:e.clientY});const now=vector();
  if(vec&&now){did=true;if(vec.d>3&&now.d>3)scale(now.d/vec.d);pan(now.x-vec.x,now.y-vec.y);return;}
  if(!did&&clickStart&&Math.hypot(e.clientX-clickStart[0],e.clientY-clickStart[1])<6)return;
  did=true;if(top||e.shiftKey||e.buttons===2){pan(dx,dy);return}
  yaw-=dx*.011;polar=clamp(polar-dy*.011,.18,1.47);dirt();
 };
 root.onpointerup=e=>{
  const hit=!did&&clickStart&&points.size===1&&e.button===0;points.delete(e.pointerId);
  if(!hit)return;
  const rect=root.getBoundingClientRect();cursor.set(((e.clientX-rect.left)/rect.width)*2-1,-((e.clientY-rect.top)/rect.height)*2+1);
  pickRay.setFromCamera(cursor,cam);const nearest=pickRay.intersectObjects(hits,false)[0];
  if(nearest){const slot=rackOf(nearest.object.userData.id);onPick(top&&!slot.misc?slot.bay+'-'+(active.tier??1):slot.id,true);}
 };
 for(const k of ['lostpointercapture','pointercancel'])root.addEventListener(k,e=>points.delete(e.pointerId));
 root.oncontextmenu=e=>e.preventDefault();
 root.addEventListener('wheel',e=>{e.preventDefault();scale(Math.exp(-e.deltaY*.0016))},{passive:false});
 root.addEventListener('keydown',e=>{if(e.key==='+'||e.key==='='){scale(1.22);return}if(e.key==='-'){scale(1/1.22);return}
  const xy={ArrowLeft:[-.16,0],ArrowRight:[.16,0],ArrowUp:[0,-.13],ArrowDown:[0,.13]}[e.key];
  if(xy){e.preventDefault();if(top)pan(xy[0]*100,xy[1]*100);else{yaw+=xy[0];polar=clamp(polar+xy[1],.18,1.47);dirt();}}
 });
 const endMetal=mat('#899da1',.43,.37),darkCap=mat('#2e4045',.53,.27);
 function profile(gr,product,idx){
  const x=(idx-1)*.36,y=.18,z=0;
  const material=fold(product.material),m=mat(material.includes('inox')?'#a0bbc4':material.includes('kem')?'#829ba4':'#53616a',.5,.35);
  const code=product.code;
  if(code.startsWith('TAM')){
   for(let k=0;k<4;k++)box(gr,x,y+k*.032,z,.34,.022,1.28,m);
  }else if(code.startsWith('ONG')||code.startsWith('TRON')){
   for(const f of [-1,1]){
    const o=cyl(gr,x+f*.077,y,z,.064,1.91,.064,m);o.rotation.x=Math.PI/2;
    for(const k of [-1,1]){const e=cyl(gr,x+f*.077,y,z+k*.958,.060,.015,.060,endMetal);e.rotation.x=Math.PI/2;if(code.startsWith('ONG')){const h=cyl(gr,x+f*.077,y,z+k*.969,.043,.013,.043,darkCap);h.rotation.x=Math.PI/2;}}
   }
  }else if(code.startsWith('V-')){
   for(const f of [-1,1]){box(gr,x+f*.068,y,z,.122,.041,1.91,m);box(gr,x+f*.068-.048,y+.043,z,.024,.11,1.91,m);}
  }else{
   for(const f of [-1,1]){
    box(gr,x+f*.077,y,z,.126,.126,1.94,m);
    for(const k of [-1,1]){
     box(gr,x+f*.077,y,z+k*.973,.123,.123,.009,endMetal);
     box(gr,x+f*.077,y,z+k*.979,.076,.076,.004,darkCap);
    }
   }
  }
 }
 function repaint(s,selected,found,paths=[]){
  const shapeKey=JSON.stringify([s.rev,selected,found,paths,s.items.map(l=>[l.id,l.bin,l.code,l.size,l.material,l.qty])]);if(shapeKey===shown)return;shown=shapeKey;
  active=rackOf(selected);
  const stockByBay=new Set(),matchesByBay=new Set((found||[]).map(id=>rackOf(id)?.bay)),routeByBay=new Set(paths.map(id=>rackOf(id)?.bay));
  for(const b of bins){
   const rec=records[b.id],items=forBin(s,b.id),has=total(items)>0;
   if(has)stockByBay.add(b.bay);
   rec.baton.material=stateMat[selected===b.id?'selected':paths.includes(b.id)?'path':has?'ok':'empty'];rec.selection.visible=selected===b.id;
   rec.stock.clear();
   if(rec.detailed){workshop.stock(rec.stock,items);continue;}
   const stock=items.flatMap(l=>Array(Math.min(3,Math.ceil(l.qty/14))).fill(l));
   for(let k=0;k<Math.min(3,stock.length);k++){
    if(b===storage)box(rec.stock,(k-1)*.12,.048,-.23,.086,.066,.17,mat('#8ea6a6',.46,.30));
    else profile(rec.stock,stock[k],k);
   }
  }
  for(const bay of footprints){
   const {tile,tag}=bayRecords[bay.id],sel=bay.id===active.bay;
   tile.material=stateMat[sel?'selected':stockByBay.has(bay.id)?'ok':'empty'];
   tag.dataset.state=stockByBay.has(bay.id)?'ok':'empty';tag.dataset.dim=String(!!found&&!matchesByBay.has(bay.id));
   tag.dataset.match=String(matchesByBay.has(bay.id));tag.dataset.route=String(routeByBay.has(bay.id));tag.setAttribute('aria-pressed',String(sel));
   tag.setAttribute('aria-label',bay.misc?bay.display+' trên mô hình':'Hàng '+bay.id+' trên mô hình');
   tag.title=(bay.misc?bay.display:bay.id)+' · '+(stockByBay.has(bay.id)?'Có hàng':'Trống');
  }
  routes.clear();
  if(paths.length){
   const h=.059,start=[0,h,gateZ],to3=([x,z])=>[x,h,z];
   cyl(routes,...start,.16,.066,stateMat.path);
   let prev=start,previousSpur=[],last='';
   for(const id of paths){
    const b=rackOf(id);if(!b||b.bay===last)continue;last=b.bay;
    const spur=accessPath(b);
    const legs=[...previousSpur.slice(0,-1).reverse(),...spur].map(to3);
    for(const q of legs){if(Math.hypot(prev[0]-q[0],prev[2]-q[2])>.02)between(routes,prev,q,.165,stateMat.path);prev=q;}
    cyl(routes,...prev,.135,.066,stateMat.path);
    previousSpur=spur;
   }
  }
  if(mode==='canvas'){r.scene=null;r.back=null;}dirt();
 }
 narrow.addEventListener('change',()=>{if(zoom===1&&!top){[yaw,polar]=defaultAngle();dirt();}});
 new ResizeObserver(dirt).observe(root);dirt();
 return {repaint,setView};
}
