export function build(T,id,{basic=false}={}){
 if(id!=='noi-dat')throw new RangeError(id);
 const root=new T.Group();root.name='Nồi đất kho cá';
 const clay=new T.MeshStandardMaterial({color:0xffffff,vertexColors:true,roughness:.82,metalness:0});
 const V=(x,y,z)=>new T.Vector3(x,y,z);
 function place(g,geom,mat,name,x=0,y=0,z=0){
  const o=new T.Mesh(geom,mat);o.name=name;o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;g.add(o);return o;
 }
 const dark=new T.Color(0x583d30), red=new T.Color(0xaa6744), burnt=new T.Color(0x473128), glaze=new T.Color(0x855038), lip=new T.Color(0xb17b54);
 function surface(g,name,profile,tint){
  const n=basic?46:74, v=[],cols=[],indices=[];
  for(let j=0;j<profile.length;j++){
   const [r,y]=profile[j];
   for(let i=0;i<n;i++){
    const a=i/n*Math.PI*2, amp=Math.min(r/.05,1);
    const wave=.00039*(Math.sin(a*7+j*.16)+.6*Math.sin(a*15+.31))+ .00019*Math.cos(a*27+j*.64);
    const rr=r+wave*amp;
    v.push(rr*Math.cos(a),y+.00016*Math.sin(8*a+j*.3)*amp,rr*Math.sin(a));
    cols.push(...tint(y,r,a,j).toArray());
   }
  }
  for(let j=0;j<profile.length-1;j++)for(let i=0;i<n;i++){
   const a=j*n+i,b=j*n+(i+1)%n,c=a+n,d=b+n;indices.push(a,c,b,b,c,d);
  }
  for(const j of [0,profile.length-1]){
   const p=v.length/3;v.push(0,profile[j][1],0);cols.push(...tint(profile[j][1],0,0,j).toArray());
   for(let i=0;i<n;i++){
    const a=j*n+i,b=j*n+(i+1)%n;
    if(j===0)indices.push(p,a,b);else indices.push(p,b,a);
   }
  }
  const o=new T.BufferGeometry();o.setAttribute('position',new T.Float32BufferAttribute(v,3));o.setAttribute('color',new T.Float32BufferAttribute(cols,3));o.setIndex(indices);o.computeVertexNormals();
  return place(g,o,clay,name);
 }
 const body=[
  [.0002,.008],[.041,.008],[.069,.008],[.078,.006],[.080,.000],[.091,.000],[.095,.004],
  [.100,.010],[.112,.014],[.125,.021],[.138,.032],[.148,.046],[.154,.061],[.156,.076],
  [.154,.091],[.148,.105],[.140,.116],[.132,.123],[.130,.128],
  [.134,.131],[.142,.132],[.146,.135],[.146,.139],[.144,.142],[.137,.142],[.132,.140],[.129,.136],
  [.126,.125],[.129,.115],[.138,.101],[.144,.085],[.146,.069],[.141,.055],[.132,.043],[.121,.035],
  [.110,.029],[.092,.026],[.065,.025],[.031,.025],[.0002,.025]
 ];
 surface(root,'Thân nồi, lòng gốm và vành miệng',body,(y,r,a,j)=>{
  const w=.53+.17*Math.sin(y*250+.3*Math.cos(6*a))+.08*Math.cos(y*524)+.056*Math.sin(11*a+y*172)+.036*Math.cos(31*a-j*2);
  if(j>=25)return glaze.clone().lerp(lip,(j<=27?.25:.08)+.09*Math.cos(a*12+j)).multiplyScalar(.94+.065*Math.sin(j*1.4+a*13));
  if(j>=19)return red.clone().lerp(lip,.35+.13*Math.cos(j*.7+a*14));
  return dark.clone().lerp(red,w).lerp(burnt,(1-T.MathUtils.smoothstep(y,.019,.072))*(.58+.22*Math.sin(a*5+.6))).multiplyScalar(.92+.09*Math.sin(j*.66+1.3));
 });
 const ear=new T.MeshStandardMaterial({color:0x925939,roughness:.85});
 const seam=new T.MeshStandardMaterial({color:0x81503a,roughness:.89});
 for(const side of [-1,1]){
  const pts=[
   [.138,.111,-.027],[.154,.110,-.028],[.174,.111,-.021],[.182,.114,-.010],
   [.182,.114,.010],[.174,.112,.021],[.154,.110,.028],[.138,.111,.027]
  ].map(([x,y,z])=>V(side*x,y,z));
  const o=place(root,new T.TubeGeometry(new T.CatmullRomCurve3(pts),basic?19:32,.009,basic?8:12,false),ear,side<0?'Tai đất trái':'Tai đất phải');
  for(const z of [-.027,.027]){
   const pad=place(root,new T.SphereGeometry(.012,basic?9:15,basic?5:9),seam,'Mối tai đắp liền thân',side*.140,.112,z);
   pad.scale.set(.75,.89,.99);
  }
 }
 const lid=new T.Group();lid.name='Nắp nồi rời';root.add(lid);
 const lidProf=[
  [.0002,.149],[.038,.148],[.077,.146],[.102,.142],[.122,.138],[.130,.138],
  [.136,.141],[.143,.141],[.149,.142],[.150,.146],[.148,.150],
  [.143,.155],[.131,.162],[.114,.170],[.094,.177],[.070,.182],[.047,.186],[.023,.188],[.0002,.188]
 ];
 surface(lid,'Nắp đất cong có gờ tựa',lidProf,(y,r,a,j)=>{
  const outer=j>7,base=outer?red:glaze;
  return base.clone().lerp(lip,(outer?.24:.030)+.088*Math.sin(j*1.57+a*11))
   .multiplyScalar(.91+.06*Math.sin(4*a+y*183)+.028*Math.sin(a*29+j*.65));
 });
 surface(lid,'Núm cầm bằng đất',[ [.0002,.187],[.024,.187],[.023,.191],[.015,.195],[.013,.203],[.018,.207],[.021,.211],[.021,.215],[.018,.218],[.013,.220],[.0002,.220] ],
   (y,r,a,j)=>glaze.clone().lerp(lip,.20+.12*Math.sin(j*.64+a*7)));
 root.userData.lidName=lid.name;
 return root;
}
