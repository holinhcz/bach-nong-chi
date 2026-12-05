export function build(THREE,id,{basic=false}={}){
 const group=new THREE.Group(), V=(x,y,z)=>new THREE.Vector3(x,y,z);
 const srgb=x=>new THREE.Color(x);
 function mesh(g,geometry,material,name){
  const m=new THREE.Mesh(geometry,material);m.name=name;
  m.castShadow=true;m.receiveShadow=true;g.add(m);return m;
 }
 function lathe(g,p,paint,material,name){
  const steps=basic?56:96;
  const geometry=new THREE.LatheGeometry(p.map(([r,y])=>new THREE.Vector2(r,y)),steps);
  geometry.deleteAttribute("uv");
  const pos=geometry.getAttribute('position'),colors=[];
  for(let i=0;i<=steps;i++)for(let j=0;j<p.length;j++){
   const a=i/steps*Math.PI*2,k=i*p.length+j;
   let c=paint(j,a,pos.getX(k),pos.getY(k),pos.getZ(k));
   colors.push(c.r,c.g,c.b);
  }
  geometry.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
  return mesh(g,geometry,material,name);
 }
 const phi=Math.PI*2;
 const cream=srgb(0xf3ecd8), footCream=srgb(0xd2b48d), ink=srgb(0x365979), inkLight=srgb(0x63809b);
 const ceramic=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.34,metalness:0,vertexColors:true});
 ceramic.name='Men ngà và nét lam';
 const glazePaint=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.39,metalness:0,vertexColors:true,side:THREE.FrontSide});
 glazePaint.name='Họa tiết lam dưới men';
 function ceramicColor(foot,j,a,x,y,z){
  const c=(foot.has(j)?footCream:cream).clone();
  return c.multiplyScalar(.987+.013*Math.sin(a*13+y*211)+.009*Math.cos(a*39-j*.79)+.004*Math.sin(x*230-z*145));
 }
 function lerpOuter(poly,w){
  for(let i=1;i<poly.length;i++){
   if(w<=poly[i][0]){const [a,b]=poly[i-1],[c,d]=poly[i],f=Math.max(0,Math.min(1,(w-a)/(c-a)));return b+(d-b)*f;}
  }
  return poly.at(-1)[1];
 }
 function paintedBands(segments){
  const p=[],c=[],f=[],n=basic?72:90;
  for(const [surface,lo,hi,rev,tint] of segments){
   const start=p.length/3;
   for(let i=0;i<=n;i++){
    const a=i*phi/n,wave=.00012*Math.sin(a*9)+.00006*Math.cos(a*21);
    for(const edge of [lo,hi]){
     p.push(...surface(a,edge+wave));
     const col=tint.clone().lerp(inkLight,.095+.09*Math.sin(a*9)+.025*Math.sin(a*21));
     c.push(...col.toArray());
    }
    if(i){const u=start+(i-1)*2;if(rev)f.push(u,u+1,u+2,u+1,u+3,u+2);else f.push(u,u+2,u+1,u+1,u+2,u+3);}
   }
  }
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));
  g.setIndex(f);g.computeVertexNormals();const m=mesh(group,g,glazePaint,'Đường chỉ lam quanh miệng');if(basic)m.renderOrder=1;
 }
 function floral(surface,period,style){
  const ps=[],cs=[],is=[];
  function stroke(a,points,width,tint){
   const n=basic?12:18, off=ps.length/3;
   for(let i=0;i<=n;i++){
    const t=i/n,o=1-t,p=t*t*t,q=o*o*o;
    const s=q*points[0][0]+3*o*o*t*points[1][0]+3*o*t*t*points[2][0]+p*points[3][0];
    const r=q*points[0][1]+3*o*o*t*points[1][1]+3*o*t*t*points[2][1]+p*points[3][1];
    const swell=width*(.13+.87*Math.pow(Math.sin(Math.PI*t),.78));
    for(const side of [-1,1]){
     ps.push(...surface(a+s+side*swell,r));
     const c=tint.clone().lerp(inkLight,.08+.15*Math.sin(t*10+a)).multiplyScalar(.97+.04*Math.sin(i*4.95+side*2));
     cs.push(c.r,c.g,c.b);
    }
    if(i>0){const u=off+2*(i-1);if(style==='bowl')is.push(u,u+2,u+1,u+1,u+2,u+3);else is.push(u,u+1,u+2,u+1,u+3,u+2);}
   }
  }
  for(let i=0;i<period;i++){
   const a=phi*(i+.23)/period+.009*Math.sin(i*4.1),k=(style==='bowl'?0.0105:0.081)+.0007*Math.sin(i*2.17);
   const h=style==='bowl'?0.027:0.014;
   stroke(a,[[-.088,k],[.012,k+.19*h],[.076,k+.73*h],[.161,k+h]],.010,ink);
   stroke(a,[[.016,k+.25*h],[-.076,k+.38*h],[-.136,k+.61*h],[-.126,k+.82*h]],.027,inkLight);
   stroke(a,[[.050,k+.58*h],[.145,k+.60*h],[.206,k+.72*h],[.209,k+.95*h]],.026,ink);
  }
  const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(ps,3));geo.setAttribute('color',new THREE.Float32BufferAttribute(cs,3));geo.setIndex(is);geo.computeVertexNormals();
  const m=mesh(group,geo,glazePaint,'Nét nhánh lá lam');
  if(basic)m.renderOrder=2;
  return m;
 }
 if(id==='chen-men'){
  group.name='Chén men ngà vẽ lam';
  // Closed section: recessed underside, projecting foot ring, exterior, rounded lip, then deep inner well.
  const p=[
   [0,.0039],[.018,.0039],[.0248,.0039],[.0258,.0037],[.0263,.0028],[.0265,.0007],[.0271,0],[.0292,0],
   [.0301,.0009],[.0304,.0039],[.0313,.0052],[.0345,.0062],[.0392,.0085],[.0438,.0123],[.0484,.0172],[.0532,.0233],
   [.0576,.0301],[.0613,.0374],[.0642,.0451],[.0657,.0503],[.06609,.05165],[.06645,.05308],[.0668,.05460],
   [.06722,.05634],[.06757,.0580],[.06782,.0597],[.068,.0614],[.06791,.06213],[.0676,.06275],[.067,.06308],
   [.06622,.06307],[.06558,.06270],[.06515,.06202],[.06492,.06118],[.06477,.05995],[.06445,.05830],[.06416,.05695],
   [.06380,.05555],[.06342,.05412],[.06205,.04910],[.05947,.04221],[.05618,.03517],[.05205,.02842],[.04724,.02247],
   [.04161,.01732],[.03503,.01349],[.02771,.01123],[.02055,.01046],[.013,.01026],[0,.01024]
  ];
  const feet=new Set([4,5,6,7,8]);
  lathe(group,p,(...args)=>ceramicColor(feet,...args),ceramic,'Thân chén, lòng men và chân kiềng');
  const outProfile=p.slice(12,28).map(([r,y])=>[y,r]), inProfile=p.slice(33,40).reverse().map(([r,y])=>[y,r]);
  const outside=(a,y)=>{const r=lerpOuter(outProfile,y)+.00013;return [r*Math.cos(a),y,r*Math.sin(a)];};
  const inside=(a,y)=>{const r=lerpOuter(inProfile,y)-.00020;return [r*Math.cos(a),y,r*Math.sin(a)];};
  paintedBands([[outside,.0523,.0532,true,inkLight],[outside,.0572,.0593,true,ink],[inside,.0578,.0593,false,ink]]);
  floral(outside,9,'bowl');
  group.userData.dimensions='Ø 13,6 × 6,3 cm';
 }else if(id==='dia-men'){
  group.name='Dĩa men ngà vẽ lam';
  const p=[
   [0,.0046],[.036,.0046],[.053,.0046],[.055,.0045],[.056,.0028],[.0562,.0008],[.057,0],[.0594,0],[.0603,.0007],[.0609,.0034],
   [.0651,.0043],[.0730,.0052],[.0802,.0065],[.0879,.0086],[.0946,.0112],[.1005,.0141],[.1053,.0170],[.1095,.0199],
   [.1121,.0220],[.11338,.02334],[.11412,.02432],[.1144,.02540],[.11418,.02611],[.11359,.02634],[.11287,.02631],
   [.11178,.02594],[.1104,.02534],[.1093,.02468],[.10825,.02392],[.10724,.02315],[.1059,.02219],[.1037,.02075],
   [.10012,.01852],[.0963,.01654],[.091,.01422],[.0852,.01215],[.0802,.01093],[.07795,.01037],[.07666,.01011],
   [.07541,.00988],[.07423,.00968],[.0704,.00925],[.062,.00895],[.051,.00892],[.035,.0089],[0,.0089]
  ];
  const feet=new Set([4,5,6,7,8,9]);
  lathe(group,p,(...args)=>ceramicColor(feet,...args),ceramic,'Thân dĩa men dày và chân kiềng');
  const surf=p.slice(24,42).reverse();
  const top=(a,r)=>{const y=lerpOuter(surf,r)+.00018;return [r*Math.cos(a),y,r*Math.sin(a)];};
  paintedBands([[top,.0751,.0760,false,inkLight],[top,.1077,.1093,false,ink],[top,.1110,.1116,false,inkLight]]);
  floral(top,12,'plate');
  group.userData.dimensions='Ø 22,9 × 2,6 cm';
 }else if(id==='dua-tre'){
  group.name='Đôi đũa tre';
  const bamboo=new THREE.MeshStandardMaterial({color:0xffffff,vertexColors:true,roughness:.58,metalness:0});
  bamboo.name='Tre già chuốt nhẵn';
  const lighter=srgb(0xc89e59), shade=srgb(0x987144), fiber=srgb(0xe3c281);
  const rings=[[-.119,0.00102],[-.1186,.00165],[-.1178,.00193],[-.1131,.00204],[-.087,.00230],[-.065,.00254],[-.035,.00278],[.003,.00308],[.038,.00347],[.069,.00359],[.098,.00364],[.112,.00363],[.118,.00333],[.119,.00295]];
  const n=basic?12:20;
  for(let d=0;d<2;d++){
   const ps=[],cs=[],idx=[],yaw=(d===0?.089:-.036),co=Math.cos(yaw),si=Math.sin(yaw),x0=d===0?-.0112:.0125,z0=d===0?-.003:.002;
   const jit=d===0?.45:1.7;
   for(let j=0;j<rings.length;j++){
    const [z,rad]=rings[j],amount=THREE.MathUtils.smoothstep(z,-.068,.055);
    for(let i=0;i<n;i++){
     const a=i/n*phi,w=Math.cos(a),v=Math.sin(a),q=1-.40*amount,power=1-q;
     const r=(1+.014*Math.sin(i*2.38+j*.27+jit));
     const x=Math.sign(w)*Math.pow(Math.abs(w),1-power)*rad*r;
     const h=Math.sign(v)*Math.pow(Math.abs(v),1-power)*rad*r;
     const bend=.00030*Math.sin(z*19+jit);
     ps.push(x0+co*x+si*z,.00367+h+bend,z0-si*x+co*z);
     const stripe=.48+.20*Math.sin(a*10+jit)+.10*Math.sin(a*17+jit*3)+.07*Math.cos(z*75+a*5);
     const c=shade.clone().lerp(lighter,stripe).lerp(fiber,.08+.11*amount);
     if(j===3||j===9)c.multiplyScalar(j===3?.96:.94);
     cs.push(c.r,c.g,c.b);
    }
   }
   for(let j=0;j<rings.length-1;j++)for(let i=0;i<n;i++){
    const a=j*n+i,b=j*n+(i+1)%n,c=b+n,d=a+n;idx.push(a,b,d,b,c,d);
   }
   for(const k of [0,rings.length-1]){
    const z=rings[k][0],c=ps.length/3;ps.push(x0+si*z,.00367,z0+co*z);cs.push(...lighter.toArray());
    for(let i=0;i<n;i++){
     const a=k*n+i,b=k*n+(i+1)%n;
     if(k)idx.push(c,a,b);else idx.push(c,b,a);
    }
   }
   const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(ps,3));geo.setAttribute('color',new THREE.Float32BufferAttribute(cs,3));geo.setIndex(idx);geo.computeVertexNormals();
   mesh(group,geo,bamboo,d===0?'Chiếc đũa trái':'Chiếc đũa phải');
  }
  group.updateMatrixWorld(true);
  const b=new THREE.Box3().setFromObject(group,true);const mid=b.getCenter(V());
  for(const obj of group.children)obj.position.add(V(-mid.x,-b.min.y,-mid.z));
  group.userData.dimensions='Dài 23,8 cm';
 }else throw Error('Mẫu bộ bàn ăn không tồn tại: '+id);
 return group;
}
