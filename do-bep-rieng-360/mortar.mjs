/* A carved stone mortar. Dimensions in meters; atlas charts use arc length and planar caps. */
const TAU=Math.PI*2, W=1024,H=1024, LO=6, HI=655, CY=834, CUT=674;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const lerp=(a,b,t)=>a+(b-a)*t;
function sm(x,a,b){const t=clamp((x-a)/(b-a));return t*t*(3-2*t);}
function hash(x,y,z){
 let h=Math.imul(x,374761393)^Math.imul(y,668265263)^Math.imul(z,1442695041);
 h=Math.imul(h^(h>>>13),1274126177);
 return ((h^(h>>>16))>>>0)/4294967295;
}
function noise(x,y,z){
 const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z),a=x-i,b=y-j,c=z-k;
 const u=a*a*(3-2*a),v=b*b*(3-2*b),w=c*c*(3-2*c);
 const p=lerp(lerp(hash(i,j,k),hash(i+1,j,k),u),lerp(hash(i,j+1,k),hash(i+1,j+1,k),u),v);
 const q=lerp(lerp(hash(i,j,k+1),hash(i+1,j,k+1),u),lerp(hash(i,j+1,k+1),hash(i+1,j+1,k+1),u),v);
 return lerp(p,q,w);
}
function gaussian(x){return Math.exp(-x*x);}
function around(a,b){return Math.atan2(Math.sin(a-b),Math.cos(a-b));}
const profile=[
 [.047,.0058],[.050,.0057],[.052,.0048],[.0534,.0024],[.0549,0],[.0614,0],
 [.0649,.0007],[.0688,.0031],[.0725,.0065],[.0756,.0110],[.0790,.0166],[.0816,.0224],
 [.0848,.0301],[.0881,.0392],[.0916,.0502],[.0942,.0603],[.0963,.0711],[.0977,.0804],
 [.0986,.0901],[.0992,.0971],[.0991,.1030],[.0983,.1078],[.0965,.1101],
 [.0935,.1120],[.0897,.11285],[.0856,.1130],[.0814,.1128],[.0770,.1122],
 [.0731,.1111],[.0704,.1098],[.0695,.1084],[.0690,.1058],[.0688,.1025],
 [.0681,.0977],[.0675,.0921],[.0659,.0842],[.0636,.0761],[.0610,.0683],
 [.0580,.0606],[.0541,.0532],[.0495,.0472],[.0442,.0425],[.0374,.0387]
];
const dists=[0];
for(let i=1;i<profile.length;i++)dists.push(dists[i-1]+Math.hypot(profile[i][0]-profile[i-1][0],profile[i][1]-profile[i-1][1]));
const arc=dists.at(-1);
const chips=[[.21,.105,.0011],[1.44,.066,.00072],[2.92,.095,.00122],[4.31,.081,.00147],[5.48,.082,.00088]];
const pitList=[
 [.44,.078,.062,.0038,.0011],[.86,.048,.053,.0039,.00108],[.13,.066,.047,.0039,.00086],
 [.58,.090,.04,.0027,.00065],[5.84,.071,.054,.00355,.00087]
].map(v=>[...v,false]);
for(let i=0;i<46;i++){
 const u=hash(i,28,96),v=hash(23,i,39),w=hash(37,i,93),c=hash(5,97,i);
 const inner=i>=30;
 pitList.push([u*TAU,(inner?.061:.019)+v*(inner?.040:.080),.020+.055*w,.00115+.00295*c,.00026+.00077*w,inner]);
}
function dent(a,y,inner){
 let p=0,h=0;
 for(const [aa,yy,aw,yw,depth,kind] of pitList){
  if(inner!==kind||Math.abs(y-yy)>yw*1.42)continue;
  const da=around(a,aa)/aw,dy=(y-yy)/yw,v=da*da+dy*dy;
  if(v<1){const hit=(1-v)**1.55;p=Math.max(p,hit);h=Math.max(h,hit*depth);}
 }
 return [p,h];
}
function interpretr(r,y,k){
 return {inside:k>31,lip:sm(k,20,23)*(1-sm(k,29,32)),
  hand:sm(y,.014,.032)*sm(r,.038,.055)*(1-sm(k,38.9,42)),
  wear:Math.max(sm(k,21.8,24.1)*(1-sm(k,29,33.6)),sm(k,30.2,34.2)*(.25+.43*sm(k,35.8,41.3)))};
}
function surface(a,r,y,k,basic){
 const {inside,lip,hand}=interpretr(r,y,k);
 const p=dent(a,y,inside)[1];
 const x=r*Math.sin(a),z=r*Math.cos(a);
 const drift=(noise(x*37+4,y*14,z*38+4)-.5)*.00155*hand;
 let chip=0;
 if(lip>0)for(const [ca,width,depth] of chips)chip=Math.max(chip,depth*(1-sm(Math.abs(around(a,ca)),0,width))*lip);
 const rr=r+drift+(inside?1:-1)*p*hand*(basic?.83:1)-.32*chip;
 const yy=y-chip;
 return [rr*Math.sin(a),yy,rr*Math.cos(a)];
}
// Each texel evaluates a stone sample in model-space, not in polar UV-space.
function grain(x,y,z,wear,inside,p,rich){
 const t=noise(x*22+4,y*35+5,z*21+4);
 const m=noise(x*111+9,y*126+7,z*104+9);
 const mineral=rich?noise(x*475+8.1,y*421+3.6,z*519+2.9):.5;
 const sand=rich?noise(x*1150+5,y*1010+2,z*1180+7):.5;
 // Smoothed wear belongs to the work surfaces, never the outside profile.
 // Mixed grain patches keep the surrounding cut stone from reading as an even-speckled laminate.
 const patch=noise(x*57+31,y*49+6,z*53+17),buff=noise(x*31+16,y*39+13,z*33+11);
 const worn=clamp(wear*(.88+.16*buff));
 const fleck=sm(mineral,.61,.82),black=1-sm(mineral,.21,.41);
 const relief=(inside?.79:1)*(1-.81*worn)*(.45+.63*sm(patch,.23,.80));
 const speck=rich?(sand-.5)*8*relief:0;
 const base=(inside?122:119)+11*(t-.5)+(rich?12:8)*(m-.5)*(1-.66*worn)+16*worn;
 const quartz=fleck*(rich?30:0)*relief,dark=black*(rich?26:0)*relief;
 const l=base+quartz-dark+speck-(rich?31:21)*p;
 const h=((m-.5)*.00010+(sand-.5)*.000075)*(1-.76*worn)+
  (quartz-1.08*dark)/57*.00024-p*.00044;
 return [l+.6+3*worn,l+1.4,l+2.2-3.1*worn,h];
}
function pathAt(s){
 let left=0,right=profile.length-1;
 while(left+1<right){let i=(left+right)>>1;if(dists[i]<s)left=i;else right=i;}
 const t=clamp((s-dists[left])/(dists[right]-dists[left])),p=profile[left],q=profile[right];
 return [lerp(p[0],q[0],t),lerp(p[1],q[1],t),left+t];
}
function atlas(T){
 const color=new Uint8Array(W*H*4),normal=new Uint8Array(W*H*4),heights=new Float32Array(W*H),scale=new Float32Array(H);
 const xstep=.00037;
 for(let y=0;y<H;y++){
  const side=y<=CUT;
  const s=clamp((y-LO)/(HI-LO))*arc;
  const [r,baseY,k]=pathAt(s), {inside,wear}=interpretr(r,baseY,k);
  scale[y]=side?TAU*r/(W-7):xstep;
  for(let x=0;x<W;x++){
   let a=(x-3)/(W-7)*TAU, g;
   if(side){
    const [xx,yy,zz]=surface(a,r,baseY,k,false);
    const p=dent(a,baseY,inside)[0]*sm(baseY,.018,.040)*(1-.7*wear)*sm(r,.040,.057);
    g=grain(xx,yy,zz,wear,inside,p,true);
   }else{
    const upper=x<W/2,cx=upper?250:754,xx=(x-cx)*xstep,zz=(y-CY)*xstep;
    const r=Math.hypot(xx,zz);
    g=grain(xx,capY(r,upper),zz,capWear(r,upper),upper,0,true);
   }
   const i=y*W+x;for(let c=0;c<3;c++)color[i*4+c]=clamp(Math.round(g[c]),0,255);
   color[i*4+3]=255;heights[i]=g[3];
  }
 }
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  const i=y*W+x, l=y*W+Math.max(0,x-1),r=y*W+Math.min(W-1,x+1),
   b=Math.max(0,y-1)*W+x,t=Math.min(H-1,y+1)*W+x;
  const dx=(heights[l]-heights[r])/(2*scale[y]),
   dy=(heights[b]-heights[t])/(2*(y<=CUT?arc/(HI-LO):xstep)),v=Math.hypot(dx,dy,1);
  const o=i*4;normal[o]=Math.round((dx/v*.5+.5)*255);normal[o+1]=Math.round((dy/v*.5+.5)*255);normal[o+2]=Math.round((1/v*.5+.5)*255);normal[o+3]=255;
 }
 function tex(bytes,name,isColor){
  const a=new T.DataTexture(bytes,W,H);
  a.name=name;if(isColor)a.colorSpace=T.SRGBColorSpace;
  a.generateMipmaps=true;a.minFilter=T.LinearMipmapLinearFilter;a.magFilter=T.LinearFilter;
  a.anisotropy=8;a.needsUpdate=true;return a;
 }
 return [tex(color,'Hạt khoáng đá xám',true),tex(normal,'Nổi hạt đá và dấu đục',false)];
}
function capY(r,top){
 if(!top)return .0058;
 return .0351+.0036*(clamp(r/.0374)**2.36);
}
function capWear(r,top){return top?.68+.16*(1-sm(r,.012,.0374)):0;}
export function build(T,id,{basic=false}={}){
 if(id!=='coi-da')throw new Error('Unknown stone mortar');
 const out=new T.Group();out.name='Cối đá xám đục tay';out.userData.dimensions='Ø 20 × 11,3 cm; miệng lọt lòng Ø 13,8 cm';
 const n=basic?76:112, stages=[];
 for(let k=0;k<profile.length-1;k++){
  const s=dists[k],q=dists[k+1],count=Math.ceil((q-s)/(basic?.0058:.00365));
  for(let j=0;j<count;j++)stages.push(lerp(s,q,j/count));
 }
 stages.push(arc);
 const pos=[],uv=[],colors=[],idx=[];
 const color=new T.Color();
 function add(x,y,z,u,v,g){
  pos.push(x,y,z);uv.push(u,v);
  if(basic){color.setRGB(clamp(g[0]/255),clamp(g[1]/255),clamp(g[2]/255),T.SRGBColorSpace);colors.push(color.r,color.g,color.b);}
 }
 const point=(j)=>TAU*((j%n)/n);
 for(let i=0;i<stages.length;i++){
  const s=stages[i],[r,y,k]=pathAt(s), {inside,wear}=interpretr(r,y,k);
  for(let j=0;j<=n;j++){
   const a=point(j),[x,yy,z]=surface(a,r,y,k,basic);
   const p=basic?dent(a,y,inside)[0]*sm(y,.018,.040)*(1-.7*wear)*sm(r,.04,.057):0;
   add(x,yy,z,(3.5+j/n*(W-7))/W,(.5+lerp(LO,HI,s/arc))/H,basic?grain(x,yy,z,wear,inside,p,false):null);
  }
  if(i>0)for(let j=0;j<n;j++){
   const a=(i-1)*(n+1)+j,b=i*(n+1)+j;idx.push(a,a+1,b,a+1,b+1,b);
  }
 }
 const capPairs=[];
 for(const top of [false,true]){
  const base=pos.length/3,cx=top?250:754, r=top?profile.at(-1)[0]:profile[0][0],
    step=.00037,p=top?stages.length-1:0;
  const capV=(r,a)=>{
   const x=r*Math.sin(a),z=r*Math.cos(a),y=capY(r,top);
   add(x,y,z,(cx+x/step+.5)/W,(CY+z/step+.5)/H,basic?grain(x,y,z,capWear(r,top),top,0,false):null);
  };
  capV(0,0);
  const nR=basic?8:14;
  for(let k=1;k<=nR;k++){
   for(let j=0;j<n;j++)capV(r*k/nR,point(j));
   if(k===1)for(let j=0;j<n;j++){
    const a=base+1+j,b=base+1+(j+1)%n;top?idx.push(base,a,b):idx.push(base,b,a);
   }else for(let j=0;j<n;j++){
    const a=base+1+(k-2)*n+j,b=base+1+(k-2)*n+(j+1)%n,c=a+n,d=b+n;
    top?idx.push(a,c,b,b,c,d):idx.push(a,b,c,b,d,c);
   }
  }
  for(let j=0;j<n;j++)capPairs.push([p*(n+1)+j,base+1+(nR-1)*n+j]);
 }
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
 if(basic)geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
 geo.setIndex(idx);geo.computeVertexNormals();
 const norms=geo.getAttribute('normal'),u=new T.Vector3(),v=new T.Vector3();
 const weld=(a,b)=>{u.fromBufferAttribute(norms,a).add(v.fromBufferAttribute(norms,b)).normalize();
  norms.setXYZ(a,u.x,u.y,u.z);norms.setXYZ(b,u.x,u.y,u.z);};
 for(let i=0;i<stages.length;i++)weld(i*(n+1),i*(n+1)+n);
 for(const [a,b] of capPairs){weld(a,b);if(a%(n+1)===0)norms.setXYZ(a+n,norms.getX(a),norms.getY(a),norms.getZ(a));}
 const mat=new T.MeshStandardMaterial({color:0xffffff,vertexColors:basic,roughness:.88,metalness:0});
 mat.name='Đá mờ: thành đục sần, vành và lòng mòn';
 if(!basic){[mat.map,mat.normalMap]=atlas(T);mat.normalScale.set(.47,.47);}
 const mesh=new T.Mesh(geo,mat);mesh.name='Cối đá nguyên khối, lòng nhẵn và thành có vết đục';
 out.add(mesh);
 return out;
}
