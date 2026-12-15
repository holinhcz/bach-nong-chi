const {chromium}=require('playwright'),fs=require('fs');
(async()=>{
const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
const p=await browser.newPage({viewport:{width:1280,height:800}});
await p.route('**/*',route=>{
 let name=new URL(route.request().url()).pathname.slice(1);
 return name?route.fulfill({path:'patch/thu-vien-3d/tep/'+name}):route.fulfill({contentType:'text/html',body:'<body style="margin:0"><canvas width="1280" height="800"></canvas></body>'});
});
await p.goto('https://local.test/');
p.on('console',m=>{if(m.type()==='log')console.log(m.text())})
const report=await p.evaluate(async()=>{
const canvas=document.querySelector('canvas'),g=canvas.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true});
const program=g.createProgram();
const compile=(type,src)=>{
 const shader=g.createShader(type);g.shaderSource(shader,'#version 300 es\nprecision highp float;\n'+src);g.compileShader(shader);
 if(!g.getShaderParameter(shader,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(shader));g.attachShader(program,shader);
}
compile(g.VERTEX_SHADER,`
layout(location=0) in vec3 pos;layout(location=1) in vec3 normal;layout(location=2) in vec4 color;layout(location=3) in vec4 transform;uniform float shift;out vec3 shade;
void main(){
 float co=cos(transform.z),si=sin(transform.z);mat2 yaw=mat2(co,si,-si,co);
 vec3 n=normal;n.xz=yaw*n.xz;
 vec3 p=pos*transform.w;p.xz=yaw*p.xz+transform.xy;
 gl_Position=vec4((p.x+shift)/196.,((p.y-4.)*.64-p.z*.768)/122.,(-p.y*.768-p.z*.64)/225.,1.);
 float sun=max(0.,dot(n,vec3(-.6,.77,.215)));
 shade=sqrt(color.rgb*(vec3(.40,.50,.59)+sun*vec3(1.32,1.07,.64)))*(.67+.33*smoothstep(-.2,6.,p.y));
}`);
compile(g.FRAGMENT_SHADER,'in vec3 shade;out vec4 frag;void main(){frag=vec4(shade,1.);}');
g.linkProgram(program);
if(!g.getProgramParameter(program,g.LINK_STATUS))throw Error(g.getProgramInfoLog(program));
g.useProgram(program);g.enable(g.DEPTH_TEST);g.clearColor(.79,.78,.68,1);
let assets=[];
for(let j=0;j<3;j++)for(let lod=0;lod<3;lod++){
 const bytes=await (await fetch(['da-lang','da-ben','da-rung'][j]+(lod?'-lod'+lod:'')+'.glb')).arrayBuffer();
 const len=new DataView(bytes).getUint32(12,true),m=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,len)));
 const chunks=[];
 for(const mesh of m.meshes){
  const a=mesh.primitives[0],vao=g.createVertexArray();g.bindVertexArray(vao);
  function bind(slot,acc,size){
   const info=m.accessors[acc],v=m.bufferViews[info.bufferView],buf=g.createBuffer(),target=slot<0?g.ELEMENT_ARRAY_BUFFER:g.ARRAY_BUFFER;
   g.bindBuffer(target,buf);g.bufferData(target,new Uint8Array(bytes,28+len+v.byteOffset,v.byteLength),g.STATIC_DRAW);
   if(slot>=0){g.enableVertexAttribArray(slot);g.vertexAttribPointer(slot,size,info.componentType,!!info.normalized,0,0)}
   return info
  }
  bind(0,a.attributes.POSITION,3);bind(1,a.attributes.NORMAL,3);bind(2,a.attributes.COLOR_0,4);
  const idx=bind(-1,a.indices,0);
  chunks.push({vao,count:idx.count,type:idx.componentType})
 }
 assets.push({j,lod,chunks});
}
let results=[],day=g.getUniformLocation(program,'shift');
for(const mixed of [false,true]){
 let instances=0,triangles=0,calls=[],counts=[0,0,0];
 for(const {j,lod,chunks} of assets){
  let list=[];
  for(let i=0;i<240;i++){
   let level=mixed?(i<3?0:i<27?1:2):2;
   if(i%3!==j||lod!==level)continue;
   list.push((i%20-9.5)*18.9+Math.cos(i*17), (5.5-Math.floor(i/20))*24+Math.sin(i*23)*2, i*2.39,.73+.12*Math.sin(i*11));
   instances++;counts[lod]++;
  }
  if(!list.length)continue;
  const buf=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,buf);g.bufferData(g.ARRAY_BUFFER,new Float32Array(list),g.STATIC_DRAW);
  for(const {vao,count,type} of chunks){
   g.bindVertexArray(vao);g.enableVertexAttribArray(3);g.vertexAttribPointer(3,4,g.FLOAT,false,0,0);g.vertexAttribDivisor(3,1);
   calls.push(()=>{g.bindVertexArray(vao);g.drawElementsInstanced(g.TRIANGLES,count,type,0,list.length/4)});
   triangles+=list.length/4*count/3;
  }
 }
 const times=[],pixel=new Uint8Array(4);
 for(let frame=0;frame<10;frame++){
  const start=performance.now();g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);g.uniform1f(day,Math.sin(frame*.6)*1.1);
  for(const draw of calls)draw();
  g.readPixels(640,400,1,1,g.RGBA,g.UNSIGNED_BYTE,pixel);
  if(g.getError()||g.isContextLost())throw Error('WebGL');
  if(frame>=2)times.push(performance.now()-start);
 }
 if(instances!==240)throw Error('Missing instances');
 times.sort((a,b)=>a-b);
 results.push({counts,instances,triangles,draws:calls.length,medianMs:(times[3]+times[4])/2});
 console.log(JSON.stringify(results.at(-1)))
}
return results
});
fs.writeFileSync('stress.json',JSON.stringify(report,null,2));await p.screenshot({path:'stress.jpg',quality:94});
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
