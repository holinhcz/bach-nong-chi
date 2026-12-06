// Cào đảo lúa gỗ sân phơi, inspired by an everyday Nam Bộ tool, not a museum replica.
// Toothed head, separately modeled tines, through-mortise with hand-cut tenon and peg.
const ITER=3;
const clamp=(x,l=0,h=1)=>Math.min(h,Math.max(l,x));
const mix=(a,b,u)=>a+(b-a)*u;
const fract=n=>n-Math.floor(n);
const P=Math.PI,S=Math.sin,C=Math.cos;
function smooth2(t){return t*t*(3-2*t);}
const rand=n=>fract(Math.sin(n*19.731+3.141)*43613.337);
const oct=(a,b,r)=>[[-a+r,-b],[a-r,-b],[a,-b+r],[a,b-r],[a-r,b],[-a+r,b],[-a,b-r],[-a,-b+r]];
function buf(T,pos,idx,uv,col){
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos.flat(),3));g.setAttribute('uv',new T.Float32BufferAttribute(uv.flat(),2));
 if(col)g.setAttribute('color',new T.Float32BufferAttribute(col.flat(),3));
 g.setIndex(idx);g.computeVertexNormals();return g;
}
function woodAtlas(T,kind){
 const W=256,H=512,seed=9+kind*4.15;const d=new Uint8Array(W*H*4), base=[[156,109,65],[161,115,72],[158,112,70],[144,100,60]][kind];
 const hash=(x,y)=>rand(x+57*y+seed*17);
 function ns(x,y){
  const i=Math.floor(x), j=Math.floor(y), s=smooth2(fract(x)), t=smooth2(fract(y));return mix(mix(hash(i,j),hash(i+1,j),s),mix(hash(i,j+1),hash(i+1,j+1),s),t)-.5;
 }
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  const u=x/W,v=y/H, bend=.009*S(7*v+seed)+.005*S(20*v+u*3.17+seed)+.005*ns(u*6,v*3);
  const kx=kind===0?.62:.31,ky=kind===0?.68:.23,ax=u-kx,ay=(v-ky)*.21;
  const swirl=kind<2?.013*Math.exp(-(ax*ax+ay*ay)*170)*S(Math.hypot(ax,ay)*56+v*2):0;
  const U=u+bend+swirl,V=v+.07*ns(u*5,v*6);
  let grain=8.8*ns(U*27,V*4)+7.4*ns(U*89,V*8)+5.6*ns(U*147,V*17)+10.1*ns(U*9,V*3);
  grain+=1.55*S((U*97+V*.4)*2*P)+.83*S((U*157+V*1.1)*2*P)+2.75*ns(u*255,v*303);
  if(kind===0||kind===1){
   const knot=Math.exp(-(ax*ax*3200+ay*ay*1100));
   grain-=13*knot*(.64+.36*S(60*V+80*U));
  }
  if(kind===3)grain=9.4*S((Math.hypot((u-.5)*1.38,(v-.5)*1.11)+.015*ns(u*4,v*4))*103+seed)+6*ns(u*33,v*26);
  let i=(x+y*W)*4;d[i]=clamp(base[0]+grain,0,255);d[i+1]=clamp(base[1]+grain*.84,0,255);d[i+2]=clamp(base[2]+grain*.6,0,255);d[i+3]=255;
 }
 const a=new T.DataTexture(d,W,H,T.RGBAFormat);a.colorSpace=T.SRGBColorSpace;a.magFilter=T.LinearFilter;a.minFilter=T.LinearMipmapLinearFilter;a.generateMipmaps=true;a.needsUpdate=true;a.name=['Gỗ thanh ngang – vân dọc','Gỗ cán – vân theo chiều cán','Gỗ răng – vân theo chân','Gỗ đầu cắt và chốt – thớ ngang'][kind];return a;
}
const variants={};
export function build(T,id,{basic=false}={}){
 const r=new T.Group();r.name=id||'cao-phoi-lua';
 const meshes=[], V=(...a)=>new T.Vector3(...a);
 const mk=(n,c,kind,roughness=.74)=>{
  const color=new T.Color(c), opts={color,vertexColors:true};
  const m=basic?new T.MeshBasicMaterial(opts):new T.MeshStandardMaterial({...opts,roughness,metalness:0});
  if(!basic&&ITER>=3&&kind>=0){if(!variants[kind])variants[kind]=woodAtlas(T,kind);m.map=variants[kind];m.color.set('#ffffff');}
  m.name=n;return m;
 };
 const body=mk('Gỗ thanh cào – dọc thớ','#986938',0);
 const hand=mk('Gỗ cán đã lên nước','#a17044',1,.72);
 const end=mk('Mặt đầu gỗ cắt ngang','#926341',3,.81);
 const tineMat=mk('Gỗ răng cào','#9b6f43',2);
 const inner=mk('Gỗ trong lỗ đục','#5d432d',-1,.88);
 const stop=mk('Gỗ cọc ghim','#89603f',3,.82);
 function group(n){const g=new T.Group();g.name=n;r.add(g);return g;}
 const xhead=group('Thanh ngang và lỗ mộng'),xhand=group('Cán gỗ đẽo tay'),teeth=group('Răng ngắn gom và đảo thóc'),pegs=group('Chốt đóng mộng và nêm');
 const headZ=-.620;
 const count=ITER>=3?10:ITER>=1?14:11;
 const tx=Array.from({length:count},(_,i)=>(i-(count-1)/2)*(ITER>=3?.0623:ITER>=1?.0484:.060)+(ITER>=3?(rand(i+47)-.5)*.0015:0));
 const beamL=ITER>=3?.319:ITER>=1?.368:.382, top=.112,bottom=ITER>=1?.052:.059, front=headZ-.030,rear=headZ+.022;
 function add(g,name,geo,m){const o=new T.Mesh(geo,m);o.name=name;g.add(o);meshes.push(o);return o;}
 const vcol=(f,n=1)=>[clamp(f),clamp(n*f+(1-n)),clamp(f)];
 function face(poly,holes,lift,normal,UV,m,g,n, vc){
  const vector=p=>new T.Vector2(...p), p=[...poly,...holes.flat()], idx=T.ShapeUtils.triangulateShape(poly.map(vector),holes.map(q=>q.map(vector)));
  const pos=p.map(lift), norm=V(...normal),check=idx.find(t=>t.length===3);
  if(!check)return null;
  const D=V(...pos[check[1]]).sub(V(...pos[check[0]])).cross(V(...pos[check[2]]).sub(V(...pos[check[0]])));
  const rotated=D.dot(norm)>0?idx.flat():idx.flatMap(t=>[t[0],t[2],t[1]]);
  return add(g,n,buf(T,pos,rotated,p.map(UV),p.map(a=>vcol(vc?vc(a):1))),m);
 }
 function quad(g,n,p,no,uv,m,fc=1){
  const cross=V(...p[1]).sub(V(...p[0])).cross(V(...p[2]).sub(V(...p[0])));const orient=cross.dot(V(...no))>=0?[0,1,2,0,2,3]:[0,2,1,0,3,2];
  return add(g,n,buf(T,p,orient,uv,p.map((p,i)=>vcol(typeof fc==='number'?fc:fc(p,i)))),m);
 }
 const zt=.026, center=(front+rear)/2, L=(beamL+ITER*.00001), bevel=ITER>=1?.0025:.001;
 const outline=(inset=0)=>oct(L-inset,zt-inset,.0100-inset*.33).map(p=>[p[0],p[1]+center]);
 const op=outline(0), ip=outline(bevel);
 const ringY=(y,tight)=>oct(tight?.0065:.0067,tight?.0066:.0071,.0010).map(p=>[p[0],p[1]+headZ-.002*(top-y)/(top-bottom)]);
 const pegX=ITER>=2?.0005:0, pegZ=headZ-.0046;
 const woodUVXZ=([x,z])=>[clamp(.07+(z-front)/.063),.04+(x+L)/(2*L)*.913];
 const holeTx=(xx,Y,tight)=>ringY(Y,tight).map(p=>[p[0]+xx,p[1]]);
 const pegHole=Array.from({length:11},(_,i)=>[pegX+.0033*C(i*2*P/11),pegZ+.0033*S(i*2*P/11)]);
 for(const Y of [bottom,top]){
  const holes=ITER>=2?[...tx.map(x=>holeTx(x,Y,Y===top)),pegHole]:[];
  face(ip,holes,([x,z])=>[x,Y,z],[0,Y===top?1:-1,0],woodUVXZ,body,xhead,Y===top?'Mặt trên thanh ngang có mộng':'Mặt dưới thanh ngang');
 }
 const jointY=Z=>.0826-(Z-headZ)*.043;
 const mortise=(Z,frontSide)=>oct(frontSide?.0151:.0162,.0120,.0018).map(p=>[p[0]+.0003,p[1]+jointY(Z)]);
 for(let i=0;i<8;i++){
  const j=(i+1)%8,a=op[i],b=op[j],v=ip[i],w=ip[j], dy=top-bottom;const [ax,az]=a,[bx,bz]=b;
  const normal=[bz-az,0,ax-bx],mag=Math.hypot(...normal);normal[0]/=mag;normal[2]/=mag;
  if(i===0||i===4){
   const o=[[ax,bottom+bevel],[bx,bottom+bevel],[bx,top-bevel],[ax,top-bevel]];
   const holes=ITER>=2?[mortise(az,i===0)]:[];
   face(o,holes,([x,y])=>[x,y,az],normal,([x,y])=>[.045+.89*(y-bottom)/dy,.04+.914*(x+L)/(2*L)],body,xhead,i===0?'Mặt trước thanh có cửa mộng':'Mặt sau thanh có cửa mộng',(q)=>ITER>=3?.92+.1*smooth2(clamp((q[1]-bottom)/.027)):1);
  }else quad(xhead,Math.abs(normal[0])>.85?'Đầu gỗ xẻ ngang thớ':'Mép đầu vát',[[ax,bottom+bevel,az],[bx,bottom+bevel,bz],[bx,top-bevel,bz],[ax,top-bevel,az]],normal,[[.25,.16],[.74,.16],[.74,.86],[.25,.86]],Math.abs(normal[0])>.85?end:body);
  for(const s of [-1,1]){
   const Y0=s<0?bottom:top,Y1=Y0-s*bevel;
   quad(xhead,'Bo cạnh thanh cào',[[ax,Y1,az],[bx,Y1,bz],[w[0],Y0,w[1]],[v[0],Y0,v[1]]],[normal[0],s*.8,normal[2]],[[.045,.05+(ax+L)/(2*L)*.9],[.045,.05+(bx+L)/(2*L)*.9],[.083,.05+(w[0]+L)/(2*L)*.9],[.083,.05+(v[0]+L)/(2*L)*.9]],body,ITER>=3?(s<0?.86:.95):1);
  }
 }
 if(ITER>=2){
  const a=mortise(front,true),b=mortise(rear,false);
  for(let k=0;k<a.length;k++){
   const j=(k+1)%a.length;quad(xhead,'Thành lỗ mộng xuyên qua gỗ',[...[a[k],a[j]].map(([x,y])=>[x,y,front]),...[b[j],b[k]].map(([x,y])=>[x,y,rear])],[a[k][0]+a[j][0]-.0006,jointY(front)*-2+a[k][1]+a[j][1],0].map(v=>-v),[[0,0],[1,0],[1,1],[0,1]],inner,.94);
  }
  for(const X of tx){
   const a=holeTx(X,bottom,false),b=holeTx(X,top,true);
   for(let k=0;k<a.length;k++){
    const j=(k+1)%a.length;
    quad(xhead,'Ống mộng chân răng',[...[a[k],a[j]].map(([x,z])=>[x,bottom,z]),...[b[j],b[k]].map(([x,z])=>[x,top,z])],[(a[k][0]+a[j][0]-X*2)*-1,0,-(a[k][1]+a[j][1]-headZ*2+.004)],[[0,0],[1,0],[1,1],[0,1]],inner,.93);
   }
  }
 }
 function sweep(g,n,rows,m,opt={}){
  const N=rows.length,B=rows[0].length,pp=[],uv=[],ii=[],cc=[];
  for(let j=0;j<N;j++)for(let k=0;k<=B;k++){
   const p=rows[j][k%B];pp.push(p);uv.push([k/B,opt.v?opt.v(j,N):j/(N-1)]);cc.push(vcol(opt.tone?opt.tone(j,k%B,p):1));
  }
  const cross=(a,b,c)=>V(...pp[b]).sub(V(...pp[a])).cross(V(...pp[c]).sub(V(...pp[a])));
  const test=0,cent=rows[0].map(p=>V(...p)).reduce((S,f)=>S.add(f),V(0,0,0)).multiplyScalar(1/B);
  const sign=cross(0,1,B+1).dot(V(...pp[0]).sub(cent))>0;
  const ti=(a,b,c)=>sign?ii.push(a,b,c):ii.push(a,c,b);
  for(let j=0;j<N-1;j++)for(let k=0;k<B;k++){
   const a=j*(B+1)+k,b=a+B+1;ti(a,a+1,b+1);ti(a,b+1,b);
  }
  const o=add(g,n,buf(T,pp,ii,uv,cc),m);
  for(const j of [0,N-1]){
   const c=rows[j].map(p=>V(...p)).reduce((S,f)=>S.add(f),V(0,0,0)).multiplyScalar(1/B);
   const d=rows[j===0?1:N-2].map(p=>V(...p)).reduce((S,f)=>S.add(f),V(0,0,0)).multiplyScalar(1/B);
   const q=rows[j].concat([c.toArray()]), ind=[];
   for(let k=0;k<B;k++){const h=(k+1)%B, n=V(...q[k]).sub(c).cross(V(...q[h]).sub(c));if(n.dot(c.clone().sub(d))>0)ind.push(B,k,h);else ind.push(B,h,k);}
   const ext=rows[j].reduce((s,p)=>Math.max(s,V(...p).distanceTo(c)),0)||1;
   const d0=V(...rows[j][0]).sub(c).normalize(),nrm=c.clone().sub(d).normalize(),d1=d0.clone().cross(nrm).normalize();
   const cap=add(g,n+' – mặt đầu',buf(T,q,ind,q.map(p=>{const a=V(...p).sub(c);return [.5+.44*a.dot(d0)/ext,.5+.44*a.dot(d1)/ext]}),q.map((_,i)=>vcol(opt.tipTone?opt.tipTone(j,i):.91))),opt.capMat||end);
  }
  return o;
 }
 const tipBase=ITER>=1?.0005:.009;
 for(const [id,X] of tx.entries()){
  const aft=ITER>=1?.010+rand(id)*.003:.006;
  const tipY=ITER>=1?[0,.0013,.0007,.0019,.0011,0,.0013,.0008,.002,.0009,.0014,.0014,0,.0012][id]:tipBase;
  const R=[
   [tipY,X+.0013*(rand(id+71)-.5),headZ-.002-aft,.0041,.0059,.0019],
   [tipY+.0028,X+.0013*(rand(id+71)-.5),headZ-.002-aft+.0009,.0057,.0071,.0020],
   [.018,X+.0004*(rand(id+71)-.5),headZ-.0087,.0064,.0074,.0017],
   [.042,X,headZ-.0042,.0073,.0086,.0014],
   [bottom-.0013,X,headZ-.002,.0074,.0082,.0012],
   [bottom+.0009,X,headZ-.002,.0057,.0062,.0009],
   [top+.0007,X,headZ,.0057,.0060,.0011],
   [top+.0015,X,headZ,.0049,.0052,.0010],
  ];
  const rows=R.map(([y,x,z,a,b,c])=>oct(a,b,c).map(([u,v])=>[x+u,y,z+v]));
  sweep(teeth,'Răng gỗ '+String(id+1).padStart(2,'0'),rows,tineMat,{v:(j,N)=>clamp(rows[j][0][1]/.125),tone:(j,k)=>ITER>=3?(j===0?1.15:j===1?1.10:j===2?.995:j>4?.91:1)*(1+.018*S(id*2.3+k*.8)):1,tipTone:j=>ITER>=3?(j===0?1.2:.89):.94});
 }
 const handleEnd=ITER>=1?.882:.856;
 const start=rear-.002;
 const Y=Z=>jointY(Z)-.0007*S((Z+headZ)*1.7);
 const handle=[];
 for(let j=0;j<=44;j++){
  const t=j/44, Z=mix(start,handleEnd,t), R=ITER>=1?mix(.0167,.0156,t)+.0024*Math.exp(-(((t-.81)*4.0)**2))+.0007*S(t*9):.0164;
  const Rx=R*(.98+.04*S(t*9.23)), ry=R*(1+.027*S(t*6.9+1)), Cx=ITER>=1?.006*S(Math.PI*t*.86)+.0025*t:.0;
  const tip=ITER>=1&&t>.935?smooth2(clamp((t-.935)/.065)):0, neck=ITER>=2&&t<.030?(.12*clamp(1-t/.030)):0;
  const sy=Y(Z)+(.006*tip)-(ITER>=1?.0045*t*t*t:0);
  const row=Array.from({length:16},(_,k)=>{
   const a=k*2*P/16;
   const dx=Rx*C(a)*(1-.38*tip-.63*neck),dy=ry*S(a)*(1-.36*tip-.50*neck);
   return [Cx+dx,sy+dy,Z];
  });
  handle.push(row);
 }
 sweep(xhand,'Cán gỗ vuốt theo tay, bo đầu cầm',handle,hand,{tone:(j,k)=>ITER>=3?1+.09*Math.exp(-(((j/44-.84)*8.2)**2))*(.45+.55*S(k*2*P/16)**2):1,tipTone:j=>ITER>=3?1.04:.93});
 const tn=ITER>=2?[[front-.0020,.0141,.0103],[front+.0010,.0146,.0108],[rear-.0030,.0149,.0108],[rear+.0041,.0160,.0123],[rear+.0165,.0156,.0119]]:[[front-.0016,.009,.009],[rear+.004,.009,.009]];
 sweep(xhand,'Mộng cán vuông xuyên thanh',tn.map(([z,a,b])=>oct(a,b,.0018).map(([u,v])=>[u+.0003,jointY(z)+v,z])),hand,{tone:(j,k)=>ITER>=3?(j<3?.88:.97):1,tipTone:j=>j===0?1.07:.88});
 if(ITER>=2){
  const p=[ [bottom-.00065,.0027],[bottom+.001,.00307],[top+.0002,.00309],[top+.00185,.00274] ];
  sweep(pegs,'Chốt gỗ đóng xuyên mộng cán',p.map(([Y,b])=>Array.from({length:11},(_,k)=>[pegX+b*C(k*2*P/11),Y,pegZ+b*S(k*2*P/11)])),stop,{capMat:stop,tipTone:j=>j===0?.85:.96});
  const K=[
   [front-.0018,.0029,.0030],
   [front+.0004,.0030,.0035],
   [front+.0081,.0031,.0036]
  ];
  sweep(pegs,'Nêm gỗ khóa đầu mộng',K.map(([z,a,b])=>oct(a,b,.0007).map(([u,v])=>[u+.0066,jointY(z)+v-.0019,z])),stop,{capMat:stop,tipTone:j=>.85});
 }
 if(ITER>=3){
  // Preserve separate edited tines and outer panels, but collapse coincident material/color draw calls of the hole walls and bevel channels.
  for(const [rx,n] of [[/^(Ống mộng chân răng|Thành lỗ mộng xuyên qua gỗ)$/,'Thành trong của các lỗ mộng'],[/^Bo cạnh thanh cào$/,'Đường mép gỗ vát liên tục'],[/^Mép đầu vát$/,'Mép đầu gỗ vát']]){
   const group=xhead.children.filter(o=>rx.test(o.name));if(!group.length)continue;
   const p=[],uv=[],co=[],idx=[];
   for(const o of group){
    const g=o.geometry,base=p.length/3;
    p.push(...g.attributes.position.array);uv.push(...g.attributes.uv.array);co.push(...g.attributes.color.array);
    for(let j=0;j<g.index.count;j++)idx.push(base+g.index.getX(j));o.removeFromParent();
   }
   const gg=new T.BufferGeometry();
   gg.setAttribute('position',new T.Float32BufferAttribute(p,3));gg.setAttribute('uv',new T.Float32BufferAttribute(uv,2));gg.setAttribute('color',new T.Float32BufferAttribute(co,3));gg.setIndex(idx);gg.computeVertexNormals();
   add(xhead,n,gg,group[0].material);
  }
 }
 r.updateMatrixWorld(true);
 const bounds=new T.Box3().setFromObject(r,true);
 r.position.set(-(bounds.min.x+bounds.max.x)/2,-bounds.min.y,-(bounds.min.z+bounds.max.z)/2);
 r.updateMatrixWorld(true);
 return r;
}
