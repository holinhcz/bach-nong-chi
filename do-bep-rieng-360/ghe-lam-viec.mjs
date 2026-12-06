// Gỗ Nam Bộ: chair for a 0.75 m writing desk, armless and facing +Z. No floors or external files.
const P=Math.PI;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const mix=(a,b,t)=>a+(b-a)*t;
const ease=t=>t*t*(3-2*t);
const frac=t=>t-Math.floor(t);
const cache=new WeakMap();
function wood(T,type){
 let o=cache.get(T);if(!o){o={};cache.set(T,o);}if(o[type])return o[type];
 const W=256,H=512,d=new Uint8Array(W*H*4);
 const seed=type==='end'?2.1:type==='seat'?4.7:8.5;
 const hash=(x,y)=>frac(Math.sin(x*17.143+y*116.19+seed)*43918.341);
 function n(x,y){const i=Math.floor(x),j=Math.floor(y),f=ease(frac(x)),g=ease(frac(y));return mix(mix(hash(i,j),hash(i+1,j),f),mix(hash(i,j+1),hash(i+1,j+1),f),g)-.5;}
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){
  const u=i/W,v=j/H,du=u-(type==='seat'?.43:.70),dv=(v-.64)*.155;
  const kernel=Math.exp(-680*(du*du+dv*dv));
  const U=u+.0082*Math.sin(3.65*v+seed)+.0053*Math.sin(12*v+4*u+seed)+.003*n(u*5,v*8)
    +.021*kernel*Math.sin(38*Math.hypot(du,dv)+v*2.5);
  let k=11*n(U*15,v*4)+10*n(U*48,v*6)+6.5*n(U*126,v*9)+4*n(U*209,v*20)
   +1.75*Math.sin((U*166+v*.8)*P*2)+2.5*n(u*303,v*320)-8*kernel;
  if(type==='end'){const x=u-.56,y=(v-.45)*1.08;const a=Math.hypot(x*1.18,y);k=10*Math.sin(a*107+2.2*n(u*9,v*9))+4*n(u*35,v*38);}
  const r=(i+j*W)*4;d[r]=clamp(161+k,0,255);d[r+1]=clamp(112+k*.88,0,255);d[r+2]=clamp(73+k*.68,0,255);d[r+3]=255;
 }
 const a=new T.DataTexture(d,W,H,T.RGBAFormat);
 a.colorSpace=T.SRGBColorSpace;a.magFilter=T.LinearFilter;a.minFilter=T.LinearMipmapLinearFilter;a.generateMipmaps=true;
 a.name={long:'Gỗ dầu màu nâu ấm – vân dọc',end:'Vân đầu gỗ cắt ngang',seat:'Vân dọc tấm mặt ghế'}[type];
 a.needsUpdate=true;o[type]=a;return a;
}
export function build(T,id,{basic=false,light=false}={}){
 const root=new T.Group();root.name=id||'ghe-lam-viec';
 const raw=!!basic, simple=raw||light;
 const G=(p,name)=>{const g=new T.Group();g.name=name;p.add(g);return g;};
 const frames=G(root,'Khung ghế gỗ thật'), seat=G(root,'Mặt ghế gỗ ghép ba tấm'), back=G(root,'Tựa lưng và mộng đứng'), pins=G(root,'Chốt gỗ mộc');
 const v=(p)=>new T.Vector3(...p);
 const material=(name,c,type='long',r=.62)=>{
  const m=raw?new T.MeshBasicMaterial({color:c,vertexColors:true}):new T.MeshStandardMaterial({color:c,vertexColors:true,roughness:r,metalness:0});
  if(!simple){m.map=wood(T,type); // neutral tint on top of the physically colored image
   const C=new T.Color(c);m.color.setRGB(.95+.05*C.r,.91+.07*C.g,.86+.11*C.b);
  }
  m.name=name;return m;
 };
 const dark=material('Gỗ khung ghế màu mật sẫm','#98653c');
 const post=material('Gỗ chân và trụ tựa liên tục','#a76f47','long',.65);
 const rail=material('Gỗ thanh ngang giữ mộng','#9f6b44');
 const slab=material('Gỗ nan tựa uốn nhẹ','#ac784e','long',.57);
 const end=material('Đầu gỗ ghép và chân xẻ','#875635','end',.72);
 const plug=material('Chốt mộng gỗ màu sẫm nhẹ','#835634','end',.68);
 const planks=['#ae7c50','#a87349','#b17b50'].map((c,i)=>material('Mặt ghế ván '+(i+1)+' dọc thớ',c,'seat',.56+i*.017));
 function add(p,n,pos,idx,uv,colors,mats,gaps){
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos.flat(),3));g.setAttribute('uv',new T.Float32BufferAttribute(uv.flat(),2));
  g.setAttribute('color',new T.Float32BufferAttribute(colors.flat(),3));g.setIndex(idx);g.computeVertexNormals();
  if(gaps)for(const [a,b,k] of gaps)g.addGroup(a,b,k);
  const o=new T.Mesh(g,mats);o.name=n;p.add(o);return o;
 }
 function tint(t){return [clamp(t),clamp(t*.985+.015),clamp(t*.96+.04)];}
 function rr(a,b,r){
  r=Math.min(r,a*.72,b*.72);
  const pts=[];
  for(let j=0;j<4;j++){
   const start=-P/2+j*P/2, sx=(j===0||j===1)?1:-1, sy=(j===1||j===2)?1:-1, ox=sx*(a-r),oy=sy*(b-r);
   for(let k=0;k<=3;k++){const an=start+k*P/6;pts.push([ox+r*Math.cos(an),oy+r*Math.sin(an)]);}
  }
  return pts;
 }
 function stock(p,n,axis,sections,m=dark,opt={}){
  const S=sections.length,N=16,pos=[],uv=[],cc=[],idx=[];
  const point=(s,a,b)=>axis==='Y'?[s[0]+a,s[1],s[2]+b]:axis==='X'?[s[0],s[1]+b,s[2]+a]:[s[0]+a,s[1]+b,s[2]];
  const centers=sections.map(s=>s.slice(0,3));
  for(let j=0;j<S;j++){
   const s=sections[j],h=j/(S-1),R=rr(s[3],s[4],s[5]??.0032);
   for(let k=0;k<=N;k++){
    const [a,b]=R[k%N];pos.push(point(s,a,b));uv.push([.03+.94*k/N,.02+.958*h]);
    const base=(opt.tone??.91)+.048*Math.sin((opt.seed??1)+h*P)*(.45+.55*Math.cos(k*P/8)**2);
    cc.push(tint(base+(opt.wear&&j===0?.035:0)));
   }
  }
  const tri=(a,b,c,expected)=>{
   const A=v(pos[a]),cr=v(pos[b]).sub(A).cross(v(pos[c]).sub(A));
   if(cr.dot(v(expected))>=0)idx.push(a,b,c);else idx.push(a,c,b);
  };
  for(let j=0;j<S-1;j++)for(let k=0;k<N;k++){
   const a=j*(N+1)+k,b=a+N+1;
   const mid=pos[a].map((u,i)=>u+.48*(pos[a+1][i]-u)-centers[j][i]);
   tri(a,a+1,b+1,mid);tri(a,b+1,b,mid);
  }
  const cut=idx.length;
  for(const j of [0,S-1]){
   const s=sections[j],R=rr(s[3],s[4],s[5]??.0032),off=pos.length;pos.push(centers[j]);
   uv.push([.50,.50]);cc.push(tint(opt.wear&&j===0?.89:.90));
   for(const [a,b] of R){pos.push(point(s,a,b));uv.push([.5+a/(s[3]*2.22),.5+b/(s[4]*2.22)]);cc.push(tint(opt.wear&&j===0?.87:.92));}
   const expect=centers[j].map((x,k)=>x-centers[j===0?1:S-2][k]);
   for(let k=0;k<N;k++)tri(off,off+k+1,off+(k+1)%N+1,expect);
  }
  return add(p,n,pos,idx,uv,cc,[m,opt.end??end],[[0,cut,0],[cut,idx.length-cut,1]]);
 }
 const sides=[-1,1];
 for(const s of sides){
  const side=s<0?'trái':'phải';
  stock(frames,'Chân trước '+side,'Y',[
   [s*.199,0,.213,.016,.017,.0026],[s*.199,.003,.213,.0187,.019,.0027],
   [s*.197,.060,.211,.020,.0202,.0032],[s*.191,.173,.205,.0214,.022,.0032],
   [s*.187,.333,.192,.0235,.023,.0036],[s*.188,.404,.187,.0235,.0228,.0038],
   [s*.189,.427,.185,.022,.022,.0034]
  ],post,{wear:true,seed:1+s*.2});
  stock(frames,'Trụ liền chân sau và tựa '+side,'Y',[
   [s*.191,0,-.237,.0165,.016,.0026],[s*.191,.003,-.237,.019,.018,.0026],
   [s*.191,.068,-.229,.0199,.0197,.003],[s*.190,.167,-.216,.022,.0215,.0034],
   [s*.184,.322,-.193,.024,.023,.0035],[s*.177,.412,-.190,.0242,.0231,.0036],
   [s*.175,.463,-.197,.023,.022,.0036],[s*.174,.558,-.206,.0217,.0215,.0036],
   [s*.180,.640,-.210,.020,.0192,.0032],[s*.188,.744,-.219,.019,.0186,.003],
   [s*.193,.846,-.235,.0185,.018,.003],[s*.194,.913,-.249,.0183,.0167,.0040],
   [s*.194,.929,-.250,.016,.0142,.0048],[s*.194,.931,-.250,.010,.0096,.0047]
  ],post,{wear:true,seed:2-s*.3});
  stock(frames,'Yếm đỡ mặt ghế bên '+side,'Z',[
   [s*.178,.393,-.191,.0115,.026,.0028],[s*.180,.394,-.160,.0137,.028,.003],
   [s*.182,.394,-.064,.0129,.030,.0034],[s*.183,.394,.058,.0129,.030,.0034],
   [s*.187,.393,.152,.0137,.028,.003],[s*.188,.393,.190,.0115,.026,.0028]
  ],rail,{seed:s+.82});
  stock(frames,'Giằng thấp bên '+side,'Z',[
   [s*.190,.165,-.218,.012,.010,.0025],[s*.190,.165,-.187,.014,.013,.003],
   [s*.192,.164,-.018,.013,.0135,.003],[s*.192,.166,.170,.014,.013,.003],
   [s*.191,.169,.201,.012,.010,.0025]
  ],dark,{seed:3+s*.4});
 }
 stock(frames,'Yếm trước đỡ mép mặt ghế','X',[
  [-.188,.391,.184,.0134,.028,.0030],[-.161,.392,.184,.015,.0305,.0037],
  [-.094,.392,.184,.0153,.0315,.0037],[0,.392,.184,.0155,.0320,.0040],
  [.094,.392,.184,.0153,.0315,.0037],[.161,.392,.184,.015,.0305,.0037],[.188,.391,.184,.0134,.028,.0030]
 ],rail,{seed:.2});
 stock(frames,'Yếm sau dưới mép mặt ghế','X',[
  [-.181,.393,-.189,.013,.0255,.0030],[-.155,.394,-.184,.0149,.0285,.0034],
  [0,.393,-.182,.016,.029,.0034],[.155,.394,-.184,.0149,.0285,.0034],[.181,.393,-.189,.013,.0255,.0030]
 ],rail,{seed:.8});
 stock(frames,'Giằng chữ H nối hai chân giằng thấp','X',[
  [-.194,.164,-.026,.012,.0105,.0028],[-.164,.164,-.026,.014,.0128,.0035],
  [0,.1635,-.026,.014,.0128,.0033],[.164,.164,-.026,.014,.0128,.0035],[.194,.164,-.026,.012,.0105,.0028]
 ],dark,{seed:2.65});
 for(const s of sides){
  const side=s<0?'trái':'phải';
  // An inset cleat reaches the actual seat underside, connects legs/side yếm below it.
  stock(frames,'Thanh gối mặt ngồi bên '+side,'Z',[
   [s*.153,.417,-.157,.0123,.010,.0028],[s*.154,.418,-.134,.014,.011,.0032],
   [s*.156,.419,.014,.014,.011,.0032],[s*.160,.419,.138,.015,.011,.0032],
   [s*.161,.419,.158,.0125,.010,.0028]
  ],dark,{seed:1.4+s});
 }
 stock(back,'Thanh ngang dưới tựa ở vùng thắt lưng','X',[
  [-.180,.623,-.209,.014,.014,.0030],[-.159,.626,-.204,.016,.016,.0036],
  [-.079,.630,-.195,.013,.018,.0035],[0,.632,-.191,.013,.017,.0034],
  [.079,.630,-.195,.013,.018,.0035],[.159,.626,-.204,.016,.016,.0036],[.180,.623,-.209,.014,.014,.0030]
 ],rail,{seed:1.1});
 stock(back,'Đỉnh tựa gỗ uốn đẽo, đỡ ba nan','X',[
  [-.197,.898,-.248,.0126,.018,.0035],[-.181,.901,-.243,.0155,.020,.0048],
  [-.137,.909,-.237,.018,.022,.0054],[-.087,.915,-.234,.019,.025,.006],
  [-.041,.916,-.233,.0194,.0256,.0065],[0,.9165,-.232,.0195,.0261,.007],
  [.041,.916,-.233,.0194,.0256,.0065],[.087,.915,-.234,.019,.025,.006],
  [.137,.909,-.237,.018,.022,.0054],[.181,.901,-.243,.0155,.020,.0048],[.197,.898,-.248,.0126,.018,.0035]
 ],slab,{seed:1.56,tone:.95});
 for(const [d,X] of [[-1,-.105],[0,0],[1,.105]]){
  const w=d===0?.036:.0267, n=d===0?'giữa':d<0?'trái':'phải';
  stock(back,'Nan tựa lưng '+n+' cong dọc theo người','Y',[
    [X,.628,-.195,.016,.007,.0025],[X,.644,-.194,w*.87,.0092,.0033],
    [X,.690,-.190,w*.96,.0090,.0033],[X,.739,-.192,w,.0083,.0033],
    [X,.784,-.201,w*.98,.0087,.0036],[X,.826,-.213,w*.92,.0088,.0037],
    [X,.862,-.223,w*.85,.0087,.0037],[X,.896,-.232,.0155,.0070,.0026],
    [X,.905,-.234,.0145,.0066,.0024]
  ],slab,{seed:1.56+d*.6});
 }
 function panel(idx){
  const N=28,K=14, pos=[],uv=[],cc=[], ind=[];
  const rr0=[0,.027,.073,.137,.205,.282,.355,.5,.645,.718,.795,.863,.927,.973,1];
  const Ybot=.421, Ytop=.456, sideSign=idx===0?-1:idx===2?1:0;
  const w0=t=>.205+.028*Math.pow(Math.max(0,t),.74)-.012*Math.pow(1-t,18)-.009*Math.pow(t,21);
  const uB=idx===0?[-1,-.0743]:idx===1?[-.0739,.0739]:[.0743,1];
  const m=planks[idx];
  for(const upper of [true,false])for(let j=0;j<=N;j++){
   const t=j/N;
   for(let kk=0;kk<=K;kk++){
    const q=rr0[kk],W=w0(t),a=uB[0]===-1?-W:uB[0],b=uB[1]===1?W:uB[1];
    let X=mix(a,b,q);
    const xN=Math.min(1,Math.abs(X)/W), endCurve=.007*xN**3, nearBack=(1-ease(clamp(t/.15)));
    const Z=-.218+t*(.461-endCurve)+.044*ease(clamp((Math.abs(X)-.126)/.077))*nearBack;
    const c=sideSign?kk===(sideSign<0?0:K):false;
    if(!upper&&c)X-=sideSign*.004;
    else if(upper&&c)X-=sideSign*.0016;
    const frontR=ease(clamp((t-.925)/.075)), backR=ease(clamp((.058-t)/.058));
    const xR=c?1:(sideSign&&kk===(sideSign<0?1:K-1))?.26:0;
    const dish=.0084*(1-xN**2)*Math.sin(Math.PI*clamp((t+.035)*.970))**1.40;
    const Y=upper?Ytop-dish-.0088*frontR-.0045*backR-.0065*xR:Ybot+.0039*frontR+.0031*backR+.0024*xR;
    pos.push([X,Y,Z]);uv.push([.110+(idx*.25)+.226*q,.05+.9*t]);
    const tone=upper?(idx===0?.94:idx===1?.90:.97)-.07*xR+.04*frontR+.012*Math.sin(t*P+idx):.80+.025*Math.sin(q*P)+.05*frontR;
    cc.push(tint(tone));
   }
  }
  const len=(N+1)*(K+1);
  const quad=(a,b,c,d)=>ind.push(a,c,b,a,d,c);
  for(let j=0;j<N;j++)for(let k=0;k<K;k++){
   const a=j*(K+1)+k,b=a+K+1;
   quad(a,a+1,b+1,b);
   quad(a+len,b+len,b+1+len,a+1+len);
  }
  for(let j=0;j<N;j++){
   quad(j*(K+1),(j+1)*(K+1),(j+1)*(K+1)+len,j*(K+1)+len);
   quad((j+2)*(K+1)-1,(j+1)*(K+1)-1,(j+1)*(K+1)-1+len,(j+2)*(K+1)-1+len);
  }
  const done=ind.length;
  // Front and rear end grain are real separate UV panels, not wood stripes running around a corner.
  for(const j of [0,N]){
   const row=j*(K+1),start=pos.length;
   for(const off of [0,len])for(let i=0;i<=K;i++){pos.push(pos[row+off+i]);uv.push([.055+.89*rr0[i],off?.12:.85]);cc.push(tint(j===0?.92:.83));}
   for(let i=0;i<K;i++){const a=start+i,b=a+K+1;if(j===0)quad(a+1,a,b,b+1);else quad(a,a+1,b+1,b);}
  }
  return add(seat,'Ván mặt ghế '+['trái','giữa','phải'][idx],pos,ind,uv,cc,[m,end],[[0,done,0],[done,ind.length-done,1]]);
 }
 for(let i=0;i<3;i++)panel(i);
 for(const s of sides){
  const y0=.387, z0=.184, x0=s*.187;
  for(const [n,x,y,z] of [
   ['Chốt yếm ở mặt ngoài chân trước',s*.2107,y0,z0],
   ['Chốt yếm ở mặt ngoài chân sau',s*.2034,.392,-.190],
   ['Chốt thanh tựa trên',s*.2121,.899,-.248],
   ['Chốt thanh tựa dưới',s*.1991,.626,-.207]
  ]){
   // Use a short rounded wooden peg set into the outer face, not a protruding metal screw.
   const sections=[[x-s*.004,y,z,.0032,.0032,.0007],[x+s*.0004,y,z,.0032,.0032,.0007],[x+s*.0009,y,z,.00255,.00255,.0007]];
   stock(pins,n+(s<0?' trái':' phải'),'X',sections,plug,{seed:1.9,tone:.96,end:plug});
  }
 }
 root.updateMatrixWorld(true);
 return root;
}
