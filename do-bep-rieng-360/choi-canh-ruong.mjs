/** A one-bay rice watch shelter, Y up, metre scale, front +Z. */
const TAU=Math.PI*2,lerp=(a,b,t)=>a+(b-a)*t,cap=(n,a=0,b=1)=>Math.max(a,Math.min(b,n)),V=(x,y,z)=>[x,y,z];
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,x)=>a.map(v=>v*x),unit=a=>mul(a,1/(Math.hypot(...a)||1));
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const along=(a,b,t)=>a.map((v,i)=>lerp(v,b[i],t));
const H=(a,b=0)=>{const n=Math.sin(a*155.303+b*315.1+71.7)*46327.3;return n-Math.floor(n)};
function textures(T){
 const maps={};
 for(const [name,size,rough] of [['leaf',256,.96],['wood',160,.85],['bamboo',128,.78]]){
  const data=new Uint8Array(size*size*4);
  for(let j=0;j<size;j++)for(let i=0;i<size;i++){
   const u=i/size,v=j/size,r=H(i,j)-.5;
   const flow=v+.014*Math.sin(u*6)+.031*Math.sin(u*2.13+v*5.21);
   let d=.91+.04*Math.cos(TAU*flow*17)+.030*Math.cos(TAU*flow*43)+.043*r;
   if(name==='leaf'){
    const veins=Math.pow(.5+.5*Math.cos(TAU*(v*22+.06*Math.sin(u*6.2))),6);
    const rib=Math.exp(-Math.pow((v-.5)/.033,2));
    d=.928-.059*veins+.049*rib+.056*(H(71,j)-.50)+.037*r+.018*Math.cos(u*12.6+v*7);
   }else if(name==='wood'){
    d=(.90+.055*Math.cos(TAU*flow*17)+.044*Math.cos(TAU*flow*47)+.053*r)-.02*Math.sin(5*u+v*13);
   }
   const k=(i+j*size)*4,p=Math.round(cap(d)*255);data[k]=p;data[k+1]=p;data[k+2]=name==='leaf'?Math.max(0,p-1):p;data[k+3]=255;
  }
  const t=new T.DataTexture(data,size,size,T.RGBAFormat);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;t.needsUpdate=true;t.name='Thớ vật liệu chòi: '+name;maps[name]=t;
 }
 return maps;
}
export function build(T,id='choi-canh-ruong',{basic=false,light=false}={}){
 const lite=basic||light,root=new T.Group();root.name=id;
 root.userData.units='metres';root.userData.entry={x:[.032,.750],z:.840,deck:.972};
 const maps=lite?{}:textures(T),cache=new Map();
 const m=(c,r=.84,tex='',vc=false)=>{
  const key=[c,r,tex,vc].join('|');
  if(!cache.has(key)){
   const b={color:c,vertexColors:vc,side:T.DoubleSide};
   const a=basic?new T.MeshBasicMaterial(b):new T.MeshStandardMaterial({...b,roughness:r,metalness:0,map:maps[tex]||null});
   a.name=tex?'Chòi canh ruộng · '+tex+' '+c:c;cache.set(key,a);
  }
  return cache.get(key);
 };
 const subGroup=(name,parent=root)=>{const g=new T.Group();g.name=name;parent.add(g);return g};
 const meshData=()=>({p:[],uv:[],c:[],ix:[]});
 function mesh(g,n,b,c,r=.86,tex=''){
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(b.p,3));
  if(b.uv.length)geo.setAttribute('uv',new T.Float32BufferAttribute(b.uv,2));
  if(b.c.length)geo.setAttribute('color',new T.Float32BufferAttribute(b.c,3));
  geo.setIndex(b.ix);geo.computeVertexNormals();const x=new T.Mesh(geo,m(c,r,tex,!!b.c.length));x.name=n;g.add(x);return x;
 }
 const paint=(h,v=1)=>new T.Color(h).multiplyScalar(v).toArray();
 function strip(data,rows,colors){
  const base=data.p.length/3,n=rows[0].length;
  for(let i=0;i<rows.length;i++)for(let j=0;j<n;j++){data.p.push(...rows[i][j]);data.uv.push(i/(rows.length-1),j/(n-1));if(colors)data.c.push(...colors(i,j))}
  for(let i=0;i<rows.length-1;i++)for(let j=0;j<n-1;j++){const a=base+i*n+j,b=a+n;data.ix.push(a,a+1,b+1,a,b+1,b)}
 }
 function rings(data,rows,colors,caps=true,loop=false){
  const base=data.p.length/3,n=rows[0].length,L=rows.length;
  for(let i=0;i<L;i++)for(let j=0;j<n;j++){data.p.push(...rows[i][j]);data.uv.push(i/Math.max(1,L-1),j/n);if(colors)data.c.push(...colors(i,j))}
  for(let i=0;i<(loop?L:L-1);i++)for(let j=0;j<n;j++){const a=base+i*n,b=base+(i+1)%L*n,k=(j+1)%n;data.ix.push(a+j,a+k,b+k,a+j,b+k,b+j)}
  if(caps&&!loop) for(let i=1;i<n-1;i++)data.ix.push(base,base+i+1,base+i,base+(L-1)*n,base+(L-1)*n+i,base+(L-1)*n+i+1)
 }
 function ropeInto(data,path,r,n=6,loop=false,color=null,caps=true){
  const rows=path.map((p,i)=>{
   const a=path[loop?(i+path.length-1)%path.length:Math.max(0,i-1)],b=path[loop?(i+1)%path.length:Math.min(path.length-1,i+1)];
   const t=unit(sub(b,a)),h=unit(cross(t,Math.abs(t[2])>.92?V(1,0,0):V(0,0,1))),k=cross(t,h),rr=Array.isArray(r)?r[i]:r;
   return Array.from({length:n},(_,j)=>{const a=j*TAU/n;return add(p,add(mul(h,rr*Math.cos(a)),mul(k,rr*Math.sin(a))))});
  });rings(data,rows,color,caps,loop);
 }
 function roundwood(g,name,A,B,r0,r1,c,seed,{station=false,bamboo=false,follow=null}={}){
  const b=meshData(),t=unit(sub(B,A)),len=Math.hypot(...sub(B,A)),up=V(0,1,0),h=unit(cross(t,Math.abs(t[1])>.90?V(0,0,1):up)),k=cross(t,h),n=lite?6:12,course=[];
  const addCourse=(u,f=1)=>course.push([u,f]);
  addCourse(0,.93);addCourse(.012,1);
  if(bamboo){const n=Math.floor(len/(lite?.68:.44));for(let i=1;i<=n;i++){
    const a=i/(n+1)+(H(seed,i)-.5)*.025,w=.009/len;
    if(!lite)addCourse(a-w,1);addCourse(a,1.060);if(!lite)addCourse(a+w,1);
  }}else {const q=lite?4:6;for(let i=1;i<q;i++)addCourse(i/q);}
  addCourse(.985);addCourse(1,.90);
  const pts=course.map(([u,kf],i)=>{
   const o=add(follow?follow(u):along(A,B,u),add(mul(h,Math.sin(Math.PI*u)*.010*(H(seed)-.42)),mul(k,Math.sin(Math.PI*u)*.008*(H(seed,4)-.44))));
   const rr=lerp(r0,r1,u)*kf;
   return Array.from({length:n},(_,j)=>{
    const phi=j*TAU/n,s=rr*(1+.045*Math.cos(3*phi+seed)+.025*Math.sin(5*phi+1.7*seed));
    const p=add(o,add(mul(h,s*Math.cos(phi)),mul(k,s*Math.sin(phi))));
    if(station)p[1]=i===0?0:Math.max(0,p[1]);return p;
   });
  });
  const col=paint(c);
  rings(b,pts,(i,j)=>{const angle=j/n*TAU,u=course[i][0],weather=station?.92+.07*cap(u*9):.99;
   const f=weather*(.96+.043*Math.cos(angle-1)+.049*(H(seed,j)-.5))*(course[i][1]>1.01?.89:1);return col.map(x=>x*f)});
  return mesh(g,name,b,'#fff',.84,bamboo?'bamboo':'wood');
 }
 function timber(g,name,A,B,w,d,c,seed){
  const be=Math.min(w,d)*.17,t=unit(sub(B,A)),up=V(0,1,0),h=unit(cross(t,Math.abs(t[1])>.91?V(0,0,1):up)),k=cross(t,h);
  const p=[[w/2-be,d/2],[-w/2+be,d/2],[-w/2,d/2-be],[-w/2,-d/2+be],[-w/2+be,-d/2],[w/2-be,-d/2],[w/2,-d/2+be],[w/2,d/2-be]];
  const b=meshData(),len=Math.hypot(...sub(B,A)),q=[0,Math.min(.14,.019/len),.56,Math.max(.86,1-.021/len),1];
  const rows=q.map((u,j)=>{
   const s=j===0||j===q.length-1?.92:1;
   const o=add(along(A,B,u),mul(k,Math.sin(Math.PI*u)*.0045*(H(seed)-.44)));
   return p.map(([x,y],i)=>add(o,add(mul(h,x*s*(1+.075*(H(seed,i)-.5))),mul(k,y*s))));
  });
  const col=paint(c);rings(b,rows,(i,j)=>col.map(v=>v*(.91+.08*H(seed,j))));
  return mesh(g,name,b,'#fff',.88,'wood');
 }
 const rope=meshData();
 const wrCols=['#7d5e35','#997a4f','#aa8a5b','#785c3d'];
 function band(center,axis,r,wide,seed){
  const t=unit(axis),h=unit(cross(t,Math.abs(t[1])>.90?V(0,0,1):V(0,1,0))),k=cross(t,h);
  const N=lite?8:16,turns=lite?1.6:2.8,path=[];
  for(let i=0;i<=N;i++){
   const u=i/N,q=TAU*(turns*u+H(seed,1)),a=wide*(u-.50),rr=r*(1+.08*Math.sin(q+seed));
   path.push(add(center,add(mul(t,a),add(mul(h,Math.cos(q)*rr),mul(k,Math.sin(q)*rr)))));
  }
  const color=paint(wrCols[seed%wrCols.length]);ropeInto(rope,path,lite?.007:.006,lite?5:6,false,()=>color);
  if(!lite){
   const out=path.at(-1);
   const tail=[out,add(out,add(mul(t,.012),mul(k,.014))),add(out,add(mul(t,.021),mul(k,-.010))),add(out,mul(t,.038))];
   ropeInto(rope,tail,.006,6,false,()=>color.map(v=>v*.93));
  }
 }
 const posts=subGroup('Cọc, xà chịu lực và giằng chéo');
 const deck=subGroup('Sàn nan chẻ, đà gối và ghế trực');
 const ladder=subGroup('Thang nghiêng chốt bậc');
 const side=subGroup('Lan can thấp và mê chắn gió');
 const frame=subGroup('Khung mái, kèo, đòn tay và mè');
 const thatch=subGroup('Các lớp lá dừa nước gối lên nhau');
 const pCol=['#726149','#857254','#77654a','#78644b'];
 const sites=[[-1.033,-.666],[1.036,-.668],[-1.035,.664],[1.041,.674]];
 const deckY=.972;
 for(let i=0;i<sites.length;i++){
  const [x,z]=sites[i],s=Math.sign(x),q=Math.sign(z);
  roundwood(posts,'Trụ chôn đất '+(i+1),V(x+s*.016,0,z+q*.016),V(x-s*.013,2.911+H(i)*.013,z-q*.003),.082,.061,pCol[i],12+i,{station:true});
  band(V(x,.817,z),V(0,1,0),.089,.034,9+i);
  band(V(x,2.851,z),V(0,1,0),.079,.038,17+i);
 }
 for(const [i,z] of [-.645,.650].entries()){
  roundwood(posts,'Xà chính dưới sàn '+(i+1),V(-1.225,.792,z),V(1.225,.795,z),.081,.071,i?'#8b714f':'#796549',31+i);
  roundwood(frame,'Xà dọc đầu cột '+(i+1),V(-1.24,2.858,z),V(1.23,2.851,z),.060,.048,i?'#977549':'#8b724e',41+i,{bamboo:true});
 }
 // All diagonal ends enter one of the three supporting post pairs; the approach side remains open.
 for(const s of [-1,1]){
  const x=s*1.055,c=s<0?'#91794f':'#9b8154';
  for(let k=0;k<2;k++){
   const o=k?1:-1,xx=x+s*.014*k;
   const a=V(xx,.201,o*.650),b=V(xx,.765,-o*.651);
   roundwood(posts,'Giằng chéo gầm ở hông',a,b,.031,.027,c,60+k+(s+1)*4,{bamboo:true});
   for(const [t,seed] of [[.045,21],[.955,22]])band(along(a,b,t),sub(b,a),.040,.030,seed+k);
  }
  const a=V(s*1.041,2.405,-.666),b=V(s*.683,2.862,-.648);
  roundwood(frame,'Chống xiên cột và xà sau',a,b,.034,.031,'#96774d',104+s,{bamboo:true});
 }
 for(const o of [-1,1]){
  const z=-.681+(o<0?.011:-.012),a=V(o*1.029,.191,z),b=V(-o*1.029,.756,z);
  roundwood(posts,'Giằng chéo gầm ở lưng',a,b,.037,.030,'#8f6e49',77+o,{bamboo:true});
  band(along(a,b,.051),sub(b,a),.047,.034,57+o);band(along(a,b,.951),sub(b,a),.042,.039,46+o);
 }
 const plankColors=['#ac8756','#a88050','#b08d5f','#9b784b','#b59263','#9e7e54'];
 for(const [i,x] of [-1.005,-.521,-.033,.492,1.010].entries()){
  timber(deck,'Đà con gối xà chạy ngang sàn',V(x,.877,-.850),V(x,.877,.865),.087,.073,i%2?'#8d704c':'#816649',81+i);
  for(const z of [-.650,.652])band(V(x,.871,z),V(0,0,1),.058,.035,77+i);
 }
 for(let i=0;i<18;i++){
  const z=-.783+i*.092,y=deckY-.031+.0028*(H(i,4)-.5);
  timber(deck,'Tấm sàn tre chẻ '+(i+1),V(-1.198+.009*(H(i,5)-.5),y,z),V(1.201+.009*(H(i,3)-.5),y,z),.088+.003*H(i),.065,plankColors[i%plankColors.length],100+i);
 }
 timber(deck,'Nẹp ngưỡng trước bắt thang',V(-1.22,.937,.835),V(1.22,.937,.835),.068,.074,'#a0794c',264);
 const dowels=meshData();
 for(let i=0;i<17;i++)for(const x of [-1.00,.49]){
  const y=.973,z=-.782+i*.092;
  ropeInto(dowels,[V(x,y-.011,z),V(x+.002,y+.003,z)],.0084,6,false,()=>paint('#755736',.93+.06*H(i)));
 }
 mesh(deck,'Chốt tre chìm gắn tấm sàn',dowels,'#fff',.88,'wood');
 // Seat is supported by two short frames and deliberately stays against the rear wall.
 for(const x of [-.667,.614]){
  for(const z of [-.642,-.397])roundwood(deck,'Chân ghế thấp',V(x,.971,z),V(x,1.338,z),.038,.034,'#886a48',200+Math.round(x*10));
  timber(deck,'Đà đỡ ghế phía dưới',V(x,1.330,-.701),V(x,1.330,-.347),.084,.065,'#947552',191);
 }
 for(const [i,z] of [-.642,-.527,-.416].entries())timber(deck,'Mặt ghế tre thấp phía sau',V(-.852,1.378,z),V(.813,1.378,z),.111,.062,plankColors[i+2],164+i);
 // Ladder feet are cut flat to the same Y=0 plane. Rails straddle an unobstructed 0.72m opening.
 const lx=.435,lr=.235;
 for(const o of [-1,1]){
  const x=lx+o*lr,A=V(x+o*.023,0,1.455),B=V(x-o*.006,1.225,.715);
  roundwood(ladder,'Càng thang chạm đất và vượt ngưỡng',A,B,.043,.036,'#a18054',191+o,{station:true,bamboo:true});
  band(V(x-.002*o,.968,.865),V(.002,1,-.59),.058,.071,201+o);
  const c=V(x,.916,.828),d=V(x,.980,.708);
  timber(ladder,'Móc gỗ ôm xà sàn',c,d,.083,.070,'#836647',254+o);
 }
 for(let i=0;i<4;i++){
  const y=.176+i*.192,z=1.455-(y/1.225)*.74,o=.023*(1-y/1.225)-.006*(y/1.225),zOff=.004*(i%2);
  const A=V(lx-lr-o-.034,y,z+zOff),B=V(lx+lr+o+.034,y,z+zOff);
  timber(ladder,'Bậc thang vát mặt tì '+(i+1),A,B,.118,.057,i%2?'#a58256':'#ba996b',71+i);
  for(const x of [lx-lr-o,lx+lr+o])band(V(x,y,z+.012),V(1,0,0),.063,.035,86+i);
 }
 // Rails protect each flank without clipping the climbing corridor.
 for(const [i,[x1,z1,x2,z2]] of [[-1.042,-.658,-1.044,.671],[1.045,-.661,1.045,.664],[-1.031,-.674,1.035,-.677],[-1.030,.663,.026,.668],[.799,.668,1.036,.670]].entries()){
  const y=1.577-.025*H(i);
  roundwood(side,'Tay vịn hàng bên thấp',V(x1,y,z1),V(x2,y+.006,z2),.039,.035,'#9f8056',96+i,{bamboo:true});
 }
 for(const x of [.010,.799]){
  roundwood(side,'Cọc đầu tay vịn sát lối lên',V(x,.926,.664),V(x,1.576,.663),.035,.027,'#9c7e56',143+Math.round(x*10),{bamboo:true});
  band(V(x,1.540,.666),V(0,1,0),.045,.034,44+Math.round(x*10));
 }
 const screen=subGroup('Mê tre chắn gió chỉ ở lưng');
 const panel=meshData(),sx0=-.953,sx1=.959,sy0=1.014,sy1=1.521,sz=-.683,U=lite?27:53,W=lite?10:17;
 // Backing is a genuinely closed wind-break, below the open sightline.
 strip(panel,[[V(sx0,sy0,sz),V(sx1,sy0,sz)],[V(sx0,sy1,sz),V(sx1,sy1,sz)]],()=>paint('#9b794f'));
 mesh(screen,'Lớp tre bên trong mê lưng',panel,'#fff',.91,'bamboo');
 const weave=meshData();
 for(let rows=0;rows<2;rows++){
  const count=rows?U:W,Q=rows?W:U;
  for(let i=0;i<count;i++){
   const r=[],h=H(i,8+rows);
   for(let j=0;j<=2*Q;j++){
    const t=j/(2*Q),w=(i+.5)/count,d=.0086*Math.cos(Math.PI*(j*.50+i))*(rows?1:-1);
    r.push([-1,1].map(o=>{
     const v=w+o*.481/count,xx=lerp(sx0,sx1,rows?v:t),yy=lerp(sy0,sy1,rows?t:v);
     return V(xx,yy,sz+d+.0012*Math.sin(12*xx+yy+i));
    }));
   }
   const c=paint(['#b28b56','#a97f4e','#aa8253','#b5915c','#b8945e'][Math.floor(h*5)]);
   strip(weave,r,(ii,j)=>c.map(v=>v*(rows?.985:1.01)));
  }
 }
 mesh(screen,'Nan đứng ngang đan lóng mốt',weave,'#fff',.90,'bamboo');
 for(const y of [1.017,1.524])roundwood(screen,'Nẹp ngang ghì mê lưng',V(-1.009,y,sz-.011),V(1.011,y,sz-.013),.017,.014,'#947348',117+Math.round(y*10),{bamboo:true});
 for(const x of [-.949,.951]){
  roundwood(screen,'Nẹp dọc khóa mê lưng',V(x,1.013,sz-.013),V(x,1.526,sz-.013),.017,.014,'#a38152',125);
  for(const y of [1.100,1.232,1.399,1.517])band(V(x,y,sz),V(0,1,0),.026,.032,180+Math.round(x*3+y*16));
 }
 const ridgeY=3.443,eaveY=2.606;
 const top=(x,s,f,offset=0)=>{
  const ridgeWiggle=.016*Math.cos(x*1.8)-.007*Math.sin(x*4.9);
  const z=s*(1.122*f+.008*f*Math.sin(x*5.1+s));
  const mid=(ridgeY-eaveY)*f+.041*Math.sin(f*Math.PI);
  return V(x,ridgeY+ridgeWiggle-mid+offset,z);
 };
 roundwood(frame,'Đòn dông chính dưới sống mái',V(-1.380,3.403,0),V(1.377,3.403,.002),.054,.047,'#8b714c',668,{bamboo:true});
 for(const [ii,x] of [-1.092,-.699,-.268,.179,.613,1.078].entries()){
  for(const s of [-1,1]){
   const a=top(x,s,.009,-.085),e=top(x,s,1.01,-.042);
   roundwood(frame,'Kèo nghiêng đỡ mái',a,e,.040,.031,'#9d8156',596+ii*3+s,{bamboo:true});
   if(ii===0||ii===5){
    roundwood(frame,'Chống xiên đỉnh hồi nhà',V(x,2.858,s*.673),V(x,3.305,s*.091),.037,.031,'#97784e',801+ii*2+s,{bamboo:true});
   }
   band(along(a,e,.427),sub(e,a),.052,.038,115+ii*4+s);
  }
  const tp=top(x,1,.018,-.059);band(tp,V(1,0,0),.075,.045,61+ii);
  if(ii===0||ii===5)roundwood(frame,'Quá giang nối hai kèo hồi',V(x,2.846,-.723),V(x,2.846,.737),.047,.038,'#97734b',693+ii,{bamboo:true});
 }
 for(const s of [-1,1])for(const [i,f] of [.20,.43,.66,.86,.978].entries()){
  roundwood(frame,'Đòn tay tre nằm dưới liếp',top(-1.389,s,f,-.031),top(1.391,s,f,-.031),.032,.026,'#9c7e4f',680+i+s,{bamboo:true,follow:t=>top(lerp(-1.389,1.391,t),s,f,-.031)});
 }
 mesh(root,'Lạt siết đà, kèo, bậc và mê tre',rope,'#fff',.92,'bamboo');
 // Continuous compressed leaf backing gives the rolled/tucked lower ends a solid underside.
 const Ns=lite?27:54,roofColors=['#a28151','#997b4c','#987950','#a58559','#928054','#ac8b53','#a68755','#a99361','#8d7950'];
 for(const s of [-1,1]){
  const b=meshData(),rows=[];
  for(let j=0;j<=9;j++){
   const f=j/9*1.013,tx=1.381+.025*f;
   rows.push(Array.from({length:Ns},(_,k)=>{
    const x=lerp(-tx,tx,k/(Ns-1)),local=f+(j===9?.018*Math.sin(9.2*x):0);
    return top(x,s,local,-.010+.0022*Math.sin(14*x+j));
   }));
  }
  strip(b,rows,(i,j)=>paint('#8f744c',.91+.10*H(j,19)+.018*i));
  mesh(thatch,s>0?'Liếp lót ở mặt trước':'Liếp lót ở mặt sau',b,'#fff',.99,'leaf');
  // Laid starter course (independent of the open gable); closes incidental eave pinholes.
  const under=meshData(),underRows=[],UN=lite?24:42;
  for(const [ri,f] of [.895,.938,.984,1.020].entries()){
   underRows.push(Array.from({length:UN},(_,k)=>{
    const x=lerp(-1.401,1.401,k/(UN-1)),t=(ri===3?.008*Math.sin(14*x)+.005*Math.cos(29*x):0);
    return top(x,s,f+t,.004-.012*cap((f-.963)/.065)+.0026*Math.cos(8*x+ri));
   }));
  }
  strip(under,underRows,(ri,k)=>paint('#9a7a4e',.88+.072*H(k,88)+.020*ri));
  mesh(thatch,s>0?'Nẹp lá lót kín diềm trước':'Nẹp lá lót kín diềm sau',under,'#fff',.99,'leaf');
  // Actual overlapped blade shapes; exact separate courses remain editable.
  const nLeaf=lite?30:58,numCourses=lite?6:7,S=lite?3:6,across=lite?[-1,.0,1]:[-1,-.45,.0,.47,1];
  for(let c=0;c<numCourses;c++){
   const leaves=meshData();
   for(let j=0;j<nLeaf;j++){
    const seed=1333+c*181+j*3+s,a=H(seed),b=H(seed,2),tt=H(seed,4),tRoot=.025+c*(.805/(numCourses-1))+.008*(tt-.50),half=.030*64/nLeaf;
    const left=-1.419,right=1.412,xBase=lerp(left,right,(j+.5+(.45*(a-.5)+.39*(H(c+71,j)-.50)))/nLeaf);
    const blade=[];
    const reach= c===numCourses-1 ? .164+.052*tt+.025*Math.sin(j*.49) : .172+.078*b+.039*Math.sin(j*.42+c);
    const curve=(H(seed,6)-.50)*.091,fade=(H(seed,8)-.50)*.052;
    const color=paint(roofColors[Math.floor(H(seed,13)*roofColors.length)],.913+.121*H(seed,11)+.038*Math.sin(.95*c+.10));
    for(let i=0;i<=S;i++){
     const t=i/S,f=tRoot+reach*t,w=half*(.76+.41*Math.sin(Math.PI*t)*.97)*(i===S?(.14+.70*a):1);
     const dx=curve*t*t+fade*t;
     blade.push(across.map(u=>{
      const fold=.0113*(1-Math.abs(u))*(.52+.48*Math.sin(Math.PI*t));
      const sag=-(c===numCourses-1?.037:.019)*(t**4)*(a*.57+.37);
      const x=xBase+dx+u*w*(1+.15*Math.sin(4*t+c+seed));
      const rise=.016+.0061*(numCourses-c)+.004*H(seed,17)+fold+sag+.007*Math.sin(Math.PI*t+seed*.013)*u;
      return top(x,s,f,rise);
     }));
    }
    strip(leaves,blade,(i,k)=>{const t=i/S,q=across[k],mul=.945+.094*(1-Math.abs(q))-.104*(t**3)+.037*Math.sin((seed+7)*.79+t*5.0);
     return color.map(v=>v*mul)});
   }
   mesh(thatch,(s>0?'Mái trước · lớp lá ':'Mái sau · lớp lá ')+(c+1),leaves,'#fff',.985,'leaf');
  }
 }
 // Overlap ridge cover returns into both slopes and is laced to the actual ridge.
 const ridge=meshData(),rCols=['#9a7e53','#a88b5c','#ad8e57','#9f895a'];
 for(let j=0;j<(lite?29:43);j++){
  const N=lite?29:43,u=j/(N-1),x=lerp(-1.395,1.405,u)+.009*(H(j,56)-.5),w=.052+.013*H(j,41);
  const rows=[];
  for(let k=0;k<=6;k++){
   const r=-1+2*k/6,sgn=Math.sign(r)||1,f=Math.abs(r)*(.150+.024*H(j,k));
   const offset= .072-.017*Math.abs(r)**1.27+.006*Math.sin(u*29+r+H(j,33));
   rows.push([-.5,0,.5].map(a=>top(x+a*w+(.021*(H(j,6)-.5))*r,sgn,f,offset+.004*(1-Math.abs(a)*2))));
  }
  const rgb=paint(rCols[j%4]);strip(ridge,rows,(i,k)=>rgb.map(v=>v*(.965+.057*(k===1)-.022*Math.abs(3-i)/3)));
 }
 mesh(thatch,'Lá úp kín nóc, gối cả hai mái',ridge,'#fff',.98,'leaf');
 const pins=meshData();
 for(const x of [-1.09,-.70,-.27,.18,.61,1.08]){
  const p=[];
  for(let i=0;i<=12;i++){
   const t=i/12*TAU,q=Math.sin(t),s=Math.sign(Math.cos(t))||1,f=.058*Math.abs(Math.cos(t));
   p.push(top(x+.022*Math.cos(t+.9),s,f,.033+.044*q));
  }
  const r=paint('#7b603e');ropeInto(pins,p,.0055,6,false,()=>r);
 }
 mesh(thatch,'Lạt neo lá úp vào dông',pins,'#fff',.90,'bamboo');
 return root;
}
