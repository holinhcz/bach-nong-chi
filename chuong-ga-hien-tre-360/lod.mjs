import * as T from 'three';
import {GLTFLoader} from '../cay-xanh-360/GLTFLoader.js';
import {OrbitControls} from '../cay-xanh-360/OrbitControls.js';
const el=id=>document.getElementById(id),stage=el('stage'),slider=el('distance');
const modes=[...document.querySelectorAll('nav button')];
const files=['','-lod1','-lod2'].map(s=>'chuong-ga-hien-tre-game'+s+'.glb?v=lod1');
const scene=new T.Scene(),cam=new T.PerspectiveCamera(42,1,.04,130);
scene.background=new T.Color(0xeee9df);
let renderer;
try{renderer=new T.WebGLRenderer({antialias:true})}catch(e){el('status').textContent='Cần bật WebGL để xem cảnh 3D.';throw e}
stage.prepend(renderer.domElement);
renderer.setPixelRatio(Math.min(devicePixelRatio,1.75));
renderer.toneMapping=T.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.13;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate=false;
const orbit=new OrbitControls(cam,renderer.domElement);
orbit.target.set(0,1.08,0);
cam.position.set(.39,.33,1).setLength(7).add(orbit.target);
orbit.enablePan=false;
orbit.minDistance=3;orbit.maxDistance=50;
orbit.maxPolarAngle=1.56;
orbit.update();
const sun=new T.DirectionalLight(0xffecd0,2.25),fill=new T.DirectionalLight(0xfffcf0,1.2);
sun.position.set(-7,14,10);fill.position.set(4,3,-5);
sun.castShadow=true;
Object.assign(sun.shadow.camera,{left:-14,right:7,top:10,bottom:-10,near:.1,far:40});
sun.shadow.mapSize.set(2048,2048);
sun.shadow.normalBias=.012;sun.shadow.bias=-.00015;
const floor=new T.Mesh(new T.PlaneGeometry(150,150),new T.ShadowMaterial({opacity:.21}));
floor.rotation.x=-Math.PI/2;floor.position.y=-.002;floor.receiveShadow=true;
scene.add(floor,sun,fill,new T.HemisphereLight(0xfff6eb,0xe4d5bf,1.99));
let models=[],house,locked=-1,current=-1,open=false,frame=0,playing=false,start;
const triangles=[];
function prepare(model){
 let total=0;
 model.traverse(o=>{
  if(!o.isMesh)return;
  o.castShadow=o.receiveShadow=true;
  total+=(o.geometry.index||o.geometry.attributes.position).count/3;
 });
 scene.add(model);
 return total;
}
function requestDraw(shadow=false){
 if(shadow===true)renderer.shadowMap.needsUpdate=true;
 if(!frame)frame=requestAnimationFrame(draw);
}
function move(d){
 cam.position.sub(orbit.target).setLength(d).add(orbit.target);
 orbit.update();requestDraw();
}
function stop(){
 playing=false;el('play').textContent='Chạy thử';
}
// The two opaque models own complementary screen pixels, including back faces.
// Never randomize the pattern per frame: it should stay still when zoom stops.
const masks=files.map(()=>({value:new T.Vector2(0,1)}));
function installMask(model,index){
 model.traverse(mesh=>{
  if(!mesh.isMesh)return;
  for(const mat of [mesh.material].flat()){
   mat.onBeforeCompile=shader=>{
    shader.uniforms.lodInterval=masks[index];
    shader.fragmentShader='uniform vec2 lodInterval;\n'+shader.fragmentShader.replace(
     '#include <clipping_planes_fragment>',`
     #include <clipping_planes_fragment>
     float rankLOD=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));
     if(rankLOD < lodInterval.x || rankLOD >= lodInterval.y) discard;
    `);
   };
  }
 });
}
function targetLevel(distance){
 if(locked>=0)return locked;
 // Project a reference span onto the shorter viewport axis. At a 42 degree
 // reference FOV the two blends correspond to 12–18 and 32–42 metres.
 const projection=cam.projectionMatrix.elements;
 const scale=Math.max(projection[0],projection[5])*Math.tan(21*Math.PI/180);
 const d=distance/scale;
 return T.MathUtils.smoothstep(d,12,18)+T.MathUtils.smoothstep(d,32,42);
}
let displayed,lastTime;
function updateLOD(now){
 const goal=targetLevel(orbit.getDistance());
 // Bound jumps from fast wheel / pinch inputs, but leave manual locks exact.
 const step=Math.min(40,Math.max(1,now-lastTime))/180;
 lastTime=now;
 if(displayed===undefined || locked>=0 || Math.abs(goal-displayed)<=step)displayed=goal;
 else {
  displayed+=Math.sign(goal-displayed)*step;
  requestDraw();
 }
 const value=Math.round(displayed*10000)/10000;
 const a=Math.floor(value),b=Math.ceil(value),mix=value-a;
 if(renderer.shadowMap.needsUpdate && a+b!==0){
  // Refresh the cached shadow with the same caster even if the door is
  // toggled mid-blend. The subsequent full frame overwrites this one pixel.
  models.forEach((m,i)=>m.visible=i===0);
  renderer.setScissor(0,0,1,1);renderer.setScissorTest(true);
  renderer.render(scene,cam);
  renderer.setScissorTest(false);
 }
 models.forEach((m,i)=>m.visible=i===a||i===b);
 masks[a].value.set(mix,1);
 if(a!==b)masks[b].value.set(0,mix);
 const level=Math.round(value);
 if(current!==level){
  current=level;
  stage.dataset.lod=level;
  el('file').href=files[level];el('file').textContent='Tải GLB '+level;
  el('file').hidden=false;
 }
 stage.dataset.blend=String(value);
 el('level').textContent=a===b?'LOD '+a:'LOD '+a+' ↔ '+b;
 el('count').textContent=a===b?triangles[a].toLocaleString('vi-VN')+' tam giác':
  Math.round(mix*100)+'% LOD '+b;
}
function draw(now){
 if(playing){
  start??=now;
  const t=Math.min(1,(now-start)/14000);
  move(6+19*(1-Math.cos(2*Math.PI*t)));
  if(t===1)stop();
 }
 frame=0;
 const d=Math.round(orbit.getDistance()*10)/10;
 slider.value=d;
 el('meters').textContent=d.toFixed(1).replace('.',',')+' m';
 if(models.length)updateLOD(now);
 renderer.render(scene,cam);
 if(playing)requestDraw();
}
new ResizeObserver(()=>{
 const w=stage.clientWidth,h=stage.clientHeight;
 if(!w||!h)return;
 cam.aspect=w/h;
 cam.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(42*Math.PI/360)/Math.min(1,cam.aspect)));
 cam.updateProjectionMatrix();
 renderer.setSize(w,h);requestDraw();
}).observe(stage);
orbit.addEventListener('change',requestDraw);
orbit.addEventListener('start',stop);
slider.onpointerdown=stop;
slider.oninput=()=>{stop();move(+slider.value)};
function select(i){
 stop();locked=i-1;
 modes.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
 requestDraw();
}
modes.forEach((b,i)=>b.onclick=()=>select(i));
el('play').onclick=()=>{
 if(playing)return stop();
 select(0);playing=true;start=null;el('play').textContent='Dừng';
};
el('door').onclick=()=>{
 open=!open;
 for(const m of models){
  m.getObjectByName('Cua_phen').rotation.y=open?-1.49:0;
  m.getObjectByName('Chot').rotation.z=open?Math.PI/2:0;
 }
 el('door').textContent=open?'Đóng cửa':'Mở cửa';requestDraw(true);
};
function showHouse(visible){
 house.visible=visible;
 orbit.minAzimuthAngle=visible?-.38:-Infinity;
 orbit.maxAzimuthAngle=visible?1.46:Infinity;
 orbit.update();
 el('house').textContent=visible?'Ẩn nhà':'Hiện nhà';
 requestDraw(true);
}
const loader=new GLTFLoader();
async function loadHouse(){
 const prefix=location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/f4cfa2bfd970906f796f55a35b2b7c5fd6d72d35/':'../';
 try{
  house=(await loader.loadAsync(prefix+'thu-vien-3d/tep/nha-dat-hien-tre.glb')).scene;
  house.position.set(-6.04,0,-1.44);
  house.getObjectByName('Cua_trai').rotation.y=-1.38;
  house.getObjectByName('Cua_phai').rotation.y=1.38;
  house.getObjectByName('Then_truot').visible=false;
  prepare(house);showHouse(true);
  el('house').disabled=false;el('house').onclick=()=>showHouse(!house.visible);
 }catch(e){el('house').textContent='Tải lại nhà';el('house').disabled=false;el('house').onclick=loadHouse;console.warn(e)}
}
try{
 models=await Promise.all(files.map(async url=>(await loader.loadAsync(url)).scene));
 models.forEach((m,i)=>{installMask(m,i);triangles.push(prepare(m))});
 el('status').hidden=true;el('door').disabled=el('play').disabled=false;
 stage.dataset.renderer='webgl';
 requestDraw(true);loadHouse();
}catch(e){el('status').textContent='Lỗi tải chuồng. Hãy tải lại trang.';console.error(e)}
