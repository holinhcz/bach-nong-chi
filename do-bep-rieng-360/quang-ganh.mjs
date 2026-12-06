// Quang gánh Nam Bộ: uốn đòn tre, hai gióng dây ba nhánh, thúng thật bằng nan.
// All dimensions are metres. X is the length of the yoke; Y is vertical.
const BASKET_REST_Y=.07832;
const tau=Math.PI*2, clamp=(x,a=0,b=1)=>Math.max(a,Math.min(x,b));
const mix=(a,b,t)=>a+(b-a)*t;
const sin=Math.sin,cos=Math.cos,pi=Math.PI;
export function build(T,id,{basic=false,stand=false}={}) {
 const root=new T.Group();root.name=id||'quang-ganh';
 const V=(x,y,z)=>new T.Vector3(x,y,z);
 const sample=(n,f)=>Array.from({length:n+1},(_,i)=>f(i/n,i));
 function group(n,g=root){const a=new T.Group();a.name=n;g.add(a);return a;}
 function tex(kind) {
  const w=256,h=64,d=new Uint8Array(w*h*4);
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){
   const x=i/w,y=j/h;
   const p=kind==='rope'?
    .81+.105*cos(tau*(y*3-x*4))+.032*sin(tau*(y*13+x*4)):
    .918+.039*sin(tau*(y*14+.065*sin(tau*x)*sin(tau*y*2)))+.02*sin(tau*(y*23+.10*cos(tau*x*2)))+.014*sin(tau*(5*y+x));
   d.fill(Math.round(clamp(p)*255),(j*w+i)*4,(j*w+i)*4+3);d[(j*w+i)*4+3]=255;
  }
  const t=new T.DataTexture(d,w,h,T.RGBAFormat);t.colorSpace=T.SRGBColorSpace;
  t.wrapS=T.RepeatWrapping;t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinear;
  t.generateMipmaps=true;t.needsUpdate=true;t.name=kind==='rope'?'Sợi se gai':'Thớ dọc tre và nan';return t;
 }
 const fibre=tex('fibre'), ropeGrain=tex('rope');
 function mat(name,c,r=.78,map=null,vc=false) {
  const p={name,color:new T.Color(c),vertexColors:vc,map};
  return basic?new T.MeshBasicMaterial(p):new T.MeshStandardMaterial({...p,roughness:r,metalness:0});
 }
 const weftM=mat('Nan lạt vàng già',0xffffff,.84,fibre,true), warpM=mat('Nan chịu lực',0xffffff,.85,fibre,true);
 const cane=mat('Tre vàng ánh lục',0xb9a25e,.72,fibre);
 const nodeM=mat('Mắt tre màu mật',0x8e7644,.81,fibre);
 const pale=mat('Đầu tre đã cắt',0xc6b981,.83,fibre);
 const shade=mat('Ruột rỗng đòn tre',0x61553b,.89);
 const bound=mat('Mây viền vàng nâu',0xa7824e,.81,fibre);
 const lash=mat('Dây gai xoắn',0xa89369,.89,ropeGrain);
 const lashDark=mat('Lạt mây bện',0x9f7644,.87,fibre);
 const darkW=mat('Gỗ gụ bạc màu chân giá',0x6b5542,.89,fibre);
 const supportPad=mat('Miếng đệm vai bằng bố',0x8a7060,.90,ropeGrain);
 const board=mat('Gỗ chêm giá trưng',0x715940,.90,fibre);
 const rivet=mat('Chốt gỗ tối',0x6a5340,.92);
 function acc(g,name,m){
  const pos=[], uv=[], idx=[], cols=[];
  function profile(rings,color=null,ends=true,repeat=1){
   if(!rings.length)return;
   const n=rings[0].length,o=pos.length/3;
   for (let k=0;k<rings.length;k++){
    for(let j=0;j<=n;j++){
     const p=rings[k][j%n];
     pos.push(p.x,p.y,p.z);uv.push(k/(rings.length-1)*repeat,j/n);
     if(color)cols.push(color.r,color.g,color.b);
    }
   }
   const step=n+1;
   for(let k=0;k<rings.length-1;k++)for(let j=0;j<n;j++){
     const a=o+k*step+j,z=a+step;
     idx.push(a,a+1,z+1,a,z+1,z);
   }
   if(ends) for (let j=1;j<n-1;j++){
    const a=o+(rings.length-1)*step;idx.push(o,o+j+1,o+j,a,a+j,a+j+1);
   }
  }
  function finish(){
    if(!idx.length)return null;
    const b=new T.BufferGeometry();
    b.setAttribute('position',new T.Float32BufferAttribute(pos,3));
    b.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    if(cols.length) b.setAttribute('color',new T.Float32BufferAttribute(cols,3));
    b.setIndex(idx);
    // Frames may follow a reversed path; orient all closed bodies consistently.
    // Surface frames below use polygon order chosen to face out.
    b.computeVertexNormals();const o=new T.Mesh(b,m);o.name=name;g.add(o);return o;
  }
  return {profile,finish};
 }
 function section(p,u,v,rs){
  return rs.map(([a,b])=>p.clone().addScaledVector(u,a).addScaledVector(v,b));
 }
 function tube(to,pts,r,seg=8,ends=true,repeat=1,aspect=1) {
  const rings=pts.map((p,i)=>{
    const tangent=pts[Math.min(i+1,pts.length-1)].clone().sub(pts[Math.max(i-1,0)]).normalize();
    const ref=Math.abs(tangent.y)>.92?V(1,0,0):V(0,1,0);
    const u=ref.clone().cross(tangent).normalize(),v=tangent.clone().cross(u).normalize();
    const R=typeof r==='function'?r(i/(pts.length-1)):r;
    return section(p,u,v,Array.from({length:seg},(_,j)=>[R*cos(j/seg*tau),R*aspect*sin(j/seg*tau)]));
  });to.profile(rings,null,ends,repeat);
 }
 function beam(to,p,q,a,b,repeat=2) {
  const d=q.clone().sub(p).normalize(),ref=Math.abs(d.y)>.92?V(1,0,0):V(0,1,0);
  const u=ref.clone().cross(d).normalize(),v=d.clone().cross(u).normalize();
  const e=Math.min(a,b)*.17;
  const xy=[[-a+e,-b],[a-e,-b],[a,-b+e],[a,b-e],[a-e,b],[-a+e,b],[-a,b-e],[-a,-b+e]];
  to.profile([section(p,u,v,xy),section(q,u,v,xy)],null,true,repeat);
 }
 function makeBasket(i,cx){
   const g=group(i===0?'Thúng và gióng trái':'Thúng và gióng phải'), basket=group(i===0?'Thúng tre trái':'Thúng tre phải',g);
   const gear=group('Dây đỡ thúng '+(i?'phải':'trái'),g);
   g.position.y=stand?0:-BASKET_REST_Y;
   const yBase=.090,rBase=.152,rTop=.242,H=.194, N=34,R=13, o=i*.087;
   const ys=k=>yBase+H*k;
   const rr=t=>rBase+(rTop-rBase)*(sin(clamp(t)*pi*.60)*.88+.164*clamp(t));
   const ring=(r,y,a)=>V(cx+r*cos(a),y,r*sin(a));
   const wr=acc(basket,'Nan ngang đan so le',weftM),st=acc(basket,'Nan sống đứng',warpM);
   const bottom=acc(basket,'Đáy đan lóng mốt',weftM),foot=acc(basket,'Vòng chân dưới thúng',bound);
   const rim=acc(basket,'Hai cật viền và nẹp chân',bound),lacing=acc(basket,'Cước lạt viền đan xoắn',lashDark);
   const D=.00240; // about twice the mean half-thickness of a flattened split.
   const row=t=>.032+(.936/R)*(t+.5);
   const phase=(a,k)=>cos(N/2*(a-o)+pi*k);
   for(let k=0;k<R;k++){
    const t=row(k),y=ys(t);
    const rings=sample(N*3,a=>{
      const A=a*tau+o, gap=.981+.015*sin(5*A+i);
      const r=rr(t)+D*phase(A,k), v=(H*.936/R)*.497*gap;
      return [[-1,-1],[1,-1],[1,1],[-1,1]].map(([sg,sz])=>ring(r+sg*.00110,y+sz*v,A));
    });
    const color=new T.Color([0xccac71,0xc49b64,0xc7a166,0xcda976,0xbe965d][(k*3+i)%5]);
    wr.profile(rings,color,false,4);
   }
   for(let n=0;n<N;n++){
    const A=n*tau/N+o;
    const rings=sample(R*3+5,t=>{
     const k=(t-.032)/(.936/R)-.5;
     const r=rr(t)-D*cos(pi*(k+n));
     const twidth=(tau*rr(t)/N)*(.465+.016*sin(n*2.74+i));
     return [[-1,-1],[1,-1],[1,1],[-1,1]].map(([sg,sz])=>ring(r+sg*.00125,ys(t),A+sz*twidth/r)).reverse();
    });
    const tint=new T.Color([0xb99559,0xc5a56d,0xbf9d62,0xc3a166,0xbc9d64][(n*3+i)%5]);st.profile(rings,tint,true,2);
   }
   // A real alternating flat weave inside the bottom rim, clipping the strips to the circular base.
   const pitch=.0165, e=.0081, cell=8, r=.150;
   for(const side of [0,1]){
    for(let j=-cell;j<=cell;j++){
     const q=j*pitch;
     const y=yBase+.0024, max=Math.sqrt(r*r-(Math.abs(q)+e)**2);
     const rings=sample(Math.max(10,Math.round(max*235)),a=>{
      const u=mix(-max,max,a), z=y+.0018*cos(pi*(u/pitch+j))*(side?1:-1);
      return [[-1,-1],[1,-1],[1,1],[-1,1]].map(([sg,sz])=>side?V(cx+q+sg*e,z+sz*.00087,-u):V(cx+u,z+sz*.00087,q+sg*e)).reverse();
     });
     bottom.profile(rings,new T.Color(side?0xbf9960:0xc6a060),true,1.25);
    }
   }
   const circle=(r,y,n=112)=>sample(n,t=>ring(r,y,t*tau));
   tube(foot,circle(.153,.0865),.0128,8,false,5,.64);
   tube(rim,circle(.242,.279),.0069,7,false,5,.92);
   tube(rim,circle(.239,.288),.0061,7,false,5,.90);
   tube(rim,circle(.231,.283),.0056,7,false,5,.76);
   tube(lacing,sample(340,v=>{
     const a=v*tau,k=a*67;
     return ring(.238+.0105*cos(k),.283+.0137*sin(k),a);
   }),.00138,5,false,12);
   wr.finish();st.finish();bottom.finish();foot.finish();rim.finish();lacing.finish();
   const harness=acc(gear,'Ba dây gióng có tải',lash);
   const knot=acc(gear,'Mối thắt cổ dây và bện chân',lashDark);
   const apex=stand?V(cx,poleY(cx)-.112,0):V(cx+.056*(i?1:-1),.146,.052);
   for(let j=0;j<3;j++){
     const a=o+.62+j*tau/3;
     // The sling is one under-basket tripod. Geometry tracks the outside
     // of the real weave; it may not cut inward through the thúng wall.
     const knots=[
       ring(.007,.0845,a),ring(.075,.0854,a),ring(.136,.0851,a),ring(.158,.091,a),
       ...[.05,.15,.28,.44,.59,.73,.86,.97].map(t=>ring(rr(t)+.0070,ys(t),a)),
       ring(.249,.283,a),ring(.244,.303,a)
     ];
     if(stand)knots.push(apex.clone().add(V(.009*cos(a),0,.009*sin(a))));
     else {
       const yy=.101+j*.009;
       knots.push(ring(.218,.297,a+.085),ring(.190,.234,a+.22),ring(.153,.154,a+.37));
       for(let q=0;q<8;q++){
         const t=q/7,A=a+.53+t*3.28,r=.136-.034*t+.007*sin(t*tau+j);
         knots.push(ring(r,yy+.008*(1-t)+.005*sin(pi*t),A));
       }
       knots.push(apex.clone().add(V(.006*cos(a),0,.006*sin(a))));
     }
     tube(harness,stand?knots:new T.CatmullRomCurve3(knots,false,'centripetal').getPoints(47),.0049,7,true,3);
     const h=ring(.155,.093,a);
     tube(knot,sample(35,t=>V(h.x+(.006-.012*t)*cos(a)+.009*cos(t*3.5*tau)*sin(a),h.y+.008*sin(t*3.5*tau),h.z+(.006-.012*t)*sin(a)-.009*cos(t*3.5*tau)*cos(a))),.0024,5,true,3);
   }
   const rPole=x=>1-.37*Math.pow(Math.abs(x)/.99,1.25);
   const riser=[apex.clone().add(V(0,-.009,0))];
   if(stand)riser.push(V(cx,poleY(cx)-.040,0));
   else riser.push(V(cx+(i?1:-1)*.094,.124,-.013),V(cx+(i?1:-1)*.103,.165,-.052),V(cx+(i?1:-1)*.058,.219,-.033));
   riser.push(V(cx+.012,poleY(cx+.012)-.017,0));
   tube(harness,stand?riser:new T.CatmullRomCurve3(riser,false,'centripetal').getPoints(28),.0064,8,true,2);
   tube(knot,sample(40,t=>{
    let r=.0094+.0045*Math.pow(1-t,2);
    return V(apex.x+r*cos(t*tau*5),apex.y-.016+t*(stand?.055:.028),apex.z+r*sin(t*tau*5));
   }),.00235,6,true,3);
   tube(knot,sample(26,t=>{
    const r=.014-.004*Math.abs(2*t-1);
    return V(cx+r*cos(3*tau*t),.0842-(stand?.0038:.0014)*t,r*sin(3*tau*t));
   }),.0028,6,true,3);
   // Snug serving: elliptical wrap radii track the taper and curvature of
   // the cane; axis changes from 36 x 20 mm at the shoulder to 25 x 14 here.
   tube(harness,sample(54,t=>{
    const x=cx-.014+.028*t,s=rPole(x),a=1.5*pi+t*tau*3;
    return V(x,poleY(x)+(s*.020+.0024)*sin(a),(s*.036+.0024)*cos(a));
   }),.0035,7,true,3);
   harness.finish();knot.finish();
 }
 function poleY(x){return stand?1.141-.082*Math.pow(Math.abs(x)/.99,1.78):.3128-.007*Math.pow(x/.99,2);}
 function poleRing(x,k=1){
  const t=x/.99,s=(1-.37*Math.abs(t)**1.25)*k;
  return Array.from({length:14},(_,j)=>{
   const a=(1-j/14)*tau;
   return V(x,poleY(x)+s*.020*sin(a),s*.036*cos(a));
  });
 }
 const yolk=group('Đòn gánh tre cong có mắt'),ps=acc(yolk,'Thân đòn tre',cane), nod=acc(yolk,'Mắt tre và bề mặt gờ',nodeM), cut=acc(yolk,'Đầu đòn cắt tròn',pale), hol=acc(yolk,'Ruột tre sẫm',shade);
 yolk.position.y=stand?0:-BASKET_REST_Y;
 ps.profile(sample(36,t=>poleRing(mix(-.99,.99,t))),null,false,3);
 for (const x of [-.72,-.34,.31,.68]){
  let sr=.036*(1-.37*Math.abs(x/.99)**1.25);
  tube(nod,sample(34,v=>{const a=v*tau;return V(x+.0019*sin(a),poleY(x)+sr*.555*sin(a),sr*cos(a));}),.00215,6,false,2);
 }
 for (const sg of [-1,1]){
   const x=sg*.990;
   const recess=x-sg*.045, lip=[poleRing(x),poleRing(x,.68)];
   cut.profile(sg>0?lip:lip.reverse(),null,false,1);
   const inside=[poleRing(Math.min(x,recess),.68).reverse(),poleRing(Math.max(x,recess),.68).reverse()];
   hol.profile(inside,null,false,1);
   tube(hol,[V(recess-sg*.001,poleY(recess),0),V(recess+sg*.001,poleY(recess),0)],.015,12,true,1,.58);
 }
 ps.finish();nod.finish();cut.finish();hol.finish();
 makeBasket(0,-.845);makeBasket(1,.845);
 if(stand){
  const display=group('Giá gỗ trưng tháo rời'),base=acc(display,'Chân giá và cột mộng',darkW),upper=acc(display,'Tựa đỡ đòn gánh',board),peg=acc(display,'Chốt xuyên mộng',rivet),pad=acc(display,'Đệm tì vải bố',supportPad);
  // Small museum support: feet sit on Y=0 and a narrow soft saddle touches the yoke centre underside.
  // Cross-lap: middle segments share a plane but never interpenetrate.
  beam(base,V(0,.023,-.218),V(0,.023,-.047),.055,.023);
  beam(base,V(0,.0345,-.047),V(0,.0345,.047),.055,.0115);
  beam(base,V(0,.023,.047),V(0,.023,.218),.055,.023);
  beam(base,V(-.166,.023,0),V(-.055,.023,0),.047,.023);
  beam(base,V(-.055,.0115,0),V(.055,.0115,0),.047,.0115);
  beam(base,V(.055,.023,0),V(.166,.023,0),.047,.023);
  beam(base,V(0,.040,0),V(0,1.063,0),.029,.027,3);
  beam(base,V(0,.08,-.135),V(0,.367,0),.017,.014,2);
  beam(base,V(0,.08,.135),V(0,.367,0),.017,.014,2);
  beam(upper,V(0,1.082,-.061),V(0,1.082,.061),.036,.026,2);
  beam(upper,V(-.037,1.106,-.045),V(.037,1.106,-.045),.009,.018);
  beam(upper,V(-.037,1.106,.045),V(.037,1.106,.045),.009,.018);
  beam(pad,V(-.046,1.116,0),V(.046,1.116,0),.040,.006,2);
  tube(peg,[V(-.034,.345,0),V(.034,.345,0)],.0055,8);
  tube(peg,[V(-.039,1.072,0),V(.039,1.072,0)],.0060,8);
  base.finish();upper.finish();peg.finish();pad.finish();
 }
 return root;
}
