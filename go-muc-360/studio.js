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
  return {vao,componentType,count,name:m.name,id:({Timber:1,Moss:2,Flakes:1,Conks:5,Spores:2,Leaves:6,Fibres:4,Debris:6})[m.name]}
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
 uniform bool clay;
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
  vec3 albedo=base;
  float rough=noise(P.xz*543.+P.y*493.)*.55+noise(P.xy*896.+P.z*713.)*.45;
  albedo*=.63+.73*rough;
  if(kind==1 || kind==4){
   // Cross-fade between longitudinal, vertical and radial fibres at collars
   // and buttresses. Two projections avoid streaks across a cut surface.
   vec3 grainP=${upright?'P.yxz':'P.xyz'};
   float along=grainP.x;
   float slope=${upright?'1.-smoothstep(.11,.34,P.y)':'smoothstep(.28,.53,P.y)'};
   vec2 alt=${upright?'vec2(length(P.xz),P.y+.18*P.z)':'vec2(P.y,P.x+.32*P.z)'};
   vec2 coarse=P.xz*21.+vec2(P.y*26.,-P.y*19.);
   float stain=noise(coarse);
   vec2 uv=vec2(along*22.,(grainP.z+.63*grainP.y)*189.);
   uv.y+=4.7*stain+noise(uv*.22)*.89;
   float grain=mix(noise(uv),noise(alt*vec2(21.,233.)+stain*4.),slope);
   float split=mix(noise(uv*vec2(.37,.67)),noise(alt*vec2(8.,117.)+stain*2.6),slope);
   float rift=smoothstep(.66,.87,split+.10*rough);
   float detail=noise(vec2(along*84.,(grainP.z-.83*grainP.y)*381.)+stain*4.);
   vec2 slab=mix(vec2(along*9.7,(grainP.z-.61*grainP.y)*41.),alt*vec2(8.,36.),slope);
   slab.y+=stain*.89+.28*noise(uv*.23);
   slab.x+=.28*split+.24*stain;
   float channels=noise(slab)+.16*noise(slab*2.43)+.061*rough;
   float fissure=1.-smoothstep(.012,.071,abs(channels-.59));
   float old=1.-smoothstep(.38,.76,stain);
   float rind=old*fissure;
   float cut=${upright?'abs(n.y)':'abs(n.x)'};
   float bump=(grain*.47+detail*.33+.22*rough-.34*rift-.54*rind)*mix(1.,.54,cut*cut);
   vec3 px=dFdx(P),py=dFdy(P);
   vec3 rx=cross(py,n),ry=cross(n,px);
   float area=dot(px,rx);
   vec3 grad=(rx*dFdx(bump)+ry*dFdy(bump))*sign(area)/max(abs(area),1.e-10);
   n=normalize(n-.004*grad/(1.+.0029*length(grad)));
   albedo*=(.43+.59*grain+.31*detail+.23*stain)*(1.-.62*rift)*(1.-.81*rind);
   float lichen=smoothstep(.75,1.,stain+.22*noise(coarse*5.)+.19*rough-.18);
   albedo=mix(albedo,vec3(.178,.18,.111)*(.36+rough),lichen*.29);
  }
  if(clay){albedo=vec3(.35,.34,.31);n=faceforward(normalize(N),-eye,normalize(N));}
  float nd=dot(n,light);
  vec3 outC=albedo*(vec3(.39,.44,.51)+n.y*.104+s*vec3(1.32,1.22,1.05)*max(0.,nd));
  if(kind==2)outC+=albedo*vec3(.72,.78,.28)*s*max(0.,-nd);
  float h=max(0.,dot(n,normalize(light+eye)));
  float wet=smoothstep(.47,.76,noise(P.xz*33.+P.y*16.));
  outC+=vec3(.049,.045,.038)*(.13+wet)*s*pow(h,33.)*(.48+rough);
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

  vec2 floorXZ=vec2(dot(floorAxes.xy,d),dot(floorAxes.zw,d));
  vec2 local=floorXZ/(${upright?'vec2(.56,.46)':'vec2(.81,.275)'});
  float dist=dot(local,local);
  color*=1.-.27*exp(-dist*1.71)-.16*exp(-dist*5.3);
  vec3 sh=projectSun(vec3(floorXZ.x,-.00002,floorXZ.y))*.5+.5;
  if(floorInfo.x> -10. && z<20. && all(greaterThan(sh,vec3(.016))) && all(lessThan(sh,vec3(.984)))){
   float direct=0.;
   for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)
    direct+=texture(shade,sh+vec3(vec2(float(i),float(j))*.00086,0.));
   color*=1.-.32*(1.-direct/9.)*(1.-smoothstep(1.,28.,z))*smoothstep(.019,.168,min(min(sh.x,1.-sh.x),min(min(sh.y,1.-sh.y),min(sh.z,1.-sh.z))));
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
 function draw({az=0,el=.19,zoom=1,y=1.15,offset=0,dx=0,dy=0,hidden=[],clay=false,pale=false}={}){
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
  gl.uniform4f(bg.u('floorInfo'),(el<0?-50:.5)+dx,.5+offset+dy-y*C(el)*sy,groundWidth*sx,groundWidth*Math.max(.002,Math.abs(S(el)))*sy);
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
  gl.uniform1i(mesh.u('clay'),clay?1:0);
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
