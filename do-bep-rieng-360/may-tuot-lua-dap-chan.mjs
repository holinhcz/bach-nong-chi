// Máy tuốt lúa đạp chân. Metres, Y up; operator and hold-on opening faces +Z; grain falls through the open frame.
// Catalog version: tuot-lua-2.
export function build(T,id,{basic=false}={}) {
  const root=new T.Group();root.name=id||'may-tuot-lua-dap-chan';root.userData.applyRiceFinish=true;
  const mats={};
  const palette={
    enamel:[0x547b77,.63,.12,'paint'], edge:[0x405b57,.72,.15,'paint'], wear:[0x7b8175,.78,.13,'metal'],
    steel:[0x81817a,.62,.35,'metal'], bright:[0xc1bdb0,.46,.35,'metal'],
    cast:[0x494c47,.67,.30,'metal'], grease:[0x3c4038,.68,.16,'metal'],
    blue:[0x628782,.56,.13,'paint'], under:[0x8c8a81,.61,.25,'metal'],
    blackOxide:[0x6b6253,.87,.11,'metal'], liveEdge:[0x7d8b7d,.82,.12,'metal'], woodA:[0x866a4e,.84,0,'wood'], woodB:[0x816649,.90,0,'wood'], woodC:[0x907253,.86,0,'wood'],
    woodDark:[0x686052,.89,0,'wood'], rubber:[0x4d4640,.89,0,'rubber'], grain:[0xc5a96b,.95,0,'straw']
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
  // Only the outer part is a footboard. Leave the fall zone under the
  // throat unobstructed instead of filling the two treadle arms with wood.
  bar('Xà dưới gót bàn đạp',[ -.257,.162,.279],[.257,.162,.279],.034,.026,'edge');
  for(let j=0;j<2;j++){
    const z=.299+j*.132;
    const m=box('Ván bàn đạp '+(j+1),[0,.180+.031*z,z],[.499,.028,.125],['woodA','woodC','woodB'][j%3]);
    m.rotation.x=-.031;
    for(const x of [-.218,.218])bolt('Vít dẹt bàn đạp',[x,.191+.031*z,z],[x,.199+.031*z,z],.007,'steel');
  }
  // A worn toe strip is on the moving treadle, above the open floor, separate from the short deflectors.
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
  // One removable sheet casing over both pulley and flywheel. The open lower lip
  // is behind the visible lower linkage; nothing crosses the swept drive plane.
  const profile=[[-.263,.242],[-.312,.283],[-.329,.435],[-.317,.596],[-.235,.792],
    [-.177,.869],[-.100,.909],[.016,.902],[.066,.852],[.144,.614],[.182,.498],
    [.170,.345],[.125,.255],[.087,.242]];
  const driveFace=new T.Shape();
  for(let i=0;i<profile.length;i++){
    const [z,y]=profile[i];
    if(i===0)driveFace.moveTo(-z,y);else driveFace.lineTo(-z,y);
  }
  driveFace.closePath();
  const plate=mesh('Tấm ốp tháo lắp che dây và bánh đà',new T.ExtrudeGeometry(driveFace,{depth:.005,bevelEnabled:false}),'blue',[.744,0,0]);
  plate.rotation.y=PI/2;
  const rim=[];
  for(let i=0;i<profile.length;i++){
    const [z,y]=profile[i];rim.push([.750,y,z]);
    if(i===profile.length-1)continue;
    const [z2,y2]=profile[i+1];
    sheet('Thành tôn gấp của ốp truyền động',[[.748,y,z],[.748,y2,z2],[.48,y2,z2],[.48,y,z]],'enamel',false,.003,[0,0,1]);
  }
  rim.push(rim[0]);tubeBatch('Mép cuốn tấm ốp truyền động',[rim],.003,'edge',7);
  for(const [y,z,sy,sz] of [[.785,-.195,.785,-.244],[.674,.102,.68,.208],[.330,-.257,.335,-.296]]){
    bar('Tai ốp bắt vào khung',[.466,sy,sz],[.481,y,z],.027,.023,'edge');
    rod('Thanh cữ giữ ốp',[.479,y,z],[.745,y,z],.008,'edge',10);
    bolt('Đầu vít tháo tấm ốp',[.746,y,z],[.755,y,z],.009,'steel');
  }
  // Folded service plate and pressed ribs read at close range without exposing moving parts.
  const access=[[.756,.303,-.214],[.756,.303,.043],[.756,.331,.083],
    [.756,.538,.111],[.756,.599,.074],[.756,.607,-.176],[.756,.556,-.252],[.756,.352,-.252]];
  sheet('Cửa kiểm tra mặt hông, tôn gấp',access,'enamel',true,.003,[-1,0,0]);
  const seal=access.map(v=>[v[0]-.001,v[1],v[2]]);seal.push(seal[0]);
  tubeBatch('Chỉ gấp quanh cửa kiểm tra',[seal],.002,'edge',7);
  for(const [y,z] of [[.336,-.217],[.336,.048],[.565,-.210],[.557,.072]]){
    bolt('Vít giữ cửa kiểm tra',[.755,y,z],[.762,y,z],.0055,'bright');
  }
  for(const [y,z0,z1] of [[.391,-.211,.050],[.424,-.217,.055]]){
    const path=[[.756,y,z0],[.761,y,z0+.022],[.761,y,z1-.022],[.756,y,z1]];
    tubeBatch('Gân dập cạn trên cửa',[path],.0034,'enamel',7);
  }
  for(const [a,b] of [[[-.247,.287],[-.231,.282]],[[-.223,.280],[-.222,.278]],[[.110,.280],[.124,.304]]]){
    rod('Vết mòn sát mép ốp',[.750,a[1],a[0]],[.750,b[1],b[0]],.00075,'bright',6);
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
    const slat=box('Nan dọc trên trống '+(row+1),cp(0,.179,a),[.756,.026,.072],['woodA','woodB','woodA','woodC'][row%4]);
    slat.rotation.x=a;
    const lp=[];
    for(let j=0;j<8;j++){
      const x=(j-3.5)*.089 + (row%2?.014:-.010);
      const u=[];
      for(const [xx,rr,da] of [[-.024,.191,-.005],[-.021,.227,0],[-.011,.246,.016],[0,.252,.028],[.011,.247,.036],[.022,.226,.029],[.023,.191,.022]])u.push(cp(x+xx,rr,a+da));
      lp.push(u);
    }
    tubeBatch('Hàng răng dây thép '+(row+1),lp,.0036,row%4===0?'steel':'bright',8);
  }

  subgroup('05 Mui cong, cửa giữ bó, đường rơi thông xuống đất');
  const min=-2.78,max=.60,rad=.286;
  arcShell('Mui tôn ôm trống từ trên ra sau',-.424,.424,rad,min,max,'blue');
  for(const x of [-.426,.426]){
    const edge=[];for(let i=0;i<=32;i++)edge.push(cp(x,rad,min+(max-min)*i/32));
    tubeBatch('Mép tôn bẻ gân quanh mui',[edge],.004,'edge',8);
    const sign=Math.sign(x);
    const panel=new T.Shape();
    panel.moveTo(rad*Math.sin(min),rad*Math.cos(min));
    for(let j=1;j<=46;j++){
      const a=min+(2.84-min)*j/46;
      panel.lineTo(rad*Math.sin(a),rad*Math.cos(a));
    }
    for(let j=46;j>=0;j--){
      const a=min+(2.84-min)*j/46;
      const inn=.058+(.171*Math.min(1,Math.max(0,(a-.48)/.59)));
      panel.lineTo(inn*Math.sin(a),inn*Math.cos(a));
    }
    panel.closePath();
    const side=mesh('Má tôn dập một mảnh hai đầu trống',new T.ExtrudeGeometry(panel,{depth:.004,bevelEnabled:false}),'enamel',[x-.002,CY,CZ]);
    side.rotation.y=-PI/2;
    bar('Tai giữ má trước',[x,.833,.231],[x,.704,.169],.019,.024,'edge');
    bar('Tai giữ mui sau',[x,.785,-.279],[x,.850,-.352],.024,.024,'edge');
    for(const a of [-2.13,-1.47,-.76,-.05,.48]){
      rod('Đinh tán sát mí tôn',cp(x-sign*.020,rad,a),cp(x-sign*.020,rad+.004,a),.0035,'steel',8);
    }
  }
  for(const a of [min+.035,-1.47,max-.018]){
    rod('Gân dập trên mui',cp(-.427,rad+.001,a),cp(.427,rad+.001,a),.0045,'enamel',10);
  }
  const fr=cp(0,rad,max);
  rod('Mép cuốn cửa giữ bó',[-.427,fr[1],fr[2]],[.427,fr[1],fr[2]],.006,'edge',12);
  for(const [x,a,dx] of [[-.389,.589,.019],[.268,.595,.015],[.407,-.625,.008],[-.410,-2.71,.015]]){
    rod('Sơn mòn ở mí do cọ',cp(x,rad+.002,a),cp(x+dx,rad+.002,a+.015),.0009,'bright',6);
  }
  const ls=.413;
  sheet('Tựa bó lúa bằng tôn gập',[[ -ls,.801,.199],[-ls,.813,.310],[ls,.813,.310],[ls,.801,.199]],'under',false,.005);
  bar('Gờ cuốn tựa bó lúa',[-.417,.815,.310],[.417,.815,.310],.014,.016,'enamel');
  for(const x of [-.380,.380]){
    bar('Tai tam giác bắt tựa vào xà',[x,.766,.220],[x,.811,.290],.025,.026,'edge');
    bolt('Tán tựa bó lúa',[x,.811,.286],[x,.821,.286],.006,'steel');
  }
  sheet('Yếm ngắn dưới cửa, ngả vào trong',[
    [-.414,.793,.233],[.414,.793,.233],[.414,.688,.193],[-.414,.688,.193]
  ],'enamel',true,.004,[0,0,1]);
  bar('Mép gấp yếm cửa',[-.415,.688,.193],[.415,.688,.193],.009,.014,'edge');
  // Short rear apron, pitched toward the interior, leaves the whole floor open.
  // Use a separate ground sheet when placing this prop in the field.
  sheet('Yếm chặn thóc phía sau, đáy để hở',[
    [-.415,.639,-.298],[.415,.639,-.298],[.413,.403,-.244],[-.413,.403,-.244]
  ],'blue',true,.005,[0,0,-1]);
  bar('Mép gấp chân yếm sau',[-.416,.403,-.244],[.416,.403,-.244],.014,.016,'enamel');
  for(const x of [-.399,.399]){
    bar('Tai hàn lắp yếm sau',[x,.411,-.245],[x<0?-.465:.465,.360,-.316],.023,.024,'edge');
  }
  return root;
}
