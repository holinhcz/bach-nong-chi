// Orchard · GLB with indexed geometry and linear vertex colours.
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
  // Cap just the cut sockets in the optional branch-hidden view.
  const core=m.name==='Trunk'?g.extras?.coreIndices:0;
  const whole=gl.getParameter(gl.ELEMENT_ARRAY_BUFFER_BINDING);
  let pruned,shortCount;
  if(core && core<count){
   const view=g.bufferViews[g.accessors[p.indices].bufferView];
   const Type=componentType===gl.UNSIGNED_SHORT ? Uint16Array : Uint32Array;
   const a=new Type(bin,28+size+view.byteOffset,core),boundary=new Map();
   for(let i=0;i<core;i++){
    const u=a[i],v=a[i%3===2?i-2:i+1];
    if(!boundary.delete(v*65536+u))boundary.set(u*65536+v,[u,v]);
   }
   const next=new Map(boundary.values()),indices=Array.from(a);
   while(next.size){
    const root=next.keys().next().value;
    let i=next.get(root);next.delete(root);
    while(next.has(i)){
     const j=next.get(i);next.delete(i);
     if(j!==root)indices.push(root,j,i);
     i=j;
    }
   }
   pruned=gl.createBuffer();buffers.push(pruned);
   gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,pruned);
   gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Type(indices),gl.STATIC_DRAW);
   gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,whole);
   shortCount=indices.length;
  }
  return {vao,componentType,count,whole,pruned,shortCount,name:m.name,id:({Trunk:1,Props:6,Pads:9,Eyes:5,Leaves:2,Petioles:6,Boughs:1,Twigs:6,Roots:1,Grass:4,Blossoms:5,Fruit:8,Peduncle:6,Calyx:5,Litter:6})[m.name]}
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
  vec3 d=p-vec3(0,4,0);
  return vec3(dot(d,r),dot(d,cross(light,r)),-dot(d,light))*.113;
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
  gl_Position=vec4(xy+framing.zw,-dot(rel,eye)/26.,1.);
 }`,common+`
 precision highp sampler2DShadow;
 uniform sampler2DShadow shade;
 uniform sampler2D surface;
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
  if(kind==2 && texture(surface,uv).a<.32)discard;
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
  if(kind==1||kind==2||kind==7){
   float texel=texture(surface,uv).r;
   vec2 pitch=vec2(.0021,0.);
   float dx=texture(surface,uv-pitch).r-texture(surface,uv+pitch).r;
   float dy=texture(surface,uv-pitch.yx).r-texture(surface,uv+pitch.yx).r;
   c*=pow(texel,1.65)*clamp(1.+.48*dx+.31*dy,.63,1.31);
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
   c=mix(c,vec3(.064,.096,.029),smoothstep(.56,.79,tarnish+.102*damp)*(.23+.69*damp));
   c=mix(c,vec3(.47,.452,.37),smoothstep(.67,.85,1.-tarnish)*.51);
   c=mix(c,vec3(.172,.092,.046),.39*(1.-smoothstep(.022,.21,P.y+film*.045)));
   float fleck=noise(vec2(P.x+P.z*.67,P.y)*120.);
   float barkLine=texture(surface,uv,-.7).r;
   c*=bloom*(.88+.24*vein)*(.76+.43*fleck)*clamp(.43+.69*barkLine,.43,1.12);
   c=mix(c,vec3(.108,.146,.033),smoothstep(.56,.77,tarnish+.11*fleck)*damp*.53);
   c=mix(c,c*vec3(.53,.59,.44),smoothstep(.77,.97,film*.52+spots*.48));
   float barkFade=1.-smoothstep(.003,.019,length(fwidth(P)));
   float wrinkle=noise(vec2((P.x*.76+P.z*.56)*219.+film*4.,P.y*18.6));
   float crack=smoothstep(.63,.91,wrinkle)*barkFade*smoothstep(.19,1.1,P.y);
   c*=1.-.41*crack;
   float fiss=noise(vec2(P.y*10.9+film*3.,(P.x-.46*P.z)*107.+3.*wrinkle));
   c*=1.-.24*smoothstep(.64,.82,fiss)*barkFade;
   float microGroove=noise(P.xy*vec2(166.,21.)+P.z*106.+.61*sin(P.y*38.+P.x*11.));
   c*=1.-.34*smoothstep(.693,.896,microGroove)*(1.-smoothstep(.4,1.8,length(fwidth(P*137.))));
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
   float high=smoothstep(.65,5.,P.y);
   // Keep anatomy local to the three high-detail blade charts.
   if(${g.extras?.lod===2?'false':'true'}){
    float y=clamp((uv.y-.022)/.956,0.,1.);
    float t=clamp((y-.071)/.929,0.,1.);
    float k=floor(uv.x*6.);
    float x=(fract(uv.x*6.)-.5)/.419-.045*sin(5.*t+k)*sin(3.14159*t);
    float fade=1.-smoothstep(.06,.24,fwidth(x));
    float rib=(1.-smoothstep(.008,.059-.025*t,abs(x)))*fade;
    float slope=${g.extras.species.startsWith('vu-sua')?'12.':g.extras.species.startsWith('mang-cau')?'10.':'18.'}*t-abs(x)*(1.11+.54*t)-.29*x*x+.285*sin(t*8.+k)+sign(x)*.21;
    float lateral=(1.-smoothstep(.014,.108,abs(fract(slope+.5)-.5)))*fade;
    float mesh=smoothstep(.82,.985,noise(vec2(x*34.,t*96.+k)))*fade;
    float edge=smoothstep(.42,.95,abs(x))*fade;
    float cellVein=(1.-smoothstep(.03,.14,abs(fract(.43*slope+abs(x)*13.+.29*sin(36.*t+2.*x))-.5)))*fade;
    c*=1.-.089*edge+.065*mesh+.075*cellVein;
    n=normalize(n+.065*fade*vec3((lateral-rib)*sign(x),cellVein-.22,lateral*.6));
    float bronze=noise(vec2(t*19.+k,x*12.));
    c=mix(c,vec3(.244,.127,.021),.29*edge*smoothstep(.68,.87,bronze));
    c+=vec3(.029,.041,.011)*edge;
    c=mix(c,vec3(.47,.58,.128),.42*rib+.158*lateral*(1.-.56*abs(x)));
    c*=1.+.095*tanh(13.*x)*fade;
   }
   if(dot(n,eye)<0.){
    if(${g.extras.species.startsWith('vu-sua')?'true':'false'}){
     float silk=noise(P.xy*191.+P.z*166.);
     c=mix(c,vec3(.343,.161,.046)*(.64+.48*silk),.68);
    }else if(${g.extras.species.startsWith('mang-cau')?'true':'false'}){
     float dust=noise(P.xz*167.+P.y*173.);
     c=mix(c,vec3(.205,.305,.107)*(.86+.28*dust),.474);
    }else c=mix(c,vec3(.229,.344,.148),.32);
   }
   c=mix(c*vec3(.87,.95,.92),c*vec3(1.0,.95,.86),high);
   float cluster=noise(P.xz*.57+P.y*.28);
   float vein=noise(P.xz*11.+P.y*4.3);
   c*=(.88+.20*cluster)*(.94+.11*vein);
   c=mix(c,c*vec3(1.1,1.01,.9),smoothstep(.41,.96,cluster)*high);
   lightness=.42+.083*high;
   d=.16+.79*d;
  }
  if(kind==9){
   float marbling=noise(P.xz*14.+P.y*5.8)*.61+noise(P.xy*43.+P.z*17.)*.39;
   float pore=noise(P.xz*211.+P.y*51.);
   c*=.831+.333*marbling+.099*pore;
   float fleck=smoothstep(.73,.921,pore)*smoothstep(.51,.82,marbling);
   c=mix(c,vec3(.384,.267,.111),.47*fleck);
   c=mix(c,vec3(.27,.183,.052),smoothstep(.746,.935,marbling)*.59);
   c+=vec3(.024,.04,.002)*smoothstep(.48,.79,marbling);
   lightness=.54;
  }
  if(kind==8){
   // Object-space rind detail, weighted by surface orientation to avoid streaks.
   vec3 w=pow(abs(n),vec3(3.));w/=max(.0001,w.x+w.y+w.z);
   float freq=${g.extras.species.startsWith('vu-sua')?'1185.':g.extras.species.startsWith('sa-po-che')?'1284.':'676.'};
   vec3 cell=P*freq;
   cell=mat3(.8,-.36,.48,.0,.8,.6,-.6,-.48,.64)*cell;
   cell+=.17*sin(cell.zxy*2.3+cell.yzx);
   float grain=dot(w,vec3(noise(cell.zy),noise(cell.xz),noise(cell.xy)));
   float broad=noise(P.xy*39.+P.z*18.)*.58+noise(P.zy*21.+P.x*9.)*.42;
   float mask=1.-smoothstep(.37,1.36,length(fwidth(cell)));
   float pores=(smoothstep(.64,.89,grain)-.06)*mask;
   float russet=smoothstep(.61,.82,broad)*smoothstep(.53,.82,grain)*mask;
   c=mix(c,vec3(.254,.126,.028),russet*.21);
   c*=.943+.153*broad;
   vec3 micro=vec3(noise(cell.yz),noise(cell.zx+31.),noise(cell.yx+8.))-.5;
   if(${g.extras.species.startsWith('sa-po-che')?'true':'false'}){
    vec3 pit=P*672.;
    pit+=.32*sin(pit.zxy*2.11+pit.yzx);
    vec3 eq=vec3(noise(pit.zy),noise(pit.xz),noise(pit.xy));
    float bump=dot(w,eq);
    float closeUp=1.-smoothstep(.35,1.31,length(fwidth(pit)));
    n=normalize(n+(.29*(eq-.5)+.19*micro)*closeUp);
    c*=1.+(.39*(bump-.54)+.18*(grain-.5))*closeUp;
    c=mix(c,vec3(.48,.315,.137),.48*dot(w,smoothstep(vec3(.768),vec3(.913),eq))*closeUp);
   }else if(${g.extras.species.startsWith('mang-cau')?'true':'false'}){
    c*=.981+.072*broad;
    c+=vec3(.082,.118,.012)*pores;
    n=normalize(n+micro*.149*mask);
   }else{
    n=normalize(n+.103*micro*mask);
    c*=.95+.125*grain; c+=vec3(.067,.064,.028)*pores;
   }
   d=max(0.,dot(n,light));
  }
  if(kind==5){lightness=.64; d=.21+.69*d;}
  vec3 hemi=vec3(.74,.89,1.04)*lightness*(.69+.34*top);
  vec3 direct=vec3(1.23,1.025,.71)*s*d*1.39;
  vec3 bounce=vec3(.193,.089,.026)*max(0.,-n.y);
  vec3 outC=c*(hemi+direct+bounce+.30*kick);
  outC+=vec3(.115,.151,.139)*rim*kick*(kind==2?.51:.96);
  outC+=vec3(.98,.78,.37)*pow(max(0.,dot(n,normalize(light+eye))),20.)*s*(kind==2?.037:.055);
  if(kind==2||kind==4){
   float scatter=pow(max(0.,dot(eye,-light)),2.);
   float through=max(0.,-dot(normalize(cross(dFdx(P),dFdy(P))),light));
   outC+=c*vec3(1.39,1.12,.49)*(.22+.59*scatter)*(.21+.79*s)*(.24+.76*through);
   outC+=vec3(.053,.047,.006)*s*rim*through;
  }
  if(kind==2){
   float sheen=pow(max(0.,dot(n,normalize(eye+light))),34.);
   outC+=s*sheen*vec3(.083,.094,.067);
  }
  if(kind==8){
   float wax=pow(max(dot(n,normalize(eye+light)),0.),31.);
   outC+=c*(.184+.048*s);
   outC+=vec3(1.,.95,.78)*wax*${g.extras.species.startsWith('vu-sua')?'.245':g.extras.species.startsWith('mang-cau')?'.083':'.009'}*s;
   outC+=vec3(.86,.43,.29)*.017*rim;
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
  vec3 sh=projectSun(vec3(floorXZ.x,-.005,floorXZ.y))*.5+.5;
  if(z<20. && all(greaterThan(sh,vec3(.016))) && all(lessThan(sh,vec3(.984)))){
   float direct=0.;
   for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)
    direct+=texture(shade,sh+vec3(vec2(float(i),float(j))*.00086,0.));
   color*=1.-.253*(1.-direct/9.)*(1.-smoothstep(1.,18.,z))*smoothstep(.019,.168,min(min(sh.x,1.-sh.x),min(min(sh.y,1.-sh.y),min(sh.z,1.-sh.z))));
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
 function draw({az=0,el=.19,zoom=1,y=5.92,offset=0,dx=0,dy=0,hidden=[],pale=false}={}){
  const w=canvas.width,h=canvas.height,visible=objects.filter(a=>!hidden.includes(a.name));
  gl.bindTexture(gl.TEXTURE_2D,tex);
  const paint=(p)=>{
   gl.useProgram(p.pr);
   for(const {id,vao,count,componentType,whole,pruned,shortCount} of visible){
    gl.bindVertexArray(vao);
    gl.uniform1i(p.u('kind'),id);
    const cut=pruned&&hidden.includes("Twigs");
    if(pruned)gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,cut?pruned:whole);
    gl.drawElements(gl.TRIANGLES,cut?shortCount:count,componentType,0)
   }
   gl.bindVertexArray(null)
  };
  const key='shadows'+hidden.join();
  if(key!==old){
   gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,res,res);
   gl.useProgram(depth.pr);gl.uniform1i(depth.u("surface"),1);gl.clear(gl.DEPTH_BUFFER_BIT);paint(depth);old=key;gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const {sin:S,cos:C}=Math;
  const k=zoom*Math.min(h/16.8,w/20.1);
  const sx=k/w,sy=k/h;
  gl.useProgram(bg.pr);
  gl.uniform4f(bg.u('floorInfo'),.5+dx,.5+offset+dy-y*C(el)*sy,groundWidth*sx,(.002+groundWidth*Math.abs(S(el)))*sy);
  gl.uniform4f(bg.u('floorAxes'),groundWidth*C(az),-groundWidth*S(az),-groundWidth*S(az),-groundWidth*C(az));
  gl.uniform1i(bg.u('shade'),0);
  gl.uniform1f(bg.u('pale'),pale?1:0);gl.drawArrays(gl.TRIANGLES,0,3);
  gl.useProgram(mesh.pr);
  gl.uniform3f(mesh.u('right'),C(az),0,-S(az));
  gl.uniform3f(mesh.u('up'),-S(el)*S(az),C(el),-S(el)*C(az));
  gl.uniform3f(mesh.u('eye'),S(az)*C(el),S(el),C(az)*C(el));
  gl.uniform3f(mesh.u('target'),0,y,0);
  gl.uniform4f(mesh.u('framing'),sx*2,sy*2,dx*2,(dy+offset)*2);
  gl.uniform1f(mesh.u('invSize'),1/res);gl.uniform1i(mesh.u('shade'),0);gl.uniform1i(mesh.u('surface'),1);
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
