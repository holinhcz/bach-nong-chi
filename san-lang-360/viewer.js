const $ = s => document.querySelector(s);
const items = [
 ['xe-bo-cho-lua','Xe bò chở lúa','Dỡ lúa','Xếp lúa'],
 ['lu-co-nap','Lu có nắp','Mở nắp','Đậy nắp'],
 ['gieng-lang','Giếng làng','Hạ gầu','Kéo gầu']
];
const slug = new URLSearchParams(location.search).get('mon');
const active = Math.max(0, items.findIndex(([id]) => id === slug));
const [id, name] = items[active];
const stage=$('#stage'), canvas=$('canvas'), action=$('#action'), spin=$('#spin'), still=$('#still');
document.title = name + ' · Nông Bách Chí';
still.src = '../thu-vien-3d/anh/' + id + '.webp?v=san-lang-1';
still.alt = name;
canvas.setAttribute('aria-label', name + ' 3D');
action.textContent = items[active][2];

async function show(){
const T = await import('./three-r170.min.js');
const {GLTFLoader,OrbitControls,RoomEnvironment} = T;
const world=new T.Scene(),camera=new T.PerspectiveCamera(33,1,.025,90);
const orbit=new OrbitControls(camera,canvas);
orbit.enablePan=false;orbit.maxPolarAngle=Math.PI*.498;orbit.autoRotateSpeed=1.8;
const loader=new GLTFLoader();
let renderer,obj,state=false,part=0,scheduled=false,last=0;
renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06;
 const pm=new T.PMREMGenerator(renderer);
 world.environment=pm.fromScene(new RoomEnvironment(),.035).texture;pm.dispose();world.environmentIntensity=.5;
 world.add(new T.HemisphereLight(0xfff9ed,0xfce2bf,.92));
 const key=new T.DirectionalLight(0xfff1d8,2.37);key.position.set(-3,7,4);key.castShadow=true;
 Object.assign(key.shadow.camera,{left:-4,right:4,top:4,bottom:-4,near:.2,far:18});
 key.shadow.mapSize.set(1536,1536);key.shadow.normalBias=.006;key.shadow.bias=-.0002;world.add(key);
 const plane=new T.Mesh(new T.PlaneGeometry(60,60),new T.ShadowMaterial({opacity:.16,color:0x382816}));
 plane.rotation.x=-Math.PI/2;plane.receiveShadow=true;world.add(plane);

function draw(){if(renderer&&!scheduled){scheduled=true;requestAnimationFrame(frame)}}
function frame(now){
 scheduled=false;
 const dt=Math.min((now-last)/1000,.05);last=now;
 if(obj && part!==Number(state)){
   part=state?Math.min(1,part+1.6*dt):Math.max(0,part-1.6*dt);
   const t=part*part*(3-2*part);
   for(const p of obj.children[0].children){
     const n=p.userData.name||p.name;
     if(n.startsWith('Bao'))p.visible=!state;
     if(n.startsWith('Nắp')){p.position.y=.967+.244*t;p.position.x=.305*t;p.rotation.z=-.3*t}
     if(n.startsWith('Gầu'))p.position.y=1.152-.499*t;
     if(n.startsWith('Dây'))p.scale.y=1+.945*t;
     if(n.startsWith('Trục'))p.rotation.x=4.98*t;
   }
   if(part!==Number(state))draw();
 }
 if(orbit.autoRotate){orbit.update(dt);draw()}
 renderer.render(world,camera);
}
function home(){
 const w=stage.clientWidth,h=stage.clientHeight; if(!w||!h)return; const a=w/h;
 renderer?.setSize(w,h,false);camera.aspect=a;camera.updateProjectionMatrix();
 const d=Math.max([5.39,1.32,4.09][active]/a,[3.15,1.78,4.42][active])/(2*Math.tan(camera.fov*Math.PI/360));
 orbit.target.set(0,[.9,.631,1.52][active],0);
 camera.position.copy(new T.Vector3([.49,.31,.48][active],[.40,.33,.33][active],1).normalize().multiplyScalar(d)).add(orbit.target);
 orbit.minDistance=d*.26;orbit.maxDistance=d*2.5;orbit.update();draw();
}
function stop(){orbit.autoRotate=false;spin.setAttribute('aria-pressed','false')}
orbit.addEventListener('change',draw);orbit.addEventListener('start',stop);
spin.onclick=()=>{orbit.autoRotate=!orbit.autoRotate;spin.setAttribute('aria-pressed',orbit.autoRotate);draw()};
$('#reset').onclick=()=>{stop();home()};
action.onclick=()=>{state=!state;action.textContent=items[active][state?3:2];draw()};

const model=await loader.loadAsync((location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+id+'.glb?v=san-lang-1');
obj=model.scene;
obj.traverse(p=>{if(p.isMesh){p.castShadow=true;p.receiveShadow=true}});
if(active===0)obj.position.x=-.925;
world.add(obj);
home();
renderer.render(world,camera);
still.hidden=true;
$('.tools').hidden=false;
$('#hint').textContent='Kéo để xoay · Chụm hai ngón hoặc cuộn để thu phóng';
stage.dataset.renderer='webgl';
new ResizeObserver(home).observe(stage);
}

show().catch(error=>{
 console.error(error);
 stage.dataset.renderer='raster';
 canvas.hidden=true;
 still.hidden=false;
 $('#hint').textContent='Ảnh xem trước · Không tải được chế độ 3D. Hãy kiểm tra kết nối và hỗ trợ WebGL 2.';
});
