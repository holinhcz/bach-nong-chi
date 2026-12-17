// Decaying timber in metres, linear vertex colours and soft directional shadows.
function studio(canvas,bin){
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false});
 if(!gl)throw Error('Cần trình duyệt hỗ trợ WebGL 2.');
 const h=new DataView(bin),size=h.getUint32(12,true);
 if(h.getUint32(0,true)!==0x46546c67||h.getUint32(8,true)!==bin.byteLength)throw Error('Tệp GLB chưa tải đủ.');
 const g=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,20,size)));
 const upright=g.extras.form==='go-muc-goc-muc';
 const groundWidth=upright?.59:.86;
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
  return {vao,componentType,count,name:m.name,id:({Bark:1,Limbs:1,Roots:1,Moss:2,Endgrain:3,Rot:4,Fracture:4,Flakes:1,Conks:5,Spores:2})[m.name]}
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
  vec3 d=p-vec3(0,.31,0);
  return vec3(dot(d,r),dot(d,cross(light,r)),-dot(d,light))*.83;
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
  gl_Position=vec4(xy+framing.zw,-dot(rel,eye)/2.4,1.);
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
  vec3 grainP=${upright?'P.yxz':'P.xyz'};
  float rough=noise(P.xz*533.+P.y*513.)*.56+noise(P.xy*1060.+P.z*834.)*.44;
  albedo*=.66+.68*rough;
  if(kind==1 || kind==4){
   vec2 uv=vec2(grainP.x*28.,(grainP.z+.76*grainP.y)*268.);
   uv.y+=noise(uv*.085)*5.2+noise(uv*.44)*1.2;
   float grain=noise(uv)*.62+noise(uv*2.9)*.38;
   float crevice=smoothstep(.64,.87,noise(uv*.36));
   albedo*= (.36+grain*1.32)*(1.-.64*crevice);
   vec2 f=vec2(grainP.y-.43*grainP.z,grainP.x+.68*grainP.z)*23.;
   float lichen=smoothstep(.58,.79,noise(f)+.19*noise(f*4.)+.22*rough-.21);
   if(kind==1){
    albedo=mix(albedo,vec3(.169,.177,.105)*(.38+rough),lichen*.23);
    float crack=smoothstep(.70,.87,noise(vec2(uv.x*.33,uv.y*.51)+noise(f*1.4)*.67));
    albedo*=1.-.8*crack;
   }
  }
  if(kind==3)albedo*=.48+noise(P.xy*212.+P.z*145.)*.86+.19*rough;
  vec3 outC=albedo*(vec3(.39,.44,.51)+n.y*.104+s*vec3(1.32,1.22,1.05)*max(0.,nd));
  if(kind==2)outC+=albedo*vec3(.72,.78,.28)*s*max(0.,-nd);
  float h=max(0.,dot(n,normalize(light+eye)));
  float wet=smoothstep(.51,.74,noise(P.xz*33.+P.y*16.));
  outC+=vec3(.06,.055,.044)*(.26+wet)*s*pow(h,33.)*(.48+rough);
  outC*=.60+.48*smoothstep(.0,.17,P.y);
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
 function draw({az=0,el=.19,zoom=1,y=1.15,offset=0,dx=0,dy=0,hidden=[],pale=false}={}){
  const w=canvas.width,h=canvas.height,visible=objects.filter(a=>!hidden.includes(a.name));
  gl.bindTexture(gl.TEXTURE_2D,tex);
  const paint=(p)=>{
   gl.useProgram(p.pr);
   for(const {id,vao,count,componentType} of visible){
    gl.bindVertexArray(vao);
    gl.uniform1i(p.u('kind'),id);
    gl.drawElements(gl.TRIANGLES,count,componentType,0)
   }
   gl.bindVertexArray(null)
  };
  const key='shadows'+hidden.join();
  if(key!==old){
   gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,res,res);
   gl.useProgram(depth.pr);gl.clear(gl.DEPTH_BUFFER_BIT);paint(depth);old=key;gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const {sin:S,cos:C}=Math;
  const k=zoom*Math.min(h/16.8,w/20.1);
  const sx=k/w,sy=k/h;
  gl.useProgram(bg.pr);
  gl.uniform4f(bg.u('floorInfo'),(el<0?-50:.5)+dx,.5+offset+dy-y*C(el)*sy,groundWidth*sx,(upright?.41*Math.abs(S(el)):.23*Math.abs(S(el))+.015)*sy);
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
