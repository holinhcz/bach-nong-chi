export function build(T,id,{basic=false}={}){
 if(id!=='ban-soan')throw new RangeError(id);
 const g=new T.Group();g.name='Bàn soạn gỗ thấp';
 const wood=new T.MeshStandardMaterial({color:0xffffff,vertexColors:true,roughness:.88,metalness:0});
 const dowel=new T.MeshStandardMaterial({color:0x755139,roughness:.95});
 const mark=new T.MeshStandardMaterial({color:0x9f7350,transparent:true,opacity:.45,depthWrite:false,roughness:.99});
 const V=(x,y,z)=>new T.Vector3(x,y,z);
 let objectIndex=0;
 function put(geo,mat,name,x,y,z){
  const m=new T.Mesh(geo,mat);m.position.set(x,y,z);m.name=name;m.castShadow=m.receiveShadow=true;g.add(m);return m;
 }
 function easedBlock(w,h,d,name,x,y,z,tone,axis,edge=.006,use=false){
  const len=Math.max(w,h,d), seg=q=>Math.max(3,Math.ceil(q/len*(basic?13:22)));
  const geo=new T.BoxGeometry(w,h,d,seg(w),seg(h),seg(d)), pos=geo.getAttribute('position'),colors=[];
  const half=[w/2,h/2,d/2], radius=Math.min(edge,Math.min(...half)*.49), tag=++objectIndex*.813;
  const start=V(-half[0]+radius,-half[1]+radius,-half[2]+radius), end=V(half[0]-radius,half[1]-radius,half[2]-radius);
  const base=new T.Color(tone), warm=new T.Color(0xc69865);
  for(let i=0;i<pos.count;i++){
   let p=V(pos.getX(i),pos.getY(i),pos.getZ(i));
   for(let j=0;j<3;j++){
    const a=p.getComponent(j), u=Math.abs(a)/half[j];
    if(u>.64&&u<.9999)p.setComponent(j,Math.sign(a)*(half[j]-(half[j]-Math.abs(a))*.58));
   }
   const c=p.clone().clamp(start,end);p=c.addScaledVector(p.clone().sub(c).normalize(),radius);
   pos.setXYZ(i,p.x,p.y,p.z);
   const l=axis==='x'?p.x:axis==='z'?p.z:p.y;
   const cross=axis==='x'?p.z+.34*p.y:axis==='z'?p.x+.34*p.y:p.x+.63*p.z;
   const wave=cross+.0017*Math.sin(14*l+tag)+.0011*Math.sin(34*l-tag*.73);
   const broad=.054*Math.sin(wave*125+tag*3)+.033*Math.cos(wave*281+tag*2)+.024*Math.sin(wave*445+l*15);
   const worn=use&&p.y>=h*.37?Math.exp(-((x+p.x-.05)**2)/.091-((z+p.z+.025)**2)/.032):0;
   const soften=use?T.MathUtils.smoothstep(p.y,-h*.28,h*.49):0;
   const feet=axis==='y'&&h>.5?Math.max(0,1-(p.y+y)/.095):0;
   const color=base.clone().lerp(warm,.18*soften).multiplyScalar(.96+broad+.040*Math.cos(l*9+tag)-.095*worn-.12*feet);
   colors.push(...color.toArray());
  }
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.computeVertexNormals();
  return put(geo,wood,name,x,y,z);
 }
 // Four squared, slightly hand-eased posts, each meets the ground and the underside of the top.
 for(const x of [-.418,.418])for(const z of [-.217,.217]){
  easedBlock(.061,.645,.061,'Chân vuông liền trụ',x,.3225,z,0x8b5c3b,'y',.006);
 }
 // Coplanar top boards, separated by shallow seams, not loose slats.
 for(let i=0;i<4;i++){
  const z=(i-1.5)*.144,w=[.974,.984,.981,.976][i], x=[-.002,.001,-.001,.000][i];
  easedBlock(w,.042,.1418,'Ván mặt bàn '+(i+1),x,.661,z,[0xa97950,0xa87851,0xaf8255,0xa1724d][i],'x',.007,true);
 }
 for(const z of [-.214,.214])
  easedBlock(.813,.135,.040,'Yếm dọc đỡ mặt bàn',0,.577,z,0x8f6140,'x',.005);
 for(const x of [-.417,.417])
  easedBlock(.043,.122,.400,'Yếm ngang đỡ mặt bàn',x,.582,0,0x8a6042,'z',.005);
 for(const x of [-.418,.418])
  easedBlock(.046,.061,.406,'Giằng ngang dưới chân',x,.217,0,0x8c603f,'z',.004);
 easedBlock(.802,.058,.047,'Giằng dọc lùi về sau',0,.214,-.126,0x8c6140,'x',.005);
 // Visible wooden joinery pegs, discrete and nearly flush.
 for(const x of [-.419,.419])for(const z of [-.249,.249])for(const y of [.550,.607]){
  const dot=put(new T.CylinderGeometry(.0060,.0058,.002,basic?8:14),dowel,'Đầu chốt mộng gỗ',x,y,z);
  dot.rotation.x=Math.PI/2;
 }
 // A few shallow lines along the working area; not dirt or a heavy texture overlay.
 const scars=[
 [-.236,-.182,.04,.035],[-.102,-.047,-.032,-.018],[.128,.198,.083,.075],
 [-.044,.020,.112,.109],[.105,.148,-.111,-.114],[.163,.220,-.204,-.207]
 ];
 for(const [a,b,c,d] of scars){
  const path=new T.CatmullRomCurve3([V(a,.6822,c),V((a+b)*.5,.68225,(c+d)*.5+.001),V(b,.6822,d)]);
  const scratch=put(new T.TubeGeometry(path,5,.00065,basic?3:5,false),mark,'Vết dùng mờ trên mặt gỗ',0,0,0);
  scratch.castShadow=false;
 }
 return g;
}
