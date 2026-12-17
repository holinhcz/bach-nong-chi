import * as T from 'three';
import {OrbitControls} from 'controls';
import {GLTFLoader} from 'loader';
import {PenRaster} from './pen-raster.mjs';
const E=id=>document.getElementById(id),{id,meta,version}=window.penView,stage=E('stage');
try{
 const response=await fetch((location.hostname==='holinhcz.github.io'?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/refs/heads/main/':'../')+'thu-vien-3d/tep/'+id+'.glb?v='+version,{signal:AbortSignal.timeout(16500)});
 if(!response.ok)throw Error('HTTP '+response.status);
 const data=await response.arrayBuffer();
 const asset=await new GLTFLoader().parseAsync(data,'');
 const scene=new T.Scene(),model=asset.scene;
 scene.background=new T.Color('#ecece5');scene.add(model);
 const bounds=new T.Box3().setFromObject(model,true),center=bounds.getCenter(new T.Vector3()),size=bounds.getSize(new T.Vector3());
 if(bounds.isEmpty()||Math.max(...size.toArray())<=0)throw Error('Empty geometric bounds');
 let r,fallback=false;
 if(new URLSearchParams(location.search).get('he')!=='2d'){try{r=new T.WebGLRenderer({alpha:false,antialias:true,powerPreference:'low-power'});}catch{}}
 if(!r){r=new PenRaster(T);fallback=true;}
 else{r.setPixelRatio(Math.min(devicePixelRatio,1.7));r.outputColorSpace=T.SRGBColorSpace;r.toneMapping=T.NeutralToneMapping;r.shadowMap.enabled=false;}
 r.domElement.tabIndex=0;r.domElement.setAttribute('aria-label','Kéo để xoay mẫu 3D');stage.append(r.domElement);
 const key=new T.DirectionalLight('#fff8ee',1.05),fill=new T.DirectionalLight('#edf4ff',.55),below=new T.DirectionalLight('#f3f1e5',.37);key.position.set(-4,8,5);fill.position.set(4,3,-5);below.position.set(0,-5,3);
 scene.add(key,fill,below,new T.HemisphereLight('#fffef5','#d2d9d3',1.43));
 const cam=new T.OrthographicCamera(-1,1,1,-1,.015,200),ctrl=new OrbitControls(cam,r.domElement);
 ctrl.enableDamping=false;ctrl.enablePan=false;ctrl.minZoom=.60;ctrl.maxZoom=5.7;ctrl.minPolarAngle=.002;ctrl.maxPolarAngle=Math.PI-.002;
 const extent=Math.max(...size.toArray()),measured=[size.x,size.z,size.y].map(x=>x.toFixed(1).replace('.',','));
 E('info').textContent=meta.desc+' Khổ mẫu '+measured.join(' × ')+' m (ngang × sâu × cao).';
 let busy=false,fit=false,active='home';
 const positions={home:meta.home,front:meta.front,top:[0,1,.002],bottom:[0,-1,.002]};
 function repaint(){if(busy)return;busy=true;requestAnimationFrame(()=>{busy=false;r.render(scene,cam);});}
 ctrl.addEventListener('change',()=>{if(!fit)repaint();});
 function frame(reset=false){
  fit=true;
  if(reset){cam.zoom=1;ctrl.target.copy(center);cam.position.copy(center).addScaledVector(new T.Vector3(...positions[active]).normalize(),extent*3);ctrl.update();}
  const w=stage.clientWidth,h=stage.clientHeight;if(!w||!h){fit=false;return;}
  const X=new T.Vector3(),Y=new T.Vector3(),Z=cam.position.clone().sub(center).normalize();X.crossVectors(cam.up,Z).normalize();Y.crossVectors(Z,X).normalize();
  let L=Infinity,R=-Infinity,U=-Infinity,B=Infinity;
  for(const x of [bounds.min.x,bounds.max.x])for(const y of [bounds.min.y,bounds.max.y])for(const z of [bounds.min.z,bounds.max.z]){
   const v=new T.Vector3(x,y,z).sub(center),a=v.dot(X),b=v.dot(Y);L=Math.min(L,a);R=Math.max(R,a);B=Math.min(B,b);U=Math.max(U,b);}
  const head=document.querySelector('.header'),foot=document.querySelector('.footer');
  const up=Math.min(h*.45,head.getBoundingClientRect().bottom+9),lo=Math.min(h,Math.max(up+h*.24,foot.getBoundingClientRect().top-8));
  const H=Math.max((U-B)*h/(lo-up),(R-L)*h/(w*.92))*1.12, W=H*w/h;
  const cx=(L+R)*.5,cy=(U+B)*.5+((up+lo)*.5-h*.5)*H/h;
  cam.left=cx-W/2;cam.right=cx+W/2;cam.top=cy+H/2;cam.bottom=cy-H/2;
  cam.far=Math.max(200,extent*8);cam.updateProjectionMatrix();r.setSize(w,h,false);fit=false;repaint();
 }
 for(const n of Object.keys(positions)){E(n).disabled=false;E(n).onclick=()=>{active=n;for(const k of Object.keys(positions))E(k).setAttribute('aria-pressed',String(n===k));frame(true);};}
 const roof=[];model.traverse(o=>{if(o.userData?.roof===true||/^roof[_. -]/i.test(o.name))roof.push(o);});
 if(roof.length){let hidden=false;const b=E('roof');b.hidden=false;b.onclick=()=>{hidden=!hidden;for(const o of roof)o.visible=!hidden;b.setAttribute('aria-pressed',String(hidden));b.textContent=hidden?'Hiện mái':'Ẩn mái';if(fallback)r.scene=null;repaint();};}
 E('home').onclick();new ResizeObserver(()=>frame()).observe(stage);
 stage.dataset.renderer=fallback?'raster':'webgl';E('poster').hidden=true;E('retry').hidden=true;E('status').textContent=fallback?'Chế độ nhẹ · vẫn xoay mẫu 3D được':'';
}catch(e){E('status').textContent='Không mở được chế độ xoay. Ảnh xem trước và tệp tải vẫn ở đây.';E('retry').hidden=false;console.warn('Chuồng trại viewer',e.message);}
