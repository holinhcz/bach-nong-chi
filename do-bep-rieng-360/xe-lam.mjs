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
 'Xanh thân':[0x2b7565,.54,.14], 'Xanh chân':[0x225245,.67,.11], 'Xanh vá':[0x276653,.66,.12], 'Kem mui':[0xcbb998,.55,.10], 'Gờ kem':[0xd7c3a1,.49,.13], 'Sơn gờ kính':[0xcbb698,.47,.13], 'Kính':[0x8ab5b8,.18,.06,.20],
 'Nhôm':[0x9faaa0,.39,.52], 'Thép đen':[0x373f39,.8,.20], 'Khe':[0x202a25,.9], 'Cao su':[0x262a28,.92], 'Cao su non':[0x30342e,.9], 'Rãnh lốp':[0x181b19,.99], 'Sơn mâm':[0xbcb093,.58,.22],
 'Đèn':[0xd8caa8,.3,.15], 'Cam':[0xbd7540,.39,.03], 'Đỏ':[0x9b4130,.38,.03], 'Da':[0x654635,.73], 'Đệm nâu':[0x805637,.73], 'Chỉ ghế':[0x9f7350,.80], 'Sơn biển':[0xd2bc94,.65],
};
export function build(T,id,{basic=false}={}){
 const {set,box,rod,path,poly,quilt,sphere,rect,surf,strips,ringX,arc,wheel,spring,text,built}=model(T,id||'xe-lam',basic,PA);
 const R=.288,frontW=1.114,rearW=-.962;
 set('Gầm, cầu sau và phanh');
 for(const s of [-1,1]){
  box('Dầm thép','Thép đen',[s*.404,.529,-.207],[.093,.172,2.156],.016);
  spring('Nhíp sau','Thép đen',s*.405,rearW,.321,.403);
  for(const z of [-1.38,-.59,.163,.675])box('Bát khung','Thép đen',[s*.405,.586,z],[.141,.11,.117],.015);
 }
 for(const z of [-1.38,-.59,.163,.675])box('Giằng ngang','Thép đen',[0,.577,z],[1.224,.097,.081],.012);
 rod('Trục sau','Thép đen',[-.645,R,rearW],[.645,R,rearW],.055,12);
 sphere('Vi sai','Thép đen',[0,R,rearW],[.142,.115,.125]);
 box('Vỏ máy','Nhôm',[0,.43,-.608],[.438,.351,.535],.078);
 for(let i=0;i<4;i++)box('Cánh tản nhiệt','Thép đen',[0,.544,-.468+i*.061],[.398,.110,.016],.004);
 rod('Trục các đăng','Thép đen',[0,.387,-.741],[0,R,-.913],.048,12);
 path('Ống pô','Nhôm',[[.18,.414,-.507],[.31,.301,-.583],[.31,.275,-1.328],[.42,.278,-1.515]],.021,12);
 rod('Bầu xả','Thép đen',[.31,.275,-.78],[.31,.275,-1.20],.06,16);
 set('Bánh trước và cổ lái');
 wheel({x:0,z:frontW,r:R,w:.111});
 for(const s of [-1,1]){
  path('Càng nhún trước','Nhôm',[[s*.076,R,frontW],[s*.127,.412,1.102],[s*.125,.676,.976],[s*.112,.737,.947]],.021,12);
  rod('Ống lồng','Thép đen',[s*.125,.507,1.054],[s*.125,.669,.98],.036,14);
  rod('Êcu trục trước','Nhôm',[s*.085,R,frontW],[s*.103,R,frontW],.027,6);
 }
 rod('Vai càng','Thép đen',[-.12,.731,.95],[.12,.731,.95],.031,12);
 rod('Cổ lái chịu lực','Thép đen',[0,.686,.976],[0,1.266,.792],.064,16);
 path('Ống khung tam giác','Thép đen',[[0,.69,.955],[-.339,.564,.722],[0,.566,.487],[.339,.564,.722],[0,.69,.955]],.036,10);
 const mud=arc(t=>{
  const a=.135*Math.PI+t*.77*Math.PI;
  return arc(v=>[(v-.5)*.211,R+.346*Math.sin(a)-.033*(2*v-1)**2,frontW+.346*Math.cos(a)],10);
 },30);
 strips('Vè bánh trước','Gờ kem',mud);
 for(const i of [0,mud.length-1])rod('Gấp vè','Nhôm',mud[i][0],mud[i].at(-1),.009,10);
 for(const s of [-1,1]){
  set(s===1?'Bánh sau phải':'Bánh sau trái');
  wheel({x:s*.648,z:rearW,r:R,w:.117});
 }
 set('Yếm dập mũi xe');
 // Rounded lower cowling narrowing under the front and sweeping into two leg shields.
 function shell(xmax,y,z,bow){
  return arc(t=>[xmax*Math.sin((t-.5)*Math.PI),y,z-bow*(1-Math.cos((t-.5)*Math.PI))],32);
 }
 const P=[
  shell(.382,.539,1.407,.509),shell(.482,.600,1.518,.528),shell(.556,.751,1.571,.536),
  shell(.607,.947,1.573,.574),shell(.597,1.087,1.551,.556),shell(.584,1.154,1.516,.535),
  shell(.566,1.185,1.446,.479),shell(.515,1.188,1.363,.407)
 ];
 strips('Tôn yếm bo','Xanh thân',P);
 strips('Vành chân yếm','Xanh chân',P.slice(0,2));
 for(const s of [-1,1]){
  const i=s===1?P[0].length-1:0;
  path('Gờ dập hai bên','Xanh vá',P.map(row=>row[i]),.026,9);
  path('Đai ngang thân','Gờ kem',[P[5][i],P[5][i].map((a,k)=>k===2?a-.38:a)],.017,8);
 }
 path('Gờ ngang mũi','Gờ kem',P[5].map(([x,y,z])=>[x,y+.002,z+.008]),.016);
 stripGear();
 function stripGear(){
  const Z=1.584;
  box('Mặt khe hút mũi','Xanh chân',[0,.841,Z-.036],[.55,.172,.111],.047);
  for(let i=0;i<5;i++)box('Nan thoáng mũi','Khe',[0,.776+i*.032,Z+.022],[.419+.011*i,.013,.029],.006);
  for(const s of [-1,1]){
   const x=s*.375,dz=1.482;
   sphere('Ụ dập giữ đèn','Xanh vá',[x,1.023,dz-.043],[.142,.142,.093]);
   rod('Chóa đèn tròn','Thép đen',[x,1.023,dz-.01],[x,1.023,dz+.072],.121,24);
   rod('Vòng xi đèn','Nhôm',[x,1.023,dz+.055],[x,1.023,dz+.080],.111,26);
   sphere('Kính đèn','Đèn',[x,1.023,dz+.082],[.100,.100,.034]);
   box('Xi nhan','Cam',[s*.466,.861,dz-.060],[.109,.054,.054],.016);
  }
  box('Biển con','Xanh chân',[0,.681,Z-.004],[.225,.077,.028],.007);
  text('Số xe','Sơn biển','51-27',0,.671,Z+.012,.008);
  path('Cản trước sắt','Nhôm',P[1].filter((_,i)=>i>2&&i<30).map(([x,y,z])=>[x,y-.006,z+.026]),.016);
 }
 set('Sàn, thành hai bên và bậc');
 box('Sàn khoang khách','Thép đen',[0,.683,-.466],[1.355,.078,1.985],.027);
 for(let j=0;j<7;j++)box('Gân sàn','Nhôm',[0,.727,-1.294+j*.250],[1.27,.013,.021],.006);
 for(const s of [-1,1]){
  const z1=s===1?.091:.426;
  strips('Hông tôn uốn','Xanh thân',[[[s*.620,.645,-1.419],[s*.665,.715,-1.480],[s*.688,.835,-1.491],[s*.690,1.132,-1.446],[s*.680,1.192,-1.385]],[[s*.622,.645,z1-.07],[s*.703,.717,z1-.011],[s*.718,.822,z1],[s*.714,1.135,z1],[s*.698,1.183,z1-.003]]]);
  rod('Cạp hông bóng','Gờ kem',[s*.681,1.18,-1.39],[s*.698,1.179,z1],.019);
  rod('Thanh thấp hông','Xanh chân',[s*.649,.757,-1.42],[s*.715,.765,z1],.032);
  const yz=rearW;
  const v=arc(t=>{
   const a=t*Math.PI*.90+Math.PI*.05;
   return [[s*.595,R+.333*Math.sin(a),yz+.333*Math.cos(a)],
           [s*.751,R+.333*Math.sin(a)-.014,yz+.333*Math.cos(a)],
           [s*.774,R+.325*Math.sin(a)-.028,yz+.325*Math.cos(a)]];
  },26);
  strips('Lòng vè sau','Xanh chân',v);
  for(const z of [z1,-.628,-1.367]){
   rod('Trụ mui chịu lực','Xanh thân',[s*.68,1.125,z],[s*.623,z< -1.20?1.879:1.886,z],.025,12);
   box('Đế bắt mui phía trong','Kem mui',[s*.631,z< -1.20?1.881:1.886,z],[.106,.025,.083],.010);
   box('Chân tán trụ','Xanh vá',[s*.686,1.162,z],[.042,.111,.084],.016);
  }
  rod('Thanh chống ngã','Nhôm',[s*.665,1.414,-1.360],[s*.666,1.414,z1],.019);
  for(const z of [-1.20,-.65,-.18]){
   box('Bệ ghế','Thép đen',[s*.452,.790,z],[.11,.155,.106],.019);
  }
  box('Đệm ghế khách','Đệm nâu',[s*.478,.934,-.65],[.352,.133,1.432],.050);
  box('Tựa ghế khách','Da',[s*.627,1.108,-.65],[.097,.265,1.393],.042);
  // Thin upholstery piping wraps the ends, with the seam below the sitting surface.
  path('Mí ghế khách','Chỉ ghế',[[s*.637,.962,-1.32],[s*.615,.974,-1.367],[s*.345,.974,-1.367],[s*.306,.966,-1.33],[s*.306,.966,.025],[s*.344,.974,.059],[s*.608,.974,.059],[s*.635,.964,.016]],.0065);
  path('Đường may tựa','Chỉ ghế',[[s*.573,1.153,-1.331],[s*.573,1.211,-1.286],[s*.573,1.211,-.013],[s*.573,1.159,.037]],.0065);
  for(const z of [-1.23,-.132])box('Tấm đỡ dưới đệm','Sơn gờ kính',[s*.466,.866,z],[.211,.036,.115],.012);
  path('Tay vịn cửa đuôi','Nhôm',[[s*.541,.804,-1.423],[s*.553,.870,-1.545],[s*.553,1.391,-1.543],[s*.541,1.516,-1.423]],.023);
  box('Đèn hậu','Xanh chân',[s*.592,.956,-1.467],[.141,.174,.048],.024);
  box('Mặt đèn hậu','Đỏ',[s*.592,.978,-1.495],[.105,.084,.031],.018);
  box('Xi nhan hậu','Cam',[s*.592,.910,-1.497],[.105,.037,.028],.012);
  path('Giá tam giác bậc','Thép đen',[[s*.396,.527,-1.360],[s*.396,.439,-1.685],[s*.396,.590,-1.388]],.028,9);
 }
 box('Bậc thép sau','Nhôm',[0,.437,-1.584],[.953,.057,.241],.021);
 for(let k=0;k<3;k++)box('Gân bậc','Cao su',[0,.468,-1.491-k*.065],[.876,.012,.025],.007);
 box('Bước phụ cửa lái phải','Thép đen',[.669,.458,.53],[.256,.052,.389],.015);
 box('Gân bước phụ','Nhôm',[.700,.488,.54],[.178,.013,.339],.006);
 set('Khoang lái');
 box('Sàn chân lái','Thép đen',[0,.653,.688],[1.116,.085,.687],.043);
 box('Hộc chân ghế','Xanh chân',[0,.787,.393],[.549,.218,.375],.044);
 box('Đệm lái','Đệm nâu',[0,.945,.416],[.656,.126,.425],.052);
 box('Tựa lái','Da',[0,1.104,.229],[.606,.217,.101],.044);
 box('Mặt đồng hồ','Xanh chân',[0,1.181,1.074],[.507,.087,.198],.027);
 rod('Đồng hồ','Nhôm',[0,1.215,1.099],[0,1.231,1.099],.056,18);
 rod('Mặt đồng hồ','Khe',[0,1.231,1.099],[0,1.234,1.099],.048,18);
 path('Cột lái','Thép đen',[[0,1.113,.878],[0,1.306,.812],[0,1.402,.761]],.023);
 path('Ghi đông','Nhôm',[[-.335,1.415,.686],[-.233,1.417,.745],[0,1.403,.766],[.233,1.417,.745],[.335,1.415,.686]],.022,12);
 for(const s of [-1,1]){
  rod('Tay cao su','Cao su',[s*.233,1.417,.745],[s*.335,1.415,.685],.031,12);
  path('Tay bóp','Nhôm',[[s*.304,1.406,.72],[s*.282,1.413,.804],[s*.199,1.420,.813]],.008,8);
  path('Dây phanh','Cao su',[[s*.26,1.406,.805],[s*.14,1.34,.837],[s*.066,1.17,.892],[s*.051,.741,.995],[s*.077,.311,1.105]],.0068,7);
  path('Tay gương','Nhôm',[[s*.226,1.421,.744],[s*.416,1.505,.815],[s*.521,1.633,.841]],.011);
  box('Gương hậu','Nhôm',[s*.513,1.646,.838],[.144,.085,.033],.014);
 }
 const win=[[-.542,1.187,1.282],[.542,1.187,1.282],[.479,1.852,1.077],[-.479,1.852,1.077]];
 quilt('Kính trước khung ép','Cao su',win,null,.021);
 for(const s of [-1,1]){
  // Painted structural posts sit outboard of the inset rubber; the silver
  // edge is only a narrow separate bead, not a fat tube drawn over the glass.
  const A=[s*.570,1.182,1.276], B=[s*.509,1.876,1.073];
  path('Trụ chịu lực kính','Sơn gờ kính',[A,B,[s*.535,1.907,1.061]],.0225,11);
  path('Gân sáng mép kính','Nhôm',[[s*.572,1.192,1.293],[s*.511,1.867,1.090]],.006,7);
  const ab=[s*.574,1.188,1.295];
  rod('Chốt giữ chân trụ','Nhôm',[ab[0],ab[1],ab[2]-.008],ab,.008,8);
 }
 path('Ron đỡ dưới kính','Cao su',[[-.507,1.181,1.291],[0,1.177,1.324],[.507,1.181,1.291]],.0095);
 path('Nẹp chân liền máng','Sơn gờ kính',arc(t=>[(t-.5)*1.109,1.163+.022*Math.abs(2*t-1),1.324-.051*Math.abs(2*t-1)**2],20),.014,8);
 path('Gạt nước','Thép đen',[[-.269,1.245,1.291],[-.106,1.499,1.219],[.179,1.572,1.196]],.0095);
 set('Mui tôn riêng và gân ép');
 const can=arc(t=>{
  const z=-1.54+2.732*t,edge=Math.max(0,(Math.abs(t-.5)-.410)/.09);
  return arc(s=>[(.698-.064*edge*edge)*(2*s-1),1.885+.116*Math.sin(s*Math.PI)-.024*edge*edge,z],24);
 },34);
 strips('Mui sơn kem','Kem mui',can);
 const brow=arc(t=>[-.479+.958*t,1.851,1.077],16);
 const dome=brow.map(([x])=>[x,1.861+.116*Math.cos((x/.634)*Math.PI/2),1.131]);
 strips('Trán kính uốn liền mui','Kem mui',[brow,dome]);
 for(const s of [-1,1]){
  const P=can.map(row=>row[s===1?row.length-1:0]);
  path('Nẹp giọt nước','Gờ kem',P,.022);
  strips('Gờ mui gập','Kem mui',[P,P.map(([x,y,z])=>[x*.94,y-.037,z])]);
 }
 for(const x of [-.407,-.205,0,.205,.407]){
  const y=1.882+.116*Math.cos(x/.698*Math.PI/2);
  path('Gân dập mui','Gờ kem',[[x,y,.975],[x,y+.006,.747],[x,y+.006,-1.221],[x,y,-1.380]],.0085);
 }
 return authored(T,built(),basic,key=>/Kem mui|Sơn gờ kính|Gờ kem|Xanh thân|Xanh vá|^Da$|Đệm nâu|Chỉ ghế/.test(key)?'enamel':null);
}
