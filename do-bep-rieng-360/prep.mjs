export function build(THREE,id,{basic=false}={}){
 const group=new THREE.Group(), tau=Math.PI*2;
 const color=x=>new THREE.Color(x);
 function add(g,m,name){
  const mesh=new THREE.Mesh(g,m);mesh.name=name;
  mesh.castShadow=true;mesh.receiveShadow=true;group.add(mesh);return mesh;
 }
 function makeGeo(p,c,f){
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));
  if(c?.length)g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));
  if(f)g.setIndex(f);g.computeVertexNormals();return g;
 }
 function material(name,keys){
  const m=new THREE.MeshStandardMaterial(keys);m.name=name;return m;
 }
 function rng(seed){
  return ()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
 }
 if(id==='thot-go'){
  group.name='Thớt gỗ tròn nguyên tấm';
  group.userData.dimensions='Ø 33 × 4,8 cm';
  const endLight=color(0xc69e72), endMid=color(0xa4764e), stain=color(0x88613f), endPatina=color(0x815f45);
  const sideLight=color(0x9d6e40),sideDark=color(0x6d472c);
  const wood=material('Mặt gỗ thớ ngang và sườn nâu',{roughness:.79,vertexColors:true,color:0xffffff});
  const n=basic?48:80, r=.164;
  const ripple=a=>1+.012*Math.cos(a*3+.7)+.005*Math.sin(a*7+2.6)+.0029*Math.cos(a*13+1.4);
  const h=(x,z)=>.0476+.00048*Math.sin(x*38+z*28)*Math.cos(z*35-1.3)+.00023*Math.sin(x*71-z*44);
  const topTone=(x,z,edge=0)=>{
   const dx=x+.023,dz=(z-.014)*.94, rr=Math.hypot(dx,dz);
   const ringPhase=455*rr+2.1*Math.sin(rr*51+dx*8)+.54*Math.cos(z*33+rr*43)+.47*Math.sin(dx*77+z*51);
   const early=.5+.5*Math.cos(ringPhase),late=Math.pow(early,4.3);
   const m=.29+.16*Math.sin(dx*46+rr*33)+.13*Math.cos(z*53+dx*22);
   const u=(x-.019)/.088,v=(z+.015)/.081;
   const used=Math.exp(-1.16*(u*u+v*v+.16*u*v));
   const patch=.83+.12*Math.sin(x*61+z*37)+.048*Math.cos(x*131-z*89);
   const c=endLight.clone().lerp(endMid,Math.min(.74,.09+.25*late+.36*m+.25*edge));
   c.lerp(endPatina,.29*used*patch);
   c.lerp(stain,.058*Math.pow(Math.max(0,Math.cos(x*91-z*140)),3));
   return c.multiplyScalar(.97+.043*Math.sin(rr*133+x*153)+.027*Math.cos(z*273+dx*97));
  };
  const bodyP=[],bodyC=[],bodyF=[];
  const wall=[
   [.942,0],[.964,0],[.982,.0025],[.993,.0058],[.999,.0102],[1.001,.0201],[.999,.0338],
   [.998,.0407],[.991,.044], [.978,.0465],[.957,-1]
  ];
  wall.forEach(([k,y0],row)=>{
   for(let i=0;i<n;i++){
    const a=i*tau/n,rr=r*k*ripple(a),x=rr*Math.cos(a),z=rr*Math.sin(a);
    const y=y0===-1?h(x,z):y0+(row===0||row===1?0:.0006*(Math.sin(a*6+row*.72)+.44*Math.sin(a*14-row*.47)));
    bodyP.push(x,y,z);
    const mottled=.38+.18*Math.sin(a*26+Math.sin(a*7)*1.3)+.14*Math.sin(a*59)+.083*Math.cos(a*11-row*.61);
    const c=sideDark.clone().lerp(sideLight,mottled).multiplyScalar(.93+.066*Math.sin(a*7+row*.43));
    if(row>7)c.lerp(topTone(x,z,1),[.17,.50,1][row-8]);
    bodyC.push(...c.toArray());
    if(row>0){const j=(row-1)*n+i,next=(row-1)*n+(i+1)%n;bodyF.push(j,j+n,next,next,j+n,next+n);}
   }
  });
  const bottom=bodyP.length/3;
  bodyP.push(0,0,0);bodyC.push(...sideDark.toArray());
  for(let i=0;i<n;i++)bodyF.push(bottom,i,(i+1)%n);
  add(makeGeo(bodyP,bodyC,bodyF),wood,'Sườn gỗ nguyên tấm, mép vê tròn');
  const p=[0,h(0,0),0],c=topTone(0,0).toArray(),f=[],nr=basic?34:49;
  for(let j=1;j<=nr;j++)for(let i=0;i<n;i++){
   const a=i*tau/n,t=j/nr,rr=r*.957*ripple(a)*t,x=rr*Math.cos(a),z=rr*Math.sin(a);
   p.push(x,h(x,z),z);c.push(...topTone(x,z,t>.87?(t-.87)*1.5:0).toArray());
   const k=1+(j-1)*n+i,next=1+(j-1)*n+(i+1)%n;
   if(j===1)f.push(0,next,k);
   if(j>1)f.push(k-n,next-n,k,next-n,next,k);
  }
  add(makeGeo(p,c,f),wood,'Thớ gỗ mặt cắt tròn');
  const sp=[],sc=[],sf=[],rand=rng(16716);
  for(let k=0;k<(basic?24:52);k++){
   const a=rand()*tau,shift=rand()*tau,spread=Math.sqrt(rand())*.118;
   const x=spread*Math.cos(shift),z=spread*Math.sin(shift),dx=Math.cos(a),dz=Math.sin(a);
   const len=.017+rand()*.027,w=.00014+rand()*.00037,curve=(rand()-.5)*.002;
   if(Math.hypot(x+dx*len*.5,z+dz*len*.5)>.147||Math.hypot(x-dx*len*.5,z-dz*len*.5)>.147)continue;
   const start=sp.length/3;
   for(let i=0;i<=5;i++){
    const t=i/5,fade=Math.pow(Math.sin(Math.PI*t),.4),along=(t-.5)*len;
    for(const sign of [-1,1]){
     const shift=(sign*w*.5)*(.15+.85*fade)+curve*Math.sin(t*Math.PI),x1=x+dx*along-dz*shift,z1=z+dz*along+dx*shift;
     sp.push(x1,h(x1,z1)+.00023,z1);
     const c=topTone(x1,z1).lerp(k%5===0?endLight:stain,fade*(sign===1?.35:.56));sc.push(...c.toArray());
    }
    if(i){const u=start+(i-1)*2;sf.push(u,u+1,u+2,u+1,u+3,u+2);}
   }
  }
  const marks=add(makeGeo(sp,sc,sf),wood,'Vệt xước mảnh do sử dụng');
  if(basic)marks.renderOrder=2;
 }else if(id==='dao-bep'){
  group.name='Dao bếp cán gỗ';
  group.userData.dimensions='Dài 27,7 cm';
  const blade=material('Thép xước mờ của dao bếp',{color:0xffffff,metalness:basic?.02:.56,roughness:.41,vertexColors:true});
  const m=material('Vân gỗ nâu trên cán',{color:0xffffff,roughness:.66,vertexColors:true});
  const steelPin=material('Đinh cán tối màu',{color:0x8e8c7d,roughness:.57,metalness:.37});
  const sh=new THREE.Shape();
  sh.moveTo(-.043,-.0130);
  sh.lineTo(-.033,-.0183);
  sh.quadraticCurveTo(.024,-.0199,.116,-.0176);
  sh.quadraticCurveTo(.135,-.0150,.139,-.0060);
  sh.quadraticCurveTo(.1405,.0018,.1337,.0091);
  sh.quadraticCurveTo(.1230,.0197,.1065,.0231);
  sh.quadraticCurveTo(.0470,.0300,-.0284,.0306);
  sh.quadraticCurveTo(-.0342,.0306,-.0342,.0236);
  sh.lineTo(-.0342,.0130);sh.lineTo(-.046,.0093);sh.closePath();
  const geo=new THREE.ExtrudeGeometry(sh,{depth:.00165,bevelEnabled:true,bevelSegments:basic?1:2,
   bevelSize:.00091,bevelThickness:.00062,curveSegments:basic?7:16});
  geo.rotateX(Math.PI/2);geo.translate(0,.0115,0);geo.deleteAttribute('uv');
  const bPos=geo.getAttribute('position'),bCol=[];
  const bright=color(basic?0xa3aaac:0xb2b9ba), shadow=color(basic?0x6e777c:0x7a8589), polished=color(0xcbd2d3);
  for(let i=0;i<bPos.count;i++){
   const x=bPos.getX(i),y=bPos.getY(i),z=bPos.getZ(i);
   const marks=.485+.15*Math.sin(z*623+x*12)+.063*Math.sin(x*71+z*1729)+.09*Math.cos(z*321-x*89);
   const c=shadow.clone().lerp(bright,Math.min(1,Math.max(0,marks)));
   c.lerp(polished,.38*THREE.MathUtils.smoothstep(z,.017,.029)+.10*Math.pow(Math.max(0,Math.sin(x*66)),4));
   if(y<.010)c.multiplyScalar(.89);
   bCol.push(...c.toArray());
  }
  geo.setAttribute('color',new THREE.Float32BufferAttribute(bCol,3));
  geo.computeVertexNormals();
  add(geo,blade,'Thân dao thép bo đầu');
  const rings=[[-.138,.002,.005],[-.137,.0056,.0095],[-.134,.0078,.0126],[-.125,.00835,.0133],
   [-.108,.0086,.0122],[-.089,.0082,.01115],[-.069,.0075,.0107],[-.051,.00705,.00935],[-.041,.0067,.0084],[-.039,.0058,.0075]];
  const n=basic?18:32,p=[],c=[],f=[],amber=color(0xad794e),dark=color(0x644631),warm=color(0xbe8b55);
  for(let k=0;k<rings.length;k++){
   const [x,hy,hz]=rings[k],centerZ=-.0024+.0027*Math.sin((x+.138)*20);
   for(let i=0;i<n;i++){
    const a=i*tau/n,ca=Math.cos(a),sa=Math.sin(a);
    const y=.0111+hy*ca,z=centerZ+hz*sa;
    p.push(x,y,z);
    const phase=a*13+x*48+1.7*Math.sin(a*3+x*12);
    const tint=dark.clone().lerp(amber,.34+.42*((Math.sin(phase)+1)*.5)+.10*Math.sin(x*37+a*5)).lerp(warm,.11*Math.pow(Math.max(ca,0),2));
    c.push(...tint.toArray());
    if(k>0){const j=(k-1)*n+i,next=(k-1)*n+(i+1)%n;f.push(j,next,j+n,next,next+n,j+n);}
   }
  }
  for(const k of [0,rings.length-1]){
   const at=p.length/3;p.push(rings[k][0],.0111,-.0024);c.push(...dark.toArray());
   for(let i=0;i<n;i++){const a=k*n+i,b=k*n+(i+1)%n;if(k===0)f.push(at,b,a);else f.push(at,a,b);}
  }
  add(makeGeo(p,c,f),m,'Cán dao gỗ tròn Vân nâu');
  for(const [x,z] of [[-.114,-.0009],[-.062,-.00025]]){
   const pin=add(new THREE.CylinderGeometry(.00242,.00224,.00115,basic?10:16),steelPin,'Đinh tán tròn');
   pin.position.set(x,x<-.09?.0193:.01845,z);
  }
  group.updateMatrixWorld(true);
  const box=new THREE.Box3().setFromObject(group,true),center=box.getCenter(new THREE.Vector3());
  for(const mesh of group.children)mesh.position.add(new THREE.Vector3(-center.x,-box.min.y,-center.z));
 }else throw Error('Mẫu sơ chế không tồn tại: '+id);
 return group;
}
