// Fallen branches in metres, linear vertex colours and soft directional shadows.
async function studio(canvas,bin){
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false});
 if(!gl)throw Error('Cần trình duyệt hỗ trợ WebGL 2.');
 const h=new DataView(bin),size=h.getUint32(12,true);
 if(h.getUint32(0,true)!==0x46546c67||h.getUint32(8,true)!==bin.byteLength)throw Error('Tệp GLB chưa tải đủ.');
 const g=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,20,size)));
 const suspended=false;
 const groundWidth=.76;
 // Decode embedded glTF maps without browser colour conversions. The
 // base colour sampler handles sRGB, while the normal map is linear.
 const maxTexture=gl.getParameter(gl.MAX_TEXTURE_SIZE);
 const images=await Promise.all(g.images.map((img,i)=>{
  const view=g.bufferViews[img.bufferView];
  const bytes=new Uint8Array(bin,28+size+view.byteOffset,view.byteLength);
  const opts={colorSpaceConversion:'none'};
  if(!i && g.extras.level===0 && maxTexture<2048){
   opts.resizeWidth=opts.resizeHeight=maxTexture;
   opts.resizeQuality='high';
  }
  return createImageBitmap(new Blob([bytes],{type:img.mimeType}),opts);
 }));
 const maps=images.map((im,i)=>{
  const map=gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D,map);
  gl.texImage2D(gl.TEXTURE_2D,0,i?gl.RGBA8:gl.SRGB8_ALPHA8,gl.RGBA,gl.UNSIGNED_BYTE,im);
  im.close();
  gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  const ext=gl.getExtension('EXT_texture_filter_anisotropic');
  if(ext)gl.texParameterf(gl.TEXTURE_2D,ext.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  return map;
 });
 // Accumulate contact shadows from the low vertices of the loose fragments.
 const foot=gl.createTexture();
 const side=768,mask=new Uint8Array(side*side);
 for(const loose of g.meshes){
  if(suspended)break;
  const attr=g.accessors[loose.primitives[0].attributes.POSITION];
  const xyz=new Float32Array(bin,28+size+g.bufferViews[attr.bufferView].byteOffset,3*attr.count);
  for(let i=0;i<xyz.length;i+=3){
   const x=(xyz[i]*.5+.5)*side,z=(xyz[i+2]*.5+.5)*side;
   if(xyz[i+1]>.11)continue;
   const r=6,amplitude=g.meshes.length>1?74*Math.exp(-xyz[i+1]*110):129*Math.exp(-xyz[i+1]*32);
   for(let a=Math.floor(x-r);a<=x+r;a++)for(let b=Math.floor(z-r);b<=z+r;b++){
    const v=Math.max(0,1-((a-x)**2+(b-z)**2)/(r*r));
    mask[a+b*side]=Math.max(mask[a+b*side],amplitude*v*v);
   }
  }
 }
 for(let pass=0;pass<2;pass++){
  const copy=mask.slice(),D=pass?side:1;
  for(let j=side*3;j<mask.length-side*3;j++)mask[j]=(copy[j-3*D]+3*copy[j-2*D]+5*copy[j-D]+6*copy[j]+5*copy[j+D]+3*copy[j+2*D]+copy[j+3*D])/24;
 }
 gl.bindTexture(gl.TEXTURE_2D,foot);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,side,side,0,gl.RED,gl.UNSIGNED_BYTE,mask);
 for(const k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);
 gl.generateMipmap(gl.TEXTURE_2D);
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
  if(p.attributes.TEXCOORD_0!=null){
   bind(p.attributes.TEXCOORD_0,3,2);bind(p.attributes.TANGENT,4,4);
  }
  const {componentType,count}=bind(p.indices,-1);
  return {vao,componentType,count,name:m.name,id:m.name==="Nuoc"?3:m.name==="Phien"?2:1}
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
  return vec3(dot(d,r),dot(d,cross(light,r)),-dot(d,light))*.76;
 }
 `;
 const depth=program(common+`layout(location=0) in vec3 position;
 layout(location=3) in vec2 uv;
 out vec2 st;
 void main(){st=uv;gl_Position=vec4(projectSun(position),1.);}`,`in vec2 st;
 uniform sampler2D mask;
 uniform int kind;
 void main(){if(kind!=3&&texture(mask,st).a<.50)discard;}`);
 const mesh=program(common+`
 layout(location=0) in vec3 position;
 layout(location=1) in vec3 normal;
 layout(location=2) in vec4 color;
 layout(location=3) in vec2 uv;
 layout(location=4) in vec4 tangent;
 out vec2 st;
 out vec4 T;
 out vec3 base,P,N,sun;
 uniform vec3 right,up,eye,target;
 uniform vec4 framing;
 void main(){
  st=uv;T=tangent;P=position;N=normal;base=color.rgb;sun=projectSun(P)*.5+.5;
  vec3 rel=P-target;
  vec2 xy=vec2(dot(rel,right),dot(rel,up))*framing.xy;
  gl_Position=vec4(xy+framing.zw,-dot(rel,eye)/2.4,1.);
 }`,common+`
 precision highp sampler2DShadow;
 uniform sampler2DShadow shade;
 in vec2 st;
 in vec4 T;
 uniform sampler2D stone,relief,finish;
 in vec3 base,P,N,sun;
 uniform vec3 eye;
 uniform int kind;
 uniform bool clay,wet;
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
  vec4 texel=texture(stone,st);if(kind!=3&&texel.a<.40)discard;vec3 n=normalize(N);
  if(dot(n,eye)<0.)n=-n;
  vec3 q=sun-vec3(0,0,.00024+invSize*(1.-max(dot(n,light),0.)));
  float s=0.;
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)s+=texture(shade,q+vec3(float(i),float(j),0.)*invSize*1.26);
  s/=9.;
  vec3 albedo=base;
  float rough=noise(P.xz*543.+P.y*493.)*.55+noise(P.xy*896.+P.z*713.)*.45;
  float polish=0., metal=0.;
  if(kind!=3 && !clay){
   metal=texture(finish,st).b;
   polish=1.-smoothstep(.19,.89,texture(finish,st).g);
   vec3 t=normalize(T.xyz-n*dot(n,T.xyz));
   vec3 b=cross(normalize(N),t)*T.w;
   vec3 local=texture(relief,st).rgb*2.-1.;
   n=normalize(mat3(t,b,n)*local);
   albedo*=texel.rgb;if(wet)polish=.89;
  }else albedo*=.73+.49*rough;
  if(clay){albedo=vec3(.35,.34,.31);n=faceforward(normalize(N),-eye,normalize(N));}
  float nd=dot(n,light);
  vec3 outC=albedo*(vec3(.47,.51,.56)+n.y*.15+s*vec3(1.16,1.07,.94)*max(0.,nd)+vec3(.42,.39,.31)*max(0.,dot(n,vec3(.37,.62,-.69))));
  if(kind==2&&!clay)outC+=albedo*vec3(.45,.34,.16)*s*max(0.,-nd);
  float h=max(0.,dot(n,normalize(light+eye)));
  outC+=vec3(.98,.99,1.)*(.012+.22*polish*polish)*s*pow(h,mix(19.,104.,polish))*(.68+.62*rough);
  outC+=vec3(.032,.037,.042)*polish*pow(1.-max(dot(n,eye),0.),3.)*max(.0,n.y+.35);
  outC=mix(outC,outC*.65+albedo*(.37+1.67*s*pow(h,43.)),metal);
  outC*=.79+.21*smoothstep(.0,.062,P.y);
  if(kind==3&&!clay){
   n=normalize(n+.041*vec3(noise(P.xz*56.)-.5,0.,noise(P.zx*41.)-.5));
   vec3 ray=reflect(-eye,n);
   vec2 uv=ray.xz*vec2(4.,5.)+P.xz*1.72+ray.y*vec2(1.,5.);
   float canopy=noise(uv)*.54+noise(uv*2.8)*.25+noise(uv*5.4)*.14+noise(uv*13.)*.07;
   vec3 reflection=mix(vec3(.065,.097,.038),vec3(.72,.86,1.),smoothstep(.454,.637,canopy));
   float fresnel=.047+.95*pow(1.-abs(dot(n,eye)),3.2);
   outC=base*(.34+.5*s)+reflection*fresnel*(.61+.64*s);
   outC+=vec3(.97,1.,1.)*pow(max(0.,dot(n,normalize(light+eye))),133.)*1.68*s;
  }
  outC*=1.15;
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
 uniform float pale,showChips;
 uniform sampler2D contact;
 out vec4 pixel;
 void main(){
  vec2 v=(st-vec2(.5,.53))*vec2(1.32,1.);
  float glow=1.-smoothstep(.03,.85,length(v));
  vec3 color=mix(vec3(.019,.049,.066),vec3(.20,.298,.287),glow);
  color+=vec3(.072,.067,.033)*max(0.,1.-length(st-vec2(.24,.89))*1.62);
  color=mix(color,vec3(.815,.806,.772)+glow*.13,pale);
  vec2 d=(st-floorInfo.xy)/floorInfo.zw;
  float z=dot(d,d);

  vec2 floorXZ=vec2(dot(floorAxes.xy,d),dot(floorAxes.zw,d));
  float dist=dot(floorXZ,floorXZ);
  color*=1.-.17*exp(-dist*4.);
  color*=1.-showChips*texture(contact,floorXZ*.5+.5).r;
  vec3 sh=projectSun(vec3(floorXZ.x,-.00002,floorXZ.y))*.5+.5;
  if(floorInfo.x> -10. && z<20. && all(greaterThan(sh,vec3(.016))) && all(lessThan(sh,vec3(.984)))){
   float direct=0.;
   for(int i=0;i<32;i++){
    float a=2.399963*float(i);
    vec2 offset=vec2(cos(a),sin(a))*(.0025*sqrt(float(i)));
    direct+=texture(shade,sh+vec3(offset,0.));
   }
   color*=1.-.20*(1.-direct/32.)*(1.-smoothstep(1.,28.,z))*smoothstep(.019,.168,min(min(sh.x,1.-sh.x),min(min(sh.y,1.-sh.y),min(sh.z,1.-sh.z))));
  }
  vec3 q=fract(gl_FragCoord.xyx*.1031);
  q+=dot(q,q.yzx+33.33);
  color+=(fract((q.x+q.y)*q.z)-.5)*.009;
  pixel=vec4(color,1.);
 }`);
 const res=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),1536);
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
   gl.useProgram(depth.pr);
   gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,maps[0]);gl.uniform1i(depth.u('mask'),1);gl.activeTexture(gl.TEXTURE0);
   gl.clear(gl.DEPTH_BUFFER_BIT);paint(depth);old=key;gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const {sin:S,cos:C}=Math;
  const k=zoom*Math.min(h/16.8,w/20.1);
  const sx=k/w,sy=k/h;
  gl.useProgram(bg.pr);
  gl.uniform4f(bg.u('floorInfo'),(el<0||suspended?-50:.5)+dx,.5+offset+dy-y*C(el)*sy,groundWidth*sx,groundWidth*Math.max(.002,Math.abs(S(el)))*sy);
  gl.uniform4f(bg.u('floorAxes'),groundWidth*C(az),-groundWidth*S(az),-groundWidth*S(az),-groundWidth*C(az));
  gl.uniform1i(bg.u('shade'),0);
  gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,foot);
  gl.uniform1i(bg.u('contact'),4);
  gl.uniform1f(bg.u('showChips'),hidden.includes('Chips')?0:1);
  gl.activeTexture(gl.TEXTURE0);
  gl.uniform1f(bg.u('pale'),pale?1:0);gl.drawArrays(gl.TRIANGLES,0,3);
  gl.useProgram(mesh.pr);
  gl.uniform3f(mesh.u('right'),C(az),0,-S(az));
  gl.uniform3f(mesh.u('up'),-S(el)*S(az),C(el),-S(el)*C(az));
  gl.uniform3f(mesh.u('eye'),S(az)*C(el),S(el),C(az)*C(el));
  gl.uniform3f(mesh.u('target'),0,y,0);
  gl.uniform4f(mesh.u('framing'),sx*2,sy*2,dx*2,(dy+offset)*2);
  gl.uniform1f(mesh.u('invSize'),1/res);gl.uniform1i(mesh.u('shade'),0);
  maps.forEach((map,i)=>{
   gl.activeTexture(gl.TEXTURE1+i);gl.bindTexture(gl.TEXTURE_2D,map);
   gl.uniform1i(mesh.u(['stone','relief','finish'][i]),1+i);
  });
  gl.activeTexture(gl.TEXTURE0);
  gl.uniform1i(mesh.u('wet'),0);gl.uniform1i(mesh.u('clay'),clay?1:0);
  paint(mesh);
 }
 draw.dispose=()=>{
  for(const {vao} of objects)gl.deleteVertexArray(vao);
  for(const b of buffers)gl.deleteBuffer(b);
  for(const shader of [depth,bg,mesh])gl.deleteProgram(shader.pr);
  gl.deleteFramebuffer(fb);
  maps.forEach(t=>gl.deleteTexture(t));
  gl.deleteTexture(foot);gl.deleteTexture(tex);
 };
 return draw;
}
