// Bứa rừng · GLB with indexed geometry and linear vertex colours.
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
function studio(canvas,bin,bitmap,grove=null){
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
 const groundWidth=grove?32:stem ? Math.max(.75,Math.min(7.6,g.accessors[stem.primitives[0].attributes.POSITION].max[1]*.21)) : 2.74;
 const buffers=[];
 const objects=(grove||[{bin}]).flatMap(({bin,instances})=>{
  const size=new DataView(bin).getUint32(12,true);
  const g=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,20,size)));
  return g.meshes.map((m,index)=>{
  const instancesHere=instances||[[0,0,0,1,1,0,1,0]];
  const parts=g.nodes.filter(node=>node.mesh===index);
  const placements=instancesHere.flatMap(([x,y,z,scale,c,s,tone,hue])=>parts.map(node=>{
    const [a,b,d]=node.translation||[0,0,0];
    const [,r,,w]=node.rotation||[0,0,0,1];
    const u=1-2*r*r,v=-2*r*w;
    return [x+scale*(c*a-s*d),y+scale*b,z+scale*(s*a+c*d),scale*(node.scale?.[0]||1),c*u-s*v,c*v+s*u,tone,hue];
  }));
  const transforms=gl.createBuffer();buffers.push(transforms);
  gl.bindBuffer(gl.ARRAY_BUFFER,transforms);
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(placements.flat()),gl.STATIC_DRAW);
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
  {
   gl.bindBuffer(gl.ARRAY_BUFFER,transforms);
   for(let j=0;j<2;j++){
    gl.enableVertexAttribArray(4+j);
    gl.vertexAttribPointer(4+j,4,gl.FLOAT,false,32,j*16);
    gl.vertexAttribDivisor(4+j,1)
   }
  }
  const study=m.name==='CrownAxis';
  const leafPart=study||m.name==='CrownBlade'||m.name==='CrownBud';
  const crown=leafPart||m.name.startsWith('Foliage')||m.name==='Bridge';
  return {study,leafPart,hero:m.name==="Detail"||m.name==="ShowLeaf"||m.name==="ShowStalk"||m.name==="Specimen",copies:placements.length,vao,componentType,count,name:crown?"Leaves":m.extras?.botany?"Blossoms":m.name,id:crown?(study||m.name==="CrownBud"?6:15):m.extras?.botany?5:({Trunk:1,Leaves:2,Cut:14,Blade:13,ShowLeaf:13,ShowStalk:6,Petiole:7,Boughs:1,Twigs:6,Roots:1,Litter:2,Specimen:5,Cluster:5,Detail:5})[m.name]}
 });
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
  return vec3(dot(d,r),dot(d,cross(light,r)),-dot(d,light))*${grove?'.012':'.11'};
 }
 `;
 const transform=`
 uniform bool isolate;
 layout(location=4) in vec4 place;
 layout(location=5) in vec4 spin;
 vec3 rot(vec3 p){if(isolate)return p;return vec3(p.x*spin.x-p.z*spin.y,p.y,p.z*spin.x+p.x*spin.y);}
 vec3 inst(vec3 p){if(isolate)return p;return rot(p)*place.w+place.xyz;}
 `;
 const windShader=`
 uniform float breeze;
 vec3 sway(vec3 p){
  if(breeze==0.)return p;
  // Keep the same deformation across the crown, including petioles and petals.
  float h=p.y-1., flex=smoothstep(.6,6.6,p.y);
  float a=.0061*sin(1.24*breeze)+.0024*sin(3.28*breeze);
  float b=.0034*sin(1.11*breeze)+.0015*sin(2.62*breeze);
  float roll=.0027*sin(2.03*breeze);
  return p+flex*vec3(a*h-p.z*roll,-.7*(p.x*a+p.z*b),b*h+p.x*roll);
 }
 `;
 const depth=program(common+windShader+transform+`layout(location=0) in vec3 position;
 layout(location=3) in vec2 tc;
 out vec2 t;
 void main(){t=tc;gl_Position=vec4(projectSun(sway(inst(position))),1.);}`,`in vec2 t;
 uniform sampler2D surface;
 uniform int kind;
 void main(){if((kind==2||kind==9) && texture(surface,t).a<.32)discard;}`);
 const mesh=program(common+windShader+transform+`
 layout(location=0) in vec3 position;
 layout(location=1) in vec3 normal;
 layout(location=2) in vec4 color;
 layout(location=3) in vec2 grain;
 out vec2 uv;
 out vec3 base,P,N,sun;
 uniform vec3 right,up,eye,target;
 uniform vec4 framing;
 void main(){
  uv=grain;P=inst(position);N=rot(normal);base=color.rgb*spin.z*vec3(1.+spin.w,.993,1.-spin.w*.87);P=sway(P);sun=projectSun(P)*.5+.5;
  vec3 rel=P-target;
  vec2 xy=vec2(dot(rel,right),dot(rel,up))*framing.xy;
  gl_Position=vec4(xy+framing.zw,-dot(rel,eye)/${grove?'280.':'63.'},1.);
 }`,common+`
 precision highp sampler2DShadow;
 uniform sampler2DShadow shade;
 uniform sampler2D surface;
 in vec2 uv;
 in vec3 base,P,N,sun;
 uniform vec3 eye;
 uniform vec4 sectionCenter;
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
  if(sectionCenter.w>0. && distance(P,sectionCenter.xyz)>sectionCenter.w)discard;
  if((kind==11||kind==1||kind==4||kind==3)&&P.y<-.008) discard;
  if((kind==2||kind==9) && texture(surface,uv).a<.32)discard;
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
   vec3 tex=texture(surface,uv).rgb; float texel=tex.r; if(kind==1)c*=mix(vec3(1.),tex/max(tex.r,.26),.65);
   vec2 pitch=vec2(1./float(textureSize(surface,0).x),0.);
   float dx=texture(surface,uv-pitch).r-texture(surface,uv+pitch).r;
   float dy=texture(surface,uv-pitch.yx).r-texture(surface,uv+pitch.yx).r;
   if(kind==2){
    float rib=smoothstep(.94,1.,texel);
    c*=mix(vec3(1.),vec3(1.22,1.09,.95),rib);
    float line=abs(fract(uv.x)-.5);
    c*=1.+.13*(1.-smoothstep(.01,.046,line));
    float speck=noise(P.xz*325.+P.y*219.);
    float freckle=smoothstep(.775,.864,speck)*smoothstep(.74,.965,uv.y);
    c=mix(c,vec3(.19,.073,.023),freckle*.72);
   }
   c*=pow(texel,1.65)*clamp(1.+.276*dx+.235*dy,.63,1.31);
   if(kind==7){
    float fibre=noise(uv*vec2(338.,15.));
    c*=.85+.39*fibre;
    lightness=.59;
   }
  }
  if(kind==1){
   vec2 q=vec2(P.x*.81+P.z*.55,P.y);
   float vein=noise(q*vec2(108.,14.4));
   float film=noise(P.xz*23.+vec2(.85,1.47)*P.y);
   float spots=noise(P.xz*44.+P.y*21.);
   float bloom=.82+.19*film+.13*vein;
   float patina=smoothstep(.54,.82,film*.42+spots*.21+.37*noise(P.xz*8.+P.y*2.1));
   c=mix(c,vec3(.38,.344,.21),patina*.32);
   c*=.81+.19*smoothstep(0.,.55,P.y);
   float tarnish=noise(P.xz*7.3+P.y*5.1)*.56+film*.24+spots*.2;
   float damp=1.-smoothstep(.05,1.28,P.y+.27*film-.39*noise(P.xz*2.+P.y));
   c=mix(c,vec3(.071,.116,.038),smoothstep(.49,.82,tarnish+.13*damp)*(.15+.6*damp));
   float furrow=noise(vec2((P.x+.73*P.z)*14.+film*.48,P.y*4.41));
   float peel=smoothstep(.79,.96,furrow+.11*spots);
   float layer=noise(vec2(P.x+P.z*.87,P.y*.47)*8.+.37*film)+vein*.12+.17*spots;
   c=mix(c,vec3(.69,.57,.404),.14*smoothstep(.59,.88,layer));
   c*=1.-.22*(1.-smoothstep(.006,.034,abs(layer-.705)));
   c*=1.-peel*.19+.062*smoothstep(.68,.75,furrow);
   c=mix(c,vec3(.47,.452,.37),smoothstep(.67,.85,1.-tarnish)*.19);
   c=mix(c,vec3(.172,.092,.046),.39*(1.-smoothstep(.022,.21,P.y+film*.045)));
   c*=.84+.31*vein; c*=bloom*(.90+.20*vein);
   c=mix(c,c*vec3(.53,.59,.44),smoothstep(.77,.97,film*.52+spots*.48));
   vec2 st=vec2(P.x+.55*P.z,P.y);
   float streak=noise(st*vec2(27.,2.4));
   float fracture=noise(st*vec2(53.,5.)+vec2(1.7*streak+.4*film,0.));
   float ridge=smoothstep(.66,.78,fracture+.11*vein);
   c*=1.06-.38*ridge+.12*streak;
   float lichen=.46*noise(st*14.)+.28*noise(st*35.)+.26*noise(st*82.);
   c=mix(c,vec3(.394,.436,.282),smoothstep(.675,.754,lichen)*.46);
   c=mix(c,vec3(.087,.141,.027),damp*smoothstep(.39,.71,tarnish+.07*film)*.48);
   lightness=.57;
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
   float high=smoothstep(1.5,8.8,P.y);
   if(dot(n,eye)<0.)c=mix(c*vec3(1.16,1.09,1.35),vec3(.125,.204,.074),.11);
   c=mix(c*vec3(.87,.95,.92),c*vec3(1.0,.95,.86),high);
   float cluster=noise(P.xz*.57+P.y*.28);
   float vein=noise(P.xz*11.+P.y*4.3);
   c*=(.88+.20*cluster)*(.94+.11*vein);
   c=mix(c,c*vec3(1.1,1.01,.9),smoothstep(.41,.96,cluster)*high);
   lightness=.42+.083*high;
   d=.16+.79*d;
  }
  if(kind==15){
   if(uv.y<.5){
    c*=.91+.17*noise(P.xz*523.+P.y*314.);
    lightness=.62;
   }else{
   vec2 plane=vec2(uv.x*2.-1.,(uv.y-.51)/.48);
   float fade=1.-smoothstep(.0003,.004,length(dFdx(P)));
   float rib=1.-smoothstep(.007,.014+.022*(1.-plane.y),abs(plane.x));
   float pale=smoothstep(.23,.48,c.g);
   vec3 underside=c*vec3(1.25,1.1,1.15)+vec3(.021,.034,.016);
   bool reverse=dot(N,eye)<0.;
   if(reverse)c=underside;
   float turn=abs(dot(n,eye));
   float thin=pow(1.-turn,1.7);
   c=mix(c,vec3(.49,.56,.172),rib*(.28+.26*fade));
   c*=.93+.15*noise(P.xz*94.+P.y*29.);
   c+=vec3(.023,.041,.01)*thin*(.27+top);
   float speckle=noise(plane*vec2(38.,65.)+.51*noise(P.xz*830.));
   float age=smoothstep(.67,.87,noise(P.xz*43.+P.y*32.));
   c=mix(c,vec3(.185,.062,.008),age*.62*smoothstep(.695,.878,speckle)*fade);
   
   float lateral=pow(abs(plane.x),1.13);
   float phase=(plane.y-.053-0.153*lateral)/(0.059000000000000004-.009*lateral);
   float band=abs(fract(phase+.5)-.5);
   float tertiary=abs(fract((abs(plane.x)+.02*sin(phase*4.)+.014*noise(plane*32.))*16.+.5)-.5);
   float fibre=.862+fade*((1.-smoothstep(.012,.069,band))*.144+(1.-smoothstep(.01,.094,tertiary))*.055+.018*sin(phase*6.28));
   float dust=noise(P.xy*780.+P.z*621.);
   float mottling=noise(P.xz*173.+P.y*135.);
   c*=pow(fibre,1.86)*(.96+.18*mottling);
   if(dot(N,eye)<0.){
    c=mix(c,vec3(.27,.265,.084),.24+.15*dust);
    c*=.88+.26*noise(P.xy*2910.+P.z*2120.);
   }else c+=vec3(.103,.123,.092)*pow(max(0.,dot(n,normalize(light+eye))),29.);
   c*=1.-.47*smoothstep(.81,.92,dust)*smoothstep(.65,.86,mottling);
   lightness=.49+.079*top;
   d=.14+.81*d;
   }
  
  }
  if(kind==5||kind==9){
   if(kind==9){
    vec3 tex=texture(surface,uv).rgb;
    c=tex.r-tex.b>.29 ? vec3(.98,.69,.089) : c*tex;
   }
   if(base.r>base.g*2. && base.g<.34) {
    c*=.91;
    c+=vec3(.034,.024,.012)*pow(max(0.,dot(n,normalize(light+eye))),20.);
   }
   lightness=.68; d=.135+.70*d;
  }
  if(kind==13){
   float fibre=texture(surface,uv).r;
   float dust=noise(P.xy*780.+P.z*621.);
   float mottling=noise(P.xz*173.+P.y*135.);
   c*=pow(fibre,1.86)*(.96+.18*mottling);
   if(dot(N,eye)<0.){
    c=mix(c,vec3(.162,.238,.099),.17+.09*dust);
    c*=.88+.26*noise(P.xy*2910.+P.z*2120.);
   }else c+=vec3(.069,.098,.084)*pow(max(0.,dot(n,normalize(light+eye))),29.);
   c*=1.-.47*smoothstep(.81,.92,dust)*smoothstep(.65,.86,mottling);
   lightness=.53;
  }
  if(kind==5||kind==14){
   vec2 st=P.xy+P.z*vec2(.56,-.73);
   float freckles=.41*noise(P.yz*1689.)+.29*noise(P.xz*1573.)+.30*noise(P.xy*1647.);
   float warp=noise(P.yz*335.)*.34+noise(P.xz*448.)*.28+noise(P.xy*243.)*.26+.12*freckles;
   float bloom=smoothstep(.67,.83,warp+.16*freckles);
   c*=.85+.25*warp;
   if(kind==5){
    c=mix(c,vec3(.14,.065,.018),.17*bloom);
    c*=1.-.25*smoothstep(.728,.86,freckles)*smoothstep(.54,.71,warp);
   }else{
    c*=.87+.22*freckles;
    c+=vec3(.10,.07,.055)*pow(max(0.,dot(n,normalize(light+eye))),36.)*bloom;
    lightness=.62;
   }
  }
  vec3 hemi=vec3(.74,.89,1.04)*lightness*(.69+.34*top);
  vec3 direct=vec3(1.23,1.025,.71)*s*d*1.39;
  vec3 bounce=vec3(.193,.089,.026)*max(0.,-n.y);
  vec3 outC=c*(hemi+direct+bounce+.30*kick);
  outC+=vec3(.115,.151,.139)*rim*kick*(kind==2?.23:.96);
  outC+=vec3(.98,.78,.37)*pow(max(0.,dot(n,normalize(light+eye))),20.)*s*(kind==2?.037:.055);
  if(kind==2||kind==4||kind==15){
   float scatter=pow(max(0.,dot(eye,-light)),2.);
   float through=max(0.,-dot(normalize(cross(dFdx(P),dFdy(P))),light));
   outC+=c*vec3(1.39,1.12,.49)*(.16+.55*scatter)*(.21+.79*s)*(.24+.76*through);
   outC+=vec3(.024,.026,.009)*s*rim*through;
  }
  if(kind==1){
   outC+=vec3(.057,.065,.046)*pow(max(0.,dot(n,normalize(light+eye))),8.)*(.28+.72*s);
   outC+=vec3(.021,.031,.015)*kick;
  }
  if(kind==5){
   outC*=.96+.14*noise(P.xy*564.+P.z*433.);
   if(base.r>2.*base.g && base.g<.34){
    float h=max(0.,dot(n,normalize(light+eye)));
    outC+=vec3(.072,.061,.034)*pow(h,87.)*(.15+.85*s);
    outC+=vec3(.048,.026,.021)*rim*kick;
   } else if(base.b>.34)outC+=vec3(.094,.083,.05)*kick;
  }
  if((kind==2||kind==15) && gl_FrontFacing){
   float sheen=pow(max(0.,dot(n,normalize(light+eye))),38.);
   outC+=vec3(.091,.132,.106)*sheen*(.17+.83*s);
  }
  if(kind==5 && base.r>.42)outC+=.23*base;
  outC*=1.06;
  ${grove?`if(kind==2){
   outC*=.78+.24*smoothstep(.7,8.4,P.y);
   outC+=vec3(.013,.024,.013)*s*pow(max(n.y,0.),3.);
  }
  outC=mix(outC,vec3(.166,.238,.228),.079*smoothstep(4.,71.,-dot(P,eye)));`:''}
  if(sectionCenter.w>0.){
   vec2 barkP=vec2(P.x+.37*P.z,P.y-.55*P.z);
   float pore=noise(barkP*2320.);
   float lenticel=noise(barkP*vec2(710.,1610.)+.7*pore);
   float streaks=noise(barkP*vec2(620.,105.)+noise(barkP*175.));
   float mottled=noise(barkP*118.);
   outC=mix(outC,vec3(.138,.074,.029)*(.68+.82*d),.39);
   outC*=.63+.27*streaks+.22*mottled+.19*pore;
   outC+=vec3(.114,.081,.04)*smoothstep(.788,.92,lenticel)*(.26+.74*d);
  }
  outC=outC*(1.16+.20*outC)/(1.+.55*outC);
  pixel=vec4(pow(max(vec3(0),outC),vec3(.45455)),1.);
 }`);
 const meadow=grove?`
 float hash(vec2 p){
  vec3 t=fract(vec3(p.xyx)*.1031); t+=dot(t,t.yzx+33.33);
  return fract((t.x+t.y)*t.z);
 }
 float noise2(vec2 p){
  vec2 q=floor(p),t=fract(p); t=t*t*(3.-2.*t);
  return mix(mix(hash(q),hash(q+vec2(1,0)),t.x),mix(hash(q+vec2(0,1)),hash(q+1.),t.x),t.y);
 }
 `:'';
 const grass=grove?`
  vec2 p=floorXZ;
  float tufts=noise2(p*2.7)*.45+noise2(p*6.2)*.37+noise2(p*13.)*.18;
  float speckle=noise2(p*.31)*.38+noise2(p*.79)*.15+tufts*.47;
  float distanceX=abs(p.x-2.6*sin(p.y*.22))+.59*(speckle-.5);
  float road=1.-smoothstep(0.63,2.1,distanceX+1.7*(speckle-.5)+.65*(noise2(p*.092)-.5));
  color=mix(vec3(.20,.27,.13),vec3(.58,.61,.31),.63*noise2(p*.1)+.37*speckle);
  color=mix(color,vec3(.68,.54,.345),road);
  color+=.324*(speckle-.5)+.124*(tufts-.5);
  color+=vec3(.053,.039,.012)*smoothstep(.67,.83,tufts);
  color*=.91+.15*noise2(p*.058);
  color*=1.-.23*smoothstep(.29,.76,length(st-.5));
 `:'';
 const bg=program(`out vec2 st;
 void main(){
  st=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
  gl_Position=vec4(st*2.-1.,.998,1.);
 }`,common+meadow+`in vec2 st;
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
  color=mix(color,vec3(.754,.727,.647)+glow*.21,pale);
  vec2 d=(st-floorInfo.xy)/floorInfo.zw;
  float z=dot(d,d);
  color*=1.-.48*exp(-z*1.94)-.19*exp(-z*6.5);
  vec2 floorXZ=vec2(dot(floorAxes.xy,d),dot(floorAxes.zw,d));
  ${grass}
  vec3 sh=projectSun(vec3(floorXZ.x,-.005,floorXZ.y))*.5+.5;
  if(z<20. && all(greaterThan(sh,vec3(.016))) && all(lessThan(sh,vec3(.984)))){
   float direct=0.;
   for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)
    direct+=texture(shade,sh+vec3(vec2(float(i),float(j))*${grove?'.00049':'.00086'},0.));
   color*=1.-${grove?'.43':'.253'}*(1.-direct/9.)*(1.-smoothstep(1.,28.,z))*smoothstep(.019,.168,min(min(sh.x,1.-sh.x),min(min(sh.y,1.-sh.y),min(sh.z,1.-sh.z))));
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
 function draw({az=0,el=.19,zoom=1,y=5.92,offset=0,dx=0,dy=0,hidden=[],isolate=false,leaf=false,joint=null,breeze=0,pale=false,twig=false,cut=false}={}){
  // Zoom affects projection only. Keep model coordinates and shadow casters identical.
  const w=canvas.width,h=canvas.height,visible=objects.filter(a=>leaf?a.leafPart:a.study?false:joint?a.name==="Trunk":cut?a.name==='Cut':isolate?(twig?a.name==='Detail':a.hero):a.name!=='Cut'&&!hidden.includes(a.name));
  gl.bindTexture(gl.TEXTURE_2D,tex);
  const paint=(p)=>{
   gl.useProgram(p.pr);gl.uniform4f(p.u('sectionCenter'),...(joint?[joint[0],joint[1],joint[2],.068]:[0,0,0,0]));gl.uniform1i(p.u('isolate'),isolate&&!leaf?1:0);gl.uniform1f(p.u('breeze'),breeze);
   for(const {copies,id,vao,count,componentType} of visible){
    gl.bindVertexArray(vao);
    gl.uniform1i(p.u('kind'),id);
    if(joint?.length===7)gl.drawElementsInstanced(gl.TRIANGLES,joint[6],componentType,joint[5]*(componentType===gl.UNSIGNED_INT?4:2),copies);
    else if(copies)gl.drawElementsInstanced(gl.TRIANGLES,count,componentType,0,copies);
    else gl.drawElements(gl.TRIANGLES,count,componentType,0)
   }
   gl.bindVertexArray(null)
  };
  const key='shadows'+(joint?.[5]??-1)+leaf+isolate+twig+cut+'|'+breeze+hidden.join();
  if(key!==old){
   gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,res,res);
   gl.useProgram(depth.pr);gl.uniform1i(depth.u("surface"),1);gl.clear(gl.DEPTH_BUFFER_BIT);paint(depth);old=key;gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const {sin:S,cos:C}=Math;
  const k=zoom*Math.min(h/16.8,w/20.1);
  const sx=k/w,sy=k/h;
  gl.useProgram(bg.pr);
  gl.uniform4f(bg.u('floorInfo'),(joint||isolate||el<0?-50:.5)+dx,.5+offset+dy-y*C(el)*sy,groundWidth*sx,(.002+groundWidth*Math.abs(S(el)))*sy);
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
