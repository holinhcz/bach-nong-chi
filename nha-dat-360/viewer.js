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
const wing=id==='nha-dat-chai-bep';
const porch=id==='nha-dat-ba-gian'||wing||id==='nha-dat-hien-tre', three=id==='nha-dat-ba-gian', views=$('#views');
let shell=porch&&new URLSearchParams(location.search).get('ban')==='chi-nha';
const shellFile='./'+id+'-chi-nha.glb?v=men23';
if(porch&&window===window.top){
 const link=new URL(location.href);
 link.searchParams.delete('vat');
 if(shell)link.searchParams.delete('ban');else link.searchParams.set('ban','chi-nha');
 $('#switchHouse').href=link;
 $('#switchHouse').textContent=shell?'Bản đầy đủ':'Chỉ nhà';
 $('#saveHouse').href=shellFile;
 $('#saveHouse').download=id+'-chi-nha.glb';
 if(three)$('#saveHouse').textContent='Tải GLB · 25,35 MB';
 else if(wing)$('#saveHouse').textContent='Tải GLB · 14,55 MB';
 $('#saveHouse').hidden=!shell;
 $('#standaloneHouse').hidden=false;
}
const canal=id==='nha-dat-san-kenh';
const hue=id==='nha-dat-ruong-hue';
const south=id==='nha-dat-co-nam-bo';
const timber=hue||south;
const courtyardHouse=timber||id==='nha-dat-ngoi-bac';
const version=hue?'hue4':south?'nambo5':courtyardHouse?'ngoi5':canal?'kenh2':porch?'bap24':'hai6';
document.title=names.get(id)+' · Nông Bách Chí';
if(shell)still.hidden=true;else still.src='../thu-vien-3d/anh/'+id+'.webp?v='+version;
still.alt=names.get(id);
canvas.setAttribute('aria-label',names.get(id));

async function run(){
 const T=await import('../san-lang-360/three-r170.min.js'+(three?'?v=instances1':''));
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(35,1,.035,120);
 const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
 const homeRatio=Math.min(devicePixelRatio,timber?1.6:2);
 renderer.setPixelRatio(homeRatio);
 function soloResolution(w,h){
    // Keep the full scene inexpensive. Only spend native pixels on a single item.
    if(!porch)return;
    const ratio=Math.max(homeRatio,Math.min(devicePixelRatio,3.5,Math.sqrt(3200000/(w*h))));
    if(renderer.getPixelRatio()!==ratio)renderer.setPixelRatio(ratio);
 }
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
   sun.target.position.set(.45,0,hue?-6.72:south?-6.4:-2.69);scene.add(sun.target);
   sun.position.set(9,18,15);
   Object.assign(sun.shadow.camera,{left:-22,right:22,top:22,bottom:-22,far:55});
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
 const revision=porch?'77faeaa7c6397819e11cf9582dbce933d040994c':'refs/heads/main';
 const loader=new T.GLTFLoader();
 const assetBase=(location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/'+revision+'/':'../')+'thu-vien-3d/tep/'+id;
 async function layer(url){
   const response=await fetch(url);
   if(!response.ok)throw new Error(url+' '+response.status);
   const bytes=await response.arrayBuffer();
   const {scene}=await loader.parseAsync(bytes,'');
   return {scene,bytes};
 }
 // All three layouts reference the same immutable geometry and texture buffer.
 // Rejoin the two buffers in memory to keep the full-house GLB self-contained.
 async function furniture(){
   const base=new URL(assetBase+'-do-dac.gltf',location.href);
   const get=async url=>{
     const response=await fetch(url,{cache:'force-cache'});
     if(!response.ok)throw new Error(url+' '+response.status);
     return response;
   };
   const [doc,common,local]=await Promise.all([
     get(base).then(r=>r.json()),
     get(new URL('nha-tranh-do-chung.bin',base)).then(r=>r.arrayBuffer()),
     get(new URL(id+'-do-dac.bin',base)).then(r=>r.arrayBuffer())
   ]);
   const buffers=[common,local];
   if(doc.buffers.length!==2||buffers.some((b,i)=>b.byteLength!==doc.buffers[i].byteLength))
     throw new Error('Dung lượng dữ liệu đồ đạc không khớp');
   for(const view of doc.bufferViews){
     if(view.buffer===1)view.byteOffset+=common.byteLength;
     view.buffer=0;
   }
   const size=common.byteLength+local.byteLength;
   doc.buffers=[{byteLength:size}];
   const json=new TextEncoder().encode(JSON.stringify(doc));
   const length=(json.length+3)&~3;
   const bytes=new ArrayBuffer(28+length+size);
   new Uint32Array(bytes,0,5).set([0x46546c67,2,bytes.byteLength,length,0x4e4f534a]);
   new Uint8Array(bytes,20,length).fill(32).set(json);
   new Uint32Array(bytes,20+length,2).set([size,0x004e4942]);
   new Uint8Array(bytes,28+length).set(new Uint8Array(common));
   new Uint8Array(bytes,28+length+common.byteLength).set(new Uint8Array(local));
   const {scene}=await loader.parseAsync(bytes,'');
   return {scene,bytes};
 }
 const [plans,glb,initialProps]=await Promise.all([
   fetch('./mat-bang.json?v='+(porch?'bap24':'noithat8')).then(r=>r.json()),
   porch?layer(shellFile):loader.loadAsync(assetBase+'.glb?v='+version),
   porch&&!shell?furniture():null
 ]);
 const plan=plans[id],house=glb.scene,cover=house.getObjectByName('Mai_thao_roi');
 let props=initialProps;
 const slider=three?house.getObjectByName('Canh_tam'):null;
 let slide=0,bathOpen=false;
 if(slider){
   const button=$('#bathSlide');
   button.hidden=false;
   stage.dataset.bath='closed';
   button.onclick=()=>{
     bathOpen=!bathOpen;
     button.textContent=bathOpen?'Đóng cửa tắm':'Mở cửa tắm';
     draw();
   };
 }

 const allBlocks=plan.blocks;
 const furnitureViews=porch?[...views.options].filter(o=>!['home','porch','side','back','thatch','inside','top',...(wing||three?['kitchen']:[])].includes(o.value)):[];
 function showFurniture(enabled){
   shell=!enabled;
   if(props){
     if(enabled)house.add(props.scene);
     else house.remove(props.scene);
   }
   plan.blocks=shell?allBlocks.slice(0,plan.structureBlocks):allBlocks;
   for(const o of furnitureViews)o.hidden=o.disabled=shell;
   $('#catalogButtons').hidden=shell;
   stage.dataset.houseMode=shell?'shell':'full';
 }
 // The canal model includes its own water and bank, aligned with the map origin.
 const lift=plan.floorLift||0;
 const stairDrop=x=>1.085*Math.max(0,Math.min(1,(x-3.235)/2.105));
 // Camera heights are measured relative to the main floor.
 function floorOffset(x,y){
   if(timber){
     if(y< -plan.porch)return -.308*Math.min(1,(-plan.porch-y)/1.01);
     return plan.estate.floor.some(([l,r,f,b])=>x>=l&&x<=r&&y>=f&&y<=b)?0:-.213;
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
 const anisotropy=Math.min(porch?8:4,renderer.capabilities.getMaxAnisotropy());
 function prepare(o){
    if(!o.isMesh)return;
    o.castShadow=o.name!=='Mat_kenh';o.receiveShadow=true;
    for(const texture of [o.material.map,o.material.normalMap,o.material.roughnessMap]){
        if(texture)texture.anisotropy=anisotropy;
    }
 }
 // Retain the named nodes for picking and isolated views. Static repeated
 // primitives render in one GPU batch per geometry and material.
 function batchStatic(root){
   if(!three||!T.InstancedMesh)return;
   root.updateMatrixWorld(true);
   const sets=new Map();
   root.traverse(o=>{
     if(!o.isMesh||o.isInstancedMesh)return;
     let node=o;
     while(node.parent&&node.parent!==root&&node.parent.parent!==root)node=node.parent;
     if(node.userData.windowIndex||node.name.startsWith('Chop_')||covers.includes(node))return;
     if(!sets.has(o.geometry))sets.set(o.geometry,[]);
     sets.get(o.geometry).push(o);
   });
   let count=0;
   for(const [geometry,items] of sets){
     if(items.length<3||!items.every(o=>o.material===items[0].material))continue;
     const batch=new T.InstancedMesh(geometry,items[0].material,items.length);
     if(items[0].name.startsWith('Gach_tau_')){
       batch.material=batch.material.clone();
       batch.material.onBeforeCompile=shader=>{
         shader.vertexShader=shader.vertexShader.replace('#include <uv_vertex>',`#include <uv_vertex>
           vec2 shiftUV = fract(instanceMatrix[3].xz * vec2(1.731, 2.039));
           #ifdef USE_MAP
             vMapUv += shiftUV;
           #endif
           #ifdef USE_NORMALMAP
             vNormalMapUv += shiftUV;
           #endif
           #ifdef USE_ROUGHNESSMAP
             vRoughnessMapUv += shiftUV;
           #endif
         `);
       };
     }
     const inv=root.matrixWorld.clone().invert();
     items.forEach((o,i)=>{
       batch.setMatrixAt(i,inv.clone().multiply(o.matrixWorld));
       if(o.name.startsWith('Gach_tau_')){
         const tint=o.material.color.clone().setRGB(1,1,1);
         // Soft wear along the approach, with darker margins by the walls.
         const x=o.matrixWorld.elements[12],z=o.matrixWorld.elements[14];
         const wear=Math.exp(-x*x*.81-z*z*.27);
         const shade=Math.min(1,Math.max(0,Math.abs(x)-3.38,1-Math.abs(z)*1.6,-z-3.85));
         const variation=Math.sin(i*37.612+Math.sin(i*4.731)*31);
         tint.setRGB(.93+.064*variation,.95+.047*variation,.96+.034*variation);
         tint.multiplyScalar(1+.085*wear-.19*shade);
         batch.setColorAt(i,tint);
       }
       o.layers.disable(0);
     });
     batch.instanceMatrix.needsUpdate=true;
     batch.castShadow=batch.receiveShadow=true;
     root.add(batch);
     count+=items.length;
   }
   stage.dataset.batched=String(Number(stage.dataset.batched||0)+count);
 }
 house.traverse(prepare);
 batchStatic(house);
 scene.add(house);
 const orbit=new T.OrbitControls(cam,canvas);
 orbit.maxPolarAngle=Math.PI*.493;orbit.enablePan=false;
 const keys=new Set();
 let closeup=false;
 let walk=false,opened=false,progress=0,travel=0,yaw=0,pitch=0,drag=null;
 let queued=false,prev=0;
 // Keep the house and camera state intact while an object is displayed.
 const picker=$('#picker'), grid=$('#itemGrid'), catalog=plan.catalog||[];
 const sections=['Nội thất','Ngoại thất','Cửa'];
 const rows=Math.ceil(catalog.flat().length/8);
 const sprite='./do-dac-'+id.slice(8)+'.webp?v='+version;
 const bundle=$('#partsZip');
 if(bundle && plan.bundle){
   bundle.href=assetBase.slice(0,assetBase.lastIndexOf('/')+1)+plan.bundle;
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
 // Shutters are stored closed. The leaf carrying the overlap moves first
 // on opening and last on closing, including when reversing mid-swing.
 const windows=porch?Array.from({length:plan.openingRanges.length-1},(_,i)=>({
   t:1,open:true,leaves:['L','R'].map(side=>house.getObjectByName('Chop_'+(i+1)+'_'+side))
 })):[];
 const hookNames=i=>['Moc_'+i+'_L','Moc_'+i+'_R'];
 for(const [i,w] of windows.entries()){
   w.hooks=hookNames(i+1).map(k=>house.getObjectByName(k));
   for(const leaf of w.leaves){
     const eye=house.getObjectByName(leaf.name.replace('Chop_','Khoen_'));
     if(eye)leaf.attach(eye);
   }
 }
 const activeWindow=()=>porch&&['shutterPin','hookDetail'].includes(views.value)?windows[0]:windows[Number(views.value.match(/^win([1-9])$/)?.[1])-1];
 const windowViews=three?[
    ['Hiên trái',[-2.78,1.63,.16],[-2.78,1.63,2.06]],
    ['Hiên phải',[2.78,1.63,.16],[2.78,1.63,2.06]],
    ['Hông trái',[-4.5,1.575,-2.455],[-6.8,1.575,-2.455]],
    ['Hông phải',[4.5,1.655,-2.455],[6.66,1.655,-2.455]],
    ['Mặt trước bếp',[.153,1.66,-7.31],[.153,1.66,-5.59]],
    ['Hông phải bếp',[4.5,1.62,-9.31],[6.79,1.62,-9.31]]
 ]:[
   ['Hiên trái',[-2.0055,1.616,.16],[-2.0055,1.62,1.49]],
   ['Hông trái',[-3.25,1.575,-2.205],[-5.5,1.575,-2.205]]
 ];
 if(wing)windowViews.push(
   ['Trước bếp',[4.31,1.614,.04],[4.31,1.614,1.645]],
   ['Hông bếp',[5.68,1.60,-1.845],[7.38,1.60,-1.845]]
 );
 else if(!three)windowViews.push(['Hông phải',[3.25,1.64,-2.205],[5.52,1.64,-2.205]]);
 const swingSolo=$('#swingSolo');
 const frames=new Map();
 if(porch){
   catalog.push([
     ['Cửa chính',['Cua_trai','Cua_phai','Then_truot'],9],
     ...windowViews.map(([name],i)=>['Cửa sổ · '+name,['Chop_'+(i+1)+'_L','Chop_'+(i+1)+'_R'],9])
   ]);
   tabs.push($('#doorTab'));
   $('#doorTab').hidden=$('#openings').hidden=false;
   $('#openings').onclick=()=>showGrid(2);
   swingSolo.onclick=()=>{
     current.open=!current.open;
     swingSolo.textContent=current.open?'Đóng cửa':'Mở cửa';
     if(current.magnified)fitItem();
     draw();
   };
 }
 // Index spans in the existing wall primitives cover jambs, bars and hardware.
 // Keep the buffers shared and cache only a small selection of triangle indices.
 function fixedFrame(idx){
   if(!frames.has(idx)){
     const frame=house.clone(false);
     frame.visible=true;
     for(const [key,i,start,end] of plan.openingRanges[idx]){
       const part=house.getObjectByName(key);
       if(i===-1){
         const fixed=part.clone();
         fixed.traverse(o=>o.layers.enable(0));
         frame.add(fixed);
         continue;
       }
       const mesh=(part.isMesh?part:part.children[i]).clone(false);
       const src=mesh.geometry,g=new src.constructor();
       for(const [attr,values] of Object.entries(src.attributes))g.setAttribute(attr,values);
       g.setIndex(new src.index.constructor(src.index.array.slice(start,end),1));
       mesh.geometry=g;
       frame.add(mesh);
     }
     frames.set(idx,frame);
   }
   return frames.get(idx).clone();
 }
 function poseSolo(){
   const {idx,t,leaves}=current;
   if(idx)poseWindow(current);
   else pose(t,leaves,model.getObjectByName('Then_truot'));
   stage.dataset.solo=t===0?'closed':t===1?'open':'moving';
 }
 function poseWindow(w){
   // Release both hooks before moving the overlap. Reversal retraces the same arc.
   const release=w.hooks?.every(Boolean) ? .39 : 0;
   const swing=Math.max(0,(w.t-release)/(1-release));
   if(release){
     const u=Math.min(1,w.t/release);
     for(const hook of w.hooks)hook.rotation.set(-3.65*u*u*(3-2*u),hook.userData.yaw,0,'YXZ');
   }
   for(const o of w.leaves){
     const t=Math.min(1,Math.max(0,(swing-(o.userData.lap?0:.22))/.78));
     o.rotation.y=o.userData.angle*t*t*(3-2*t);
   }
   renderer.shadowMap.needsUpdate=true;
 }
 function labelWindows(){
   const w=activeWindow(),any=windows.some(v=>v.open);
   $('#shutters').textContent=(any?'Đóng':'Mở')+' '+windows.length+' cửa sổ';
   $('#oneWindow').hidden=!w;
   if(w)$('#oneWindow').textContent=(w.open?'Đóng':'Mở')+' ô này';
 }
 function toggleWindows(w){
   const open=w?!w.open:!windows.some(v=>v.open);
   for(const target of w?[w]:windows)target.open=open;
   labelWindows();draw();
 }
 if(porch){
   $('#joinery').hidden=false;
   $('#bathDoors').hidden=true;
   $('#shutters').onclick=()=>toggleWindows();
   $('#oneWindow').onclick=()=>toggleWindows(activeWindow());
   windows.forEach(poseWindow);
 }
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

 function pose(t,pair=leaves,bolt=latch){
    const swing=bolt?Math.max(0,(t-.245)/.755):t;
    if(bolt){const phase=Math.min(1,t/.245);bolt.position.x=startX-.265*phase*phase*(3-2*phase)}
    if(courtyardHouse)articulate('main',swing);
    else if(porch){
      // Withdraw the bolt, then clear the rebate before the second leaf moves.
      for(const o of pair){
        const {hinge,travel}=o.userData;
        const u=Math.min(1,Math.max(0,(swing-(hinge>0 ? .12:0))/.88));
        o.rotation.y=hinge*travel*u*u*(3-2*u);
      }
      if(pair===leaves)stage.dataset.entry=t===1?'open':t===0?'closed':'moving';
    }else for(const o of pair)o.rotation.y=o.userData.hinge*1.56*swing*swing*(3-2*swing);
    renderer.shadowMap.needsUpdate=true;
 }
 function showGrid(category){
    keys.clear();drag=null;
    selectedCategory=category;
    $('#pickerTitle').textContent=category===2?'Xem riêng từng cửa':'Xem riêng từng món';
    grid.classList.toggle('openings',category===2);
    bundle.hidden=category===2;
    picker.querySelector('nav').hidden=shell;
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
       if(category===2)button.append(caption);else button.append(image,caption);button.dataset.index=idx;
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
    soloResolution(w,h);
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
    d=Math.max(d,2.52)*(current.spread||1);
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
 // Reuse a fine repeat of each material's own relief in close-ups. No extra
 // image requests. The mip chain suppresses this layer when it is subpixel.
 const closeMaterials=new WeakMap();
 function detailMaterial(o){
    if(!o.isMesh||!o.material.normalMap)return;
    const m=o.material;
    if(!closeMaterials.has(m)){
       const copy=m.clone();
       const fine={
         steel:[2,4,.52],iron:[3,3,.42],metal:[4,4,.42],wood:[4,3,.46],
         khan:[2,2,.19],cloth:[2,2,.18],glaze:[4,4,.53],clay:[3,3,.41],
         celadon:[2,2,.26],su:[2,2,.27],cut:[3,3,.41],coir:[3,3,.48]
       }[m.name]||[3,3,.31];
       copy.customProgramCacheKey=()=> 'porch-relief-1';
       copy.onBeforeCompile=shader=>{
          shader.uniforms.fineRelief={value:vec(...fine)};
          shader.fragmentShader='uniform vec3 fineRelief;\n'+shader.fragmentShader.replace(
            '#include <normal_fragment_maps>',`#include <normal_fragment_maps>
            #ifdef USE_NORMALMAP_TANGENTSPACE
              vec2 microSlope = texture2D(normalMap, vNormalMapUv * fineRelief.xy + vec2(.213,.491)).rg * 2.0 - 1.0;
              normal = normalize(normal + tbn * vec3(microSlope * fineRelief.z, 0.0));
            #endif`);
       };
       closeMaterials.set(m,copy);
    }
    o.material=closeMaterials.get(m);
 }
 function isolate(category,idx,variant){
    if(porch&&category===1&&catalog[category][idx][1].includes('Cua_trai')){category=2;idx=0}
    swingSolo.hidden=category!==2;
    delete stage.dataset.solo;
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
    const parts=variant?[variant,...(plan.related?.[variant]||[])]:defaultParts;
    if(porch&&category===1)for(const key of parts.filter(k=>k.startsWith("Chop_"))){
       const end=key.slice(4);
       for(const name of ["Moc"+end,"DeMoc"+end]){
          const obj=house.getObjectByName(name)?.clone();
          if(!obj)continue;
          obj.rotation.set(0,obj.userData.yaw,0);model.add(obj);
       }
    }
    if(category===2){
       const frame=fixedFrame(idx);
       model.add(frame);
       if(idx)for(const key of hookNames(idx)){
          for(const name of [key,'De'+key]){
             const obj=house.getObjectByName(name)?.clone();
             if(!obj)continue;
             obj.rotation.set(0,obj.userData.yaw,0);
             model.add(obj);
          }
       }
       const left=house.getObjectByName(parts[0]),right=house.getObjectByName(parts[1]);
       model.rotation.y=Math.atan2(right.position.z-left.position.z,right.position.x-left.position.x);
    }
    for(const name of parts){
       if(name==='Then_truot')continue; // already parented to Cua_trai
       const obj=house.getObjectByName(name).clone();
       if(three)obj.traverse(o=>o.layers.enable(0));
       if(name==='Canh_tam')obj.position.x=0;
       if(parts.length===1 || (timber&&['Nen_dap','Vach_dat_va_khung'].includes(parts[0])))obj.traverse(useSoloLighting);
       obj.visible=true;
       if(category===2||name.startsWith('Chop_')||name.startsWith('Cua_'))obj.rotation.set(0,0,0);
       if(hinges.has(name))obj.position.copy(hinges.get(name).rest);
       const bar=obj.getObjectByName('Then_truot');
       if(bar)bar.position.x=startX;
       model.add(obj);
    }
    if(porch&&category===0)model.traverse(detailMaterial);
    model.visible=true;model.updateMatrixWorld(true);
    const lo=vec(Infinity,Infinity,Infinity),hi=lo.clone().negate(),vertex=vec();
    model.traverse(o=>{
       if(!o.isMesh)return;
       const a=o.geometry.attributes.position;
       const indices=o.geometry.index;
       for(let j=0;j<(indices?indices.count:a.count);j++){
          vertex.fromBufferAttribute(a,indices?indices.getX(j):j).applyMatrix4(o.matrixWorld);
          lo.min(vertex);hi.max(vertex);
       }
    });
    const size=hi.clone().sub(lo),scale=2.1/Math.max(size.x,size.y,size.z);
    const cm=n=>Math.max(1,Math.round(n*100));
    $('#dimensions').textContent=(category===2?'Cả khung khi đóng · ':'')+[size.x,size.z,size.y].map(cm).join(' × ')+' cm';
    $('#dimensions').title='Ngang × sâu × cao';
    $('#objectName').textContent=label;
    setItemUrl(label);
    $('#section').textContent=sections[category]+' · '+(idx+1)+' / '+catalog[category].length;
    model.position.set(-(lo.x+hi.x)/2,-lo.y,-(lo.z+hi.z)/2).multiplyScalar(scale);
    model.scale.setScalar(scale);
    scene.add(model);
    const pale=parts.some(name=>/^(Am_tra|Chau_|Chen_|Bat_|Khay_dong|Non_la|Man_tuyn|Goi_)/.test(name));
    scene.environmentIntensity=pale ? .63:.81;
    const fired=porch&&parts.some(name=>/^(Noi_dat|Lo_|Chao|Bep_cui)/.test(name));
    renderer.toneMappingExposure=pale ? .91 : fired ? 1.04 : 1.25;
    current={category,idx,size:size.multiplyScalar(scale),angle:deg*Math.PI/180,
             elevation:parts.includes('Mai_thao_roi')? .34:(size.y<.53? .78:.432)};
    if(category===2){
       if(idx)current.hooks=hookNames(idx).map(k=>model.getObjectByName(k));
       current.leaves=parts.slice(0,2).map(k=>model.getObjectByName(k));
       current.t=0;current.open=false;current.elevation=.13;
       swingSolo.textContent='Mở cửa';
       poseSolo();
    }
    ground.position.y=-.002;
    renderer.shadowMap.needsUpdate=true;
    fitItem();
 }
 function restore(){
    if(!current)return;
    swingSolo.hidden=true;delete stage.dataset.solo;
    if(renderer.getPixelRatio()!==homeRatio)renderer.setPixelRatio(homeRatio);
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
 if(catalog.length||porch){
   const itemByName=new Map();
   catalog.forEach((cat,c)=>cat.forEach(([,parts],i)=>parts.forEach(key=>{
     if(!itemByName.has(key)||parts.length===1)itemByName.set(key,[c,i]);
   })));
   // Show the exact mesh tapped, even when the catalog groups variations together.
   const variants={
     ...plan.estate?.copies,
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
   if(porch){
     if(three&&itemByName.has('Chan_cot_01'))for(let n=2;n<=8;n++)itemByName.set('Chan_cot_0'+n,itemByName.get('Chan_cot_01'));
     for(const [base,keys] of Object.entries(plan.related||{})){
       if(itemByName.has(base))for(const key of keys)itemByName.set(key,itemByName.get(base));
     }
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
       if(three&&/^Khung_so_[1-9]$/.test(o.name)){isolate(2,Number(o.name.slice(9)));break}
       if(three&&o.userData.batch&&!o.userData.batch.startsWith('Song_hien'))break;
       if(o===slider){$('#bathSlide').click();break}
       if(porch&&o.userData.windowIndex){isolate(2,o.userData.windowIndex);break}
       if(porch&&['Cua_trai','Cua_phai','Then_truot'].includes(o.name)){isolate(2,0);break}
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
     // Distributed ornaments span the full facade. Focus on the nearest complete motif.
     if(courtyardHouse){
       // These details sit off centre. Follow the vase, valance or painted body.
       const feature={
         Do_tho:[.265,.862,-.34,.68],
         Man_tuyn:[.208,.87,.469,.78],
         Giuong_chieu:parts.includes('Man_tuyn')?[.14,.29,.108,1.06]:null,
         Am_tra:[0,.36,.40,1.26],
         Tra_cu:[0,.44,-.29,1.13]
       }[parts[0]];
       if(feature){
          const [x,y,z,d]=feature;
          focusPoint(vec(x,y,z).multiply(current.size),d);
          return;
       }
     }
     if(parts.length===1&&parts[0]==='Mang_xoi'){
       focusPoint(vec(.555,.031,hue ? .407:.43),.46);
       return;
     }
     if(parts.length===1&&parts[0]==='Dau_du'){
       focusPoint(vec(.217,.265,.006),.31);
       return;
     }
     if(parts.length===1&&parts[0]==='Bo_hoi'){
       focusPoint(vec(1.047,.165,0),.32);
       return;
     }
     const detail=timber&&({
       An_thu_phong:[.215,.69,.103,.76],Van_phong:[.424,.29,-.275,.524],Gach_bat:[.035,1,.231,.21],An_thu:[-.301,.448,.21,.49],Bo_noc:[0,.61,0,.351],
       Dieu_khac:[-.16,.54,.25,.24],Be_can:[.211,.46,0,.58],Vi_keo:[-.164,.727,0,.84],
       Nen_dap:[.04,1,.38,.355],Cua_bien_0_trai:[-.038,.22,.33,.41],Bep_cui:[.13,.33,0,.93],
       Cot_hien:[0,.061,0],Tu_quy:[-.116,.763,0],Gach_bong:[.035,1,.229,.161],
       Ghe_trong:hue?[-.38,.63,0,.66]:[0,.736,-.38,.71],Tra_cu:[0,.4,-.26,.82],Tu_tho:[0,.491,.41],Vach_go:[0,.53,-.143]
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
       if(!mesh.isMesh||mesh.isInstancedMesh)return;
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
       if(!mesh.isMesh||mesh.isInstancedMesh)return;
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
   if(current?.category===2){
     const delta=Number(current.open)-current.t;
     if(delta){
       current.t+=Math.sign(delta)*Math.min(Math.abs(delta),elapsed*.78);
       poseSolo();
       // Widen the view as the two leaves unfold. Keep the user's orbit.
       const k=1+.78*Math.max(0,(current.t-.5)*2);
       const last=current.spread||1;
       cam.position.sub(orbit.target).multiplyScalar(k/last).add(orbit.target);
       current.spread=k;
       orbit.update();draw();
     }
   }
   if(current){ground.visible=cam.position.y>=0;renderer.render(scene,cam);return}
   if(slider&&slide!==Number(bathOpen)){
     const delta=Number(bathOpen)-slide;
     slide+=Math.sign(delta)*Math.min(Math.abs(delta),elapsed*1.4);
     slider.position.x=.965*slide*slide*(3-2*slide);
     stage.dataset.bath=slide===0?'closed':slide===1?'open':'moving';
     renderer.shadowMap.needsUpdate=true;
     draw();
   }
   if(porch){
     for(const w of windows){
       const delta=Number(w.open)-w.t;
       if(!delta)continue;
       w.t+=Math.sign(delta)*Math.min(Math.abs(delta),elapsed*.78);
       poseWindow(w);draw();
     }
     stage.dataset.shutters=windows.map(w=>w.t===0?'0':w.t===1?'1':'-').join('');
   }
   if(courtyardHouse)for(const [kind,state] of Object.entries(auxiliary)){
     const delta=Number(state.open)-state.t;
     if(!delta)continue;
     state.t+=Math.sign(delta)*Math.min(Math.abs(delta),elapsed*1.48);
     articulate(kind,state.t);
     draw();
   }
   if(progress!==target){
     progress+=Math.sign(target-progress)*Math.min(Math.abs(target-progress),elapsed*(porch ? .78 : latch?1.08:1.48));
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
     const e=plan.estate;
     if(Math.abs(x)>plan.w-.15||y< -plan.porch-e.fore+.16||y>e.end-.14)return false;
     if(y< -plan.porch-.01&&y> -plan.porch-1.06&&Math.abs(x)>2.6)return false;
     for(const cx of [-e.pitch,0,e.pitch]){
       if(progress<.93&&Math.abs(y+.2)<.29&&Math.abs(x-cx)<1.62)return false;
       if(y> -1.17&&y<.1&&Math.abs(Math.abs(x-cx)-1.44)<.31)return false;
     }
     for(const [name,ox,oy,ax,ay,len] of e.leaves){
       const h=hinges.get(name),t=auxiliary[h.kind].t,a=h.angle*t*t*(3-2*t);
       const u=(ax*Math.cos(a)-ay*Math.sin(a))*len,v=(ax*Math.sin(a)+ay*Math.cos(a))*len;
       const s=Math.max(0,Math.min(1,((x-ox)*u+(y-oy)*v)/(u*u+v*v)));
       if((x-ox-s*u)**2+(y-oy-s*v)**2<.242**2)return false;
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
     const {yard:[l,,r,b],bath:[,,,end]}=plan.connection;
     if(x<l+.14||x>r-.14||y>end-.14)return false;
     if(y>b-.50&&y<b+.16&&Math.abs(x+3.535-slider.position.x)<.70)return false;
   }else{
     if(y< -plan.porch-.24||y>plan.d-.13||x< -plan.w+.11)return false;
     const annex=id==='nha-dat-chai-bep'&&y>.12&&y<3.57;
     if(x>plan.w+(annex?2.32:0))return false;
     if(porch&&!annex&&x>plan.w-.13)return false;
   }
   if(porch){
     for(const w of windows){
       const span=w.leaves[1].position.clone().sub(w.leaves[0].position);
       const length=span.length()*.5;
       const axis=Math.atan2(-span.z,span.x);
       for(const o of w.leaves){
         const d=o.userData.lap?-1:1;
         const dx=d*Math.cos(axis+o.rotation.y),dy=d*Math.sin(axis+o.rotation.y);
         const px=x-o.position.x,py=y+o.position.z;
         const along=Math.max(0,Math.min(length,px*dx+py*dy));
         if(Math.hypot(px-dx*along,py-dy*along)<.19)return false;
       }
     }
   }
   if(porch){
     for(const o of leaves){
       const d=-o.userData.hinge;
       const dx=d*Math.cos(o.rotation.y),dy=d*Math.sin(o.rotation.y);
       const px=x-o.position.x,py=y+o.position.z;
       const along=Math.max(0,Math.min(plan.half,px*dx+py*dy));
       if(Math.hypot(px-dx*along,py-dy*along)<.265)return false;
     }
   }else if(!courtyardHouse&&y<.02&&y>-.18-plan.half&&Math.abs(Math.abs(x-plan.door)-plan.half)<.205)return false;
   return !plan.blocks.some(([a,b,c,d,r])=>{
     const u=Math.max(0,Math.min(a,c)-x,x-Math.max(a,c));
     const v=Math.max(0,Math.min(b,d)-y,y-Math.max(b,d));
     return u*u+v*v<(.212+r)**2;
   });
 }
 function setCloseupLens(v){
   const inset=timber&&({aerial:.238,door:hue ? .344 : 0,screen:.37,basin:.557,ridge:.477,silk:.254,carving:.278,seasons:.398,inlay:.396,bench:.43,stone:.286,tile:.326,panels:.471})[v];
   cam.fov=timber&&!inset&&!['side','back'].includes(v)?Math.max(35,2*Math.atan(.4/cam.aspect)*180/Math.PI):inset?Math.max(35,2*Math.atan(inset/cam.aspect)*180/Math.PI):v==='inscription'?Math.max(35,2*Math.atan(.325/cam.aspect)*180/Math.PI):35;
   if(v==='aerial')cam.fov=Math.max(39,cam.fov);
 }
 function windowFov(){
   if(porch&&views.value==='hookDetail')return 2*Math.atan(.43/Math.min(1,cam.aspect))*180/Math.PI;
   if(porch&&views.value==='shutterPin')return 2*Math.atan(.276/Math.min(1,cam.aspect))*180/Math.PI;
   return 2*Math.atan(Math.max(.58,(Number(views.value.slice(3))===1 ? .68 : .72)/cam.aspect))*180/Math.PI;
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
   cam.aspect=w/h;
   if(porch)cam.near=closeup ? .019 : .035;
   if(closeup && courtyardHouse)setCloseupLens(views.value);
   else if(porch&&closeup&&activeWindow())cam.fov=windowFov();
   else if(porch&&closeup&&surfaces[views.value])cam.fov=2*Math.atan(Math.tan(Math.PI/10)/Math.max(.68,Math.min(1,cam.aspect)))*180/Math.PI;
   else cam.fov=walk?(w<h?78:64):35;
   cam.updateProjectionMatrix();
   if(closeup){draw();return}
   if(!walk){
     const [x,y,z]=canal&&!cover.visible?[0,1.28,1.91]:plan.center;
     const size=timber?(cover.visible?(hue?39:34):(hue?30.6:27.6)):courtyardHouse?(cover.visible?25.94:19.68):canal&&!cover.visible?10.28:three&&!cover.visible?13.1:plan.span||10.45;
     const dist=Math.max(size/cam.aspect,timber?(cover.visible?(hue?28:24):(hue?45.6:41.8)):courtyardHouse?(cover.visible?17.58:23.14):canal?(cover.visible?12.72:10.76):three?(cover.visible?13.84:16.42):cover.visible?(wing?10.6:porch?7.89:9.51):size*.826)/(2*Math.tan(35*Math.PI/360));
     orbit.target.set(timber&&cover.visible?x-1.06:courtyardHouse&&cover.visible?x+.37:x,cover.visible?z:canal?1.91:1.1,-y-(timber&&!cover.visible?(hue ? 1.21:1.28):0));
     cam.position.copy(new T.Vector3(...(timber?(cover.visible?[.339,.531,1]:[.001,1,.026]):courtyardHouse?(cover.visible?[.385,.456,1]:[.001,1,.039]):canal?(cover.visible?[.466,.478,1]:[.001,1,.098]):three?(cover.visible?[1.08,.826,1]:[.001,1,.082]):cover.visible?[.49,porch ? .299:.348,1]:[.04,1,.28])).normalize().multiplyScalar(dist)).add(orbit.target);
     orbit.maxPolarAngle=Math.PI*.493;orbit.minDistance=2.65;orbit.maxDistance=dist*2.65;orbit.update();
   }
   draw();
 }
 function labels(){
   if(porch)labelWindows();
   if(courtyardHouse){
     for(const [button,kind,title] of [['shutters','window','cửa sổ'],['bathDoors','private','cửa phụ']]){
       const open=auxiliary[kind].open;
       $('#'+button).textContent=(open?'Đóng ':'Mở ')+title;
       $('#'+button).setAttribute('aria-pressed',String(open));
     }
     $('#bathDoors').title=timber?'Cửa hậu, buồng ngủ, kho và khu tắm':'Hai cửa phòng tắm và vệ sinh';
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
   if(shell)hint.textContent=walk?'Kéo để nhìn · Giữ mũi tên để đi':'Chỉ nhà · Kéo để xoay · Chụm để thu phóng';
   else hint.textContent=walk?'Kéo để nhìn · Giữ mũi tên để đi · Chạm đồ để xem':'Kéo để xoay · Chụm để thu phóng · Chạm đồ để xem';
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
 // Positions in glTF metres. Keep near views clear of the porch posts.
 const surfaces={
    floor:['Nền đất đầm',[.24,.201,1.52],[.66,1.04,2.47]],
    wall:['Vách đất',[3.21,1.22,-.335],[4.45,1.4,-.08]],
    bamboo:['Song tre',[-2.0055,1.57,.028],[-2.0055,1.58,.91]],
    entrance:['Cửa chính',[.32,1.31,.18],[.32,1.38,6.3]],
    leftGable:['Đầu hồi trái',[-3.16,3.49,-2.2],[-12.65,3.28,-2.2]],
    rightGable:['Đầu hồi phải',[3.16,3.49,-2.2],[12.65,3.28,-2.2]],
    boards:['Vân gỗ cửa',[.686,1.355,.158],[.96,1.495,1.34]],
    sill:['Bậc hiên',[.364,.14,2.04],[1.15,.664,3.317]],
    column:['Chân cột',[-.916,.499,1.612],[-.38,.811,2.781]],
    joint:['Mộng và dây buộc',[1.57,2.226,1.61],[.76,1.56,1.93]],
    panel:['Vách sau',[0,1.62,-4.5],[0,2.1,-10.8]]
 };
 if(porch&&windows[0].hooks[0]){
    const {x,y,z}=windows[0].hooks[0].position;
    surfaces.hookDetail=['Móc cài cửa sổ',[x,y-.010,z+.006],[x+.029,y+.252,z-.207]];
 }
 if(porch)surfaces.latchDetail=['Then cài mặt trong',[plan.door-.22,1.4,.066],[plan.door-.32,1.52,-1.59]];
 if(porch&&!three)Object.assign(surfaces,{
    pullDetail:['Tay nắm cửa',[.445,1.117,.22],[.548,1.158,.542]],
    shutterPin:['Bản lề cửa sổ',[-2.3305,1.328,.192],[-2.4,1.388,.924]],
    hingeDetail:['Bản lề cửa chính',[1.118,1.258,.222],[.927,1.307,.549]]
 });
 if(three)Object.assign(surfaces,{
    sill:['Bậc hiên',[.69,.085,2.44],[1.13,.41,3.18]],
    pullDetail:['Tay nắm cửa',[.126,1.117,.22],[.229,1.158,.542]],
    shutterPin:['Bản lề cửa sổ',[-3.20,1.283,.192],[-3.27,1.343,.924]],
    hingeDetail:['Bản lề cửa chính',[.908,1.258,.222],[.717,1.307,.549]],
    footFL:['Chân cột góc trước trái',[-4.37,.407,0],[-4.99,.687,.62]],
    footFR:['Chân cột góc trước phải',[4.37,.407,0],[4.99,.687,.62]],
    footBL:['Chân cột góc sau trái',[-4.37,.407,-4.91],[-4.99,.687,-5.53]],
    footBR:['Chân cột góc sau phải',[4.37,.407,-4.91],[4.99,.687,-5.53]],
    cornerFL:['Cột góc trước trái',[-4.37,1.45,0],[-7.75,1.68,1.27]],
    cornerFR:['Cột góc trước phải',[4.37,1.45,0],[7.75,1.68,1.27]],
    cornerBL:['Cột góc sau trái',[-4.37,1.45,-4.91],[-7.55,1.68,-6.94]],
    cornerBR:['Cột góc sau phải',[4.37,1.45,-4.91],[7.55,1.68,-6.94]],
    rearStud:['Chân cột vách sau',[-1.19,.94,-5.014],[-1.19,1.12,-7.11]],
    wallPlate:['Kèo và vách hông',[4.47,2.52,-3.02],[6.94,2.13,-3.02]],
    yardFloor:['Nền đất sân sau',[-.37,.205,-6.2],[.29,1.57,-5.39]],
    bathRoof:['Mái tranh nhà tắm',[-3.26,2.93,-9.31],[-9.88,7.54,-7.95]],
    passageRoof:['Mái nối ra bếp',[2.1,2.63,-6.19],[5.96,5.39,-6.23]],
    passageFoot:['Bệ cột lối đi',[1.32,.38,-5.30],[2.02,.78,-5.91]],
    eastSocket:['Chân phên tre',[2.78,.39,-2.28],[2.16,.87,-1.63]],
    rainChannel:['Rãnh thoát nước',[-1.605,.17,-8.37],[-1.605,1.43,-7.13]],
    centralTie:['Nút buộc vì giữa',[1.19,3.55,-2.455],[.14,2.25,-1.94]],
    floor:['Gạch tàu nhà chính',[.4,.205,-.84],[1.01,1.2,-.17]],
    wall:['Vách đất',[-4.49,1.23,-.55],[-5.84,1.42,-.47]],
    bamboo:['Song tre',[-2.78,1.64,0],[-2.78,1.64,1.05]],
    entrance:['Cửa chính',[0,1.31,.18],[0,1.38,6.5]],
    leftGable:['Mái hông trái',[-4,3.1,-2.45],[-12.65,4.5,-2.45]],
    rightGable:['Mái hông phải',[4,3.1,-2.45],[12.65,4.5,-2.45]],
    boards:['Vân gỗ cửa',[.43,1.355,.158],[.69,1.49,1.34]],
    column:['Chân cột hiên',[-1.19,.407,1.63],[-1.81,.687,2.25]],
    joint:['Mộng và dây buộc',[1.19,2.23,1.63],[.39,1.56,1.95]],
    panel:['Vách sau',[-1.19,1.91,-5.02],[-1.19,1.45,-7.14]]
 });
 if(wing)Object.assign(surfaces,{
    wall:['Vách đất',[-3.21,1.23,-.57],[-4.62,1.42,-.47]],
    valley:['Mái chái bếp',[3.66,2.83,-1.7],[6.98,5.83,.88]]
 });
 if(views && (catalog.length||shell)){
   if(porch){
     const pairs=document.createElement('optgroup');
     pairs.label=three?'Sáu cửa sổ':wing?'Bốn cửa sổ':'Ba cửa sổ';
     windowViews.forEach(([name],i)=>pairs.append(new Option('Cửa sổ · '+name,'win'+(i+1))));
     views.insertBefore(pairs,views.options[1]);
     const group=document.createElement('optgroup');
     group.label='Soi vật liệu và kết cấu';
     for(const [key,[name]] of Object.entries(surfaces))group.append(new Option(name,key));
     views.insertBefore(group,pairs.nextSibling);
   }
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
     if(timber){
       // Keep roof inspection next to the floor plan on narrow screens.
       const planOption=views.querySelector('[value=top]');
       for(const [key,title] of [['aerial','Nhìn toàn bộ mái'],['seams','Mối nối mái trước'],['eaves','Mối nối mái sau']]){
         views.add(new Option(title,key),planOption);
       }
       const names=hue?{bed:'Buồng trái trước',second:'Buồng trái sau',third:'Buồng phải trước',fourth:'Buồng phải sau',salon:'Trà thất',study:'Thư phòng',bath2:'Nhà tắm phải',wc2:'Vệ sinh phải',bath:'Nhà tắm trái',wc:'Vệ sinh trái',courtyard:'Sân trong',granary:'Nhà ngang · Gian ăn'}:
         {courtyard:'Sân sau',west:'Dãy tắm bên trái',gallery:'Hành lang tắm giặt',leftroof:'Mái dãy tắm',bed:'Buồng chính',second:'Buồng dọc thứ nhất',third:'Buồng dọc thứ hai',study:'Phòng sổ sách',beam:'Bộ vì kèo'};
       for(const [key,title] of Object.entries({...names,store:'Kho lúa',wash:'Sàn rửa',jar:'Đôi lu nước'})){
         const option=views.querySelector('[value='+key+']');
         if(option)option.textContent=title;
         else views.add(new Option(title,key));
       }
     }
     const q=$('#goKitchen');q.hidden=false;
     q.onclick=()=>{views.value=views.value==='kitchen'?'front':'kitchen';views.onchange()};
   }
   if(three){
     for(const [key,title] of Object.entries({yard:'Sân sau',bath:'Phòng tắm và vệ sinh',wc:'Cầu tiêu sàn gỗ',wash:'Lu sành và gáo dừa',linkRoof:'Mái nối bếp'})){
       views.add(new Option(title,key));
     }
     const kitchen=views.querySelector('[value=kitchen]');
     kitchen.textContent='Nhà bếp phụ';
     views.add(new Option('Gian thờ','altar'));
     views.add(new Option('Lối đi ra bếp · 1,2 m','passage'));
     views.add(new Option('Ngoài bếp','outside'));
     views.add(new Option('Chỗ rửa','sink'));
     const shortcut=$('#goKitchen');
     shortcut.hidden=false;
     shortcut.onclick=()=>{
       views.value=views.value==='kitchen'?'passage':'kitchen';
       views.onchange();
     };
     views.add(new Option('Buồng đông','east'));
     furnitureViews.push(...[...views.options].filter(o=>['east','altar','sink'].includes(o.value)));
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
   if(wing)views.add(new Option('Cửa thông sang bếp','passage'));
   const rooms=timber?plan.estate.rooms:courtyardHouse?{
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
     east:[3.03,1.28,1.54,.298,-.24],
     yard:[-.7,5.41,1.69,-.78,-.13],
     bath:[-3.58,7.84,1.62,.31,-.41],
     wc:[-3.65,9.13,1.54,.28,-.68],
     wash:[-3.55,8.95,1.52,2.10,-.61],
     kitchen:[1.92,7.92,1.642,.2,-.247],
     passage:[2.10,1.31,1.618,0,-.218],
     sink:[.83,8.416,1.538,-1.00,-.304],
     tea:[1.04,1.236,1.521,-.819,-.432],
     shelf:[.031,9.024,1.504,0,-.135]
   }:wing?{
     kitchen:[3.61,.791,1.576,.36,-.397],
     bed:[-.89,1.331,1.541,-.753,-.232],
     tea:[1.458,1.496,1.518,-.947,-.383],
     shelf:[2.11,1.991,1.46,0,-.153],
     passage:[1.839,1.185,1.545,1.393,-.202]
   }:{
     kitchen:[1.081,2.211,1.532,.572,-.386],
     bed:[-.341,1.126,1.496,-.775,-.184],
     tea:[.478,2.122,1.554,2.166,-.421],
     shelf:[.044,2.09,1.46,-.002,-.164]
   };
   
   views.onchange=()=>{
     const v=views.value;
     if(v==='home'||v==='inside'){mode(v==='inside');return}
     if(v==='top'){mode(false);roof.click();return}
     if(porch&&activeWindow()){
       if(v==='hookDetail'){
         const w=activeWindow();w.t=0;w.open=false;poseWindow(w);
       }
       const [,target,eye]=surfaces[v]||windowViews[windows.indexOf(activeWindow())];
       mode(false);views.value=v;closeup=true;labelWindows();
       cam.near=.019;cam.fov=windowFov();cam.updateProjectionMatrix();
       orbit.target.set(...target);cam.position.set(...eye);
       orbit.minDistance=v==='shutterPin' ? .61 : .13;orbit.maxPolarAngle=Math.PI*.73;
       orbit.update();draw();return;
     }
     if(porch&&surfaces[v]){
       if(v==='bamboo'){
         const w=windows[0];w.open=true;w.t=1;poseWindow(w);
       }
       if(['boards','pullDetail','hingeDetail','latchDetail'].includes(v)){opened=false;progress=0;pose(0)}
       mode(false);views.value=v;closeup=true;labelWindows();
       const [,target,eye]=surfaces[v];
       cam.near=.019;
       cam.fov=2*Math.atan(Math.tan(Math.PI/10)/Math.max(.68,Math.min(1,cam.aspect)))*180/Math.PI;
       cam.updateProjectionMatrix();
       orbit.target.set(...target);
       cam.position.set(...eye);
       orbit.minDistance=.103;orbit.maxPolarAngle=Math.PI*.77;
       orbit.update();draw();return;
     }
     const room=rooms[v];mode(!!room);views.value=v;labels();
     if(room){
       const [x,y,z,a,b]=room;
       yaw=a;pitch=b;travel=1;progress=1;
       pose(1);
       eyeHeight=z;cam.position.set(x,z+lift+(courtyardHouse?floorOffset(x,y):0)-(canal?stairDrop(x):0),-y);
     }else{
       closeup=true;
       const angles=timber?plan.estate.angles:courtyardHouse?{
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
         linkRoof:[[2.10,2.56,-6.18],[6.27,5.63,-6.19]],
         outside:[[1.62,1.7,-8.44],[10.55,5.83,-3.65]]
       }:wing?{
         thatch:[[1.12,3.512,-.482],[3.059,5.23,4.88]],
         porch:[[-1.865,1.262,.882],[-2.232,1.64,4.862]],
         pot:[[.123,.914,-2.42],[-.118,1.118,-1.929]],
         flowers:[[2.302,.578,1.677],[2.62,1.135,3.24]],
         light:[[2.192,1.916,1.604],[1.98,1.975,3.14]],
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
       
       const [target,eye]=angles[v];
       if(courtyardHouse){
          cam.near=.035;
          // Widen the lens in portrait mode instead of moving the eye through a door.
          setCloseupLens(v);
          cam.updateProjectionMatrix();
       }
       orbit.target.set(...target);
       cam.position.set(...eye);
       const zoom={screen:0,basin:0,ridge:0,silk:0,carving:0,inlay:0,seasons:0,bench:0,panels:0,stone:0,tile:0,door:.91,window:.912,lily:.73,lo:.84,wash:.8,jar:.48,prep:.57,stove:.56,seat:.75,boat:1.156,pot:.79,flowers:.69,light:.55,side:1.12,back:1.17}[v]??.97;
       if(!timber||['side','back'].includes(v))cam.position.sub(orbit.target).multiplyScalar(canal&&v==='jar'?1.28:courtyardHouse&&['thatch','inscription'].includes(v)?1:courtyardHouse&&['pot','light','jar'].includes(v)?(cam.aspect<.75?1.28:1):Math.max(1,(hue&&v==='door'?0:zoom)/cam.aspect)).add(orbit.target);
       orbit.maxPolarAngle=Math.PI*(hue&&v==='carving' ? .81 : .493);
       orbit.minDistance=v==='pot' ? .17 : .45;orbit.update();
     }
     draw();
   };
 }
 $('#reset').onclick=()=>{
    for(const w of windows)w.open=true;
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
 let requested=new URLSearchParams(location.search).get('vat');
 if(timber && requested){
   const legacy={'ghe-truong-ky':hue?'truong-ky-cham-sen':'truong-ky-dan-may',
     'chan-ke':hue?'chan-gam':'chan-ca-ro','man-tuyn':hue?'man-va-diem-gam':'man-va-diem-ca-ro'};
   requested=legacy[requested]||requested;
 }
 if(porch){
   if(props){props.scene.traverse(prepare);batchStatic(props.scene)}
   showFurniture(!shell);
   let pending;
   window.setPorchMode=async empty=>{
     if(!empty&&!props){
       hint.textContent='Đang tải nội ngoại thất…';
       try{
         pending??=furniture();
         props=await pending;
         props.scene.traverse(prepare);batchStatic(props.scene);
       }catch(error){
         pending=null;
         hint.textContent='Chưa tải được đồ đạc. Bấm Đầy đủ để thử lại.';
         throw error;
       }
     }
     if(picker.open)picker.close();
     restore();
     showFurniture(!empty);
     if(window===window.top){
       const url=new URL(location.href);
       if(empty)url.searchParams.set('ban','chi-nha');else url.searchParams.delete('ban');
       history.replaceState(history.state,'',url);
       const switcher=$('#switchHouse');
       if(empty)url.searchParams.delete('ban');else url.searchParams.set('ban','chi-nha');
       switcher.href=url;switcher.textContent=empty?'Bản đầy đủ':'Chỉ nhà';
       $('#saveHouse').hidden=!empty;
     }
     if(views.selectedOptions[0]?.disabled)views.value='home';
     renderer.shadowMap.needsUpdate=true;
     labels();draw();
   };
   if(window===window.top)$('#switchHouse').onclick=async e=>{
     e.preventDefault();
     try{await window.setPorchMode(!shell)}catch(error){console.error(error)}
   };
   window.porchFiles=()=>[glb.bytes,props?.bytes];
 }
 const preset=new URLSearchParams(location.search).get('goc');
 if(!requested && (porch||three||canal||courtyardHouse) && preset && Array.from(views.options).some(o=>!o.disabled&&o.value===preset)){
   views.value=preset;views.onchange();
 }
 if(requested)catalog.forEach((category,c)=>{
    if(shell&&c!==2)return;
    const i=category.findIndex(([label])=>itemId(label)===requested);
    if(i>=0)isolate(c,i);
 });
 renderer.render(scene,cam);
 stage.dataset.renderer='webgl';still.hidden=true;
 // The library toolbar changes height when the layer is switched. Do not
 // reset the orbit or present an empty drawing buffer after that resize.
 function resizePorch(){
   if(current){fitItem();return}
   const w=stage.clientWidth,h=stage.clientHeight;
   if(!w||!h)return;
   renderer.setSize(w,h,false);
   cam.aspect=w/h;
   if(closeup&&activeWindow())cam.fov=windowFov();
   else if(closeup&&surfaces[views.value])cam.fov=2*Math.atan(Math.tan(Math.PI/10)/Math.max(.68,Math.min(1,cam.aspect)))*180/Math.PI;
   else if(walk)cam.fov=w<h?78:64;
   cam.updateProjectionMatrix();
   renderer.render(scene,cam);
 }
 new ResizeObserver(porch?resizePorch:home).observe(stage);
}
run().catch(err=>{
 console.error(err);stage.dataset.renderer='raster';canvas.hidden=true;
 $('.tools').hidden=true;still.hidden=shell;
 if(shell){hint.textContent='Không tải được nhà trống. Kiểm tra kết nối và WebGL 2.';return}
 hint.textContent='Ảnh xem trước · Kiểm tra kết nối và hỗ trợ WebGL 2 để mở mô hình.';
});
