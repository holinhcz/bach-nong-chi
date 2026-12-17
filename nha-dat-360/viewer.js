const $ = s => document.querySelector(s);
const stage=$('#stage'), canvas=$('canvas'), still=$('#still'), hint=$('#hint');
const door=$('#door'), roof=$('#roof'), enter=$('#enter'), pad=$('#pad');
const names=new Map([
 ['nha-dat-hien-tre','Nhà tranh hiên tre'],
 ['nha-dat-ba-gian','Nhà tranh ba gian'],
 ['nha-dat-chai-bep','Nhà tranh có chái bếp']
]);
const slug=new URLSearchParams(location.search).get('mon');
const id=names.has(slug)?slug:'nha-dat-hien-tre';
document.title=names.get(id)+' · Nông Bách Chí';
still.src='../thu-vien-3d/anh/'+id+'.webp?v=dat1';
still.alt=names.get(id);
canvas.setAttribute('aria-label',names.get(id));

async function run(){
 const T=await import('../san-lang-360/three-r170.min.js');
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(35,1,.035,120);
 const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));
 renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.toneMapping=T.ACESFilmicToneMapping;
 renderer.toneMappingExposure=1.02;
 const pm=new T.PMREMGenerator(renderer);
 scene.environment=pm.fromScene(new T.RoomEnvironment(),.035).texture;
 pm.dispose();
 scene.environmentIntensity=.41;
 const sky=new T.HemisphereLight(0xfffaf0,0xe9b992,1.19);
 scene.add(sky);
 const sun=new T.DirectionalLight(0xffedd0,2.21);
 sun.position.set(-6,10,5);
 sun.castShadow=true;
 Object.assign(sun.shadow.camera,{left:-8,right:8,top:8,bottom:-8,near:.2,far:36});
 sun.shadow.mapSize.set(2048,2048);
 sun.shadow.normalBias=.012;sun.shadow.bias=-.00032;
 scene.add(sun);
 const ground=new T.Mesh(new T.PlaneGeometry(80,80),new T.ShadowMaterial({opacity:.158,color:0x412910}));
 ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;scene.add(ground);
 const [plans,glb]=await Promise.all([
   fetch('./mat-bang.json').then(r=>r.json()),
   new T.GLTFLoader().loadAsync('../thu-vien-3d/tep/'+id+'.glb?v=dat1')
 ]);
 const plan=plans[id], house=glb.scene, cover=house.getObjectByName('Mai_thao_roi');
 const leaves=[house.getObjectByName('Cua_trai'),house.getObjectByName('Cua_phai')];
 house.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true}});
 scene.add(house);
 const orbit=new T.OrbitControls(cam,canvas);
 orbit.maxPolarAngle=Math.PI*.493;orbit.enablePan=false;
 const keys=new Set();
 let walk=false,opened=false,progress=0,travel=0,yaw=0,pitch=0,drag=null;
 let queued=false,prev=0;
 function draw(){
   if(!queued){queued=true;requestAnimationFrame(render)}
 }
 function render(time){
   queued=false;
   const elapsed=Math.min(.38,(time-prev)/1000),dt=Math.min(.06,elapsed);prev=time;
   const target=Number(opened);
   if(progress!==target){
     progress+=Math.sign(target-progress)*Math.min(Math.abs(target-progress),elapsed*1.48);
     const t=progress*progress*(3-2*progress);
     for(const o of leaves)o.rotation.y=o.userData.hinge*1.56*t;
     draw();
   }
   if(walk){
     if(travel<1){
       travel=Math.min(1,travel+elapsed*.71);
       const t=Math.max(0,(travel-.34)/.66);
       cam.position.z=plan.porch+.22-(plan.porch+.994)*t*t*(3-2*t);
       draw();
     }else if(keys.size){
       const ahead=Number(keys.has('KeyW'))-Number(keys.has('KeyS'));
       const side=Number(keys.has('KeyD'))-Number(keys.has('KeyA'));
       const step=dt*1.65/Math.max(1,Math.hypot(ahead,side));
       const dx=(ahead*Math.sin(yaw)+side*Math.cos(yaw))*step;
       const dz=(-ahead*Math.cos(yaw)+side*Math.sin(yaw))*step;
       if(clear(cam.position.x+dx,-cam.position.z))cam.position.x+=dx;
       if(clear(cam.position.x,-cam.position.z-dz))cam.position.z+=dz;
       draw();
     }
     cam.rotation.set(pitch,-yaw,0,'YXZ');
   }
   renderer.render(scene,cam);
 }
 // Floor plan coordinates use metres, with +y towards the back wall.
 function clear(x,y){
   if(y< -plan.porch-.24||y>plan.d-.13||x< -plan.w+.11)return false;
   const annex=id==='nha-dat-chai-bep'&&y>.12&&y<3.57;
   if(x>plan.w+(annex?2.32:0))return false;
   if(y<.02&&y>-.18-plan.half&&Math.abs(Math.abs(x-plan.door)-plan.half)<.205)return false;
   return !plan.blocks.some(([a,b,c,d,r])=>{
     const u=Math.max(0,Math.min(a,c)-x,x-Math.max(a,c));
     const v=Math.max(0,Math.min(b,d)-y,y-Math.max(b,d));
     return u*u+v*v<(.212+r)**2;
   });
 }
 function home(){
   const w=stage.clientWidth,h=stage.clientHeight;
   if(!w||!h)return;
   renderer.setSize(w,h,false);
   cam.aspect=w/h;cam.fov=walk?73:35;cam.updateProjectionMatrix();
   if(!walk){
     const [x,y,z]=plan.center;
     const size=id==='nha-dat-hien-tre'?10.34:13.96;
     const dist=Math.max(size/cam.aspect,cover.visible?(size>11?9.51:8.46):size*.826)/(2*Math.tan(35*Math.PI/360));
     orbit.target.set(x,cover.visible?z:1.1,-y);
     cam.position.copy(new T.Vector3(...(cover.visible?[.49,.355,1]:[.04,1,.28])).normalize().multiplyScalar(dist)).add(orbit.target);
     orbit.minDistance=2.65;orbit.maxDistance=dist*2.65;orbit.update();
   }
   draw();
 }
 function labels(){
   roof.textContent=cover.visible?'Tháo mái':'Lắp mái';
   door.textContent=opened?'Đóng cửa':'Mở cửa';
   enter.textContent=walk?'Ra ngoài':'Vào nhà';
   door.hidden=roof.hidden=walk;
   pad.hidden=!walk;
   hint.textContent=walk?'Kéo để nhìn quanh · Giữ mũi tên hoặc WASD để đi':'Kéo để xoay · Chụm hai ngón hoặc cuộn để thu phóng';
 }
 function mode(inside){
   walk=inside;orbit.enabled=!inside;cover.visible=true;
   keys.clear();drag=null;
   if(walk){
     travel=0;yaw=0;pitch=-.19;opened=true;
     cam.position.set(plan.door,1.728,plan.porch+.22);
   }
   labels();home();
 }
 enter.onclick=()=>mode(!walk);
 door.onclick=()=>{opened=!opened;labels();draw()};
 roof.onclick=()=>{cover.visible=!cover.visible;labels();home()};
 $('#reset').onclick=()=>{opened=false;mode(false)};
 orbit.addEventListener('change',draw);
 canvas.addEventListener('pointerdown',e=>{
   if(!walk)return;
   drag=e;canvas.setPointerCapture(e.pointerId);
 });
 canvas.addEventListener('pointermove',e=>{
   if(!walk||drag?.pointerId!==e.pointerId)return;
   yaw-=(e.clientX-drag.clientX)*.005;
   pitch=Math.max(-1.37,Math.min(1.34,pitch-(e.clientY-drag.clientY)*.005));
   drag=e;draw();
 });
 canvas.onlostpointercapture=()=>{drag=null};
 for(const b of pad.children){
   b.onpointerdown=e=>{
     e.preventDefault();b.setPointerCapture(e.pointerId);
     keys.add(b.dataset.key);draw();
   };
   b.onlostpointercapture=b.onpointerup=b.onpointercancel=()=>keys.delete(b.dataset.key);
 }
 const arrows={ArrowUp:'KeyW',ArrowDown:'KeyS',ArrowLeft:'KeyA',ArrowRight:'KeyD'};
 window.onkeydown=e=>{
   const key=arrows[e.code]||e.code;
   if(walk&&['KeyA','KeyS','KeyW','KeyD'].includes(key)){
     e.preventDefault();keys.add(key);draw();
   }
 };
 window.onkeyup=e=>keys.delete(arrows[e.code]||e.code);
 window.onblur=()=>keys.clear();
 labels();$('.tools').hidden=false;home();
 renderer.render(scene,cam);
 stage.dataset.renderer='webgl';still.hidden=true;
 new ResizeObserver(home).observe(stage);
}
run().catch(err=>{
 console.error(err);stage.dataset.renderer='raster';canvas.hidden=true;
 $('.tools').hidden=true;still.hidden=false;
 hint.textContent='Ảnh xem trước · Kiểm tra kết nối và hỗ trợ WebGL 2 để mở mô hình.';
});
