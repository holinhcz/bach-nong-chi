// Metres, Y up, shafts point towards +X.
export function build(T,id,{basic=false}={}) {
  const cart = new T.Group();
  cart.name = id || 'xe-bo-keo';
  const wood = [0xa96c3e,0xb9804e,0x97603a,0xc18b55,0xb07847];
  const iron = 0x44403a, rope = 0xd4ad73;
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
      mesh(name,new T.ExtrudeGeometry(shape,{depth,bevelEnabled:false,curveSegments:segments}),color,[cx,cy,z-depth/2]);
    }
    for(let i=0;i<8;i++) sector('Đoạn vành gỗ',.551,.647,i*Math.PI/4+.002,(i+1)*Math.PI/4-.002,.09,wood[i%5],6);
    sector('Vành sắt',.645,.66,0,Math.PI*2,.099,iron,basic?24:40);
    for(let i=0;i<12;i++){
      const a=i*Math.PI/6;
      const pt=r=>[cx+r*Math.cos(a),cy+r*Math.sin(a),z];
      bar('Nan hoa '+(i+1),pt(.09),pt(.568),.031,0,wood[(i+1)%5],true,.023);
    }
    const axial=(name,a,b,r,c,end=r)=>bar(name,[cx,cy,z+s*a],[cx,cy,z+s*b],r,0,c,true,end);
    axial('Bầu gỗ',-.106,.127,.128,wood[2],.105);
    for(const t of [-.082,.086])axial('Đai bầu',t,t+.021,t<0?.13:.114,iron);
    axial('Chụp trục',.127,.157,.062,iron,.05);
  }
  group('Càng kéo và thanh nối');
  for(const s of [-1,1]){
    const p=[-.82,.827,s*.47], q=[2.07,1.03,s*.35];
    bar('Càng gỗ',p,q,.061,0,wood[1],true,.041);
    for(const t of [.21,.24,.965,.975,.985]){
      const at=u=>v(p).lerp(v(q),u).toArray();
      const radius=.065-.02*t;
      bar('Vòng buộc',at(t),at(t+.007),radius,0,t>.9?rope:iron,true);
    }
  }
  bar('Thanh ngang đầu càng',[2,1.083,-.57],[2,1.083,.57],.045,0,wood[2],true);
  for(const s of [-1,1]) for(let i=-1;i<=1;i++){
    const tie=mesh('Lạt siết thanh nối',new T.TorusGeometry(.071,.009,6,16),rope,[2,1.058,s*.35+i*.018]);
    tie.rotation.z=s*.45;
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
  return cart;
}
