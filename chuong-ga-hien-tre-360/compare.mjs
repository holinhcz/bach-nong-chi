import * as T from 'three';
import {GLTFLoader} from '../cay-xanh-360/GLTFLoader.js';
import {OrbitControls} from '../cay-xanh-360/OrbitControls.js';
const el=id=>document.getElementById(id),stage=el('stage'),status=el('status');
const params=new URLSearchParams(location.search),solo=params.get('ban')==='game';
const v3=(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/f4cfa2bfd970906f796f55a35b2b7c5fd6d72d35/':'../')+'thu-vien-3d/tep/chuong-ga-hien-tre.glb';
if(solo){
 el('original').hidden=true;
 el('mode').href='so-sanh.html?v=game3';
 el('mode').textContent='So sánh V3';
}
const views={
 home:[[0,1.05,.27],[3.4,2.92,5.67],5.29,4.01],
 lock:[[.085,.82,1.09],[.795,.33,2.41],.96,.76],
 step:[[.14,.24,1.56],[-1.14,1.09,1.44],1.68,1.43],
 edge:[[-.91,1.62,1],[-1.94,1.28,3.3],2.5,1.83],
 top:[[0,.6,.48],[.01,6,.5],3.82,3.81],
 nest:[[1.29,.55,-.09],[.03,6,1.6],1.02,1.89],
 front:[[0,1.13,.26],[0,1.23,6],4.37,3.34],
 feed:[[.87,.1,1.45],[.54,3.2,4.6],1.08,.61],
 back:[[0,1,0],[-3.8,2,-5.8],5.26,3.6]
};
function build(model){
 const scene=new T.Scene();
 scene.background=new T.Color(0xeee9df);
 model.traverse(o=>{
   if(!o.isMesh)return;
   o.castShadow=o.receiveShadow=true;
   if(o.material.map)o.material.map.anisotropy=4;
 });
 const key=new T.DirectionalLight(0xffecd0,2.25);
 key.position.set(-4,7,5);key.target.position.set(0,1,0);key.castShadow=true;
 Object.assign(key.shadow.camera,{near:.5,far:19,left:-3.5,right:3.5,top:3.5,bottom:-3.5});
 key.shadow.mapSize.setScalar(1024);key.shadow.normalBias=.005;key.shadow.bias=-.00015;
 const fill=new T.DirectionalLight(0xfffcf0,1.2);fill.position.set(4,3,2);
 const ground=new T.Mesh(new T.PlaneGeometry(32,32),new T.ShadowMaterial({opacity:.17}));
 ground.receiveShadow=true;ground.rotation.x=-Math.PI/2;ground.position.y=-.001;
 scene.add(model,new T.HemisphereLight(0xfff6eb,0xe4d5bf,1.99),key,key.target,fill,ground);
 return {scene,latch:model.getObjectByName('Chot'),door:model.getObjectByName('Cua_phen'),roof:model.getObjectByName('Mai_la')};
}
async function start(){
 const loader=new GLTFLoader();
 const files=['chuong-ga-hien-tre-game.glb?v=game3'];
 if(!solo)files.unshift(v3);
 const panels=await Promise.all(files.map(async url=>build((await loader.loadAsync(url)).scene)));
 const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'low-power'});
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.13;
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.shadowMap.autoUpdate=false;
 renderer.setScissorTest(true);
 stage.append(renderer.domElement);
 const cam=new T.OrthographicCamera(-1,1,1,-1,.02,55);
 const orbit=new OrbitControls(cam,renderer.domElement);
 orbit.enablePan=false;orbit.maxPolarAngle=Math.PI*.497;
 orbit.minZoom=.6;orbit.maxZoom=9;
 let active='home',closed=false,off=false,stack=false,w=0,h=0,dirty=true,frame=0;
 // The peg must clear the slats before the door moves, including on reversal.
 const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
 const ease=t=>t*t*(3-2*t);
 let open=1,last=0;
 function draw(){
   frame=0;
   if(!w||!h)return;
   const goal=closed?0:1;
   if(open!==goal){
     const now=performance.now(),delta=still?1:Math.min(1,(now-last)/640);
     last=now;open=Math.max(open-delta,Math.min(open+delta,goal));
     dirty=true;
   }
   panels.forEach(({scene,door,roof,latch},i)=>{
     const x=stack?0:i*w,y=stack?(1-i)*h:0;
     if(latch)latch.rotation.z=Math.PI*.5*ease(Math.min(1,open*3));
     door.rotation.y=-1.49*ease(Math.max(0,(open*3-1)/2));
     roof.visible=!off;
     renderer.setViewport(x,y,w,h);renderer.setScissor(x,y,w,h);
     renderer.shadowMap.needsUpdate=dirty;
     renderer.render(scene,cam);
   });
   dirty=false;
   if(open!==goal)queue();
 }
 function queue(){if(!frame)frame=requestAnimationFrame(draw)}
 function fit(){
   const W=stage.clientWidth,H=stage.clientHeight;
   if(!W||!H)return;
   const mobile=matchMedia('(max-width:600px)').matches;
   el('layout').hidden=solo||!mobile;
   stack=mobile&&!solo&&stage.classList.contains('stack');
   w=W/(stack?1:panels.length);h=H/(stack?panels.length:1);
   renderer.setSize(W,H);
   const [,,width,height]=views[active],pad=Math.min(64,h*.23);
   const scale=Math.max(width/w,height/(h-pad));
   Object.assign(cam,{left:-w*scale/2,right:w*scale/2,top:(h+pad)*scale/2,bottom:(pad-h)*scale/2});
   cam.updateProjectionMatrix();queue();
 }
 function update(){
   dirty=true;
   el('door').textContent=closed?'Mở cửa':'Đóng cửa';
   el('roof').textContent=off?'Lắp mái':'Tháo mái';
   el('door').setAttribute('aria-pressed',closed);
   el('roof').setAttribute('aria-pressed',off);queue();
 }
 function preset(k){
   active=Object.hasOwn(views,k)?k:'home';el('views').value=active;
   const [target,dir]=views[active];
   off=active==='top'||active==='nest';closed=active==='back'||active==='lock';open=closed?0:1;
   cam.zoom=1;orbit.target.set(...target);
   cam.position.copy(orbit.target).add(new T.Vector3(...dir).normalize().multiplyScalar(8));
   orbit.update();fit();update();
 }
 el('layout').onclick=()=>{
   el('layout').textContent=stage.classList.toggle('stack')?'Xếp ngang':'Xếp dọc';fit();
 };
 el('views').onchange=e=>preset(e.target.value);
 el('reset').onclick=()=>preset('home');
 el('door').onclick=()=>{closed=!closed;last=performance.now();update()};
 el('roof').onclick=()=>{off=!off;update()};
 orbit.addEventListener('change',queue);
 preset(params.get('goc'));new ResizeObserver(fit).observe(stage);
 cancelAnimationFrame(frame);draw();
 stage.querySelectorAll('img').forEach(i=>i.hidden=true);
 document.querySelectorAll('select,button').forEach(b=>b.disabled=false);
 status.textContent=solo?'Chỉ tải bản game · Kéo để xoay':'Kéo hoặc phóng to để so cùng góc · Nhẹ hơn 76%';
 stage.dataset.renderer='webgl';
}
start().catch(error=>{
 console.warn(error);
 stage.querySelector('canvas')?.remove();
 status.textContent='Đang xem ảnh. Tải lại để thử mở 3D.';
});
