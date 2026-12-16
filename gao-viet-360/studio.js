// Bombax ceiba · GLB with indexed geometry and linear vertex colours.
async function readGrain(bin){
 const size=new DataView(bin).getUint32(12,true);
 const g=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,20,size)));
 if(!g.images)return null;
 const images=await Promise.all(g.images.slice(0,2).map(async image=>{
  const v=g.bufferViews[image.bufferView];
  const bytes=new Uint8Array(bin,28+size+v.byteOffset,v.byteLength);
  try{return await createImageBitmap(new Blob([bytes],{type:image.mimeType||'image/png'}),{premultiplyAlpha:'none'})}
  catch{return null}
 }));
 if(g.images[1]&&!images[1])throw Error('Chưa đọc được vân lá.');
 return {bark:images[0],leaf:images[1],close:()=>images.forEach(im=>im?.close())};
}
function studio(canvas,bin,bitmap){
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false});
 if(!gl)throw Error('Cần trình duyệt hỗ trợ WebGL 2.');
 const h=new DataView(bin),size=h.getUint32(12,true);
 if(h.getUint32(0,true)!==0x46546c67||h.getUint32(8,true)!==bin.byteLength)throw Error('Tệp GLB chưa tải đủ.');
 const g=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,20,size)));
 const bark=gl.createTexture();
 gl.activeTexture(gl.TEXTURE1);
 gl.bindTexture(gl.TEXTURE_2D,bark);
 if(bitmap?.bark)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bitmap.bark);
 else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([232,232,232,255]));
 gl.generateMipmap(gl.TEXTURE_2D);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
 const leaf=gl.createTexture();
 gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,leaf);
 if(bitmap?.leaf)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bitmap.leaf);
 else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([255,255,255,255]));
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
 gl.generateMipmap(gl.TEXTURE_2D);
 gl.activeTexture(gl.TEXTURE0);
 const stem=g.meshes.find(m=>m.name==='Trunk');
 const groundWidth=stem ? Math.max(.75,Math.min(3.65,g.accessors[stem.primitives[0].attributes.POSITION].max[1]*.22)) : 2.74;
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
  if(p.attributes.TEXCOORD_0!==undefined)bind(p.attributes.TEXCOORD_0,3,2);bind(p.attributes.POSITION,0,3);bind(p.attributes.NORMAL,1,3);bind(p.attributes.COLOR_0,2,4);
  const {componentType,count}=bind(p.indices,-1);
  return {vao,componentType,count,name:m.name,id:({Trunk:1,Leaves:2,Petioles:6,Boughs:1,Prickles:6,Twigs:6,Grass:4,Flowers:8,Petals:9,Stamens:5,Buds:8,Roots:1,Litter:8})[m.name]}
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
  vec3 d=p-vec3(0,7,0);
  return vec3(dot(d,r),dot(d,cross(light,r)),-dot(d,light))*.061;
 }
 `;
 const windShader=`
 uniform float breeze;
 vec3 sway(vec3 p){
  if(breeze==0.)return p;
  // Keep the same deformation across the crown, including petioles and petals.
  float h=p.y-1., flex=smoothstep(.45,1.85,p.y);
  float a=.0061*sin(1.53*breeze)+.0024*sin(3.28*breeze);
  float b=.0034*sin(1.11*breeze)+.0015*sin(2.62*breeze);
  float roll=.0027*sin(2.03*breeze);
  return p+flex*vec3(a*h-p.z*roll,-.7*(p.x*a+p.z*b),b*h+p.x*roll);
 }
 `;
 const depth=program(common+windShader+`layout(location=0) in vec3 position;
 layout(location=3) in vec2 grain;
 out vec2 uv;
 void main(){uv=grain;gl_Position=vec4(projectSun(sway(position)),1.);}`,`in vec2 uv;
 uniform sampler2D leafDetail;
 uniform int clipped;
 void main(){if(clipped==1 && texture(leafDetail,uv).a<.32)discard;}`);
 const mesh=program(common+windShader+`
 layout(location=0) in vec3 position;
 layout(location=1) in vec3 normal;
 layout(location=2) in vec4 color;
 layout(location=3) in vec2 grain;
 out vec2 uv;
 out vec3 base,P,N,sun;
 uniform vec3 right,up,eye,target;
 uniform vec4 framing;
 void main(){
  uv=grain;P=sway(position);N=normal;base=color.rgb;sun=projectSun(P)*.5+.5;
  vec3 rel=P-target;
  vec2 xy=vec2(dot(rel,right),dot(rel,up))*framing.xy;
  gl_Position=vec4(xy+framing.zw,-dot(rel,eye)/26.,1.);
 }`,common+`
 precision highp sampler2DShadow;
 uniform sampler2DShadow shade;
 uniform sampler2D surface, leafDetail;
 uniform int detailedLeaves;
 uniform int clipped;
 in vec2 uv;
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
  if((kind==11||kind==1||kind==4)&&P.y<-.008) discard;
  if(clipped==1 && texture(leafDetail,uv).a<.32)discard;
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
   float texel=texture(surface,uv).r;
   c*=pow(texel,1.9);
   if(kind==7){
    float fibre=noise(uv*vec2(338.,15.));
    c*=.85+.39*fibre;
    lightness=.59;
   }
  }
  if(kind==1){
   vec2 q=vec2(P.x*.81+P.z*.55,P.y);
   float vein=noise(q*vec2(166.,5.4));
   float film=noise(P.xz*23.+vec2(.85,1.47)*P.y);
   float spots=noise(P.xz*44.+P.y*21.);
   float bloom=.82+.19*film+.13*vein;
   float patina=smoothstep(.54,.82,film*.42+spots*.21+.37*noise(P.xz*8.+P.y*2.1));
   c=mix(c,vec3(.38,.344,.21),patina*.32);
   c*=.81+.19*smoothstep(0.,.55,P.y);
   float tarnish=noise(P.xz*7.3+P.y*5.1)*.56+film*.24+spots*.2;
   float damp=1.-smoothstep(.05,1.09,P.y+.17*film);
   c=mix(c,vec3(.064,.096,.029),smoothstep(.56,.79,tarnish+.102*damp)*(.27+.58*damp));
   c=mix(c,vec3(.47,.452,.37),smoothstep(.67,.85,1.-tarnish)*.51);
   c=mix(c,vec3(.172,.092,.046),.73*(1.-smoothstep(.055,.262,P.y+film*.045)));
   c*=bloom;
   c=mix(c,c*vec3(.53,.59,.44),smoothstep(.77,.97,film*.52+spots*.48));
   lightness=.55;
  }
  if(kind==6||kind==12){
   lightness=.58;
   float f=noise(P.xz*132.+P.y*.82);
   c*=.91+.17*f;
  }
  if(kind==11){
   c*=.48+.52*smoothstep(-.02,.116,P.y);
   c*=.86+.26*noise(P.xz*86.+P.y*31.);
   lightness=.5;
  }
  if(kind==2){
   float high=smoothstep(2.,14.,P.y);
   c=mix(c*vec3(.87,.95,.92),c*vec3(1.0,.95,.86),high);
   float cluster=noise(P.xz*.57+P.y*.28);
   float vein=noise(P.xz*11.+P.y*4.3);
   if(detailedLeaves==1){
    // Same colour atlas as the near GLB. Convert its sRGB multiplier before lighting.
    c*=pow(texture(leafDetail,uv).rgb,vec3(2.2))*(.92+.11*cluster);
   }else c*=(.72+.31*cluster)*(.80+.34*vein);
   c=mix(c,c*vec3(1.1,1.01,.9),smoothstep(.41,.96,cluster)*high);
   if(!gl_FrontFacing)c=mix(c*vec3(1.06,1.05,1.14),vec3(.206,.274,.122),.19);
   lightness=.447+.068*high;
   d=.16+.79*d;
  }
  if(kind==9 && clipped==0){
   float x=uv.x-.5;
   float rib=abs(x-.017*sin(uv.y*5.));
   float fan=x*31.+.43*sin(uv.y*6.+x*5.)+noise(uv*vec2(17.,4.))*.42;
   float silk=sin(fan*3.14)*.036+sin(37.*x+uv.y*3.)*.055;
   float grain=noise(uv*vec2(127.,33.));
   if(uv.y>0.)c*=1.+silk+.083*grain+.149*exp(-rib*49.);
   lightness=.61;d=.19+.685*d;
  }
  if(kind==9 && clipped==1){
   lightness=.625; d=.18+.696*d;
   c*=pow(texture(leafDetail,uv).rgb,vec3(2.2))*1.19;
  }
  if(kind==5)lightness=.85;
  vec3 hemi=vec3(.74,.89,1.04)*lightness*(.69+.34*top);
  vec3 direct=vec3(1.23,1.025,.71)*s*d*1.39;
  vec3 bounce=vec3(.193,.089,.026)*max(0.,-n.y);
  vec3 outC=c*(hemi+direct+bounce+.30*kick);
  outC+=vec3(.115,.151,.139)*rim*kick*(kind==2?.51:.96);
  outC+=vec3(.98,.78,.37)*pow(max(0.,dot(n,normalize(light+eye))),20.)*s*(kind==2?.083:.055);
  if(kind==2||kind==4){
   float scatter=pow(max(0.,dot(eye,-light)),2.);
   float through=max(0.,-dot(normalize(cross(dFdx(P),dFdy(P))),light));
   outC+=c*vec3(1.39,1.12,.49)*(.16+.55*scatter)*(.21+.79*s)*(.24+.76*through);
   outC+=vec3(.053,.047,.006)*s*rim*through;
  }
  if(kind==9)outC+=c*vec3(.15,.106,.075)+vec3(.046,.017,.006)*rim;
  if(kind==8){
   outC+=c*(.21+.18*s);
   outC+=vec3(.69,.32,.071)*.052*rim;
  }
  if(kind==3){
   vec2 slate=P.xz+P.y*vec2(.23,.82);
   float grain=noise(slate*58.)-.5;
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
  if(kind==1){
   outC+=vec3(.057,.065,.046)*pow(max(0.,dot(n,normalize(light+eye))),8.)*(.28+.72*s);
   outC+=vec3(.021,.031,.015)*kick;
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
  color*=1.-.48*exp(-z*1.94)-.19*exp(-z*6.5);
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
 function draw({az=0,el=.19,zoom=1,y=5.92,offset=0,dx=0,dy=0,hidden=[],breeze=0,pale=false}={}){
  const w=canvas.width,h=canvas.height,visible=objects.filter(a=>!hidden.includes(a.name));
  gl.bindTexture(gl.TEXTURE_2D,tex);
  const paint=(p)=>{
   gl.useProgram(p.pr);gl.uniform1f(p.u("breeze"),breeze);
   gl.uniform1i(p.u('leafDetail'),2);
   for(const {id,vao,count,componentType} of visible){
    gl.bindVertexArray(vao);
    gl.uniform1i(p.u('clipped'),g.extras.lod>0&&(id===2||id===9)?1:0);
    if(p===mesh)gl.uniform1i(p.u('kind'),id);
    gl.drawElements(gl.TRIANGLES,count,componentType,0)
   }
   gl.bindVertexArray(null)
  };
  const key='shadows'+breeze+'_'+hidden.join();
  if(key!==old){
   gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,res,res);
   gl.clear(gl.DEPTH_BUFFER_BIT);paint(depth);old=key;gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const {sin:S,cos:C}=Math;
  const k=zoom*Math.min(h/16.8,w/20.1);
  const sx=k/w,sy=k/h;
  gl.useProgram(bg.pr);
  gl.uniform4f(bg.u('floorInfo'),(el<0?-50:.5)+dx,.5+offset+dy-(y+.015)*C(el)*sy,groundWidth*sx,(.045+groundWidth*Math.abs(S(el)))*sy);
  gl.uniform4f(bg.u('floorAxes'),groundWidth*C(az),-groundWidth*S(az),-groundWidth*S(az),-groundWidth*C(az));
  gl.uniform1i(bg.u('shade'),0);
  gl.uniform1f(bg.u('pale'),pale?1:0);gl.drawArrays(gl.TRIANGLES,0,3);
  gl.useProgram(mesh.pr);
  gl.uniform3f(mesh.u('right'),C(az),0,-S(az));
  gl.uniform3f(mesh.u('up'),-S(el)*S(az),C(el),-S(el)*C(az));
  gl.uniform3f(mesh.u('eye'),S(az)*C(el),S(el),C(az)*C(el));
  gl.uniform3f(mesh.u('target'),0,y,0);
  gl.uniform4f(mesh.u('framing'),sx*2,sy*2,dx*2,(dy+offset)*2);
  gl.uniform1f(mesh.u('invSize'),1/res);gl.uniform1i(mesh.u('shade'),0);gl.uniform1i(mesh.u('surface'),1);gl.uniform1i(mesh.u('leafDetail'),2);gl.uniform1i(mesh.u('detailedLeaves'),bitmap?.leaf?1:0);
  paint(mesh);
 }
 draw.dispose=()=>{
  for(const {vao} of objects)gl.deleteVertexArray(vao);
  for(const b of buffers)gl.deleteBuffer(b);
  for(const shader of [depth,bg,mesh])gl.deleteProgram(shader.pr);
  gl.deleteFramebuffer(fb);
  gl.deleteTexture(tex);gl.deleteTexture(bark);gl.deleteTexture(leaf);
 };
 return draw;
}
