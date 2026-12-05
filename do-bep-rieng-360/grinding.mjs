export function build(THREE,id,{basic=false}={}){
 const out=new THREE.Group(),TAU=2*Math.PI;
 const v2=(r,y)=>new THREE.Vector2(r,y), rgb=c=>new THREE.Color(c);
 const sm=(x,a,b)=>THREE.MathUtils.smoothstep(x,a,b), mix=THREE.MathUtils.lerp;
 const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
 const angle=(a,b)=>Math.atan2(Math.sin(a-b),Math.cos(a-b));
 function seeded(seed){
  return ()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 }
 function noise(x,y,z){
  const ix=Math.floor(x),iy=Math.floor(y),iz=Math.floor(z);
  const f=v=>v*v*(3-2*v);
  const tx=f(x-ix),ty=f(y-iy),tz=f(z-iz);
  function h(a,b,c){
   let v=Math.imul(a,73856093)^Math.imul(b,19349663)^Math.imul(c,83492791);
   v=Math.imul(v^(v>>>16),0x7feb352d);v=Math.imul(v^(v>>>15),0x846ca68b);
   return ((v^(v>>>16))>>>0)/4294967295;
  }
  function slice(k){return mix(mix(h(ix,iy,k),h(ix+1,iy,k),tx),mix(h(ix,iy+1,k),h(ix+1,iy+1,k),tx),ty);}
  return mix(slice(iz),slice(iz+1),tz);
 }
 function densify(p,step,filter){
  const points=[];
  for(let i=0;i<p.length-1;i++){
   const [r,y]=p[i],[rr,yy]=p[i+1];
   const n=filter(i)?Math.max(1,Math.ceil(Math.hypot(rr-r,yy-y)/step)):1;
   for(let k=0;k<n;k++){const t=k/n;points.push([mix(r,rr,t),mix(y,yy,t),i+t]);}
  }
  points.push([...p.at(-1),p.length-1]);return points;
 }
 function mat(name,roughness){
  const m=new THREE.MeshStandardMaterial({color:0xffffff,vertexColors:true,roughness,metalness:0});
  m.name=name;return m;
 }
 function model(geometry,material,name){
  const m=new THREE.Mesh(geometry,material);m.name=name;
  m.castShadow=true;m.receiveShadow=true;out.add(m);return m;
 }
 function latch(profile,n,modify){
  const geometry=new THREE.LatheGeometry(profile.map(([r,y])=>v2(r,y)),n);
  geometry.deleteAttribute('uv');
  const p=geometry.getAttribute('position'),nrm=geometry.getAttribute('normal'),colors=[];
  const K=profile.length;
  for(let i=0;i<=n;i++){
   const a=(i%n)*TAU/n;
   for(let j=0;j<K;j++){
    const idx=i*K+j, [r,y,id]=profile[j], data=modify(a,r,y,id??j);
    const [rr,yy,c]=data;
    p.setXYZ(idx,rr*Math.sin(a),yy,rr*Math.cos(a));colors.push(...c.toArray());
   }
  }
  geometry.computeVertexNormals();
  const scratch=new THREE.Vector3(),v=new THREE.Vector3();
  for(let j=0;j<K;j++){
   if(profile[j][0]===0){
    for(let i=0;i<=n;i++)nrm.setXYZ(i*K+j,0,j===0?-1:1,0);
    continue;
   }
   scratch.fromBufferAttribute(nrm,j).add(v.fromBufferAttribute(nrm,n*K+j)).normalize();
   nrm.setXYZ(j,scratch.x,scratch.y,scratch.z);nrm.setXYZ(n*K+j,scratch.x,scratch.y,scratch.z);
  }
  if(basic)geometry.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
  else {
   const packed=new Uint8Array(colors.length/3*4);
   for(let i=0,j=0;i<colors.length;i+=3,j+=4){for(let k=0;k<3;k++)packed[j+k]=Math.round(255*clamp(colors[i+k]));packed[j+3]=255;}
   geometry.setAttribute('color',new THREE.BufferAttribute(packed,4,true));
  }
  return geometry;
 }
 if(id==='coi-da'){
  out.name='Cối đá xám rêu';
  out.userData.dimensions='Ø 20 × 11,3 cm, lòng rộng khoảng 13,8 cm';
  const p=[
   [0,.0058],[.026,.0058],[.045,.0058],[.050,.0057],[.052,.0047],[.053,.0021],[.0548,0],[.0613,0],
   [.0649,.0007],[.0688,.0031],[.0725,.0065],[.0756,.0110],[.0790,.0166],[.0816,.0224],
   [.0848,.0301],[.0881,.0392],[.0916,.0502],[.0942,.0603],[.0963,.0711],[.0977,.0804],[.0986,.0901],
   [.0992,.0971],[.0991,.1022],[.0982,.1061],[.0960,.1098],[.0922,.1122],[.0870,.1129],
   [.0815,.1125],[.0760,.1114],[.0721,.1093],[.0698,.1062],[.0689,.1026],
   [.0682,.0977],[.0675,.0921],[.0659,.0842],[.0636,.0761],[.0610,.0683],[.0580,.0606],
   [.0541,.0532],[.0495,.0472],[.0442,.0425],[.0374,.0387],[.0294,.0364],[.0208,.0353],
   [.0112,.0351],[0,.0351]
  ];
  const slate=rgb(0x555b55), quartz=rgb(0x9b9d90), moss=rgb(0x657157);
  const socket=rgb(0x3c4340), worn=rgb(0x9b9989), bruised=rgb(0x71766a), dust=rgb(0xb1aa92);
  const random=seeded(3008142);
  const pits=Array.from({length:61},(_,k)=>({
   a:random()*TAU,y:k>=42?.057+random()*.044:.019+random()*.084,
   az:.039+random()*.100,ay:.0028+random()*.0063,d:.00035+random()*.0011,inward:k>=42
  }));
  // Scattered chips along the crown; fade them off the bowl rather than serrating it.
  const scars=[
   [.30,.081,.0021],[1.10,.058,.00110],[2.48,.067,.00155],
   [3.61,.081,.00194],[4.87,.071,.0012],[5.78,.092,.00235]
  ];
  const g=latch(densify(p,basic?.0062:.0037,i=>i>=9&&i<41),basic?62:108,(a,r,y,i)=>{
   const inside=i>=29.5, lip=sm(i,21.2,24.3)*(1-sm(i,28.25,31.4));
   const x=r*Math.sin(a),z=r*Math.cos(a);
   const pitted=sm(y,.014,.028)*(1-.64*lip)*sm(r,.022,.065);
   let drop=0, hole=0, lipHalo=0;
   for(const f of pits){
    if(f.inward!==inside||Math.abs(y-f.y)>f.ay)continue;
    const d=(angle(a,f.a)/f.az)**2+((y-f.y)/f.ay)**2;
    if(d<1){
     const u=(1-d)**2;drop=Math.max(drop,f.d*u);hole=Math.max(hole,(1-d)**1.3);
    }else if(d<1.48)lipHalo=Math.max(lipHalo,Math.sin(Math.PI*(d-1)/.48));
   }
   let damage=0,skinLoss=0;
   for(const [a0,aw,dep] of scars){
    const d=Math.abs(angle(a,a0))/aw;
    if(d<1){const q=(1-d)**1.2;damage=Math.max(damage,dep*q);skinLoss=Math.max(skinLoss,.72*q);}
   }
   const coarse=noise(x*36+4,y*41,z*37+3), medium=noise(x*113+7,y*109,z*107+8), sand=noise(x*309,y*303+17,z*307);
   const mica=noise(x*435+9,y*445+13,z*440+3);
   const hand=sm(y,.002,.025)*sm(r,.019,.059);
   const rr=r===0?0:r+hand*(.0018*(coarse-.5)+.00052*(medium-.5))+
       (inside?1:-1)*drop*pitted*(1-lip);
   const yy=y===0?0:y-.00050*lip*(coarse-.5)-damage*lip+
       hand*(.00065*(coarse-.5)+.00026*(medium-.5));
   const rocky=clamp(.45+.52*(coarse-.5)+.61*(medium-.5)+.30*(sand-.5));
   const c=slate.clone().lerp(quartz,rocky);
   c.lerp(moss,.10+.21*sm(coarse,.48,.94));
   c.lerp(dust,.31*sm(mica,.64,.94)*sm(coarse,.26,.62));
   c.lerp(socket,.27*sm(.78-sand,.57,.75));
   if(inside){
    const use=sm(y,.037,.100);
    c.lerp(bruised,.12+.24*(1-use));
    c.lerp(worn,.12+use*.14);
    c.multiplyScalar(.95+.14*(noise(x*207+4,y*202,z*183+16)-.5));
   }
   const polish=lip*(.62+.21*coarse-.30*skinLoss);
   c.lerp(worn,polish);
   c.lerp(bruised,.49*skinLoss*lip);
   c.lerp(socket,.52*hole*pitted);
   c.lerp(quartz,.12*lipHalo*pitted*(1-hole));
   return [rr,yy,c];
  });
  model(g,mat('Đá xám rêu sần, miệng mòn nhẵn',.91),'Cối nguyên khối, ruột lõm và miệng vê tròn');
 }else if(id==='chay-go'){
  out.name='Chày gỗ tròn đầu';
  out.userData.dimensions='Dài 22,8 cm, đầu Ø 4,5 cm';
  const p=[
   [0,-.114],[.004,-.114],[.0077,-.1135],[.0106,-.1122],[.0120,-.1102],[.0127,-.1075],
   [.0130,-.1032],[.0129,-.096],[.0125,-.0873],[.0120,-.0765],[.0116,-.065],[.0115,-.053],
   [.0116,-.041],[.0118,-.028],[.0120,-.014],[.0125,.000],[.0132,.014],[.0142,.027],
   [.0154,.039],[.0169,.051],[.0186,.063],[.0204,.075],[.0217,.086],
   [.0225,.094],[.0226,.100],[.0222,.105],[.0215,.108],[.0201,.1108],[.0186,.1124],[.0158,.1135],
   [.0124,.1141],[.0085,.1143],[.0044,.1143],[0,.1143]
  ];
  const honey=rgb(0xb98e62), walnut=rgb(0x63432e), tint=rgb(0xcfa572);
  const old=rgb(0x99714e), centerwood=rgb(0xb58d64), latewood=rgb(0x745038), sweat=rgb(0xa77953);
  const geometry=latch(densify(p,basic?.0023:.00125,i=>i<=4||i>=25),basic?39:72,(a,r,y,i)=>{
   const wave=1+.016*Math.sin(a*3+y*23)+.010*Math.cos(a*7-y*33)+.005*Math.sin(a*14+y*37);
   const along=(y+.114)/.2283;
   const pucker=1.26*Math.sin(a*3.2+.84+y*10.7)+.45*Math.cos(a*5-y*12.1);
   let flow=a*8.6+pucker+along*1.44+.37*Math.sin(y*31+a*2.8);
   const ah=angle(a,-1.03), dh=(y+.039)/.0197;
   const d=Math.hypot(ah/.33,dh);
   flow+=Math.sign(ah||1)*1.4*Math.exp(-d*d*1.47);
   const line=1-sm(Math.abs(Math.sin(flow)),.025,.44);
   const waveGrain=.14*Math.sin(a*4.4+.46+y*17)+.106*Math.sin(flow*.76+a*1.17);
   const fleck=.09*Math.sin(flow*3.1+y*29.7)+.073*Math.sin(a*37-y*63)+.04*Math.cos(a*69+y*28);
   const stripe=clamp(.69+waveGrain+fleck-.34*line);
   const c=walnut.clone().lerp(honey,stripe);
   const held=(1-sm(Math.abs(y+.065),.018,.060))*(.55+.45*Math.cos(a+1.02));
   c.lerp(tint,.23*held);
   c.lerp(old,.16*sm(y,.059,.108));
   c.lerp(walnut,.44*(1-sm(d,.12,.54))+.14*(1-sm(Math.abs(d-.83),.047,.12)));
   c.lerp(sweat,.18*sm(d,.18,.42)*(1-sm(d,.67,1.34)));
   const hit=sm(i,24.9,28.7), tail=1-sm(i,2.0,5.3);
   const end=Math.max(hit,tail);
   if(end>0){
    const x=r*Math.sin(a),z=r*Math.cos(a);
    const shift=tail>.5?-1:1;
    const ra=(x+.0021*shift)*1.07, rb=(z-.0013)*.92;
    const rr=Math.hypot(ra,rb);
    const rings=rr*(tail>.5?1746:1394)+.38*Math.sin(a*4+3.8*rr/.023);
    const late=sm(Math.cos(rings),.19,.84);
    const grain=centerwood.clone().lerp(latewood,.20+.54*late);
    grain.lerp(tint,.16*(1-late));
    const crackA=angle(a,-1.21+.09*Math.sin(r*350));
    const check=(1-sm(Math.abs(crackA),.023,.079))*sm(r,.004,.011)*(1-sm(r,.018,.0225));
    grain.lerp(walnut,.47*check);
    grain.multiplyScalar(.95+.115*noise(x*380+4,y*320-17,z*365+8));
    c.lerp(grain,end*.96);
   }
   return [r*wave,y,c];
  });
  geometry.rotateZ(-Math.PI/2);
  const m=model(geometry,mat('Vân gỗ dọc, đầu giã bóng mòn',.61),'Chày nguyên gỗ có tay cầm thon và đầu giã bo');
  const bounds=new THREE.Box3().setFromObject(out,true),center=bounds.getCenter(new THREE.Vector3());
  m.position.set(-center.x,-bounds.min.y,-center.z);
 }else throw Error('Mẫu cối chày không tồn tại: '+id);
 const bounds=new THREE.Box3().setFromObject(out,true);
 const center=bounds.getCenter(new THREE.Vector3());
 if(id==='coi-da')for(const child of out.children)child.position.set(-center.x,-bounds.min.y,-center.z);
 return out;
}
