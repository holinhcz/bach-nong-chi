// Chuồng trâu mái lá Nam Bộ. Metres, Y up, lối dắt trâu quay về +Z.
const dims=Object.freeze({width:3.81,length:4.00,ridge:3.36,frontClear:1.71,rearClear:1.17,stall:[2.34,2.84],roof:'Mái lá và bộ kèo'});
export {dims};
const memory=new WeakMap(), pi=Math.PI, lerp=(a,b,t)=>a+(b-a)*t;
const rand=(i,j,k=0)=>{
 let h=Math.imul(i+31+k*211,3674651)^Math.imul(j+117,23413747);h=Math.imul(h^(h>>>14),0x45d9f3b);
 return ((h^(h>>>15))>>>0)/4294967295;
};
function shadeMaps(T){
 if(memory.has(T))return memory.get(T);
 const N=256, wrap=(x,n)=>(x+n*100)%n, out={};
 function sample(x,y,a,b,seed){
  const u=x*a,v=y*b,i=Math.floor(u),j=Math.floor(v);let p=u-i,q=v-j;p=p*p*(3-2*p);q=q*q*(3-2*q);
  const R=(x,y)=>rand(wrap(x,a),wrap(y,b),seed);
  return lerp(lerp(R(i,j),R(i+1,j),p),lerp(R(i,j+1),R(i+1,j+1),p),q)-.5;
 }
 for(const kind of ['gỗ','lá','vữa','tre']){
  const buf=new Uint8Array(N*N*4);
  for(let y=0;y<N;y++)for(let x=0;x<N;x++){
   const u=x/N,v=y/N,p=(y*N+x)*4,w=sample(u,v,6,6,1),n=rand(x,y,6)-.5;
   let q=217;
   if(kind==='lá'){
    const t=v+.013*Math.sin(pi*2*u)+.024*sample(u,v,7,12,2);
    const fiber=sample(u,t,11,113,8),vein=sample(u,t,5,27,5);
    const ridge=Math.pow(.5+.5*Math.cos(2*pi*(t*31+.37*sample(u,v,5,27,4))),7);
    q+=11*w+15*fiber+17*vein-9*ridge+4*n;
   } else if(kind==='gỗ'||kind==='tre'){
    const t=v+.034*Math.cos(pi*2*u)+.079*sample(u,v,3,5,5);
    q+=21*sample(u,t,7,48,7)+12*sample(u,t,12,87,5)+16*w+5*n
      -10*Math.pow(.5+.5*Math.cos(2*pi*(t*32+.5*sample(u,v,8,25,4))),8);
   } else q+=14*w+18*sample(u,v,27,25,3)+9*n;
   buf[p]=Math.max(0,Math.min(255,Math.round(q+7)));
   buf[p+1]=Math.max(0,Math.min(255,Math.round(q+3)));buf[p+2]=Math.max(0,Math.min(255,Math.round(q)));buf[p+3]=255;
  }
  const t=new T.DataTexture(buf,N,N,T.RGBAFormat);t.name='Chuồng · '+kind;t.colorSpace=T.SRGBColorSpace;
  t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;
  t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;out[kind]=t;
 }
 memory.set(T,out);return out;
}
export function build(T,id,{basic=false,light=false}={}){
 const root=new T.Group();root.name=id||'chuong-trau-mai-la';
 root.userData={lidName:dims.roof,lidLabel:'Nhấc mái',lidCloseLabel:'Đậy mái'};
 const group=(n)=>{const g=new T.Group();g.name=n;root.add(g);return g;};
 const base=group('Nền dốc và lối đi'),post=group('Cột, giằng, khung bao'),rails=group('Rào, chốt và cánh mở'),
       feed=group('Máng trũng bắt cố định'),roof=group(dims.roof);
 const maps=basic?{}:shadeMaps(T), low=basic||light;
 const P={
  earth:[0xa38b6b,'vữa',.97], cut:[0x89775f,'vữa',.97], drain:[0x74644d,'vữa',.96],
  footing:[0xaaa18a,'vữa',.92], aggregate:[0x817c6e,'vữa',.94], 
  post:[0x89684a,'gỗ',.82], postDark:[0x7a5e46,'gỗ',.87],
  rail:[0x987956,'gỗ',.83], railLight:[0x9c805e,'gỗ',.84], end:[0x715741,'gỗ',.92],
  bamboo:[0xa89262,'tre',.86], node:[0x927849,'tre',.93], rafter:[0x886e4b,'gỗ',.9],
  leaf0:[0xb39f72,'lá',.96],leaf1:[0xa89265,'lá',.97],leaf2:[0xae996b,'lá',.96],
  leaf3:[0xb9a779,'lá',.93],leaf4:[0x9e885d,'lá',.96],tip:[0x86744e,'lá',.97],
  trough:[0x9a9581,'vữa',.9],rim:[0xb0a993,'vữa',.87],inner:[0x777b68,'vữa',.94],
  rope:[0x8e7956,null,.91], iron:[0x53554e,null,.88], dark:[0x504b3c,null,.94], hook:[0x847b64,null,.78]
 };
 const M={};
 for(const [k,[color,f,r]] of Object.entries(P)){
  const cfg={color,side:T.DoubleSide,...(!basic&&f?{map:maps[f]}:null)};
  const m=basic?new T.MeshBasicMaterial(cfg):new T.MeshStandardMaterial({...cfg,roughness:r,metalness:k==='iron'?.17:0});
  m.name=k+' · '+(f||'chi tiết');M[k]=m;
 }
 const G=(n,k,g,p,target)=>{
  const m=new T.Mesh(g,M[k]);m.name=n;if(p)m.position.set(...p);target.add(m);return m;
 };
 function beveled(d,r=.008){
  const [w,h,l]=d;r=Math.min(r,w*.19,h*.19,l*.19);
  const W=w*.5-r,H=h*.5-r,s=new T.Shape();
  s.moveTo(-W,-H);s.lineTo(W,-H);s.lineTo(W,H);s.lineTo(-W,H);s.lineTo(-W,-H);
  const mesh=new T.ExtrudeGeometry(s,{depth:l-2*r,bevelThickness:r,bevelSize:r,bevelSegments:low?1:2,curveSegments:1,steps:1});
  mesh.translate(0,0,-l*.5+r);mesh.clearGroups();return mesh;
 }
 function mapUV(g,axis,seed=0){
  const L=g.getAttribute('position'),N=g.getAttribute('normal'),map=new Float32Array(L.count*2),V=[0,1,2].filter(i=>i!==axis);
  for(let i=0;i<L.count;i++){
   let c=[L.getX(i),L.getY(i),L.getZ(i)],n=[N.getX(i),N.getY(i),N.getZ(i)],k=Math.abs(n[V[0]])>Math.abs(n[V[1]])?V[1]:V[0];
   map[2*i]=c[axis]/.94+seed*.123;map[2*i+1]=c[k]/.22+seed*.042;
  }
  g.setAttribute('uv',new T.BufferAttribute(map,2));return g;
 }
 function box(n,k,p,d,r,ctx,axis=2,i=0){
  return G(n,k,mapUV(beveled(d,r),axis,i),p,ctx);
 }
 function beam(n,k,a,b,w,h,ctx,i=0){
  const A=new T.Vector3(...a),B=new T.Vector3(...b),D=B.clone().sub(A);
  const g=mapUV(beveled([w,h,D.length()],.0055),2,i);
  const o=G(n,k,g,A.addScaledVector(D,.5).toArray(),ctx);
  o.quaternion.setFromUnitVectors(new T.Vector3(0,0,1),D.normalize());
  return o;
 }
 function cyl(n,k,a,b,r1,r2,ctx,seg=low?7:11){
  const A=new T.Vector3(...a),B=new T.Vector3(...b),D=B.clone().sub(A);
  const g=new T.CylinderGeometry(r2,r1,D.length(),seg,1);g.rotateZ(pi/2);
  mapUV(g,0,Math.floor((A.x+A.y+A.z)*58));
  const o=G(n,k,g,A.addScaledVector(D,.5).toArray(),ctx);
  o.quaternion.setFromUnitVectors(new T.Vector3(-1,0,0),D.normalize());return o;
 }
 function sheet(n,k,vertices,faces,ctx,uv=null){
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(vertices.flat(),3));
  const tris=[];for(const f of faces)for(let i=2;i<f.length;i++)tris.push(f[0],f[i-1],f[i]);
  g.setIndex(tris);g.computeVertexNormals();
  if(uv)g.setAttribute('uv',new T.Float32BufferAttribute(uv.flat(),2));else mapUV(g,2,0);
  return G(n,k,g,null,ctx);
 }
 function flatten(n,k,arcs,ctx){
  const N=arcs[0].length,v=arcs.flat(),f=[];
  for(let a=1;a<arcs.length;a++)for(let j=1;j<N;j++){
   const i=a*N+j;f.push([i-N-1,i-N,i,i-1]);
  }
  const surfaceUV=arcs.flatMap(row=>row.map(([x,y,z],j)=>[j/(N-1)*2.6,y*3.7]));
  return sheet(n,k,v,f,ctx,surfaceUV);
 }
 function ropeLoop(n,a,b,width,ctx,turns=3){
  const A=new T.Vector3(...a),B=new T.Vector3(...b),dir=B.clone().sub(A).normalize(),tol=width*.15;
  const U=new T.Vector3().crossVectors(dir,new T.Vector3(.31,1,1)).normalize();
  const V=new T.Vector3().crossVectors(dir,U).normalize(),curve=[];
  for(let i=0;i<=turns*11;i++){
   const t=i/(turns*11),phi=t*turns*2*pi;
   curve.push(A.clone().lerp(B,t).addScaledVector(U,Math.cos(phi)*width).addScaledVector(V,Math.sin(phi)*width));
  }
  const mesh=new T.TubeGeometry(new T.CatmullRomCurve3(curve),turns*9,tol,low?4:5,false);
  G(n,'rope',mesh,null,ctx);
 }
 // 1:70 longitudinal runoff and ~1:150 lateral fall. The dark drain is
 // geometry recessed into the floor edge, not a line painted on top.
 const flat=(x,z)=>.135+.046*(z+1.46)/2.92-.019*(x+1.33)/2.66;
 function recess(x,z){
  const D=Math.max(0,1-Math.abs(x-.91)/.078);
  return flat(x,z)-.065*D*Math.max(0,Math.min(1,(-z-.69)/.69));
 }
 const xs=[-1.35,-1.02,-.25,.51,.832,.866,.91,.954,.988,1.35],
       zs=[-1.46,-1.37,-1.22,-1.03,-.71,.16,.84,1.46],v=[],f=[],uv=[];
 for(let j=0;j<zs.length;j++)for(let i=0;i<xs.length;i++){
  const x=xs[i],z=zs[j],n=v.length;v.push([x,recess(x,z),z]);uv.push([x*.75,z*.72]);
  if(i&&j)f.push([n-xs.length-1,n-1,n,n-xs.length]);
 }
 sheet('Nền đất nện có dốc','earth',v,f,base,uv);
 function edge(n,points){
  flatten(n,'cut',[points,points.map(([x,y,z])=>[x,0,z])],base);
 }
 edge('Mép sau hở miệng thoát nước',xs.map(x=>[x,recess(x,-1.46),-1.46]));
 edge('Mép nền mặt trước',xs.map(x=>[x,recess(x,1.46),1.46]));
 for(const x of [-1.35,1.35])edge('Mép bên nền cao',zs.map(z=>[x,recess(x,z),z]));
 sheet('Đáy đất underside đóng kín','cut',[[-1.35,0,-1.46],[-1.35,0,1.46],[1.35,0,1.46],[1.35,0,-1.46]],[[0,1,2,3]],base);
 function ramp(n,x0,x1,z0,za){
  const A=[x0,flat(x0,z0)+.001,z0],B=[x1,flat(x1,z0)+.001,z0],C=[x1,0,za],D=[x0,0,za];
  sheet(n,'earth',[A,B,C,D,[x0,0,z0],[x1,0,z0]],[[0,1,2,3],[4,0,3],[1,5,2],[2,5,4,3]],base,[[0,0],[1,0],[1,.6],[0,.6],[0,0],[1,0]]);
 }
 ramp('Dốc êm cửa trước',-.89,.87,1.46,1.93);
 ramp('Dốc nhỏ cửa dọn phía sau',-.67,.52,-1.46,-1.79);
 const drainA=[.908,recess(.91,-1.456)+.001,-1.459],drainB=[.908,.018,-1.712];
 sheet('Máng nước ngắn nối miệng xả','drain',[
  [.866,.109,-1.456],drainA,[.952,.109,-1.456],[.961,.042,-1.738],drainB,[.858,.043,-1.738]
 ],[[0,1,4,5],[1,2,3,4]],base);
 for(const s of [-1,1]){
  const a=[.906+s*.072,.077,-1.48],b=[.906+s*.067,.030,-1.747];
  beam('Gờ đá máng xả','aggregate',a,b,.031,.044,base,s);
 }
 // Six square pegged posts carry full-height wall rails and their footings.
 for(const s of [-1,1])for(let j=0;j<3;j++){
  const x=s*1.255,z=[-1.325,0,1.325][j],y=flat(x,z);
  box('Bệ xây đỡ cột','footing',[x,y+.022,z],[.228,.120,.237],.017,base,2,j+s);
  box('Đế cột phủ vữa','aggregate',[x,y+.076,z],[.180,.034,.179],.009,base,2,j+s);
  box('Cột gỗ dựng '+(s<0?'trái ':'phải ')+(j+1),j%2?'postDark':'post',[x,(y+.082+2.417)/2,z],[.143,2.417-y-.082,.145],.012,post,1,j*3+s);
  for(const y2 of [.63,1.02,2.16]){
   cyl('Chốt xuyên đầu mộng','end',[x+s*.068,y2,z],[x+s*.077,y2,z],.012,.012,post,9);
  }
 }
 for(const s of [-1,1]){
  // Long crown sits on post shoulders; knee braces resist sideways racking.
  box('Xà dọc kê đầu cột','post',[s*1.254,2.385,0],[.148,.135,3.195],.012,post,2,s);
  for(const z of [-1.325,1.325]){
   const d=Math.sign(z);
   beam('Giằng xiên đầu hồi','rail',[s*1.254,2.045,z],[s*.755,2.348,z],.088,.081,post,s);
   beam('Giằng hông đầu cột','rail',[s*1.254,1.923,z],[s*1.254,2.355,z-d*.54],.080,.085,post,s);
  }
 }
 for(const z of [-1.325,0,1.325])box('Xà ngang trên khung','postDark',[0,2.363,z],[2.656,.117,.124],.010,post,0,z*7);
 // Fence heights leave air all the way to eaves; openings are built in.
 for(const s of [-1,1]){
  for(const y of [.638,1.021]){
   for(const z of [-.668,.668]){
    box('Thanh chắn hông gỗ đặc','rail',[s*1.162,y,z],[.059,.102,1.356],.007,rails,2,z*50+s);
   }
  }
  for(const z of [-1.016,-.585,.585,1.016])
   box('Nan hông thưa','railLight',[s*1.183,.813,z],[.043,.521,.102],.007,rails,1,z*40+s);
 }
 for(const front of [-1,1]){
  const z=front*1.331;
  const margin=front===1?[-.931,.857]:[-.680,.570];
  for(const s of [-1,1]){
   const inX=margin[s===1?1:0],x=s*1.26;
   for(const y of [.643,1.017])
    box('Thành ngắn sát cửa','rail',[(x+inX)*.5,y,z],[Math.abs(x-inX)+.032,.090,.055],.006,rails,0,front*17);
   box('Cọc khung cửa lửng','postDark',[inX,.646,z],[.077,.981,.080],.009,rails,1,front*13+s);
   for(const y of [.43,1.00])
    cyl('Chốt khung lối ra','iron',[inX,y,z-front*.04],[inX,y,z+front*.042],.012,.011,rails,8);
  }
  // Full rear leaf and two front halves have their correct running
  // length; both front halves rest inboard with the trough set behind them.
  for(const side of (front===1?[-1,1]:[-1])){
   const at=margin[side===1?1:0],x=at+side*.058,l=front===1?.907:1.194;
   for(const y of [.532,.904])
    box('Thanh cánh cửa đang mở','railLight',[x,y,z-front*l*.50],[.056,.081,l],.007,rails,2,front*13+side);
   for(const d of [.077,l-.092])
    box('Đố giữ cánh','rail',[x,.720,z-front*d],[.061,.480,.069],.005,rails,1,front*21+side);
   beam('Chống võng cánh','post',[x,.548,z-front*.07],[x,.890,z-front*(l-.08)],.044,.061,rails,front+side);
   for(const y of [.537,.896]){
    cyl('Bạc lề dựng đứng','iron',[at+side*.029,y-.055,z],[at+side*.029,y+.052,z],.018,.018,rails,9);
    box('Tai giữ bản lề','iron',[at+side*.058,y,z-front*.047],[.050,.064,.113],.004,rails,2,front+side);
   }
  }
 }
 // Hollow trough with rolled-over rim, in two concrete saddles. Its lowest
 // interior has its own fall and plug, separate from the ground drain.
 function rounded(w,l,r,x,y,z,rev=false){
  const n=low?4:6,pts=[];
  for(const [s,t,a] of [[1,-1,-pi/2],[1,1,0],[-1,1,pi/2],[-1,-1,pi]]){
   for(let i=0;i<n;i++){
    const th=a+(pi/2)*i/(n-1);
    pts.push([x+s*(w*.5-r)+r*Math.cos(th),y,z+t*(l*.5-r)+r*Math.sin(th)]);
   }
  }
  if(rev)pts.reverse();pts.push(pts[0]);return pts;
 }
 const X=.934,Z=-.036;
 for(const q of [-.27,.28]){
  const z=Z+q,f=flat(X,z);
  box('Gối máng gắn nền','footing',[X,(f+.389)*.5,z],[.358,.389-f,.142],.023,feed,2,q*10);
  box('Bản đỡ đúc liền gối','trough',[X,.389,z],[.412,.049,.190],.013,feed,2,q*11);
 }
 const outer=[[.342,.790,.045,.392],[.402,.852,.050,.438],[.427,.883,.058,.570],[.432,.887,.060,.595]];
 const mouth=[[.435,.888,.060,.595],[.412,.864,.056,.609],[.351,.804,.047,.608],[.338,.790,.047,.593]];
 const well=[[.338,.790,.047,.593],[.302,.754,.046,.542],[.261,.708,.040,.456],[.259,.706,.040,.441]];
 const outline=(r)=>r.map(([w,l,u,y])=>rounded(w,l,u,X,y,Z));
 flatten('Vỏ máng vữa dày','trough',outline(outer),feed);
 flatten('Miệng máng bo dùng được','rim',outline(mouth),feed);
 flatten('Lòng máng nghiêng nhẹ','inner',outline(well).map((row,i)=>row.map(p=>[p[0],p[1]+(i/3)*(p[2]-Z)*.013,p[2]])),feed);
 sheet('Đáy máng kín','inner',outline(well).at(-1).slice(0,-1).map(p=>[p[0],p[1]+(p[2]-Z)*.013,p[2]]),[Array.from({length:outline(well).at(-1).length-1},(_,k)=>k)],feed);
 cyl('Nút thoát đáy máng','dark',[X,.433,Z-.292],[X,.446,Z-.292],.015,.015,feed,11);
 const link=new T.TorusGeometry(.039,.0076,low?6:9,low?12:19);
 G('Khuyên buộc trâu cố định','iron',link,[1.111,.994,-.449],feed).rotation.y=pi/2;
 for(const yy of [.951,1.037]){
  G('Chân khuyên bắt sát vào rào','iron',beveled([.036,.025,.027],.004),[1.122,yy,-.449],feed);
 }
 // Jointed timber trusses and split bamboo battens are part of the roof.
 const topY=d=>3.257-.525*d;
 for(const z of [-1.325,0,1.325]){
  for(const s of [-1,1]){
   beam('Kèo gỗ ép chân mái','rafter',[s*.018,3.210,z],[s*1.775,2.292,z],.104,.104,roof,z*10+s);
   box('Nêm gỗ kê chân kèo','rafter',[s*1.253,2.482,z],[.124,.074,.105],.006,roof,2,z*12+s);
   beam('Kèo chống nén','rafter',[s*.22,2.412,z],[s*.816,2.794,z],.071,.073,roof,z*10+s);
  }
  beam('Cột trụ đỉnh kèo','postDark',[0,2.416,z],[0,3.195,z],.090,.091,roof,z*9);
 }
 cyl('Đòn dông gỗ','rafter',[0,3.257,-1.86],[0,3.257,1.86],.064,.060,roof);
 for(const s of [-1,1])for(let i=1;i<=7;i++){
  const d=i*.244;
  cyl('Đòn tay tre đỡ tầng lá','bamboo',[s*d,topY(d)-.019,-1.906],[s*d,topY(d)-.019,1.906],.026,.025,roof);
  if(!low)for(const z of [-1.325,0,1.325]){
   ropeLoop('Lạt buộc đòn tay',[s*d,topY(d)-.019,z-.018],[s*d,topY(d)-.019,z+.018],.029,roof,2);
  }
 }
 // The independent leaf ribbons are shaped and staggered, from eave to ridge.
 // Seven skins overlap; no ground shadow or solid speckle-block impostor.
 const N=low?26:41,courses=7, bins=[];
 for(let s=0;s<=1;s++)for(let c=0;c<courses;c++)for(let tone=0;tone<5;tone++)
  bins.push({v:[],f:[],uv:[]});
 for(const sign of [-1,1])for(let c=0;c<courses;c++)for(let i=0;i<N;i++){
  const tone=Math.floor(rand(i,c,72+sign)*5),b=bins[((sign>0?1:0)*courses+c)*5+tone];
  const d0=.045+c*.238;
  const len=.265+.118*rand(i,c,9+sign)+(c===courses-1?.082:0);
  const dEnd=Math.min(1.812+rand(i,1,9+sign)*.075,d0+len+(c===courses-1?.08:0));
  const step=3.816/N,z0=-1.905+(i+.48+(c%2)*.17)*step,shift=(rand(i,c,13+sign)-.5)*.032;
  const width=step*(1.33+.23*rand(i,c,7+sign));
  const wav=.72+.39*rand(i,c,11+sign);
  const rows=low?4:6,cols=low?3:5,start=b.v.length;
  for(let a=0;a<=rows;a++)for(let j=0;j<=cols;j++){
   const t=a/rows,w=(j/cols)*2-1,st=w*w,q=lerp(d0,dEnd,t);
   const edge=(rand(i,a+c,12+sign)-.5)*.018*Math.pow(t,4);
   const x=sign*(q+edge+(j%2?.018:-.023)*Math.pow(t,6));
   // Ribbons arch over the lower one; the exposed edge curls downward.
   const y=topY(q)+.068+.014*(courses-c)/courses+.023*Math.sin(t*pi)-.026*Math.pow(t,9)*wav +
      (.006*Math.cos(3*pi*w)-.010*st)*Math.sin(pi*(.2+.77*t));
   const z=z0+(w*width*.5)*(1+.045*t-.22*t**6)+shift*t+.019*Math.sin(c+i)*t*(1-t);
   const n=b.v.length;
   b.v.push([x,y,z]);b.uv.push([q*.82+(i%7)*.133, j/cols*.23+i*.09+c*.042]);
   if(a&&j)b.f.push([n-cols-2,n-cols-1,n,n-1]);
  }
 }
 for(let s=0;s<=1;s++)for(let c=0;c<courses;c++)for(let tone=0;tone<5;tone++){
  const b=bins[(s*courses+c)*5+tone];if(!b.v.length)continue;
  sheet('Tầng lá '+(c+1)+(s?' phải ':' trái ')+(tone+1),'leaf'+tone,b.v,b.f,roof,b.uv);
 }
 // Folded ridge bundles close the gap while showing their overlapping cuts.
 const ridgeN=low?14:24;
 for(let i=0;i<ridgeN;i++){
  const v=[],f=[],uv=[],n=low?8:13,half=.116+.025*rand(i,8,48),z=-1.925+(i+.47)*3.86/ridgeN,span=3.86/ridgeN*1.31;
  for(let j=0;j<=n;j++)for(let r=0;r<3;r++){
   const w=2*j/n-1,q=Math.abs(w),i0=v.length,X=half*w+(r-1)*.014*Math.sin(i);
   v.push([X,3.346-.100*q+.012*(1-q*q)-.006*(r%2)+.005*Math.sin(3*i+j),z+(r-1)*span*.50+.015*w]);
   uv.push([j/n,i*.171+r/7]);if(j&&r)f.push([i0-4,i0-3,i0,i0-1]);
  }
  sheet('Múi lá phủ nóc '+(i+1),'leaf'+[1,0,2,3,1][i%5],v,f,roof,uv);
 }
 // Frayed eave strips stay localized at exposed cuts and vary in length.
 if(!low)for(const s of [-1,1]){
  const v=[],f=[],uv=[];
  for(let i=0;i<N*3;i++){
   const z=-1.92+3.84*(i+.31)/(N*3),a=rand(i,s,99),d=1.769+.052*a,y=topY(d)+.046+.022*a;
   const G=v.length,q=.023+.055*rand(i,17,65);
   v.push([s*d,y,z-.010],[s*(d+.028),y-.013,z+.010],[s*(d+q),y-.039-.014*a,z+.004]);
   uv.push([.2,i*.31],[.3,i*.31+.13],[.5,i*.31+.08]);f.push([G,G+1,G+2]);
  }
  sheet('Xơ lá non dựng mép','tip',v,f,roof,uv);
 }
 return root;
}
