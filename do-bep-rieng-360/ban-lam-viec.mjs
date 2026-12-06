// Bàn làm việc gỗ đặc Nam Bộ; usably-sized in metres. Y up, sitting side +Z.
const rel=(a,b,t)=>a+(b-a)*t, tau=2*Math.PI;
const SC={
  size:[1.24,.752,.62], front:.310, topUnder:.717,
  leg:[.531,.239], legTop:.059, legFoot:.041,
  kneehole:{halfWidth:.340,top:.637,inward:.350},
  drawer:{center:.425,width:.148,top:.679,front:.271,travel:.198}
};
export const dimensions=Object.freeze(SC);
const micro=new WeakMap();
function authoredWood(T){
  if(micro.has(T))return micro.get(T);
  const N=384, body=new Uint8Array(N*N*4), end=new Uint8Array(N*N*4);
  const wrap=(x,n)=>(x%n+n)%n;
  function H(x,y){let n=Math.imul(x+91,197651227)^Math.imul(y+493,723491297);n=Math.imul(n^(n>>>15),0x45d9f3b);return ((n^(n>>>16))>>>0)/4294967295;}
  const ease=t=>t*t*(3-2*t);
  function cell(u,v,nu,nv,seed){
    const U=u*nu,V=v*nv,i=Math.floor(U),j=Math.floor(V);
    const q=(a,b)=>H(wrap(a,nu)+seed*13,wrap(b,nv)+seed*7);
    const a=ease(U-i),b=ease(V-j);
    return rel(rel(q(i,j),q(i+1,j),a),rel(q(i,j+1),q(i+1,j+1),a),b)-.5;
  }
  const sat=v=>Math.max(0,Math.min(255,Math.round(v)));
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){
    const u=i/N,v=j/N,p=(j*N+i)*4;
    const warp=v+.035*Math.cos(tau*u+.3)+.064*cell(u,v,2,5,1)+.026*cell(u,v,4,13,9);
    const wide=cell(u,warp,3,18,3), long=cell(u,warp,5,67,13), fine=cell(u,warp,16,126,7);
    const fib=Math.pow(.5+.5*Math.cos(tau*(warp*43+.91*cell(u,v,6,17,19))),10);
    const rays=Math.max(0,cell(u,v,112,63,31)-.34)*3.2;
    const density=219+20*wide+22*long+15*fine-8.4*fib-7*rays+12*cell(u,v,3,6,63);
    body[p]=sat(density+11);body[p+1]=sat(density+3);body[p+2]=sat(density-3);body[p+3]=255;
    const radius=Math.hypot(u-.51,1.53*(v-.53));
    const ring=Math.pow(.5+.5*Math.sin(tau*(radius*19+cell(u,v,7,9,20)*.45)),5);
    const grain=204-17*ring+cell(u,v,84,86,32)*25+cell(u,v,8,7,29)*22;
    end[p]=sat(grain+10);end[p+1]=sat(grain+3);end[p+2]=sat(grain-5);end[p+3]=255;
  }
  function to(arr,tag){
    const t=new T.DataTexture(arr,N,N,T.RGBAFormat);t.name=tag;t.colorSpace=T.SRGBColorSpace;
    t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;
    t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return t;
  }
  const out=[to(body,'Gỗ dầu · sớ dọc'),to(end,'Gỗ dầu · sớ đầu')];micro.set(T,out);return out;
}
// Board-length atlases: four distinct sawn faces and the cross-grain breathers.
// Each plank samples its own whole span; no repeating strips across seams.
function plankFinish(T){
  if(plankFinishCache.has(T))return plankFinishCache.get(T);
  const W=1024,B=112,G=6,H=4*(B+2*G), P=W*H*4;
  const base=new Uint8Array(P), rough=new Uint8Array(P), normal=new Uint8Array(P);
  const relief=new Float32Array(W*H);
  const pal=[
    {p:[180,126,78],offset:.38,height:.053,bow:.103,crown:.21,lean:.054,type:0,k:[[.34,.666,.030,.052,.63]]},
    {p:[186,135,90],offset:-.66,height:.155,bow:.032,crown:.74,lean:-.054,type:1,k:[]},
    {p:[171,115,72],offset:.73,height:.076,bow:.109,crown:.91,lean:.051,type:0,k:[[.73,.310,.023,.033,.53]]},
    {p:[183,130,84],offset:1.38,height:.092,bow:.026,crown:.31,lean:-.04,type:1,k:[]}
  ];
  function hash(i,j,s){
    let n=Math.imul(i+33+s,198491317)^Math.imul(j+17-s*13,6542989);
    n=Math.imul(n^(n>>>13),0x45d9f3b);n=Math.imul(n^(n>>>11),0x45d9f3b);
    return ((n^(n>>>16))>>>0)/4294967295;
  }
  function F(u,v,A,B,s){
    const U=u*A,V=v*B,i=Math.floor(U),j=Math.floor(V);
    let a=U-i,b=V-j;a*=a*(3-2*a);b*=b*(3-2*b);
    return rel(rel(hash(i,j,s),hash(i+1,j,s),a),rel(hash(i,j+1,s),hash(i+1,j+1,s),a),b)-.5;
  }
  const sat=v=>Math.max(0,Math.min(255,Math.round(v)));
  for(let J=0;J<H;J++){
    const board=Math.min(3,Math.floor(J/(B+2*G)));
    const row=Math.max(0,Math.min(B-1,J%(B+2*G)-G)),v=row/(B-1);
    const b=pal[board],seed=100+board*19;
    for(let i=0;i<W;i++){
      const u=i/(W-1),p=(J*W+i)*4;
      const c=v-b.offset-b.lean*u;
      const run=.017*F(u,v,2,3,seed)+.012*F(u,v,6,9,seed+7);
      // Ring cross-section through a gently tapering trunk. Tangential cuts
      // show broad cathedral arcs, while rift faces remain gently oblique.
      let off=.143*(c+run)+.0025*Math.sin(tau*(.78*u+v*.4+board*.173));
      const h=b.height+b.bow*(u-b.crown)**2+.015*u+.005*F(u,v,3,7,seed+4);
      let figure=0,knots=0;
      for(const [ku,kv,du,dv,w] of b.k){
        const U=(u-ku)/du,V=(v-kv)/dv,r=Math.hypot(U,V);
        const ed=Math.exp(-.72*r*r);
        off+=Math.sign(V)*(.0028+Math.abs(V)*.0042)*ed;
        const lr=Math.sin((r+.39*F(u,v,25,21,seed+1))*9)*ed;
        figure+=lr*w;
        knots+=Math.exp(-2.8*(U*U+V*V))*w;
      }
      const rad=Math.hypot(off,h);
      const layer=rad*118+1.79*F(rad,.22,52,1,seed+13)+.18*F(u,v,8,23,seed+14);
      const ch=Math.pow(.5+.5*Math.cos(tau*layer),8);
      const border=Math.sin(tau*layer);
      const streak=F(u,layer*.17,8,29,seed+2),flame=F(u,layer*.15,3,12,seed+3);
      const fine=F(u,v,101,121,seed+7);
      // Isolated elongated vessel pores in broken clusters. Their position
      // varies by board; contrast is low enough to never read as scratches.
      const pore=Math.max(0,F(u,v,168,136,seed+8)-.29)*3.9*(.58+.42*Math.abs(border));
      const ribbon=F(u,v,14,52,seed+9);
      const dark=F(u,v,4,5,seed+6);
      const tone=(b.type===0?8.6:7.8)*flame+12.7*streak+9.2*ribbon+9.5*dark+3.1*fine-8.9*ch-7.6*pore-17.9*knots+4.2*figure;
      for(let t=0;t<3;t++)base[p+t]=sat(b.p[t]+tone*[1.05,1.12,.90][t]+dark*[0.0,3.7,3.9][t]);
      base[p+3]=255;
      const rv=sat(163+18*dark+11*ch+23*pore+10.7*ribbon);
      rough[p]=255;rough[p+1]=rv;rough[p+2]=255;rough[p+3]=255;
      relief[J*W+i]=-.032*pore-.018*ch-.015*knots+.028*ribbon+.015*fine;
    }
  }
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const p=(y*W+x)*4;
    const lo=relief[y*W+Math.max(0,x-1)],hi=relief[y*W+Math.min(W-1,x+1)];
    const low=relief[Math.max(0,y-1)*W+x],high=relief[Math.min(H-1,y+1)*W+x];
    const dx=(lo-hi)*1.45,dy=(low-high)*2.15,len=Math.hypot(dx,dy,1);
    normal[p]=sat(127.5+127.5*dx/len);normal[p+1]=sat(127.5+127.5*dy/len);
    normal[p+2]=sat(127.5+127.5/len);normal[p+3]=255;
  }
  function to(arr,name,color=false){
    const tex=new T.DataTexture(arr,W,H,T.RGBAFormat);
    tex.name=name;tex.colorSpace=color?T.SRGBColorSpace:T.NoColorSpace;
    tex.wrapS=tex.wrapT=T.ClampToEdgeWrapping;
    tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;
    tex.generateMipmaps=true;tex.anisotropy=6;tex.needsUpdate=true;return tex;
  }
  const out={map:to(base,'Gỗ dầu · 4 ván mặt riêng',true),
             roughnessMap:to(rough,'Gỗ dầu · độ nhám mạch gỗ'),
             normalMap:to(normal,'Gỗ dầu · lỗ mạch rất nhẹ'),
             atlas:[W,B,G,H]};
  plankFinishCache.set(T,out);return out;
}
const plankFinishCache=new WeakMap();
export function build(T,id,{basic=false,light=false}={}){
  const root=new T.Group();root.name=id||'ban-lam-viec';
  const [grain,end]=basic?[null,null]:authoredWood(T);
  const finish=basic?null:plankFinish(T);
  const makeMat=(label,color,{map,roughness=.73,metalness=0}={})=>{
    const cfg={color, ...(map?{map}:null)};
    const m=basic?new T.MeshBasicMaterial(cfg):new T.MeshStandardMaterial({...cfg,roughness,metalness});
    m.name=label; return m;
  };
  const palette=[0xb27c50,0xb68155,0xaf784d,0xad7650,0xa9754d,0x9e6945,0x9c6741,0x9c724e,0xaa7951,0xb5885e].map((c,i)=>[
    makeMat('Gỗ dầu; mặt dọc '+(i+1),c,{map:grain,roughness:light?.77:.68}),
    makeMat('Gỗ dầu; đầu mộng '+(i+1),c,{map:end,roughness:.83})
  ]);
  const sawn=finish?new T.MeshStandardMaterial({
    color:0xffffff,map:finish.map,roughnessMap:finish.roughnessMap,metalnessMap:finish.roughnessMap,normalMap:light?null:finish.normalMap,
    normalScale:new T.Vector2(.64,.64),roughness:.88,metalness:.0
  }):null;
  if(sawn)sawn.name='Mặt ván gỗ dầu · sớ xẻ riêng và mạch gỗ';
  const shadow=makeMat('Khe gỗ trong bóng',0x443023,{roughness:.94});
  const brass=makeMat('Thau xỉn đánh cạnh',0x937b46,{roughness:.49,metalness:.46});
  const brassDark=makeMat('Thau xỉn mặt âm',0x6c5430,{roughness:.63,metalness:.39});
  const grp=(label,ctx=root)=>{
    const o=new T.Group();o.name=label;ctx.add(o);return o;
  };
  const top=grp('Mặt bàn ghép mộng'); const rack=grp('Bốn chân và mộng'); const wings=grp('Yếm và giằng'); const slide=grp('Cữ gỗ và ô kéo');
  // Separate tray group is captured in full by GLB/Blender. Move +Z to open.
  const drawer=grp('Ngăn kéo bên phải');
  drawer.userData={axis:'z',drawerTravel:SC.drawer.travel,kind:'drawer'};
  root.userData.drawerName=drawer.name;
  function makeWood(name,k,grainAxis,geometry,target,center,scale,seed,board=null){
    const orig=geometry.index?geometry.toNonIndexed():geometry;
    if(orig!==geometry)geometry.dispose();
    const P=orig.getAttribute('position'),normal=orig.getAttribute('normal');
    const n=P.count, maps=new Float32Array(2*n);
    const spans=[Math.max(.016,scale[0]),Math.max(.016,scale[1]),Math.max(.016,scale[2])];
    const V=[0,1,2].filter(i=>i!==grainAxis);
    const cuts=[[],[]];
    orig.clearGroups();
    for(let tri=0;tri<n;tri+=3){
      let da=[0,0,0];
      for(let a=tri;a<tri+3;a++){
        da[0]+=normal.getX(a);da[1]+=normal.getY(a);da[2]+=normal.getZ(a);
      }
      const endCut=Math.abs(da[grainAxis])>2.69?1:0;
      cuts[endCut].push(tri,tri+1,tri+2);
      const b=Math.abs(da[V[0]])>Math.abs(da[V[1]])?V[1]:V[0];
      for(let a=tri;a<tri+3;a++){
        const q=[P.getX(a),P.getY(a),P.getZ(a)];
        if(endCut){
          maps[2*a]=q[V[0]]/spans[V[0]]*.59+.5;
          maps[2*a+1]=q[V[1]]/spans[V[1]]*.61+.5;
        }else if(board!==null&&sawn){
          const [w,l,pad,h]=finish.atlas;
          const a0=q[0]/scale[0]+.5;
          const radial=b===2?q[2]/scale[2]+.5:(q[1]/scale[1]+.5)*.042+(da[2]>0?.954:.004);
          maps[2*a]=(a0*(w-1)+.5)/w;
          maps[2*a+1]=(board*(l+2*pad)+pad+radial*(l-1)+.5)/h;
        }else{
          maps[2*a]=q[grainAxis]/.84+.113*seed;
          maps[2*a+1]=q[b]/.236+.037*seed;
        }
      }
    }
    orig.setAttribute('uv',new T.BufferAttribute(maps,2));
    orig.setIndex(cuts[0].concat(cuts[1]));
    if(cuts[0].length)orig.addGroup(0,cuts[0].length,0);
    if(cuts[1].length)orig.addGroup(cuts[0].length,cuts[1].length,1);
    const mesh=new T.Mesh(orig,board!==null&&sawn?[sawn,palette[k][1]]:palette[k]);mesh.name=name;mesh.position.set(...center);target.add(mesh);return mesh;
  }
  function boxGeom(w,h,d,r=.002){
    r=Math.min(r,w*.24,h*.24,d*.24);
    const sh=new T.Shape();const x=w*.5-r,y=h*.5-r;
    sh.moveTo(-x,-y);sh.lineTo(x,-y);sh.lineTo(x,y);sh.lineTo(-x,y);sh.lineTo(-x,-y);
    const g=new T.ExtrudeGeometry(sh,{depth:d-2*r,bevelEnabled:r>0,bevelThickness:r,bevelSize:r,bevelSegments:3,curveSegments:1});
    g.translate(0,0,-d*.5+r);g.clearGroups();return g;
  }
  function W(target,name,k,p,d,axis=0,b=.002,seed=0,board=null){
    return makeWood(name,k,axis,boxGeom(...d,b),target,p,d,seed,board);
  }
  // The long boards stop where the two cross-grain breadboard ends begin.
  // There is no fake scored line: distinct parts produce virtually closed seams.
  for(let i=0;i<4;i++){
    const z=(i-1.5)*.155;
    W(top,'Ván dài ghép thứ '+(i+1),[0,1,2,3][i],[0,.7345,z],[1.132,.035,.15455],0,.00125,5+i*9,i);
  }
  for(const s of [-1,1]){
    W(top,s<0?'Nẹp ngang đầu trái':'Nẹp ngang đầu phải',4,[s*.59325,.7345,0],[.0535,.035,.620],2,.00325,44+s*3);
    for(const z of [-.219,0,.219]){
      const capG=new T.CylinderGeometry(.0035,.0035,.0008,14);
      const p=new T.Mesh(capG,palette[5][1]);p.name='Chốt đầu nẹp';p.position.set(s*.584,.75202,z);top.add(p);
    }
  }
  function makeLeg(s,t,i){
    const x=s*SC.leg[0], z=t*SC.leg[1], y0=0,y1=.718, lz=z, lx=x;
    const corners=Array.from({length:16},(_,i)=>{
      const a=-Math.PI/2+Math.floor(i/4)*Math.PI/2+i%4*Math.PI/6;
      const sx=[1,1,-1,-1][Math.floor(i/4)], sz=[-1,1,1,-1][Math.floor(i/4)];
      return [a,sx,sz];
    });
    const sections=[[y0,.040,.0014],[.021,.044,.0022],[.405,.052,.0025],[.619,.059,.0028],[y1,.059,.0028]], v=[],ind=[];
    for(let j=0;j<sections.length;j++){
      const [h,w,r]=sections[j];
      for(const [phase,A,B] of corners){
        const X=A*(w/2-r)+r*Math.cos(phase),Z=B*(w/2-r)+r*Math.sin(phase);
        v.push(X,h,Z);
      }
      const c=j*16;
      if(j)for(let k=0;k<16;k++){
        const n=(k+1)%16;ind.push(c-16+k,c+k,c+n,c-16+k,c+n,c-16+n);
      }
    }
    for(let k=2;k<16;k++)ind.push(0,k-1,k,64,64+k,64+k-1);
    const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(v,3));q.setIndex(ind);q.computeVertexNormals();
    return makeWood('Chân côn '+i,5,1,q,rack,[lx,0,lz],[.059,.718,.059],i*17);
  }
  let i=0;for(const x of [-1,1])for(const z of [-1,1])makeLeg(x,z,++i);
  // Recessed rails span between the mortised legs, touching solid shoulders.
  W(wings,'Yếm trước có khoảng trống đầu gối',6,[-.079,.677,.235],[.846,.080,.030],0,.00225,60);
  W(wings,'Thanh ngang trên hộc kéo',6,[.419,.700,.235],[.161,.034,.030],0,.00225,61);
  W(wings,'Yếm sau liền',5,[0,.671,-.240],[1.004,.092,.036],0,.003,61);
  W(wings,'Giằng sau đặt sát cuối bàn',6,[0,.267,-.241],[1.003,.035,.030],0,.0025,69);
  for(const s of [-1,1]){
    for(const z of [-1,1])
      W(wings,'Vai mộng '+(s>0?'phải':'trái'),8,[(s===1&&z===1?.518:s*.508),.679,z*.238],[.030,.058,.027],1,.0016,83+s*4+z);
    W(wings,'Yếm hông '+(s>0?'phải':'trái'),5,[s*.535,.670,0],[.035,.094,.421],2,.0027,62+s);
    W(wings,'Giằng hông '+(s>0?'phải':'trái'),6,[s*.534,.267,0],[.029,.032,.424],2,.0024,64+s);
    for(const z of [-1,1]){
      for(const y of [.665,.695,.267]){
        const ob=new T.Mesh(new T.CylinderGeometry(y<.4?.0047:.0042,y<.4?.0047:.0042,.0009,14),palette[y<.4?4:3][1]);
        ob.name='Đầu chốt mộng mặt hông';ob.rotation.z=Math.PI/2;ob.position.set(s*.5606,y,z*.238);rack.add(ob);
      }
    }
  }
  // Removable drawer is an added right-hand bay, never a central pedestal.
  const X=SC.drawer.center;
  W(slide,'Vách ô bên trong',6,[.347,.639,.003],[.013,.102,.381],2,.0014,110);
  W(slide,'Vách ô bên ngoài',6,[.517,.641,.003],[.013,.102,.381],2,.0014,113);
  for(const x of [.356,.495]){
    W(slide,'Ray kê bằng gỗ',7,[x,.578,.004],[.014,.020,.376],2,.0014,120);
    W(slide,'Cữ đỡ ray',6,[x,.605,-.192],[.033,.056,.025],1,.0015,121);
  }
  W(slide,'Đố sau đỡ cụm kéo',6,[X,.642,-.202],[.165,.098,.021],0,.0025,122);
  const recess=new T.Mesh(boxGeom(.166,.105,.007,.0015),shadow);
  recess.name='Khoang kéo tối';recess.position.set(X,.627,-.184);slide.add(recess);
  for(const s of [-1,1])
    W(drawer,'Thành hộc mộc ghép',9,[X+s*.0635,.625,.035],[.012,.073,.344],2,.0017,132+s);
  W(drawer,'Đáy hộc gài rãnh',8,[X,.589,.039],[.122,.010,.339],2,.0012,136);
  W(drawer,'Vách sau hộc',9,[X,.624,-.128],[.138,.068,.014],0,.0016,138);
  W(drawer,'Mặt ngăn kéo vuốt cạnh',1,[X,.626,.258],[.148,.105,.026],0,.0036,144);
  // Two small dark blind plates and curved low-sheen brass grip.
  for(const sign of [-1,1]){
    const x=X+sign*.038;
    const o=new T.Mesh(new T.CylinderGeometry(.0105,.011,.0034,17),brassDark);o.name='Bát tay kéo bằng thau';o.rotation.x=Math.PI/2;o.position.set(x,.632,.2727);drawer.add(o);
    const q=new T.Mesh(new T.CylinderGeometry(.004,.0044,.016,14),brass);q.name='Trụ tay kéo';q.rotation.x=Math.PI/2;q.position.set(x,.632,.281);drawer.add(q);
  }
  const a=Array.from({length:15},(_,i)=>{
    const t=i/14;return new T.Vector3(X-.038+.076*t,.632-.021*Math.sin(Math.PI*t),.289+.012*Math.sin(Math.PI*t));
  });
  const handle=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(a),24,.0036,9,false),brass);
  handle.name='Quai tay kéo bằng thau';drawer.add(handle);
  return root;
}
