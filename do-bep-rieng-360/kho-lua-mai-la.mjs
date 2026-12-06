// Kho lúa mái lá dừa nước, bản gỗ sàn cao, lối chính hướng +Z. Đơn vị mét.
export function build(T,id,{basic=false,light=false,inspection=false}={}) {
  const root=new T.Group();root.name=id||'kho-lua-mai-la';root.userData.doorNames=[];root.userData.doorOpenLabel='Mở cửa kho';root.userData.doorCloseLabel='Đóng cửa kho';
  const pi=Math.PI, palette={
    post:[0x845f44,'wood',.8], dark:[0x6f523d,'wood',.86], trim:[0x9e744f,'wood',.80],
    board0:[0x927255,'wood',.86],board1:[0xa3805c,'wood',.86],board2:[0x987a59,'wood',.88],board3:[0x8a6d53,'wood',.88],
    floor0:[0x9c7956,'wood',.88],floor1:[0xa6825c,'wood',.87],floor2:[0x927250,'wood',.88],
    rust:[0x5d5547,'metal',.76],pin:[0x837866,'metal',.74],bamboo:[0xa98c62,'wood',.89],rope:[0xac9365,'fiber',.95],
    mortar:[0x928879,'stone',.98], brick0:[0x956d56,'stone',.95],brick1:[0xa57558,'stone',.96],
    brick2:[0x8f6a56,'stone',.97],plinth:[0x938273,'stone',.98], tread:[0x9d8a78,'stone',.97],
    straw:[0xffffff,'leaf',.94],under:[0x8a7353,'fiber',.96],end:[0x9a784f,'end',.85]
  };
  function hash(n){n=Math.imul((n^0x381a9c61)+33869,1103515245);n^=n>>>16;n=Math.imul(n,2246822519);return ((n^(n>>>13))>>>0)/4294967295;}
  const mix=(a,b,t)=>a+(b-a)*t,fade=t=>t*t*(3-2*t), clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
  function val(u,v,sx,sz,k){
    const x=Math.floor(u*sx),z=Math.floor(v*sz),X=fade(u*sx-x),Z=fade(v*sz-z),r=(a,b)=>hash(((a%sx+sx)%sx)+sx*((b%sz+sz)%sz)+k);
    return mix(mix(r(x,z),r(x+1,z),X),mix(r(x,z+1),r(x+1,z+1),X),Z);
  }
  const textures={}, materials={};
  function field(typ,u,v){
    if(typ==='wood'){
      const vv=v+.037*Math.sin(u*2*pi)+.021*Math.sin((u+.14)*4*pi)+.042*(val(u,v,3,4,113)-.5);
      return .81+.12*val(u,vv,2,10,1722)+.10*val(u,vv,5,30,2911)+.03*val(u,vv,31,79,1544)-.022*Math.sin(39*vv*2*pi);
    }
    if(typ==='end'){
      const R=Math.hypot(u-.54+.031*Math.sin(v*6),.92*(v-.47));
      return .86+.073*Math.sin((31*R+val(u,v,5,6,147)*.24)*2*pi)+.057*val(u,v,17,19,3416);
    }
    if(typ==='stone')return .82+.087*val(u,v,9,8,887)+.080*val(u,v,31,28,1974)+.071*val(u,v,98,96,1001);
    if(typ==='leaf'){
      const drift=u+.006*Math.sin(2*pi*v)+.003*Math.sin(4*pi*v);
      return .86+.08*val(u,v,9,5,8456)+.030*val(u,v,41,21,221)+.031*Math.cos(2*pi*drift*15)-.017*Math.cos(2*pi*drift*41);
    }
    return .90+.05*val(u,v,36,19,270)+.028*Math.cos(u*45*pi*2+v*7);
  }
  function data(typ){
    if(textures[typ])return textures[typ];
    const n=typ==='leaf'?256:128,q=1/n,rgba=new Uint8Array(n*n*4),norm=new Uint8Array(n*n*4);
    for(let j=0;j<n;j++)for(let i=0;i<n;i++){
      const u=i/n,v=j/n,c=field(typ,u,v),k=(i+j*n)*4;
      const dx=(field(typ,u+q,v)-field(typ,u-q,v))*1.9,dy=(field(typ,u,v+q)-field(typ,u,v-q))*1.9,L=Math.hypot(dx,dy,1);
      for(let k1=0;k1<3;k1++)rgba[k+k1]=clamp(Math.round(c*(k1===2&&typ==='stone'?249:255)),0,255);
      rgba[k+3]=255;norm[k]=Math.round(127.5*(1-dx/L));norm[k+1]=Math.round(127.5*(1-dy/L));norm[k+2]=Math.round(127.5*(1+1/L));norm[k+3]=255;
    }
    function tex(a,name,gamma){
      const t=new T.DataTexture(a,n,n,T.RGBAFormat,T.UnsignedByteType);t.name=name;
      if(gamma)t.colorSpace=T.SRGBColorSpace;
      t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;t.needsUpdate=true;return t;
    }
    return textures[typ]=[tex(rgba,typ+' base color',true),tex(norm,typ+' tangent normal',false)];
  }
  function mat(k,vertex=false,double=false){
    const key=k+(vertex?' v':'')+(double?' 2':'');if(materials[key])return materials[key];
    const [color,role,r]=palette[k], [map,normalMap]=role==='metal'?[null,null]:data(role),side=double?T.DoubleSide:T.FrontSide;
    const values={color,map,vertexColors:vertex,side};
    const m=basic?new T.MeshBasicMaterial(values):new T.MeshStandardMaterial({...values,normalMap,normalScale:new T.Vector2(role==='leaf'?.59:.47,role==='leaf'?.59:.47),roughness:r,metalness:role==='metal'?.21:0});
    m.name=key;m.userData.finishRole=role;m.userData.finishKeepUV=true;return materials[key]=m;
  }
  let parent=root;
  function use(n){parent=new T.Group();parent.name=n;root.add(parent);return parent;}
  function mesh(n,g,k,pos=[0,0,0],vertex=false,double=false){
    const o=new T.Mesh(g,mat(k,vertex,double));o.name=n;o.position.set(...pos);parent.add(o);
    o.userData.finishRole=palette[k][1];o.userData.finishKeepUV=true;return o;
  }
  function geo(p,ix,uv,colors=null){
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();
    if(colors)g.setAttribute('color',new T.Float32BufferAttribute(colors,3));return g;
  }
  function block(n,p,d,c,axis=1,joint=.004){
    const [w,h,l]=d,r=clamp(joint,.0005,Math.min(w,h,l)*.23),a=w/2,b=h/2,z=l/2;
    const bs=light&&p[1]>.10?1:2,g=new T.BoxGeometry(w,h,l,bs,bs,bs), pp=g.attributes.position, normals=g.attributes.normal, uv=g.attributes.uv;
    const seed=hash(Math.round((p[0]*3.71+p[1]*4.41+p[2]*17.2)*1e4)),seed2=hash(Math.round(seed*105369));
    const uo=1.82*seed,vo=1.23*seed2;
    let cap=false;
    for(let i=0;i<pp.count;i++){
      let px=pp.getX(i),py=pp.getY(i),pz=pp.getZ(i);
      const cx=clamp(px,-a+r,a-r),cy=clamp(py,-b+r,b-r),cz=clamp(pz,-z+r,z-r);
      const dx=px-cx,dy=py-cy,dz=pz-cz,s=Math.hypot(dx,dy,dz)||1;
      px=cx+dx*r/s;py=cy+dy*r/s;pz=cz+dz*r/s;pp.setXYZ(i,px,py,pz);
      const v=[px,py,pz],n=[normals.getX(i),normals.getY(i),normals.getZ(i)];
      const dim=n[0]?0:n[1]?1:2;
      if(dim===axis&&palette[c][1]==='wood'){
        cap=true;const i0=(axis+1)%3,i1=(axis+2)%3;uv.setXY(i,.51+v[i0]/.291+(seed-.5)*.15,.51+v[i1]/.291+(seed2-.5)*.15);
      }else if(palette[c][1]==='wood')uv.setXY(i,v[axis]/1.32+uo,v[3-axis-dim]/.24+vo);
      else uv.setXY(i,(dim===0?pz:px)*4.32+uo,(dim===1?pz:py)*4.35+vo);
    }
    g.computeVertexNormals();
    const o=mesh(n,g,c,p);
    if(cap) {
      // BoxGeometry order: +X,-X,+Y,-Y,+Z,-Z. Retain true end grain only on the two cut faces.
      for(let i=0;i<g.groups.length;i++)g.groups[i].materialIndex=(Math.floor(i/2)===axis)?1:0;
      o.material=[mat(c),mat('end')];
    }return o;
  }
  const V=x=>new T.Vector3(...x);
  function rod(n,A,B,r,k,segments=10,r2=r){
    const a=V(A),b=V(B),d=b.clone().sub(a),g=new T.CylinderGeometry(r2,r,d.length(),segments);
    const o=mesh(n,g,k,a.lerp(b,.5).toArray());o.quaternion.setFromUnitVectors(V([0,1,0]),d.normalize());return o;
  }
  function beam(n,a,b,w,d,k,r=.004){
    const A=V(a),B=V(b),D=B.clone().sub(A),o=block(n,A.lerp(B,.5).toArray(),[w,D.length(),d],k,1,r);
    o.quaternion.setFromUnitVectors(V([0,1,0]),D.normalize());return o;
  }
  function nail(n,p,axis='z',r=.006,d=.012,key='rust'){
    const j=axis==='z'?2:axis==='y'?1:0,A=p.slice(),B=p.slice();A[j]-=d/2;B[j]+=d/2;return rod(n,A,B,r,key,light?6:9);
  }
  function lashBundle(n,paths,r,key){
    const p=[],ii=[],uv=[];
    for(const qs of paths){
      const path=new T.CatmullRomCurve3(qs.map(V),true,'centripetal');
      const tube=new T.TubeGeometry(path,20,r,5,true),A=tube.attributes.position,B=tube.attributes.uv,I=tube.index,o=p.length/3;
      p.push(...A.array);uv.push(...B.array);for(const j of I.array)ii.push(o+j);tube.dispose();
    }
    mesh(n,geo(p,ii,uv),key);
  }
  const wX=1.59,wZ=1.265,deck=.556,top=2.705,edgeZ=1.912,ridgeY=3.824;
  const roofY=(x,z)=>ridgeY-.792*Math.abs(z)+.016*Math.sin(2.1*x+.6*z)*(Math.abs(z)/edgeZ)**1.31+.012*Math.sin(2.8*x-.7*z);

  use('01 Trụ gạch kê cao — không có nền cảnh');
  const supports=[];for(const x of [-1.46,0,1.46])for(const z of [-1.133,1.132])supports.push([x,z]);supports.push([0,0]);
  for(const [j,[x,z]] of supports.entries()){
    const h=j===6?.331:.392;
    block('Bệ kê chạm đất '+(j+1),[x,.036,z],[.346,.072,.348],'plinth',1,.012);
    block('Lõi mạch vữa liền trụ',[x,(h+.06)/2,z],[.285,h-.06,.285],'mortar',1,.009);
    const N=j===6?4:5, hh=(h-.079)/N;
    for(let r=0;r<N;r++){
      const y=.074+(r+.5)*hh,k='brick'+((j+r)%3);
      if(r%2===0){
        for(const z0 of [-.072,.072])block('Hàng gạch so le trụ '+(j+1),[x,y,z+z0],[.308,hh-.006,.138],k,0,.008);
      }else for(const x0 of [-.072,.072])block('Hàng gạch khóa trụ '+(j+1),[x+x0,y,z],[.138,hh-.006,.307],k,2,.008);
    }
    block('Tấm đá kê cách ẩm đầu trụ',[x,h+.014,z],[.320,.035,.320],'plinth',1,.01);
  }
  // Two low risers and a broad landing; final climb to the dry sill is about one regular step.
  for(const [i,[z,y,hh]] of [[0,[1.984,.068,.136]],[1,[1.744,.141,.282]],[2,[1.478,.211,.422]]]){
    block('Khối bậc đá rộng '+(i+1),[0,y,z],[1.63,hh,.283],'plinth',0,.017);
    block('Gờ đá mòn của bậc '+(i+1),[0,y+hh/2+.008,z+.006],[1.668,.027,.296],'tread',0,.010);
    for(const s of [-1,1])block('Nẹp gạch dưới mặt bậc',[s*.408,y+.016,z+.140],[.793,.058,.009],i%2?'brick2':'brick1',0,.002);
  }

  use('02 Sàn ván khô, xà đỡ và guốc cột');
  for(const z of [-1.132,1.132]){
    block('Dầm gỗ lớn đặt thật lên trụ',[0,.445,z],[3.23,.103,.178],'post',0,.008);
    block('Nẹp ngang mép sàn',[0,.508,z*1.133],[3.28,.090,.068],'dark',0,.006);
  }
  block('Đỡ giữa hạ thấp qua trụ giữa',[0,.417,0],[.162,.138,2.420],'post',2,.007);
  for(const x of [-1.466,1.466])block('Đà biên dọc kê trên trụ gạch',[x,.438,0],[.132,.113,2.470],'post',2,.006);
  for(const z of [-1.229,-.921,-.614,-.307,0,.307,.614,.921,1.229]){
    block('Đà ngang dưới ván sàn',[0,.501,z],[3.148,.085,.092],'dark',0,.006);
  }
  for(let j=0;j<20;j++){
    const x=(j-9.5)*.160;
    block('Ván sàn xẻ dọc kèm khe thoát ẩm',[x,deck-.025,0],[.155,.050,2.573],'floor'+j%3,2,.0034);
    if(!light&&j%2===0)for(const z of [-.91,.935])nail('Chốt gỗ cắm đầu ván',[x,deck+.003,z],'y',.005,.009,'post');
  }
  block('Ngạch cửa cao để chắn mưa tạt',[0,.583,1.256],[1.821,.071,.147],'post',0,.010);
  block('Nẹp mũi ngạch bị mòn',[0,.603,1.327],[1.758,.028,.019],'trim',0,.006);

  use('03 Bộ khung gỗ và xà vách');
  for(const x of [-wX,wX])for(const z of [-wZ,wZ]){
    block('Cột góc thông suốt từ chân tới đà mái',[x,(.427+top+.031)/2,z],[.133,top+.031-.427,.139],'post',1,.010);
    block('Cánh ghìm chân cột vào dầm',[x,.626,z],[.175,.098,.169],'dark',1,.009);
    for(const y of [.779,2.574])nail('Chốt đuôi cột đúng điểm nối',[x,y,z+Math.sign(z)*.075],'z',.010,.018);
  }
  for(const z of [-wZ,wZ]){
    block('Đà dọc bắc trên đầu cột',[0,top,z],[3.423,.132,.109],'post',0,.007);
    if(z<0)block('Bệ vách gỗ chắn nước',[0,.634,z],[3.18,.071,.064],'dark',0,.007);
    else for(const x of [-1.203,1.203])block('Bệ vách trước không chắn lối',[x,.634,z],[.781,.071,.064],'dark',0,.007);
    if(z<0)block('Ván chặn chân vách kín từ mặt sàn',[0,.576,z-.009],[3.163,.057,.059],'board3',0,.005);
    else for(const x of [-1.210,1.210])block('Ván kín chân vách ngoài lối cửa',[x,.576,z],[.782,.057,.061],'board3',0,.005);
    if(z===-wZ)block('Đố giữa vách hậu',[0,1.586,z],[.093,2.003,.086],'post',1,.006);
  }
  for(const x of [-wX,wX]){
    block('Đà ngang liền tường đầu hồi',[x,top,0],[.118,.114,2.607],'trim',2,.006);
    block('Nẹp chân vách bên',[x,.637,0],[.087,.076,2.65],'post',2,.006);
    block('Ván chân vách bên áp sát sàn',[x,.576,0],[.061,.058,2.489],'board3',2,.005);
    block('Đố đứng trong vách bên',[x,1.620,0],[.083,2.080,.083],'dark',1,.005);
    for(const z of [-1.175,1.175]){
      beam('Kèo chống xô trong góc bên',[x*.988,2.14,z],[x*.988,2.642,z*.64],.065,.066,'dark');
      beam('Kèo chống xô trong góc trước sau',[x*.952,2.14,z*1.052],[x*.711,2.641,z*1.052],.064,.064,'dark');
    }
  }
  for(const x of [-.921,.921]){
    block('Khung đứng chịu bản lề cửa',[x,1.581,wZ+.006],[.116,2.004,.121],'dark',1,.006);
    for(const y of [.799,2.272])block('Má sắt ngoài ăn vào khung',[x, y,1.329],[.061,.090,.014],'rust',1,.002);
  }
  block('Lanh tô trên lối ra vào',[0,2.496,wZ+.013],[1.949,.148,.129],'post',0,.009);
  block('Đố ngang ngay trên cánh cửa',[0,2.589,wZ+.006],[2.002,.043,.073],'trim',0,.005);

  use('04 Ván vách, khe thoáng và cửa gió');
  function wall(kind,fixed,A,B,bottom,high,N,skip=null){
    const step=(B-A)/N;
    for(let i=0;i<N;i++){
      const c=A+(i+.5)*step,ww=step-.005-(i%4===1?.002:0),k='board'+(i%7===6?3:i%3);
      const split=skip&&c>skip[0]&&c<skip[1]?[[bottom,skip[2]],[skip[3],high]]:[[bottom,high]];
      for(const [lo,hi] of split){
        const o=kind==='z'?block('Ván đứng chồng mí',[c,(lo+hi)/2,fixed+(.003*Math.sin(i*2.9))],[ww,hi-lo,.041],k,1,.0036)
          :block('Ván đứng chồng mí',[fixed+(.003*Math.sin(i*2.9)),(lo+hi)/2,c],[.041,hi-lo,ww],k,1,.0036);
      }
    }
  }
  const VLOW=2.184,VHIGH=2.471;
  wall('z',-wZ,-1.547,1.549,.649,2.658,21,[-.81,.81,VLOW,VHIGH]);
  for(const x of [-wX,wX])wall('x',x,-1.202,1.203,.649,2.657,16,[-.714,.714,VLOW,VHIGH]);
  wall('z',wZ,-1.547,-.921,.649,2.652,5);wall('z',wZ,.920,1.547,.649,2.652,5);
  wall('z',wZ,-.922,.923,2.610,2.658,13);
  function vent(axis,at,w,sign){
    for(const h of [VLOW+.008,VHIGH-.006]){
      if(axis===0)block('Nẹp đặc chặn mép ô thông khí',[at,h,0],[.059,.047,w+.047],'dark',2,.005);
      else block('Nẹp đặc chặn mép ô thông khí',[0,h,at],[w+.054,.047,.064],'dark',0,.005);
    }
    for(const x of [-1,1]){
      if(axis===0)block('Đố đứng cửa thông khí',[at,2.330,x*(w/2-.011)],[.064,.280,.057],'trim',1,.005);
      else block('Đố đứng cửa thông khí',[x*(w/2-.009),2.330,at],[.051,.282,.065],'trim',1,.003);
    }
    for(let i=0;i<6;i++){
      const y=VLOW+.061+i*.0376;
      if(axis===0){const o=block('Nan cửa gió nghiêng chắn mưa',[at+sign*.007,y,0],[.086,.018,w-.048],'trim',2,.0031);o.rotation.z=-sign*.48;}
      else{const o=block('Nan cửa gió nghiêng chắn mưa',[0,y,at+sign*.007],[w-.046,.018,.086],'trim',0,.0031);o.rotation.x=sign*.48;}
    }
    // Bars inside the vent limit reach; open gaps remain between louvres.
    for(const l of [-.38,-.19,0,.19,.38]){
      if(axis===0)rod('Song chống chim sau cửa gió',[at-sign*.043,VLOW+.021,l],[at-sign*.043,VHIGH-.016,l],.0077,'rust',6);
      else rod('Song chống chim sau cửa gió',[l,VLOW+.021,at-sign*.047],[l,VHIGH-.016,at-sign*.047],.0077,'rust',6);
    }
  }
  vent(0,-wX,1.445,-1);vent(0,wX,1.445,1);vent(2,-wZ,1.627,-1);

  // Clear floor behind the shutters; no copy of the catalog's loose bồ lúa is bundled.
  use('05 Khoang chứa để trống và nẹp chống tạt');
  for(const z of [-1.205,1.215]){
    if(z<0)block('Nẹp ngang vách hậu ở trong',[0,1.645,z],[3.091,.075,.063],'post',0,.004);
    for(const x of [-1,1])block('Nẹp tường hông ở trong',[x*1.545,1.645,z*.50],[.064,.073,1.20],'post',2,.004);
  }

  for(const sign of [-1,1]){
    const n=sign<0?'Cánh cửa kho trái':'Cánh cửa kho phải', x=sign*.865;
    const pivot=use(n);pivot.position.set(x,0,1.339);pivot.scale.x=.865/.815;pivot.userData.hingeSide=sign;pivot.userData.openAngle=1.75;root.userData.doorNames.push(n);
    const d=-sign;
    for(let i=0;i<6;i++){
      const cx=d*((i+.5)*.130);
      block('Ván cánh cửa ghép sát',[cx,1.539,-.020],[.126,1.840,.047],'board'+(i%3),1,.004);
    }
    for(const t of [.025,.793])block('Đố đứng biên cánh',[d*t,1.543,.003],[t>.5?.036:.054,1.846,.037],'trim',1,.004);
    for(const y of [.726,1.481,2.346])block('Thanh ngang chịu lực cánh',[d*.407,y,-.040],[.817,.082,.039],'dark',0,.004);
    beam('Thanh chống xệ mặt trong',[d*.026,.757,-.053],[d*.792,2.309,-.053],.063,.044,'dark');
    for(const y of [.792,2.273]){
      rod('Ống trục bản lề cánh',[0,y-.052,0],[0,y+.063,0],.019,'rust',12);
      block('Lá bản lề rèn giữ ván',[d*.119,y,.015],[.248,.060,.017],'rust',0,.002);
      for(const t of [.029,.135,.218])nail('Đinh rèn bản lề',[d*t,y,.026],'z',.009,.010,'pin');
    }
    const f=d*.729;
    block('Gối tay nắm bằng gỗ',[f,1.514,.017],[.093,.120,.022],'dark',1,.005);
    for(const y of [1.473,1.555])rod('Tai tay nắm sắt',[f,y,.023],[f,y,.062],.0085,'rust');
    rod('Tay kéo sắt mờ',[f,1.475,.062],[f,1.553,.062],.0094,'rust',10);
    if(sign<0)block('Thân then khóa trên từng cánh',[d*.736,1.318,.026],[.151,.047,.028],'rust',0,.004);
    else block('Vòng nhận then bằng sắt',[d*.776,1.318,.027],[.060,.053,.030],'rust',0,.004);
  }
  use('06 Bản lề cố định vào khung và trính mái');
  for(const x of [-.877,.877])for(const y of [.792,2.273]){
    block('Sắt mộng bản lề đi từ trụ tới ống',[x,y,1.343],[.097,.056,.023],'rust',0,.003);
    for(const s of [-1,1])nail('Tán giữ má bản lề vào trụ',[x+s*.028,y,1.358],'z',.008,.011,'pin');
  }

  // Structural ties, primary angled rafters and bamboo purlins, visible beneath the nipa.
  const rx=[-1.635,-1.249,-.806,-.406,0,.399,.808,1.224,1.636];
  const rY=(x,z)=>roofY(x,z)-.109;
  for(const x of [-1.575,0,1.575]){
    block('Trính chạy ngang giữ chân kèo',[x,2.735,0],[.098,.129,2.570],'post',2,.007);
    beam('Trụ non từ trính lên nóc',[x,2.729,0],[x,3.718,0],.086,.091,'post');
    for(const s of [-1,1])beam('Cánh chéo chống sạt đòn dông',[x,2.757,s*.564],[x,3.419,0],.057,.064,'dark');
  }
  block('Đòn dông dài dưới sống mái',[0,3.736,0],[3.864,.115,.120],'post',0,.008);
  for(const x of rx){
    for(const sign of [-1,1]){
      beam('Rui gỗ từ nóc xuống diềm',[x,rY(x,0),0],[x,rY(x,1.839*sign),1.839*sign],.056,.063,'bamboo',.004);
      // Visible lashing around the rui at the outside wall.
      const z=sign*1.255,yy=rY(x,z),wc=.038,dc=.034;
      if(!light&&Math.abs(x)>.37){
        const paths=[];
        for(let k=0;k<3;k++){
          const off=(k-1)*.009;
          paths.push([[x-wc,yy+dc,z+off-.014],[x+wc,yy+dc,z+off-.014],[x+wc,yy-dc,z+off+.014],[x-wc,yy-dc,z+off+.014]]);
        }
        lashBundle('Lạt giữ rui quấn qua đầu xà',paths,.003,'rope');
      }
    }
  }
  for(const sign of [-1,1])for(let j=0;j<8;j++){
    const z=sign*(.203+j*.226);
    rod('Mè ngang buộc tấm lá chằm',[-1.924,rY(-1.924,z)+.041,z],[1.922,rY(1.922,z)+.039,z],.020,'bamboo',light?7:12);
  }

  use('07 Ván kín chóp hồi và cửa thông khí nhỏ');
  for(const x of [-1.588,1.588]){
    const sign=Math.sign(x),count=18,span=2.458/count;
    for(let j=0;j<count;j++){
      const z=-1.229+(j+.5)*span,h=roofY(x,z)-.142;
      if(Math.abs(z)<.263){
        block('Đầu ván hồi dưới ô thoát khí',[x,(2.761+3.176)/2,z],[.043,.415,span-.006],'board1',1,.003);
        if(h>3.482)block('Chóp ván hồi trên ô thoát khí',[x,(h+3.477)/2,z],[.045,h-3.477,span-.007],'board2',1,.003);
      }else{
        const lower=2.757;if(h>lower+.010)block('Ván hồi chạy theo dốc mái',[x,(lower+h)/2,z],[.045,h-lower,span-.006],'board'+(j%3),1,.003);
      }
    }
    for(const z of [-.279,.279])block('Bo dọc ô thoát khí đầu hồi',[x+sign*.013,3.329,z],[.069,.324,.050],'trim',1,.004);
    for(const y of [3.169,3.491])block('Bo ngang ô thoát khí đầu hồi',[x+sign*.014,y,0],[.071,.044,.570],'trim',2,.004);
    for(let i=0;i<7;i++){
      const o=block('Nan chống tạt ở đầu hồi',[x+sign*.019,3.213+i*.0396,0],[.079,.017,.510],'dark',2,.004);
      o.rotation.z=-sign*.35;
    }
  }

  // Layered nipa thatch: a closed continuous substrate under the staggered, partly overlapping leaflets.
  use('08 Mái lá dừa nước — tấm chằm, diềm và phủ nóc');
  function under(sign){
    const p=[],ix=[],uv=[], X=light?16:27,Z=light?10:19;
    for(let iz=0;iz<=Z;iz++)for(let ix0=0;ix0<=X;ix0++){
      const x=-1.964+3.928*ix0/X,z=sign*(.012+1.837*iz/Z);
      p.push(x,roofY(x,z)-.045,z);uv.push(x/.30,z/.47);
    }
    for(let j=0;j<Z;j++)for(let i=0;i<X;i++){
      const a=j*(X+1)+i,b=a+1,c=a+X+1,d=c+1;
      ix.push(a,c,b,b,c,d);
    }
    mesh('Lớp lá chằm kín phía dưới',geo(p,ix,uv),'under',[0,0,0],false,true);
  }
  const shades=['#aa895e','#b79867','#a9895e','#b19871','#b99d73','#a58e67','#be9f6b','#b39366','#a28861'].map(x=>new T.Color(x));
  for(const s of [-1,1]){
    under(s);
    const rows=9,n=light?43:90,S=light?2:5;
    for(let j=0;j<rows;j++){
      const p=[],ii=[],uv=[],col=[],end=1.878-j*.208,delta=3.985/n;
      for(let k=0;k<n;k++){
        const seed=(s>0?1636:5732)+j*937+k*19;
        const x0=-1.982+(k+.5)*delta+(j%2)*.027+(hash(seed)-.5)*delta*.77;
        const W=delta*(.66+.54*hash(seed+2)),foot=end+(hash(seed+8)-.5)*(j===0?.185:.133),head=Math.max(.018,foot-(.353+.186*hash(seed+4)));
        const spine=(hash(seed+5)-.5)*.092,st=(hash(seed+7)+.3)*.8,cc=shades[Math.floor(hash(seed+9)*shades.length)],I=p.length/3;
        const tips=(j===0?1.00:.63)*(.018+hash(seed+10)*.042);
        for(let i=0;i<=S;i++){
          const t=i/S,zz=s*mix(head,foot,t),mid=x0+spine*t*t+.013*Math.sin((t+st)*pi*2)*t;
          const y=roofY(mid,zz)+.007+j*.0036+mix(.006,-tips,Math.pow(t,2.8))+.005*Math.cos(11*t+st);
          const width=W*(1-.20*Math.cos(t*pi)-.41*Math.pow(t,4))/(i===S?1.5:1);
          for(const d of [-1,0,1]){
            p.push(mid+d*width*.55,y+(d===0?.006*(1-t*.7):0),zz+Math.abs(d)*s*.008);
            uv.push(.47+d*.26+.13*hash(seed+11),t*.95+.30*hash(seed+12));
            const f=.94+.075*Math.sin(t*4+st)+.013*d;
            col.push(cc.r*f,cc.g*f,cc.b*(f+.013));
          }
          if(i>0)for(let k2=0;k2<2;k2++){
            const a=I+(i-1)*3+k2,b=a+1,c=a+3,d=c+1;
            if(s>0)ii.push(a,c,b,b,c,d);else ii.push(a,b,c,b,d,c);
          }
        }
      }
      mesh('Mái '+(s>0?'trước':'sau')+' — lớp lá chằm '+(j+1),geo(p,ii,uv,col),'straw',[0,0,0],true,true);
    }
    // A slim underside drip strip and individual short strands conceal the coarse substrate at the eaves.
    const pe=[],iu=[],tu=[],co=[],N=light?42:93;
    for(let i=0;i<=N;i++){
      const x=-1.975+i/N*3.953, zz=s*(1.862+.031*Math.sin(i*.55)+.040*(hash(i*45+72)-.5));
      const y=roofY(x,zz),j=i*2,c=shades[Math.floor(hash(i*7+47)*shades.length)];
      pe.push(x,y-.079,zz,x,y+.003,zz+s*.006);tu.push(x/.92,.15,x/.92,.50);
      co.push(c.r*.83,c.g*.84,c.b*.88,c.r,c.g,c.b);
      if(i>0)iu.push(j-2,j-1,j,j-1,j+1,j);
    }
    mesh('Diềm mái dày lộ các múi lá',geo(pe,iu,tu,co),'straw',[0,0,0],true,true);
  }
  // Thin folded side selvage fills light leaks at the rakes, keeping leaf tips untrimmed.
  for(const sx of [-1,1])for(const sz of [-1,1]){
    const p=[],ii=[],uv=[],cc=[],NR=light?18:33;
    for(let j=0;j<=NR;j++){
      const t=j/NR,z=sz*(.046+1.831*t),weave=.012*Math.sin(j*.9)+.008*Math.sin(j*2.9);
      for(const [w,y] of [[1.896,.011],[1.981,.017],[2.019+weave,-.024]]){
        const x=sx*w;p.push(x,roofY(x,z)+y,z);uv.push(w*10.1,z/.44);const c=shades[5];cc.push(c.r,c.g,c.b);
      }
      if(j>0)for(let k=0;k<2;k++){const a=(j-1)*3+k,b=a+1,c=a+3,d=c+1;ii.push(a,b,c,b,d,c);}
    }
    mesh('Diềm tàu lá gấp quanh đầu hồi',geo(p,ii,uv,cc),'straw',[0,0,0],true,true);
  }
  const p=[],i=[],uv=[],col=[],RN=light?35:70,RS=11;
  for(let j=0;j<=RN;j++){
    const x=-1.998+(4.01)*j/RN;
    for(let k=0;k<=RS;k++){
      const q=(k/RS)*2-1,z=q*(.205+.020*Math.sin(13*x+.31*k));
      const y=roofY(x,z)+.069+.015*Math.cos(q*pi*.5)-.013*Math.pow(Math.abs(q),6)+.009*Math.sin(25*x+1.6*q);
      p.push(x,y,z);uv.push(x/.91,k/RS*.72);
      const c=shades[j%8<2?3:4],f=.92+.065*Math.sin(j*.92)+.025*Math.cos(k*1.9);
      col.push(c.r*f,c.g*f,c.b*f);
      if(j&&k){const a=(j-1)*(RS+1)+k-1,b=a+1,c1=a+RS+1,d=c1+1;i.push(a,b,c1,b,d,c1);}
    }
  }
  mesh('Liếp lá gập phủ chồng ở sống mái',geo(p,i,uv,col),'straw',[0,0,0],true,true);
  if(!inspection){
    // Draw batches follow physical assemblies; loose meshes remain separate where editing or door motion matters.
    function bucket(o,g){
      const n=o.name,G=g.name,p=o.position;
      if(G.startsWith('01')&&!n.includes('bậc')){
        if(n.startsWith('Nẹp gạch'))return null;
        const j=supports.map(([x,z])=>Math.hypot(p.x-x,p.z-z)).reduce((a,b,i,array)=>b<array[a]?i:a,0);
        return 'Trụ gạch và nền đá '+(j+1);
      }
      if(G.startsWith('02')&&n.startsWith('Ván sàn'))return 'Ván sàn ngang bề rộng kho';
      if(G.startsWith('04')){
        if(n.startsWith('Ván đứng'))return 'Mảng vách '+(Math.abs(p.x)>1.56?(p.x<0?'bên trái':'bên phải'):p.z<0?'phía sau':'phía trước');
        if(n.startsWith('Nan ')||n.startsWith('Song '))return 'Lưới và lá cửa gió '+(Math.abs(p.x)>1.56?(p.x<0?'bên trái':'bên phải'):'sau');
      }
      if(G.startsWith('07'))return 'Ô ván và cửa gió chóp hồi '+(p.x<0?'trái':'phải');
      if(G.startsWith('Cánh cửa')&&n.startsWith('Ván cánh'))return 'Bộ ván liền cánh';
      if(/^Chốt|^Tán|^Đinh rèn|^Lạt giữ|^Bu lông/.test(n))return 'Chi tiết ghép nhỏ – '+(n.startsWith('Lạt')?'lạt rui':'chốt');
      return null;
    }
    function pack(nodes,label,target){
      const kinds=new Map(),p=[],uv=[],no=[],i=[];
      const A=new T.Vector3(),NN=new T.Vector3(),M=new T.Matrix3();
      for(const o of nodes){
        o.updateMatrix();M.getNormalMatrix(o.matrix);
        const g=o.geometry,b=g.attributes.position,h=g.attributes.normal,v=g.attributes.uv,idx=g.index;
        for(const slot of Array.isArray(o.material)?g.groups:[{start:0,count:idx?.count||b.count,materialIndex:0}]){
          const m=Array.isArray(o.material)?o.material[slot.materialIndex]:o.material;
          if(!kinds.has(m))kinds.set(m,[]);
          const dst=kinds.get(m),seen=new Map();
          for(let t=slot.start;t<slot.start+slot.count;t++){
            const j=idx?idx.getX(t):t;
            if(!seen.has(j)){
              seen.set(j,p.length/3);A.fromBufferAttribute(b,j).applyMatrix4(o.matrix);NN.fromBufferAttribute(h,j).applyMatrix3(M).normalize();
              p.push(...A.toArray());no.push(...NN.toArray());uv.push(v?.getX(j)||0,v?.getY(j)||0);
            }dst.push(seen.get(j));
          }
        }
      }
      const mats=[],data=new T.BufferGeometry();
      for(const [material,list] of kinds){data.addGroup(i.length,list.length,mats.length);for(const j of list)i.push(j);mats.push(material);}
      data.setIndex(i);data.setAttribute('position',new T.Float32BufferAttribute(p,3));data.setAttribute('normal',new T.Float32BufferAttribute(no,3));data.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
      const n=new T.Mesh(data,mats.length>1?mats:mats[0]);n.name=label;target.add(n);
      for(const old of nodes){target.remove(old);old.geometry.dispose();}
    }
    for(const g of root.children){
      const by=new Map();
      for(const o of g.children){const k=o.isMesh?bucket(o,g):null;if(k){if(!by.has(k))by.set(k,[]);by.get(k).push(o);}}
      for(const [k,objects] of by)if(objects.length>1)pack(objects,k,g);
    }
    // Continuous bands use two material slots without six redundant face draws.
    root.traverse(o=>{
      if(!o.isMesh||!Array.isArray(o.material)||o.geometry.groups.length<3)return;
      const gg=o.geometry,idx=gg.index.array,t=o.material.map(()=>[]),oldGroups=gg.groups.slice(),all=[];
      for(const q of oldGroups){const a=t[q.materialIndex];for(let j=q.start;j<q.start+q.count;j++)a.push(idx[j]);}
      gg.clearGroups();
      for(let j=0;j<t.length;j++){const l=t[j];if(!l.length)continue;gg.addGroup(all.length,l.length,j);for(const q of l)all.push(q);}
      gg.setIndex(all);
    });
  }
  return root;
}
