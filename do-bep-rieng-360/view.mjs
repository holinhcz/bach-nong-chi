import {MODELS,makeModel} from './models.mjs?v=men-xua-1';
const E=id=>document.getElementById(id);
const families=[{"id":"bo-chen","variants":[["chen-ga-men-xua","Con gà"],["chen-lam-men-xua","Cúc lam"],["chen-men","Men viền"]]},{"id":"bo-dia","variants":[["dia-ga-men-xua","Con gà"],["dia-lam-men-xua","Cúc lam"],["dia-men","Men viền"]]},{"id":"bo-to","variants":[["to-ga-men-xua","Con gà"],["to-lam-men-xua","Cúc lam"]]}];
const q=new URLSearchParams(location.search),requested=q.get('mon');
const alias=families.find(f=>f.id===requested);
const id=alias?.variants[0][0]||(Object.hasOwn(MODELS,requested)?requested:(document.body.dataset.defaultModel||'chen-men')),info=MODELS[id];
const family=families.find(f=>f.variants.some(([slug])=>slug===id));
if(family){
 document.body.dataset.family=family.id;
 const picker=E('sample-picker'), label=document.createElement('span');
 label.className='sample-label';label.textContent='Mẫu';picker.append(label);picker.hidden=false;
 for(const [slug,name] of family.variants){
  const a=document.createElement('a'),url=new URL(location.href);
  url.searchParams.set('mon',slug);url.searchParams.delete('goc');
  a.href=url.href;a.textContent=name;a.setAttribute('aria-current',String(slug===id));
  a.addEventListener('click',e=>{
   if(e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
   e.preventDefault();if(slug!==id)location.replace(url.href);
  });
  picker.append(a);
 }
 for(const node of document.querySelectorAll('[data-k]:not([data-k="all"])'))node.hidden=true;
}
const state=E('state'),stage=E('stage');
const ceramic=info.mod==='ceramic';
const refinedWood=['noi-that-go-2','ban-go-ghe-2'].includes(info.assetVersion);
E('item').textContent=info.name;document.title=info.name+' 3D · Nông Bách Chí';
if(window.self===window.top){
 const android=/Android/i.test(navigator.userAgent)||navigator.userAgentData?.platform==='Android';
 const version=info.assetVersion?'?v='+encodeURIComponent(info.assetVersion):id==='coi-da'?'?v=da-mon-2':['ban-soan','chay-go','va-canh','mam-nhom'].includes(id)?'?v=be-mat-6':'';
 for(const ext of ['glb','blend']){
  const a=E(ext),name=id+'.'+ext;
  a.hidden=false;
  a.href=(android?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+name+version;
  if(android)a.removeAttribute('download');else a.download=name;
 }
}
E('retry').onclick=()=>location.reload();
try{
 const [T,{OrbitControls}]=await Promise.all([import('three'),import('three/addons/controls/OrbitControls.js')]);
 const vehicle=['phuong-tien','nong-cu','noi-that','cong-trinh'].includes(info.category),light=q.get('che-do')==='nhe',gpuDisabled=q.get('he')==='2d'&&vehicle;
 let renderer,basic=false,fallback=false;
 if(!gpuDisabled&&(!light||vehicle))try{
  renderer=new T.WebGLRenderer({antialias:!light,powerPreference:light?'low-power':'high-performance'});
 }catch{}
 if(!renderer){
  fallback=true;
  if(ceramic){const {CeramicRaster}=await import('./ceramic-raster.mjs?v=2');renderer=new CeramicRaster(T);}
  else if(vehicle){const {VehicleRaster}=await import('./vehicle-raster.mjs?v=1');renderer=new VehicleRaster(T);}
  else{const {SVGRenderer}=await import('three/addons/renderers/SVGRenderer.js');renderer=new SVGRenderer();renderer.setPrecision(2);}
  basic=true;
 }else{
  renderer.setPixelRatio(light?Math.min(devicePixelRatio,1):Math.min(devicePixelRatio,refinedWood?2:1.7));
  renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;
  renderer.shadowMap.enabled=false;
 }
 stage.append(renderer.domElement);
 stage.dataset.renderer=fallback?(vehicle||ceramic?'raster':'svg'):(light?'webgl-light':'webgl');
 const group=await makeModel(T,id,{basic,light});
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.001,50);
 scene.add(group);
 const box=()=>new T.Box3().setFromObject(group,true);
 let bounds=box();
 const span=Math.max(...bounds.getSize(new T.Vector3()).toArray()),center=bounds.getCenter(new T.Vector3());
 cam.far=Math.max(50,span*8);cam.updateProjectionMatrix();
 group.traverse(obj=>{
  if(!obj.isMesh)return;
  obj.castShadow=false;obj.receiveShadow=false;
  const display=m=>{
   if(!m?.isMeshStandardMaterial)return m;
   if(ceramic){
    // Display the underglaze as authored: no lighting, exposure, or tone mapping.
    return new T.MeshBasicMaterial({color:m.color,map:m.map,side:m.side,
     vertexColors:m.vertexColors,toneMapped:false});
   }
   const clone=m.clone();
   if(refinedWood&&!fallback){
    const aniso=Math.min(renderer.capabilities.getMaxAnisotropy(),light?4:8);
    for(const tex of [clone.map,clone.normalMap,clone.roughnessMap])
     if(tex&&tex.anisotropy<aniso){tex.anisotropy=aniso;tex.needsUpdate=true;}
   }
   clone.metalness=Math.min(.22,clone.metalness);clone.roughness=Math.max(.54,clone.roughness);return clone;
  };
  obj.material=Array.isArray(obj.material)?obj.material.map(display):display(obj.material);
 });
 scene.background=new T.Color('#ecece5');
 const sky=new T.HemisphereLight('#fbfbf7','#f0f0ed',.77);
 const key=new T.DirectionalLight('#fffaf1',.97);key.position.copy(center).addScaledVector(new T.Vector3(-2,4,3),span);key.target.position.copy(center);
 const rim=new T.DirectionalLight('#eef3fa',.52);rim.position.set(3,1,-4);
 const below=new T.DirectionalLight('#f7f8fb',.91);below.position.set(1,-4,-2);
 const neutral=new T.AmbientLight('#fffef9',basic?.58:.77);
 if(!ceramic)scene.add(sky,key,key.target,rim,below,neutral);
 const mode=E('render-mode');
 mode.hidden=Boolean(family);
 mode.textContent=(light||basic)?'Chế độ chuẩn':'Chế độ nhẹ';
 mode.onclick=()=>{
  const url=new URL(location.href);if(light||basic){url.searchParams.delete('che-do');url.searchParams.delete('he');}else url.searchParams.set('che-do','nhe');
  if(vehicle)location.replace(url);else location.assign(url);
 };
 const con=new OrbitControls(cam,renderer.domElement);
 con.minZoom=.62;con.maxZoom=6;con.enablePan=false;con.enableDamping=true;con.autoRotateSpeed=1.3;
 con.rotateSpeed=.95;con.touches.ONE=T.TOUCH.ROTATE;con.touches.TWO=T.TOUCH.DOLLY_PAN;
 con.minPolarAngle=.002;con.maxPolarAngle=Math.PI-.002;
 let current='all',dirty=true,doorOpen=false;
 const buttons=[...document.querySelectorAll('[data-k]')];
 const views={all:info.angle,front:info.sideAngle||[0,.025,6],top:[0,6,.043],bottom:[0,-6,.043]};
 state.textContent=info.note+(light||basic?(fallback&&vehicle?' · Chế độ 2D dự phòng':' · Chế độ nhẹ'):'');
 function spin(on){con.autoRotate=on;E('spin').textContent=on?'Dừng xoay':'Tự xoay';E('spin').setAttribute('aria-pressed',String(on));dirty=true;}
 const X=new T.Vector3(),Y=new T.Vector3(),Z=new T.Vector3();
 function fit(reset,forDraw=false){
  const w=stage.clientWidth,h=stage.clientHeight;if(!h||!w)return;
  const b=bounds,c=b.getCenter(new T.Vector3());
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
  cam.left=cx-hh*w/h/2;cam.right=cx+hh*w/h/2;cam.top=cy+hh/2;cam.bottom=cy-hh/2;cam.updateProjectionMatrix();if(!forDraw){con.update();dirty=true;}
 }
 function choose(k){current=k;fit(true);buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.k===k)));}
 buttons.forEach(b=>{b.disabled=false;b.onclick=()=>choose(b.dataset.k);});
 const door=E('door');
 function refreshMovingPart(){
  group.updateMatrixWorld(true);bounds=box();
  if(fallback&&vehicle)renderer.scene=null;
  choose('all');dirty=true;
 }
 if(group.userData.doorNames?.length){
  const hinges=group.userData.doorNames.map(name=>group.getObjectByName(name)).filter(Boolean).map(h=>({h,rest:h.rotation.y}));
  if(hinges.length){
   const doorLabels=[group.userData.doorOpenLabel||(id==='kho-lua-mai-la'?'Mở cửa kho':'Mở cánh tủ'),group.userData.doorCloseLabel||(id==='kho-lua-mai-la'?'Đóng cửa kho':'Đóng cánh tủ')];
   door.hidden=false;door.textContent=doorLabels[0];door.setAttribute('aria-pressed','false');
   door.onclick=()=>{
    doorOpen=!doorOpen;
    for(const {h,rest} of hinges)h.rotation.y=rest+(doorOpen?h.userData.hingeSide*(h.userData.openAngle||1.08):0);
    door.textContent=doorLabels[doorOpen?1:0];
    door.setAttribute('aria-pressed',String(doorOpen));refreshMovingPart();
   };
  }
 }
 if(group.userData.drawerName){
  const drawer=group.getObjectByName(group.userData.drawerName);
  if(drawer&&Number.isFinite(drawer.userData.drawerTravel)&&drawer.userData.drawerTravel>0){
   const rest=drawer.position.z;
   door.hidden=false;door.textContent='Kéo hộc bàn';door.setAttribute('aria-pressed','false');
   door.onclick=()=>{
    doorOpen=!doorOpen;drawer.position.z=rest+(doorOpen?drawer.userData.drawerTravel:0);
    door.textContent=doorOpen?'Đóng hộc bàn':'Kéo hộc bàn';
    door.setAttribute('aria-pressed',String(doorOpen));refreshMovingPart();
   };
  }
 }
 if(group.userData.lidName){
  const lid=group.getObjectByName(group.userData.lidName);
  if(lid){
   const [openLabel,closeLabel]=[group.userData.lidLabel||'Nhấc nắp',group.userData.lidCloseLabel||'Đậy nắp'];
   door.hidden=false;door.textContent=openLabel;door.setAttribute('aria-pressed','false');
   door.onclick=()=>{
    const open=lid.visible;lid.visible=!open;
    if(fallback&&vehicle)renderer.scene=null;
    door.textContent=open?closeLabel:openLabel;
    door.setAttribute('aria-pressed',String(open));
    choose('all');dirty=true;
   };
  }
 }
 E('spin').disabled=false;E('spin').onclick=()=>spin(!con.autoRotate);
 con.addEventListener('change',()=>{dirty=true;});con.addEventListener('start',()=>{if(con.autoRotate)spin(false);});
 function size(){renderer.setSize(stage.clientWidth,stage.clientHeight,false);fit(false);}
 addEventListener('resize',size);
 const preferred={tren:'top',duoi:'bottom',chinh:'front'}[q.get('goc')]||'all';
 choose(preferred);size();
 if(document.fonts)document.fonts.ready.then(size);
 function draw(){con.update();if(dirty){fit(false,true);renderer.render(scene,cam);dirty=false;}}
 if(basic){const tick=()=>{requestAnimationFrame(tick);draw();};tick();}
 else{
  renderer.domElement.addEventListener('webglcontextlost',()=>{
   const u=new URL(location.href);u.searchParams.set('che-do','nhe');if(vehicle&&light)u.searchParams.set('he','2d');location.replace(u);
  },{once:true});
  renderer.setAnimationLoop(draw);draw();
 }
 state.dataset.ready='true';
 if(family&&window.self!==window.top)window.parent.postMessage({type:family.id+'-picked',slug:id},location.origin);
}catch(e){console.error(e);state.textContent='Chưa tải được mô hình. Hãy thử tải lại.';E('retry').hidden=false;}
