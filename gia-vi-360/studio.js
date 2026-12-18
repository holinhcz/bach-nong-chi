// Vườn gia vị · GLB with indexed geometry and linear vertex colours.
async function readGrain(bin){
 const size=new DataView(bin).getUint32(12,true);
 const g=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,20,size)));
 if(!g.images?.length)throw Error('texture');
 const v=g.bufferViews[g.images[0].bufferView];
 const bytes=new Uint8Array(bin,28+size+v.byteOffset,v.byteLength);
 // The grayscale grain is independent of the leaf cutout. Keep it even at alpha zero
 // so mip generation cannot mix black borders into distant leaflets.
 const blob=new Blob([bytes],{type:'image/png'});
 if(typeof createImageBitmap==='function'){
  try{return await createImageBitmap(blob,{premultiplyAlpha:'none',colorSpaceConversion:'none'})}
  catch{/* Try the image decoder below. */}
 }
 const url=URL.createObjectURL(blob);
 try{
  const image=new Image();
  await new Promise((ok,fail)=>{
   image.onload=ok;
   image.onerror=()=>fail(Error('texture'));
   image.src=url;
  });
  const c=document.createElement('canvas');
  const width=c.width=image.naturalWidth,height=c.height=image.naturalHeight;
  const ctx=c.getContext('2d');
  ctx.drawImage(image,0,0);
  const data=ctx.getImageData(0,0,width,height).data;
  // Canvas discards RGB at zero alpha. Restore the atlas' neutral grain.
  for(let i=0;i<data.length;i+=4)if(!data[i+3])data[i]=data[i+1]=data[i+2]=237;
  return {width,height,pixels:new Uint8Array(data.buffer)};
 }finally{URL.revokeObjectURL(url)}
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
 gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
 if(bitmap.pixels)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,bitmap.width,bitmap.height,0,gl.RGBA,gl.UNSIGNED_BYTE,bitmap.pixels);
 else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bitmap);
 if(gl.getError()!==gl.NO_ERROR){gl.deleteTexture(bark);throw Error('texture')}
 gl.generateMipmap(gl.TEXTURE_2D);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
 gl.activeTexture(gl.TEXTURE0);
 const span=g.extras.span;
 const groundWidth=Math.min(span*.48,Math.max(.11*span,g.extras.ground*1.27));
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
  return {vao,componentType,count,name:m.name,id:({Trunk:1,Veins:2,Leaves:2,Boughs:1,Twigs:6,Roots:1,Grass:4,Blossoms:5,Fruit:8,Litter:6})[m.name]}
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
  vec3 d=p-vec3(0,1,0)*${(g.extras.height*.47).toFixed(8)};
  return vec3(dot(d,r),dot(d,cross(light,r)),-dot(d,light))*${(1.18/span).toFixed(8)};
 }
 `;
 const depth=program(common+`layout(location=0) in vec3 position;
 layout(location=3) in vec2 tc;
 out vec2 t;
 void main(){t=tc;gl_Position=vec4(projectSun(position),1.);}`,`in vec2 t;
 uniform sampler2D surface;
 uniform int kind;
 void main(){if(kind==2 && texture(surface,t).a<.32)discard;}`);
 const mesh=program(common+`
 layout(location=0) in vec3 position;
 layout(location=1) in vec3 normal;
 layout(location=2) in vec4 color;
 layout(location=3) in vec2 grain;
 out vec2 uv;
 out vec3 base,P,N,sun;
 uniform vec3 right,up,eye,target;
 uniform vec4 framing;
 void main(){
  uv=grain;P=position;N=normal;base=color.rgb;sun=projectSun(P)*.5+.5;
  vec3 rel=P-target;
  vec2 xy=vec2(dot(rel,right),dot(rel,up))*framing.xy;
  gl_Position=vec4(xy+framing.zw,-dot(rel,eye)/${(span*2.4).toFixed(8)},1.);
 }`,common+`
 precision highp sampler2DShadow;
 uniform sampler2DShadow shade;
 uniform sampler2D surface;
 in vec2 uv;
 in vec3 base,P,N,sun;
 uniform vec3 eye;
 uniform int kind;
 uniform float invSize;
 uniform float water;
 out vec4 pixel;
 void main(){
  vec3 n=normalize(N);
  if(dot(n,eye)<0.)n=-n;
  float lambert=dot(n,light);
  vec3 q=sun-vec3(0,0,.00051+invSize*(1.-abs(lambert)));
  float s=0.;
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)s+=texture(shade,q+vec3(float(i),float(j),0.)*invSize*1.38);
  s/=9.;
  vec3 c=base*pow(texture(surface,uv).rgb,vec3(1.84));
  bool thin=kind==2||kind==5;
  float transmitted=thin?.53:0.;
  float d=max(lambert,-lambert*transmitted);
  vec3 ambient=vec3(.52,.61,.665)*(.91+.16*n.y);
  vec3 direct=vec3(1.19,1.047,.82)*s*(.10+1.11*max(d,0.));
  float rim=pow(max(0.,1.-abs(dot(n,eye))),3.);
  vec3 result=c*(ambient+direct+vec3(.14,.092,.036)*max(0.,-n.y));
  float sheen=max(dot(n,normalize(light+eye)),0.);
  result+=pow(sheen,kind==8?32.:21.)*s*(kind==8?.18:kind==2?${species==="la-lot"?".083":".048"}:.025);
  if(thin)result+=c*(rim*.16+.083+max(0.,-lambert)*s*vec3(.23,.16,.044));
  result*=1.08;
  result=result*(1.09+.21*result)/(1.+.49*result);
  vec3 paint=pow(max(vec3(0),result),vec3(.45455));
  if(water>.5&&P.y<0.){
   float deep=1.-exp(12.*P.y);
   paint=mix(paint,vec3(.136,.362,.342),.31+.54*deep);
   paint+=vec3(.091,.143,.12)*(1.-smoothstep(0.,.004,-P.y));
  }
  pixel=vec4(paint,1.);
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
 uniform float water;
 out vec4 pixel;
 void main(){
  vec2 v=(st-vec2(.5,.53))*vec2(1.32,1.);
  float glow=1.-smoothstep(.03,.85,length(v));
  vec3 color=mix(vec3(.019,.049,.066),vec3(.20,.298,.287),glow);
  color+=vec3(.072,.067,.033)*max(0.,1.-length(st-vec2(.24,.89))*1.62);
  color=mix(color,vec3(.73,.71,.63)+glow*.206,pale);
  vec2 d=(st-floorInfo.xy)/floorInfo.zw;
  float z=dot(d,d);
  color*=1.-.40*exp(-z*1.94)-.19*exp(-z*6.5);
  vec2 floorXZ=vec2(dot(floorAxes.xy,d),dot(floorAxes.zw,d));
  vec3 sh=projectSun(vec3(floorXZ.x,-.0002,floorXZ.y))*.5+.5;
  if(z<20. && all(greaterThan(sh,vec3(.016))) && all(lessThan(sh,vec3(.984)))){
   float direct=0.;
   for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)
    direct+=texture(shade,sh+vec3(vec2(float(i),float(j))*.00086,0.));
   color*=1.-.253*(1.-direct/9.)*(1.-smoothstep(1.,18.,z))*smoothstep(.019,.168,min(min(sh.x,1.-sh.x),min(min(sh.y,1.-sh.y),min(sh.z,1.-sh.z))));
  }
  if(water>.5){
   vec2 p=floorXZ*9.;
   float flow=sin(2.3*p.x+p.y)+.67*cos(3.*p.y+p.x)+cos(1.6*p.x-3.7*p.y);
   float swell=sin(p.y*17.+flow*2.)+sin(p.y*34.-flow+.46*p.x);
   float speck=pow(max(0.,cos(swell*2.6+flow)*cos(p.x*3.+p.y*7.)),12.);
   float trough=exp(-z*1.38);
   vec3 pool=mix(vec3(.081,.239,.23),vec3(.39,.575,.491),.19+.51*st.y+.052*flow+.032*swell);
   pool+=speck*vec3(.155,.174,.14)*(.48+.45*st.y);
   pool*=1.-.29*trough;
   color=pool*(.60+.56*color.g+.12*(1.-pale));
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
 function draw({az=0,el=.19,zoom=1,y=5.92,offset=0,dx=0,dy=0,hidden=[],ranges=null,pale=false,water=false}={}){
  const w=canvas.width,h=canvas.height,visible=objects.filter(a=>!hidden.includes(a.name)&&(!ranges||ranges[a.name]));
  gl.bindTexture(gl.TEXTURE_2D,tex);
  const paint=(p)=>{
   gl.useProgram(p.pr);
   for(const {id,vao,count,componentType,name} of visible){
    gl.bindVertexArray(vao);
    gl.uniform1i(p.u('kind'),id);
    {
     const bytes=componentType===gl.UNSIGNED_INT?4:componentType===gl.UNSIGNED_SHORT?2:1;
     for(const [first,total] of ranges?.[name]||[[0,count]])gl.drawElements(gl.TRIANGLES,total,componentType,first*bytes);
    }
   }
   gl.bindVertexArray(null)
  };
  const key='shadows'+hidden.join()+JSON.stringify(ranges);
  if(key!==old){
   gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,res,res);
   gl.useProgram(depth.pr);gl.uniform1i(depth.u("surface"),1);gl.clear(gl.DEPTH_BUFFER_BIT);paint(depth);old=key;gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const {sin:S,cos:C}=Math;
  const k=zoom*Math.min(h/16.8,w/20.1);
  const sx=k/w,sy=k/h;
  gl.useProgram(bg.pr);
  gl.uniform4f(bg.u('floorInfo'),.5+dx,.5+offset+dy-y*C(el)*sy,(ranges?0.000001:groundWidth*sx),(.0001+groundWidth*Math.abs(S(el)))*sy);
  gl.uniform4f(bg.u('floorAxes'),groundWidth*C(az),-groundWidth*S(az),-groundWidth*S(az),-groundWidth*C(az));
  gl.uniform1i(bg.u('shade'),0);
  gl.uniform1f(bg.u('water'),water?1:0);gl.uniform1f(bg.u('pale'),pale?1:0);gl.drawArrays(gl.TRIANGLES,0,3);
  gl.useProgram(mesh.pr);
  gl.uniform3f(mesh.u('right'),C(az),0,-S(az));
  gl.uniform3f(mesh.u('up'),-S(el)*S(az),C(el),-S(el)*C(az));
  gl.uniform3f(mesh.u('eye'),S(az)*C(el),S(el),C(az)*C(el));
  gl.uniform3f(mesh.u('target'),0,y,0);
  gl.uniform4f(mesh.u('framing'),sx*2,sy*2,dx*2,(dy+offset)*2);
  gl.uniform1f(mesh.u('water'),water?1:0);gl.uniform1f(mesh.u('invSize'),1/res);gl.uniform1i(mesh.u('shade'),0);gl.uniform1i(mesh.u('surface'),1);
  paint(mesh);
 }
 draw.dispose=()=>{
  for(const {vao} of objects)gl.deleteVertexArray(vao);
  for(const b of buffers)gl.deleteBuffer(b);
  for(const shader of [depth,bg,mesh])gl.deleteProgram(shader.pr);
  gl.deleteFramebuffer(fb);
  gl.deleteTexture(tex);gl.deleteTexture(bark);
 };
 return draw;
}
