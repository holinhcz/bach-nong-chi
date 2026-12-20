import * as T from '../vuon-rau-3d/dist/lib/three.module.min.js'
import {OrbitControls} from '../vuon-rau-3d/dist/lib/OrbitControls.js'
import {software} from './software.js'

const $=id=>document.getElementById(id)
const stage=$('stage'), divider=$('divider'), orbit=$('orbit')
const camera=new T.PerspectiveCamera(29,1,.014,38)
const ctl=new OrbitControls(camera,orbit)
const hosted=location.hostname==='holinhcz.github.io'
const revision='b975253ef4e69e9d8c427a32a9f97bec22754096'
const base=hosted?'https://raw.githubusercontent.com/holinhcz/bach-nong-chi/'+revision+'/':'../'
const source=v=>base+'thu-vien-3d/tep/trau-nuoc-'+v+'.glb'
const versions=['v7','v8'], layers={}, loading={}, buttons=[...$('modes').children]
let wireOn=false,floorOn=false,selected='',cut=50,request=0
if(parent!==window){$('library').hidden=true;$('files').hidden=true}
for(const ver of versions)$('get'+ver[1]).href=source(ver)

// A single orbit camera drives both layers. Moving the divider only changes CSS clipping.
async function loadLayer(ver){
 const res=await fetch(source(ver))
 if(!res.ok)throw Error('HTTP '+res.status)
 const raw=await res.arrayBuffer()
 if(raw.byteLength!==(ver==='v7'?52362920:4809604)||new DataView(raw).getUint32(8,true)!==raw.byteLength)throw Error('Thiếu dữ liệu')
 const canvas=$(ver)
 let renderer
 try{
   if(!canvas.getContext('webgl2',{alpha:true,antialias:true}))throw Error('WebGL disabled')
   renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true})
 }catch{renderer=software(canvas)}
 const scene=new T.Scene()
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.55))
 const length=new DataView(raw).getUint32(12,true),json=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,20,length)))
 function get(i){
  const a=json.accessors[i],b=json.bufferViews[a.bufferView],dim={VEC2:2,VEC3:3,VEC4:4,SCALAR:1}[a.type],Type={5126:Float32Array,5123:Uint16Array,5125:Uint32Array}[a.componentType]
  return new T.BufferAttribute(new Type(raw,28+length+b.byteOffset,a.count*dim),dim,!!a.normalized)
 }
 for(const m of json.meshes){
  let p=m.primitives[0],g=new T.BufferGeometry()
  for(let [src,dst] of [['POSITION','position'],['NORMAL','normal'],['COLOR_0','color']])g.setAttribute(dst,get(p.attributes[src]))
  if(p.attributes.TANGENT!==undefined){
    g.setAttribute('tangent',get(p.attributes.TANGENT))
    g.setAttribute('uv',get(p.attributes.TEXCOORD_0))
    g.setAttribute('uv1',get(p.attributes.TEXCOORD_1))
  }
  g.setIndex(get(p.indices))
  const rough=json.materials[p.material].pbrMetallicRoughness.roughnessFactor
  const mesh=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:rough,side:T.DoubleSide}))
  scene.add(mesh)
 }
 if(renderer.isWebGLRenderer){
  const images=await Promise.all(json.images.map(async im=>{
   const b=json.bufferViews[im.bufferView],bytes=new Uint8Array(raw,28+length+b.byteOffset,b.byteLength)
   const url=URL.createObjectURL(new Blob([bytes],{type:im.mimeType}))
   try{
    const tex=await new T.TextureLoader().loadAsync(url)
    tex.flipY=false;tex.wrapS=tex.wrapT=T.RepeatWrapping
    return tex
   }finally{URL.revokeObjectURL(url)}
  }))
  const skin=scene.children[0].material
  skin.normalMap=images[0];skin.normalScale.setScalar(.23)
  images[1].channel=1;skin.roughnessMap=images[1];skin.needsUpdate=true
 }
 const parts=scene.children.slice()
 const triangles=parts.reduce((sum,m)=>sum+m.geometry.index.count/3,0).toLocaleString('vi-VN')
 const baseGrid=new T.GridHelper(6,60,0x476150,0x738a7a)
 baseGrid.material.transparent=true
 baseGrid.material.opacity=.45
 baseGrid.material.depthWrite=false
 baseGrid.visible=false
 scene.add(baseGrid)
 // Use the original GLB triangle order, with a distinct vertex ID at each corner.
 // Expand only positions and compact normals, once, on first use.
 const wires=[]
 function prepareWire(){
  if(!renderer.isWebGLRenderer||wires.length)return
  const mat=new T.ShaderMaterial({
    side:T.DoubleSide,
    vertexShader:`
     varying vec3 bary;
     varying float shade;
     void main(){
       int corner=gl_VertexID%3;
       bary=corner==0?vec3(1.,0.,0.):(corner==1?vec3(0.,1.,0.):vec3(0.,0.,1.));
       shade=.39+.61*max(dot(normalMatrix*normal,normalize(vec3(.4,.78,.63))),0.);
       gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
     }`,
    fragmentShader:`
     varying vec3 bary;
     varying float shade;
     void main(){
       vec3 w=max(fwidth(bary),vec3(.00001));
       vec3 dist=bary/w;
       float span=1./max(max(w.x,w.y),w.z);
       float edge=1.-smoothstep(.16,.8,min(dist.x,min(dist.y,dist.z)));
       float ink=mix(.32,.95,smoothstep(.7,3.5,span));
       vec3 paint=mix(vec3(.37,.72,.66)*shade,vec3(.005,.036,.04),edge*ink);
       gl_FragColor=vec4(paint,1.);
       #include <colorspace_fragment>
     }`
  })
  for(const obj of parts){
    const g=obj.geometry,idx=g.index.array,p=g.attributes.position.array,n=g.attributes.normal.array
    const positions=new Float32Array(idx.length*3),normals=new Int8Array(idx.length*3)
    for(let i=0;i<idx.length;i++)for(let j=0;j<3;j++){
      positions[i*3+j]=p[idx[i]*3+j]
      normals[i*3+j]=Math.round(n[idx[i]*3+j]*127)
    }
    const wireGeo=new T.BufferGeometry()
    wireGeo.setAttribute('position',new T.BufferAttribute(positions,3))
    wireGeo.setAttribute('normal',new T.BufferAttribute(normals,3,true))
    const wire=new T.Mesh(wireGeo,mat)
    wires.push(wire);scene.add(wire)
  }
 }
 function modes(){
  if(wireOn)prepareWire()
  for(const mesh of parts)mesh.visible=!wireOn||!renderer.isWebGLRenderer
  for(const mesh of wires)mesh.visible=wireOn
  baseGrid.visible=floorOn
  scene.userData.wire=wireOn
  scene.userData.floor=floorOn
 }
 scene.add(new T.HemisphereLight(0xfff9ee,0xd4c8ae,1.56))
 function sun(x,y,z,i,color){let l=new T.DirectionalLight(color,i);l.position.set(x,y,z);scene.add(l)}
 sun(3,5,-3,2.04,0xfff5df);sun(-2,2,3,2.33,0xe1ecff);sun(-2,1,-2,.65,0xdadfff)
 let pad=document.createElement('canvas');pad.width=pad.height=128;let ctx=pad.getContext('2d'),grad=ctx.createRadialGradient(64,64,1,64,64,64)
 grad.addColorStop(0,'#332514');grad.addColorStop(.46,'#3325147a');grad.addColorStop(1,'#33251400')
 ctx.fillStyle=grad;ctx.fillRect(0,0,128,128);let shade=new T.CanvasTexture(pad)
 function shadow(x,z,w,d,opacity){let o=new T.Mesh(new T.PlaneGeometry(w,d),new T.MeshBasicMaterial({map:shade,transparent:true,opacity,depthWrite:false}));o.rotation.x=-Math.PI/2;o.position.set(x,.0001,z);scene.add(o)}
 shadow(0,0,3.34,1.37,.21);shadow(-.12,.13,2.9,1.6,.1)
 for(let s of [-1,1])for(let [x,z] of [[.60,-.245*s],[-.728,-.256*s]]){shadow(x,z,.38,.282,.57);shadow(x,z,.67,.37,.25)}
 return {canvas,renderer,scene,modes,triangles}
}
function ensure(ver){
 if(!loading[ver])loading[ver]=loadLayer(ver).then(layer=>{
   layers[ver]=layer
   layer.renderer.setSize(stage.clientWidth,stage.clientHeight,false)
   return layer
 }).catch(e=>{delete loading[ver];throw e})
 return loading[ver]
}
function display(both){
 const visible=both?versions:[layers[selected]?selected:layers.v8?'v8':'v7']
 stage.classList.toggle('split',both)
 divider.hidden=!both
 for(const v of versions){
  $(v).hidden=$('l'+v[1]).hidden=!visible.includes(v)||!layers[v]
 }
 $('poster').hidden=!!(layers.v8||layers.v7)
 applyOptions()
}
function applyOptions(){
 for(const layer of Object.values(layers))if(!layer.canvas.hidden)layer.modes()
 $('wire').setAttribute('aria-pressed',wireOn)
 $('wire').textContent=wireOn?'Ẩn lưới':'Hiện lưới'
 $('floor').setAttribute('aria-pressed',floorOn)
 $('hint').textContent=(divider.hidden?'Kéo để xoay · Chụm hoặc cuộn để thu phóng':'Kéo vạch để so sánh · Kéo mô hình để xoay')+(floorOn?' · Ô 10 cm':'')
 draw()
}
async function select(mode){
 const ticket=++request
 selected=mode
 const both=mode==='so-sanh'
 for(const b of buttons)b.setAttribute('aria-pressed',b.dataset.mode===mode)
 if(parent!==window)parent.postMessage({type:'buffalo-mode',mode},location.origin)
 else{
  const url=new URL(location.href);url.searchParams.set('ban',mode)
  history.replaceState(null,'',url)
 }
 $('retry').hidden=true
 if(!both)display(false)
 for(const v of both?['v8','v7']:[mode]){
  if(!layers[v]){
   $('notice').hidden=false
   $('progress').textContent=v==='v7'?'Đang tải V7 chi tiết · 52,36 MB…':'Đang tải V8 tối ưu · 4,81 MB…'
   try{await ensure(v)}
   catch(error){
    if(ticket!==request)return
    console.error(error)
    $('progress').textContent='Chưa tải được '+v.toUpperCase()+'.'
    $('retry').hidden=false
    display(false)
    return
   }
   if(ticket!==request)return
  }
  if(both&&v==='v8'&&!layers.v7)display(false)
 }
 $('notice').hidden=true
 display(both)
}
function setCut(n){
 cut=Math.max(0,Math.min(100,n))
 stage.style.setProperty('--cut',cut+'%')
 divider.setAttribute('aria-valuenow',Math.round(cut))
 divider.setAttribute('aria-valuetext','V7 '+Math.round(cut)+'%, V8 '+(100-Math.round(cut))+'%')
}
function slide(e){
 const box=stage.getBoundingClientRect()
 setCut((e.clientX-box.left)*100/box.width)
}
divider.onpointerdown=e=>{divider.setPointerCapture(e.pointerId);slide(e)}
divider.onpointermove=e=>{if(divider.hasPointerCapture(e.pointerId))slide(e)}
divider.onkeydown=e=>{
 const keys={ArrowLeft:cut-2,ArrowRight:cut+2,Home:0,End:100,PageUp:cut+10,PageDown:cut-10}
 if(Object.hasOwn(keys,e.key)){e.preventDefault();setCut(keys[e.key])}
}
divider.ondblclick=()=>setCut(50)
for(const button of buttons)button.onclick=()=>{
 if(button.dataset.mode==='so-sanh')setCut(50)
 select(button.dataset.mode)
}
$('retry').onclick=()=>select(selected)
$('wire').onclick=()=>{wireOn=!wireOn;applyOptions()}
$('floor').onclick=()=>{floorOn=!floorOn;applyOptions()}
const nav=[...document.querySelectorAll('nav button')]
let index=0,scheduled=false
function draw(){
 if(scheduled)return
 scheduled=true
 requestAnimationFrame(()=>{
  scheduled=false
  for(const {canvas,renderer,scene} of Object.values(layers)){
   if(!canvas.hidden)renderer.render(scene,camera)
  }
 })
}
 ctl.minDistance=.16;ctl.maxDistance=13;ctl.maxPolarAngle=1.71;ctl.addEventListener('change',draw)
 function goto(i){
  index=i
  const [tar,dir,w,h]=[[[.275,.832,0],[1.0,.97,-1.09],3.46,2.24],[[.715,.844,0],[1,.018,0],2.31,2.16],[[.26,.842,0],[0,.065,-1],3.22,2.08],[[1.212,1.165,0],[1,.16,-.54],1.59,1.19],[[.602,.226,-.25],[.52,.17,-1],.76,.68]][i]
  if(i===0)dir[1]=.158
  let ar=camera.aspect,ratio=innerWidth<761&&innerHeight>470?.76:.95
  let d=Math.max(w/ar,h/ratio)*.5/Math.tan(camera.fov*Math.PI/360)
  ctl.target.set(...tar);camera.position.copy(ctl.target).addScaledVector(new T.Vector3(...dir).normalize(),d)
  ctl.update();nav.forEach((b,j)=>b.setAttribute('aria-pressed',i===j));draw()
 }
 let playing=false
 function play(on){
   if(playing===on)return
   playing=on;ctl.autoRotate=on;ctl.autoRotateSpeed=1.75
   $('play').setAttribute('aria-pressed',on);$('play').textContent=on?'Tạm dừng':'Tự xoay'
   if(on){let last=performance.now();const spin=t=>{if(!playing)return;ctl.update(Math.min(.12,(t-last)/1000));last=t;requestAnimationFrame(spin)};requestAnimationFrame(spin)}
 }
 $('play').onclick=()=>play(!playing)
 ctl.addEventListener('start',()=>play(false))
function resize(){
 const {clientWidth:w,clientHeight:h}=stage
 if(!w||!h)return
 for(const {renderer} of Object.values(layers))renderer.setSize(w,h,false)
 camera.aspect=w/h;camera.updateProjectionMatrix();goto(index)
}
 nav.forEach((b,i)=>b.onclick=()=>{play(false);goto(i)});window.addEventListener('resize',resize)
 $('reset').onclick=()=>{play(false);goto(0)};orbit.ondblclick=()=>goto(index)
 function zoom(s){camera.position.sub(ctl.target).multiplyScalar(s).add(ctl.target);ctl.update();draw()}
 $('zoom').onclick=()=>zoom(.8);$('out').onclick=()=>zoom(1.25)
const requested=new URLSearchParams(location.search).get('ban')
resize()
setCut(50)
select(buttons.some(b=>b.dataset.mode===requested)?requested:'v8')
