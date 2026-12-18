import * as T from './lib/three.module.min.js'
import {OrbitControls} from './lib/OrbitControls.js'
export function makeViewer(canvas){
 const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:'high-performance'})
 renderer.shadowMap.enabled=true
 renderer.shadowMap.autoUpdate=false
 renderer.shadowMap.type=T.PCFSoftShadowMap
 renderer.setClearColor(0x000000,0)
 const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.01,90)
 camera.position.set(2,2,5)
 const controls=new OrbitControls(camera,canvas)
 controls.enableDamping=false
 controls.minPolarAngle=.09
 controls.maxPolarAngle=Math.PI-.12
 controls.zoomToCursor=true;controls.minZoom=.45;controls.maxZoom=18;controls.autoRotateSpeed=1.24
 const sky=new T.HemisphereLight(0xfffdf0,0xb8c9a7,1.76)
 const sun=new T.DirectionalLight(0xfff3d5,2.36)
 const rim=new T.DirectionalLight(0xe1f3ff,1.06)
 rim.position.set(3.8,4,-4)
 scene.add(sky,sun,sun.target,rim)
 sun.castShadow=true
 sun.shadow.mapSize.setScalar(innerWidth<700?1024:2048)
 const plane=new T.Mesh(new T.PlaneGeometry(25,25),new T.ShadowMaterial({opacity:.158,transparent:true,depthWrite:false}))
 plane.rotation.x=-Math.PI/2;plane.position.y=-.008;plane.receiveShadow=true
 scene.add(plane)
 let set={},model,sp,s,part='',requestID,scale=1,width=1,height=1,ready=false
 const pt=new T.Vector3(),center=new T.Vector3(),vec=new T.Vector3()
 function refresh(){
  if(!requestID)requestID=requestAnimationFrame(frame)
 }
 function frame(){
  requestID=0
  if(!ready)return
  if(controls.autoRotate){controls.update();refresh()}
  renderer.render(scene,camera)
 }
 controls.addEventListener('change',refresh)
 function fit(){
  if(!ready)return
  const w=canvas.clientWidth,h=canvas.clientHeight
  if(w<5||h<5)return
  width=w;height=h
  renderer.setPixelRatio(Math.min(1.7,devicePixelRatio,Math.sqrt(1800000/(w*h))))
  renderer.setSize(w,h,false)
  const half=scale*.5
  camera.left=-half*Math.max(1,w/h);camera.right=-camera.left
  camera.top=half*Math.max(1,h/w);camera.bottom=-camera.top
  camera.updateProjectionMatrix();refresh()
 }
 new ResizeObserver(fit).observe(canvas)
 function load(m,i,age){
  for(let obj of Object.values(set)){
   scene.remove(obj);obj.geometry.dispose();obj.material.dispose()
  }
  set={};model=m;sp=i;s=age
  for(let [k,o] of Object.entries(model.parts)){
   let g=new T.BufferGeometry()
   g.setAttribute('position',new T.BufferAttribute(o.p,3))
   g.setAttribute('normal',new T.BufferAttribute(o.n,3))
   g.setAttribute('color',new T.BufferAttribute(o.c,4,true))
   g.setIndex(new T.BufferAttribute(o.f,1))
   let mat=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:k==='Fruit'?(sp===5?.28:.48):.85,metalness:0})
   if(k==='Leaf'||k==='Fruit'||k==='Frame'){
    mat.onBeforeCompile=shader=>{
     shader.vertexShader='varying vec3 localPos;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlocalPos=position;')
     shader.fragmentShader='varying vec3 localPos;\n'+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
       float grain=dot(localPos,vec3(173.,38.,-116.));
       float pattern=sin(grain*3.+sin(localPos.y*105.))*sin(246.*localPos.z+sin(grain)*3.);
       diffuseColor.rgb*=1.+.038*pattern+.034*cos(localPos.x*130.+localPos.z*80.);`)
    }
   }
   const obj=new T.Mesh(g,mat)
   obj.castShadow=obj.receiveShadow=true
   obj.frustumCulled=false
   scene.add(obj);set[k]=obj
  }
  ready=true
 }
 function show(kind,hidden){
  if(!ready)return
  part=kind
  let box=new T.Box3()
  for(let [k,obj] of Object.entries(set)){
   let o=model.parts[k],range=model.sample[kind]?.[k]
   obj.visible=kind?!!range:!hidden.has(k)
   if(!obj.visible)continue
   let [start,length]=range||[0,o.f.length]
   obj.geometry.setDrawRange(start,length)
   if(range){
    for(let n=start;n<start+length;n++)box.expandByPoint(pt.fromArray(o.p,o.f[n]*3))
   }else{
    box.expandByPoint(pt.fromArray(o.min));box.expandByPoint(pt.fromArray(o.max))
   }
  }
  if(box.isEmpty())return
  box.getCenter(center);box.getSize(vec)
  const diag=vec.length()
  let look=new T.Vector3(.46,sp===4?.92:.32,1)
  if(kind==='Leaf'){
   let {p,f}=model.parts.Leaf,[offset,len]=model.sample.Leaf.Leaf
   let r=new T.Vector3(),a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3()
   for(let i=offset;i<offset+len;i+=3){
    a.fromArray(p,f[i]*3);b.fromArray(p,f[i+1]*3);c.fromArray(p,f[i+2]*3)
    r.add(b.sub(a).cross(c.sub(a)))
   }
   if(r.y<0)r.negate()
   look.copy(r.normalize()).add(new T.Vector3(.06,.09,.24))
  }
  if(kind==='Bloom'){
   let {p,f}=model.parts.Bloom,[first]=model.sample.Bloom.Bloom
   let a=pt.fromArray(p,f[first]*3)
   look.copy(center).sub(a).normalize()
   look.y=sp===5?-.46:.57
   look.x+=.112
  }
  if(kind==='Fruit')look.set(sp===3?-.64:.46,sp===1&&s===2?-.47:.26,1)
  plane.visible=!kind
  let shadowCam=sun.shadow.camera
  sun.position.copy(center).addScaledVector(new T.Vector3(-.53,1,.47),diag*2.1)
  sun.target.position.copy(center)
  let sw=diag*.83
  Object.assign(shadowCam,{left:-sw,right:sw,bottom:-sw,top:sw,near:.001,far:diag*5.5})
  sun.shadow.bias=-.00032;sun.shadow.normalBias=diag*.00075
  shadowCam.updateProjectionMatrix()
  renderer.shadowMap.needsUpdate=true
  camera.position.copy(center).addScaledVector(look.normalize(),Math.max(1,diag*2))
  camera.zoom=1
  controls.target.copy(center)
  controls.update()
  camera.updateMatrixWorld()
  let ax=new T.Vector3().setFromMatrixColumn(camera.matrixWorld,0)
  let ay=new T.Vector3().setFromMatrixColumn(camera.matrixWorld,1)
  let minX=Infinity,minY=Infinity,maxX=-Infinity,maxY=-Infinity
  for(let [k,obj] of Object.entries(set)){
   if(!obj.visible)continue
   const o=model.parts[k],range=model.sample[kind]?.[k]
   const n=range?range[1]:o.p.length/3
   let stride=Math.max(1,Math.floor(n/20000))
   for(let j=0;j<n;j+=stride){
    let u=range?o.f[range[0]+j]:j
    pt.fromArray(o.p,u*3).sub(center)
    const x=pt.dot(ax),y=pt.dot(ay)
    minX=Math.min(x,minX);minY=Math.min(y,minY)
    maxX=Math.max(x,maxX);maxY=Math.max(y,maxY)
   }
  }
  let shift=new T.Vector3().addScaledVector(ax,(maxX+minX)*.5).addScaledVector(ay,(maxY+minY)*.5)
  camera.position.add(shift);controls.target.add(shift);controls.update()
  scale=Math.max(maxX-minX,maxY-minY)*(kind?1.17:1.085)
  fit()
 }
 function zoom(factor){
  camera.zoom=T.MathUtils.clamp(camera.zoom*factor,.45,18);camera.updateProjectionMatrix();refresh()
 }
 return {load,show,zoom,fit,spin(flag){controls.autoRotate=flag;refresh()},turn(delta){
  camera.position.sub(controls.target).applyAxisAngle(new T.Vector3(0,1,0),delta).add(controls.target)
  controls.update();refresh()
 }}
}
