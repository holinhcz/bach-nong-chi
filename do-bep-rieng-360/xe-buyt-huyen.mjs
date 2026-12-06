// Model-specific geometry is constructed in metres, Y up and +Z forward.
function model(T,id,basic,palette){
 const root = new T.Group(), batches=new Map(), mats={};
 root.name=id;
 for(const [key,[hex,roughness=.8,metalness=0,opacity=1]] of Object.entries(palette)){
  const opts={color:hex,side:T.DoubleSide,transparent:!basic&&opacity<1,opacity:basic&&opacity<1?.38:opacity,depthWrite:opacity===1};
  const m=basic?new T.MeshBasicMaterial({...opts,transparent:opacity<1}):new T.MeshStandardMaterial({...opts,roughness,metalness});
  m.name=key;m.userData={role:key};if(opacity<1)m.forceSinglePass=true; mats[key]=m;
 }
 let assembly='Khung';
 const v3=p=>new T.Vector3(...p);
 function mesh(name,key,g,p=[0,0,0],q=null){
  const m=mats[key];if(!m)throw new Error(key);
  if(q)g.applyQuaternion(q);g.translate(...p);
  if(m.transparent){
   const obj=new T.Mesh(g,m);obj.name=name;root.add(obj);return;
  }
  if(g.index){const ng=g.toNonIndexed();g.dispose();g=ng;}
  const group=assembly+' | '+key;
  if(!batches.has(group))batches.set(group,{g:[],m});batches.get(group).g.push(g);
 }
 function box(name,k,p,d,r=0){
  if(!r) return mesh(name,k,new T.BoxGeometry(...d),p);
  const [w,h,L]=d;r=Math.min(r,w*.26,h*.26,L*.26);
  const s=new T.Shape(),W=w/2-r,H=h/2-r;s.moveTo(-W,-H);s.lineTo(W,-H);s.lineTo(W,H);s.lineTo(-W,H);s.lineTo(-W,-H);
  const g=new T.ExtrudeGeometry(s,{depth:L-2*r,bevelEnabled:true,bevelThickness:r,bevelSize:r,bevelSegments:3,curveSegments:3});
  g.translate(0,0,-L/2+r);
  mesh(name,k,g,p);
 }
 function rod(name,k,a,b,r,seg=10,r2=r){
  const A=v3(a),B=v3(b),v=B.clone().sub(A);
  if(v.length()<.00005)return;
  mesh(name,k,new T.CylinderGeometry(r2,r,v.length(),seg,1),A.clone().addScaledVector(v,.5).toArray(),new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),v.normalize()));
 }
 function path(name,k,p,r,seg=8){
  for(let i=1;i<p.length;i++)rod(name,k,p[i-1],p[i],r,seg);
 }
 function sphere(name,k,p,d){
  const g=new T.SphereGeometry(1,16,10);g.scale(...d);mesh(name,k,g,p);
 }
 function poly(name,k,points){
  const g=new T.BufferGeometry(), P=points.map(v3);
  let n=P[1].clone().sub(P[0]).cross(P[2].clone().sub(P[0])).normalize();
  let a=P[1].clone().sub(P[0]).normalize(),b=n.clone().cross(a);
  g.setAttribute('position',new T.Float32BufferAttribute(points.flat(),3));
  const uv=P.map(p=>new T.Vector2(p.dot(a),p.dot(b)));
  g.setAttribute('uv',new T.Float32BufferAttribute(uv.flatMap(p=>p.toArray()),2));
  g.setIndex(T.ShapeUtils.triangulateShape(uv,[]).flat());g.computeVertexNormals();
  mesh(name,k,g);
 }
 const rect=(x0,x1,y0,y1,z)=>[[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]];
 function quilt(name,k,A,B,s=.022,glass='Kính'){
  path(name,k,[...A,A[0]],s,7);
  const C=A.map((p,i)=>p.map((a,j)=>a*.985+A[(i+2)%A.length][j]*.015));
  poly(name,glass,B||C);
 }
 function surf(name,k,v,f,uv=null){
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v.flat(),3));
  const tri=[];for(const face of f)for(let i=2;i<face.length;i++)tri.push(face[0],face[i-1],face[i]);g.setIndex(tri);
  g.computeVertexNormals();if(uv)g.setAttribute('uv',new T.Float32BufferAttribute(uv.flat(),2));
  mesh(name,k,g);
 }
 function strips(name,k,seq,u){
  const v=[],f=[],uv=[];
  for(let i=0;i<seq.length;i++){
   const p=seq[i];for(let j=0;j<p.length;j++) {
    v.push(p[j]);uv.push([j/(p.length-1),i/(seq.length-1)]);
    if(i&&j){const n=v.length-1,w=p.length;f.push([n-w-1,n-1,n,n-w]);}
   }
  }
  if(u)u(v,f);surf(name,k,v,f,uv);
 }
 function ringX(name,k,x,cy,cz,prof,seg=40){
  const v=[],uv=[],f=[];
  for(let i=0;i<prof.length;i++)for(let j=0;j<=seg;j++){
   const [dx,r]=prof[i], a=j*2*Math.PI/seg;v.push([x+dx,cy+r*Math.cos(a),cz+r*Math.sin(a)]);uv.push([j/seg,i/(prof.length-1)]);
   if(i&&j){const b=v.length-1,N=seg+1;f.push([b-N-1,b-N,b,b-1]);}
  }
  surf(name,k,v,f,uv);
 }
 const arc=(fn,n)=>Array.from({length:n+1},(_,i)=>fn(i/n));
 function wheel({x,z,r,w,doubled=false,bright='Nhôm',disk='Sơn mâm',nick=0}){
  const y=r,sign=x===0?1:Math.sign(x),u=w/2;
  const pr=[[-u,r*.76],[-u*1.04,r*.84],[-u*1.01,r*.93],[-u*.78,r*.978],[-u*.55,r],[-u*.10,r],[u*.54,r],[u*.79,r*.98],[u,r*.94],[u*1.05,r*.85],[u,r*.76],[-u,r*.76]];
  ringX('Lốp Radial','Cao su',x,y,z,pr,56);
  if(doubled){
   ringX('Lốp kép trong','Cao su',x-sign*(w+.035),y,z,pr,48);
   rod('Mâm bánh kép',disk,[x-sign*(w+.02),y,z],[x+sign*u,y,z],r*.69,32);
  } else rod('Ổ bánh',disk,[x-.9*u,y,z],[x+.93*u,y,z],r*.73,36);
  for(const s of (x===0?[-1,1]:[sign])){
   const ff=x+s*u;
   ringX('Vòng gờ lốp','Cao su non',x,y,z,[[s*u*1.036,r*.81],[s*u*1.042,r*.825],[s*u*1.040,r*.834],[s*u*1.035,r*.81]],44);
   ringX('Mâm dập',bright,x,y,z,[[s*(u-.012),r*.74],[s*(u+.013),r*.72],[s*(u+.015),r*.655],[s*(u-.026),r*.58],[s*(u-.034),r*.44]],40);
   for(let k=0;k<6;k++){
    const t=(k+.5)*Math.PI/3;
    rod('Lỗ vành','Khe',[ff-s*.034,y+Math.sin(t)*r*.484,z+Math.cos(t)*r*.484],[ff-s*.020,y+Math.sin(t)*r*.484,z+Math.cos(t)*r*.484],r*.058,10);
    rod('Ê-cu lục giác',bright,[ff-s*.010,y+Math.sin(t)*r*.31,z+Math.cos(t)*r*.31],[ff+s*.014,y+Math.sin(t)*r*.31,z+Math.cos(t)*r*.31],r*.044,6);
   }
   rod('Moay ơ',disk,[ff-s*.017,y,z],[ff+s*.036,y,z],r*.236,24);
   rod('Chụp moay ơ',bright,[ff+s*.036,y,z],[ff+s*.045,y,z],r*.179,22);
   rod('Van',bright,[ff-s*.006,y+r*.642,z],[ff+s*.027,y+r*.618,z+.02],.013,8);
  }
  // Slightly recessed tread flutes, delineated by facet shading at phone zoom.
  for(let i=0;i<44;i++) {
   const a=i*Math.PI/22,b=a+.012,v=[];
   for(const [t,k] of [[a,-.45],[a+.022,-.12],[a+.014,.42],[b+.014,.42],[b+.022,-.12],[b,-.45]])v.push([x+k*w,y+(r+.0014)*Math.cos(t),z+(r+.0014)*Math.sin(t)]);
   surf('Vân lốp','Rãnh lốp',v,[[0,1,5],[1,4,5],[1,2,4],[2,3,4]]);
  }
 }
 function spring(name,k,x,z,width,y,depth=.047){
  for (let i=0;i<3;i++){
   const w=width-i*.055;
   path(name,k,arc(t=>[x,y+i*.013+(2*t-1)**2*depth,z+w*(2*t-1)],9),.011,5);
  }
  for(const dz of [-width,width]) rod('Chốt nhíp','Nhôm',[x-.05,y+depth,z+dz],[x+.05,y+depth,z+dz],.016,8);
 }
 function built(){
  for(const [name,{g,m}] of batches){
   const n=g.reduce((s,p)=>s+p.getAttribute('position').count,0);
   const p=new Float32Array(n*3),N=new Float32Array(n*3),U=new Float32Array(n*2);let j=0;
   for(const a of g){
    const l=a.getAttribute('position').array;
    p.set(l,j*3); N.set(a.getAttribute('normal').array,j*3);
    const uv=a.getAttribute('uv');if(uv)U.set(uv.array,j*2);
    else for(let i=0;i<l.length/3;i++){
      const a=N[(j+i)*3],b=N[(j+i)*3+1],c=N[(j+i)*3+2];
      U[(j+i)*2]=(Math.abs(a)>Math.abs(c)?l[i*3+2]:l[i*3])*0.7;
      U[(j+i)*2+1]=(Math.abs(b)>.67?l[i*3+2]:l[i*3+1])*0.7;
    }
    j+=l.length/3;a.dispose();
   }
   const geo=new T.BufferGeometry();
   geo.setAttribute('position',new T.BufferAttribute(p,3));
   geo.setAttribute('normal',new T.BufferAttribute(N,3));
   geo.setAttribute('uv',new T.BufferAttribute(U,2));
   const o=new T.Mesh(geo,m);o.name=name;root.add(o);
  }
  return root;
 }
 function set(x){assembly=x;}
 function text(name,k,txt,x,y,z,s){
  const fonts={A:'01110100011000111111100011000110001',B:'11110100011000111110100011000111110',C:'01110100011000010000100001000101110',D:'11100100101000110001100011001011100',E:'11111100001000011110100001000011111',F:'11111100001000011110100001000010000',G:'01111100001000010111100011000101111',H:'10001100011000111111100011000110001',I:'11111001000010000100001000010011111',K:'10001100101010011000101001001010001',L:'10000100001000010000100001000011111',N:'10001110011010110011100011000110001',O:'01110100011000110001100011000101110',P:'11110100011000111110100001000010000',R:'11110100011000111110101001001010001',S:'01111100001000001110000010000111110',T:'11111001000010000100001000010000100',U:'10001100011000110001100011000101110',X:'10001100010101000100010101000110001',Y:'10001100010101000100001000010000100','1':'00100011000010000100001000010001110','2':'01110100010000100110010001000011111','5':'11111100001000011110000010000111110','7':'11111000010001000100010000100001000','-':'00000000000000011111000000000000000'};
  const verts=[],faces=[];
  [...txt].forEach((ch,i)=>[...(fonts[ch]||'')].forEach((on,j)=>{
   if(on!=='1')return;
   const X=x+(6*i+j%5-(txt.length*6-1)/2)*s,Y=y+(3-Math.floor(j/5))*s,n=verts.length;
   verts.push([X,Y,z],[X+s*.86,Y,z],[X+s*.86,Y+s*.88,z],[X,Y+s*.88,z]);faces.push([n,n+1,n+2,n+3]);
  }));surf(name,k,verts,faces);
 }
 return {root,set,box,rod,path,poly,quilt,sphere,rect,surf,strips,ringX,arc,wheel,spring,text,built};
}

// Authored local finish maps replace the generic project finish only for the
// named surfaces. The repeats are intentionally low contrast, not blotches.
function authored(T,root,basic,assign){
 if(basic)return root;
 const maps={};
 function texture(kind){
  if(maps[kind])return maps[kind];
  const n=64, data=new Uint8Array(n*n*4);
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){
   const a=2*Math.PI*i/n,b=2*Math.PI*j/n, k=(j*n+i)*4;
   const h=(((i+19)*5591^(j+71)*2837)*1821121>>>0)/4294967296-.5;
   const warp=Math.cos(24*a),weft=Math.cos(24*b);
   const tint=kind==='canvas'?249+1.4*(warp+weft)+2*warp*weft+2*h:
              kind==='badge'?253+h:251+1.8*h+1.3*Math.cos(a*2+b)*Math.cos(b*2-a);
   data[k]=data[k+1]=data[k+2]=Math.round(tint);data[k+3]=255;
  }
  let m=new T.DataTexture(data,n,n,T.RGBAFormat);m.name='Bề mặt riêng · '+kind;
  m.colorSpace=T.SRGBColorSpace;m.wrapS=m.wrapT=T.RepeatWrapping;
  m.minFilter=T.LinearMipmapLinearFilter;m.magFilter=T.LinearFilter;
  m.generateMipmaps=true;m.anisotropy=4;m.needsUpdate=true;maps[kind]=m;
  return m;
 }
 root.traverse(o=>{
  if(!o.isMesh||!o.material||o.material.transparent)return;
  const kind=assign(o.material.userData.role,o.name);if(!kind)return;
  const mat=o.material.clone();mat.map=texture(kind);o.material=mat;
 });
 return root;
}
const PA={
 'Kem':[0xc0ab7d,.55,.18], 'Kem mái':[0xcbb789,.62,.13], 'Kem viền':[0xe0c497,.44,.2], 'Xanh':[0x537e71,.56,.15], 'Xanh đậm':[0x2e5049,.64,.12], 'Xanh bóng':[0x628477,.53,.15],
 'Nhôm':[0x9f9f8e,.43,.48], 'Thép đen':[0x393d38,.8,.19], 'Khe':[0x242a26,.94], 'Cao su':[0x282b29,.92], 'Cao su non':[0x32332e,.9], 'Rãnh lốp':[0x171a17,.98], 'Sơn mâm':[0x6d7663,.62,.25],
 'Kính':[0xa8c6bd,.16,.03,.105], 'Kính mặt':[0xb4c9bc,.14,.03,.125], 'Kính trượt':[0xa7c7bf,.15,.03,.145], 'Rãnh cửa':[0x37453e,.75,.12], 'Đèn':[0xd9c595,.32,.1], 'Gương':[0xa6b9b0,.25,.38], 'Cam':[0xbf743a,.36,.04], 'Đỏ':[0x923e2e,.34,.04],
 'Da':[0x896248,.71], 'Da nhạt':[0xa47858,.73], 'Lưng ghế':[0x74604d,.79], 'Chỉ nệm':[0xb08763,.84], 'Chụp đầu ghế':[0x856851,.77], 'Ván sàn':[0x716a4f,.91], 'Bạc sáng':[0xe4d8a5,.48,.12], 'Đen biển':[0x252f29,.65],
};
export function build(T,id,{basic=false}={}){
 const M=model(T,id||'xe-buyt-huyen',basic,PA);
 const {set,box,rod,path,poly,quilt,sphere,rect,surf,strips,ringX,arc,wheel,spring,text,built}=M;
 const width=1.116, top=2.58, front=3.29,rear=-3.33, tyre=.494, fz=2.00, bz=-1.89, ybase=.57, hip=1.595, stripeY0=1.30, stripeY1=1.555, fbottom=.665;
 const doors=[2.56,3.13], yz=[-3.13,-2.28,-1.43,-.58,.27,1.12,1.96,2.56,3.13];
 const groove=.013;
 // The jamb below the passenger entry is interrupted; the painted lower
 // skin does not cross the wheel openings or the stairwell.
 for(const s of [-1,1]){
  set(s===1?'Hông cửa':'Hông lái');
  const panel=(nam,mat,z0,z1,y0,y1,x=width)=>{
   poly(nam,mat,[[s*x,y0,z0],[s*x,y0,z1],[s*x,y1,z1],[s*x,y1,z0]]);
  };
  let z0=rear+.09,z1=s===1?doors[0]:front-.11;
  panel('Vành đai','Kem',z0,z1,stripeY1,hip,width);
  panel('Sơn màu thân','Xanh',z0,z1,stripeY0,stripeY1);
  panel('Nẹp eo','Nhôm',z0,z1,stripeY1-.022,stripeY1+.007,width+.008);
  const aR=.575;
  const region=[];
  let curve=z=>{
   const v=Math.min(...[fz,bz].map(c=>Math.abs(z-c)));
   return v>aR?ybase:Math.max(ybase,tyre+Math.sqrt(aR*aR-v*v));
  };
  const stops=[z0,-2.99,-2.64,-2.52,...[bz,fz].flatMap(z=>arc(t=>z-aR+2*aR*t,30)),-1.21,-.68,-.55,.17,.30,1.18,1.30,z1];
  stops.sort((a,b)=>a-b);
  const pp=stops.filter(x=>x>=z0&&x<=z1).filter((x,i,a)=>i===0||x-a[i-1]>.0005);
  const seals=[[-2.99,-2.64],[-1.21,-.68],[-.55,.17],[.30,1.18]];
  for(let i=1;i<pp.length;i++){
   const ya=curve(pp[i-1]),yb=curve(pp[i]),pa=pp[i-1],pb=pp[i];
   const p=[[s*width,ya,pa],[s*width,yb,pb],[s*width,stripeY0,pb],[s*width,stripeY0,pa]];
   poly('Tôn hông bo vòm','Kem',p);
   if(Math.max(ya,yb)>ybase+.005){
    poly('Môi gấp vòm','Xanh đậm',[[s*width,ya,pa],[s*width,yb,pb],[s*(width-.065),yb-.019,pb],[s*(width-.065),ya-.019,pa]]);
   }
  }
  for(const [lo,hi] of seals){
   const p=[[s*(width+.006),.715,lo],[s*(width+.006),.715,hi],[s*(width+.006),1.195,hi],[s*(width+.006),1.195,lo]];
   path('Rãnh cửa khoang', 'Xanh đậm', [...p,p[0]], .0048,5);
   box('Khóa cửa khoang','Nhôm',[s*(width+.014),1.10,hi-.105],[.024,.018,.071],.006);
  }
  // Recessed bolt-on inside wheel tubs with real voids around the tyres.
  for(const cz of [fz,bz]){
   const side=arc(t=>[s*1.073,tyre+aR*Math.sin(Math.PI*t),cz+aR*Math.cos(Math.PI*t)],22);
   strips('Ốp lòng vòm','Cao su non',[side,side.map(([x,y,z])=>[s*.76,y,z])]);
  }
  for(let i=1;i<yz.length;i++){
   const lo=yz[i-1],hi=yz[i],cx=s*1.091;
   if(s===1&&i===yz.length-1)continue;
   const p=[[cx,1.605,lo+.032],[cx,1.605,hi-.032],[s*1.078,2.464,hi-.032],[s*1.078,2.464,lo+.032]];
   path('Gioăng khung ngoài', 'Cao su',[...p,p[0]],.013,8);
   const middle=(lo+hi)*.5, X=y=>s*(1.091-(y-1.605)*.013/.859);
   const pane=(a,b,y0,y1,offset,key)=>poly('Kính rời khỏi khung',key,[[X(y0)+s*offset,y0,a],[X(y0)+s*offset,y0,b],[X(y1)+s*offset,y1,b],[X(y1)+s*offset,y1,a]]);
   pane(lo+.044,hi-.043,1.618,2.244,-.004,'Kính');
   pane(lo+.046,middle+.009,2.264,2.451,.001,'Kính trượt');
   pane(middle+.005,hi-.046,2.264,2.451,-.010,'Kính');
   rod('Ray trượt nhôm','Nhôm',[X(2.250)+s*.008,2.250,lo+.043],[X(2.250)+s*.008,2.250,hi-.044],.014,8);
   rod('Ron khe trượt','Rãnh cửa',[X(2.270)+s*.011,2.270,lo+.044],[X(2.270)+s*.011,2.270,hi-.045],.005,6);
   rod('Tay khóa kính','Rãnh cửa',[X(2.286)+s*.014,2.286,middle],[X(2.415)+s*.014,2.415,middle],.008,7);
   rod('Nẹp trong chân kính','Nhôm',[s*1.078,1.621,lo+.047],[s*1.078,1.621,hi-.047],.010,8);
   if(i>1)box('Trụ phụ','Kem',[s*1.086,2.05,lo],[.069,.959,.072],.018);
  }
  box('Nẹp cửa trên','Kem',[s*1.085,2.494,(rear+front)*.5],[.108,.086,6.445],.021);
 }
 set('Cửa xếp 2 cánh');
 for(let i=0;i<2;i++){
  const z0=doors[0]+i*(doors[1]-doors[0])/2+.009,z1=z0+.265,x=1.13;
  box('Thân cánh dưới','Xanh đậm',[x,1.148,(z0+z1)*.5],[.056,1.194,z1-z0],.014);
  const p=[[x,1.744,z0],[x,1.744,z1],[x-.044,2.472,z1],[x-.044,2.472,z0]];
  quilt('Khung cánh xếp','Xanh đậm',p,null,.023);
  for(const y of [.72,1.62,2.38])
   rod('Bản lề','Nhôm',[x+.018,y-.024,z0],[x+.018,y+.024,z0],.010,8);
 }
 for(const [j,coords] of [[0,[1.020,.444]],[1,[.906,.660]],[2,[.773,.856]]]){
  box('Bậc lên khoang','Thép đen',[coords[0],coords[1],2.844],[.27,.065,.56],.016);
  box('Nẹp chống trượt','Nhôm',[coords[0]+.111,coords[1]+.038,2.844],[.061,.012,.528],.006);
 }
 for(const z of [2.55,3.156])path('Tay vịn cửa','Nhôm',[[.93,.85,z],[.999,1.03,z],[.995,1.79,z],[.88,1.92,z]],.022);
 // Bowed roof shell with drooped front and aft transitions.
 set('Mui tôn dập');
 const halo=arc(t=>t,52).map(t=>{
  const z=rear-(rear-front)*t;
  const n=Math.max(0,(Math.abs(t-.5)-.412)/.088);
  const sc=1.103-.103*n*n;
  return arc(a=>[sc*Math.cos(Math.PI*a),2.49+.278*Math.sin(Math.PI*a)-n*n*.062,z],28);
 });
 strips('Mui kim loại','Kem mái',halo);
 for(let i=0;i<2;i++){
  const z=i===0?.95:-1.27;
  box('Nắp thông gió','Xanh đậm',[0,2.783,z],[.59,.059,.382],.029);
  box('Gờ thông gió','Xanh bóng',[0,2.816,z],[.52,.035,.320],.016);
  for(const x of [-.17,-.084,0,.084,.17]) box('Khe lấy gió','Khe',[x,2.836,z-.087],[.041,.005,.096],.002);
 }
 for(const s of [-1,1]){
  path('Máng nước mưa','Kem viền',halo.map(row=>row[s===1?0:row.length-1].map((a,j)=>a+(j===1?-.008:0))),.018,7);
  for(const z of [-3.12,3.12])box('Đệm góc mui','Kem',[s*.995,2.47,z],[.16,.10,.25],.032);
 }
 // Old-style split windscreen with two rubber bonded seals, no fake decal glazing.
 for(const s of [1,-1]){
  set(s===1?'Đầu xe':'Cản sau và đèn hậu');
  const z0=s*(s===1?3.293:3.33);
  const profY=[.54,.63,.82,1.06,1.33,1.565];
  const panel=s===1?profY.map((y,i)=>arc(t=>{
   const x=(2*t-1)*[1.011,1.055,1.073,1.076,1.076,1.074][i];
   return [x,y,z0+[.03,.06,.073,.066,.045,.012][i]-.105*Math.pow(Math.abs(2*t-1),3)];
  },18)):profY.map((y,i)=>arc(t=>[(2*t-1)*(1.074-(i===0?.048:0)),y,z0-.077+(Math.abs(2*t-1)**3)*.064],14));
  strips('Tôn đầu bo','Kem',panel);
  strips('Đai sơn','Xanh',panel.slice(4).map(row=>row.map(v=>[v[0],v[1],v[2]+s*.008])));
  for(const x of [-1,1]){
   strips('Má hông nối thân','Kem',panel.map(row=>{
    const p=row[x===1?row.length-1:0];
    return [[x*1.116,p[1],s*(s===1?3.156:3.239)],p];
   }));
  }
  const glassY=[1.59,2.445],cz=(y,x)=>z0+s*(.041-.128*((y-glassY[0])/(glassY[1]-glassY[0]))-.072*Math.abs(x)**2);
  for(const q of [-1,1]){
   const p=[[q*.035,glassY[0],cz(glassY[0],.035)],[q*.979,glassY[0],cz(glassY[0],.979)],[q*.929,glassY[1],cz(glassY[1],.929)],[q*.035,glassY[1],cz(glassY[1],.035)]];
   quilt('Kính đầu','Cao su',p,null,.027,'Kính mặt');
   path('Trụ kính','Kem',[p[1],p[2]],.042,8);
   if(s===1){
    const a=[q*.54,1.651,cz(1.651,.54)+.028],b=[q*.39,1.847,cz(1.847,.39)+.03];
    path('Gạt nước','Thép đen',[a,b,[q*.18,1.86,cz(1.86,.18)+.038]],.009);
   }
  }
  path('Trụ kính giữa','Kem',[[0,1.594,cz(1.594,0)],[0,2.444,cz(2.444,0)]],.033,8);
  const cap=(s===1?halo.at(-1):halo[0]).slice().reverse();
  const header=cap.map(([x,y,z])=>[x,2.444,cz(2.445,x)]);
  strips('Trán tôn nối kính và mui','Kem mái',[header,cap]);
  for(const x of [-1,1]){
   const j=x===1?cap.length-1:0;
   path('Bản gập góc mui','Kem viền',[header[j],cap[j]],.018,7);
  }
  box('Cản bo góc','Thép đen',[0,.612,z0+s*.055],[2.20,.15,.18],.035);
  box('Nẹp cản','Nhôm',[0,.661,z0+s*.157],[2.00,.035,.031],.009);
  const lampZ=z0+s*.02;
  for(const q of [-1,1]){
   const x=q*.815;
   rod('Chóa đèn','Cao su',[x,1.112,lampZ-s*.026],[x,1.112,lampZ+s*.067],s===1?.149:.104,24);
   rod('Vành đèn','Nhôm',[x,1.112,lampZ+s*.064],[x,1.112,lampZ+s*.074],s===1?.137:.096,24);
   sphere('Kính đèn',s===1?'Đèn':'Đỏ',[x,1.112,lampZ+s*.072],[s===1?.123:.087,s===1?.123:.087,.024]);
   box('Xi nhan','Cam',[q*.94,1.37,lampZ+s*.031],[.134,.087,.042],.016);
  }
  box('Biển số','Đen biển',[0,.769,z0+s*.162],[.41,.139,.02],.009);
  if(s===1)text('Số xe','Bạc sáng','51-215',0,.763,z0+.174,.014);
  if(s===-1){
   box('Cửa khoang sau','Xanh đậm',[0,1.04,z0-.016],[1.17,.454,.042],.026);
   for(const x of [-.48,.48])box('Khóa hộc','Nhôm',[x,1.152,z0-.044],[.078,.027,.02],.005);
  }else{
   box('Họng két tản nhiệt','Khe',[0,1.095,z0+.079],[1.13,.392,.043],.017);
   for(let i=0;i<6;i++){
    box('Lưới két','Nhôm',[0,.948+i*.06,z0+.109],[1.075,.019,.023],.003);
   }
   box('Biển tuyến','Xanh đậm',[0,2.544,z0-.051],[1.31,.159,.061],.018);
   text('Bảng tuyến','Bạc sáng','TUYEN 27',0,2.535,z0-.018,.017);
  }
 }
 set('Gương và tay lái');
 for(const s of [-1,1]){
  path('Cần gương','Thép đen',[[s*1.075,2.00,3.13],[s*1.23,2.05,3.28],[s*1.385,2.09,3.22]],.017,10);
  box('Cụm gương','Thép đen',[s*1.366,2.147,3.22],[.172,.258,.073],.022);
  box('Mặt gương','Gương',[s*1.366,2.147,3.178],[.147,.208,.015],.010);
 }
 box('Táp-lô','Xanh đậm',[0,1.518,3.009],[1.95,.14,.40],.052);
 rod('Cột lái','Thép đen',[-.63,1.37,2.937],[-.64,1.794,2.717],.048);
 path('Vô lăng','Cao su',arc(a=>[-.64+.198*Math.cos(a*2*Math.PI),1.796+.096*Math.sin(a*2*Math.PI),2.717+.173*Math.sin(a*2*Math.PI)],24),.020,8);
 rod('Nan vô lăng','Nhôm',[-.82,1.796,2.717],[-.46,1.796,2.717],.013);
 // Cabin split leaves the stairwell open; center passage is half a metre.
 set('Sàn gỗ và băng ghế');
 box('Sàn khách','Ván sàn',[0,1.019,-.307],[2.07,.107,5.64],.02);
 box('Sàn dưới táp lô','Ván sàn',[-.34,1.023,2.867],[1.39,.107,.71],.02);
 for(const s of [-1,1])for(let i=0;i<5;i++){
  const x=s*.66,z=1.63-i*.86;
  for(const k of [-1,1])rod('Chân băng ghế','Thép đen',[x+k*.225,1.077,z-.036],[x+k*.212,1.429,z-.14],.025);
  box('Đệm ghế','Da',[x,1.463,z],[.688,.119,.453],.044);
  box('Viền đệm','Da nhạt',[x,1.498,z+.020],[.66,.045,.397],.016);
  box('Lưng ghế','Lưng ghế',[x,1.708,z-.231],[.669,.438,.097],.042);
  box('Đệm tựa','Da',[x,1.690,z-.184],[.603,.373,.065],.037);
  path('Viền chỉ nệm','Chỉ nệm',[[x-.278,1.540,z-.152],[x-.287,1.551,z-.152],[x-.287,1.808,z-.152],[x-.258,1.858,z-.152],[x+.258,1.858,z-.152],[x+.287,1.817,z-.152],[x+.287,1.545,z-.152],[x+.272,1.534,z-.152]],.0058);
  box('Chụp đỉnh ghế','Chụp đầu ghế',[x,1.926,z-.215],[.551,.048,.100],.023);
  if(s===1||i===0)path('Quai qua ghế','Nhôm',[[x-.110,1.810,z-.290],[x-.100,1.847,z-.310],[x+.100,1.847,z-.310],[x+.110,1.810,z-.290]],.010,7);
 }
 box('Băng cuối','Da',[0,1.537,-2.974],[1.96,.14,.484],.058);
 box('Tựa băng cuối','Da',[0,1.782,-3.164],[1.96,.45,.126],.045);
 box('Ghế lái','Da nhạt',[-.63,1.45,2.32],[.56,.17,.46],.055);
 box('Lưng lái','Da',[-.63,1.77,2.10],[.51,.56,.13],.064);
 for(const s of [-1,1]){
  for(const z of [-2.12,-.401,1.318]){
    box('Nẹp trong dưới dãy kính','Xanh bóng',[s*1.019,1.565,z],[.093,.104,1.567],.013);
 }
 rod('Tay vịn cao','Nhôm',[s*.35,2.385,-2.98],[s*.35,2.385,2.17],.022);
  for(const z of [-2,-.88,.54,1.84])rod('Gối tay vịn','Nhôm',[s*.35,2.385,z],[s*.35,2.618,z],.019);
 }
 set('Khung gầm và ống xả');
 for(const s of [-1,1]){
  box('Sát xi','Thép đen',[s*.538,.725,0],[.126,.245,6.26],.015);
  for(const z of [fz,bz]) spring('Nhíp nhiều lá','Thép đen',s*.61,z,.53,.625,.08);
 }
 for(const z of [-2.95,-1.06,.97,2.88])box('Dầm ngang','Thép đen',[0,.751,z],[1.74,.105,.132],.012);
 rod('Cầu ngang trước','Thép đen',[-1.01,tyre,fz],[1.01,tyre,fz],.067,14);
 rod('Cầu ngang sau','Thép đen',[-1.01,tyre,bz],[1.01,tyre,bz],.079,16);
 sphere('Vi sai','Thép đen',[0,tyre,bz],[.204,.164,.181]);
 path('Trục truyền','Nhôm',[[0,.52,bz+.111],[0,.55,.23],[0,.616,fz-.23]],.064,14);
 box('Lốc máy','Thép đen',[0,.615,2.48],[.709,.519,1.03],.110);
 path('Ống xả','Nhôm',[[.24,.54,2.40],[.45,.60,1.4],[.746,.60,.41],[.746,.60,-2.63],[.746,.54,-3.39]],.032,12);
 rod('Bầu giảm thanh','Thép đen',[.746,.6,-1.62],[.746,.6,-.78],.093,16);
 box('Bình nhiên liệu','Xanh đậm',[-.848,.748,-.15],[.384,.348,1.13],.086);
 for(const z of [-.54,.21])box('Đai bình','Thép đen',[-.846,.749,z],[.4,.357,.066],.022);
 for(const s of [-1,1])for(const z of [fz,bz]){
  set((z===fz?'Bánh trước':'Bánh đôi sau')+(s===1?' phải':' trái'));
  wheel({x:s*.959,z,r:tyre,w:z===fz?.252:.228,doubled:z===bz});
 }
 return authored(T,built(),basic,key=>/Kem|^Xanh$|Da|Lưng ghế|Chỉ nệm|Chụp đầu ghế|Xanh đậm/.test(key)?'enamel':null);
}
