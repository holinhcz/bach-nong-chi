// Metres, Y up, shafts point towards +X.
export function build(T,id,{basic=false}={}) {
  const cart = new T.Group();
  cart.name = id || 'xe-bo-keo';
  const wood = [0x9f6b43,0xac794e,0x8d603d,0xb48756,0x9e714b];
  const iron = 0x4b4840, ironWorn=0x6a695d, ironOxide=0x554338, rope = 0xb28b53, tar=0x503722, burnished=0x806247, pinWood=0x815937, edge=0x92643c;
  const materials = new Map();
  const v = a => new T.Vector3(...a);
  let part = cart;
  function group(name) {
    part = new T.Group(); part.name=name; cart.add(part);
  }
  function mesh(name,geo,color,pos) {
    if (!materials.has(color)) {
      const mat=basic ? new T.MeshBasicMaterial({color}) : new T.MeshStandardMaterial({color,roughness:.84,metalness:color===iron?.35:0});
      materials.set(color,mat);
    }
    const obj=new T.Mesh(geo,materials.get(color));
    obj.name=name; obj.position.copy(v(pos)); part.add(obj); return obj;
  }
  function bar(name,a,b,w,h,color,round=false,end=w) {
    const p=v(a), q=v(b), d=q.clone().sub(p);
    const geo=round ? new T.CylinderGeometry(end,w,d.length(),basic?10:16) : new T.BoxGeometry(w,d.length(),h);
    const obj=mesh(name,geo,color,p.lerp(q,.5).toArray());
    obj.quaternion.setFromUnitVectors(v([0,1,0]),d.normalize()); return obj;
  }
  function box(name,pos,size,col) {return mesh(name,new T.BoxGeometry(...size),col,pos);}
  function cord(name,points,r,col,radial=7){
    const path=new T.CatmullRomCurve3(points.map(v));
    return mesh(name,new T.TubeGeometry(path,Math.max(8,points.length*3),r,radial,false),col,[0,0,0]);
  }
  function formedBeam(name,points,col){
    const pp=points.map(p=>new T.Vector3(...p.slice(0,3))), n=basic?8:12;
    const coords=[],idx=[];
    for(let k=0;k<pp.length;k++){
      const t=pp[Math.min(k+1,pp.length-1)].clone().sub(pp[Math.max(k-1,0)]).normalize();
      const w=t.clone().cross(v([0,1,0])).normalize(), h=w.clone().cross(t).normalize();
      for(let j=0;j<n;j++){
        const a=j*2*Math.PI/n,p=pp[k].clone().addScaledVector(w,points[k][3]*Math.cos(a)).addScaledVector(h,points[k][4]*Math.sin(a));
        coords.push(...p.toArray());
        if(k>0){const b=k*n+j,c=k*n+(j+1)%n;idx.push(b-n,b,c-n,c-n,b,c);}
      }
    }
    for(let j=1;j<n-1;j++){let k=(pp.length-1)*n;idx.push(0,j,j+1,k,k+j+1,k+j);}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(coords,3));g.setIndex(idx);g.computeVertexNormals();
    return mesh(name,g,col,[0,0,0]);
  }
  group('Sàn ván');
  for(let i=0;i<9;i++){
    const z=(i-4)*.135;
    box('Ván sàn '+(i+1),[-1.03,1.005,z],[2.02,.06,.132],wood[i%5]);
    if(!basic) for(const x of [-1.89,-.20])
      bar('Chốt sàn',[x,1.033,z],[x,1.038,z],.012,0,0x62452e,true);
  }
  group('Khung gầm');
  for(const x of [-1.89,-1.08,-.20]) box('Đà ngang',[x,.928,0],[.115,.10,1.30],wood[2]);
  for(const s of [-1,1]){
    const z=s*.48;
    box('Dầm dọc',[-1.04,.824,z],[2.07,.112,.105],wood[0]);
    box('Gối trục',[-1.05,.735,z],[.25,.13,.16],wood[2]);
    for(const x of [-1.13,-.97]) box('Đai gối trục',[x,.75,z],[.026,.145,.168],iron);
  }
  bar('Trục xuyên hai moay-ơ',[-1.05,.66,-.95],[-1.05,.66,.95],.058,0,iron,true);
  for(const s of [-1,1]){
    group(s<0?'Bánh trái':'Bánh phải');
    const z=s*.80, cx=-1.05, cy=.66;
    // Extruded annular sectors form the individual timber felloes.
    function sector(name,inner,outer,a,b,depth,color,segments){
      const shape=new T.Shape();
      shape.moveTo(outer*Math.cos(a),outer*Math.sin(a));
      shape.absarc(0,0,outer,a,b,false);
      shape.lineTo(inner*Math.cos(b),inner*Math.sin(b));
      shape.absarc(0,0,inner,b,a,true); shape.closePath();
      return mesh(name,new T.ExtrudeGeometry(shape,{depth,bevelEnabled:false,curveSegments:segments}),color,[cx,cy,z-depth/2]);
    }
    for(let i=0;i<8;i++) sector('Đoạn vành gỗ',.551,.647,i*Math.PI/4+.002,(i+1)*Math.PI/4-.002,.09,wood[(i+s+5)%5],8);
    // Hot-shrunk iron tire, with a close-fitted forge seam and narrow pressed edge.
    const seam=s>0?Math.PI*.18:Math.PI*.31;
    sector('Đai sắt ôm vành gỗ',.643,.660,seam+.0017,seam+Math.PI*2-.0017,.103,iron,basic?27:48);
    sector('Mối hàn vát khép đai',.644,.6603,seam-.009,seam+.009,.101,ironOxide,3);
    for(const [t,span] of [[-.13,.060],[1.88,.080],[3.34,.056],[4.43,.050]]){
      const dir=(t+seam+Math.PI*2)%(2*Math.PI);
      const a=sector('Mép đai sắt mòn nhẹ',.6545,.6608,dir,dir+span,.0023,ironWorn,5);
      a.position.z=z+s*.0515;
    }
    for(let i=0;i<12;i++){
      const a=(i+.22)*Math.PI/6;
      const pt=r=>[cx+r*Math.cos(a),cy+r*Math.sin(a),z];
      // One tapered mortise shoulder sweeps through each spoke; no stacked cylinders.
      const inset=(r,offset,w,h)=>{const p=pt(r);p[2]+=s*offset;return [...p,w,h];};
      const spoke=formedBeam('Nan hoa gỗ liền mộng '+(i+1),[
        inset(.097,0,.025,.024),inset(.124,.002,.032,.028),inset(.164,.003,.033,.028),
        inset(.278,.002,.028,.024),inset(.433,-.002,.023,.021),inset(.533,-.002,.022,.020),
        inset(.548,0,.023,.021),inset(.555,0,.015,.016),inset(.606,0,.014,.015)
      ],wood[(i+1)%5]);
      spoke.userData.finishRole='wood';
    }
    const axial=(name,a,b,r,c,end=r)=>bar(name,[cx,cy,z+s*a],[cx,cy,z+s*b],r,0,c,true,end);
    axial('Lõi gỗ bầu bánh',-.106,.127,.128,wood[2],.105);
    axial('Ống lót bầu',-.110,-.097,.081,iron,.079);
    axial('Vòng chặn bạc lót',.114,.140,.074,iron,.069);
    for(const t of [-.082,.086])axial('Đai bầu',t,t+.021,t<0?.13:.114,iron);
    axial('Chụp trục',.127,.157,.062,iron,.05);
    const zz=z+s*.170;
    bar('Chốt chẻ chống tuột trục',[cx-.029,cy-.032,zz],[cx+.033,cy+.051,zz],.008,0,burnished,true,.008);
    for(let j=0;j<8;j++){
      const a=j*Math.PI/4+.036, xx=cx+.612*Math.cos(a), yy=cy+.612*Math.sin(a);
      bar('Đinh tán ghép vành',[xx,yy,z+s*.043],[xx,yy,z+s*.049],.011,0,burnished,true,.010);
    }
  }
  group('Càng kéo và ách thắng bò');
  for(const s of [-1,1]){
    formedBeam('Càng gỗ liền từ gầm lên ách',[
      [-1.36,.803,s*.476,.062,.057],[-.93,.813,s*.483,.070,.062],
      [-.50,.839,s*.490,.064,.058],[.02,.855,s*.469,.062,.052],
      [.61,.894,s*.426,.058,.047],[1.16,.953,s*.389,.054,.041],
      [1.69,1.016,s*.357,.049,.038],[2.06,1.101,s*.344,.045,.034],
      [2.17,1.119,s*.343,.027,.026]
    ],wood[1]);
    // Overlapping bottom draw shaft and three underbody iron saddle fasteners.
    for(const [x,y,z] of [[-1.11,.818,.480],[-.72,.827,.486],[-.28,.847,.481]]){
      box('Bản mã dưới chân càng',[x,y-.067,s*z],[.097,.016,.198],iron);
      box('Bản nẹp gỗ chân càng',[x,y+.071,s*z],[.089,.027,.185],wood[2]);
      for(const dz of [-.079,.079]){
        bar('Bu lông xuyên dầm',[x,y-.076,s*z+dz],[x,y+.089,s*z+dz],.008,0,iron,true);
        bar('Ê-cu dẹt dưới càng',[x,y-.091,s*z+dz],[x,y-.080,s*z+dz],.019,0,iron,true);
      }
    }
    // Lashing rides over wood saddle and wraps under the shaft on each tip.
    box('Gối đầu càng chạm ách',[2.041,1.155,s*.345],[.132,.075,.123],pinWood);
    for(let j=0;j<4;j++){
      const zz=s*.345+(j-1.5)*.014;
      cord('Vòng dây da giữ ách',[[1.98,1.218,zz],[1.958,1.180,zz+.007],[1.993,1.081,zz+.010],[2.047,1.044,zz+.012],[2.102,1.077,zz],[2.129,1.183,zz-.009],[2.092,1.217,zz-.011],[1.98,1.218,zz]],.009,j%2?rope:burnished);
    }
    cord('Nút gút và đuôi dây',[ [2.057,1.212,s*.319],[2.034,1.243,s*.296],[2.068,1.252,s*.268],[2.094,1.223,s*.281],[2.032,1.215,s*.291],[1.994,1.154,s*.300],[1.964,1.127,s*.277] ],.010,rope);
  }
  formedBeam('Ách gỗ khoét ôm cổ bò',[
    [2.044,1.168,-.58,.028,.026],[2.044,1.175,-.46,.056,.040],[2.043,1.175,-.365,.065,.045],
    [2.042,1.196,-.284,.060,.043],[2.041,1.258,-.200,.056,.042],[2.04,1.310,-.100,.065,.045],
    [2.04,1.326,0,.068,.047],[2.04,1.31,.100,.065,.045],[2.041,1.258,.200,.056,.042],
    [2.042,1.196,.284,.060,.043],[2.043,1.175,.365,.065,.045],[2.044,1.175,.46,.056,.040],[2.044,1.168,.58,.028,.026]
  ],wood[2]);
  for(const s of [-1,1]){
    formedBeam('Cọc cổ giữ ách',[
      [2.044,1.288,s*.202,.024,.022],[2.040,1.231,s*.204,.030,.028],
      [2.044,1.122,s*.208,.023,.022],[2.054,1.027,s*.229,.022,.023],[2.067,.975,s*.250,.014,.016]
    ],pinWood);
    bar('Nêm chốt cọc cổ',[1.997,1.286,s*.205],[2.079,1.286,s*.205],.013,0,edge,true,.009);
  }
  group('Thành chắn thấp');
  for(const s of [-1,1]){
    const z=s*.604;
    for(const x of [-1.94,-1.08,-.12]){
      box('Cọc thành',[x,1.18,z],[.059,.49,.055],wood[2]);
      box('Đai chân cọc',[x,1.04,z],[.064,.034,.060],iron);
    }
    for(const y of [1.19,1.37]) box('Nẹp thành',[-1.03,y,z-s*.036],[2.02,.072,.033],wood[1]);
  }
  for(const y of [1.19,1.37]) box('Nẹp đuôi',[-1.97,y,0],[.038,.072,1.20],wood[0]);
  for(const k of [-1,1]){
    for(const x of [-1.90,-1.10,-.146]){
      for(const y of [1.19,1.37]){
        bar('Chốt gỗ xuyên mộng vách',[x,y,k*.626],[x,y,k*.636],.011,0,pinWood,true,.008);
      }
    }
    bar('Giằng thùng dưới sàn',[-1.97,.916,k*.52],[-1.47,.903,k*.286],.046,.044,wood[2]);
  }
  return cart;
}
