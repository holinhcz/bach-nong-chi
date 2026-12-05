/* Standalone ladle and serving tray. Dimensions in meters, up +Y. */
const TAU=2*Math.PI;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));

function surface(T,group,name,positions,colors,indices,material,basic){
  const geometry=new T.BufferGeometry();
  geometry.setAttribute('position',new T.Float32BufferAttribute(positions,3));
  if(colors){
    if(basic)geometry.setAttribute('color',new T.Float32BufferAttribute(colors,3));
    else {
      const out=new Uint8Array(colors.length/3*4);
      for(let i=0,k=0;i<colors.length;i+=3,k+=4){for(let u=0;u<3;u++)out[k+u]=Math.round(clamp(colors[i+u])*255);out[k+3]=255;}
      geometry.setAttribute('color',new T.BufferAttribute(out,4,true));
    }
  }
  geometry.setIndex(indices);geometry.computeVertexNormals();
  const m=new T.Mesh(geometry,material);m.name=name;m.castShadow=true;m.receiveShadow=true;group.add(m);return m;
}
function add(T,g,name,geo,mat,p=[0,0,0]){
 const m=new T.Mesh(geo,mat);m.position.set(...p);m.name=name;m.castShadow=true;m.receiveShadow=true;g.add(m);return m;
}

// Profiles advance from the underside axis to the exterior and back in through the mouth.
function turned(T,g,name,profile,n,fn,mat,basic){
  const p=[],c=[],idx=[];
  for(let i=0;i<profile.length;i++)for(let j=0;j<n;j++){
    const a=j*TAU/n,[x,y,z,col]=fn(...profile[i],a,i);
    p.push(x,y,z);c.push(col.r,col.g,col.b);
  }
  for(let i=0;i<profile.length-1;i++)for(let j=0;j<n;j++){
    const a=i*n+j,b=i*n+(j+1)%n;idx.push(a,a+n,b,b,a+n,b+n);
  }
  for(const side of [0,1]){
    const row=side?profile.length-1:0,base=row*n,center=p.length/3;
    let h=0,r=0,gg=0,bb=0;
    for(let j=0;j<n;j++){
      const k=(base+j)*3;h+=p[k+1];r+=c[k];gg+=c[k+1];bb+=c[k+2];
    }
    p.push(0,h/n,0);c.push(r/n,gg/n,bb/n);
    for(let j=0;j<n;j++){const a=base+j,b=base+(j+1)%n;side?idx.push(center,b,a):idx.push(center,a,b);}
  }
  return surface(T,g,name,p,c,idx,mat,basic);
}

function tray(T,basic){
  const group=new T.Group();group.name='Mâm nhôm tròn';
  const profile=[
    [.0003,.00155],[.028,.00155],[.063,.00155],[.111,.00150],[.149,.00145],
    [.171,.00115],[.181,.00052],[.188,0],[.192,0],[.195,.00080],
    [.200,.00210],[.205,.00450],[.210,.00810],[.214,.0130],[.2158,.0188],
    [.2178,.0213],[.2193,.0234],[.2188,.0252],[.2173,.0261],[.2154,.0259],
    [.2138,.0246],[.2136,.0224],[.2145,.0203],[.2135,.0164],[.2118,.0132],
    [.2086,.0096],[.2043,.0064],[.2000,.0048],[.1950,.00415],[.1890,.00352],
    [.1820,.00343],[.1760,.00333],[.1725,.00306],[.1690,.00312],[.1650,.00324],
    [.1540,.00319],[.1390,.00324],[.1230,.00327],[.1050,.00320],[.0880,.00318],
    [.0690,.00325],[.0590,.00316],[.0520,.00322],[.0420,.00320],[.0320,.00318],
    [.0240,.00324],[.0120,.00320],[.0003,.00321]
  ];
  // Sample the annular highlights where they actually occur, including in the lightweight viewer.
  // Insert rings only in the top face, preserving the rim, flat underside and overall dimensions.
  const rings=[];
  for(let k=0;k<profile.length;k++){
    const [r,y]=profile[k], prev=profile[k-1];
    const n=k>=34?Math.ceil((prev[0]-r)/(basic?.0049:.0027)):1;
    for(let j=1;j<=n;j++){
      const f=j/n;
      rings.push([j===n?r:prev[0]+(r-prev[0])*f,j===n?y:prev[1]+(y-prev[1])*f]);
    }
  }
  const oxide=new T.Color(0x92989c),bare=new T.Color(0xc5c9cc),polish=new T.Color(0xb2b8bb),
    edge=new T.Color(0xdce1e4),crease=new T.Color(0x7f878c);
  const aluminum=new T.MeshStandardMaterial({vertexColors:true,roughness:basic?.73:.44,metalness:basic?0:.58,side:T.FrontSide});
  turned(T,group,'Thân mâm nhôm xước vòng, mép cuộn',rings,basic?54:96,(r,y,a,i)=>{
    const upper=i>=22, lip=i>=14&&i<=24;
    const sway=(Math.cos(a*4+.65)*.00032+Math.sin(a*9+.43)*.00016)*(r/.22)**2;
    const level=Math.max(0,y+sway*(lip?1:.42)*clamp(y/.003));
    const radial=r+sway*.52;
    const spin=.014*Math.cos(r*354+a*.17)+.012*Math.sin(r*579+Math.sin(a*2));
    const scuff=.052*Math.sin(a*3+.7)*Math.sin(r*12)+.030*Math.cos(a*5+r*37);
    let color=oxide.clone().lerp(upper?bare:polish,clamp((upper?.72:.56)+spin+scuff));
    if(i>=35){
      for(const [radius, width, offset, strength] of [[.055,.0031,0,.069],[.094,.0036,2.0,.107],[.122,.0029,3.2,.075],[.151,.0044,.83,.128]]){
        const wobble=.0015*Math.sin(a*2+offset)+.0011*Math.sin(a*4-offset);
        const scratch=Math.exp(-(((r-radius-wobble)/width)**2));
        const arc=clamp(.50+.66*Math.cos(a-offset)+.27*Math.cos(a*3+offset));
        const glint=Math.exp(-(((r-radius-wobble-width*1.55)/width)**2));
        color.multiplyScalar(1-strength*arc*scratch+strength*.46*arc*glint);
      }
    }
    if(i>=16&&i<=20)color.lerp(edge,([.46,.76,.83,.68,.43])[i-16]+.06*Math.sin(a*7));
    if(i===22||i===23)color.lerp(crease,i===22?.32:.25);
    if(basic)color.multiplyScalar(.76);
    return [radial*Math.cos(a),level,radial*Math.sin(a),color];
  },aluminum,basic);
  return group;
}

// A forged/riveted neck and a compact wooden grip, both swept along the X axis.
function handle(T,g,name,sections,n,choose,material,basic){
  const p=[],c=[],idx=[];
  for(let i=0;i<sections.length;i++){
    const [x,y,h,w]=sections[i];
    for(let j=0;j<n;j++){
      const a=j*TAU/n,color=choose(i,a,x);
      p.push(x,y+h*Math.cos(a),w*Math.sin(a));c.push(color.r,color.g,color.b);
    }
  }
  for(let i=0;i<sections.length-1;i++)for(let j=0;j<n;j++){
    const a=i*n+j,b=i*n+(j+1)%n;idx.push(a,b,a+n,b,b+n,a+n);
  }
  for(const side of [0,1]){
    const row=side?sections.length-1:0,base=row*n,center=p.length/3;
    const [x,y]=sections[row], color=choose(row,0,x);
    p.push(x,y,0);c.push(color.r,color.g,color.b);
    for(let j=0;j<n;j++){const a=base+j,b=base+(j+1)%n;side?idx.push(center,a,b):idx.push(center,b,a);}
  }
  return surface(T,g,name,p,c,idx,material,basic);
}

function ladle(T,basic){
  const group=new T.Group();group.name='Vá canh cán gỗ';
  const dark=new T.Color(0x767b80),polish=new T.Color(0xc4cbce),steel=new T.Color(0x9da6ac);
  const mat=new T.MeshStandardMaterial({vertexColors:true,roughness:basic?.76:.36,metalness:basic?0:.74,side:T.FrontSide});
  const body=[
    [.0003,0],[.012,0],[.018,.0016],[.024,.0042],[.029,.0082],[.033,.0127],
    [.036,.0179],[.0386,.0230],[.0406,.0274],[.0414,.0292],[.0411,.0300],
    [.0402,.0302],[.0390,.0298],[.0390,.0281],[.0376,.0249],[.0353,.0204],
    [.0322,.0150],[.0280,.0100],[.0232,.0065],[.0179,.0036],[.0115,.0021],[.0003,.0018]
  ];
  turned(T,group,'Bầu vá lòng sâu, thành liền',body,basic?34:56,(r,y,a,i)=>{
    const lift=clamp((y-.008)/.022)*(.0012*Math.cos(2*a+.65)+.0007*Math.cos(a+.36));
    const light=i>=13?.64+slope(a,r)*.07:.41+slope(a,r)*.11;
    let col=dark.clone().lerp(polish,clamp(light));
    if(i>=9&&i<=12)col.lerp(i===12?steel:polish,i===10?.73:.47);
    if(basic)col.multiplyScalar(.79);
    return [r*Math.cos(a)*1.055,y+lift,r*Math.sin(a)*.976,col];
  },mat,basic);
  const nak=[
    [.0315,.0131,.0010,.0067],[.036,.0191,.00125,.0070],[.040,.0268,.00160,.0069],
    [.046,.0350,.0021,.0062],[.054,.0435,.0024,.0057],[.066,.0523,.0023,.0055],
    [.082,.0586,.0022,.0054],[.101,.0635,.00215,.0053],[.121,.0696,.0021,.0054],
    [.144,.0779,.0022,.0055],[.154,.0810,.0024,.0052],[.164,.083,.0023,.0046]
  ];
  handle(T,group,'Cổ vá kim loại uốn, đầu tán',nak,basic?8:14,(i,a)=>steel.clone().lerp(polish,.21+.25*Math.cos(a)),mat,basic);
  const ferrule=[
    [.143,.0774,.0055,.0066],[.145,.0781,.0081,.0090],[.148,.0792,.0084,.0093],
    [.150,.0798,.0077,.0088],[.157,.0818,.0079,.0090],[.159,.0824,.0085,.0095],
    [.162,.0833,.0083,.0094],[.164,.0838,.0072,.0086]
  ];
  handle(T,group,'Khoen kim loại hai gờ ở mối nối cán',ferrule,basic?11:18,(i,a)=>
    (i===1||i===2||i===5||i===6?polish:dark).clone().lerp(steel,.20+.10*Math.cos(a)).multiplyScalar(basic?.83:1),mat,basic);
  const grip=[
    [.158,.0822,.0063,.0078],[.164,.0842,.0069,.0087],[.177,.0877,.0074,.0096],
    [.198,.0932,.0080,.0101],[.220,.0984,.0081,.0103],[.241,.1029,.0079,.0103],
    [.259,.1060,.0078,.0100],[.273,.1083,.0075,.0095],[.281,.1095,.0066,.0083],
    [.286,.1102,.0048,.0060],[.289,.1103,.0007,.0010]
  ];
  const wood=new T.Color(0x98643f),vein=new T.Color(0x673f25),glow=new T.Color(0xb88357);
  const woodMat=new T.MeshStandardMaterial({vertexColors:true,roughness:.72,side:T.FrontSide});
  handle(T,group,'Tay cầm gỗ bo tròn',grip,basic?12:22,(i,a,x)=>{
    const grain=.35+.16*Math.sin(8*a+x*39)+.13*Math.sin(a*14.1-x*73)+.057*Math.cos(a*17+x*396);
    return wood.clone().lerp(vein,clamp(grain)).lerp(glow,.16+.11*Math.cos(a+.8));
  },woodMat,basic);
  const rivetMat=new T.MeshStandardMaterial({color:0xd1d1c6,roughness:.49,metalness:basic?0:.47});
  for(const z of [-.0043,.0043]){
    const washer=add(T,group,'Viền chân đinh tán',new T.SphereGeometry(.00268,basic?8:12,6),new T.MeshStandardMaterial({color:0x7e8587,roughness:.66}),[.0357,.02055,z]);
    washer.scale.set(1.08,.42,.96);washer.rotation.z=.52;
    const dot=add(T,group,'Đầu đinh tán bên trong bầu vá',new T.SphereGeometry(.00245,basic?8:12,6),rivetMat,[.0354,.0213,z]);
    dot.scale.set(1.08,.60,.96);dot.rotation.z=.52;
  }
  const brass=new T.MeshStandardMaterial({color:0xb89b67,roughness:.49,metalness:basic?0:.43});
  const end=add(T,group,'Thân chốt đồng xuyên cán',new T.CylinderGeometry(.00215,.00215,.0207,basic?8:14),brass,[.253,.105,0]);
  end.rotation.x=Math.PI*.5;
  for(const side of [-1,1]){
    const crown=add(T,group,'Mặt đinh đồng ở cán',new T.SphereGeometry(.0029,basic?8:12,6),brass,[.253,.105,side*.0103]);
    crown.scale.z=.30;
  }
  const upperRivet=add(T,group,'Đinh khóa cán và cổ vá',new T.SphereGeometry(.00265,basic?8:12,6),brass,[.168,.0910,0]);
  upperRivet.scale.y=.42;
  group.updateMatrixWorld(true);
  const bounds=new T.Box3().setFromObject(group,true),mid=bounds.getCenter(new T.Vector3());
  for(const o of group.children){o.position.x-=mid.x;o.position.z-=mid.z;o.position.y-=bounds.min.y;}
  return group;
}
function slope(a,r){return .54*Math.cos(a*4-r*201)+.38*Math.sin(a*11+r*622)+.12*Math.cos(a*25-r*480);}

export function build(THREE,id,{basic=false}={}){
  if(id==='mam-nhom')return tray(THREE,basic);
  if(id==='va-canh')return ladle(THREE,basic);
  throw Error('Unknown serving model '+id);
}
