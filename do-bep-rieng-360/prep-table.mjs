export function build(T,id,{basic=false}={}){
 if(id!=='ban-soan')throw new RangeError(id);
 const g=new T.Group();g.name='Bàn soạn gỗ thấp';
 const wood=new T.MeshStandardMaterial({color:0xffffff,vertexColors:true,roughness:.88,metalness:0});
 const dowel=new T.MeshStandardMaterial({color:0x714a31,roughness:.91});
 const patchMaterial=new T.MeshStandardMaterial({color:0xffffff,vertexColors:true,roughness:.9,metalness:0});
 const mark=new T.MeshStandardMaterial({color:0x9f7350,transparent:true,opacity:.45,depthWrite:false,roughness:.99});
 const V=(x,y,z)=>new T.Vector3(x,y,z), tau=2*Math.PI;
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
   const noise=.37*Math.cos(l*8+tag*.73)+.16*Math.sin(l*21+tag*2);
   const wave=cross+.0038*Math.sin(7*l+tag)+.00145*Math.sin(28*l-tag*.73)+.017*cross*noise;
   const valley=.035*Math.sin(wave*85+tag*2)+.034*Math.cos(wave*173+tag*2.7)+.082*Math.sin(wave*34+tag*.65);
   const broad=valley+.025*Math.sin(wave*321+l*11+tag);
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
 const boards=[];
 // Coplanar top boards, separated by shallow seams, not loose slats.
 for(let i=0;i<4;i++){
  const z=(i-1.5)*.144,w=[.974,.984,.981,.976][i], x=[-.002,.001,-.001,.000][i];
  const tone=[0xa77954,0xa67550,0xae8058,0x9e7050][i];
  easedBlock(w,.042,.1418,'Ván mặt bàn '+(i+1),x,.661,z,tone,'x',.007,true);
  boards.push({x,z,w,tone});
 }
 for(const z of [-.214,.214])
  easedBlock(.813,.135,.040,'Yếm dọc đỡ mặt bàn',0,.577,z,0x8f6140,'x',.005);
 for(const x of [-.417,.417])
  easedBlock(.043,.122,.400,'Yếm ngang đỡ mặt bàn',x,.582,0,0x8a6042,'z',.005);
 for(const x of [-.418,.418])
  easedBlock(.046,.061,.406,'Giằng ngang dưới chân',x,.217,0,0x8c603f,'z',.004);
 easedBlock(.802,.058,.047,'Giằng dọc lùi về sau',0,.214,-.126,0x8c6140,'x',.005);
 // Painted grain is thin geometry on the real boards, also visible in the lightweight renderer.
 // Long, interrupted streaks curve around only three spindle-shaped knots.
 const knots=[[-.282,.006,.032,.009],null,[.213,-.025,.024,.007],[-.103,.027,.021,.006]];
 let seed=916351;
 function random(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296;}
 function drawBatch(name,build,lowOrder=0){
  const pos=[],col=[],idx=[];
  function add(u,v,c){
   const offset=pos.length/3;
   for(const p of [u,v])pos.push(...p);
   col.push(...c.toArray(),...c.toArray());return offset;
  }
  function quad(n,reverse){if(reverse)idx.push(n,n+2,n+1,n+1,n+2,n+3);else idx.push(n,n+1,n+2,n+1,n+3,n+2);}
  build(add,quad);
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  geo.setAttribute('color',new T.Float32BufferAttribute(col,3));geo.setIndex(idx);geo.computeVertexNormals();
  const m=put(geo,patchMaterial,name,0,0,0);m.castShadow=false;
  if(basic)m.renderOrder=lowOrder;
 }
 drawBatch('Mạch gỗ dài và ba mắt gỗ tự nhiên',(add,quad)=>{
  for(let k=0;k<boards.length;k++){
   const {x,z,w,tone}=boards[k], knot=knots[k];
   const b=new T.Color(tone), pale=new T.Color(0xc49269), dark=new T.Color(0x785036);
   const grainWave=(along,across,phase)=>{
    const bend=.00215*Math.sin(8.1*along+phase)+.00115*Math.sin(21*along+phase*.42);
    if(!knot)return across+bend;
    const [kx,kz,rx,rz]=knot, d=across-kz;
    const sweep=Math.exp(-(((along-kx)/(rx*2.16))**2));
    return across+bend+Math.tanh(d/.0044)*sweep*rz*1.64*Math.exp(-((d/(rz*3.65))**2));
   };
   for(let l=0;l<(basic?12:18);l++){
    const across=-.053+.108*(l+.21+.58*random())/(basic?12:18);
    const width=.00048+.00173*random(),span=.26+.56*random(),phase=k*.72+1.3*random();
    const begin=-w/2+.034+random()*(w-span-.058),end=begin+span;
    const darkLine=random()>.28, n=basic?15:27;
    for(let j=0;j<=n;j++){
     const t=j/n,s=begin+(end-begin)*t;
     const fade=Math.sin(Math.PI*t)**.57,varW=width*(.10+.77*fade)*(.61+.39*Math.sin(t*19+phase)**2);
     const center=grainWave(s,across,phase),y=.68230;
     const tint=b.clone().lerp(darkLine?dark:pale,(darkLine?.29:.23)*fade*(.67+.33*Math.sin(phase+t*12)**2));
     const i=add([x+s,y,z+center-varW],[x+s,y,z+center+varW],tint);
     if(j)quad(i-2,false);
    }
   }
   if(!knot)continue;
   const [kx,kz,rx,rz]=knot;
   for(let l=0;l<5;l++){
    const scale=.20+l*.225, n=basic?26:42;
    const width=(l===0?.18:.069)/(scale+.44);
    for(let j=0;j<=n;j++){
     const a=tau*j/n, wobble=1+.10*Math.cos(a*2+.54*k)+.09*Math.sin(a*3+.41)+.046*Math.cos(a*7+k);
     const tint=b.clone().lerp(l%3===2?pale:dark,(l===0?.64:.43)*(.58+.39*Math.sin(a*.99+l*.71)**2));
     const pts=[scale+width,Math.max(.012,scale-width)].map(f=>{
      const xx=kx+rx*f*wobble*Math.cos(a);
      const zz=kz+rz*f*wobble*Math.sin(a)+.085*(xx-kx)+.0008*Math.sin(a*2);
      return [x+xx,.68243,z+zz];
     });
     const i=add(...pts,tint);
     if(j)quad(i-2,false);
    }
   }
  }
 },2);
 // Flush through-tenons on the true side faces of the legs; end grain around the wooden plugs.
 drawBatch('Đầu mộng xuyên chân lộ thớ ngang',(add,quad)=>{
  for(const side of [-1,1])for(const z of [-.217,.217]){
   const x=side*.44882,peak=.569+(z<0?.003:0);
   for(const [w,h,tone] of [[.028,.032,0x66442f],[.024,.028,0x9b6d49]]){
    const steps=9, warm=new T.Color(tone);
    for(let j=0;j<=steps;j++){
     const t=j/steps,d=(t-.5)*w;
     const squeeze=.92+.08*Math.sin(t*Math.PI);
     const row=(h/2)*squeeze,y=peak+.0006*Math.sin(t*4.8+side);
     const grain=warm.clone().multiplyScalar(.92+.094*Math.cos(t*17+z*31)+.032*Math.sin(t*34));
     const u=add([x+(w<.026?side*.00015:0),y-row,z+d],[x+(w<.026?side*.00015:0),y+row,z+d],grain);
     if(j)quad(u-2,side<0);
    }
   }
  }
 });
 // End-grain pegs sit almost flush; hand-set pair is offset slightly rather than machine aligned.
 for(const x of [-.419,.419])for(const z of [-.24775,.24775])for(const [y,r,shift] of [[.550,.0071,.0016],[.606,.0055,-.0019]]){
  const dot=put(new T.CylinderGeometry(r,r*.95,.0014,basic?11:18),dowel,'Đầu chốt mộng gỗ',x+shift,y,z);
  dot.rotation.x=Math.PI/2;dot.castShadow=false;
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
