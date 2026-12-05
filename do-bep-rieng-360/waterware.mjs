/* Standalone water-storage and scooping props. Meters, Y-up. */
const TAU=2*Math.PI;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t);};
function mesh(T,group,name,p,c,i,material,basic,groups){
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(p,3));
  if(c){
    if(basic)geo.setAttribute('color',new T.Float32BufferAttribute(c,3));
    else{
      const bytes=new Uint8Array(c.length/3*4);
      for(let j=0,k=0;j<c.length;j+=3,k+=4){for(let u=0;u<3;u++)bytes[k+u]=Math.round(255*clamp(c[j+u]));bytes[k+3]=255;}
      geo.setAttribute('color',new T.BufferAttribute(bytes,4,true));
    }
  }
  geo.setIndex(i);geo.computeVertexNormals();
  if(groups)for(const g of groups)geo.addGroup(...g);
  const m=new T.Mesh(geo,material);m.name=name;m.castShadow=true;m.receiveShadow=true;group.add(m);return m;
}
function swirl(T,group,name,profile,n,vertex,surface,material,basic){
  const p=[],c=[],idx=[],groups=[];
  for(let i=0;i<profile.length;i++)for(let j=0;j<n;j++){
    const [x,y,z,color]=vertex(...profile[i],j*TAU/n,i);
    p.push(x,y,z);c.push(color.r,color.g,color.b);
  }
  let active=null;
  function row(i,mi){
    if(active===null||active[2]!==mi){active=[idx.length,0,mi];groups.push(active);}
    if(i<0||i===profile.length-1){
      const last=i>=0,base=last?n*(profile.length-1):0,pole=p.length/3;
      let y=0,rr=0,gg=0,bb=0;
      for(let j=0;j<n;j++){const u=(base+j)*3;y+=p[u+1];rr+=c[u];gg+=c[u+1];bb+=c[u+2];}
      p.push(0,y/n,0);c.push(rr/n,gg/n,bb/n);
      for(let j=0;j<n;j++){const a=base+j,b=base+(j+1)%n;last?idx.push(pole,b,a):idx.push(pole,a,b);}
      active[1]+=3*n;return;
    }
    for(let j=0;j<n;j++){
      const a=i*n+j,b=i*n+(j+1)%n;
      idx.push(a,a+n,b,b,a+n,b+n);
    }
    active[1]+=6*n;
  }
  row(-1,surface(0));
  for(let i=0;i<profile.length-1;i++)row(i,surface(i));
  row(profile.length-1,surface(profile.length-1));
  const multi=Array.isArray(material);
  return mesh(T,group,name,p,c,idx,material,basic,multi?groups:null);
}
function jar(T,basic){
  const g=new T.Group();g.name='Lu nước gốm nâu';
  // Outside from the foot through the broad shoulder and folded rim; then back down the hollow.
  const path=[
    [.0008,.0],[.068,.0],[.138,.0],[.153,.0],[.160,.003],[.163,.009],[.165,.015],
    [.176,.018],[.192,.031],[.213,.048],[.234,.077],[.253,.113],[.269,.156],[.280,.198],
    [.287,.236],[.289,.271],[.289,.305],[.285,.340],[.276,.376],[.263,.412],[.247,.446],
    [.232,.469],[.214,.489],[.198,.508],[.190,.528],[.187,.543],
    [.189,.548],[.194,.550],[.201,.554],[.208,.559],[.212,.568],[.212,.579],
    [.209,.588],[.202,.595],[.192,.597],[.184,.594],[.178,.588],
    [.175,.579],[.175,.568],[.176,.554],[.176,.541],[.178,.525],
    [.185,.503],[.200,.485],[.217,.466],[.235,.439],[.249,.410],[.262,.372],
    [.270,.339],[.274,.304],[.275,.270],[.273,.232],[.268,.196],[.256,.155],
    [.242,.119],[.225,.085],[.208,.062],[.188,.045],[.158,.036],[.130,.032],[.088,.030],[.039,.029],[.0008,.028]
  ];
  const clay=new T.Color(0x9a5936), dry=new T.Color(0x805839), amber=new T.Color(0x84512f);
  const coffee=new T.Color(0x533323), wash=new T.Color(0x9a683e), neck=new T.Color(0x704426);
  const pottery=new T.MeshStandardMaterial({vertexColors:true,roughness:basic?.94:.76,metalness:0});
  const glaze=new T.MeshStandardMaterial({vertexColors:true,roughness:basic?.72:.46,metalness:0});
  const n=basic?42:68;
  swirl(T,g,'Thân lu rỗng và miệng vê dày',path,n,(r,y,a,i)=>{
    const interior=i>=36, base=i<7;
    const ft=smooth(.006,.08,y),rim=smooth(.525,.580,y);
    const asym=ft*(.00082*Math.sin(3*a+.7)+.00102*Math.sin(5*a+y*19)+.00053*Math.cos(a*8+y*12)+.00105*Math.cos(a+1.4));
    const forming=(base||rim>.2?0:Math.sin(y*188+.63*Math.sin(5*a))*.00064+Math.sin(y*319+1)*.00028);
    const rr=r+Math.min(1,r/.09)*(asym+forming);
    const yy=y+(.00115*Math.cos(a*3)+.00105*Math.sin(a*2+.9))*rim*Math.min(r/.16,1);
    const tone=.04*Math.cos(a*14+y*45)+.031*Math.sin(a*25-y*19)+.06*Math.sin(a*5+y*34);
    const rims=smooth(.548,.591,y);
    const fade=smooth(.133,.353,y+(.030*Math.sin(a*4)+.018*Math.cos(a*8+.4)));
    let color=clay.clone().lerp(dry,clamp(.28+.14*Math.cos(a*6+y*12)+tone));
    const warm=amber.clone().lerp(coffee,clamp(.17+.32*Math.cos(a*2.0+y*17)**2+tone));
    if(interior){
      color=coffee.clone().lerp(wash,clamp(.26+.44*smooth(.035,.54,y)+tone));
      if(y<.051)color.lerp(amber,.14);
    }else{
      color.lerp(warm,fade);
      color.lerp(wash, .12*smooth(.45,.55,y)*(1-rims));
      if(i>=27)color.lerp(neck,.37+.27*rims);
      if(y>.10&&y<.49){
        const stripe=.044*Math.sin(y*302+.9*Math.sin(a*4))+.022*Math.sin(y*535+a*3);
        color.multiplyScalar(1+stripe);
      }
    }
    return [rr*Math.cos(a),yy,rr*Math.sin(a),color];
  },i=>i>=12&&i<=54?1:0,[pottery,glaze],basic);
  return g;
}

function scoop(T,basic){
  const g=new T.Group();g.name='Gáo dừa cán tre';
  const body=new T.Group();body.name='Vỏ dừa';g.add(body);
  // Cross-section of a complete half-shell: rounded underside, natural rim and hollow inside.
  const shell=[
    [.0004,0],[.011,0],[.022,.0018],[.032,.0053],[.042,.0112],
    [.051,.0197],[.059,.0295],[.065,.0405],[.070,.053],[.0712,.0615],
    [.0712,.0662],[.0700,.0682],[.0674,.0681],[.0654,.0661],[.0650,.0617],
    [.0632,.0542],[.0594,.0443],[.0545,.0347],[.0475,.0252],[.039,.0186],
    [.028,.0138],[.017,.0106],[.007,.0092],[.0004,.009]
  ];
  const fiber=new T.Color(0x583825), outer=new T.Color(0x7e5233), patch=new T.Color(0x9d6b43);
  const inner=new T.Color(0x684225), amber=new T.Color(0xad7950), rim=new T.Color(0x66402b);
  const shellmat=new T.MeshStandardMaterial({vertexColors:true,roughness:.81,metalness:0});
  swirl(T,body,'Vỏ gáo nạo lòng, mép cắt dày',shell,basic?38:58,(r,y,a,i)=>{
    const rN=smooth(.003,.059,r),lip=smooth(.041,.067,y),inward=i>=13;
    const wobble=(.00134*Math.cos(a*3+.6)+.00078*Math.sin(a*6)+.00038*Math.cos(a*11+y*35))*rN;
    const rr=r+wobble;
    const yy=y+(.0028*Math.sin(a*3+.6)+.0013*Math.cos(a*5-.74))*lip;
    const fibre=.073*Math.cos(a*19+y*120)+.067*Math.sin(a*31+y*26)+.05*Math.sin(a*7-y*100);
    let color=outer.clone().lerp(fiber,clamp(.47+.13*Math.cos(a*5+y*31)+fibre));
    if(inward)color=inner.clone().lerp(amber,clamp(.17+.54*smooth(.01,.060,y)+fibre*.67));
    else color.lerp(patch,.12*(1-lip));
    if(i===10||i===11||i===12)color.lerp(rim,.56);
    return [rr*Math.cos(a),yy,rr*Math.sin(a)*.955,color];
  },()=>0,shellmat,basic);
  const han=new T.Group();han.name='Cán tre và nút lạt';g.add(han);
  const bamboo=[
    [.059,.061,.0065,.0062],[.071,.062,.0082,.0072],[.086,.066,.0094,.0083],
    [.107,.072,.0102,.0088],[.129,.078,.0105,.0091],[.152,.082,.0103,.0087],
    [.181,.087,.0102,.0084],[.220,.093,.0095,.0080],[.251,.097,.0095,.0080],
    [.264,.099,.0100,.0085],[.269,.0997,.0095,.0081],[.303,.104,.0091,.0076],
    [.337,.109,.0087,.0073],[.371,.113,.0083,.0070],[.379,.1131,.0074,.0061],
    [.384,.1134,.0043,.0036],[.385,.1134,.0002,.00017]
  ];
  const hc=[],xyz=[],fs=[],hn=basic?12:22;
  const brown=new T.Color(0x8f6538), golden=new T.Color(0xccac66), node=new T.Color(0xa18048);
  for(let i=0;i<bamboo.length;i++){
    const [x,y,rh,rw]=bamboo[i];
    for(let j=0;j<hn;j++){
      const a=j*TAU/hn, drift=.002*Math.sin(x*8);
      xyz.push(x,y+rh*Math.cos(a),drift+rw*Math.sin(a));
      const color=brown.clone().lerp(golden,clamp(.57+.18*Math.cos(a*11+.1*i)+.12*Math.sin(a*15-i*.19)));
      if(i===9||i>=14)color.lerp(node,i===9?.54:.43);
      hc.push(color.r,color.g,color.b);
    }
  }
  for(let i=0;i<bamboo.length-1;i++)for(let j=0;j<hn;j++){
    const a=i*hn+j,b=i*hn+(j+1)%hn;
    fs.push(a,b,a+hn,b,b+hn,a+hn);
  }
  const cap=xyz.length/3;
  xyz.push(.059,.061,.002*Math.sin(.059*8));hc.push(brown.r,brown.g,brown.b);
  for(let j=0;j<hn;j++)fs.push(cap,(j+1)%hn,j);
  const end=xyz.length/3,ei=(bamboo.length-1)*hn;
  xyz.push(.385,.1134,.002*Math.sin(.385*8));hc.push(node.r,node.g,node.b);
  for(let j=0;j<hn;j++)fs.push(end,ei+j,ei+(j+1)%hn);
  mesh(T,han,'Cán tre vuốt nhọn ở mộng',xyz,hc,fs,new T.MeshStandardMaterial({vertexColors:true,roughness:.86}),basic);
  const lashing=new T.MeshStandardMaterial({color:0x977443,roughness:.97});
  const knotmat=new T.MeshStandardMaterial({color:0x785831,roughness:.97});
  function tube(name,pts,r,mat=lashing,s=25){
    const curve=new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(...p)),false,'centripetal');
    const item=new T.Mesh(new T.TubeGeometry(curve,basic?(s>=40?42:Math.min(s,13)):s,r,basic?5:7,false),mat);
    item.name=name;item.castShadow=true;item.receiveShadow=true;han.add(item);
  }
  const tpts=[];
  for(let i=0;i<=48;i++){
    const t=i/48,x=.064+t*.032,a=t*TAU*5.1-.67;
    tpts.push([x,.061+(x-.064)*.285+.0109*Math.cos(a),.0021+.0101*Math.sin(a)]);
  }
  tube('Năm vòng lạt giữ mộng gáo',tpts,.0012,lashing,basic?48:84);
  for(const sign of [-1,1]){
    tube('Lạt xuyên mép vỏ dừa',[
      [.054,.054,sign*.014],[.062,.062,sign*.015],
      [.070,.071,sign*.0127],[.079,.074,sign*.009],
      [.092,.070,sign*.0053]
    ],.00114,lashing,13);
    const dot=new T.Mesh(new T.SphereGeometry(.0025,basic?6:10,6),knotmat);
    dot.position.set(.057,.055,sign*.014);dot.scale.set(.67,.76,1);dot.name='Nút chốt trong vỏ';han.add(dot);
  }
  tube('Đầu lạt thắt so le',[[.089,.078,.0068],[.094,.080,.0114],[.098,.076,.0147],[.105,.074,.0151]],.00115,knotmat,12);
  tube('Mối lạt gấp về cán',[[.094,.079,.0096],[.099,.081,.0064],[.103,.080,.0030]],.00115,lashing,10);
  g.updateMatrixWorld(true);
  const bounds=new T.Box3().setFromObject(g,true);
  const cx=(bounds.min.x+bounds.max.x)*.5,cz=(bounds.min.z+bounds.max.z)*.5;
  for(const x of [body,han]){x.position.x-=cx;x.position.z-=cz;x.position.y-=bounds.min.y;}
  return g;
}

export function build(THREE,id,{basic=false}={}){
  if(id==='lu-nuoc')return jar(THREE,basic);
  if(id==='gao-dua')return scoop(THREE,basic);
  throw Error('Unknown waterware model '+id);
}
