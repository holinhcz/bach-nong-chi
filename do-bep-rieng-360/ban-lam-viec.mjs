// Bàn gỗ Nam Bộ; form giữ nguyên. Gỗ dùng đúng công thức và tông của ghế làm việc.
const P=Math.PI;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const mix=(a,b,t)=>a+(b-a)*t;
const ease=t=>t*t*(3-2*t);
const frac=t=>t-Math.floor(t);
const cache=new WeakMap();
function wood(T,type){
 let o=cache.get(T);if(!o){o={};cache.set(T,o);}if(o[type])return o[type];
 const W=256,H=512,d=new Uint8Array(W*H*4);
 const seed=type==='end'?2.1:type==='seat'?4.7:8.5;
 const hash=(x,y)=>frac(Math.sin(x*17.143+y*116.19+seed)*43918.341);
 function n(x,y){const i=Math.floor(x),j=Math.floor(y),f=ease(frac(x)),g=ease(frac(y));return mix(mix(hash(i,j),hash(i+1,j),f),mix(hash(i,j+1),hash(i+1,j+1),f),g)-.5;}
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){
  const u=i/W,v=j/H,du=u-(type==='seat'?.43:.70),dv=(v-.64)*.155;
  const kernel=Math.exp(-680*(du*du+dv*dv));
  const U=u+.0082*Math.sin(3.65*v+seed)+.0053*Math.sin(12*v+4*u+seed)+.003*n(u*5,v*8)
    +.021*kernel*Math.sin(38*Math.hypot(du,dv)+v*2.5);
  let k=11*n(U*15,v*4)+10*n(U*48,v*6)+6.5*n(U*126,v*9)+4*n(U*209,v*20)
   +1.75*Math.sin((U*166+v*.8)*P*2)+2.5*n(u*303,v*320)-8*kernel;
  if(type==='end'){const x=u-.56,y=(v-.45)*1.08;const a=Math.hypot(x*1.18,y);k=10*Math.sin(a*107+2.2*n(u*9,v*9))+4*n(u*35,v*38);}
  const r=(i+j*W)*4;d[r]=clamp(161+k,0,255);d[r+1]=clamp(112+k*.88,0,255);d[r+2]=clamp(73+k*.68,0,255);d[r+3]=255;
 }
 const a=new T.DataTexture(d,W,H,T.RGBAFormat);
 a.colorSpace=T.SRGBColorSpace;a.magFilter=T.LinearFilter;a.minFilter=T.LinearMipmapLinearFilter;a.generateMipmaps=true;
 a.name={long:'Gỗ dầu màu nâu ấm – vân dọc',end:'Vân đầu gỗ cắt ngang',seat:'Vân dọc tấm mặt ghế'}[type];
 a.needsUpdate=true;o[type]=a;return a;
}
const SC={
  size:[1.24,.752,.62], front:.310, topUnder:.717,
  leg:[.531,.239], legTop:.059, legFoot:.041,
  kneehole:{halfWidth:.340,top:.637,inward:.350},
  drawer:{center:.425,width:.148,top:.679,front:.271,travel:.198}
};
export const dimensions=Object.freeze(SC);
export function build(T,id,{basic=false,light=false}={}){
  const root=new T.Group();root.name=id||'ban-lam-viec';
  const makeMat=(label,color,{roughness=.73,metalness=0}={})=>{
    const m=basic?new T.MeshBasicMaterial({color}):new T.MeshStandardMaterial({color,roughness,metalness});
    m.name=label;return m;
  };
  // Same chair RGB transfer and wood finish. Light WebGL still gets the same
  // three small emissive-free albedo textures; CPU fallback uses warm vertex colors.
  const woodMat=(label,color,kind,r)=>{
    const m=makeMat(label,color,{roughness:r});m.vertexColors=true;
    if(!basic){
      m.map=wood(T,kind);
      const C=new T.Color(color);m.color.setRGB(.95+.05*C.r,.91+.07*C.g,.86+.11*C.b);
    }
    return m;
  };
  const stock=[0xae7c50,0xa87349,0xb17b50,0xaa784c,0xac784e,0xa76f47,0x9f6b44,0x98653c,0xa06e49,0xae7c50];
  const tone=[.94,.90,.97,.93,.95,.93,.91,.91,.88,.94];
  const palette=stock.map((c,i)=>[
    woodMat('Gỗ cùng tông ghế · '+(i+1),c,'long',[.59,.62,.58,.61,.57,.65,.62,.62,.64,.61][i]),
    woodMat('Đầu gỗ xẻ ngang · '+(i+1),i===5?0x835634:0x875635,'end',.72)
  ]);
  const sawn=stock.slice(0,4).map((c,i)=>woodMat('Mặt bàn ghép ván '+(i+1)+' · sớ ghế',c,'seat',.56+i*.017));
  // These tiny pin caps are primitive cylinders, not the vertex-tinted stock;
  // use the chair's end-grain tint without asking for an absent color attribute.
  const peg=woodMat('Chốt mộng gỗ sẫm nhẹ như ghế',0x835634,'end',.68);peg.vertexColors=false;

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
    const n=P.count, maps=new Float32Array(2*n), colors=new Float32Array(3*n);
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
        const longitudinal=clamp(q[grainAxis]/spans[grainAxis]+.5);
        const transverse=clamp(q[b]/spans[b]+.5);
        let shade;
        if(endCut){
          maps[2*a]=clamp(.5+q[V[0]]/spans[V[0]]*.88);
          maps[2*a+1]=clamp(.5+q[V[1]]/spans[V[1]]*.88);
          shade=.91+.016*Math.sin(seed);
        }else if(board!==null){
          // Same chaired-seat mapping: separate narrow windows across the same
          // grain and real board boundaries. Long axis is V, not U.
          const u0=.044+board*.231;
          const tN=b===2?transverse:(da[2]>0?.97:.03)+.031*(transverse-.5);
          maps[2*a]=u0+.210*tN;
          maps[2*a+1]=board%2?.95-.90*longitudinal:.05+.90*longitudinal;
          const isUp=da[1]>1.35;
          shade=(isUp?tone[board]:.83)+.014*Math.sin(longitudinal*Math.PI+board)+.015*transverse;
        }else{
          const q0=.038+(seed%11)*.031;
          maps[2*a]=q0+(.49+.08*Math.cos(seed))*transverse;
          maps[2*a+1]=seed%2?.976-.952*longitudinal:.024+.952*longitudinal;
          shade=tone[k]+.039*Math.sin(seed*.19+longitudinal*Math.PI)*(.55+.45*Math.cos(transverse*Math.PI)**2);
        }
        colors[3*a]=clamp(shade);colors[3*a+1]=clamp(shade*.985+.015);colors[3*a+2]=clamp(shade*.96+.04);
      }
    }
    orig.setAttribute('uv',new T.BufferAttribute(maps,2));
    orig.setAttribute('color',new T.BufferAttribute(colors,3));
    orig.setIndex(cuts[0].concat(cuts[1]));
    if(cuts[0].length)orig.addGroup(0,cuts[0].length,0);
    if(cuts[1].length)orig.addGroup(cuts[0].length,cuts[1].length,1);
    const mesh=new T.Mesh(orig,board!==null?[sawn[board],palette[k][1]]:palette[k]);mesh.name=name;mesh.position.set(...center);target.add(mesh);return mesh;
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
      const p=new T.Mesh(capG,peg);p.name='Chốt đầu nẹp';p.position.set(s*.584,.75202,z);top.add(p);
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
        const ob=new T.Mesh(new T.CylinderGeometry(y<.4?.0047:.0042,y<.4?.0047:.0042,.0009,14),peg);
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
