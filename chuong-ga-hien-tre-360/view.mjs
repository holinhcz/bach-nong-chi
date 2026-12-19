import * as T from 'three';
import {GLTFLoader} from '../cay-xanh-360/GLTFLoader.js';
import {OrbitControls} from '../cay-xanh-360/OrbitControls.js';
const el=id=>document.getElementById(id), stage=el('stage'), menu=el('views');
const src=(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/8e7c59d90e8392dfbfb8bf945d9b233c0adab26f/':'../')+'thu-vien-3d/tep/chuong-ga-hien-tre.';
const yard=document.body.hasAttribute('data-yard');
const coopUrl=new URL(src+'glb',location.href);

if(!yard)for(const ext of ['glb','blend']){
 el(ext).href=src+ext;
 if(window!==window.top)el(ext).hidden=true;
}
if(window!==window.top)document.querySelector('h1').hidden=true;
try{
 const scene=new T.Scene(), V=(...a)=>new T.Vector3(...a);
 const loader=new GLTFLoader();
 const received=[0,0];
 function load(url,index){
   return loader.loadAsync(url,e=>{
     if(stage.dataset.renderer==='photo')return;
     received[index]=e.loaded;
     el('status').textContent='Đang tải 3D · '+((received[0]+received[1])/1e6).toFixed(1)+' MB';
   });
 }
 const [coop,house]=await Promise.all([load(coopUrl.href,0),yard?load(new URL('nha-dat-hien-tre.glb',coopUrl).href,1):null]);
 const model=coop.scene;
 if(yard){
   model.position.set(6.04,0,1.44);
   scene.add(house.scene);
   house.scene.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true});
   house.scene.getObjectByName('Cua_trai').rotation.y=-1.38;
   house.scene.getObjectByName('Cua_phai').rotation.y=1.38;
   house.scene.getObjectByName('Then_truot').visible=false;
 }
 const renderer=new T.WebGLRenderer({antialias:true,alpha:false,powerPreference:'low-power'});
 renderer.outputColorSpace=T.SRGBColorSpace;
 renderer.toneMapping=T.ACESFilmicToneMapping;
 renderer.toneMappingExposure=1.13;
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.7));
 renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.domElement.setAttribute('aria-label','Xoay và phóng to chuồng gà');
 stage.append(renderer.domElement);
 scene.background=new T.Color(0xeee9df);
 model.traverse(o=>{
   if(!o.isMesh)return;
   o.castShadow=o.receiveShadow=true;
   if(o.material.map)o.material.map.anisotropy=Math.min(6,renderer.capabilities.getMaxAnisotropy());
 });
 scene.add(model,new T.HemisphereLight(0xfff6eb,0xe4d5bf,1.99));
 const key=new T.DirectionalLight(0xffecd0,2.25);
 key.position.set(-4,7,5);key.target.position.set(0,1,0);key.castShadow=true;
 Object.assign(key.shadow.camera,{near:.5,far:19,left:-3.5,right:3.5,top:3.5,bottom:-3.5});
 if(yard){
   key.position.set(-3,10,9);
   key.target.position.set(.8,1,0);
   Object.assign(key.shadow.camera,{near:.5,far:29,left:-10,right:10,top:10,bottom:-10});
 }
 key.shadow.mapSize.setScalar(innerWidth>590?2048:1024);
 key.shadow.normalBias=.005;key.shadow.bias=-.00015;
 const fill=new T.DirectionalLight(0xfffcf0,1.2);fill.position.set(4,3,2);
 scene.add(key,key.target,fill);
 const ground=new T.Mesh(new T.PlaneGeometry(32,32),new T.ShadowMaterial({opacity:.17}));
 ground.receiveShadow=true;ground.rotation.x=-Math.PI/2;ground.position.y=-.001;scene.add(ground);
 const cam=new T.OrthographicCamera(-1,1,1,-1,.02,55);
 const orbit=new OrbitControls(cam,renderer.domElement);
 orbit.enablePan=yard;orbit.maxPolarAngle=Math.PI*.497;
 orbit.minZoom=.63;orbit.maxZoom=9;
 const find=n=>model.getObjectByName(n);
 const roof=find('Mai_la'),door=find('Cua_phen'),latch=find('Chot');
 const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
 const views=yard?{
   home:[[1.84,2.12,-.6],[0,4.18,24.6],13.58,6.48],
   near:[[4.65,1.14,1.6],[3.99,5.86,14.4],8.02,4.68],
   plan:[[1.84,0,-.88],[0,20,.12],13.58,10.28]
 }:{
   home:[[0,1.08,.25],[3.4,2.92,5.67],5.46,4.16],
   front:[[0,1.13,.26],[0,1.23,6],4.37,3.34],
   top:[[0,.6,.48],[.01,6,.5],3.82,3.81],
   nest:[[1.29,.55,-.09],[.03,6,1.6],1.02,1.89],
   feed:[[.87,.1,1.45],[.54,3.2,4.6],1.08,.61],
   back:[[0,1,0],[-3.8,2,-5.8],5.26,3.6]
 };
 let active='home',closed=false,showRoof=true,slide=0,req=0;
 const draw=()=>renderer.render(scene,cam);
 function pose(){
   const smooth=x=>x*x*(3-2*x);
   const phase=1-slide;
   if(latch)latch.rotation.z=Math.PI*.5*smooth(Math.min(1,phase*3));
   door.rotation.y=-1.49*smooth(Math.max(0,(3*phase-1)/2));
   roof.visible=showRoof;
   draw();
 }
 let last=0;
 function animate(){
   req=0;
   const target=+closed;
   const step=still?1:Math.min(1,(performance.now()-last)/640);
   last=performance.now();
   slide=Math.max(slide-step,Math.min(slide+step,target));
   pose();
   if(slide!==+closed)req=requestAnimationFrame(animate);
 }
 function labels(){
   for(const [id,pressed,txt] of [['door',closed,closed?'Mở cửa':'Đóng cửa'],['roof',!showRoof,(showRoof?'Tháo mái':'Lắp mái')+(yard?' chuồng':'')]]){
     el(id).textContent=txt;el(id).setAttribute('aria-pressed',pressed);
   }
   if(!req){last=performance.now();req=requestAnimationFrame(animate)}
 }
 function size(){
   const w=stage.clientWidth,h=stage.clientHeight;
   if(!w||!h)return;
   renderer.setSize(w,h,false);
   const top=document.querySelector('header').getBoundingClientRect().bottom+5;
   const bottom=h-document.querySelector('footer').getBoundingClientRect().top+5;
   const [,,width,height]=views[active];
   const scale=Math.max(width/w,height/Math.max(100,h-top-bottom));
   const shift=(top-bottom)*scale*.5;
   Object.assign(cam,{left:-w*scale/2,right:w*scale/2,top:h*scale/2+shift,bottom:-h*scale/2+shift});
   cam.updateProjectionMatrix();draw();
 }
 function setView(v){
   active=Object.hasOwn(views,v)?v:'home';if(yard){
     for(const k of Object.keys(views))el(k).setAttribute('aria-pressed',k===active);
   }else menu.value=active;
   showRoof=!['top','nest'].includes(active);closed=active==='back';
   const [target,direction]=views[active];
   orbit.target.set(...target);cam.position.copy(orbit.target).add(V(...direction).normalize().multiplyScalar(yard?20:8));
   cam.zoom=1;orbit.update();size();labels();
 }
 el('door').onclick=()=>{closed=!closed;labels()};
 el('roof').onclick=()=>{showRoof=!showRoof;labels()};
 el('reset').onclick=()=>setView('home');
 if(yard){
   for(const k of Object.keys(views))el(k).onclick=()=>setView(k);
   el('roof').textContent='Tháo mái chuồng';
 }else menu.onchange=()=>setView(menu.value);
 orbit.addEventListener('change',draw);
 el('status').textContent=yard?'Khung chuồng 3,2 × 2 m · Mái nhà rộng 7,64 m':'3,2 × 2 m · Kéo để xoay, chụm để thu nhỏ';
 for(const e of document.querySelectorAll('select,button'))e.disabled=false;
 const requested=new URLSearchParams(location.search).get('goc');
 setView(yard&&requested!=='plan'?el('poster').dataset.angle:requested);
 pose();new ResizeObserver(size).observe(stage);
 stage.dataset.renderer='webgl';el('poster').hidden=true;
}catch(err){
 console.warn(err);
 stage.querySelector('canvas')?.remove();
 stage.dataset.renderer='photo';
 window.showPhoto();
}
