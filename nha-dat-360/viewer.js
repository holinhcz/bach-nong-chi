const $ = s => document.querySelector(s);
const stage=$('#stage'), canvas=$('canvas'), still=$('#still'), hint=$('#hint');
const door=$('#door'), roof=$('#roof'), enter=$('#enter'), pad=$('#pad');
const names=new Map([
 ['nha-dat-ruong-hue','Nhà rường Huế'],
 ['nha-dat-co-nam-bo','Nhà đại điền chủ Nam Kỳ'],
 ['nha-dat-ngoi-bac','Nhà ngói 3 gian 2 chái Bắc Bộ'],
 ['nha-dat-san-kenh','Nhà sàn ven kênh'],
 ['nha-dat-hien-tre','Nhà tranh hiên tre'],
 ['nha-dat-ba-gian','Nhà tranh ba gian'],
 ['nha-dat-chai-bep','Nhà tranh có chái bếp']
]);
const slug=new URLSearchParams(location.search).get('mon');
const id=names.has(slug)?slug:'nha-dat-hien-tre';
const porch=id==='nha-dat-hien-tre', three=id==='nha-dat-ba-gian', views=$('#views');
const canal=id==='nha-dat-san-kenh';
const hue=id==='nha-dat-ruong-hue';
const south=id==='nha-dat-co-nam-bo';
const timber=hue||south;
const courtyardHouse=timber||id==='nha-dat-ngoi-bac';
const version=hue?'hue1':south?'nambo2':courtyardHouse?'ngoi3':canal?'kenh2':porch?'hien6':three?'bep7':'hai6';
document.title=names.get(id)+' · Nông Bách Chí';
still.src='../thu-vien-3d/anh/'+id+'.webp?v='+version;
still.alt=names.get(id);
canvas.setAttribute('aria-label',names.get(id));

async function run(){
 const T=await import('../san-lang-360/three-r170.min.js');
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(35,1,.035,120);
 const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
 renderer.setPixelRatio(Math.min(devicePixelRatio,timber?1.6:2));
 renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.toneMapping=T.ACESFilmicToneMapping;
 renderer.toneMappingExposure=1.035;
 renderer.shadowMap.autoUpdate=false;
 renderer.shadowMap.needsUpdate=true;
 const pm=new T.PMREMGenerator(renderer);
 scene.environment=pm.fromScene(new T.RoomEnvironment(),.035).texture;
 pm.dispose();
 scene.environmentIntensity=.61;
 const sky=new T.HemisphereLight(0xfffaf0,0xe9b992,1.24);
 scene.add(sky);
 const sun=new T.DirectionalLight(0xffedd0,1.935);
 sun.position.set(5,8,5);
 sun.castShadow=true;
 Object.assign(sun.shadow.camera,{left:-8,right:8,top:8,bottom:-8,near:.2,far:36});
 if(three){
   sun.target.position.set(.67,0,-4.61);scene.add(sun.target);
   sun.position.set(5.67,8,.39);
   Object.assign(sun.shadow.camera,{left:-11,right:11,top:11,bottom:-11});
   sun.shadow.camera.updateProjectionMatrix();
 }
 if(canal){
   Object.assign(sun.shadow.camera,{left:-11,right:11,top:11,bottom:-11});
   sun.shadow.camera.updateProjectionMatrix();
 }
 if(courtyardHouse){
   sun.target.position.set(.45,0,hue?-1.51:south?-5.06:-2.69);scene.add(sun.target);
   sun.position.set(6,11,10);
   Object.assign(sun.shadow.camera,{left:-16,right:16,top:16,bottom:-16,far:45});
   sun.shadow.camera.updateProjectionMatrix();
   scene.environmentIntensity=.77;
   sky.intensity=timber?1.83:1.51;
 }
 const shadowSize=timber&&stage.clientWidth<700?1024:2048;
 sun.shadow.mapSize.set(shadowSize,shadowSize);
 sun.shadow.normalBias=.012;sun.shadow.bias=-.00032;
 scene.add(sun);
 {
   // The GLB already includes short-range occlusion. A warm fill brings up the shadow side.
   const fill=new T.DirectionalLight(0xffe5c5,.67);
   fill.position.set(-4,3,-1);
   scene.add(fill);
 }
 const ground=new T.Mesh(new T.PlaneGeometry(80,80),new T.ShadowMaterial({opacity:.158,color:0x412910}));
 ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;scene.add(ground);
 const [plans,glb]=await Promise.all([
   fetch('./mat-bang.json?v=hue1').then(r=>r.json()),
   new T.GLTFLoader().loadAsync((location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+id+'.glb?v='+version)
 ]);
 const plan=plans[id], house=glb.scene, cover=house.getObjectByName('Mai_thao_roi');
 // The canal model includes its own water and bank, aligned with the map origin.
 const lift=plan.floorLift||0;
 const stairDrop=x=>1.085*Math.max(0,Math.min(1,(x-3.235)/2.105));
 // Camera heights are measured relative to the main floor.
 function floorOffset(x,y){
   if(timber){
     if(y< -2.2)return -.308*Math.min(1,(-2.2-y)/.91);
     if(hue){
       if(y<=6.2||x>=3.16&&x<=5.56&&y<=8.36||x>=-1.79&&y>=8.36)return 0;
       return y>10.68&&x< -3.04?-.137:-.213;
     }
     if(y<6.2||x>=2.86||(y<=7.86&&x>=1.33))return 0;
     if(y>14.03&&x< -3.04)return -.137;
     return -.213;
   }
   if(y< -2.68)return -.32*Math.min(1,(-2.68-y)/.73);
   if(y<=6.7)return 0;
   if(y<7.1)return -.205*(y-6.7)/.4;
   if(x< -3.42)return y>10.405?-.137:-.205;
   if(x< -.884 || y<9.16)return -.205;
   return x<5.09 ? -.185 : -.205*Math.max(0,(9.5-y)/.34);
 }
 let eyeHeight=1.728;
 const covers=[cover,...(plan.extraRoofs||[]).map(k=>house.getObjectByName(k))];
 function setRoof(visible){for(const c of covers)c.visible=visible}
 const leaves=[house.getObjectByName('Cua_trai'),house.getObjectByName('Cua_phai')];
 const anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());
 house.traverse(o=>{
    if(!o.isMesh)return;
    o.castShadow=o.name!=='Mat_kenh';o.receiveShadow=true;
    for(const texture of [o.material.map,o.material.normalMap,o.material.roughnessMap]){
        if(texture)texture.anisotropy=anisotropy;
    }
 });
 scene.add(house);
 const orbit=new T.OrbitControls(cam,canvas);
 orbit.maxPolarAngle=Math.PI*.493;orbit.enablePan=false;
 const keys=new Set();
 let closeup=false;
 let walk=false,opened=false,progress=0,travel=0,yaw=0,pitch=0,drag=null;
 let queued=false,prev=0;
 // Keep the house and camera state intact while an object is displayed.
 const picker=$('#picker'), grid=$('#itemGrid'), catalog=plan.catalog||[];
 const sections=['Nội thất','Ngoại thất'];
 const rows=Math.ceil(catalog.flat().length/8);
 const sprite='./do-dac-'+id.slice(8)+'.webp?v='+version;
 const bundle=$('#partsZip');
 if(bundle && plan.bundle){
   bundle.href=(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+plan.bundle;
   bundle.textContent='Tải '+catalog.flat().length+' tệp GLB ';
   const label=document.createElement('small');
   label.textContent='ZIP · '+plan.megabytes+' MB';
   bundle.append(label);
 }
 const tabs=[$('#inTab'),$('#outTab')];
 // Share a direct link to any entry using the Vietnamese name without accents.
 const itemId=label=>label.normalize('NFD').replace(/[\u0300-\u036f]/g,'')
     .toLowerCase().replaceAll('đ','d').replace(/[^a-z0-9]+/g,'-');
 function setItemUrl(label){
    if(window!==window.top || location.protocol==='file:' || !/^https?:$/.test(location.protocol))return;
    const url=new URL(location.href);
    if(label)url.searchParams.set('vat',itemId(label));
    else url.searchParams.delete('vat');
    history.replaceState(history.state,'',url.href);
 }
 let current=null, saved=null, model=null, selectedCategory=0;
 const vec=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
 const latch=house.getObjectByName('Then_truot');
 if(latch)leaves[0].attach(latch);
 const startX=latch?.position.x;
 // Hinges and fold pivots are stored in the model. Preserve rest coordinates
 // so that isolating a moving leaf never copies its animated translation.
 const hinges=new Map((plan.motion||[]).map(([key,kind,angle,parent])=>{
   const obj=house.getObjectByName(key);
   return [key,{obj,kind,angle,parent,rest:obj.position.clone()}];
 }));
 const vertical=vec(0,1,0);
 const auxiliary={window:{t:1,open:true},private:{t:0,open:false}};
 function articulate(kind,t){
   const ease=t*t*(3-2*t);
   for(const h of hinges.values()){
     if(h.kind!==kind)continue;
     h.obj.rotation.y=h.angle*ease;
     if(h.parent){
       const outer=hinges.get(h.parent);
       h.obj.position.copy(h.rest).sub(outer.rest).applyAxisAngle(vertical,outer.angle*ease).add(outer.rest);
     }
   }
   renderer.shadowMap.needsUpdate=true;
 }
 if(courtyardHouse){
   $('#joinery').hidden=false;
   for(const [id,kind] of [['shutters','window'],['bathDoors','private']]){
      $('#'+id).onclick=()=>{
        const control=auxiliary[kind];
        control.open=!control.open;
        labels();draw();
      };
   }
   articulate('window',1);
 }

 function pose(t){
    const swing=latch?Math.max(0,(t-.245)/.755):t;
    if(latch)latch.position.x=startX-.265*Math.min(1,t/.245);
    if(courtyardHouse)articulate('main',swing);
    else for(const o of leaves)o.rotation.y=o.userData.hinge*1.56*swing*swing*(3-2*swing);
    renderer.shadowMap.needsUpdate=true;
 }
 function showGrid(category){
    keys.clear();drag=null;
    selectedCategory=category;
    $('#pickerTitle').textContent='Xem riêng từng món';
    tabs.forEach((b,i)=>{
      b.setAttribute('aria-pressed',String(category===i));
      b.textContent=sections[i]+' · '+catalog[i].length;
    });
    grid.replaceChildren();
    catalog[category].forEach(([label],idx)=>{
       const button=document.createElement('button');
       const image=document.createElement('i'), caption=document.createElement('span');
       const n=idx+(category?catalog[0].length:0);
       image.style.backgroundImage='url("'+sprite+'")';
       image.style.backgroundSize='800% '+(100*rows)+'%';
       image.style.backgroundPosition=(n%8*100/7)+'% '+(Math.floor(n/8)*100/(rows-1))+'%';
       image.setAttribute('aria-hidden','true');caption.textContent=label;
       button.append(image,caption);button.dataset.index=idx;
       if(current?.category===category&&current.idx===idx)button.setAttribute('aria-current','true');
       button.onclick=()=>{picker.close();isolate(category,idx)};
       grid.append(button);
    });
    if(!picker.open)picker.showModal();
    grid.scrollTop=0;
    grid.querySelector('[aria-current=true]')?.scrollIntoView({block:'nearest'});
 }
 const magnify=$('#zoomPart');
 function zoomLabel(active){
    current.magnified=active;
    magnify.hidden=false;
    magnify.setAttribute('aria-pressed',String(active));
    magnify.querySelector('span').textContent=active?'Xem toàn món':'Soi gần';
    $('#plus').style.display=active?'none':'';
    hint.textContent=active?'Chạm để đổi điểm soi · Chụm để thu phóng':'Kéo để xoay · Chạm vào chi tiết để soi gần';
 }
 function focusPoint(point,limit=1.14){
    const eye=cam.position.clone().sub(point).normalize();
    const distance=current.magnified?cam.position.distanceTo(orbit.target):Math.min(current.fitDistance*.32,limit/Math.min(1,cam.aspect));
    orbit.target.copy(point);
    cam.position.copy(point).addScaledVector(eye,distance);
    orbit.minDistance=.056;
    orbit.enablePan=true;
    zoomLabel(true);orbit.update();draw();
 }
 function fitItem(){
    const {size,angle}=current;
    const h=stage.clientHeight,w=stage.clientWidth;
    if(!w||!h)return;
    renderer.setSize(w,h,false);
    cam.aspect=w/h;cam.fov=34;cam.near=.008;cam.updateProjectionMatrix();
    const center=vec(0,size.y/2,0);
    const direction=vec(Math.sin(angle),current.elevation,Math.cos(angle)).normalize();
    const right=vec().crossVectors(vec(0,1,0),direction).normalize(), up=vec().crossVectors(direction,right);
    // Fit the bounds in the safe area below the name in both phone orientations.
    let d=0;
    const tangent=Math.tan(cam.fov*Math.PI/360);
    for(let i=0;i<8;i++){
       const v=vec(i&1?1:-1,i&2?1:-1,i&4?1:-1).multiply(size).multiplyScalar(.5);
       const span=Math.max(Math.abs(v.dot(right))/(.875*cam.aspect),Math.abs(v.dot(up))/Math.max(.38,1-156/h));
       d=Math.max(d,v.dot(direction)+span/tangent);
    }
    d=Math.max(d,2.52);
    orbit.target.copy(center);
    cam.position.copy(center).addScaledVector(direction,d);
    current.fitDistance=d;zoomLabel(false);
    orbit.enablePan=true;
    orbit.minDistance=.46;orbit.maxDistance=d*3;
    orbit.maxPolarAngle=Math.PI-.01;
    orbit.update();draw();
 }
 const soloGeometry=new WeakMap();
 function useSoloLighting(o){
    if(!o.isMesh)return;
    const source=o.geometry;
    if(!source.attributes._solo)return;
    if(!soloGeometry.has(source)){
       // Reuse positions, UVs and indices when showing the same piece on its own.
       const copy=new source.constructor();
       copy.setIndex(source.index);
       for(const [key,attr] of Object.entries(source.attributes))copy.setAttribute(key,attr);
       copy.setAttribute('color',source.attributes._solo);
       soloGeometry.set(source,copy);
    }
    o.geometry=soloGeometry.get(source);
 }
 function isolate(category,idx,variant){
    if(!current){
       saved={position:cam.position.clone(),rotation:cam.rotation.clone(),target:orbit.target.clone(),
              fov:cam.fov,near:cam.near,polar:orbit.maxPolarAngle,min:orbit.minDistance,max:orbit.maxDistance,enabled:orbit.enabled};
       house.visible=false;keys.clear();drag=null;orbit.enabled=true;
       $('#objectTools').hidden=$('#detail').hidden=false;
       $('.tools').hidden=views.hidden=pad.hidden=true;
       hint.textContent='Kéo để xoay · Chụm hai ngón hoặc cuộn để thu phóng';
    }
    if(model)scene.remove(model);
    model=house.clone(false);
    const [label,defaultParts,deg]=catalog[category][idx];
    const parts=variant?[variant]:defaultParts;
    for(const name of parts){
       if(name==='Then_truot')continue; // already parented to Cua_trai
       const obj=house.getObjectByName(name).clone();
       if(parts.length===1 || (timber&&['Nen_dap','Vach_dat_va_khung'].includes(parts[0])))obj.traverse(useSoloLighting);
       obj.visible=true;
       if(name.startsWith('Cua_'))obj.rotation.y=0;
       if(hinges.has(name))obj.position.copy(hinges.get(name).rest);
       const bar=obj.getObjectByName('Then_truot');
       if(bar)bar.position.x=startX;
       model.add(obj);
    }
    model.visible=true;model.updateMatrixWorld(true);
    const lo=vec(Infinity,Infinity,Infinity),hi=lo.clone().negate(),vertex=vec();
    model.traverse(o=>{
       if(!o.isMesh)return;
       const a=o.geometry.attributes.position;
       for(let j=0;j<a.count;j++){
          vertex.fromBufferAttribute(a,j).applyMatrix4(o.matrixWorld);
          lo.min(vertex);hi.max(vertex);
       }
    });
    const size=hi.clone().sub(lo),scale=2.1/Math.max(size.x,size.y,size.z);
    const cm=n=>Math.max(1,Math.round(n*100));
    $('#dimensions').textContent=[size.x,size.z,size.y].map(cm).join(' × ')+' cm';
    $('#dimensions').title='Ngang × sâu × cao';
    $('#objectName').textContent=label;
    setItemUrl(label);
    $('#section').textContent=sections[category]+' · '+(idx+1)+' / '+catalog[category].length;
    model.position.set(-(lo.x+hi.x)/2,-lo.y,-(lo.z+hi.z)/2).multiplyScalar(scale);
    model.scale.setScalar(scale);
    scene.add(model);
    const pale=parts.some(name=>/^(Am_tra|Chau_|Chen_|Bat_|Khay_dong|Non_la|Man_tuyn|Goi_)/.test(name));
    scene.environmentIntensity=pale ? .63:.81;
    renderer.toneMappingExposure=pale ? .91:1.25;
    current={category,idx,size:size.multiplyScalar(scale),angle:deg*Math.PI/180,
             elevation:parts.includes('Mai_thao_roi')? .34:(size.y<.53? .78:.432)};
    ground.position.y=-.002;
    renderer.shadowMap.needsUpdate=true;
    fitItem();
 }
 function restore(){
    if(!current)return;
    scene.remove(model);model=null;current=null;house.visible=true;setItemUrl(null);
    scene.environmentIntensity=courtyardHouse ? .77:.61;renderer.toneMappingExposure=1.035;
    ground.visible=true;ground.position.y=0;
    $('#objectTools').hidden=$('#detail').hidden=true;
    $('.tools').hidden=views.hidden=false;
    orbit.enablePan=false;magnify.hidden=true;
    orbit.enabled=saved.enabled;orbit.minDistance=saved.min;orbit.maxDistance=saved.max;
    orbit.maxPolarAngle=saved.polar;
    orbit.target.copy(saved.target);cam.position.copy(saved.position);cam.rotation.copy(saved.rotation);
    cam.near=saved.near;cam.fov=saved.fov;cam.updateProjectionMatrix();
    if(!walk)orbit.update();
    renderer.shadowMap.needsUpdate=true;labels();draw();
 }
 function advance(step){
   if(!current)return;
   const n=catalog[current.category].length;
   isolate(current.category,(current.idx+step+n)%n);
 }
 if(catalog.length){
    $('#catalogButtons').hidden=false;
    tabs.forEach((b,i)=>{b.onclick=()=>showGrid(i)});
    $('#interior').onclick=()=>showGrid(0);
    $('#exterior').onclick=()=>showGrid(1);
    $('#list').onclick=()=>showGrid(current.category);
    $('#prev').onclick=()=>advance(-1);
    $('#next').onclick=()=>advance(1);
    $('#backHome').onclick=restore;
    $('#closePicker').onclick=()=>picker.close();
    picker.onclick=e=>{if(e.target===picker&&e.clientX< picker.getBoundingClientRect().left)picker.close()};
 }
 // A short tap on a visible object resolves the closest triangle, including
 // occluders. Orbit gestures, pinch zooms and walls never open an item.
 if(catalog.length){
   const itemByName=new Map();
   catalog.forEach((cat,c)=>cat.forEach(([,parts],i)=>parts.forEach(key=>{
     if(!itemByName.has(key)||parts.length===1)itemByName.set(key,[c,i]);
   })));
   // Show the exact mesh tapped, even when the catalog groups variations together.
   const variants={
     Day_neo:["Day_giang"],
     Bong_sung:['Bong_sung_1','Bong_sung_2','Bong_sung_3','Bong_sung_4'],
     Dua_nuoc:['Dua_nuoc_1','Dua_nuoc_2'],
     Chop_go:['Chop_go_1','Chop_go_2','Chop_go_3','Chop_go_4'],
     Den_long_trai:['Den_long_phai'],Ghe_trong:['Ghe_ngoai'],Goi_trai:['Goi_phai'],Chen_3:['Chen_1','Chen_2','Chen_4','Chen_5'],
     Mon_phai:['Mon_trai'],Chau_phai:['Chau_trai'],Vo_2:['Vo_1','Vo_3'],
     Hu_1:['Hu_2','Hu_3','Hu_4'],Bat_3:['Bat_1','Bat_2','Bat_4','Bat_5'],
     Lo_1:['Lo_2'],Dung_cu_1:['Dung_cu_3','Dung_cu_4'],Dung_cu_2:['Dung_cu_5']
   };
   for(const [base,keys] of Object.entries(variants)){
     if(!itemByName.has(base))continue;
     for(const key of keys)itemByName.set(key,[...itemByName.get(base),key]);
   }
   const pointers=new Set();
   let tap;
   canvas.addEventListener('pointerdown',e=>{
     pointers.add(e.pointerId);
     tap=pointers.size===1&&e.button===0?[e.clientX,e.clientY,performance.now()]:null;
   });
   canvas.addEventListener('pointermove',e=>{
     if(tap&&Math.hypot(e.clientX-tap[0],e.clientY-tap[1])>7)tap=null;
   });
   canvas.addEventListener('pointercancel',e=>{tap=null;pointers.delete(e.pointerId)});
   canvas.addEventListener('pointerup',e=>{
     pointers.delete(e.pointerId);
     if(!tap||performance.now()-tap[2]>470)return;
     tap=null;
     const rect=canvas.getBoundingClientRect();
     const pt=vec((e.clientX-rect.left)*2/rect.width-1,1-(e.clientY-rect.top)*2/rect.height,.5);
     const hit=pickSurface(pt);
     if(current){
       if(hit.mesh)focusPoint(hit.point);
       return;
     }
     for(let o=hit.mesh;o;o=o.parent){
       if(itemByName.has(o.name)){
         if(!['Gach_bat','Gach_bong','Vach_go','Nen_dap','Vach_dat_va_khung','Mai_thao_roi','Mai_bep','Mai_loi','Vach_bep_sau','Nen_bep','Loi_bep','Bac_ben','San_rua','Cau_van','Coc_tram','Lan_can','Chop_go'].includes(o.name)){
           const [cat,i,variant]=itemByName.get(o.name);
           requestAnimationFrame(()=>isolate(cat,i,variant));
         }
         break;
       }
     }
   });
   magnify.onclick=()=>{
     if(!current)return;
     if(current.magnified){fitItem();return}
     // Start on the carved or inlaid part. Project it in the current
     // orientation so that rotating the piece still selects its visible face.
     const [_,parts]=catalog[current.category][current.idx];
     const detail=timber&&({
       An_thu_phong:[.215,.69,.103,.76],Van_phong:[.424,.29,-.275,.524],Gach_bat:[.035,1,.231,.21],An_thu:[-.301,.448,.21,.49],Bo_noc:[0,.61,0,.351],
       Dieu_khac:[-.16,.54,.25,.24],Be_can:[.211,.46,0,.58],Vi_keo:[-.164,.727,0,.84],
       Nen_dap:[.04,1,.38,.355],Cua_bien_0_trai:[-.038,.22,.33,.41],Bep_cui:[.13,.33,0,.93],
       Cot_hien:[0,.061,0],Tu_quy:[-.116,.763,0],Gach_bong:[.035,1,.229,.161],
       Ghe_trong:[-.38,.749,0],Tu_tho:[0,.491,.41],Vach_go:[0,.53,-.143]
     })[parts[0]];
     if(detail){
        cam.updateMatrixWorld();
        const [x,y,z,limit]=detail;
        const uv=vec(x,y,z).multiply(current.size).project(cam);
        if(Math.abs(uv.x)<1&&Math.abs(uv.y)<1){
           const hit=pickSurface(uv);
           if(hit.mesh){focusPoint(hit.point,limit);return}
        }
     }
     // Try the subject centre, then search the nearby visible silhouette.
     for(const [x,y] of [[0,0],[0,.24],[0,-.26],[-.33,0],[.33,0],[-.47,.22],[.46,-.18]]){
        const hit=pickSurface(vec(x,y,.5));
        if(hit.mesh){focusPoint(hit.point);return}
     }
     // Paired pieces can straddle every sample. Aim through a triangle
     // near the screen centre, then resolve the frontmost surface there.
     const uv=vec(),p=vec(),v=vec();
     let best=Infinity;
     model.traverseVisible(mesh=>{
       if(!mesh.isMesh)return;
       const pos=mesh.geometry.attributes.position,idx=mesh.geometry.index?.array;
       const count=idx?idx.length:pos.count;
       for(let i=0;i<count;i+=3){
          p.fromBufferAttribute(pos,idx?idx[i]:i);
          for(let k=i+1;k<=i+2;k++)p.add(v.fromBufferAttribute(pos,idx?idx[k]:k));
          p.multiplyScalar(1/3).applyMatrix4(mesh.matrixWorld).project(cam);
          if(Math.abs(p.z)>1)continue;
          const score=(p.x*cam.aspect)**2+p.y**2;
          if(score<best){best=score;uv.copy(p)}
       }
     });
     if(!Number.isFinite(best)){fitItem();return}
     const hit=pickSurface(uv.clone());
     focusPoint(hit.point||uv.unproject(cam));
   };
   function pickSurface(pt){
     const root=current?model:house;
     root.updateMatrixWorld(true);cam.updateMatrixWorld();
     const origin=cam.position,dir=pt.unproject(cam).sub(origin).normalize();
     let distance=Infinity,match=null;
     const a=vec(),b=vec(),c=vec(),h=vec(),s=vec(),q=vec();
     root.traverseVisible(mesh=>{
       if(!mesh.isMesh)return;
       const g=mesh.geometry;
       if(!g.boundingSphere)g.computeBoundingSphere();
       const center=g.boundingSphere.center.clone().applyMatrix4(mesh.matrixWorld).sub(origin);
       const scale=mesh.matrixWorld.getMaxScaleOnAxis();
       const t=center.dot(dir),r=g.boundingSphere.radius*scale;
       if(t+r<0||t-r>distance||center.lengthSq()-t*t>r*r)return;
       const inv=mesh.matrixWorld.clone().invert();
       const o=origin.clone().applyMatrix4(inv),d=dir.clone().transformDirection(inv);
       const pos=g.attributes.position,idx=g.index?.array,len=idx?idx.length:pos.count;
       for(let i=0;i<len;i+=3){
         a.fromBufferAttribute(pos,idx?idx[i]:i);
         b.fromBufferAttribute(pos,idx?idx[i+1]:i+1).sub(a);
         c.fromBufferAttribute(pos,idx?idx[i+2]:i+2).sub(a);
         h.crossVectors(d,c);
         const det=b.dot(h);
         if(Math.abs(det)<1e-10)continue;
         s.copy(o).sub(a);
         const u=s.dot(h)/det;
         if(u<0||u>1)continue;
         q.crossVectors(s,b);
         const v=d.dot(q)/det;
         if(v<0||u+v>1)continue;
         const z=c.dot(q)*scale/det;
         if(z>cam.near&&z<distance){distance=z;match=mesh}
       }
     });
     return {mesh:match,point:match?origin.clone().addScaledVector(dir,distance):null};
   }
 }

 function draw(){
   if(!queued){queued=true;requestAnimationFrame(render)}
 }
 function render(time){
   queued=false;
   const elapsed=Math.min(.38,(time-prev)/1000),dt=Math.min(.06,elapsed);prev=time;
   const target=Number(opened);
   if(current){ground.visible=cam.position.y>=0;renderer.render(scene,cam);return}
   if(courtyardHouse)for(const [kind,state] of Object.entries(auxiliary)){
     const delta=Number(state.open)-state.t;
     if(!delta)continue;
     state.t+=Math.sign(delta)*Math.min(Math.abs(delta),elapsed*1.48);
     articulate(kind,state.t);
     draw();
   }
   if(progress!==target){
     progress+=Math.sign(target-progress)*Math.min(Math.abs(target-progress),elapsed*(latch?1.08:1.48));
     pose(progress);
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
       if(courtyardHouse)cam.position.y=lift+eyeHeight+floorOffset(cam.position.x,-cam.position.z);
       if(canal)cam.position.y=lift+eyeHeight-stairDrop(cam.position.x);
       draw();
     }
     cam.rotation.set(pitch,-yaw,0,'YXZ');
   }
   if(courtyardHouse&&!walk){
     const near=Math.max(.035,(cam.position.distanceTo(orbit.target)-14)*.06);
     if(Math.abs(cam.near-near)>.003){cam.near=near;cam.updateProjectionMatrix()}
   }
   renderer.render(scene,cam);
 }
 // Floor plan coordinates use metres, with +y towards the back wall.
 function clear(x,y){
   if(timber){
     if(progress<.9&&Math.abs(y+.2)<.24&&Math.abs(x)<5.25)return false;
     if(x< -7.83||x>7.83||y<(hue?-10.45:-6.09)||y>(hue?13.5:16.81))return false;
     if(y< -2.12&&y> -3.15&&Math.abs(x)>2.63)return false;
     if(south&&y>6.12&&y<7.88&&x>5.46)return false;
     if(y>5.75&&y<6.26&&x>3.59&&x<5.11&&auxiliary.private.t<.91)return false;
     if(Math.abs(Math.abs(x)-5.25)<.278&&y>.71&&y<2.151&&auxiliary.private.t<.91)return false;
     if(auxiliary.private.t>.15){
       if(y>.711&&y<1.112&&Math.abs(x)>5.22&&Math.abs(x)<6.61)return false;
       if(x>4.716&&x<5.213&&y>4.46&&y<6)return false;
     }
     if(y>(hue?10.43:13.78)&&x< -3.02&&auxiliary.private.t<.91)return false;
     if(auxiliary.window.t>.12){
       const at=(xs)=>xs.some(c=>Math.abs(x-c)<.171);
       if(y> -1.06&&y<0&&at([-7.302,-5.948,5.948,7.302]))return false;
       if(y>6&&y<7.14&&at([-7.335,-5.915,-4.29,-2.71]))return false;
       if(south&&x>1.86&&x<3&&Math.abs(Math.abs(y-11.306)-.765)<.175)return false;
       if(hue&&y>7.49&&y<8.54&&at([-.005,1.505,5.915,7.195]))return false;
     }
   }else if(courtyardHouse){
     const main=Math.abs(x)<8.025 && y>=-2.54 && y<6.336;
     const steps=Math.abs(x)<3.91 && y>=-3.55 && y<=-2.49;
     const court=Math.abs(x)<8.265 && y>=-6.899 && y<=-3.43;
     const door=x>4.104 && x<4.855 && y>6.266 && y<7.22;
     const rear=x> -8.023 && x<8.002 && y>6.923 && y<12.848;
     if(rear){
        // Avoid the moving doors in the two private rooms.
        if(x< -3.42 && y>10.25 && y<10.78 && auxiliary.private.t<.9)return false;
        if(x< -3.42 && y>=10.41 && x> -3.76)return false;
     }
     if(auxiliary.window.t>.12){
       const over=(a,b,starts,span)=>y>a&&y<b&&starts.some(c=>Math.abs(x-c)<span);
       if(over(-1.02,-.04,[-7.427,-6.073,6.073,7.427],.138)||
          over(6.5,7.65,[-7.46,-6.04,-4.33,-2.75,5.7,7.21],.141)||
          over(8.43,9.65,[-.651,1.025,3.155,4.831],.14)||
          over(8.84,9.62,[5.208,6.092,7.306,8.19],.137))return false;
     }
     if(!main&&!steps&&!court&&!door&&!rear)return false;
   }else if(canal){
     const main=x>=-3.09&&x<=3.09&&y>=-1.72&&y<=plan.d-.15;
     const bridge=x>=-6.94&&x<=-3.07&&y>=-.986&&y<=-.31;
     const stairs=x>=3.08&&x<=5.55&&y>=-1.47&&y<=-.71;
     const dock=x>=5.53&&x<=6.89&&y>=-2.49&&y<=1.56;
     if(!main&&!bridge&&!stairs&&!dock)return false;
   }else if(plan.connection && y>plan.d-.13){
     const {bridge:[l,r],kitchen:[a,b,c,d]}=plan.connection;
     const bridge=y<b+.14 && x>l+.185 && x<r-.185;
     const inside=y>=b && y<=d-.13 && x>=a+.12 && x<=c-.12;
     if(!bridge&&!inside)return false;
   }else{
     if(y< -plan.porch-.24||y>plan.d-.13||x< -plan.w+.11)return false;
     const annex=id==='nha-dat-chai-bep'&&y>.12&&y<3.57;
     if(x>plan.w+(annex?2.32:0))return false;
   }
   if(!courtyardHouse&&y<.02&&y>-.18-plan.half&&Math.abs(Math.abs(x-plan.door)-plan.half)<.205)return false;
   return !plan.blocks.some(([a,b,c,d,r])=>{
     const u=Math.max(0,Math.min(a,c)-x,x-Math.max(a,c));
     const v=Math.max(0,Math.min(b,d)-y,y-Math.max(b,d));
     return u*u+v*v<(.212+r)**2;
   });
 }
 function home(){
   if(current){fitItem();return}
   const w=stage.clientWidth,h=stage.clientHeight;
   if(!w||!h)return;
   renderer.setSize(w,h,false);
   if(courtyardHouse){
     cam.near=walk||closeup ? .035:.72;
     cam.far=245;
   }
   cam.aspect=w/h;cam.fov=walk?(w<h?78:64):35;cam.updateProjectionMatrix();
   if(closeup){draw();return}
   if(!walk){
     const [x,y,z]=canal&&!cover.visible?[0,1.28,1.91]:plan.center;
     const size=timber?(cover.visible?27.1:19.62):courtyardHouse?(cover.visible?25.94:19.68):canal&&!cover.visible?10.28:three&&!cover.visible?13.1:plan.span||10.45;
     const dist=Math.max(size/cam.aspect,timber?(cover.visible?19.25:26.52):courtyardHouse?(cover.visible?17.58:23.14):canal?(cover.visible?12.72:10.76):three?(cover.visible?13.84:16.42):cover.visible?(porch?7.89:9.51):size*.826)/(2*Math.tan(35*Math.PI/360));
     orbit.target.set(timber&&cover.visible?x-.35:courtyardHouse&&cover.visible?x+.37:x,cover.visible?z:canal?1.91:1.1,-y);
     cam.position.copy(new T.Vector3(...(timber?(cover.visible?[.339,.531,1]:[.001,1,.026]):courtyardHouse?(cover.visible?[.385,.456,1]:[.001,1,.039]):canal?(cover.visible?[.466,.478,1]:[.001,1,.098]):three?(cover.visible?[1.08,.826,1]:[.001,1,.082]):cover.visible?[.49,porch ? .299:.348,1]:[.04,1,.28])).normalize().multiplyScalar(dist)).add(orbit.target);
     orbit.maxPolarAngle=Math.PI*.493;orbit.minDistance=2.65;orbit.maxDistance=dist*2.65;orbit.update();
   }
   draw();
 }
 function labels(){
   if(courtyardHouse){
     for(const [button,kind,title] of [['shutters','window','cửa sổ'],['bathDoors','private','cửa phụ']]){
       const open=auxiliary[kind].open;
       $('#'+button).textContent=(open?'Đóng ':'Mở ')+title;
       $('#'+button).setAttribute('aria-pressed',String(open));
     }
     $('#bathDoors').title='Hai cửa phòng tắm và vệ sinh';
   }
   if(courtyardHouse)$('#goKitchen').textContent=views.value==='kitchen'?'Sân nhà':'Nhà bếp';
   if(canal)$('#goKitchen').textContent=views.value==='boat'?'Cầu ván':'Bến xuồng';
   if(three)$('#goKitchen').textContent=views.value==='kitchen'?'Lối đi':'Bếp sau';
   roof.textContent=cover.visible?'Tháo mái':'Lắp mái';
   door.textContent=opened?'Đóng cửa':'Mở cửa';
   enter.textContent=walk?'Ra ngoài':'Vào nhà';
   door.hidden=walk;
   roof.hidden=walk;
   pad.hidden=!walk;
   hint.textContent=walk?'Kéo để nhìn · Giữ mũi tên để đi · Chạm đồ để xem':'Kéo để xoay · Chụm để thu phóng · Chạm đồ để xem';
 }
 function mode(inside){
   closeup=false;walk=inside;orbit.enabled=!inside;setRoof(true);
   renderer.shadowMap.needsUpdate=true;
   if(views)views.value=inside?'inside':'home';
   keys.clear();drag=null;
   if(walk){
     travel=0;yaw=0;pitch=-.174;opened=true;
     if(courtyardHouse)auxiliary.private.open=true;
     eyeHeight=1.728;cam.position.set(plan.door,eyeHeight+lift,plan.porch+(canal ? .056:.22));
   }
   labels();home();
 }
 enter.onclick=()=>mode(!walk);
 door.onclick=()=>{opened=!opened;labels();draw()};
 roof.onclick=()=>{
   closeup=false;
   setRoof(!cover.visible);
   renderer.shadowMap.needsUpdate=true;
   if(views)views.value=cover.visible?'home':'top';
   labels();home();
 };
 if(views && catalog.length){
   views.hidden=false;
   // Eye positions use the floor plan axes. Orbit presets use glTF axes.
   if(courtyardHouse){
     views.querySelector('[value=thatch]').textContent='Ngói âm dương';
     views.querySelector('[value=kitchen]').textContent='Bếp sau nhà';
     views.querySelector('[value=bed]').textContent='Buồng ngủ trái';
     for(const [key,label] of [['front','Sân nhà'],['door','Cửa bức bàn'],['window','Cửa sổ hiên'],['courtyard','Sân sau'],['wash','Sau bình phong'],['bath','Nhà tắm'],['wc','Nhà vệ sinh'],['altar','Gian thờ'],['inscription','Hoành phi'],['daybed','Sập gụ và tủ chè'],['second','Buồng ngủ phải'],['wardrobe','Tủ áo'],['passage','Cửa hậu'],['rear','Lối bếp'],['granary','Kho thóc'],['stove','Lò và nồi đất'],['jar','Lu nước']]){
       views.add(new Option(label,key));
     }
     if(timber){
       for(const [key,title] of Object.entries({door:'Cửa lá sách',daybed:'Bộ ván ngựa',courtyard:'Sân nước',rear:'Hành lang',granary:'Bàn ăn',jar:'Đôi lu và sàn rửa'})){
         views.querySelector('[value='+key+']').textContent=title;
       }
       views.add(new Option('Bao lam hiên','carving'));
       for(const [key,title] of Object.entries({seasons:'Bao lam tứ quý',inlay:'Tủ thờ khảm ốc',bench:'Trường kỷ khảm ốc',stone:'Chân tảng sen',tile:'Gạch bông',panels:'Vách gỗ'})){
         views.add(new Option(title,key));
       }
     }
     if(hue){
       for(const [key,title] of Object.entries({door:'Cửa bảng khoa',daybed:'Sập gụ',thatch:'Ngói liệt',carving:'Đầu kèo tứ linh',tile:'Gạch Bát Tràng',stone:'Chân tảng',granary:'Nhà ngang'})){
         views.querySelector('[value='+key+']').textContent=title;
       }
       for(const [key,title] of Object.entries({screen:'Bình phong',basin:'Bể cạn và non bộ',ridge:'Bờ nóc khảm sành',study:'Án thư',beam:'Bộ vì kèo',silk:'Đèn lồng'})){
         views.add(new Option(title,key));
       }
     }
     const q=$('#goKitchen');q.hidden=false;
     q.onclick=()=>{views.value=views.value==='kitchen'?'front':'kitchen';views.onchange()};
   }
   if(three){
     const kitchen=views.querySelector('[value=kitchen]');
     kitchen.textContent='Nhà bếp phụ';
     views.add(new Option('Gian thờ','altar'));
     views.add(new Option('Lối đi ra bếp','passage'));
     views.add(new Option('Ngoài bếp','outside'));
     views.add(new Option('Chỗ rửa','sink'));
     const shortcut=$('#goKitchen');
     shortcut.hidden=false;
     shortcut.onclick=()=>{
       views.value=views.value==='kitchen'?'passage':'kitchen';
       views.onchange();
     };
     views.add(new Option('Buồng đông','east'));
   }
   if(canal){
     for(const [value,title] of [['boat','Bến xuồng'],['footbridge','Cầu ván'],['landing','Sàn rửa'],['hammock','Võng vải'],['net','Lưới chài'],['piles','Dưới sàn'],
       ['lily','Hoa súng'],['prow','Mũi xuồng'],['seat','Lòng xuồng'],['lo','Lờ cá'],['wash','Thau rửa'],
       ['steps','Bậc xuống bến'],['shutter','Cửa chớp'],['prep','Bàn làm bếp'],['jar','Lu và gáo dừa'],['stove','Lò đất']]){
       views.add(new Option(title,value));
     }
     const quick=$('#goKitchen');
     quick.hidden=false;
     quick.onclick=()=>{
       views.value=views.value==='boat'?'footbridge':'boat';
       views.onchange();
     };
   }
   if(!porch && !three && !canal && !courtyardHouse)views.add(new Option('Cửa thông sang bếp','passage'));
   const rooms=timber?{
     front:[0,-6.04,1.984,0,.112],porch:[-.08,-4.4,1.876,0,.016],
     altar:[0,2.125,1.697,0,-.091],tea:[-1.95,1.143,1.622,-.658,-.318],
     daybed:[2.136,.81,1.615,.501,-.332],bed:[-5.777,1.357,1.601,-.361,-.208],
     second:[5.804,1.423,1.627,.319,-.295],wardrobe:[5.84,1.361,1.61,1.57,-.283],
     passage:[4.365,4.163,1.653,0,-.093],rear:[1.817,7.002,1.609,1.317,-.086],
     courtyard:[-.425,7.294,1.758,-.29,-.123],wash:[-2.598,12.864,1.72,-1.054,-.192],
     bath:[-4.286,14.185,1.576,.079,-.496],wc:[-6.596,14.171,1.56,-.044,-.582],
     granary:[4.213,8.442,1.66,.56,-.299],kitchen:[5.354,12.941,1.692,.083,-.186],
     stove:[5.932,14.48,1.577,.34,-.471],shelf:[4.21,14.211,1.561,.022,-.194]
   }:courtyardHouse?{
     front:[0,-6.816,1.99,0,.09],
     porch:[.09,-4.38,1.881,0,-.012],
     altar:[.008,2.842,1.718,0,-.107],
     tea:[-2.048,1.075,1.713,-.589,-.31],
     daybed:[2.124,.823,1.679,.477,-.216],
     bed:[-5.784,1.069,1.614,-.35,-.193],
     second:[5.875,.976,1.701,.321,-.231],
     wardrobe:[5.644,1.245,1.623,1.58,-.265],
     passage:[4.479,5.22,1.676,0,-.105],
     rear:[7.694,7.946,1.755,-1.069,-.048],
     courtyard:[-1.544,7.792,1.825,-.799,-.134],
     wash:[-3.145,9.278,1.781,-1.13,-.162],
     bath:[-4.741,10.573,1.621,.13,-.504],
     wc:[-7.113,10.53,1.587,.038,-.568],
     granary:[6.7,8.888,1.757,.02,-.211],
     kitchen:[2.088,9.244,1.796,.012,-.151],
     stove:[2.277,10.528,1.642,.731,-.434],
     shelf:[1.112,10.148,1.551,-.051,-.141]
   }:canal?{
     footbridge:[-6.21,-.69,1.722,1.56,-.096],
     landing:[6.28,-1.758,1.569,-1.34,-.097],
     hammock:[.201,-1.196,1.545,-1.604,-.296],
     kitchen:[1.081,2.211,1.532,.572,-.386],
     tea:[.448,.933,1.478,1.416,-.427],
     bed:[-.748,1.314,1.534,-.82,-.294],
     shelf:[.206,2.163,1.458,-.054,-.107]
   }:three?{
     altar:[.27,1.12,1.61,-.082,-.097],
     bed:[-1.94,1.44,1.54,-.53,-.226],
     east:[2.717,1.28,1.54,.298,-.24],
     kitchen:[2.033,7.979,1.642,.643,-.247],
     passage:[2.037,3.19,1.64,0,-.106],
     sink:[2.12,8.416,1.538,-1.00,-.304],
     tea:[1.04,1.236,1.521,-.819,-.432],
     shelf:[1.321,9.024,1.504,0,-.135]
   }:!porch?{
     kitchen:[3.78,.791,1.576,.36,-.397],
     bed:[-.89,1.331,1.541,-.753,-.232],
     tea:[1.458,1.496,1.518,-.947,-.383],
     shelf:[2.11,1.991,1.46,0,-.153],
     passage:[2.009,1.185,1.545,1.393,-.202]
   }:{
     kitchen:[1.081,2.211,1.532,.572,-.386],
     bed:[-.341,1.126,1.496,-.775,-.184],
     tea:[.478,2.122,1.554,2.166,-.421],
     shelf:[.044,2.09,1.46,-.002,-.164]
   };
   if(hue)Object.assign(rooms,{
     front:[0,-5.46,1.938,0,.104],tea:[-1.045,1.921,1.626,-1.076,-.305],
     daybed:[2.622,1.114,1.66,.389,-.359],rear:[4.303,6.614,1.626,0,-.075],
     courtyard:[-1.98,7.397,1.742,-1.38,-.195],wash:[-2.641,9.576,1.678,-1.12,-.173],
     bath:[-4.286,10.886,1.576,.079,-.496],wc:[-6.596,10.868,1.56,-.044,-.582],
     granary:[3.65,9.468,1.637,-1.076,-.28],kitchen:[4.176,9.673,1.66,.351,-.216],
     stove:[5.93,11.125,1.56,.31,-.481],shelf:[4.21,10.766,1.56,.022,-.194],
     study:[2.45,4.176,1.686,.44,-.495],beam:[.21,1.6,1.75,.928,.93]
   });
   views.onchange=()=>{
     const v=views.value;
     if(v==='home'||v==='inside'){mode(v==='inside');return}
     if(v==='top'){mode(false);roof.click();return}
     const room=rooms[v];mode(!!room);views.value=v;labels();
     if(room){
       const [x,y,z,a,b]=room;
       yaw=a;pitch=b;travel=1;progress=1;
       pose(1);
       eyeHeight=z;cam.position.set(x,z+lift+(courtyardHouse?floorOffset(x,y):0)-(canal?stairDrop(x):0),-y);
     }else{
       closeup=true;
       const angles=timber?{
         seasons:[[0,2.678,-4.77],[.07,2.452,-.245]],
         inlay:[[0,1.052,-5.055],[.16,1.294,-2.317]],
         bench:[[-4.422,1.081,-3.09],[-2.339,1.681,-2.415]],
         stone:[[-1.75,.718,1.91],[-1.299,1.021,2.996]],
         tile:[[.552,.39,-1.055],[.771,1.839,-.195]],
         panels:[[5.25,1.823,-3.25],[1.745,2.085,-1.836]],
         door:[[0,1.71,.21],[.32,1.95,6.55]],window:[[-6.625,1.916,.17],[-6.38,2.061,3.73]],
         flowers:[[3.856,.744,1.71],[3.135,1.184,3.061]],pot:[[-3.5,1.101,-3.09],[-3.16,1.495,-2.504]],
         light:[[2.582,2.349,1.914],[2.793,2.363,3.005]],jar:[[.89,.765,-15.221],[-.421,2.209,-11.4]],
         thatch:[[.412,4.46,1.12],[1.756,7.153,4.257]],
         inscription:[[0,2.391,-5.79],[.085,2.346,-2.433]],carving:[[0,3.062,1.95],[.3,2.89,5.011]],
         back:[[0,2.449,-7.41],[-9.941,15.85,-42.028]],side:[[1.096,2.331,-5.53],[42.567,15.118,7.72]]
       }:courtyardHouse?{
         door:[[0,1.525,.21],[.473,1.767,6.421]],
         window:[[-6.743,1.971,.177],[-6.415,2.092,3.512]],
         flowers:[[3.856,.744,2.035],[3.135,1.184,3.363]],
         pot:[[-3.487,1.095,-3.325],[-2.758,1.564,-3.001]],
         light:[[2.582,2.459,2.211],[2.731,2.502,3.312]],
         jar:[[6.011,1.029,.874],[6.03,1.958,2.536]],
         thatch:[[.258,4.46,.493],[1.346,6.632,3.92]],
         inscription:[[0,2.401,-6.286],[.085,2.378,-2.945]],
         back:[[0,2.448,-4.61],[-5.941,13.792,-39.028]],
         side:[[1.096,2.031,-2.33],[35.567,12.118,9.72]]
       }:canal?{
         lily:[[-3.55,.399,3.536],[-3.893,1.026,4.172]],
         prow:[[5.93,.839,3.466],[7.1,2.16,5.34]],
         seat:[[2.899,.561,3.56],[2.52,1.95,4.9]],
         lo:[[6.782,.912,.032],[6.184,1.72,1.527]],
         wash:[[6.374,.807,-.946],[7.47,1.989,.325]],
         steps:[[4.24,1.541,1.11],[6.688,2.987,3.598]],
         shutter:[[3.174,3.237,-1.385],[6.511,3.58,-.645]],
         prep:[[2.654,2.389,-2.714],[1.748,2.982,-2.188]],
         jar:[[2.394,2.486,.452],[1.365,3.532,1.187]],
         stove:[[1.552,2.417,-3.783],[1.97,3.336,-1.924]],
         boat:[[3.69,1.04,3.224],[8.397,4.863,11.56]],
         net:[[2.239,2.918,1.74],[3.057,3.34,4.35]],
         piles:[[1.198,1.02,1.613],[3.58,1.194,6.382]],
         thatch:[[.911,5.19,-.448],[3.838,7.265,5.66]],
         porch:[[.173,2.813,1.371],[-.28,3.134,7.93]],
         pot:[[1.846,2.529,-1.16],[1.747,2.719,-.602]],
         flowers:[[-6.762,2.577,1.64],[-6.116,2.963,2.713]],
         light:[[-2.303,3.505,1.601],[-2.636,3.714,2.772]],
         back:[[0,2.591,-1.611],[-7,5.585,-16.55]],
         side:[[2.65,2.234,-.25],[16.14,5.995,4.81]]
       }:three?{
         thatch:[[1.34,3.6,-.52],[3.18,5.61,4.71]],
         porch:[[-2.91,1.14,1.107],[-3.1,1.726,5.53]],
         pot:[[0,.92,-2.174],[-.192,1.134,-1.678]],
         flowers:[[2.177,.576,1.145],[2.093,2.12,2.063]],
         light:[[2.783,1.916,1.63],[2.49,2.02,3.22]],
         back:[[.5,1.87,-4.72],[-8,6.2,-21.6]],
         side:[[1.6,1.81,-4.45],[18.8,6.28,-5.4]],
         outside:[[3.0,1.7,-8.44],[11.845,5.83,-3.65]]
       }:!porch?{
         thatch:[[1.12,3.512,-.482],[3.059,5.23,4.88]],
         porch:[[2.045,1.14,.811],[2.28,1.58,4.751]],
         pot:[[.123,.914,-2.42],[-.118,1.118,-1.929]],
         flowers:[[-2.403,.57,1.346],[-2.16,1.037,2.797]],
         light:[[1.949,1.916,1.42],[1.77,1.975,2.973]],
         back:[[1,1.87,-2.31],[-6,4,-15.6]],
         side:[[3.1,1.56,-1.88],[15.2,4.12,1.954]]
       }:{
         thatch:[[1.12,3.512,.482],[3.059,5.23,4.88]],
         porch:[[-1.865,1.262,.882],[-2.232,1.64,4.862]],
         pot:[[1.837,.918,-1.16],[1.64,1.106,-.656]],
         flowers:[[2.302,.578,1.677],[2.62,1.135,3.24]],
         light:[[2.192,1.916,1.604],[1.98,1.975,3.14]],
         back:[[0,1.87,-2.31],[-6,4,-13.6]],
         side:[[2.6,1.81,-2],[12.2,3,-4.6]]
       };
       if(hue)Object.assign(angles,{
         screen:[[0,1.254,9.07],[.328,2.026,16.67]],
         basin:[[0,.883,6.67],[.632,2.295,3.068]],
         ridge:[[0,6.429,-2],[2.384,6.841,2.569]],
         silk:[[-2.261,2.465,1.61],[-2.013,2.534,3.441]],
         carving:[[-1.75,3.059,2.18],[-1.601,2.313,3.074]],
         door:[[0,1.826,.232],[.213,1.964,5.512]],
         light:[[2.948,2.349,1.914],[3.176,2.363,3.005]],
         jar:[[-6.015,.667,-7.629],[-3.629,1.911,-7.296]],
         back:[[0,1.969,-6.674],[-7.414,15.85,-39.912]]
       });
       const [target,eye]=angles[v];
       if(courtyardHouse){
          cam.near=.035;
          // Widen the lens in portrait mode instead of moving the eye through a door.
          const inset=timber&&({door:hue ? .344 : 0,screen:.37,basin:.557,ridge:.477,silk:.254,carving:.278,seasons:.398,inlay:.396,bench:.43,stone:.286,tile:.326,panels:.471})[v];
          cam.fov=inset?Math.max(35,2*Math.atan(inset/cam.aspect)*180/Math.PI):v==='inscription'?Math.max(35,2*Math.atan(.325/cam.aspect)*180/Math.PI):35;
          cam.updateProjectionMatrix();
       }
       orbit.target.set(...target);
       cam.position.set(...eye);
       const zoom={screen:0,basin:0,ridge:0,silk:0,carving:0,inlay:0,seasons:0,bench:0,panels:0,stone:0,tile:0,door:.91,window:.912,lily:.73,lo:.84,wash:.8,jar:.48,prep:.57,stove:.56,seat:.75,boat:1.156,pot:.79,flowers:.69,light:.55,side:1.12,back:1.17}[v]??.97;
       cam.position.sub(orbit.target).multiplyScalar(canal&&v==='jar'?1.28:courtyardHouse&&['thatch','inscription'].includes(v)?1:courtyardHouse&&['pot','light','jar'].includes(v)?(cam.aspect<.75?1.28:1):Math.max(1,(hue&&v==='door'?0:zoom)/cam.aspect)).add(orbit.target);
       orbit.maxPolarAngle=Math.PI*(hue&&v==='carving' ? .81 : .493);
       orbit.minDistance=v==='pot' ? .17 : .45;orbit.update();
     }
     draw();
   };
 }
 $('#reset').onclick=()=>{
    opened=false;auxiliary.window.open=true;auxiliary.private.open=false;mode(false);
 };
 orbit.addEventListener('change',draw);
 canvas.addEventListener('pointerdown',e=>{
   if(!walk||current)return;
   drag=e;canvas.setPointerCapture(e.pointerId);
 });
 canvas.addEventListener('pointermove',e=>{
   if(current||!walk||drag?.pointerId!==e.pointerId)return;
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
   if(picker.open)return;
   if(current){
     if(e.key==='Escape')restore();
     if(e.key==='ArrowLeft')advance(-1);
     if(e.key==='ArrowRight')advance(1);
     return;
   }
   const key=arrows[e.code]||e.code;
   if(walk&&['KeyA','KeyS','KeyW','KeyD'].includes(key)){
     e.preventDefault();keys.add(key);draw();
   }
 };
 window.onkeyup=e=>keys.delete(arrows[e.code]||e.code);
 window.onblur=()=>keys.clear();
 labels();$('.tools').hidden=false;home();
 const requested=new URLSearchParams(location.search).get('vat');
 const preset=new URLSearchParams(location.search).get('goc');
 if(!requested && (three||canal||courtyardHouse) && preset && Array.from(views.options).some(o=>o.value===preset)){
   views.value=preset;views.onchange();
 }
 if(requested)catalog.forEach((category,c)=>{
    const i=category.findIndex(([label])=>itemId(label)===requested);
    if(i>=0)isolate(c,i);
 });
 renderer.render(scene,cam);
 stage.dataset.renderer='webgl';still.hidden=true;
 new ResizeObserver(home).observe(stage);
}
run().catch(err=>{
 console.error(err);stage.dataset.renderer='raster';canvas.hidden=true;
 $('.tools').hidden=true;still.hidden=false;
 hint.textContent='Ảnh xem trước · Kiểm tra kết nối và hỗ trợ WebGL 2 để mở mô hình.';
});
