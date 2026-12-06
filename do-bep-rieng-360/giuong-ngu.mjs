// Giường đôi gỗ phòng ngủ Nam Bộ; mét, Y-up; đầu giường ở -Z.
export function build(T,id,{basic=false,light=false}={}) {
  const root=new T.Group();root.name=id||'giuong-ngu';
  const PI=Math.PI;
  const cfg={
    oak:[0xa67449,.72,'wood'], honey:[0xb58251,.68,'wood'], dark:[0x845d41,.77,'wood'],
    edge:[0xba8857,.71,'wood'], inset:[0xa27653,.75,'wood'], repair:[0x705239,.80,'wood'],
    cotton:[0xd9cbae,.96,'linen'], mattress:[0xc6b8a3,.91,'tick'], seam:[0xa89678,.87,'linen'],
    indigo:[0x5c7a73,.96,'linen'], stripe:[0xa7b2a0,.96,'linen'], fold:[0x4f6962,.98,'linen'], brass:[0x7a6e5b,.79,'metal']
  };
  const materials={},textures={};
  const mix=(a,b,x)=>a+(b-a)*x,clip=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),smooth=x=>x*x*(3-2*x);
  function hash(n){n=Math.imul((n+911)^((n+61)>>>13),0x45d9f3b);return ((n^(n>>>15))>>>0)/4294967295;}
  function noise(u,v,nu,nv,seed){
    const x=Math.floor(u*nu),y=Math.floor(v*nv),dx=smooth(u*nu-x),dy=smooth(v*nv-y);
    const cell=(i,j)=>hash(((i%nu+nu)%nu)+nu*((j%nv+nv)%nv)+seed);
    return mix(mix(cell(x,y),cell(x+1,y),dx),mix(cell(x,y+1),cell(x+1,y+1),dx),dy);
  }
  function field(type,u,v){
    if(type==='wood'){
      const knot=.023*Math.sin(2*PI*u)+.008*Math.sin(2*PI*(2*u+.11));
      const q=v+knot+.042*(noise(u,v,3,5,347)-.5),sap=noise(u,q,4,16,9281),broad=noise(u,q,2,6,6270);
      const fine=noise(u,q,7,79,5344),pores=Math.pow(Math.max(0,noise(u,q,54,126,4117)-.46),3)*6.4;
      const strata=.52*broad+.31*sap+.18*fine-.085*pores;
      return [.70+.26*strata,.24*(sap-.5)+.17*(fine-.50)-.24*pores,.86-.16*strata];
    }
    if(type==='end'){
      const x=u-.53,y=v-.46;
      const r=Math.hypot(x+.10*Math.sin(y*5),y*.82)+.012*Math.sin(4*PI*(x+y));
      const growth=Math.sin((34*r+2.1*noise(u,v,6,8,415))*2*PI)*.50+Math.sin(2*PI*(26*r))*0.22;
      const radial=Math.atan2(y,x),checks=Math.pow(Math.max(0,Math.cos(radial*9+.85*r)),30)*clip((r-.18)*4)*.16;
      return [.84+.068*growth-checks+.035*(noise(u,v,43,49,380)-.5),.35*growth-checks,.82];
    }
    const N=type==='tick'?32:36,X=u*N,Y=v*N,ux=X-Math.floor(X), vy=Y-Math.floor(Y);
    const a=Math.pow(Math.max(0,Math.cos(2*PI*ux)),.46),b=Math.pow(Math.max(0,Math.cos(2*PI*vy)),.46);
    const w=((Math.floor(X)+Math.floor(Y))%2+2)%2, f=.54*(w?a*.62+b:a+b*.62), fleck=noise(u,v,86,87,6249);
    const low=(noise(u,v,8,8,414)-.5),woven=.901+.067*f+.014*low+.022*(fleck-.5);
    return [woven,.089*f+.018*low+.033*fleck,.94-.045*f+.012*low];
  }
  function texOf(type){
    if(textures[type])return textures[type];
    const N=type==='wood'?256:128,col=new Uint8Array(N*N*4),nor=new Uint8Array(N*N*4),rug=new Uint8Array(N*N*4);
    const p=1/N,g=type==='wood'?.70:type==='end'?.62:.79;
    const as=u=>Math.round(clip(u)*255);
    for(let j=0;j<N;j++)for(let i=0;i<N;i++){
      const u=i/N,v=j/N,Q=(j*N+i)*4,[c,h,r]=field(type,u,v);
      const dx=(field(type,u+p,v)[1]-field(type,u-p,v)[1])*g,dy=(field(type,u,v+p)[1]-field(type,u,v-p)[1])*g,n=Math.hypot(dx,dy,1);
      col[Q]=as(c*(1+(type==='wood'?.032:0)));col[Q+1]=as(c);col[Q+2]=as(c*(type==='wood'?.965:1));col[Q+3]=255;
      nor[Q]=as(.5-dx/2/n);nor[Q+1]=as(.5-dy/2/n);nor[Q+2]=as(.5+.5/n);nor[Q+3]=255;
      rug[Q]=255;rug[Q+1]=as(r);rug[Q+2]=0;rug[Q+3]=255;
    }
    const tex=(array,name,color=false)=>{
      const t=new T.DataTexture(array,N,N,T.RGBAFormat,T.UnsignedByteType);if(color)t.colorSpace=T.SRGBColorSpace;
      t.name=name;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;t.needsUpdate=true;return t;
    };
    return textures[type]=[tex(col,type+' albedo',true),tex(nor,type+' tangent normal'),tex(rug,type+' roughness')];
  }
  function mat(key,end=false){
    const kn=key+(end?'_end':'');
    if(materials[kn])return materials[kn];
    const [color,roughness,type]=cfg[key];const k=end?'end':type,[map,normalMap,roughnessMap]=type==='metal'?[null,null,null]:texOf(k);
    const m=basic?new T.MeshBasicMaterial({color,map}):new T.MeshStandardMaterial({color,map,normalMap,normalScale:new T.Vector2(type==='wood'?.49:.27,type==='wood'?.49:.27),roughnessMap,metalnessMap:roughnessMap,roughness:type==='metal'?roughness:Math.min(1,roughness+.14),metalness:type==='metal'?.27:0});
    m.name=kn;m.userData.finishRole=type==='wood'?'wood':type==='metal'?'metal':'cloth';m.userData.finishKeepUV=true;
    return materials[kn]=m;
  }
  let group=root;
  function use(n){group=new T.Group();group.name=n;root.add(group);return group;}
  function mesh(n,g,p,key){
    const o=new T.Mesh(g,mat(key));o.name=n;o.position.set(...p);o.userData.finishRole=mat(key).userData.finishRole;o.userData.finishKeepUV=true;group.add(o);return o;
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
  // Preserve vertices across the broad face and split only the material seam at true end faces.
  function woodUV(base,axis,ctr,key,n){
    const src=base.attributes.position, ids=base.index.array, position=[],uv=[],indices=[],by=new Map(),buckets=[[],[]];
    const A=new T.Vector3(),B=new T.Vector3(),C=new T.Vector3();
    const d0=(axis+1)%3,d1=(axis+2)%3;
    const seed=(n.split('').reduce((a,c)=>(Math.imul(a,33)^c.charCodeAt(0))|0,6187)+Math.floor(ctr[0]*7343+ctr[1]*2930+ctr[2]*4127))|0;
    const u0=hash(seed),v0=hash(seed^15937);
    for(let t=0;t<ids.length;t+=3){
      A.fromBufferAttribute(src,ids[t]);B.fromBufferAttribute(src,ids[t+1]);C.fromBufferAttribute(src,ids[t+2]);
      B.sub(A).cross(C.sub(A)).normalize();
      const q=B.toArray().map(Math.abs),dominant=q[0]>q[1]?(q[0]>q[2]?0:2):(q[1]>q[2]?1:2),cap=dominant===axis?1:0;
      for(let i=0;i<3;i++){
        const old=ids[t+i],serial=old*3+dominant;
        if(!by.has(serial)){
          by.set(serial,position.length/3);A.fromBufferAttribute(src,old);const p=A.toArray();position.push(...p);
          if(cap)uv.push(.52+p[d0]/.235+.105*(u0-.5),.47+p[d1]/.235+.097*(v0-.5));
          else uv.push(p[axis]/.83+u0,p[3-dominant-axis]/.20+v0);
        }
        buckets[cap].push(by.get(serial));
      }
    }
    const g=geometry(position,buckets.flat(),uv);
    g.addGroup(0,buckets[0].length,0);g.addGroup(buckets[0].length,buckets[1].length,1);
    base.dispose();
    return g;
  }
  function block(n,ctr,size,key,r=.006,axis=2,soft=0){
    const [w,h,d]=size,be=Math.min(r,h*.36,w*.24,d*.24),seg=light?3:5,corner=Math.max(be,soft>0?r:be);
    const pp=[],ii=[],uv=[],caps=soft>0?6:0;
    const pillow=n.startsWith('Gối bông');
    const sheet=n.startsWith('Tấm drap');
    const add=(x,y,z)=>{
      if(pillow){
        const xx=x/(w/2),zz=z/(d/2),a=Math.abs(xx),b=Math.abs(zz);
        const wave=.006*(Math.sin(4.3*xx+3.9*zz)+.34*Math.sin(10.6*xx-12*zz));
        x+=.004*(.3+.7*b)*Math.sin(4*zz+1.45)*xx;z+=.006*Math.sin(5*xx+1.1)*zz;
        y+=wave*(.26+.56*Math.pow(Math.max(a,b),3));
        if(y>.004)y-=.010*Math.max(0,1-Math.hypot(xx*.94,zz*.73))*Math.exp(-Math.pow((xx+.15)/.46,2)-Math.pow((zz+.28)/.64,2));
      }
      if(sheet){
        const flank=Math.pow(clip(Math.abs(x)/(.5*w)),9),foot=Math.pow(clip(Math.abs(z)/(.5*d)),10);
        const softWave=.0038*(Math.cos(z*7+x*4)+.32*Math.sin(x*23+z*22))*flank+.0025*Math.cos(x*23+z*11)*foot;
        y+=softWave-(.0036*flank+.0031*foot);
      }
      pp.push(x,y,z);if(cfg[key][2]!=='wood')uv.push(x/.039+z*.07,z/.042+y/.039);else if(axis===0)uv.push(.47+x/.18,.38+z/.095+y/.094);else if(axis===1)uv.push(.39+y/.18,.47+x/.095+z/.091);else uv.push(.47+z/.19,.39+x/.095+y/.094);};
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
    const raw=geometry(pp,ii,uv);
    if(cfg[key][2]!=='wood')return mesh(n,raw,ctr,key);
    const o=mesh(n,woodUV(raw,axis,ctr,key,n),ctr,key);o.material=[mat(key),mat(key,true)];
    return o;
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
  block('Tấm drap màu ngà ôm mép đệm',[0,.527,-.007],[1.425,.023,1.912],'cotton',.059,2,.006);
  for(const [x,z,rot,dx] of [[-.349,-.698,.046,.579],[.347,-.730,-.069,.568]]){
    const pillow=block('Gối bông mềm '+(x<0?'trái':'phải'),[x,.580,z],[dx,.077,.389],'cotton',.077,0,.049);
    pillow.rotation.y=rot;
    const row=rim(dx-.005,.380,.073,6).map(([px,pz])=>{
      const xx=px/(dx/2),zz=pz/.1945;return [px+.004*(.3+.7*Math.abs(zz))*Math.sin(4*zz+1.45)*xx,.0024*(Math.sin(4.3*xx+3.9*zz)+.34*Math.sin(10.6*xx-12*zz)),pz+.006*Math.sin(5*xx+1.1)*zz];
    });
    const stitch=cord('Đường gân khâu ép quanh áo gối',row,'seam',.00135);
    stitch.position.set(x,.577,z);stitch.rotation.y=rot;
  }
  // The turned-edge cover is held by the mattress across the middle; only its two loose sides drop.
  use('04 Mền cotton chần mỏng ở chân giường');
  const qX=.741,zA=.335,zB=.927,NX=light?30:48,NZ=light?25:40,P=[],I=[],UV=[],CLR=[];
  const relief=(x,z)=>{
    const e=clip((Math.abs(x)-.705)/.036), s=(z-zA)/(zB-zA),taut=1-e*.48;
    const fold=.0080*Math.exp(-Math.pow((z-.403+.025*Math.sin(x*7))/.071,2))-.0048*Math.exp(-Math.pow((z-.484+.022*Math.sin(x*8))/.026,2));
    const gathered=.0045*Math.sin(11.5*z+2.2*x)+.0021*Math.sin(x*17+z*26);
    return .552+fold*taut+gathered*(.38+.62*Math.pow(e,.5))-.062*Math.pow(e,1.29)-.006*Math.pow(s,12);
  };
  function zx(i){const v=i/NX*2-1;return qX*Math.sign(v)*(1-Math.pow(1-Math.abs(v),1.52));}
  const band=[[.827,.833],[.851,.856]],zl=[...new Set([...Array.from({length:NZ+1},(_,j)=>zA+(zB-zA)*j/NZ),...band.flatMap(([a,b])=>[a-.0016,a,b,b+.0016])])].sort((a,b)=>a-b);
  const nZ=zl.length-1, base=new T.Color(cfg.indigo[0]),line=new T.Color(cfg.stripe[0]);
  const quiltTint=(t,key)=>{
    const c=(band.some(([a,b])=>t>=a&&t<=b)?line:base).clone();
    c.multiplyScalar(key===1?.90:1);CLR.push(c.r,c.g,c.b);
  };
  for(let k=0;k<2;k++)for(let j=0;j<=nZ;j++)for(let i=0;i<=NX;i++){
    const x=zx(i),z0=zl[j],z=z0+.011*Math.sin(x*5)*clip((.70-z0)/.365);
    const thick=.0087+.0022*Math.max(0,Math.cos(x*12+z*8));
    P.push(x,relief(x,z)-k*thick,z);UV.push(x/.074,z/.079);quiltTint(z0,k);
  }
  const L=(NX+1)*(nZ+1),kk=(u,v)=>v*(NX+1)+u;
  for(let j=0;j<nZ;j++)for(let i=0;i<NX;i++){
    const a=kk(i,j),b=kk(i+1,j),c=kk(i,j+1),d=kk(i+1,j+1);
    I.push(a,c,b,b,c,d,L+a,L+b,L+c,L+b,L+d,L+c);
  }
  const hem=[];
  for(let i=0;i<=NX;i++)hem.push(kk(i,0));for(let j=1;j<=nZ;j++)hem.push(kk(NX,j));
  for(let i=NX-1;i>=0;i--)hem.push(kk(i,nZ));for(let j=nZ-1;j>0;j--)hem.push(kk(0,j));
  for(let n=0;n<hem.length;n++){const a=hem[n],b=hem[(n+1)%hem.length];I.push(a,b,a+L,b,b+L,a+L);}
  const gg=geometry(P,I,UV);gg.setAttribute('color',new T.Float32BufferAttribute(CLR,3));
  const quilt=mesh('Mền chần có sọc dệt trực tiếp trên vải',gg,[0,0,0],'indigo');
  quilt.material=quilt.material.clone();quilt.material.name='Vải mền sợi thô có sọc nhuộm';quilt.material.color.setHex(0xffffff);quilt.material.vertexColors=true;
  const smoothHem=hem.filter((q,j)=>j%3===0).map(q=>[P[q*3],P[q*3+1]-.003,P[q*3+2]]);
  cord('Nẹp mép mềm gập quanh mền',smoothHem,'fold',.0022);
  return root;
}