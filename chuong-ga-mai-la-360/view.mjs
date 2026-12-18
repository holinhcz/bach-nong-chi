import * as T from 'three';
import {GLTFLoader} from '../cay-xanh-360/GLTFLoader.js';
import {OrbitControls} from '../cay-xanh-360/OrbitControls.js';
const el=id=>document.getElementById(id), stage=el('stage'), menu=el('views');
const src=(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/chuong-ga-mai-la.';
for(const ext of ['glb','blend']){
 el(ext).href=src+ext+'?v=ga-la-1';
 if(window!==window.top)el(ext).hidden=true;
}
if(window!==window.top)document.querySelector('h1').hidden=true;
try{
 const scene=new T.Scene(), V=(...a)=>new T.Vector3(...a);
 const model=(await new GLTFLoader().loadAsync(el('glb').href)).scene;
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
 Object.assign(key.shadow.camera,{near:.5,far:19,left:-2.65,right:2.65,top:2.65,bottom:-2.65});
 key.shadow.mapSize.setScalar(innerWidth>590?2048:1024);
 key.shadow.normalBias=.005;key.shadow.bias=-.00015;
 const fill=new T.DirectionalLight(0xfffcf0,1.2);fill.position.set(4,3,2);
 scene.add(key,key.target,fill);
 const ground=new T.Mesh(new T.PlaneGeometry(32,32),new T.ShadowMaterial({opacity:.17}));
 ground.receiveShadow=true;ground.rotation.x=-Math.PI/2;ground.position.y=-.001;scene.add(ground);
 const cam=new T.OrthographicCamera(-1,1,1,-1,.02,55);
 const orbit=new OrbitControls(cam,renderer.domElement);
 orbit.enablePan=false;orbit.maxPolarAngle=Math.PI*.497;
 orbit.minZoom=.63;orbit.maxZoom=9;
 const find=n=>model.getObjectByName(n);
 const roof=find('Mai_la'),door=find('Cua_truot'),flap=find('Nap_o_de'),lock=find('Chot');
 const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
 const views={
   home:[[0,1.02,.41],[3.58,2.25,5.32],3.85,3.52],
   front:[[0,1.1,.26],[0,.55,6],3.13,2.94],
   top:[[0,.51,.19],[.002,6,.38],2.86,3.26],
   nest:[[.81,.69,0],[5,2.81,1.47],1.41,1.39],
   feed:[[.56,.22,1.17],[.62,2.9,4.6],1.84,1.31],
   back:[[0,1.06,.22],[-3.8,2,-5.8],3.88,3.36]
 };
 let active='home',closed=false,open=false,showRoof=true,slide=0,lid=0,req=0;
 const draw=()=>renderer.render(scene,cam);
 function pose(){
   const smooth=x=>x*x*(3-2*x);
   door.position.x=-.596*smooth(slide);
   lock.rotation.x=-Math.PI/2*smooth(Math.min(1,lid*4));
   flap.rotation.z=-1.79*smooth(Math.max(0,(lid-.25)/.75));
   roof.visible=showRoof;
   draw();
 }
 function animate(){
   req=0;
   const advance=(a,b,s)=>still?+b:Math.max(a-s,Math.min(a+s,+b));
   slide=advance(slide,closed,.055);lid=advance(lid,open,.039);
   pose();
   if(slide!==+closed||lid!==+open)req=requestAnimationFrame(animate);
 }
 function labels(){
   for(const [id,pressed,txt] of [['door',closed,closed?'Mở cửa':'Đóng cửa'],['eggs',open,open?'Đóng ổ đẻ':'Mở ổ đẻ'],['roof',!showRoof,showRoof?'Tháo mái':'Lắp mái']]){
     el(id).textContent=txt;el(id).setAttribute('aria-pressed',pressed);
   }
   if(!req)req=requestAnimationFrame(animate);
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
   active=Object.hasOwn(views,v)?v:'home';menu.value=active;
   open=active==='nest';showRoof=active!=='top';closed=false;
   const [target,direction]=views[active];
   orbit.target.set(...target);cam.position.copy(orbit.target).add(V(...direction).normalize().multiplyScalar(8));
   cam.zoom=1;orbit.update();size();labels();
 }
 el('door').onclick=()=>{closed=!closed;labels()};
 el('eggs').onclick=()=>{open=!open;labels()};
 el('roof').onclick=()=>{showRoof=!showRoof;labels()};
 el('reset').onclick=()=>setView('home');
 menu.onchange=()=>setView(menu.value);
 orbit.addEventListener('change',draw);
 el('status').textContent='Kéo để xoay · Chụm hai ngón để phóng to';
 for(const e of document.querySelectorAll('select,button'))e.disabled=false;
 setView(new URLSearchParams(location.search).get('goc'));
 pose();new ResizeObserver(size).observe(stage);
 stage.dataset.renderer='webgl';el('poster').hidden=true;
}catch(err){
 console.warn(err);
 stage.querySelector('canvas')?.remove();
 el('status').textContent='Đang hiện ảnh mẫu. Tải lại để thử mở chế độ 3D.';
}
