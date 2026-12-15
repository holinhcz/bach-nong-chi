// Ficus study · GLB with indexed geometry and linear vertex colours.
async function daSurface(bin,name){
 const sz=new DataView(bin).getUint32(12,true);
 const g=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,20,sz)));
 const ti=g.materials.find(m=>m.name===name)?.pbrMetallicRoughness?.baseColorTexture?.index;
 if(ti===undefined)return null;
 const v=g.bufferViews[g.images[g.textures[ti].source].bufferView];
 return createImageBitmap(new Blob([new Uint8Array(bin,28+sz+v.byteOffset,v.byteLength)],{type:'image/png'}));
}
function studio(canvas,bin,wood,leaf,ivy,version){
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false});
 if(!gl)throw Error('Cần trình duyệt hỗ trợ WebGL 2.');
 const h=new DataView(bin),size=h.getUint32(12,true);
 if(h.getUint32(0,true)!==0x46546c67||h.getUint32(8,true)!==bin.byteLength)throw Error('Tệp GLB chưa tải đủ.');
 const g=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,20,size)));
 function texture(bitmap,unit){
  const tex=gl.createTexture();gl.activeTexture(unit);gl.bindTexture(gl.TEXTURE_2D,tex);
  if(bitmap)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bitmap);
  else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([255,255,255,255]));
  gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  return tex;
 }
 const fineLeafMap=leaf?.width===1024;
 const bark=texture(wood,gl.TEXTURE1),foliage=texture(leaf,gl.TEXTURE2),ivyTex=ivy?texture(ivy,gl.TEXTURE3):null;
 gl.activeTexture(gl.TEXTURE0);
 const buffers=[];
 const objects=g.meshes.map(m=>{
  const p=m.primitives[0],vao=gl.createVertexArray();
  gl.bindVertexArray(vao);
  function bind(k,id,n){
   const a=g.accessors[k],v=g.bufferViews[a.bufferView];
   const t=id<0?gl.ELEMENT_ARRAY_BUFFER:gl.ARRAY_BUFFER;
   const buffer=gl.createBuffer();buffers.push(buffer);gl.bindBuffer(t,buffer);
   gl.bufferData(t,new Uint8Array(bin,28+size+v.byteOffset,v.byteLength),gl.STATIC_DRAW);
   if(id<0)return a;
   gl.enableVertexAttribArray(id);gl.vertexAttribPointer(id,n,a.componentType,!!a.normalized,0,0)
  }
  if(p.attributes.TEXCOORD_0!==undefined)bind(p.attributes.TEXCOORD_0,3,2);bind(p.attributes.POSITION,0,3);bind(p.attributes.NORMAL,1,3);bind(p.attributes.COLOR_0,2,4);
  const {componentType,count}=bind(p.indices,-1);
  return {vao,componentType,count,name:m.name,id:({Wood:7,Air:1,Leaves:2,Twigs:1,Bank:3,Herbs:4,Ivy:ivy?8:4,Silk:5})[m.name]}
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
  vec3 d=p-vec3(0,6,0);
  return vec3(dot(d,r),dot(d,cross(light,r)),-dot(d,light))*.094;
 }
 `;
 const depth=program(common+`layout(location=0) in vec3 position;
 void main(){gl_Position=vec4(projectSun(position),1.);}`,`void main(){}`);
 const mesh=program(common+`
 layout(location=0) in vec3 position;
 layout(location=1) in vec3 normal;
 layout(location=2) in vec4 color;
 layout(location=3) in vec2 chart;out vec2 barkUV;out vec3 base,P,N,sun;
 uniform vec3 right,up,eye,target;
 uniform vec4 framing;
 void main(){
  barkUV=chart;P=position;N=normal;base=color.rgb;sun=projectSun(P)*.5+.5;
  vec3 rel=P-target;
  vec2 xy=vec2(dot(rel,right),dot(rel,up))*framing.xy;
  gl_Position=vec4(xy+framing.zw,-dot(rel,eye)/26.,1.);
 }`,common+`
 precision highp sampler2DShadow;
 uniform sampler2DShadow shade;
 in vec2 barkUV;in vec3 base,P,N,sun;
 uniform vec3 eye;
 uniform int kind;
 uniform sampler2D woodMap,leavesMap,ivyMap;
 uniform bool revisionFive, readableLeaves, closeLeaves, fineLeafMap;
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
  if(kind!=2&&kind!=4&&dot(n,eye)<0.)n=-n;
  vec3 q=sun-vec3(0,0,.00065+invSize*(1.-max(dot(n,light),0.)));
  float s=0.;
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)s+=texture(shade,q+vec3(float(i),float(j),0.)*invSize*1.54);
  s/=9.;
  float d=max(0.,dot(n,light));
  float top=max(n.y,0.);
  float rim=pow(1.-max(0.,abs(dot(n,eye))),3.);
  vec3 back=normalize(vec3(.65,.46,-.69));
  float kick=max(0.,dot(n,back));
  vec3 c=base;
  float lightness=.48;
  if(kind==1||kind==7){
   if(kind==7)c*=pow(texture(woodMap,barkUV).rgb,vec3(1.46));
   vec2 uv=barkUV+vec2(.048*noise(barkUV*5.)+.018*noise(barkUV*13.),0.);
   float split=abs(noise(uv*vec2(41.,7.))-.49);
   float pore=noise(uv*vec2(190.,52.));
   float crack=smoothstep(.014,.096,split);
   float fleck=noise((P.xz+P.y*.33)*66.);
   float relief=.31+.57*crack+.24*pore+.18*fleck;
   c*=mix(relief,.96,smoothstep(.28,1.15,fwidth(uv.x)*46.));
   float moss=noise(P.xz*1.37+P.y*vec2(.61,.8))*.67+.23*noise(P.xy*7.2+P.z)+.19*fleck;
   c=mix(c,vec3(.092,.131,.026)*(.33+fleck),.75*smoothstep(.71,.96,moss+top*.2));
   c*=.61+.39*smoothstep(-.25,.46,P.y);
   lightness=.47;
  }
  if(kind==2){
   c*=pow(texture(leavesMap,barkUV).r,1.4);
   float high=smoothstep(2.,12.3,P.y);
   c=mix(c*vec3(.61,.86,1.06),c*vec3(1.0,.95,.86),high);
   float cluster=noise(P.xz*.57+P.y*.28);
   float vein=noise(P.xz*11.+P.y*4.3);
   c*=(.72+.31*cluster)*(.80+.34*vein);
   c=mix(c,c*vec3(1.24,1.03,.81),smoothstep(.41,.96,cluster)*high);
   lightness=.41+.12*high;
   d=.16+.79*d;
  }
  if(kind==2&&readableLeaves){
   // Read the leaf atlas in its own UV space; do not let world-space noise obscure the veins.
   float detail=texture(leavesMap,barkUV).r;
   vec2 stepUV=vec2(.00145,0.);
   float gu=texture(leavesMap,barkUV-stepUV).r-texture(leavesMap,barkUV+stepUV).r;
   float gv=texture(leavesMap,barkUV-stepUV.yx).r-texture(leavesMap,barkUV+stepUV.yx).r;
   float texRelief=clamp((.43*gu+.52*gv),-.16,.18);
   float veins=detail-textureLod(leavesMap,barkUV,4.8).r;
   float edgeClear=clamp(veins*(closeLeaves?2.75:1.30),-.25,.40);
   float texContrast=fineLeafMap?1.+edgeClear:1.;
   if(fineLeafMap){
    // The chart's four tiles share one real midrib coordinate. Keep veins legible
    // on a phone as they minify, instead of losing the narrow atlas marks to mipmaps.
    float tile=floor(barkUV.x*4.);
    vec2 leafUV=vec2((fract(barkUV.x*4.)*128.-63.5)/59.5,(barkUV.y*512.-4.)/247.);
    float t=clamp(leafUV.y,0.,1.);
    float u=leafUV.x+.013*sin(t*8.+tile)+.006*sin(t*20.+tile);
    float x=abs(u);
    float shaftW=mix(.014,.047,pow(1.-t,1.4));
    float aa=clamp(fwidth(x)*.69,.004,.060);
    float fade=smoothstep(.02,.13,t)*(1.-smoothstep(.86,1.,t));
    float shaft=(1.-smoothstep(shaftW,shaftW+aa,x))*fade;
    float flank=exp(-pow((x-shaftW-aa)/(.019+aa*.34),2.))*fade;
    float r=(t-.055-.243*x-.045*x*x-(u>0.? .009:0.))/(.082*(1.-.095*x));
    float row=clamp(floor(r+.5),1.,10.);
    float y=.055+row*.082+(u>0.? .009:0.)+.005*sin(tile+row);
    float line=t-(y+(.148+.095*(1.-y))*x+.045*x*x);
    float e=clamp(fwidth(line),.002,.028);
    float fork=exp(-pow(line/(.0066+e*.34),2.));
    float forkShadow=exp(-pow((line+.0105)/(.004+e*.42),2.));
    float sideMask=(1.-.52*x)*smoothstep(.014,.08,x)*(1.-smoothstep(.66,.97,x));
    float fineVisibility=1.-smoothstep(.016,.043,fwidth(t));
    texContrast*=1.+fineVisibility*(.43*shaft-.18*flank+sideMask*(.26*fork-.18*forkShadow));
    // Slightly raised midrib and a soft fold across the blade.
    float broad=noise(vec2(u*4.2,t*8.3)+tile*7.);
    float fibre=noise(vec2(u*17.,t*56.-x*29.)+tile*3.5);
    texContrast*=(.91+.15*smoothstep(-.65,.64,u))*(.86+.25*broad+.10*fibre);
   }
   float high=smoothstep(2.,12.3,P.y);
   c=base*mix(vec3(.97,1.03,.89),vec3(1.06,1.01,.88),high);
   c*=pow(mix(.18,detail,.82),2.18)*(1.+texRelief)*texContrast;
   // Soft front fill in shade, without changing the lighting of bark, roots or ground.
   lightness=closeLeaves?.89:.70;
   s=mix(closeLeaves?.46:.44,1.,s);
   d=.16+.60*max(0.,dot(n,light));
  }
  if(kind==8){
   float detail=texture(ivyMap,barkUV).r;
   float low=textureLod(ivyMap,barkUV,4.).r;
   c=base*vec3(.82,.89,1.02)*pow(detail,1.56);
   c*=1.+clamp((detail-low)*1.95,-.23,.34);
   lightness=.73;
   s=mix(.56,1.,s);
   d=.24+.55*max(0.,dot(n,light));
  }
  if(kind==5)lightness=.97;
  vec3 hemi=vec3(.74,.89,1.04)*lightness*(.69+.34*top);
  vec3 direct=vec3(1.23,1.025,.71)*s*d*1.39;
  vec3 bounce=vec3(.193,.089,.026)*max(0.,-n.y);
  vec3 outC=c*(hemi+direct+bounce+.30*kick);
  outC+=vec3(.115,.151,.139)*rim*kick*(kind==2?.51:.96);
  outC+=vec3(.98,.78,.37)*pow(max(0.,dot(n,normalize(light+eye))),20.)*s*(kind==2?.083:(kind==3&&revisionFive?.015:.055));
  if(kind==2||kind==4){
   float scatter=pow(max(0.,dot(eye,-light)),2.);
   float through=max(0.,-dot(normalize(cross(dFdx(P),dFdy(P))),light));
   outC+=c*vec3(1.39,1.12,.49)*(.16+.55*scatter)*(.21+.79*s)*(.24+.76*through);
   outC+=vec3(.053,.047,.006)*s*rim*through;
  }
  if(kind==3){
   vec2 slate=P.xz+P.y*vec2(.23,.82);
   float grain=noise(slate*58.)-.5;
   if(revisionFive)c*=.96+grain*.12;
   float band=noise(P.xy*vec2(4.,24.)+P.z*5.);
   float wet=1.-smoothstep(-.87,.34,P.y+.13*band);
   vec3 wn=normalize(n+vec3(grain*.137,band*.086,grain*.16));
   vec3 reflectDir=reflect(-eye,wn);
   float sky=smoothstep(-.13,.33,reflectDir.y);
   float gloss=pow(max(0.,dot(wn,normalize(light+eye))),45.);
   outC*=.79+.24*grain+.29*band;
   outC+=vec3(.156,.24,.29)*(.18+rim)*(.25+.75*wet)*sky;
   outC+=s*gloss*vec3(.59,.67,.61)*wet;
  }
  outC*=1.095;
  outC=outC*(1.16+.20*outC)/(1.+.55*outC);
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
  color=mix(color,vec3(.73,.71,.63)+glow*.206,pale);
  vec2 d=(st-floorInfo.xy)/floorInfo.zw;
  float z=dot(d,d);
  color*=1.-.78*exp(-z*1.97)-.11*exp(-z*6.5);
  vec2 floorXZ=vec2(dot(floorAxes.xy,d),dot(floorAxes.zw,d));
  vec3 sh=projectSun(vec3(floorXZ.x,-.025,floorXZ.y))*.5+.5;
  if(z<6.5 && all(greaterThan(sh,vec3(.016))) && all(lessThan(sh,vec3(.984)))){
   float direct=0.;
   for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)
    direct+=texture(shade,sh+vec3(vec2(float(i),float(j))*.0037,0.));
   color*=1.-.17*(1.-direct/9.)*(1.-smoothstep(.28,5.8,z))*smoothstep(.019,.168,min(min(sh.x,1.-sh.x),min(min(sh.y,1.-sh.y),min(sh.z,1.-sh.z))));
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
 function draw({az=0,el=.19,zoom=1,y=5.92,offset=0,dx=0,dy=0,hidden=[],pale=false,focus=null,close=false}={}){
  const w=canvas.width,h=canvas.height,visible=objects.filter(a=>!hidden.includes(a.name));
  gl.bindTexture(gl.TEXTURE_2D,tex);
  const paint=(p)=>{
   gl.useProgram(p.pr);
   for(const {id,vao,count,componentType} of visible){
    gl.bindVertexArray(vao);
    if(p===mesh)gl.uniform1i(p.u('kind'),id);
    gl.drawElements(gl.TRIANGLES,count,componentType,0)
   }
   gl.bindVertexArray(null)
  };
  const key='shadows'+hidden.join();
  if(key!==old){
   gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,res,res);
   gl.clear(gl.DEPTH_BUFFER_BIT);paint(depth);old=key;gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const {sin:S,cos:C}=Math;
  const k=zoom*Math.min(h/16.8,w/20.1);
  const sx=k/w,sy=k/h;
  gl.useProgram(bg.pr);
  gl.uniform4f(bg.u('floorInfo'),.5+dx,.5+offset+dy-(y+.015)*C(el)*sy,5.28*sx,(.23+5.28*Math.abs(S(el)))*sy);
  gl.uniform4f(bg.u('floorAxes'),5.28*C(az),-5.28*S(az),-5.28*S(az),-5.28*C(az));
  gl.uniform1i(bg.u('shade'),0);
  gl.uniform1f(bg.u('pale'),pale?1:0);gl.drawArrays(gl.TRIANGLES,0,3);
  gl.useProgram(mesh.pr);
  gl.uniform3f(mesh.u('right'),C(az),0,-S(az));
  gl.uniform3f(mesh.u('up'),-S(el)*S(az),C(el),-S(el)*C(az));
  gl.uniform3f(mesh.u('eye'),S(az)*C(el),S(el),C(az)*C(el));
  gl.uniform3f(mesh.u('target'),...(focus??[0,y,0]));
  gl.uniform4f(mesh.u('framing'),sx*2,sy*2,dx*2,(dy+offset)*2);
  gl.uniform1f(mesh.u('invSize'),1/res);gl.uniform1i(mesh.u('shade'),0);
  gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,bark);
  gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,foliage);
  gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,ivyTex);
  gl.activeTexture(gl.TEXTURE0);
  gl.uniform1i(mesh.u('ivyMap'),3);
  gl.uniform1i(mesh.u('woodMap'),1);gl.uniform1i(mesh.u('leavesMap'),2);
  gl.uniform1i(mesh.u('revisionFive'),version>=5?1:0);
  gl.uniform1i(mesh.u('readableLeaves'),version>=9?1:0);
  gl.uniform1i(mesh.u('closeLeaves'),close?1:0);
  gl.uniform1i(mesh.u('fineLeafMap'),fineLeafMap?1:0);
  paint(mesh);
 }
 draw.dispose=()=>{
  for(const {vao} of objects)gl.deleteVertexArray(vao);
  for(const b of buffers)gl.deleteBuffer(b);
  for(const p of [depth,bg,mesh])gl.deleteProgram(p.pr);
  gl.deleteFramebuffer(fb);
  for(const t of [tex,bark,foliage,ivyTex])gl.deleteTexture(t);
 };
 return draw;
}
