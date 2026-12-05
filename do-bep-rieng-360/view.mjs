import {MODELS,makeModel} from './models.mjs';
const E=id=>document.getElementById(id);
const q=new URLSearchParams(location.search), id=Object.hasOwn(MODELS,q.get('mon'))?q.get('mon'):'chen-men', info=MODELS[id];
const state=E('state'),stage=E('stage');
E('item').textContent=info.name;document.title=info.name+' 3D · Nông Bách Chí';
if(window.self===window.top){
 for(const ext of ['glb','blend']){const a=E(ext);a.hidden=false;a.href='../thu-vien-3d/tep/'+id+'.'+ext;}
}
E('retry').onclick=()=>location.reload();
try{
 const [T,{OrbitControls}]=await Promise.all([import('three'),import('three/addons/controls/OrbitControls.js')]);
 let renderer,basic=false;
 if(q.get('che-do')!=='nhe')try{renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});}catch{}
 if(!renderer){
  const {SVGRenderer}=await import('three/addons/renderers/SVGRenderer.js');
  renderer=new SVGRenderer();renderer.setPrecision(2);basic=true;
 }else{
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.7));renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
 }
 stage.append(renderer.domElement);
 stage.dataset.renderer=basic?'svg':'webgl';
 const group=await makeModel(T,id,{basic});
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.001,50);
 scene.add(group);
 const box=()=>new T.Box3().setFromObject(group,true);
 const bb=box(),span=Math.max(...bb.getSize(new T.Vector3()).toArray()),center=bb.getCenter(new T.Vector3());
 group.traverse(obj=>{if(obj.isMesh){obj.castShadow=true;obj.receiveShadow=true;}});
 const sky=new T.HemisphereLight('#fff3de','#747762',1.25);
 const key=new T.DirectionalLight('#fff2dc',2.4);
 key.position.copy(center).addScaledVector(new T.Vector3(-2,4,3),span);key.target.position.copy(center);key.castShadow=true;
 key.shadow.mapSize.set(1024,1024);
 Object.assign(key.shadow.camera,{left:-span*1.5,right:span*1.5,top:span*1.5,bottom:-span*1.5,near:.01,far:span*12});
 key.shadow.normalBias=span*.008;key.shadow.bias=-.0003;
 const bounce=new T.DirectionalLight('#dce8f2',.5);bounce.position.set(3,1,-4);
 const neutral=new T.AmbientLight(0xffffff,basic?.50:.0);
 scene.add(sky,key,key.target,bounce,neutral);
 const floorMat=new T.MeshStandardMaterial({color:0xe3dec3,roughness:.98});
 if(!basic){
  const plane=new T.Mesh(new T.PlaneGeometry(60,60),floorMat);plane.rotation.x=-Math.PI/2;plane.position.y=bb.min.y-span*.009;plane.receiveShadow=true;scene.add(plane);
 }
 const con=new OrbitControls(cam,renderer.domElement);
 con.minZoom=.62;con.maxZoom=6;con.enablePan=false;con.enableDamping=true;con.autoRotateSpeed=1.3;
 con.minPolarAngle=.004;con.maxPolarAngle=Math.PI*.49;
 let current='all',night=false,dirty=true,doorOpen=false;
 const buttons=[...document.querySelectorAll('[data-k]')];
 const views={all:info.angle,front:[0,1.37,6],top:[0,6,.043]};
 function lighting(){
  scene.background=new T.Color(night?'#212d3b':'#e9ead9');
  floorMat.color.set(night?'#40494d':'#dedcc3');
  key.color.set(night?'#fac991':'#fff2dd');key.intensity=basic?(night?.8:1.24):(night?1.17:2.42);
  sky.color.set(night?'#bdccea':'#fff0da');sky.intensity=night?.63:1.18;
  neutral.intensity=basic?(night?.23:.49):0;
  document.documentElement.dataset.light=night?'dem':'ngay';
  E('lights').textContent=night?'Ban ngày':'Ban đêm';E('lights').setAttribute('aria-pressed',String(night));
  state.textContent=info.note+(basic?' · Chế độ nhẹ':'');
  if(!basic)renderer.shadowMap.needsUpdate=true;dirty=true;
 }
 function spin(on){con.autoRotate=on;E('spin').textContent=on?'Dừng xoay':'Tự xoay';E('spin').setAttribute('aria-pressed',String(on));dirty=true;}
 const X=new T.Vector3(),Y=new T.Vector3(),Z=new T.Vector3();
 function fit(reset){
  const w=stage.clientWidth,h=stage.clientHeight;if(!h||!w)return;
  const b=box(),c=b.getCenter(new T.Vector3());
  if(reset){
   spin(false);cam.zoom=1;con.target.copy(c);
   cam.position.copy(c).addScaledVector(new T.Vector3(...views[current]).normalize(),span*4.6);
   const prev=con.enableDamping;con.enableDamping=false;con.update();con.enableDamping=prev;
   cam.position.copy(c).addScaledVector(new T.Vector3(...views[current]).normalize(),span*4.6);cam.lookAt(c);
  }
  Z.copy(cam.position).sub(con.target).normalize();X.crossVectors(cam.up,Z).normalize();Y.crossVectors(Z,X).normalize();
  let l=Infinity,r=-Infinity,lo=Infinity,hi=-Infinity;
  for(const x of [b.min.x,b.max.x])for(const y of [b.min.y,b.max.y])for(const z of [b.min.z,b.max.z]){
   const p=new T.Vector3(x,y,z).sub(con.target),sx=p.dot(X),sy=p.dot(Y);
   l=Math.min(l,sx);r=Math.max(r,sx);lo=Math.min(lo,sy);hi=Math.max(hi,sy);
  }
  const upper=Math.min(h*.39,document.querySelector('header').getBoundingClientRect().bottom+12);
  const lower=Math.min(h,Math.max(upper+h*.19,document.querySelector('footer').getBoundingClientRect().top-12));
  const maxW=w-Math.min(w*.13,92),hh=Math.max((hi-lo)*h/(lower-upper),(r-l)*h/maxW)*1.13;
  const cx=(l+r)/2,cy=(lo+hi)/2+((upper+lower)/2-h/2)*hh/h;
  cam.left=cx-hh*w/h/2;cam.right=cx+hh*w/h/2;cam.top=cy+hh/2;cam.bottom=cy-hh/2;cam.updateProjectionMatrix();con.update();dirty=true;
 }
 function choose(k){current=k;fit(true);buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.k===k)));}
 buttons.forEach(b=>{b.disabled=false;b.onclick=()=>choose(b.dataset.k);});
 const door=E('door');
 if(group.userData.doorNames?.length){
  door.hidden=false;door.setAttribute('aria-pressed','false');
  door.onclick=()=>{
   doorOpen=!doorOpen;for(const name of group.userData.doorNames){
    const h=group.getObjectByName(name);h.rotation.y=doorOpen?h.userData.hingeSide*1.08:0;
   }
   group.updateMatrixWorld(true);door.textContent=doorOpen?'Đóng cánh tủ':'Mở cánh tủ';
   door.setAttribute('aria-pressed',String(doorOpen));choose('all');if(!basic)renderer.shadowMap.needsUpdate=true;
  };
 }
 if(group.userData.lidName){
  const lid=group.getObjectByName(group.userData.lidName);
  if(lid){
   door.hidden=false;door.textContent='Nhấc nắp';door.setAttribute('aria-pressed','false');
   door.onclick=()=>{
    const open=lid.visible;lid.visible=!open;
    door.textContent=open?'Đậy nắp':'Nhấc nắp';
    door.setAttribute('aria-pressed',String(open));
    choose('all');if(!basic)renderer.shadowMap.needsUpdate=true;dirty=true;
   };
  }
 }
 E('lights').disabled=false;E('lights').onclick=()=>{night=!night;lighting();};
 E('spin').disabled=false;E('spin').onclick=()=>spin(!con.autoRotate);
 con.addEventListener('change',()=>{dirty=true;});con.addEventListener('start',()=>{if(con.autoRotate)spin(false);});
 function size(){renderer.setSize(stage.clientWidth,stage.clientHeight,false);fit(false);}
 addEventListener('resize',size);
 lighting();choose('all');size();
 if(document.fonts)document.fonts.ready.then(size);
 function draw(){con.update();if(dirty){renderer.render(scene,cam);dirty=false;}}
 if(basic){const tick=()=>{requestAnimationFrame(tick);draw();};tick();}
 else{
  renderer.domElement.addEventListener('webglcontextlost',()=>{
   const u=new URL(location.href);u.searchParams.set('che-do','nhe');location.replace(u);
  },{once:true});
  renderer.setAnimationLoop(draw);draw();
 }
 state.dataset.ready='true';
}catch(e){console.error(e);state.textContent='Chưa tải được mô hình. Hãy thử tải lại.';E('retry').hidden=false;}
