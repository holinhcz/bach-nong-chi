// Forest fungi in metres, linear vertex colours and soft directional shadows.
function studio(canvas,bin){
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false});
 if(!gl)throw Error('Cần trình duyệt hỗ trợ WebGL 2.');
 const h=new DataView(bin),size=h.getUint32(12,true);
 if(h.getUint32(0,true)!==0x46546c67||h.getUint32(8,true)!==bin.byteLength)throw Error('Tệp GLB chưa tải đủ.');
 const g=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,20,size)));
 const groundWidth=.082;
 const varnished=g.extras.form==='nam-rung-son-do';
 const bell=g.extras.form==='nam-rung-chuong-nau';
 const buffers=[];
 const objects=g.meshes.map(m=>{
  const p=m.primitives[0],vao=gl.createVertexArray();
  gl.bindVertexArray(vao);
  function bind(k,id,n){
   const a=g.accessors[k],v=g.bufferViews[a.bufferView];
   const t=id<0?gl.ELEMENT_ARRAY_BUFFER:gl.ARRAY_BUFFER;
   const b=gl.createBuffer();buffers.push(b);gl.bindBuffer(t,b);
   gl.bufferData(t,new Uint8Array(bin,28+size+v.byteOffset,v.byteLength),gl.STATIC_DRAW);
   if(id<0)return a;
   gl.enableVertexAttribArray(id);gl.vertexAttribPointer(id,n,a.componentType,!!a.normalized,0,0)
  }
  bind(p.attributes.POSITION,0,3);bind(p.attributes.NORMAL,1,3);bind(p.attributes.COLOR_0,2,4);
  const {componentType,count}=bind(p.indices,-1);
  return {vao,componentType,count,first:g.extras.first?.[m.name]??count,name:m.name,id:({Bark:8,Heartwood:9,Humus:1,Litter:10,Moss:2,Caps:3,Ears:4,Gills:5,Stems:6,Veil:5,Scales:6,Fans:7})[m.name]}
 });
 gl.bindVertexArray(null);
 function program(v,f){
  const pr=gl.createProgram();
  for(const [k,src] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){
   const sh=gl.createShader(k);gl.shaderSource(sh,'#version 300 es\nprecision highp float;\n'+src);
   gl.compileShader(sh);
   if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
   gl.attachShader(pr,sh);gl.deleteShader(sh)
  }
  gl.linkProgram(pr);
  if(!gl.getProgramParameter(pr,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(pr));
  const cache={};
  return {pr,u:k=>cache[k]??(cache[k]=gl.getUniformLocation(pr,k))}
 }
 const common=`
 const vec3 light=vec3(-.66,.707,.26);
 vec3 projectSun(vec3 p){
  vec3 r=normalize(cross(vec3(0,1,0),light));
  vec3 d=p-vec3(0,.046,0);
  return vec3(dot(d,r),dot(d,cross(light,r)),-dot(d,light))*8.24;
 }
 `;
 const depth=program(common+`layout(location=0) in vec3 position;
 void main(){gl_Position=vec4(projectSun(position),1.);}`,`void main(){}`);
 const mesh=program(common+`
 layout(location=0) in vec3 position;
 layout(location=1) in vec3 normal;
 layout(location=2) in vec4 color;
 out vec3 base,P,N,sun;
 uniform vec3 right,up,eye,target;
 uniform vec4 framing;
 void main(){
  P=position;N=normal;base=color.rgb;sun=projectSun(P)*.5+.5;
  vec3 rel=P-target;
  vec2 xy=vec2(dot(rel,right),dot(rel,up))*framing.xy;
  gl_Position=vec4(xy+framing.zw,-dot(rel,eye)/.36,1.);
 }`,common+`
 precision highp sampler2DShadow;
 uniform sampler2DShadow shade;
 in vec3 base,P,N,sun;
 uniform vec3 eye;
 uniform int kind;
 uniform float invSize;
 out vec4 pixel;
 float hash(vec2 p){
  vec3 q=fract(p.xyx*.1031);
  q+=dot(q,q.yzx+33.33);
  return fract((q.x+q.y)*q.z);
 }
 float noise(vec2 p){
  vec2 i=floor(p),t=fract(p);t=t*t*(3.-2.*t);
  return mix(mix(hash(i),hash(i+vec2(1,0)),t.x),mix(hash(i+vec2(0,1)),hash(i+1.),t.x),t.y);
 }
 void main(){
  vec3 n=normalize(N);
  if(dot(n,eye)<0.)n=-n;
  vec3 q=sun-vec3(0,0,.00024+invSize*(1.-max(dot(n,light),0.)));
  float s=0.;
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)s+=texture(shade,q+vec3(float(i),float(j),0.)*invSize*1.26);
  s/=9.;
  float nd=dot(n,light);
  vec3 albedo=base;
  float rough=noise(P.xz*2300.+P.y*1347.)*.55+noise(P.xy*4800.+P.z*3000.)*.45;
  albedo*=.82+.36*rough;
  if(kind==1){
   float fibre=noise(P.xz*1380.+P.y*350.)+.32*noise(P.xy*3100.);
   albedo*=.36+.88*fibre;
  }
  if(kind==8 || kind==9 || kind==10){
   vec2 uv=vec2(P.x*410.,(P.z+.76*P.y)*4300.);
   float grain=noise(uv+noise(uv*.4)*2.);
   if(kind!=8)grain=rough;
   albedo*=.55+.86*grain;
  }
  if(kind==3 || kind==4 || kind==7){
   float fleck=noise(P.xz*620.+P.y*610.);
   float stain=noise(P.xz*172.+P.y*235.);
   albedo*=.79+.19*fleck+.21*stain;
   albedo*=1.-.26*smoothstep(.72,.91,fleck)*smoothstep(.47,.72,stain);
   if((kind==7 || ${varnished}) && n.y<-.1)albedo*=.78+.28*rough;
  }
  if(kind==6){
   float fibre=noise(P.xz*4900.+P.y*250.);
   albedo*=.8+.34*fibre;
  }
  vec3 outC=albedo*(vec3(.34,.40,.44)+n.y*.093+s*vec3(1.25,1.19,1.)*max(0.,nd));
  if(kind==2){
   outC+=albedo*vec3(.75,.82,.32)*s*max(0.,-nd);
   outC+=vec3(.025,.034,.032)*pow(1.-abs(dot(n,eye)),3.)*(.21+.79*s);
  }
  float h=max(0.,dot(n,normalize(light+eye)));
  if(kind==5 || kind==6)outC+=albedo*vec3(.22,.14,.081)*(1.-s);
  if(kind==3 || kind==4 || kind==7){
   float wet=kind==4?.96:(kind==7?.065:(${varnished}?1.12:(${bell}?.33:.225)));
   float gloss=kind==4?84.:(${varnished}?166.:66.);
   if(kind==4)outC+=albedo*vec3(.82,.36,.16)*max(-nd,0.)*(.23+.77*s);
   outC+=albedo*vec3(.14,.075,.032)*(1.-s);
   outC+=vec3(1.,.95,.87)*s*(.032*pow(h,16.)+wet*.54*pow(h,gloss))*(.62+.73*rough);
   outC+=vec3(.073,.082,.092)*pow(1.-abs(dot(n,eye)),3.)*wet;
  }else outC+=vec3(1.,.96,.74)*pow(h,35.)*s*(kind==2?.045:.017);
  if(kind==1 || kind==8){
   float wet=smoothstep(.51,.74,noise(P.xz*530.+P.y*132.));
   outC+=vec3(.09,.082,.069)*wet*s*pow(h,56.);
  }
  outC*=.76+.32*smoothstep(.0,.036,P.y);
  outC*=1.24;
  outC=outC*(1.14+.12*outC)/(1.+.63*outC);
  vec3 shoulder=max(outC-.75,vec3(0));
  outC=min(outC,vec3(.75))+.25*(1.-exp(-4.*shoulder));
  pixel=vec4(pow(max(vec3(0),outC),vec3(.45455)),1.);
 }`);
 const bg=program(`out vec2 st;
 void main(){
  st=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
  gl_Position=vec4(st*2.-1.,.998,1.);
 }`,common+`in vec2 st;
 precision highp sampler2DShadow;
 uniform sampler2DShadow shade;
 uniform vec4 floorAxes;
 uniform vec4 floorInfo;
 uniform float pale;
 out vec4 pixel;
 void main(){
  vec2 v=(st-vec2(.5,.53))*vec2(1.32,1.);
  float glow=1.-smoothstep(.03,.85,length(v));
  vec3 color=mix(vec3(.019,.049,.066),vec3(.20,.298,.287),glow);
  color+=vec3(.072,.067,.033)*max(0.,1.-length(st-vec2(.24,.89))*1.62);
  color=mix(color,vec3(.78,.77,.695)+glow*.18,pale);
  vec2 d=(st-floorInfo.xy)/floorInfo.zw;
  float z=dot(d,d);
  color*=1.-.29*exp(-z*1.94)-.18*exp(-z*6.5);
  vec2 floorXZ=vec2(dot(floorAxes.xy,d),dot(floorAxes.zw,d));
  vec3 sh=projectSun(vec3(floorXZ.x,-.00002,floorXZ.y))*.5+.5;
  if(floorInfo.x> -10. && z<20. && all(greaterThan(sh,vec3(.016))) && all(lessThan(sh,vec3(.984)))){
   float direct=0.;
   for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)
    direct+=texture(shade,sh+vec3(vec2(float(i),float(j))*.00086,0.));
   color*=1.-.253*(1.-direct/9.)*(1.-smoothstep(1.,28.,z))*smoothstep(.019,.168,min(min(sh.x,1.-sh.x),min(min(sh.y,1.-sh.y),min(sh.z,1.-sh.z))));
  }
  vec3 q=fract(gl_FragCoord.xyx*.1031);
  q+=dot(q,q.yzx+33.33);
  color+=(fract((q.x+q.y)*q.z)-.5)*.009;
  pixel=vec4(color,1.);
 }`);
 const res=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),2048);
 const tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);
 gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,res,res);
 for(const k of [gl.TEXTURE_MAG_FILTER,gl.TEXTURE_MIN_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.LINEAR);
 for(const k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
 const fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,tex,0);
 gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
 gl.enable(gl.DEPTH_TEST);
 let old='';
 function draw({az=0,el=.19,zoom=1,y=1.15,offset=0,dx=0,dy=0,hidden=[],pale=false,single=false}={}){
  const w=canvas.width,h=canvas.height,visible=objects.filter(a=>!hidden.includes(a.name));
  gl.bindTexture(gl.TEXTURE_2D,tex);
  const paint=(p)=>{
   gl.useProgram(p.pr);
   for(const {id,vao,count,first,componentType} of visible){
    gl.bindVertexArray(vao);
    gl.uniform1i(p.u('kind'),id);
    gl.drawElements(gl.TRIANGLES,single?first:count,componentType,0)
   }
   gl.bindVertexArray(null)
  };
  const key='shadows'+single+hidden.join();
  if(key!==old){
   gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,res,res);
   gl.useProgram(depth.pr);gl.clear(gl.DEPTH_BUFFER_BIT);paint(depth);old=key;gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const {sin:S,cos:C}=Math;
  const k=zoom*Math.min(h/16.8,w/20.1);
  const sx=k/w,sy=k/h;
  gl.useProgram(bg.pr);
  gl.uniform4f(bg.u('floorInfo'),(el<0?-50:.5)+dx,.5+offset+dy-y*C(el)*sy,groundWidth*sx,(.002+groundWidth*Math.abs(S(el)))*sy);
  gl.uniform4f(bg.u('floorAxes'),groundWidth*C(az),-groundWidth*S(az),-groundWidth*S(az),-groundWidth*C(az));
  gl.uniform1i(bg.u('shade'),0);
  gl.uniform1f(bg.u('pale'),pale?1:0);gl.drawArrays(gl.TRIANGLES,0,3);
  gl.useProgram(mesh.pr);
  gl.uniform3f(mesh.u('right'),C(az),0,-S(az));
  gl.uniform3f(mesh.u('up'),-S(el)*S(az),C(el),-S(el)*C(az));
  gl.uniform3f(mesh.u('eye'),S(az)*C(el),S(el),C(az)*C(el));
  gl.uniform3f(mesh.u('target'),0,y,0);
  gl.uniform4f(mesh.u('framing'),sx*2,sy*2,dx*2,(dy+offset)*2);
  gl.uniform1f(mesh.u('invSize'),1/res);gl.uniform1i(mesh.u('shade'),0);
  paint(mesh);
 }
 draw.dispose=()=>{
  for(const {vao} of objects)gl.deleteVertexArray(vao);
  for(const b of buffers)gl.deleteBuffer(b);
  for(const shader of [depth,bg,mesh])gl.deleteProgram(shader.pr);
  gl.deleteFramebuffer(fb);
  gl.deleteTexture(tex);
 };
 return draw;
}
