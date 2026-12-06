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
 'Sơn cabin':[0x426f66,.53,.17], 'Sơn mí':[0x375c55,.64,.13], 'Sơn ván':[0x476451,.75,.08], 'Sơn ván sáng':[0x546b53,.84,.07], 'Sơn gờ':[0x6e8875,.58,.14],
 'Kính':[0x789dab,.15,.1,.36], 'Kính đèn':[0xd5c9ac,.30,.15], 'Gương':[0xa9bdb8,.24,.35], 'Cam':[0xc27735,.35,.05], 'Đỏ':[0x9b4931,.36,.04],
 'Nhôm':[0xa1a697,.46,.46], 'Thép đen':[0x373e37,.84,.18], 'Khe':[0x222925,.94], 'Cao su':[0x262a27,.95], 'Cao su non':[0x32372e,.9], 'Rãnh lốp':[0x171b16,.98], 'Sơn mâm':[0x827b69,.59,.2],
 'Bạt canvas':[0x92886a,.96], 'Canvas nếp':[0x8d825f,.97], 'Vải vá viền':[0x817755,.96], 'Vải viền':[0x746c48,.99], 'Dây gai':[0xbaa67c,.99], 'Sàn gỗ':[0x816745,.87], 'Sàn gỗ nhạt':[0x96764d,.86], 'Da nâu':[0x5e4a37,.77],
 'Biển số':[0xdac898,.48], 'Chữ tối':[0x2a382d,.6]
};
export function build(T,id,{basic=false}={}){
 const {set,box,rod,path,poly,quilt,sphere,rect,surf,strips,ringX,arc,wheel,spring,text,built}=model(T,id||'xe-tai-mui-bat',basic,PA);
 const rt=.361,zf=1.457,zr=-1.395,half=.87;
 set('Sát xi và máy');
 for(const s of [-1,1]){
  box('Dầm dọc','Thép đen',[s*.454,.581,-.013],[.112,.195,4.39],.022);
  for(const z of [zf,zr])spring('Nhíp','Thép đen',s*.487,z,.397,.459,.067);
 }
 for(const z of [-1.985,-1.1,-.288,.538,1.912])box('Thanh ngang','Thép đen',[0,.604,z],[1.428,.116,.106],.015);
 for(const z of [zf,zr]){
  if(z===zr){
   rod('Trục bánh sau','Thép đen',[-.828,rt,z],[.828,rt,z],.062,16);
   sphere('Bầu vi sai','Thép đen',[0,rt,z],[.148,.134,.131]);
  } else {
   path('Cầu trước không chủ động','Thép đen',[[-.816,rt,z],[-.581,.314,z],[.581,.314,z],[.816,rt,z]],.055,14);
  }
 }
 box('Động cơ dưới ghế','Thép đen',[0,.701,1.428],[.646,.429,.634],.096);
 rod('Trục các đăng','Nhôm',[0,.463,zf-.217],[0,.383,zr+.113],.046,16);
 path('Tay đòn lái','Nhôm',[[-.737,.332,zf-.064],[-.593,.357,zf-.183],[.595,.358,zf-.183],[.738,.331,zf-.066]],.023);
 path('Ống pô','Nhôm',[[.205,.581,1.51],[.234,.51,1.074],[.491,.483,.818],[.627,.481,-.93],[.628,.422,-2.20]],.032,12);
 rod('Bầu giảm thanh','Thép đen',[.627,.481,.325],[.627,.481,-.554],.088,18);
 box('Bình nhiên liệu','Sơn mí',[-.680,.598,-.459],[.382,.321,.565],.073);
 for(const z of [-.653,-.291])box('Đai bình','Thép đen',[-.676,.598,z],[.385,.327,.039],.016);
 const S=[[-.067,.165],[-.068,.228],[-.048,.255],[.048,.255],[.068,.235],[.067,.165],[-.067,.165]];
 strips('Bánh dự phòng dưới đuôi','Cao su',S.map(([y,r])=>arc(t=>[r*Math.cos(t*2*Math.PI),.414+y,-1.985+r*Math.sin(t*2*Math.PI)],42)));
 rod('Mâm dự phòng','Sơn mâm',[0,.350,-1.985],[0,.478,-1.985],.168,26);
 box('Thanh đỡ dự phòng','Thép đen',[0,.332,-1.985],[.448,.041,.060],.012);
 rod('Ốc treo dự phòng','Nhôm',[0,.311,-1.985],[0,.545,-1.985],.019,9);
 for(const s of [-1,1]){
  set((s===1?'Phải ':'Trái ')+' bánh trước');
  wheel({x:s*.755,z:zf,r:rt,w:.188});
  set((s===1?'Phải ':'Trái ')+' bánh sau');
  wheel({x:s*.789,z:zr,r:rt,w:.160,doubled:true});
 }
 set('Cabin tôn bo tròn');
 // Green skin runs continuously into the rounded fascia, but there are no
 // triangles over either wheel well, and transparent panes have open apertures.
 const zLo=.804,zHi=2.165,cx=.886,yHip=1.37;
 const pts=arc(t=>zLo+(zHi-zLo)*t,48);
 const archR=.412;
 for(const s of [-1,1]){
  const f=(z)=>{
   const v=(z-zLo)/(zHi-zLo),u=Math.abs(z-zf),arch=u<archR?Math.sqrt(archR**2-u*u)+rt:.0;
   return Math.max(.617+.145*Math.max(0,(v-.789)/.211)**2,arch);
  };
  const X=z=>cx-.063*Math.max(0,(z-1.970)/.195)**2-.018*Math.max(0,(.972-z)/.168)**2;
  const panels=pts.map(z=>{
   const x=X(z),y=f(z);
   return [[s*(x-.042),y,z],[s*x,y+.028,z],[s*(x+.010),Math.min(y+.17,1.031),z],[s*(x+.009),1.267,z],[s*(x-.016),yHip,z]];
  });
  strips('Mặt cánh cửa, dè liền thân','Sơn cabin',panels);
  strips('Đai nẹp dưới cửa','Sơn mí',panels.map(row=>[row[1],row[1].map((p,i)=>p+(i===1?.032:0))]));
  strips('Mặt lòng vè ép','Sơn mí',pts.filter(z=>Math.abs(z-zf)<archR&&f(z)>.625).map(z=>[[s*X(z),f(z)+.023,z],[s*.675,f(z)+.023,z],[s*.676,f(z)+.079,z]]));
  // Four pressed seams delineate the door without painting over the window.
  const seam=[[s*.881,1.37,1.995],[s*.902,1.14,1.950],[s*.897,.880,1.770],[s*.90,.832,1.598],[s*.90,.837,1.138],[s*.902,.867,.936],[s*.902,1.14,.909],[s*.865,1.928,.919]];
  path('Khe ráp cánh cửa','Sơn mí',seam,.0068,7);
  for(const y of [.948,1.267])box('Bản lề cánh','Sơn gờ',[s*.905,y,1.900],[.028,.047,.077],.011);
  box('Ổ khóa cửa','Sơn mí',[s*.906,1.249,1.014],[.046,.057,.149],.020);
  box('Tay nắm cửa','Nhôm',[s*.935,1.255,1.014],[.028,.023,.111],.008);
  rod('Ổ chìa','Nhôm',[s*.909,1.193,1.012],[s*.918,1.193,1.012],.015,12);
  box('Bậc bước cabin','Thép đen',[s*.849,.568,.943],[.271,.076,.331],.027);
  for(const z of [.828,.885,.943,1.001,1.058])box('Gân chống trượt','Nhôm',[s*.869,.608,z],[.198,.013,.023],.005);
  const W=[[s*.874,1.375,1.916],[s*.874,1.375,.922],[s*.819,1.947,.950],[s*.819,1.942,1.769]];
  quilt('Kính cửa','Cao su',W,null,.029);
  path('Sash đứng','Nhôm',[[s*.861,1.419,1.753],[s*.820,1.902,1.771]],.010,7);
  path('Cột kính trước','Sơn cabin',[W[0],W[3]],.062,12);
  path('Trụ sau','Sơn cabin',[W[1],W[2]],.053,12);
 }
 const F=[
  [.655,.794,2.173,.141],[.737,.831,2.251,.139],[.858,.846,2.277,.113],[1.03,.856,2.284,.116],[1.184,.864,2.274,.129],[1.286,.872,2.237,.114],[1.374,.869,2.152,.064]
 ];
 const make=(row)=>arc(t=>[(2*t-1)*row[1],row[0],row[2]-row[3]*Math.abs(2*t-1)**3],30);
 strips('Fascia arrondie','Sơn cabin',F.map(make));
 const zfmax=2.287;
 box('Mặt ca-lăng lõm','Khe',[0,1.015,zfmax-.006],[.932,.305,.048],.030);
 for(let j=0;j<6;j++){
  box('Khe ca-lăng ngang','Sơn gờ',[0,.894+j*.048,zfmax+.024],[.887,.017,.024],.006);
 }
 box('Huy hiệu không nhãn','Nhôm',[0,1.194,zfmax-.005],[.209,.044,.020],.007);
 for(const s of [-1,1]){
  const x=s*.646,Z=2.238;
  box('Hộc pha','Thép đen',[x,1.038,Z],[.339,.232,.094],.042);
  box('Viền chóa','Nhôm',[x,1.050,Z+.050],[.281,.187,.036],.032);
  box('Kính pha gân','Kính đèn',[x,1.052,Z+.074],[.236,.151,.028],.022);
  for(let j=-3;j<=3;j++)box('Gân kính pha','Biển số',[x+j*.025,1.052,Z+.091],[.005,.124,.004],.001);
  box('Xi nhan cua','Cam',[s*.812,.946,Z-.007],[.099,.079,.060],.018);
  path('Tay gương','Thép đen',[[s*.886,1.535,1.915],[s*1.002,1.601,2.002],[s*1.136,1.658,1.944]],.017);
  box('Vỏ gương','Thép đen',[s*1.137,1.700,1.905],[.148,.236,.073],.028);
  box('Mặt gương','Gương',[s*1.137,1.700,1.863],[.122,.188,.014],.012);
 }
 const bumper=arc(t=>[-.9+1.8*t,.728,2.366-.131*Math.abs(2*t-1)**4],24);
 strips('Cản thép định hình','Thép đen',[bumper.map(([x,y,z])=>[x,y-.06,z-.035]),bumper,bumper.map(([x,y,z])=>[x,y+.058,z-.043])]);
 path('Kẻ cản','Nhôm',bumper.map(([x,y,z])=>[x,y+.018,z+.01]),.012);
 box('Biển số','Biển số',[0,.745,2.390],[.335,.108,.019],.012);
 text('Số xe','Chữ tối','51-215',0,.735,2.403,.0125);
 // Air and seating remain visible through the cab panes.
 const wind=[[-.813,1.381,2.094],[.813,1.381,2.094],[.744,1.956,1.771],[-.744,1.956,1.771]];
 quilt('Kính lái chuẩn nghiêng','Cao su',wind,null,.033);
 for(const s of [-1,1])path('Cần gạt','Thép đen',[[s*.52,1.397,2.096],[s*.33,1.546,2.018],[s*.071,1.602,1.987]],.008);
 const Rz=arc(t=>.824+(1.84-.824)*t,35);
 strips('Nóc cabin dập','Sơn cabin',Rz.map(z=>{
  const lift=Math.max(0,(z-1.68)/.16)**2+.62*Math.max(0,(.914-z)/.09)**2;
  return arc(s=>[(2*s-1)*(.844-.056*lift),1.955+.160*Math.sin(s*Math.PI)-.058*lift,z-.029*lift*Math.abs(2*s-1)],24);
 }));
 const header=arc(t=>[-.744+1.488*t,1.950,1.769],22);
 const eaves=header.map(([x])=>[x,1.950+.111*Math.cos((x/.807)*Math.PI/2),1.814]);
 strips('Trán cabin hàn liền nóc','Sơn cabin',[header,eaves]);
 box('Vách lưng cabin','Sơn cabin',[0,1.203,.822],[1.72,.449,.098],.034);
 box('Vòm sau cabin','Sơn cabin',[0,1.959,.834],[1.713,.146,.092],.035);
 quilt('Kính sau','Cao su',rect(-.777,.777,1.416,1.909,.806),null,.028);
 set('Cụm ghế và tay lái');
 box('Sàn cabin','Thép đen',[0,.906,1.45],[1.566,.082,1.134],.026);
 box('Táp-lô','Sơn mí',[0,1.291,1.969],[1.57,.172,.323],.051);
 for(const s of [-1,1]){
  box('Ghế cabin','Da nâu',[s*.402,1.064,1.278],[.59,.127,.485],.046);
  box('Tựa ghế cabin','Da nâu',[s*.402,1.272,1.041],[.585,.445,.121],.054);
 }
 rod('Trục lái','Thép đen',[-.404,1.189,1.895],[-.404,1.415,1.725],.033,11);
 path('Vô lăng','Cao su',arc(t=>[-.404+.173*Math.cos(t*2*Math.PI),1.415+.091*Math.sin(t*2*Math.PI),1.725+.149*Math.sin(t*2*Math.PI)],25),.016);
 rod('Nan vô lăng','Nhôm',[-.565,1.415,1.725],[-.245,1.415,1.725],.011,8);
 path('Cần số','Nhôm',[[0,.948,1.418],[0,1.138,1.417],[-.041,1.259,1.381]],.016);
 sphere('Núm cần số','Cao su',[-.041,1.264,1.381],[.037,.023,.029]);
 set('Thùng chở hàng');
 for(let i=0;i<10;i++){
  const x=(i-4.5)*.169;
  box('Ván sàn',i%4===0?'Sàn gỗ nhạt':'Sàn gỗ',[x,.867,-.785],[.165,.081,2.972],.010);
 }
 for(const s of [-1,1]){
  for(let j=0;j<3;j++)box('Ván bửng',j===1?'Sơn ván sáng':'Sơn ván',[s*.889,.985+j*.156,-.785],[.068,.148,3.00],.016);
  for(const z of [-2.24,-1.53,-.80,-.057,.687]){
   box('Cọc bửng','Sơn mí',[s*.929,1.152,z],[.054,.481,.065],.010);
   rod('Đinh rút','Nhôm',[s*.949,1.345,z],[s*.962,1.345,z],.012,8);
   rod('Móc dây','Thép đen',[s*.947,1.186,z],[s*.994,1.195,z],.019,8);
  }
  for(const z of [-2.121,-.79,.562])box('Bản lề bửng','Thép đen',[s*.939,.958,z],[.064,.116,.044],.010);
  box('Tấm chắn bùn','Cao su',[s*.787,.433,-1.850],[.296,.337,.046],.012);
  box('Đèn đuôi nền','Thép đen',[s*.734,.744,-2.255],[.292,.105,.110],.018);
  box('Đèn đỏ','Đỏ',[s*.781,.746,-2.318],[.148,.073,.041],.015);
  box('Xi nhan đuôi','Cam',[s*.648,.746,-2.318],[.087,.073,.039],.015);
  box('Khóa bửng sau','Nhôm',[s*.825,1.292,-2.324],[.063,.086,.036],.012);
 }
 for(const z of [-2.279,.727])for(let j=0;j<3;j++)box('Ván bửng đầu cuối',j===0?'Sơn ván sáng':'Sơn ván',[0,.985+j*.156,z],[1.81,.148,.063],.011);
 box('Cản sau','Thép đen',[0,.601,-2.241],[1.833,.114,.148],.024);
 // Cloth follows the actual metal hoops. Between them the weighted hem
 // and the upper canvas sag in the center of each span.
 set('Ống vòm đỡ bạt');
 const B=[-2.263,-1.526,-.781,-.043,.689];
 function cross(v){
  if(v<.20)return [-.862,1.429+v*.55/.20];
  if(v>.80)return [.862,1.429+(1-v)*.55/.20];
  const a=Math.PI*(v-.20)/.60;
  return [-.862*Math.cos(a),1.98+.367*Math.sin(a)];
 }
 for(const z of B){
  path('Vòm ống','Thép đen',arc(t=>[...cross(t),z],28),.019,7);
  for(const s of [-1,1]) rod('Cốt vòm','Thép đen',[s*.857,1.276,z],[s*.862,1.451,z],.024,9);
 }
 set('Bạt canvas, dây và khoen');
 function cover(v,z){
  const i=Math.max(0,Math.min(B.length-2,B.findIndex((x,j)=>j<B.length-1&&z<=B[j+1]+.0001)));
  const t=Math.max(0,Math.min(1,(z-B[i])/(B[i+1]-B[i]))),g=Math.sin(t*Math.PI);
  const [x,y]=cross(v),edge=Math.pow(Math.abs(2*v-1),7);
  const bay=.038+.004*Math.sin(i*5);
  // Only the tied lower hem is gathered. On each bow the zero-drop
  // condition keeps canvas seated directly against the underlying tube.
  const bow=B.reduce((a,b)=>Math.abs(z-a)<Math.abs(z-b)?a:b),d=z-bow;
  const tie=Math.exp(-Math.pow(d/.104,2))*edge;
  const fold=Math.sin(105*d)*tie*.009;
  const pulled=.026*tie;
  // Keep radial clearance above the solid bow, including the vertical legs.
  // The tire-like silhouette of the canvas is lit by its curvature alone.
  const a=Math.PI*Math.max(0,Math.min(1,(v-.20)/.60));
  const nX=-Math.cos(a)*.367,nY=Math.sin(a)*.862,n=Math.hypot(nX,nY);
  const offset=.031+edge*.010;
  return [x+offset*nX/n+Math.sign(x)*(.021*g*g*edge+fold-pulled*.28),
          y+offset*nY/n-(bay*(1-edge)+.009*edge)*g*g+fold*.69-pulled,
          z];
 }
 const Z=arc(t=>B[0]+(B.at(-1)-B[0])*t,96);
 strips('Mặt bạt căng và chùng','Bạt canvas',Z.map(z=>arc(v=>cover(v,z),48)));
 // Small sewn reinforcements cap the lower side of each tie instead of 
 // carrying a stripe or repeated wrinkle all the way up the roof.
 for(const side of [-1,1])for(const z of B){
  const v=side===1?1:0, into=(value)=>side===1?1-value:value;
  const low=Math.max(B[0],z-.063),high=Math.min(B.at(-1),z+.063);
  const patch=[
   cover(v,low),cover(v,high),cover(into(.038),Math.min(B.at(-1),z+.033)),cover(into(.038),Math.max(B[0],z-.033))
  ].map(p=>[p[0]+side*.0055,p[1],p[2]]);
  poly('Miếng vá đục lỗ mép bạt','Vải vá viền',patch);
  const dirt=patch.map(p=>[p[0]+side*.0014,p[1],p[2]]);
  path('Mí may miếng gia cố','Vải viền',[dirt[0],dirt[3],dirt[2],dirt[1]],.0039,7);
 }
 for(const side of [-1,1])for(const z of B.slice(1,-1)){
  // Reinforced over-bow seam is nearly the same cloth colour.
  const P=arc(v=>{const p=cover(v,z);return [p[0]+Math.sign(p[0])*.0048,p[1]+.0036,p[2]];},32);
  path('Mí kép qua vòm','Canvas nếp',P,.0043,7);
 }
 for(const v of [0,1])path('Gấu vải','Vải viền',Z.map(z=>cover(v,z)),.017);
 for(const z of [B[0],B.at(-1)]){
  path('Mép may đầu mui','Vải viền',arc(v=>{const a=cover(v,z);a[2]+=(z<0?-.005:.005);return a;},30),.018,7);
 }
 for(const s of [-1,1]){
  for(let i=0;i<B.length;i++){
   const z=B[i],v=s===1?.998:.002;
   const a=cover(v,z-.049),b=cover(v,z+.049),K=[s*.973,1.217,z];
   for(const A of [a,b]){
    const x=A[0]+s*.012;
    path('Khoen đồng','Nhôm',arc(t=>[x,A[1]+.014*Math.sin(t*2*Math.PI),A[2]+.014*Math.cos(t*2*Math.PI)],9),.005);
   }
   path('Dây neo tam giác','Dây gai',[[a[0]+s*.020,a[1]-.004,a[2]],K,[b[0]+s*.020,b[1]-.004,b[2]]],.008);
   sphere('Nút dây','Dây gai',K,[.016,.017,.014]);
  }
 }
 rod('Rèm cuốn phía sau','Bạt canvas',[-.828,2.071,-2.281],[.828,2.071,-2.281],.081,22);
 for(const x of [-.607,-.238,.238,.607]){
  rod('Đai cuộn','Dây gai',[x-.019,2.071,-2.281],[x+.019,2.071,-2.281],.085,22);
  path('Vòng dây lên sườn','Dây gai',[[x,2.149,-2.280],[x,2.206,-2.269],cover((x+.90)/1.80,-2.26)],.008);
 }
 const R=authored(T,built(),basic,(key,name)=>/Bạt canvas|Canvas nếp|Vải viền|Vải vá viền/.test(key)?'canvas':/Sơn cabin|Sơn mí|Sơn ván|Sơn gờ/.test(key)?'enamel':null);R.rotateY(-Math.PI/2);R.updateMatrixWorld(true);
 // Bake heading to preserve inherited placement and support the historical GLB exporter.
 for(const m of R.children)m.geometry.rotateY(-Math.PI/2);
 R.rotation.set(0,0,0);R.updateMatrixWorld(true);return R;
}
