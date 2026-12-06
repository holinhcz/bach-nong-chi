export function build(T,id,{basic=false}={}){
 if(id!=='thung-dong-lua')throw new RangeError(id);
 const g=new T.Group();g.name='Thúng đong lúa đan tre';
 const TAU=Math.PI*2, N=basic?44:56,ROWS=basic?21:27;
 const botR=.1385, topR=.173, bottom=.0108, upper=.1925, actualH=upper-bottom;
 const rimShift=-.0105;
 const rgb=x=>new T.Color(x), clamp=T.MathUtils.clamp;
 const mat=(name,side=T.FrontSide,roughness=.88)=>{const m=new T.MeshStandardMaterial({color:0xffffff,vertexColors:true,roughness,side});m.name=name;return m;};
 const bamboo=mat('Tre chẻ nong đôi',T.FrontSide), tone=mat('Tre ép và cật tre',T.DoubleSide), tieMat=mat('Lạt tre buộc vành liền',T.FrontSide,.94);
 const baseColor=rgb(0x9c794e), brown=rgb(0xa87b47), honey=rgb(0xc89d68), raw=rgb(0xbb8e57), seam=rgb(0x785b3b), used=rgb(0xa18057);
 const xyz=(r,y,a)=>[r*Math.cos(a),y,r*Math.sin(a)];
 const phase=(i,j)=>(((i+j)%4+4)%4<2?1:-1);
 const reeds=[-.019,.012,-.005,.032,-.027,.007,.019,-.015];
 function colorBamboo(i,j,along,kind){
  const n=reeds[((i%8)+8)%8], w=(1+Math.sin(.188*i+.32*j))/2;
  const col=raw.clone().lerp(honey,clamp(.26+.26*w+3.2*n,.04,.84));
  col.lerp(brown,kind===1?.171:.048); 
  const old=Math.exp(-(((along-.08)/.22)**2))*.09;
  col.lerp(used,old);return col.multiplyScalar(.973+.037*Math.cos(along*6+1.93+i*1.2));
 }
 function maker(){
  const p=[],c=[],f=[];
  return {
   vert(a,col){const n=p.length/3;p.push(...a);c.push(...col.toArray());return n;},
   quad(i,j,k,l,reversed=false){if(reversed)f.push(i,k,j,j,k,l);else f.push(i,j,k,j,l,k);},
   tri(i,j,k){f.push(i,j,k);},
   done(m,name){const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(p,3));geo.setAttribute('color',new T.Float32BufferAttribute(c,3));geo.setIndex(f);geo.computeVertexNormals();const mesh=new T.Mesh(geo,m);mesh.name=name;mesh.castShadow=true;mesh.receiveShadow=true;g.add(mesh);return mesh;}
  };
 }
 const shape=t=>botR+(topR-botR)*Math.pow(clamp(t,0,1),.93)+.0045*Math.sin(Math.PI*clamp(t,0,1));
 const radius=(t,a)=>shape(t)*(1+.0033*Math.cos(a*3+.12)+.0029*Math.cos(a*5-1.7));
 function inchShell(points,m,name,color,flip=false){
  const mesh=maker(), n=basic?72:112;
  for(let j=0;j<points.length;j++){
   const [r,y]=points[j];
   for(let i=0;i<n;i++){
    const a=i/n*TAU,k=mesh.vert(xyz(r*(1+.002*Math.cos(3*a+.1)),y,a),color(j,i,a,r,y));
    if(j){const previous=k-n,nn=j*n+(i+1)%n;mesh.quad(previous,k,nn-n,nn,flip);}
   }
  }
  return mesh.done(m,name);
 }
 // A thin inner bamboo mat is sandwiched inside the paired splints. Drained grain cannot escape.
 const lining=[];for(let j=0;j<=9;j++){const f=j/9;lining.push([shape(f)-.00007,bottom+actualH*f]);}
 const support=inchShell(lining,tone,'Lớp lòng tre đan kín bên dưới lớp nan',(j,i,a)=>baseColor.clone().lerp(seam,.28+.11*Math.sin(a*7)**2).multiplyScalar(.94+.09*j/9));
 if(basic)support.renderOrder=-1;
 // Each crossing exposes its over-passing ribbon. Following the runs on each face,
 // the hidden portion emerges on the other face; this avoids two coplanar strips.
 function plait(side){
  const warp=maker(),weft=maker();
  for(let j=0;j<ROWS;j++)for(let i=0;i<N;i++){
   const up=phase(i,j)===side, obj=up?warp:weft;
   const rStep=(.47+.010*Math.sin(i*1.71)), cStep=(.47+.012*Math.sin(j*1.61));
   const across=up?[-rStep,0,rStep]:[-.496,.496];
   const rising=up?[-.498,.498]:[-cStep,0,cStep], kx=across.length;
   for(let vi=0;vi<rising.length;vi++)for(let ui=0;ui<kx;ui++){
    const v=rising[vi],u=across[ui],t=(j+.5+v)/ROWS, angle=(i+u)*TAU/N;
    const drift=.00147*Math.sin(4.3*t+2.1*i)+.00075*Math.sin(8*t+.25*i);
    const a=angle+(up?drift:drift*.17);
    const vv=.00024*Math.sin(angle*3+.66*j)+.00012*Math.cos(angle*17+j*.9);
    const lift=Math.cos((up?u:v)*Math.PI);
    const rr=radius(t,a)+side*(.00052+(basic?.00027:.00068)*lift+.000074*Math.sin(u*3+t*13));
    const col=(up?colorBamboo(i,0,t,0):colorBamboo(j*2,0,(i+u)/N,1));
    col.lerp(seam,.145*(1-lift)+(side===-1?.10:0));
    const n=obj.vert(xyz(rr,bottom+actualH*t+vv,a),col);
    if(vi&&ui)obj.quad(n-kx-1,n-kx,n-1,n,side===1);
   }
  }
  warp.done(bamboo,side===1?'Nan đứng luồn ngang ngoài thân':'Mặt trong nan đứng');
  weft.done(bamboo,side===1?'Nan vòng luồn đứng ngoài thân':'Mặt trong nan ngang');
 }
 plait(1);plait(-1);
 // Solid laminated mat lies between the exposed weave on both faces.
 const matFloor=inchShell([[0,.0132],[.125,.0132],[.1383,.0137],[.140,.018],[.140,.022],[.136,.02375],[0,.02375]],tone,'Đáy tre dày và kín',()=>brown.clone().multiplyScalar(.79));
 if(basic)matFloor.renderOrder=-1;
 const floor=maker(), floorN=basic?22:29, floorR=.1392, space=floorR*2/floorN;
 const hardClip=(x,z)=>{
  const d=Math.hypot(x,z);
  if(d<=floorR)return [x,z];return [x*floorR/d,z*floorR/d];
 };
 function layFloor(top){
  const y0=top?.025:.01205;
  for(let j=0;j<floorN;j++)for(let i=0;i<floorN;i++){
   const xc=-floorR+(i+.5)*space,zc=-floorR+(j+.5)*space;
   if(Math.hypot(xc,zc)>floorR+space*.28)continue;
   const alongX=(phase(i,j)===1)===top;
   const us=alongX?[-.498,.498]:[-.468,0,.468];
   const vs=alongX?[-.465,0,.465]:[-.498,.498],k=us.length;
   for(let zi=0;zi<vs.length;zi++)for(let xi=0;xi<k;xi++){
    const u=us[xi],v=vs[zi], [x,z]=hardClip(xc+u*space,zc+v*space);
    const swell=Math.cos((alongX?v:u)*Math.PI),y=y0+(top?1:-1)*swell*.00056;
    const c=colorBamboo(alongX?j:i,0,(alongX?i:j)/floorN,alongX?1:0).lerp(seam,.19+.17*(1-swell));
    const n=floor.vert([x,y,z],c);
    if(zi&&xi)floor.quad(n-k-1,n-k,n-1,n,top);
   }
  }
 }
 layFloor(true);layFloor(false);floor.done(bamboo,'Nan đáy chéo sít, mặt trong và mặt dưới');
 // Rounded rings are compressed around the body rather than an unrelated cylindrical shell.
 const footProfile=[[.126,.0150],[.127,.008],[.130,.002],[.1327,.0002],[.1371,0],[.1408,0],[.1424,.0019],[.1430,.0061],[.1426,.0097],[.1404,.0130],[.1384,.0141],[.132,.0145],[.126,.0150]];
 inchShell(footProfile,tone,'Vành chân tre, đáy phẳng',(j,i,a)=>brown.clone().lerp(seam,.15+(j<5?.14:0)).multiplyScalar(.94+.065*Math.cos(a*4+.21)+.047*Math.sin(a*29)));
 const lip=[[.1660,.2025],[.1664,.2074],[.1661,.2115],[.1678,.2157],[.1704,.2175],[.1740,.2181],[.1774,.2180],[.1804,.2165],[.1821,.2130],[.1819,.2086],[.1806,.2046],[.1777,.2023],[.1729,.2013],[.1660,.2025]].map(([r,y])=>[r,y+rimShift]);
 inchShell(lip,tone,'Vành miệng gạt ngang, tre hai lớp',(j,i,a)=>{
  const c=honey.clone().lerp(brown,j>2&&j<9?.18:.31);
  const wear=Math.exp(-((Math.sin((a-.8)/2)/.19)**2))*.21+Math.exp(-((Math.sin((a+1.4)/2)/.15)**2))*.125;
  return c.lerp(rgb(0xd4b88c),wear).multiplyScalar(.98+.027*Math.cos(a*5+.52)+.026*Math.sin(a*29+j*.76));
 },true);
 // Follow the finished ring section on both sides: every lashing is a complete
 // wrap, not disconnected teeth painted around the opening.
 function binding(count,profile,width,name,atFoot=false){
  const aw=maker(), ring=profile.slice(0,-1), steps=ring.length;
  const fiber=rgb(atFoot?0xb38a53:0xd4ad71);
  for(let j=0;j<count;j++){
   const f=j/count,phase=.8*j;
   const a0=f*TAU+.0062*Math.sin(phase*3.3)+.0025*Math.cos(phase*6.34);
   const size=width*(.91+.13*Math.sin(phase*2.25));
   for(let k=0;k<=steps;k++){
    const h=k/steps*TAU, i=k%steps, [r1,y1]=ring[i],before=ring[(i-1+steps)%steps],after=ring[(i+1)%steps];
    const dr=after[0]-before[0],dy=after[1]-before[1],inv=1/Math.hypot(dr,dy);
    const c=fiber.clone().lerp(raw,.13+.17*Math.sin(h+phase)**2);
    const a=a0+.009*Math.sin(h+.4*phase)+.006*Math.cos(h*2+phase);
    // Rim ring profile is clockwise; the low foot profile winds the other way.
    const turn=atFoot?-1:1, thick=atFoot?.0003:.00048, rr=(r1-turn*dy*inv*thick)*(1+.002*Math.cos(3*a+.1)), y=Math.max(.00035,y1+turn*dr*inv*thick);
    const n=aw.vert(xyz(rr,y,a-size*.5/rr),c.clone().lerp(seam,.145));
    aw.vert(xyz(rr,y,a+size*.5/rr),c);
    if(k)aw.quad(n-2,n-1,n,n+1,atFoot);
   }
  }
  const mesh=aw.done(tieMat,name);
  if(basic)mesh.renderOrder=0;
 }
 binding(basic?28:32,lip,.00325,'Lạt ôm trọn vành miệng');
 binding(basic?14:18,footProfile,.00215,'Lạt ghim quanh đế tre',true);
 g.userData.dimensions='Miệng Ø 36 cm; chân Ø 28,6 cm; cao 21 cm';
 return g;
}
