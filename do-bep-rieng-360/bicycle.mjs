/** Rural utility bicycle. Scale in meters. Front on +X, drive on +Z. */
export function build(T,id,{basic=false}={}){
 if(id!=='xe-dap')throw new RangeError(id);
 const v=(x,y,z)=>new T.Vector3(x,y,z),A=T.MathUtils.degToRad;
 const root=new T.Group();root.name='Xe đạp sườn thép đi chợ';
 const batch=new Map(),up=v(0,1,0),tau=2*Math.PI;
 const mat=(name,color,rough=.65,metal=.0,extra={})=>{
  const m=new T.MeshStandardMaterial({color,roughness:rough,metalness:basic?0:metal,...extra});m.name=name;return m;
 };
 const paint=mat('Sơn men xanh chai đã cũ',0x376456,.69,.19);
 const paintEdge=mat('Sơn viền xanh đậm',0x294f44,.68,.16);
 const rubber=mat('Cao su đen nhám',0x242622,.89);
 const rubberEdge=mat('Vân hông lốp',0x383934,.85);
 const alloy=mat('Thép xám xước',0x9a9d92,.65,.42);
 const polish=mat('Thép sáng đã dùng',0xc2c2b3,.54,.45);
 const iron=mat('Thép xám đậm',0x50514a,.71,.43);
 const basket=mat('Lưới giỏ thép sơn nâu khói',0x594d39,.80,.26);
 const saddle=mat('Da yên nâu sẫm',0x51352a,.82);
 const seam=mat('Viền may yên',0x241d18,.89);
 const accent=mat('Vòng sơn vàng kem',0xe6c68c,.65);
 const lamp=mat('Kính đèn màu ngà',0xeee3bc,.44);
 const red=mat('Phản quang đỏ sau baga',0x913329,.56);
 const amber=mat('Phản quang vàng bàn đạp',0xd5963f,.61);
 const shield=mat('Chắn bùn thép sơn xanh',0x4c7560,.68,.23,{side:T.DoubleSide});
 const make=(g,name)=>{const o=new T.Group();o.name=name;g.add(o);return o;};
 function mesh(g,name,geo,m){const o=new T.Mesh(geo,m);o.name=name;g.add(o);return o;}
 function record(g,name,m,geo){
  let h=batch.get(g);if(!h){h=new Map();batch.set(g,h);}
  const k=name+'|'+m.uuid;let set=h.get(k);if(!set){set=[name,m,[]];h.set(k,set);}set[2].push(geo);
 }
 const rod=(g,name,p,q,r,m,r2=r,n=basic?5:8)=>{
  p=Array.isArray(p)?v(...p):p;q=Array.isArray(q)?v(...q):q;
  const d=q.clone().sub(p);if(d.length()<1e-5)return;
  const geo=new T.CylinderGeometry(r2,r,d.length(),n,1,false);
  const M=new T.Matrix4().compose(p.clone().lerp(q,.5),new T.Quaternion().setFromUnitVectors(up,d.normalize()),v(1,1,1));
  geo.applyMatrix4(M);record(g,name,m,geo);
 };
 function pipe(g,name,points,r,m,s=20){
  const path=new T.CatmullRomCurve3(points.map(p=>v(...p)));
  record(g,name,m,new T.TubeGeometry(path,basic?Math.ceil(s*.67):s,r,basic?5:8,false));
 }
 function box(g,name,p,s,m){
  const geo=new T.BoxGeometry(...s);geo.translate(...p);record(g,name,m,geo);
 }
 function tor(g,name,p,R,r,m,z=1,ax='z'){
  const k=new T.TorusGeometry(R,r,basic?5:8,basic?52:88);
  k.scale(1,1,z);if(ax==='y')k.rotateX(-Math.PI/2);k.translate(...p);record(g,name,m,k);
 }
 function join(list){
  const p=[],n=[],ix=[];let base=0;
  for(const g of list){const pp=g.attributes.position.array,nn=g.attributes.normal.array;
   for(let i=0;i<pp.length;i++){p.push(pp[i]);n.push(nn[i]);}
   if(g.index)for(const i of g.index.array)ix.push(i+base);else for(let i=0;i<pp.length/3;i++)ix.push(base+i);
   base+=pp.length/3;g.dispose();
  }
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setIndex(ix);return g;
 }
 const rear=-.565,front=.565,H=.333,R=.313,B=[-.072,.306,0],headL=[.398,.722,0],headU=[.329,.937,0];
 const seatLow=[-.224,.754,0],seatHigh=[-.266,.889,0];
 // Coordinates shared by each arm, frame mount and brake cable.
 const brake=(x,a)=>{const c=Math.cos(A(a)),u=Math.sin(A(a));return (r,z=0,d=0)=>[x+r*c-d*u,H+r*u+d*c,z];};
 const frontBrake=brake(front,111),rearBrake=brake(rear,53);

 const f=make(root,'Khung thép thấp và mối nối');
 rod(f,'Ống yên',B,seatLow,.017,paint,.016,12);
 rod(f,'Ống cổ lái',headL,headU,.024,paint,.022,14);
 pipe(f,'Ống chéo chịu lực',[[.397,.738,0],[.291,.607,0],[.091,.409,0],B],.021,paint,26);
 pipe(f,'Ống bước qua uốn thấp',[[.352,.865,0],[.249,.734,0],[.085,.633,0],[-.084,.586,0],[-.169,.586,0]],.014,paint,30);
 rod(f,'Ống trục giữa',[B[0],B[1],-.050],[B[0],B[1],.052],.030,paint,.030,14);
 for(const side of [-1,1]){
  const z=side;
  pipe(f,'Càng ngang sau',[[rear,H,.051*z],[-.437,.307,.066*z],[-.225,.287,.061*z],[B[0]-.016,B[1],.046*z]],.0115,paint,16);
  pipe(f,'Càng đứng sau',[[rear,H,.053*z],[-.454,.463,.057*z],[-.318,.661,.035*z],[-.237,.747,.014*z]],.0095,paint,15);
  rod(f,'Tai giữ trục sau',[rear-.014,H,.047*z],[rear-.014,H,.064*z],.024,paint,.020,10);
 }
 for(const k of [.07,.91]){
  const p=v(...headL).lerp(v(...headU),k),d=v(...headU).sub(v(...headL)).normalize();
  rod(f,'Viền đầu cổ lái',p.clone().addScaledVector(d,-.004),p.clone().addScaledVector(d,.004),.0247,accent,.0247,14);
 }
 const fork=make(root,'Phuộc trước và tay lái');
 rod(fork,'Chụp đỉnh phuộc',[.405,.700,-.052],[.405,.700,.052],.017,paint,.017,10);
 for(const z of [-1,1]){
  pipe(fork,'Phuộc trước cong',[[.401,.718,.027*z],[.414,.660,.051*z],[.460,.493,.054*z],[.508,.374,.054*z],[front,H,.049*z]],.013,paint,27);
  rod(fork,'Tai trước',[front,H,.046*z],[front,H,.059*z],.018,paint,.017,10);
 }
 rod(fork,'Pô tăng thép',[.333,.919,0],[.303,1.035,0],.012,polish,.012,12);
 pipe(fork,'Ghi đông vòng về sau',[[.239,1.071,-.290],[.287,1.086,-.229],[.337,1.069,-.129],[.302,1.035,0],[.337,1.069,.129],[.287,1.086,.229],[.239,1.071,.290]],.0108,polish,32);
 for(const z of [-1,1]){
  rod(fork,'Nắm cao su có gờ',[.245,1.073,.281*z],[.289,1.086,.226*z],.017,rubber,.017,10);
  for(let i=0;i<5;i++){
   const k=.12+i*.18,p=v(.245,1.073,.281*z).lerp(v(.289,1.086,.226*z),k),d=v(.289,1.086,.226*z).sub(v(.245,1.073,.281*z)).normalize();
   rod(fork,'Gân nắm cao su',p.clone().addScaledVector(d,-.0013),p.clone().addScaledVector(d,.0013),.0178,rubberEdge,.0178,9);
  }
  pipe(fork,'Tay phanh',[[.306,1.082,.211*z],[.337,1.072,.223*z],[.298,1.062,.272*z]],.006,alloy,10);
 }
 pipe(fork,'Dây phanh trước',[[.307,1.08,.202],[.463,1.032,.136],[.484,.865,.090],[.438,.751,.041],frontBrake(.392,.009)],.0025,iron,27);
 pipe(fork,'Dây phanh sau',[[.306,1.08,-.209],[.472,.968,-.083],[.389,.815,-.038],[.104,.650,-.021],[-.183,.596,-.030],[-.268,.684,-.033],rearBrake(.393,-.009)],.0028,iron,34);
 // Rims and crossed spokes are separate editable sections, centered on the actual axles.
 for(const x of [rear,front]){
  const w=make(root,x===rear?'Bánh sau 26 inch':'Bánh trước 26 inch');
  tor(w,'Lốp cao su', [x,H,0],R,.020,rubber,.92);
  for(const z of [-1,1]){
   tor(w,'Gờ hông lốp',[x,H,.0114*z],.318,.0044,rubberEdge,.64);
   tor(w,'Vành thép bạc',[x,H,.0113*z],.291,.0075,alloy,.83);
   tor(w,'Mép vành đánh sáng',[x,H,.014*z],.297,.0025,polish,.68);
   rod(w,'Bích nan hoa',[x,H,.027*z],[x,H,.037*z],.026,alloy,.026,14);
   rod(w,'Đai ốc trục',[x,H,.051*z],[x,H,.060*z],.012,iron,.012,6);
  }
  rod(w,'Moay-ơ',[x,H,-.045],[x,H,.045],.015,alloy,.015,14);
  rod(w,'Trục bánh',[x,H,-.065],[x,H,.065],.0054,iron,.0054,8);
  const n=basic?28:36;
  for(let i=0;i<n;i++){
   const a=i*tau/n,z=i%2?-.032:.032,b=a+((i%4===0||i%4===3)?1:-1)*.50;
   const p=[x+.024*Math.cos(b),H+.024*Math.sin(b),z],q=[x+.287*Math.cos(a),H+.287*Math.sin(a),Math.sign(z)*.005];
   rod(w,'Nan hoa đan chéo',p,q,basic?.00116:.00138,polish,basic?.00116:.00129,basic?4:6);
   if(!basic){const end=v(...q),p2=end.clone().lerp(v(...p),.029);rod(w,'Núm nan hoa',end,p2,.0022,alloy,.0022,6);}
  }
  const a=x===rear?4.24:5.22;
  rod(w,'Van bơm',[x+.287*Math.cos(a),H+.287*Math.sin(a),0],[x+.272*Math.cos(a),H+.272*Math.sin(a),0],.0032,iron,.0029,7);
 }
 const mud=make(root,'Chắn bùn và thanh chống');
 function mudguard(x,a0,a1){
  const points=[],i=[],n=basic?32:61;
  const section=[[-.028,.348],[-.021,.355],[-.010,.360],[0,.361],[.010,.360],[.021,.355],[.028,.348],[.027,.346],[.020,.353],[0,.358],[-.020,.353],[-.027,.346]];
  const k=section.length;
  for(let j=0;j<=n;j++){
   const a=A(T.MathUtils.lerp(a0,a1,j/n)),co=Math.cos(a),si=Math.sin(a);
   for(const [z,r] of section)points.push(x+co*r,H+si*r,z);
   if(j>0)for(let q=0;q<k;q++){
    const u=(j-1)*k+q,v0=(j-1)*k+(q+1)%k;i.push(u,v0,u+k,v0,v0+k,u+k);
   }
  }
  i.push(...[0,n*k].flatMap(b=>Array.from({length:k-2},(_,j)=>[b,b+j+1,b+j+2]).flat()));
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(points,3));g.setIndex(i);g.computeVertexNormals();
  mesh(mud,'Vòm chắn bùn gấp mép',g,shield);
  for(const s of [-1,1]){
   const pts=Array.from({length:17},(_,j)=>{const a=A(T.MathUtils.lerp(a0,a1,j/16));return [x+.348*Math.cos(a),H+.348*Math.sin(a),s*.0276];});
   pipe(mud,'Nẹp viền chắn bùn',pts,.00175,alloy,40);
   const end=A(x===rear?166:46);
   rod(mud,'Thanh giằng chắn bùn',[x,H,s*.057],[x+.350*Math.cos(end),H+.350*Math.sin(end),s*.023],.0028,alloy,.0025,6);
  }
 }
 mudguard(rear,59,198);mudguard(front,30,161);
 const brakes=make(root,'Má phanh và ngàm tại vành');
 for(const [pos,a,frontSide] of [[rearBrake,53,false],[frontBrake,111,true]]){
  // Shoes are beside the steel rim; the arms stay outside both lateral tyre walls.
  for(const s of [-1,1]){
   const shoe=new T.BoxGeometry(.029,.009,.009);
   shoe.rotateZ(A(a+90));shoe.translate(...pos(.289,.0226*s));
   record(brakes,'Má cao su ép vào vành',rubber,shoe);
   rod(brakes,'Chốt giữ má phanh',pos(.289,.0238*s),pos(.291,.034*s),.0043,alloy,.0043,8);
   pipe(brakes,'Gọng cua vòng qua lốp',[
    pos(.291,.034*s),pos(.314,.044*s),pos(.349,.047*s),
    pos(.373,.0415*s),pos(.380,.023*s)
   ],.0044,alloy,20);
  }
  rod(brakes,'Cầu gọng phanh ngoài vè',pos(.380,-.023),pos(.380,.023),.0047,alloy,.0047,10);
  rod(brakes,'Ốc chỉnh dây phanh',pos(.380,frontSide?.009:-.009),pos(.393,frontSide?.009:-.009),.0041,iron,.0041,8);
  if(frontSide)rod(brakes,'Tai bắt gọng vào đỉnh phuộc',pos(.382),[.405,.700,0],.0055,alloy,.0061,10);
  else {
   rod(brakes,'Cầu bắt phanh qua càng sau',pos(.384,-.043),pos(.384,.043),.0054,paint,.0054,10);
   rod(brakes,'Chốt bắt gọng vào cầu',pos(.371),pos(.395),.004,alloy,.004,8);
  }
 }
 const saddleGroup=make(root,'Yên da, ray và cọc yên');
 rod(saddleGroup,'Cọc yên',seatLow,seatHigh,.013,polish,.013,12);
 rod(saddleGroup,'Khóa cọc',[-.226,.756,-.023],[-.226,.756,.023],.008,iron,.008,6);
 const sag=new T.SphereGeometry(1,basic?20:34,basic?9:16),sp=sag.attributes.position;
 function pad(x,y,z){
  const width=.058-.027*x+.007*Math.cos(x*Math.PI/2);
  return [-.253+.144*x,.885+.020*y+.007*x*x+.0025*z*z,z*width];
 }
 for(let i=0;i<sp.count;i++)sp.setXYZ(i,...pad(sp.getX(i),sp.getY(i),sp.getZ(i)));
 sp.needsUpdate=true;sag.computeVertexNormals();mesh(saddleGroup,'Mặt yên da bo cạnh',sag,saddle);
 const seamPts=Array.from({length:42},(_,i)=>{const a=i*tau/41;return pad(Math.cos(a)*.995,-.11,Math.sin(a)*.991);});
 pipe(saddleGroup,'Viền yên',seamPts,.0021,seam,48);
 for(const s of [-1,1]){
  pipe(saddleGroup,'Ray chịu lực dưới yên',[[-.351,.874,.037*s],[-.311,.848,.037*s],[-.244,.846,.029*s],[-.164,.866,.021*s]],.0042,iron,18);
  const pts=Array.from({length:25},(_,i)=>{const a=i*Math.PI/3;return [-.342+.011*Math.cos(a),.845+i*.00115,.038*s+.011*Math.sin(a)];});
  pipe(saddleGroup,'Lò xo đỡ yên',pts,.0023,alloy,28);
 }
 const gears=make(root,'Dĩa xích, líp, sên và bàn đạp');
 const zr=.074,cr=.097,rr=.041;
 const at=(x,y,r,a,z=zr)=>[x+Math.cos(a)*r,y+Math.sin(a)*r,z];
 function sprocket(x,y,r,count,key){
  for(const side of [-1,1])tor(gears,key,[x,y,zr+side*.0027],r-.0041,.0042,iron,.54);
  for(let i=0;i<count;i++){
   const a=i*tau/count;
   rod(gears,'Răng dĩa và líp',at(x,y,r-.007,a),at(x,y,r+.002,a),r>.07?.0033:.0026,iron,r>.07?.0021:.0019,5);
  }
  rod(gears,'Bạc giữa dĩa và líp',[x,y,zr-.011],[x,y,zr+.009],r>.07?.021:.017,alloy,undefined,14);
 }
 sprocket(B[0],B[1],cr,44,'Dĩa trước');sprocket(rear,H,rr,20,'Líp sau');
 for(let i=0;i<5;i++){
  const a=tau*i/5;rod(gears,'Chấu đỡ dĩa',at(B[0],B[1],.014,a),at(B[0],B[1],cr-.007,a-.085),.0085,alloy,.0067,8);
 }
 // External common tangents keep every link on the two toothed circles.
 const dx=B[0]-rear,dy=B[1]-H,len=Math.hypot(dx,dy),a=Math.atan2(dy,dx),b=Math.acos((rr-cr)/len);
 const hi=a+b,lo=a-b;
 const run=[];
 function arc(x,y,r,a,b){
  const n=Math.max(4,Math.ceil(Math.abs(b-a)*r/.009));
  for(let i=0;i<n;i++)run.push(at(x,y,r,T.MathUtils.lerp(a,b,i/n)));
 }
 function line(p,q){
  p=v(...p);q=v(...q);const n=Math.ceil(p.distanceTo(q)/.009);
  for(let i=0;i<n;i++)run.push(p.clone().lerp(q,i/n).toArray());
 }
 line(at(rear,H,rr,hi),at(B[0],B[1],cr,hi));arc(B[0],B[1],cr,hi,lo);line(at(B[0],B[1],cr,lo),at(rear,H,rr,lo));arc(rear,H,rr,lo,hi-tau);
 for(let i=0;i<run.length;i++){
  const p=run[i],q=run[(i+1)%run.length];
  for(const z of [-.0032,.0032])rod(gears,'Mắt sên thép',[p[0],p[1],p[2]+z],[q[0],q[1],q[2]+z],.00195,iron,.002,5);
  if(!basic)rod(gears,'Chốt mắt sên',[p[0],p[1],zr-.0048],[p[0],p[1],zr+.0048],.0022,alloy,.0022,5);
 }
 const guard=[[-.547,.400,.080],[-.420,.404,.081],[-.208,.419,.082],[-.072,.427,.084],[.008,.409,.086],[.039,.356,.089]];
 pipe(gears,'Nẹp che nhánh sên trên có khe hở',guard,.0065,paintEdge,31);
 rod(gears,'Tai nẹp bắt càng sau',guard[0],[-.508,.400,.055],.0042,iron,.004,8);
 rod(gears,'Tai nẹp bắt ống chéo',guard.at(-1),[.039,.374,.009],.0042,iron,.004,8);
 // A full through spindle joins both cranks inside the bottom-bracket shell.
 rod(gears,'Trục xuyên nối hai tay đùi',[B[0],B[1],-.086],[B[0],B[1],.087],.0092,alloy,.0092,14);
 for(const s of [-1,1])rod(gears,'Vòng bạc trục giữa',[B[0],B[1],.047*s],[B[0],B[1],.057*s],.017,iron,.015,12);
 for(const s of [-1,1]){
  const ex=B[0]+s*.132,ey=B[1]+s*.035;
  rod(gears,'Tay đùi',[B[0],B[1],.079*s],[ex,ey,.085*s],.0097,alloy,.0076,9);
  rod(gears,'Trục bàn đạp',[ex,ey,.079*s],[ex,ey,.174*s],.0055,alloy,.0055,8);
  box(gears,'Mặt bàn đạp cao su',[ex,ey,.132*s],[.084,.019,.077],rubber);
  for(let k=0;k<4;k++)box(gears,'Gân bàn đạp',[ex-.029+k*.019,ey+.011,.132*s],[.0040,.006,.068],rubberEdge);
  for(const p of [-1,1])box(gears,'Phản quang bàn đạp',[ex+p*.043,ey,.132*s],[.004,.009,.050],amber);
 }
 const rack=make(root,'Baga sau với thanh đỡ');
 for(const s of [-1,1]){
  pipe(rack,'Thanh dọc baga',[[-.895,.737,.074*s],[-.848,.746,.078*s],[-.613,.745,.077*s],[-.415,.742,.070*s],[-.365,.731,.055*s]],.007,iron,24);
  rod(rack,'Trụ baga xuống trục bánh',[rear-.008,H+.009,.061*s],[-.675,.742,.076*s],.0058,alloy,.0061,8);
  rod(rack,'Chống nghiêng baga',[rear-.018,H+.016,.063*s],[-.846,.744,.077*s],.0048,alloy,.0057,8);
  rod(rack,'Nối baga vào yên',[-.367,.731,.049*s],[-.243,.736,.017*s],.0058,iron,.0056,8);
 }
 for(let i=0;i<8;i++){let x=-.862+i*.064;rod(rack,'Thanh ngang baga',[x,.745,-.074],[x,.745,.074],.0054,iron,.0054,8);}
 box(rack,'Vỏ phản quang sau',[-.897,.724,0],[.026,.046,.080],iron);
 box(rack,'Mặt phản quang sau',[-.911,.724,0],[.008,.033,.068],red);
 const ga=make(root,'Giỏ chợ lưới thép và giá đỡ');
 const rings=[{y:.813,x:.534,l:.102,w:.113},{y:1.009,x:.550,l:.142,w:.154}];
 function perimeter(r){const {y,x,l,w}=r,d=.020;return [[x-l,y,-w+d],[x-l+d,y,-w],[x+l-d,y,-w],[x+l,y,-w+d],[x+l,y,w-d],[x+l-d,y,w],[x-l+d,y,w],[x-l,y,w-d]];}
 const bottom=perimeter(rings[0]),top=perimeter(rings[1]);
 function hoop(p,r){
  for(let i=0;i<p.length;i++)rod(ga,'Khung bao giỏ',p[i],p[(i+1)%p.length],r,basket,r,8);
 }
 hoop(top,.007);hoop(bottom,.0055);
 for(let k=1;k<7;k++){
  const t=k/7;hoop(top.map((p,i)=>p.map((x,j)=>T.MathUtils.lerp(bottom[i][j],x,t))),.0017);
 }
 for(let i=0;i<8;i++){
  const j=(i+1)%8,count=i%2===0?2:(basic?9:15);
  for(let k=0;k<count;k++){
   const t=k/count,lerp=(row)=>row[i].map((a,l)=>T.MathUtils.lerp(a,row[j][l],t));
   rod(ga,'Nan đứng giỏ',lerp(bottom),lerp(top),k===0?.0031:.00155,basket,undefined,basic?4:6);
  }
 }
 for(let i=0;i<9;i++){const a=-.083+i*.0205;rod(ga,'Đáy lưới giỏ',[.534+a,.813,-.109],[.534+a,.813,.109],.0019,basket);}
 for(let i=0;i<10;i++){const z=-.103+i*.023;rod(ga,'Đáy lưới giỏ',[.441,.813,z],[.628,.813,z],.0019,basket);}
 for(const s of [-1,1]){
  pipe(ga,'Giá thép đỡ đáy và lưng giỏ',[[.360,.850,.027*s],[.418,.817,.063*s],[.524,.803,.075*s],[.604,.805,.075*s]],.006,iron,12);
  rod(ga,'Móc lưng giỏ vào cổ lái',[.339,.945,.022*s],[.413,1.003,.070*s],.0047,iron,.0056,7);
 }
 const misc=make(root,'Đèn trước, chuông và chân chống');
 rod(misc,'Quai gắn đèn',[.510,.804,0],[.632,.765,0],.0063,iron);
 rod(misc,'Vỏ đèn',[.598,.773,0],[.647,.773,0],.022,iron,.034,16);
 rod(misc,'Mặt kính đèn',[.647,.773,0],[.656,.773,0],.031,lamp,.028,16);
 rod(misc,'Chuông xe',[.287,1.089,-.149],[.287,1.106,-.149],.023,alloy,.019,14);
 rod(misc,'Cần gạt chuông',[.291,1.094,-.168],[.271,1.093,-.189],.0037,iron,.0037,7);
 const standTip=[-.275,.030,-.193];
 rod(misc,'Bản lề chân chống',[-.127,.278,-.053],[-.145,.261,-.078],.012,iron,.011,8);
 pipe(misc,'Chân chống mở',[[-.145,.261,-.078],[-.195,.155,-.136],standTip],.0073,iron,13);
 box(misc,'Đế chân chống',[-.275,.0268,-.193],[.028,.011,.020],rubber);
 for(const [g,sets] of batch)for(const [name,m,geos] of sets.values())mesh(g,name,join(geos),m);
 // A parked bike leans modestly toward its deployed kickstand; all three contact points meet the ground.
 const parked=new T.Group();parked.name=root.name;parked.add(root);root.rotation.x=-A(6);
 root.updateMatrixWorld(true);
 const bounds=new T.Box3().setFromObject(root,true),c=bounds.getCenter(v(0,0,0));
 root.position.set(-c.x,-bounds.min.y,-c.z);
 parked.userData.description='Xe đi chợ khung thấp, bánh nan hoa, chắn bùn, xích, giỏ trước và baga sau.';
 return parked;
}
