/* Household bồ lúa, dimensions in metres. The wall is ribbon interlacing over a sealed woven core. */
const TAU=2*Math.PI, clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,t)=>a+(b-a)*t;
const add=(a,b)=>a.map((n,i)=>n+b[i]),sub=(a,b)=>a.map((n,i)=>n-b[i]),mul=(a,b)=>a.map(n=>n*b);
const unit=v=>mul(v,1/(Math.hypot(...v)||1)),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const noise=(a,b=0)=>{const z=Math.sin(a*127.1+b*311.7+3.17)*43758.5453;return z-Math.floor(z)};
const START=.107,END=1.284,HEIGHT=END-START,NU=112,NV=48;
const profile=[[.0,.527],[.09,.599],[.29,.673],[.53,.691],[.71,.665],[.89,.608],[1,.551]];
function shape(y,a){
 const t=clamp((y-START)/HEIGHT);
 let i=profile.findIndex(([p])=>p>=t);if(i<1)i=1;
 const p=profile[i-1],q=profile[i],pp=profile[Math.max(0,i-2)],qq=profile[Math.min(profile.length-1,i+1)],u=(t-p[0])/(q[0]-p[0]);
 const d0=(q[1]-pp[1])/(q[0]-pp[0]),d1=(qq[1]-p[1])/(qq[0]-p[0]),h=q[0]-p[0],u2=u*u,u3=u2*u;
 const r=(2*u3-3*u2+1)*p[1]+(u3-2*u2+u)*h*d0+(-2*u3+3*u2)*q[1]+(u3-u2)*h*d1;
 return r+.006*Math.cos(2*a+.24)+.0021*Math.sin(3*a+t*4)+.0016*Math.cos(7*a-t*6)+.006*t*Math.cos(a*2-.7);
}
function at(y,a,dr=0){const r=shape(y,a)+dr,t=(y-START)/HEIGHT;return [r*Math.cos(a)+.008*t,y,r*Math.sin(a)-.004*t];}
function finishMaps(T){
 const n=256,grain=new Uint8Array(n*n*4),seal=new Uint8Array(n*n*4);
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const f=x/n,g=y/n,index=(x+y*n)*4;const planes=Math.cos(TAU*(g*53+.024*Math.sin(f*5)));
  const var1=noise(y,37)-.50,var2=noise(Math.floor(y/3),9)-.5,d0=.932+.034*planes+.064*var1+.025*var2+.011*Math.sin(TAU*(f*2.1+g*2))+.028*(noise(x,y)-.50);
  const p=(x+.5)/16,q=(y+.5)/16,ix=Math.floor(p),iy=Math.floor(q),crossed=(ix+iy)%2===0,deviant=crossed?p:q;
  const trace=Math.abs(deviant-Math.floor(deviant)-.5),d1=.68+.23*Math.cos(Math.PI*trace)+.045*(noise(x,y)-.5);
  for(let c=0;c<3;c++){grain[index+c]=Math.round(255*clamp(d0));seal[index+c]=Math.round(255*clamp(d1));}
  grain[index+3]=seal[index+3]=255;
 }
 const texture=(px,name)=>{
  const t=new T.DataTexture(px,n,n,T.RGBAFormat);t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=T.SRGBColorSpace;t.name=name;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t;
 };
 return {grain:texture(grain,'Xơ tre chạy dọc nan'),seal:texture(seal,'Bề sâu mắt nan đan kín')};
}
function batch(){return {p:[],uv:[],col:[],ix:[]}}
function addStrip(out,rows,[R,G,B],close=false,wear=null){
 const n=rows[0].length,k=out.p.length/3,m=rows.length;for(let i=0;i<m;i++)for(let j=0;j<n;j++){
  out.p.push(...rows[i][j]);out.uv.push(i/Math.max(1,m-1),j/(n-1));const f=(.976+.024*Math.sin(j/(n-1)*Math.PI)+.014*Math.cos(i*.45+k))*(wear?wear(...rows[i][j]):1);out.col.push(R*f,G*f,B*f);
 }
 for(let i=0;i<(close?m:m-1);i++)for(let j=0;j<n-1;j++){
  const a=k+i*n+j,b=k+((i+1)%m)*n+j;out.ix.push(a,b,b+1,a,b+1,a+1);
 }
}
function disk(radius,y,fun,nu=132,nr=12,dx=0,dz=0){
 const p=[dx,y+(fun?fun(0,0):0),dz],ix=[],uv=[dx*17,dz*17];
 for(let j=1;j<=nr;j++)for(let i=0;i<nu;i++){
  const a=TAU*i/nu,r=radius*j/nr,x=r*Math.cos(a)+dx,z=r*Math.sin(a)+dz;
  p.push(x,y+(fun?fun(x-dx,z-dz):0),z);uv.push(x*17,z*17);
 }
 for(let i=0;i<nu;i++)ix.push(0,1+i,1+(i+1)%nu);
 for(let j=0;j<nr-1;j++)for(let i=0;i<nu;i++){const a=1+j*nu+i,b=1+(j+1)*nu+i,q=1+j*nu+(i+1)%nu,r=1+(j+1)*nu+(i+1)%nu;ix.push(a,b,r,a,r,q);}
 return {p,ix,uv,col:[]};
}
export function build(T,id='bo-lua',{basic=false}={}){
 const group=new T.Group();group.name=id;const maps=basic?{}:finishMaps(T),cache=new Map();
 const color=(hex,f=1)=>new T.Color(hex).multiplyScalar(f).toArray();
 const material=(c,r=.86,tex='none',vertexColors=false)=>{
  const key=[c,r,tex,vertexColors].join('|');
  if(!cache.has(key)){
   const base={color:c,side:T.DoubleSide,vertexColors};
   cache.set(key,basic?new T.MeshBasicMaterial(base):new T.MeshStandardMaterial({...base,roughness:r,map:maps[tex]||null}));
  }
  return cache.get(key);
 };
 function namedGroup(n,g=group){const newGroup=new T.Group();newGroup.name=n;g.add(newGroup);return newGroup;}
 function mesh(name,b,c,r=.86,tex='none',g=group){
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(b.p,3));if(b.uv.length)geo.setAttribute('uv',new T.Float32BufferAttribute(b.uv,2));
  if(b.col.length)geo.setAttribute('color',new T.Float32BufferAttribute(b.col,3));geo.setIndex(b.ix);geo.computeVertexNormals();
  const m=new T.Mesh(geo,material(c,r,tex,!!b.col.length));m.name=name;g.add(m);return m;
 }
 function tube(name,path,r,c,g=group,n=8,loop=false){
  const p=[],uv=[],ix=[];
  for(let i=0;i<path.length;i++){
   const v=path[i],a=path[loop?(i+path.length-1)%path.length:Math.max(0,i-1)],b=path[loop?(i+1)%path.length:Math.min(path.length-1,i+1)];
   const t=unit(sub(b,a)),h=unit(cross(Math.abs(t[2])>.91?[1,0,0]:[0,0,1],t)),k=cross(t,h),u=Array.isArray(r)?r[i]:r;
   for(let j=0;j<n;j++){const a=TAU*j/n;p.push(...add(v,add(mul(h,u*Math.cos(a)),mul(k,u*Math.sin(a)))));uv.push(i/Math.max(1,path.length-1)*2,j/n);}
  }
  for(let i=0;i<(loop?path.length:path.length-1);i++)for(let j=0;j<n;j++){
   const a=i*n,b=((i+1)%path.length)*n,k=(j+1)%n;ix.push(a+j,a+k,b+k,a+j,b+k,b+j);
  }
  if(!loop)for(let j=1;j<n-1;j++)ix.push(0,j+1,j,(path.length-1)*n,(path.length-1)*n+j,(path.length-1)*n+j+1);
  return mesh(name,{p,ix,uv,col:[]},c,.90,'grain',g);
 }
 function ring(name,cy,width,depth,c,g=group,radialOffset=0,shapeFn=at){
  const n=128,crossSection=[[-.5,.13],[-.43,.8],[-.28,1],[.28,1],[.46,.65],[.5,.08],[.33,-.14],[-.34,-.14]],m=crossSection.length,p=[],uv=[],ix=[];
  for(let i=0;i<n;i++)for(let j=0;j<m;j++){
   const a=TAU*i/n,[dy,dr]=crossSection[j],y=cy+dy*width+.0015*Math.sin(a*3.1);
   p.push(...shapeFn(y,a,radialOffset+dr*depth));uv.push(i/n*2.3,j/m);
  }
  for(let i=0;i<n;i++)for(let j=0;j<m;j++){
   const a=i*m,b=((i+1)%n)*m,k=(j+1)%m;ix.push(a+j,a+k,b+k,a+j,b+k,b+j);
  }
  return mesh(name,{p,uv,ix,col:[]},c,.82,'grain',g);
 }
 const body=namedGroup('Thân bồ tre đan lóng mốt');
 const shell={p:[],uv:[],ix:[],col:[]},ns=96,ms=30;
 for(let j=0;j<=ms;j++)for(let i=0;i<ns;i++){
  const y=mix(START,END,j/ms),a=TAU*i/ns;
  shell.p.push(...at(y,a,-.0041));shell.uv.push(i/ns*NU/16,j/ms*(NV-1)/16);
 }
 for(let j=0;j<ms;j++)for(let i=0;i<ns;i++){const a=j*ns+i,b=(j+1)*ns+i,z=(j+1)*ns+(i+1)%ns,q=j*ns+(i+1)%ns;shell.ix.push(a,q,z,a,z,b);}
 mesh('Mê đan kín phía trong thân',shell,'#ae8451',.92,'seal',body);
 const warpPalette=['#ba945d','#c09962','#b38b55','#bc955b','#b48d57','#bd9963','#b8925e'];
 const weftPalette=['#b89156','#b88e54','#b28b54','#be965d','#b28a54','#bc9560','#c39a60'];
 function wear(x,y,z){
  const a=Math.atan2(z,x),wet=Math.exp(-Math.pow((y-.117)/.115,2));
  const wrists=Math.exp(-Math.pow((y-1.173)/.101,2))*(.62*Math.exp(-Math.pow((a-.66)/.29,2))+.40*Math.exp(-Math.pow((a-2.06)/.24,2)));
  const use=Math.exp(-Math.pow((y-.854)/.21,2))*.27*Math.exp(-Math.pow((a-.51)/.36,2));
  return 1-wet*(.13+.045*Math.cos(a*2+.31))+.115*wrists+.09*use;
 }
 for(let k=0;k<8;k++){
  const warp=batch();
  for(let i=k*(NU/8);i<(k+1)*(NU/8);i++){
   const rows=[],ripple=.6+noise(i,3)*.7;
   for(let j=0;j<2*(NV-1)+1;j++){
    const tj=j/2,t=tj/(NV-1),y=mix(START-.005,END+.006,t),weave=.0035*Math.cos(Math.PI*(tj+i));
    const wav=(((noise(i,7)-.5)*.85+.6*Math.sin(t*9+i*.69))*ripple+.4*Math.sin(t*TAU*4.8+i*1.22))*.0018;
    const w=.86+.10*noise(i,34)+.015*Math.sin(t*22+i),u=i/NU;
    rows.push([-1,.0,1].map(s=>{
     const a=TAU*(u+s*w*.5/NU)+wav;return at(y,a,.0008+weave+(1-s*s)*.0011);
    }));
   }
   addStrip(warp,rows,color(warpPalette[Math.floor(noise(i,10)*warpPalette.length)],.961+.044*noise(i,56)),false,wear);
  }
  mesh('Nan đứng mê thân · múi '+(k+1),warp,'#ffffff',.89,'grain',body);
 }
 for(let k=0;k<8;k++){
  const weft=batch();
  for(let j=k*(NV/8);j<(k+1)*(NV/8);j++){
   const rows=[];
   for(let i=0;i<2*NU;i++){
    const t=i/2,a=t/NU*TAU,hStep=HEIGHT/(NV-1);
    const wiggle=(.63*Math.sin(a*3+j*.69)+.37*Math.sin(a*11+j*1.88))*.0019;
    const w=hStep*(.90+.09*noise(j,50)),y=mix(START,END,j/(NV-1))+wiggle;
    const weave=-.0036*Math.cos(Math.PI*(t+j));
    rows.push([-1,0,1].map(s=>at(y+s*w*.5,a,.00045+weave+(1-s*s)*.0010)));
   }
   addStrip(weft,rows,color(weftPalette[Math.floor(noise(j,29)*weftPalette.length)],.965+.048*noise(j,6)),true,wear);
  }
  mesh('Nan ngang mê thân · vành '+(k+1),weft,'#ffffff',.88,'grain',body);
 }
 const trim=namedGroup('Vành, mối khâu và đai siết');
 for(const [y,h,w,c] of [[.122,.040,.018,'#876039'],[.448,.022,.016,'#ae814a'],[.916,.022,.016,'#a67b48'],[1.263,.065,.020,'#b0834d'],[1.299,.038,.020,'#be965f']]){
  ring(y>1.27?'Cạp miệng nan dày':y<.2?'Đai tre ôm đáy':'Đai đỡ thân tre',y,h,w,c,trim);
 }
 ring('Cạp trong miệng',1.283,.045,.011,'#bb8d53',trim,-.027);
 for(let i=0;i<54;i++){
  const a=TAU*(i+.1)/54;
  const p=[at(1.282,a-.016,.023),at(1.301,a-.007,.031),at(1.320,a+.001,.018),at(1.317,a+.008,-.007),at(1.302,a+.014,-.027),at(1.274,a+.012,-.030)];
  tube('Lạt quấn siết cạp miệng',p,.0043*(.90+.18*noise(i,83)),i%7===0?'#a47c46':'#846039',trim,6);
 }
 for(let i=0;i<31;i++){
  const a=TAU*(i+.3)/31;
  const p=[at(.162,a-.008,.016),at(.137,a-.004,.023),at(.110,a+.004,.023),at(.101,a+.008,.008)];
  tube('Lạt siết mép đáy',p,.0038,i%5===0?'#9a7144':'#6f5134',trim,6);
 }
 const seamA=-1.64;
 const over=batch();
 for(let i=0;i<4;i++){
  const rows=[],a=seamA+(i-1.52)*.020;
  for(let j=0;j<=49;j++){
   const y=mix(.143,1.238,j/49),dr=.0046+.0019*Math.sin(j*.8+i);
   rows.push([-1,0,1].map(w=>at(y,a+w*.0105,dr+(1-w*w)*.0012)));
  }
  addStrip(over,rows,color(i%2?'#bd965d':'#a8814e'),false,wear);
 }
 mesh('Mé mê bồ chồng lên thành, bốn nan đứng',over,'#ffffff',.89,'grain',trim);
 // Four low-profile sprung splints on the outside of the rolled mat, held by real lashing.
 const staves=namedGroup('Nan nẹp chống phình mê bồ');
 for(const [i,a] of [.39,1.96,3.49,5.22].entries()){
  const strip=batch(),rows=[];
  for(let j=0;j<=48;j++){
   const t=j/48,y=mix(.132,1.223,t),w=mix(.017,.011,t);
   const offset=.014+(1-t)*.005+.002*Math.sin(t*8+i);
   rows.push([-1,0,1].map(v=>at(y,a+v*w+.002*Math.sin(t*9+i),offset+(1-v*v)*.003)));
  }
  addStrip(strip,rows,color(i%2?'#ad8553':'#b28a58'),false,wear);
  mesh('Nẹp tre đứng cong theo thân',strip,'#ffffff',.83,'grain',staves);
  for(const y of [.156,.448,.916,1.208])for(const n of [-1,1]){
   const k=n*.005;
   tube('Lạt ghì nẹp đứng',[
    at(y-.016,a-.040,.003),at(y-.008+k,a-.025,.022),at(y+.000+k,a+.001,.032),
    at(y+.009+k,a+.026,.023),at(y+.017,a+.041,.004)
   ],.0033,(i+n)%2?'#887045':'#936e44',staves,6);
  }
 }
 for(const sign of [-1,1]){
  const x=Array.from({length:27},(_,i)=>{const y=.146+(1.247-.146)*i/26;return at(y,seamA+sign*.021+.003*Math.sin(y*15),.011);});
  tube('Nẹp nối hai đầu mê bồ',x,.008,sign===1?'#be9763':'#ae8957',trim,8);
 }
 for(let i=0;i<35;i++){
  const y=.167+i*.030+.003*(noise(i,22)-.5),a=seamA;
  if([.448,.916].some(b=>Math.abs(y+.004-b)<.021))continue;
  const p=[at(y-.006,a-.052,.005),at(y-.003,a-.034,.018),at(y+.005,a+.018,.021),at(y+.009,a+.035,.017),at(y+.013,a+.050,.005)];
  tube('Lạt khâu nối mê bồ',p,.0036, i%5===0?'#b18b55':'#86633e',trim,6);
 }
 // Two split-bamboo collars wrap the keyed hoop overlap instead of letting wall stitches pass through it.
 for(const [j,y] of [.448,.916].entries()){
  const a=seamA+(j===0?.075:-.094);
  for(let i=0;i<3;i++){
   const b=a+(i-1)*.014;
   tube('Đầu lạt khóa mối đai',[
     at(y-.029,b-.009,.003),at(y-.014,b-.006,.016),at(y-.006,b,.021),
     at(y+.008,b+.005,.022),at(y+.021,b+.010,.013),at(y+.024,b+.015,.005)
   ],.0041,i%2?'#a3794b':'#916537',trim,6);
  }
 }
 ring('Vành tiếp giáp đan đáy và thân',.129,.027,.010,'#a4794a',trim,-.020);
 const base=namedGroup('Đáy bồ đan, thanh kê cách nền');
 function box(name,c,p,w,h,d,g){
  const o=new T.Mesh(new T.BoxGeometry(w,h,d),material(c,.87,'grain'));o.name=name;o.position.fromArray(p);g.add(o);return o;
 }
 function planeWeave(name,x0,y0,z0,rad,profileFn,set,g){
  const n=set,pitch=2*rad/n;for(let dir=0;dir<2;dir++){
   const out=batch();
   for(let i=0;i<n;i++){
    const v=-rad+(i+.5)*pitch,l=Math.sqrt(rad*rad-v*v),count=Math.max(3,Math.ceil(l/(pitch*.52)));
    const p=[];
    for(let j=0;j<=count;j++){
     const t=mix(-l,l,j/count),phase=(v+rad)/pitch-.5+(t+rad)/pitch-.5;
     const rise=(dir===0?1:-1)*.0027*Math.cos(Math.PI*phase);
     p.push([-1,1].map(s=>{
      const V=v+s*pitch*(.42+.027*noise(i,dir+50)),rr=Math.hypot(t,V),f=rr>rad?rad/rr:1;
      const x=(dir===0?t:V)*f,z=(dir===0?V:t)*f;return [x+x0,y0+profileFn(x,z)+rise+(1-s*s)*.0012,z+z0];
     }));
    }
    addStrip(out,p,color((dir===0?weftPalette:warpPalette)[Math.floor(noise(i,dir+23)*weftPalette.length)],.945+.05*noise(i,dir)));
   }
   mesh(name+(dir?' · nan dọc':' · nan ngang'),out,'#ffffff',.91,'grain',g);
  }
 }
 const floorR=.541;
 mesh('Sàn đan lót đáy kín',disk(floorR,.125,(x,z)=>.0025*(1-(x*x+z*z)/(floorR*floorR)),112,9),'#a27a45',.93,'seal',base);
 planeWeave('Nan mặt đáy',0,.131,0,.539,(x,z)=>.0025*(1-(x*x+z*z)/(.539**2)),45,base);
 planeWeave('Nan mặt dưới đáy',0,.117,0,.538,(x,z)=>0,38,base);
 function timber(n,p0,p1,w,h,c){
  const axis=unit(sub(p1,p0)),up=[0,1,0],side=unit(cross(axis,up)),bevel=.012;
  const sections=[
   [p0,.86,.95,-.001],[add(p0,mul(axis,.021)),1,1,0],
   [add(p1,mul(axis,-.021)),1,1,0],[p1,.86,.95,-.001],
  ];
  const profile=[[-w/2+bevel,-h/2],[w/2-bevel,-h/2],[w/2,-h/2+bevel],[w/2,h/2-bevel],[w/2-bevel,h/2],[-w/2+bevel,h/2],[-w/2,h/2-bevel],[-w/2,-h/2+bevel]];
  const b=batch();
  for(const [i,[p,w,h,dy]] of sections.entries())for(const [j,[X,Y]] of profile.entries()){
   b.p.push(...add(p,add(mul(side,X*w),mul(up,Y*h+dy))));b.uv.push(i/3*2,j/8);
  }
  for(let j=0;j<3;j++)for(let k=0;k<8;k++){const a=j*8,d=(j+1)*8,m=(k+1)%8;b.ix.push(a+k,d+k,d+m,a+k,d+m,a+m);}
  for(let k=1;k<7;k++)b.ix.push(0,k,k+1,24,24+k+1,24+k);
  return mesh(n,b,c,.88,'grain',base);
 }
 for(const s of [-1,1]){
  timber('Cặp chân kê gỗ vát đầu',[s*.299,.034,-.464],[s*.299,.034,.464],.115,.068,s<0?'#805b3c':'#7e5639');
  // Crosspieces seat onto both skids. A thin tenon shoulder fits into the side of each skid.
  timber('Đà ngang đỡ mê đáy',[-.405,.090,s*.318],[.405,.090,s*.318],.096,.048,'#926640');
  for(const t of [-1,1]){
   tube('Chốt tre xuyên mộng đà',[[s*.299,.055,t*.318],[s*.299,.121,t*.318]],.015,'#b7854e',base,8);
   tube('Mép lộ chốt dưới chân',[[s*.299,.001,t*.318],[s*.299,.011,t*.318]],.012,'#a6744a',base,8);
  }
 }
 const lid=namedGroup('Nắp bồ lúa rời');group.userData.lidName=lid.name;
 const LID_R=.589,LID_Y=1.338,X=.008,Z=-.004;
 const dome=(x,z)=>.042*(1-(x*x+z*z)/(LID_R*LID_R))+.0018*Math.sin(x*13+z*5);
 mesh('Lõi nắp đan kín',disk(LID_R,LID_Y,dome,128,12,X,Z),'#ab814c',.91,'seal',lid);
 planeWeave('Nan mặt trên nắp',X,LID_Y+.004,Z,LID_R-.008,dome,49,lid);
 planeWeave('Nan mặt dưới nắp',X,LID_Y-.005,Z,LID_R-.017,dome,38,lid);
 const circle=(y,a,dr=0)=>[X+(LID_R+dr+.0021*Math.cos(a*3))*Math.cos(a),y,Z+(LID_R+dr+.0021*Math.cos(a*3))*Math.sin(a)];
 ring('Vành nắp tre uốn',1.329,.043,.013,'#ae824d',lid,0,circle);
 ring('Gờ chặn lọt trong miệng',1.308,.032,.006,'#947045',lid,-.091,circle);
 const land=batch(),railProfile=[[.529,1.320],[.586,1.320],[.590,1.326],[.584,1.332],[.532,1.332],[.529,1.327]];
 for(let i=0;i<112;i++)for(const [j,[r,y]] of railProfile.entries()){
  const a=TAU*i/112;land.p.push(X+r*Math.cos(a),y,Z+r*Math.sin(a));land.uv.push(i/112*2,j/6);
 }
 for(let i=0;i<112;i++)for(let j=0;j<6;j++){
  const a=i*6,b=((i+1)%112)*6,k=(j+1)%6;land.ix.push(a+j,b+j,b+k,a+j,b+k,a+k);
 }
 mesh('Vai nắp tì lên miệng bồ',land,'#ad8954',.88,'grain',lid);

 for(let i=0;i<50;i++){
  const a=TAU*(i+.07)/50;
  const p=[circle(1.309,a-.006,-.008),circle(1.321,a-.009,.018),circle(1.343,a+.003,.017),circle(1.355,a+.009,-.009),circle(1.348,a+.012,-.029)];
  tube('Mũi lạt giữ vành nắp',p,.0037, i%7===0?'#a27b47':'#8e6437',lid,6);
 }
 const handle=namedGroup('Quai nhấc nắp buộc mây',lid);
 const handles=[];for(let i=0;i<=24;i++){
  const t=i/24,x=mix(-.151,.149,t),y=1.389+.095*Math.sin(Math.PI*t)**.91;
  handles.push([x,y,.014+.016*Math.sin(Math.PI*t)]);
 }
 tube('Quai mây luồn qua nắp',handles,.0145,'#a67744',handle,12);
 for(const s of [-1,1]){
  const x=s*.150;box('Nẹp giữ quai ở dưới nắp','#815b36',[x,1.360,.014],.081,.016,.079,handle);
  tube('Rọ mây dằn chân quai',[[x-.038,1.382,.016],[x-.025,1.390,.016],[x+.023,1.390,.016],[x+.035,1.382,.016]],[.011,.018,.018,.011],'#b18a58',handle,10);
  for(let j=0;j<3;j++)tube('Vòng buộc chân quai',Array.from({length:14},(_,i)=>{
   const t=TAU*i/14;return [x+s*j*.008+.017*Math.cos(t),1.392+.017*Math.sin(t),.016+.012*Math.sin(t+j*.17)];
  }),.0038,'#8e623b',handle,6,true);
 }
 function combineRepeats(g,targets){
  const byName=new Map();
  for(const o of g.children){
   if(!o.isMesh||!targets.has(o.name)||!o.geometry.index)continue;
   if(o.position.lengthSq()||o.rotation.x||o.rotation.y||o.rotation.z)continue;
   const k=o.name+'|'+o.material.id;if(!byName.has(k))byName.set(k,[]);
   byName.get(k).push(o);
  }
  for(const all of byName.values()){
   if(all.length<2)continue;
   const b=batch();
   for(const m of all){
    const a=m.geometry.attributes,off=b.p.length/3;
    for(const p of a.position.array)b.p.push(p);
    for(const uv of a.uv.array)b.uv.push(uv);
    for(const j of m.geometry.index.array)b.ix.push(j+off);
    g.remove(m);m.geometry.dispose();
   }
   const name=all[0].name+' · dải';
   const o=mesh(name,b,'#ffffff',.89,'none',g);o.material=all[0].material;
  }
 }
 combineRepeats(trim,new Set(['Lạt quấn siết cạp miệng','Lạt siết mép đáy','Lạt khâu nối mê bồ','Đầu lạt khóa mối đai']));
 combineRepeats(lid,new Set(['Mũi lạt giữ vành nắp']));
 combineRepeats(staves,new Set(['Lạt ghì nẹp đứng']));
 combineRepeats(handle,new Set(['Vòng buộc chân quai']));
 return group;
}
