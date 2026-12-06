// Máy tuốt lúa đạp chân. Metres, Y up; operator and collection tray face +Z.
export function build(T,id,{basic=false}={}) {
  const root=new T.Group();root.name=id||'may-tuot-lua-dap-chan';root.userData.applyRiceFinish=true;
  const mats={};
  const palette={
    enamel:[0x51716a,.81,.08,'paint'], edge:[0x3e5450,.75,.13,'paint'], wear:[0x7b8175,.78,.13,'metal'],
    steel:[0x727772,.67,.31,'metal'], bright:[0xb0aba0,.55,.40,'metal'],
    cast:[0x494c47,.67,.30,'metal'], grease:[0x3c4038,.68,.16,'metal'],
    blue:[0x5d7972,.80,.09,'paint'], under:[0x7c8475,.86,.10,'metal'],
    blackOxide:[0x6b6253,.87,.11,'metal'], liveEdge:[0x7d8b7d,.82,.12,'metal'], woodA:[0xa78357,.88,0,'wood'], woodB:[0x9d7851,.89,0,'wood'], woodC:[0xb28e65,.87,0,'wood'],
    woodDark:[0x87684c,.91,0,'wood'], rubber:[0x4d4640,.89,0,'rubber'], grain:[0xc5a96b,.95,0,'straw']
  };
  // Mild material texture, browser/GLB-friendly pixels; use U along long timber grain.
  const maps={};
  const hash=k=>{let n=(k*1664525+1013904223)>>>0;n^=n>>>15;n=Math.imul(n,2246822519);return (n>>>0)/4294967295;};
  function surface(key){
    if(maps[key])return maps[key];
    const size=128,d=new Uint8Array(size*size*4);
    for(let y=0;y<size;y++)for(let x=0;x<size;x++){
      let U=x/size,V=y/size,r=hash(x+size*y+181),strength;
      if(key==='timber'){
        const v=V+.018*Math.sin(U*6.283+.8)+.007*Math.sin(U*12.566+V*9.2);
        const f=(Math.sin(6.283*v*29)+Math.sin(6.283*v*47)*.49+Math.sin(6.283*v*11)*.27)/1.8;
        strength=.88+.080*f+.022*(r-.5)+.024*Math.sin(v*63);
      }else{
        const gx=Math.floor(U*14), gy=Math.floor(V*14);let closest=9,tone=0;
        for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){
          const xx=gx+i,yy=gy+j,h=((xx+14)%14)+14*((yy+14)%14);
          const X=xx+.17+.67*hash(h*9),Y=yy+.17+.67*hash(h*9+5);
          const dist=((U*14-X)**2+(V*14-Y)**2);
          if(dist<closest){closest=dist;tone=hash(h*9+3);}
        }
        strength=.91+.060*(tone-.48)+.015*(r-.5);
      }
      const u=Math.max(50,Math.min(255,Math.round(strength*255))), i=(x+y*size)*4;
      d[i]=u;d[i+1]=u;d[i+2]=u;d[i+3]=255;
    }
    const t=new T.DataTexture(d,size,size,T.RGBAFormat,T.UnsignedByteType);
    t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;
    t.name=key==='timber'?'Vân gỗ chạy dọc thớ':'Mặt tôn mạ loang nhẹ';
    return maps[key]=t;
  }
  const M=key=>{
    if(mats[key])return mats[key];
    const [color,roughness,metalness,role]=palette[key];
    const m=basic?new T.MeshBasicMaterial({color}):new T.MeshStandardMaterial({color,roughness,metalness});
    if(!basic&&['woodA','woodB','woodC','woodDark','under'].includes(key)){
      m.map=surface(key==='under'?'zinc':'timber'); m.userData.finishKeepUV=true;
    }
    m.name=key; m.userData.finishRole=role; mats[key]=m; return m;
  };
  const V=xyz=>new T.Vector3(...xyz), PI=Math.PI, CY=.799,CZ=-.075;
  const cp=(x,r,a)=>[x,CY+r*Math.cos(a),CZ+r*Math.sin(a)];
  let parent=root;
  function subgroup(name){parent=new T.Group();parent.name=name;root.add(parent);return parent;}
  function mesh(name,g,key,p=[0,0,0],extra={}){
    const m=new T.Mesh(g,M(key)); m.name=name;m.position.set(...p);
    m.userData.finishRole=palette[key][3];
    if(m.material.map){m.userData.finishKeepUV=true;m.userData.finishStrength=.5;}
    Object.assign(m.userData,extra);
    parent.add(m);return m;
  }
  function box(n,p,d,k){
    return mesh(n,new T.BoxGeometry(...d),k,p);
  }
  function rod(n,a,b,r,k,segments=12,r2=r){
    const p=V(a),q=V(b),d=q.clone().sub(p),len=d.length();
    let o=mesh(n,new T.CylinderGeometry(r2,r,len,segments,1,false),k,p.lerp(q,.5).toArray());
    o.quaternion.setFromUnitVectors(V([0,1,0]),d.normalize());return o;
  }
  function bar(n,a,b,w,h,k){
    const p=V(a),q=V(b),d=q.clone().sub(p);
    let o=box(n,p.lerp(q,.5).toArray(),[w,d.length(),h],k);
    o.quaternion.setFromUnitVectors(V([0,1,0]),d.normalize());return o;
  }
  function geom(p,ind,uv=null){
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ind);
    if(uv)g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeVertexNormals();return g;
  }
  function tubeBatch(n,paths,r,k,facets=6){
    const pp=[],ii=[];
    for(const path of paths){
      const pts=path.map(V),at=pp.length/3;
      const ref=new T.Vector3();
      for(let j=1;j<pts.length-1 && ref.lengthSq()<1e-10;j++) {
        const a=pts[j].clone().sub(pts[j-1]), b=pts[j+1].clone().sub(pts[j]);
        ref.copy(a.cross(b));
      }
      if(ref.lengthSq()<1e-10){
        const d=pts[1].clone().sub(pts[0]).normalize();
        ref.copy(Math.abs(d.y)<.85?V([0,1,0]):V([1,0,0]));
      }
      ref.normalize();
      for(let j=0;j<pts.length;j++){
        const t1=pts[Math.min(pts.length-1,j+1)].clone().sub(pts[Math.max(j-1,0)]).normalize();
        const u=t1.clone().cross(ref).normalize(),v=t1.clone().cross(u).normalize();
        for(let q=0;q<facets;q++){
          const a=q*2*PI/facets;pp.push(...pts[j].clone().addScaledVector(u,r*Math.cos(a)).addScaledVector(v,r*Math.sin(a)).toArray());
          if(j>0){const l=at+j*facets+q,m=at+j*facets+(q+1)%facets;ii.push(l-facets,m-facets,l,m-facets,m,l);}
        }
      }
      const tail=at+(pts.length-1)*facets;
      for(let j=1;j<facets-1;j++){ii.push(at,at+j+1,at+j,tail,tail+j,tail+j+1);}
    }
    return mesh(n,geom(pp,ii),k);
  }
  function sheet(n,pts,k,reverse=false,thick=.004,direction=[0,-1,0]){
    const p=pts.flat(),l=pts.length,i=[];
    for(let j=1;j<l-1;j++)i.push(0,j,j+1);
    const v=V(direction).multiplyScalar(thick);
    p.push(...pts.map(x=>V(x).add(v).toArray()).flat());
    for(let j=1;j<l-1;j++)i.push(l,l+j+1,l+j);
    for(let j=0;j<l;j++){const a=(j+1)%l;i.push(j,l+j,a,a,l+j,l+a);}
    if(reverse)for(let j=0;j<i.length;j+=3)[i[j],i[j+1]]=[i[j+1],i[j]];
    const uv=[];
    for(let j=0;j<p.length;j+=3)uv.push((p[j]+.450)/.900,(p[j+2]+.47)*1.67);
    return mesh(n,geom(p,i,uv),k);
  }
  function arcShell(n,xA,xB,r,aA,aB,k){
    const p=[],ix=[],f=28,t=.006;
    for(let j=0;j<=f;j++){
      const a=aA+(aB-aA)*j/f;
      p.push(...cp(xA,r,a),...cp(xB,r,a),...cp(xB,r-t,a),...cp(xA,r-t,a));
      if(j>0)for(let s=0;s<4;s++){
        const a1=(j-1)*4+s,b1=(j-1)*4+(s+1)%4, a2=j*4+s,b2=j*4+(s+1)%4;
        ix.push(a1,a2,b1,b1,a2,b2);
      }
    }
    ix.push(0,2,3,0,1,2,f*4,f*4+2,f*4+1,f*4,f*4+3,f*4+2);
    return mesh(n,geom(p,ix),k);
  }
  function ring(n,c,R,w,k){
    const g=new T.TorusGeometry(R,w,8,44);
    const m=mesh(n,g,k,c);m.rotation.y=PI/2;return m;
  }
  const bolt=(n,a,b,r=.010,k='bright')=>rod(n,a,b,r,k,6);

  subgroup('01 Khung thép và nền đỡ');
  for(const x of [-.465,.465])for(const z of [-.315,.310]){
    box('Bản chân bắt nền',[x,.013,z],[.117,.026,.106],'cast');
    const toe=[x,.025,z],head=[x,.872,z*.84];
    bar('Trụ sắt chịu lực',toe,head,.052,.049,'enamel');
    bar('Gân trong của trụ',[x*.974,.057,z*.99],[x*.974,.838,z*.84],.018,.050,'edge');
    for(const dx of [-.035,.035])bolt('Đầu neo chân nền',[x+dx,.026,z+.024],[x+dx,.036,z+.024],.008);
  }
  bar('Xà trước bên dưới cửa nạp',[-.477,.851,.270],[.477,.851,.270],.042,.040,'enamel');
  bar('Xà sau để ngoài vùng quay của răng',[-.464,.788,-.380],[.464,.788,-.380],.046,.046,'enamel');
  for(const x of [-.465,.465]){
    bar('Tai xà sau trên',[x,.788,-.270],[x,.788,-.380],.049,.039,'edge');
    bar('Tai xà sau dưới',[x,.307,-.302],[x,.307,-.367],.045,.037,'edge');
    rod('Đầu ốc bắt gân xà',[x,.815,-.379],[x,.827,-.379],.010,'steel',6);
  }
  for(const z of [-.308,.295]) {
    if(z>0)continue;
    bar('Xà ngang thấp sau',[-.465,.158,z],[.465,.158,z],.050,.045,'edge');
  }
  for(const x of [-.465,.465]){
    bar('Xà hông giữ gối trục',[x,.777,-.292],[x,.777,.274],.051,.045,'enamel');
    bar('Xà hông thấp',[x,.129,-.307],[x,.129,.305],.051,.043,'edge');
    bar('Giằng chân và xà chịu drum',[x,.153,.305],[x,.708,-.257],.027,.029,'enamel');
    bar('Gân chống tạt sau không chạm trống',[x*.98,.788,-.379],[-x*.98,.308,-.366],.029,.020,'edge');
    for(const yy of [.155,.516,.800])bolt('Bu lông xà giữ chân',[x-.030,yy,-.283],[x+.030,yy,-.283],.010,'steel');
  }

  subgroup('02 Bàn đạp bản rộng và động tác kéo');
  const PP=[0,.139,-.306];
  rod('Trục xuyên bàn đạp',[-.485,PP[1],PP[2]],[.638,PP[1],PP[2]],.014,'steel',18);
  for(const x of [-.445,.446]){
    rod('Ống lót gối bản lề',[x-.031,PP[1],PP[2]],[x+.031,PP[1],PP[2]],.026,'cast',14);
    box('Bát hàn chân bản lề',[x,.133,-.311],[.063,.077,.069],'edge');
  }
  for(const x of [-.239,.239]){
    bar('Tay gầm đỡ bàn đạp',[x,.142,-.302],[x,.171,.527],.042,.030,'cast');
    rod('Tai ống hàn vào tay bàn đạp',[x-.035,.139,-.307],[x+.035,.139,-.307],.021,'steel');
  }
  bar('Xà trước bàn đạp',[ -.257,.168,.400],[.257,.168,.400],.038,.026,'edge');
  bar('Xà sau bàn đạp',[ -.257,.156,-.177],[.257,.156,-.177],.035,.027,'edge');
  for(let j=0;j<5;j++){
    const z=-.127+j*.132;
    const m=box('Ván bàn đạp '+(j+1),[0,.180+.031*z,z],[.499,.028,.125],['woodA','woodC','woodB'][j%3]);
    m.rotation.x=-.031;
    for(const x of [-.218,.218])bolt('Vít dẹt bàn đạp',[x,.191+.031*z,z],[x,.199+.031*z,z],.007,'steel');
  }
  // A worn toe strip is on the moving treadle, not on the stationary catch trough.
  box('Nẹp sắt đầu bàn đạp',[0,.193,.465],[.514,.027,.083],'cast');
  for(const x of [-.191,-.097,0,.095,.189])
    rod('Mấu tì giày',[x,.205,.425],[x+.005,.205,.495],.0048,'steel',8);
  // Spring attaches to the lower treadle bracket and a stationary hook at the rear upright.
  bar('Tai hàn đỡ lò xo trên trục bàn đạp',[-.239,.157,-.177],[-.403,.153,-.192],.024,.024,'cast');
  bar('Bát lò xo trên chân sau',[-.462,.380,-.297],[-.403,.380,-.258],.028,.028,'edge');
  const a0=V([-.403,.153,-.193]),a1=V([-.403,.379,-.257]),axis=a1.clone().sub(a0).normalize(),au=V([1,0,0]),av=axis.clone().cross(au).normalize();
  const spring=[a0.toArray()];
  for(let i=0;i<=44;i++){
    const t=i/44, w=(12*PI)*t, r=.014*Math.min(1,.25+7*Math.min(t,1-t));
    spring.push(a0.clone().lerp(a1,.065+.870*t).addScaledVector(au,r*Math.cos(w)).addScaledVector(av,r*Math.sin(w)).toArray());
  }
  spring.push(a1.toArray());
  tubeBatch('Lò xo hồi bàn đạp thép cuốn',[spring],.0026,'steel',7);
  rod('Chốt móc lò xo dưới',[-.419,.153,-.193],[-.391,.153,-.193],.008,'steel',10);
  rod('Chốt móc lò xo trên',[-.419,.379,-.258],[-.391,.379,-.258],.008,'steel',10);
  const pBase=[.638,.139,-.306],pCrank=[.638,.164,.157],wCtr=[.640,.474,-.065],wPin=[.662,.557,.013];
  bar('Đòn bàn đạp ngoài khung',pBase,pCrank,.030,.036,'steel');
  rod('Tai chốt đầu bàn đạp',[.614,.164,.157],[.678,.164,.157],.014,'steel');
  bar('Thanh truyền nối chân và bánh đà',[.669,.164,.157],wPin,.028,.034,'cast');
  rod('Bạc dưới thanh truyền',[.651,.164,.157],[.682,.164,.157],.027,'cast');
  rod('Bạc trên thanh truyền',[.642,.557,.013],[.682,.557,.013],.023,'cast');
  for(const pt of [wPin,[.662,.164,.157]])bolt('Đầu chặn chốt thanh truyền',[pt[0]+.003,pt[1],pt[2]],[.697,pt[1],pt[2]],.013);

  subgroup('03 Bánh đà, trục và truyền động');
  box('Bản gối bánh đà gắn khung hông',[.467,.473,-.070],[.055,.109,.331],'edge');
  rod('Trục curoa dưới',[.412,.474,-.065],[.661,.474,-.065],.020,'steel',16);
  rod('Gối đàn hồi bánh đà',[.450,.474,-.065],[.502,.474,-.065],.047,'cast',20);
  for(const z of [-.193,.057])bolt('Bu lông bắt bản gối bánh đà',[.492,.474,z],[.511,.474,z],.010);

  const low=[.553,.474,-.065],high=[.553,CY,CZ],rLow=.176,rHigh=.064;
  const pulley=(n,c,r)=>{
    rod(n,[c[0]-.016,c[1],c[2]],[c[0]+.016,c[1],c[2]],r-.0037,'cast',28);
    ring(n+' — vai trong',[c[0]-.017,c[1],c[2]],r*.968,.006,'steel');
    ring(n+' — vai ngoài',[c[0]+.017,c[1],c[2]],r*.968,.006,'steel');
  };
  pulley('Puli chủ động',low,rLow);pulley('Puli trục trống',high,rHigh);
  // Belt using two tangent spans between the pulleys, and each circular wrap.
  {
    const l=Math.hypot(high[1]-low[1],high[2]-low[2]),dy=(high[1]-low[1])/l,dz=(high[2]-low[2])/l;
    const b=Math.acos((rLow-rHigh)/l),p=[],ii=[];
    for(const [cc,r,a1,a2] of [[low,rLow,b,2*PI-b],[high,rHigh,-b,b]]){
      for(let i=0;i<=24;i++){
        const a=a1+(a2-a1)*i/24,cs=Math.cos(a),sn=Math.sin(a);
        const u=dy*cs-dz*sn,v=dz*cs+dy*sn;
        for(const [ox,rr] of [[-.011,r-.004],[.011,r-.004],[.011,r+.003],[-.011,r+.003]])p.push(cc[0]+ox,cc[1]+u*rr,cc[2]+v*rr);
      }
    }
    for(let j=0;j<p.length/12;j++)for(let k=0;k<4;k++){
      const next=(j+1)%(p.length/12),aa=j*4+k,bb=j*4+(k+1)%4,ab=next*4+k,ba=next*4+(k+1)%4;
      ii.push(aa,bb,ab,bb,ba,ab);
    }
    mesh('Dây curoa kín quanh hai puli',geom(p,ii),'rubber');
  }

  ring('Vành gang bánh đà',wCtr,.190,.019,'cast');
  ring('Gờ trong bánh đà',[.632,wCtr[1],wCtr[2]],.177,.006,'steel');
  rod('Moay-ơ bánh đà',[.601,.474,-.065],[.667,.474,-.065],.040,'steel',18);
  for(let j=0;j<6;j++){
    const a=j*PI/3+.16,rr=t=>[.638,.474+t*Math.cos(a),-.065+t*Math.sin(a)];
    bar('Nan đúc bánh đà',rr(.035),rr(.186),.022,.023,'cast');
  }
  bar('Tay quay lệch tâm cố định',[.651,.474,-.065],[.650,.557,.013],.030,.032,'cast');
  rod('Chốt lệch tâm đẩy thanh truyền',[.626,.557,.013],[.692,.557,.013],.016,'steel',16);
  // Fixed belt cover outside the pulley planes, with a short service slot.
  const gdY=high[1]-low[1],gdZ=high[2]-low[2],gdL=Math.hypot(gdY,gdZ),bR=.211,bS=.101;
  const guardA=Math.acos((bR-bS)/gdL),guardP=[];
  const closeGuard=new T.Shape();
  for(const [pt,rr,a,b] of [[low,bR,guardA,2*PI-guardA],[high,bS,-guardA,guardA]])for(let j=0;j<=23;j++){
    const t=a+(b-a)*j/23,c=Math.cos(t),n=Math.sin(t);
    const y=pt[1]+(gdY*c-gdZ*n)*rr/gdL,z=pt[2]+(gdZ*c+gdY*n)*rr/gdL;
    if(guardP.length)closeGuard.lineTo(-z,y);else closeGuard.moveTo(-z,y);
    guardP.push([.592,y,z]);
  }
  closeGuard.closePath();
  const slot=new T.Path();
  slot.moveTo(.064,.662);slot.quadraticCurveTo(.112,.726,.109,.754);
  slot.quadraticCurveTo(.103,.770,.085,.755);slot.lineTo(.050,.698);
  slot.quadraticCurveTo(.034,.672,.064,.662);slot.closePath();
  closeGuard.holes.push(slot);
  const shroud=mesh('Nắp vành cong che dây, khe quan sát',new T.ExtrudeGeometry(closeGuard,{depth:.008,bevelEnabled:false,curveSegments:6}),'blue',[.581,0,0]);
  shroud.rotation.y=PI/2;
  guardP.push(guardP[0]);
  tubeBatch('Gờ cuốn quanh nắp bảo vệ',[guardP],.0058,'enamel',6);
  for(const [y,z,bY,bZ] of [[.827,-.157,.780,-.185],[.458,-.258,.462,-.201],[.454,.130,.474,.077]]){
    bar('Tai gập bắt nắp vào xà',[.480,bY,bZ],[.48,y,z],.026,.031,'edge');
    rod('Trụ ren cách nắp với curoa',[.476,y,z],[.596,y,z],.010,'steel',10);
    bolt('Bu lông tán nắp bảo trì',[.589,y,z],[.605,y,z],.012,'bright');
  }
  // Stand-off rounded rail in the +Z access area of the wheel. Fasteners sit outside the moving radius.
  const flyA=-.13,flyB=3.22,guardR=.234,aRail=[];
  const qfly=(x,a)=>[x,.474+guardR*Math.cos(a),-.065+guardR*Math.sin(a)];
  for(let j=0;j<=23;j++)aRail.push(qfly(.720,flyA+(flyB-flyA)*j/23));
  tubeBatch('Gông cong chắn bánh đà',[aRail],.012,'edge',8);
  for(const a of [flyA,flyB]) {
    const t=qfly(.718,a);
    const y=t[1],z=t[2];
    const at=a<1.45?[.466,y,-.255]:[.466,y,-.275];
    const dzz=a<1.45?.023:.039;
    bar('Giằng chân ngoài vành bánh đà',at,[.701,y,z+dzz],.021,.024,'enamel');
    rod('Ốc ghép vành chắn vào giằng',[.701,y,z+dzz],t,.013,'cast',10);
  }
  for(const z of [-.012,.070]){
    const y=Math.sqrt(guardR*guardR-(z+.065)*(z+.065));
    bar('Song chắn nghiêng ngoài bánh đà',[.719,.473-y,z],[.719,.473+y,z],.010,.014,'enamel');
  }

  subgroup('04 Trống tuốt lúa và ổ đỡ');
  rod('Trục xuyên lõi trống',[-.527,CY,CZ],[.574,CY,CZ],.019,'steel',16);
  for(const x of [-.456,.456]){
    rod('Núm tra mỡ trên vỏ gối',[x,CY+.039,CZ],[x,CY+.063,CZ],.0055,'blackOxide',9);
    bolt('Đầu núm tra dầu',[x,CY+.057,CZ],[x,CY+.068,CZ],.008,'steel');
    box('Chân gối đồng của trống',[x,.773,CZ],[.093,.046,.149],'cast');
    rod('Vỏ gối trục chính',[x-.045,CY,CZ],[x+.045,CY,CZ],.043,'cast',16);
    rod('Vòng bạc trống',[x-.047,CY,CZ],[x+.047,CY,CZ],.029,'steel',16);
    for(const z of [CZ-.060,CZ+.061])bolt('Tán khóa chân gối trống',[x,.793,z],[x,.806,z],.009);
  }
  for(const x of [-.353,.353]){
    rod('Đĩa đầu trống bằng gỗ',[x-.025,CY,CZ],[x+.025,CY,CZ],.184,'woodDark',32);
    ring('Đai thép giữ đầu trống',[x+Math.sign(x)*.025,CY,CZ],.181,.009,'steel');
    rod('Moay-ơ đĩa gỗ',[x-.030,CY,CZ],[x+.031,CY,CZ],.047,'steel',16);
  }
  for(let row=0;row<12;row++){
    const a=row*PI/6;
    const slat=box('Nan dọc trên trống '+(row+1),cp(0,.179,a),[.756,.028,.091],['woodA','woodB','woodC'][row%3]);
    slat.rotation.x=a;
    const lp=[];
    for(let j=0;j<8;j++){
      const x=(j-3.5)*.089 + (row%2?.014:-.010);
      const u=[];
      for(const [xx,rr,da] of [[-.024,.191,-.005],[-.021,.227,0],[-.011,.246,.016],[0,.252,.028],[.011,.247,.036],[.022,.226,.029],[.023,.191,.022]])u.push(cp(x+xx,rr,a+da));
      lp.push(u);
    }
    tubeBatch('Hàng răng dây thép '+(row+1),lp,.0028,row%3?'steel':'bright',6);
  }

  subgroup('05 Mui, cửa nạp và máng hứng');
  const min=-2.70,max=-.29;
  arcShell('Tôn cong bảo vệ nửa sau trống',-.418,.418,.277,min,max,'blue');
  for(const x of [-.376,-.360,.362,.378]){
    const a=(x<0?-1.183:-.94),P=cp(x,.278,a),Q=cp(x,.289,a);
    rod('Đinh tán đường ráp vỏ tôn',P,Q,.005,'blackOxide',8);
  }
  for(const [x,a,dx] of [[-.371,-1.191,.021],[.365,-.623,.030],[-.416,-2.383,.026],[.414,-.403,-.027]]){
    const q=cp(x,.280,a),e=cp(x+dx,.280,a+.016);
    rod('Mé sơn xước cục bộ trên nắp',q,e,.0011,'liveEdge',6);
  }
  for(const x of [-.425,.425]){
    const arc=[];for(let i=0;i<=28;i++)arc.push(cp(x,.278,min+(max-min)*i/28));
    tubeBatch('Gân mép cong chắn rơm',[arc],.012,'edge',8);
    bar('Tai đứng đỡ mui',[x,.784,-.252],cp(x,.278,-1.57),.030,.022,'enamel');
    bar('Táo liên kết miệng mui',[x,.850,.148],cp(x,.277,max),.030,.020,'enamel');
  }
  for(const a of [min+.05,-1.69,-.97,max-.02]){
    const aa=cp(-.43,.278,a),bb=cp(.43,.278,a);
    rod('Gân gấp mặt tôn',aa,bb,.009,'blue',10);
  }
  const ls=.422;
  sheet('Mặt dẫn bó lúa',[[ -ls,.830,.207],[-ls,.877,.444],[ls,.877,.444],[ls,.830,.207]],'woodC',false,.026);
  bar('Mép xoa nhẵn cửa nạp',[-.429,.867,.442],[.429,.867,.442],.026,.032,'woodA');
  for(const x of [-.408,.408]){
    bar('Nẹp giữ má cửa nạp',[x,.846,.219],[x,.883,.438],.026,.022,'enamel');
    bar('Giằng đỡ mép cửa nạp',[x,.818,.266],[x,.841,.408],.033,.032,'enamel');
  }
  // The wide back of the chute catches the falling grain; the narrower open lip leaves room to tread.
  const ty=z=>.538-.149*(z+.248)/.616;
  const tr=[[-.415,ty(-.248),-.248],[-.400,ty(.125),.125],[-.235,ty(.368),.368],[.235,ty(.368),.368],[.400,ty(.125),.125],[.415,ty(-.248),-.248]];
  sheet('Lòng máng nghiêng hứng thóc',tr,'under',false,.014);
  for(const x of [-1,1]){
    sheet('Thành máng sau',[[x*.416,ty(-.248),-.248],[x*.400,ty(.125),.125],[x*.400,ty(.125)+.056,.125],[x*.416,ty(-.248)+.056,-.248]],'blue',x>0,.009,[x,0,0]);
    sheet('Thành máng vuốt về cửa thoát',[[x*.399,ty(.125),.125],[x*.235,ty(.368),.368],[x*.235,ty(.368)+.056,.368],[x*.399,ty(.125)+.056,.125]],'blue',x>0,.009,[x,0,0]);
    rod('Mép thành chống chảy thóc',[x*.416,ty(-.248)+.056,-.248],[x*.399,ty(.125)+.056,.125],.0046,'enamel',8);
    rod('Mép trên mũi máng',[x*.399,ty(.125)+.056,.125],[x*.235,ty(.368)+.056,.368],.0046,'enamel',8);
    bar('Góc treo máng vào chân khung',[x*.454,.570,.264],[x*.300,ty(.278)+.022,.278],.024,.020,'enamel');
  }
  bar('Mép cuộn cửa thoát thóc',[-.237,ty(.369),.369],[.237,ty(.369),.369],.017,.020,'enamel');
  // A small demonstration scattering belongs to the inclined tray, not glued over mechanics.
  const cluster=[];
  for(let j=0;j<46;j++){
    const z=.192+.150*hash(j*7+5), x=(hash(j*7+2)-.5)*(.308-.18*(z-.192));
    const a=hash(j*7+1)*PI, heft=.0034+.0012*hash(j*7+9),w=.0014+.0003*hash(j*7+17);
    const ctr=[x,ty(z)+.00155,z], hp=[Math.cos(a)*heft,-Math.sin(a)*heft*.149/.616,Math.sin(a)*heft];
    const uu=[-Math.sin(a)*w,-Math.cos(a)*w*.149/.616,Math.cos(a)*w];
    const ax=t=>ctr.map((v,i)=>v+hp[i]*t), ringN=5, faces=cluster;
    const F=faces.length/3;faces.push(...ax(-1),...ax(1));
    for(let k=0;k<ringN;k++){
      const b=k*PI*2/ringN;
      faces.push(ctr[0]+uu[0]*Math.cos(b),ctr[1]+uu[1]*Math.cos(b)+w*.82*Math.sin(b),ctr[2]+uu[2]*Math.cos(b));
    }
  }
  const ix=[];
  for(let k=0;k<cluster.length/21;k++)for(let q=0;q<5;q++){
    const i=k*7,j=i+2+q,next=i+2+(q+1)%5;
    ix.push(i,j,next,i+1,next,j);
  }
  mesh('Hạt lúa sót trong máng — chi tiết rời',geom(cluster,ix),'grain');
  return root;
}
