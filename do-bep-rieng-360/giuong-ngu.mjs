// Giường đôi gỗ phòng ngủ Nam Bộ; mét, Y-up; đầu giường ở -Z.
export function build(T,id,{basic=false,light=false}={}) {
  const root=new T.Group();root.name=id||'giuong-ngu';
  const PI=Math.PI;
  const cfg={
    oak:[0xa4693a,.79,'wood'], honey:[0xba7f4c,.81,'wood'], dark:[0x815331,.86,'wood'],
    edge:[0xc09058,.84,'wood'], inset:[0x9d6a45,.82,'wood'], repair:[0x674f38,.87,'wood'],
    cotton:[0xdbceae,.96,'cloth'], mattress:[0xc4b8a3,.96,'cloth'], seam:[0xb1a286,.93,'cloth'],
    indigo:[0x55766f,.96,'cloth'], stripe:[0xa7b2a0,.97,'cloth'], fold:[0x4b665f,.97,'cloth'], brass:[0x7a6e5b,.79,'metal']
  };
  const materials={},textures={};
  function hash(n){n=Math.imul((n+911)^((n+61)>>>13),0x45d9f3b);return ((n^(n>>>15))>>>0)/4294967295;}
  function textile(type){
    if(textures[type])return textures[type];
    const N=128,raw=new Uint8Array(4*N*N),wood=type==='wood';
    for(let y=0;y<N;y++)for(let x=0;x<N;x++){
      const u=x/N,v=y/N, vv=v+.024*Math.sin(u*2*PI+.65)+.008*Math.cos(2*PI*(2*u+v*.6));
      let h;
      if(wood){
        const strata=Math.sin(2*PI*(vv*22.0))*.46+Math.sin(2*PI*(vv*43.0+u*.42))*.23+Math.sin(vv*17)*.34;
        const darkline=Math.pow(Math.max(0,Math.sin(2*PI*(vv*31+.23*Math.sin(u*4*PI)))),9);
        h=.901+.075*strata-.047*darkline+.036*(hash(y*N+x)-.5);
      }else h=.942+.045*(hash(y*N+x)-.5)+.013*Math.cos(x*2*PI/4)+.012*Math.cos(y*2*PI/4);
      const c=Math.round(Math.max(0.5,Math.min(1,h))*255),i=(x+y*N)*4;raw[i]=raw[i+1]=raw[i+2]=c;raw[i+3]=255;
    }
    const tex=new T.DataTexture(raw,N,N,T.RGBAFormat,T.UnsignedByteType);
    tex.name=wood?'Thớ gỗ xẻ dọc':'Vải sợi dệt mịn';tex.colorSpace=T.SRGBColorSpace;tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.needsUpdate=true;
    return textures[type]=tex;
  }
  function mat(key){
    if(materials[key])return materials[key];
    const [color,roughness,type]=cfg[key], map=type==='metal'?null:textile(type);
    const m=basic?new T.MeshBasicMaterial({color,map}):new T.MeshStandardMaterial({color,map,roughness,metalness:type==='metal'?.3:0});
    m.name=key;m.userData.finishRole=type;m.userData.finishKeepUV=true;
    return materials[key]=m;
  }
  let group=root;
  function use(n){group=new T.Group();group.name=n;root.add(group);return group;}
  function mesh(n,g,p,key){
    const o=new T.Mesh(g,mat(key));o.name=n;o.position.set(...p);o.userData.finishRole=cfg[key][2];o.userData.finishKeepUV=true;group.add(o);return o;
  }
  function geometry(p,i,uv){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(i);g.computeVertexNormals();return g;
  }
  function rim(W,D,r,seg){
    const p=[];
    for(let j=0;j<4;j++){
      const a0=j*PI/2,cx=(j===0||j===3?1:-1)*(W/2-r),cz=(j===0||j===1?1:-1)*(D/2-r);
      for(let i=0;i<=seg;i++){const a=a0+i*PI/(2*seg);p.push([cx+r*Math.cos(a),cz+r*Math.sin(a)]);}
    }
    return p;
  }
  function block(n,ctr,size,key,r=.006,axis=2,soft=0){
    const [w,h,d]=size,be=Math.min(r,h*.36,w*.24,d*.24),seg=light?3:5,corner=Math.max(be,soft>0?r:be);
    const pp=[],ii=[],uv=[],caps=soft>0?6:0;
    const add=(x,y,z)=>{pp.push(x,y,z);if(axis===0)uv.push(.47+x/.18,.38+z/.095+y/.094);else if(axis===1)uv.push(.39+y/.18,.47+x/.095+z/.091);else uv.push(.47+z/.19,.39+x/.095+y/.094);};
    const levels=soft>0?
      [[-h/2,be*.82],[-h/2+be*.24,be*.42],[-h/2+be*.76,be*.13],[0,0],[h/2-be*.70,be*.09],[h/2-be*.22,be*.31],[h/2,be*.74]]:
      [[-h/2,be*.80],[-h/2+be*.24,be*.44],[-h/2+be*.69,be*.13],[-h/2+be*.93,0],[h/2-be*.92,0],[h/2-be*.65,be*.13],[h/2-be*.23,be*.45],[h/2,be*.81]];
    const top=(x,z,k)=>soft*Math.pow(Math.max(0,1-k*k),.48)*(1+.13*Math.sin(x*27+z*9))+.0024*(soft>0?Math.sin(x*12+z*8)*k*k:0);
    let L=0;
    for(let j=0;j<levels.length;j++){
      const [yy,a]=levels[j], rr=Math.max(.001,corner-a*.68);
      const q=rim(w-2*a,d-2*a,rr,seg);L=q.length;
      for(let k=0;k<L;k++){
        const [x,z]=q[k],j0=j*L+k,k1=j*L+(k+1)%L;
        add(x,yy+(j>levels.length-3?top(x,z,1)*.7:0),z);
        if(j>0)ii.push(j0-L,j0,k1-L,k1-L,j0,k1);
      }
    }
    const bottom=pp.length/3;add(0,-h/2,0);
    for(let j=0;j<L;j++)ii.push(bottom,j,(j+1)%L);
    let prior=(levels.length-1)*L;
    const q=rim(w-2*levels.at(-1)[1],d-2*levels.at(-1)[1],Math.max(.001,corner-levels.at(-1)[1]*.68),seg);
    for(let g=1;g<=caps;g++){
      const next=pp.length/3,fac=1-g/(caps+1);
      for(const [x,z] of q)add(x*fac,h/2+top(x*fac,z*fac,fac),z*fac);
      for(let j=0;j<L;j++){const k=(j+1)%L;ii.push(prior+j,next+j,prior+k,prior+k,next+j,next+k);}
      prior=next;
    }
    const tip=pp.length/3;add(0,h/2+soft,0);
    for(let j=0;j<L;j++)ii.push(prior+j,tip,prior+(j+1)%L);
    return mesh(n,geometry(pp,ii,uv),ctr,key);
  }
  function pin(n,x,y,z,key,axis='x',q=.009,dep=.013){
    const g=new T.CylinderGeometry(q,q,dep,10);const o=mesh(n,g,[x,y,z],key);
    if(axis==='x')o.rotation.z=PI/2;else if(axis==='z')o.rotation.x=PI/2;
    return o;
  }
  function cord(n,qs,key,r,cyclic=true){
    const path=new T.CatmullRomCurve3(qs.map(q=>new T.Vector3(...q)),cyclic,'centripetal');
    const g=new T.TubeGeometry(path,light?42:72,r,light?5:7,cyclic);
    return mesh(n,g,[0,0,0],key);
  }
  function welt(n,c,w,d,r,yy,key,diam,wave=0){
    const ps=rim(w,d,r,4).map(([x,z])=>[x+c[0],yy+c[1]+wave*Math.sin(x*12+z*14),z+c[2]]);
    return cord(n,ps,key,diam);
  }
  function beam(n,a,b,w,h,key){
    const A=new T.Vector3(...a),B=new T.Vector3(...b),D=B.clone().sub(A);
    const o=block(n,A.lerp(B,.5).toArray(),[w,D.length(),h],key,.002,1);
    o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),D.normalize());return o;
  }

  use('01 Đầu giường — gỗ ghép mộng');
  for(const sign of [-1,1]){
    const x=sign*.744;
    block('Trụ liền đầu giường '+(sign<0?'trái':'phải'),[x,.458,-1.006],[.094,.916,.099],'oak',.009,1);
    block('Mũ gỗ bo mép đầu trụ',[x,.929,-1.006],[.107,.027,.109],'honey',.008,1);
    block('Nẹp chân trụ đỡ đầu giường',[x,.112,-1.005],[.098,.023,.104],'dark',.004,1);
    for(const y of [.343,.655,.825])pin('Chốt gỗ ngang xuyên mộng đầu giường',x+sign*.044,y,-1.007,'repair','x',.0065,.013);
  }
  block('Xà ngang dưới táp đầu',[0,.420,-1.014],[1.397,.102,.060],'oak',.009,0);
  block('Nẹp dưới ô gỗ đầu giường',[0,.577,-1.001],[1.398,.055,.057],'dark',.005,0);
  for(let j=0;j<3;j++){
    const xx=(j-1)*.437;
    block('Ván gỗ pano '+(j+1),[xx,.714,-1.015],[.422,.227,.026],j===1?'inset':'honey',.009,0);
    for(const k of [-1,1])block('Đường soi pano đứng',[xx+k*.181,.714,-.999],[.012,.166,.005],'dark',.002,1);
    for(const y of [.624,.803])block('Đường soi pano ngang',[xx,y,-.999],[.368,.011,.005],'edge',.002,0);
  }
  for(const x of [-.654,-.221,.221,.654])block('Đố đứng lia mộng pane',[x,.714,-1.005],[.027,.227,.045],'oak',.005,1);
  block('Xà chỏm đầu giường',[0,.849,-1.004],[1.405,.061,.071],'oak',.010,0);
  block('Gờ dọc vát tay trên đầu giường',[0,.884,-1.004],[1.410,.032,.085],'honey',.010,0);

  use('02 Thành giường, thang và đỡ giữa');
  for(const sign of [-1,1]){
    const x=sign*.744;
    block('Trụ chân cuối giường '+(sign<0?'trái':'phải'),[x,.231,1.001],[.094,.462,.092],'oak',.009,1);
    block('Mũ thấp cuối giường',[x,.469,1.001],[.101,.023,.100],'honey',.007,1);
    block('Thành dài có mộng tới hai trụ',[x,.344,-.002],[.059,.145,1.946],'oak',.007,2);
    block('Nẹp mép ngoài gỗ tì tay',[x+sign*.025,.413,-.003],[.023,.027,1.927],'honey',.008,2);
    block('Đường soi dưới thành dài',[x+sign*.026,.293,-.003],[.012,.014,1.927],'dark',.003,2);
    block('Thanh đỡ thang mặt trong',[sign*.696,.329,-.005],[.053,.046,1.882],'dark',.004,2);
    for(const z of [-.734,-.374,.02,.412,.743])pin('Đinh gỗ ghìm thanh đỡ vào thành',sign*.669,.329,z,'repair','x',.006,.013);
    for(const z of [-.990,.990]){
      for(const y of [.322,.382])pin('Nút gỗ bịt đầu vít mộng góc',x+sign*.046,y,z,'dark','x',.011,.012);
      beam('Thanh khóa tam giác dưới góc',[sign*.684,.301,z*.88],[sign*.573,.301,z*.976],.045,.041,'dark');
    }
  }
  block('Ván chân thấp cuối giường',[0,.357,1.009],[1.395,.157,.050],'oak',.009,0);
  block('Gờ trên ván chân cuối',[0,.441,1.009],[1.398,.032,.064],'honey',.007,0);
  block('Đà chính dưới nệm',[0,.322,-.001],[.069,.060,1.937],'dark',.006,2);
  block('Chân phụ đỡ đà giữa',[0,.151,.035],[.070,.302,.076],'dark',.006,1);
  block('Đế lót chân phụ',[0,.012,.035],[.075,.024,.081],'repair',.003,1);
  for(const z of [-.911,.909]){
    block('Bát gỗ giữ đầu đà giữa',[0,.313,z],[.151,.078,.113],'repair',.005,0);
    pin('Vít khóa bát giữa',0,.272,z,'brass','y',.009,.008);
  }
  for(let j=0;j<14;j++){
    const z=-.886+j*.136;
    block('Thang giường số '+(j+1),[0,.364,z],[1.447,.029,.098],['honey','edge','inset'][j%3],.004,0);
    if(j%3===1)for(const x of [-.695,.695])pin('Chốt thang xuống thanh gỗ',x,.349,z,'repair','y',.006,.009);
  }

  use('03 Đệm bọc vải và hai gối');
  block('Đệm bông bọc nệm may rời',[0,.453,-.001],[1.430,.157,1.923],'mattress',.052,2,.009);
  welt('Viền may dưới của đệm',[0,0,-.001],1.411,1.907,.045,.389,'seam',.0028);
  welt('Viền may trên của đệm',[0,0,-.001],1.413,1.906,.045,.519,'cotton',.0029);
  block('Tấm drap màu ngà ôm mép đệm',[0,.527,-.007],[1.421,.022,1.912],'cotton',.058,2,.008);
  for(const [x,z,rot,dx] of [[-.349,-.713,.059,.579],[.347,-.727,-.041,.577]]){
    const pillow=block('Gối bông mềm '+(x<0?'trái':'phải'),[x,.580,z],[dx,.089,.377],'cotton',.074,0,.031);
    pillow.rotation.y=rot;
    const stitch=welt('Đường chỉ chạy quanh áo gối',[0,0,0],dx-.012,.364,.069,0,'seam',.0021,.001);
    stitch.position.set(x,.577,z);stitch.rotation.y=rot;
  }
  use('04 Mền cotton gấp phía chân giường');
  // Double-layer profile creates a soft fold, kept away from the footboard and below-side rails.
  const qX=.719,zA=.344,zB=.923,NX=light?28:44,NZ=light?21:34,P=[],I=[],UV=[];
  const relief=(x,z)=>{
    const e=Math.max(0,(Math.abs(x)-.676)/.045), s=(z-zA)/(zB-zA);
    const crease=(.009*Math.exp(-Math.pow((z-.433+.02*Math.sin(x*8))/.059,2))-.004*Math.exp(-Math.pow((z-.475+.02*Math.sin(x*8))/.018,2)));
    const little=Math.sin(x*17+z*11)*.0026+Math.sin(x*41+z*19)*.00115;
    return .557+crease+little-.033*Math.pow(e,.89)-.011*Math.pow(s,12);
  };
  for(let k=0;k<2;k++)for(let j=0;j<=NZ;j++)for(let i=0;i<=NX;i++){
    const x=(i/NX*2-1)*qX,z=zA+(zB-zA)*j/NZ+.007*Math.sin(x*5)*(1-j/NZ);
    P.push(x,relief(x,z)-k*.012,z);UV.push(x*2.4,z*2.4);
  }
  const L=(NX+1)*(NZ+1),kk=(u,v)=>v*(NX+1)+u;
  for(let j=0;j<NZ;j++)for(let i=0;i<NX;i++){
    const a=kk(i,j),b=kk(i+1,j),c=kk(i,j+1),d=kk(i+1,j+1);
    I.push(a,c,b,b,c,d,L+a,L+b,L+c,L+b,L+d,L+c);
  }
  const hem=[];
  for(let i=0;i<=NX;i++)hem.push(kk(i,0));for(let j=1;j<=NZ;j++)hem.push(kk(NX,j));
  for(let i=NX-1;i>=0;i--)hem.push(kk(i,NZ));for(let j=NZ-1;j>0;j--)hem.push(kk(0,j));
  for(let n=0;n<hem.length;n++){const a=hem[n],b=hem[(n+1)%hem.length];I.push(a,b,a+L,b,b+L,a+L);}
  mesh('Tấm mền chần gấp vải xanh',geometry(P,I,UV),[0,0,0],'indigo');
  const smoothHem=hem.filter((q,j)=>j%2===0).map(q=>[P[q*3],P[q*3+1]-.001,P[q*3+2]]);
  cord('Viền chỉ quanh mền',smoothHem,'fold',.0034);
  for(const [z,w] of [[.800,.010],[.823,.008],[.847,.0034]]){
    const p=[],ix=[],uv=[];
    for(let i=0;i<=34;i++){
      const x=(i/34*2-1)*.714;
      for(const s of [-1,1]){const zz=z+s*w/2;p.push(x,relief(x,zz)+.0016,zz);uv.push(x*2.4,zz*2.4);}
      if(i){let a=i*2-2;ix.push(a,a+1,a+2,a+1,a+3,a+2);}
    }
    mesh('Sọc vải dệt trên mền',geometry(p,ix,uv),[0,0,0],'stripe');
  }
  return root;
}