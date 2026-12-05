export function build(THREE,id,{basic=false}={}){
 const out=new THREE.Group(),TAU=2*Math.PI;
 const v2=(r,y)=>new THREE.Vector2(r,y), rgb=c=>new THREE.Color(c);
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
    const idx=i*K+j, [r,y]=profile[j], data=modify(a,r,y,j);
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
  const color=new THREE.Float32BufferAttribute(colors,3);geometry.setAttribute('color',color);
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
  const charcoal=rgb(0x48524e), shale=rgb(0x727971), patina=rgb(0x697460), polished=rgb(0x858b80), depth=rgb(0x555d58);
  const g=latch(p,basic?56:94,(a,r,y,i)=>{
   const x=r*Math.sin(a),z=r*Math.cos(a), edge=THREE.MathUtils.smoothstep(r,.028,.082);
   const kn=.39*Math.sin(a*5+1.3)+.28*Math.cos(a*9-.4)+.17*Math.sin(a*16+1.1)+.13*Math.cos(a*27+y*119);
   const rShift=.00136*kn*edge+.00049*Math.sin(x*149+y*283+z*121)*edge;
   const worn=THREE.MathUtils.smoothstep(y,.066,.105);
   const rr=r===0?0:r+rShift*(i>28?.56:1);
   const yy=y+(y===0?0:.00081*Math.sin(a*6+.47)*edge*THREE.MathUtils.smoothstep(y,.012,.095)+.00034*Math.sin(a*15+2)*edge*worn);
   const m=.48+.12*Math.sin(x*53+z*41+y*88)+.12*Math.sin(a*13+y*271)*edge
      +.065*Math.cos(x*283+z*237-y*847)+.043*Math.sin(x*912-z*631+y*363);
   const c=charcoal.clone().lerp(shale,Math.max(0,Math.min(.93,m)));
   c.lerp(patina,.16+.12*Math.cos(x*59-y*82+z*61));
   if(i>=23&&i<=33)c.lerp(polished,.22+.16*Math.sin(a*7+1)**2);
   if(i>35){
    const fade=THREE.MathUtils.smoothstep(y,.038,.076);
    c.lerp(depth,1-fade*.85);
    c.multiplyScalar(.95+.075*Math.sin(x*318+z*284)*Math.sin(x*623-z*297));
   }else{
    const pits=Math.pow(Math.max(0,Math.cos(x*697+y*551-z*447)*Math.sin(x*1217+z*713+y*189)),3);
    c.multiplyScalar(.975-.13*pits+.045*Math.sin(y*169-x*73+z*111));
   }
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
  const honey=rgb(0xbc9564), walnut=rgb(0x775137), worn=rgb(0x7f6046), early=rgb(0xd5b286), cut=rgb(0xa77b56);
  const geometry=latch(p,basic?34:70,(a,r,y,i)=>{
   const wave=1+.020*Math.sin(a*3+y*23)+.014*Math.cos(a*7-y*33)+.006*Math.sin(a*14+y*37);
   const phase= a*14+1.8*Math.sin(a*3+.94+y*7.5)+y*15;
   const stripe=.08*Math.cos(phase*2.0+1.9)+.18*Math.sin(phase)+.055*Math.cos(a*41+y*86)+.043*Math.sin(a*52-y*31);
   const c=walnut.clone().lerp(honey,.68+stripe);
   const held=1-Math.min(1,Math.abs(y+.066)/.07);
   c.lerp(early,.135*held*(.5+.5*Math.cos(a+.4)));
   const head=THREE.MathUtils.smoothstep(y,.063,.112);
   c.lerp(worn,head*(.29+.08*Math.sin(a*9+y*55)));
   if(i>=27||i<3){
    const grain=.40+.21*Math.cos(r*1291+Math.sin(a*3.6)*.22)+.05*Math.sin(a*15);
    c.lerp(cut,.65).multiplyScalar(.86+.21*grain);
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
