// Bè hàng: individual culms, recessed diaphragms, independent lashings and woven mat.
const palette=['#97833f','#a49a53','#7d854d','#b5a05d','#717644','#a2874d','#caba8a','#70593a','#66482a','#96714a','#b28755','#ba965e','#c6a46b','#a67e4d','#6d643b','#685032','#d0b47b','#827849','#54452d'];
const TAU=2*Math.PI;
const hash=(i,j=0)=>{const v=Math.sin(i*127.1+j*311.7+13.9)*43758.5453;return v-Math.floor(v)};
const unit=v=>{const d=Math.hypot(...v)||1;return v.map(i=>i/d)};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export function parts(){
 const all=[];let obj;const part=name=>{obj={name,v:[],f:[],m:[],uv:[]};all.push(obj)};
 function strip(rings,colors,loop=false){
  const n=rings[0].length,k=obj.v.length,d=rings.length;
  for(let j=0;j<d;j++)for(let i=0;i<n;i++){obj.v.push(rings[j][i]);obj.uv.push([i/n,j/Math.max(1,d-1)])}
  for(let j=0;j<(loop?d:d-1);j++)for(let i=0;i<n;i++){
   const a=k+j*n,b=k+((j+1)%d)*n,q=(i+1)%n;
   obj.f.push([a+i,a+q,b+q,b+i]);obj.m.push(typeof colors==='function'?colors(j,i):colors[j%colors.length]);
  }
 }
 function cap(ring,color,reverse=false){
  const k=obj.v.length,n=ring.length;const center=ring.reduce((a,b)=>a.map((v,i)=>v+b[i]/n),[0,0,0]);obj.v.push(center);obj.uv.push([.5,.5]);
  for(let i=0;i<n;i++){obj.v.push(ring[i]);obj.uv.push([.5+.5*Math.cos(TAU*i/n),.5+.5*Math.sin(TAU*i/n)])}
  for(let i=0;i<n;i++){const p=k+1+i,q=k+1+(i+1)%n;obj.f.push(reverse?[k,q,p]:[k,p,q]);obj.m.push(color)}
 }
 function culm(p,across=false){
  const {a,b,r,c,seed}=p,N=18;const cells=[];
  const recessA=Math.max(.034,Math.min((b-a)*.13,r*(.91+1.67*hash(seed,40))));
  const recessB=Math.max(.034,Math.min((b-a)*.13,r*(.68+1.83*hash(seed,41))));
  let t=a+recessA;
  while(t<b-recessB-.170){cells.push(t);t+=.31+.24*hash(seed,cells.length+6)};cells.push(b-recessB);
  const rings=[],colors=[];
  const row=(t,m,col)=>{const u=(t-a)/(b-a);const rc=r*m*(1.04-.085*u);
    rings.push(Array.from({length:N},(_,i)=>{
      const ph=i*TAU/N;const rad=rc*(1+.021*Math.sin(ph*3+seed)+.017*Math.cos(ph*5+seed));const offX=rad*Math.cos(ph),offY=rad*Math.sin(ph);
      const tooth=.006*Math.sin(3*ph+seed)+.004*Math.cos(5*ph+seed);
      const uend=Math.abs(u)<.0001?0:1,chop=.023*(hash(seed,77+uend)-.50)*Math.sin(ph)+.009*(hash(seed,88+uend)-.50)*Math.cos(ph);
      const tear=(hash(seed,101+uend)>.72?1:0)*Math.max(0,Math.sin(ph+seed))**8*-.012;
      const tremor=tooth+chop+tear;
      const z=t+(Math.abs(u)<.0001||Math.abs(u-1)<.0001?tremor:0);
      const [cx,cy]=p.xy(t);return across?[z,cy+offY,cx-offX]:[cx+offX,cy+offY,z];
    }));colors.push(col)
  };
  // Each tube has a visible wall thickness and a sealed first diaphragm, not a black hole.
  const skin=.68+(hash(seed,127)-.5)*.09,plug=.90*skin;
  row(a+recessA,plug,7);row(a+recessA*.82,plug+.022,7);row(a+.014,skin,7);row(a,skin,6);row(a,1,6);row(a+.016,1,c);
  for(let j=0;j<cells.length;j++){
    const t=cells[j],s=hash(seed,j+46),node=hash(seed,j+94)>.50?14:17;
    const wl=Math.min(.044,(t-a-.016)*.79),wr=Math.min(.025,(b-.018-t)*.78);
    row(t-wl,1,c);row(t-wl*.52,1,c);row(t-wl*.25,1.042,node);row(t+wr*.08,1.064,node);row(t+wr*.55,1.030,17);row(t+wr,1,c);
  }
  row(b-.018,1,c);row(b,1,6);row(b,skin,6);row(b-.016,skin-.02,7);row(b-recessB*(.74+.1*hash(seed,51)),plug+.011,7);row(b-recessB,plug,7);
  strip(rings,(j,i)=>colors[j]);cap(rings[0],hash(seed,4)>.65?14:7,true);cap(rings.at(-1),hash(seed,18)>.71?14:8);
 }
 function cord(path,r,c,loop=false,N=6){
  const rings=path.map((p,i)=>{
   const a=path[loop?(i+path.length-1)%path.length:Math.max(0,i-1)],b=path[loop?(i+1)%path.length:Math.min(path.length-1,i+1)];
   const t=unit(b.map((n,j)=>n-a[j])),u=unit(cross(Math.abs(t[2])>.87?[1,0,0]:[0,0,1],t)),v=cross(t,u);
   return Array.from({length:N},(_,k)=>p.map((n,j)=>n+r*(u[j]*Math.cos(k*TAU/N)+v[j]*Math.sin(k*TAU/N))))
  });
  strip(rings,[c],loop);if(!loop){cap(rings[0],c,true);cap(rings.at(-1),c)}
 }
 const culms=[];let x=-.897;
 for(let i=0;i<11;i++){
  const r=.076+.014*hash(i,19);x+=r;
  const cx=x,top=.15+.014*hash(i,1),defl=.006+.008*hash(i,3);
  const f=hash(i,4),g=hash(i,5),a=Math.min(-2.53+.023*(i-5)**2+(f-.5)*.18,-2.03-.056*hash(i,174)),b=Math.max(2.58-.013*(i-5)**2+(g-.5)*.25,2.03+.044*hash(i,176));
  const xy=z=>[cx+(f-.5)*.027*Math.sin(1.02*z+.55),top-r+defl*((z/2.6)**2)-.004*Math.sin(1.5*z+g*TAU)];
  const p={a,b,r,c:[2,4,1,0,2,5,2,3,4,1,0][i],seed:39+i,xy};culms.push(p);part('Ống tre nổi '+String(i+1).padStart(2,'0'));culm(p);x+=r+.007;
 }
 const rails=[-1.87,-.84,.84,1.82];
 for(let k=0;k<rails.length;k++){
  const z=rails[k],rh=.041+.002*(k%3),offset=.198+.004*(k%2);
  part('Đà tre ngang '+(k+1));culm({a:-1.015+.018*k,b:1.007-.012*k,r:rh,c:k%2?5:14,seed:k+70,xy:t=>[z+.006*Math.sin(t*3),offset+.006*Math.cos(t*3)]},true);
  for(let i=0;i<culms.length;i++){
   const p=culms[i],xc=p.xy(z)[0],yc=p.xy(z)[1],rt=p.r+.008,hi=offset+rh+.012-yc;
   part('Lạt quấn, đà '+(k+1)+' ống '+(i+1));
   for(let pass of [-1,1]){
    const path=Array.from({length:24},(_,n)=>{
     const ph=TAU*n/24,s=Math.sin(ph),c=Math.cos(ph);
     return [xc+rt*c,yc+(s<0?rt:hi)*s,z+pass*(.022+.047*(1-Math.max(0,s)))+.023*c];
    });
    cord(path,.0045+hash(i,k)*.0016,(i+k)%4===0?9:8,true);
   }
   const sgn=hash(i,k+71)>.54?1:-1,tw=(hash(i,83+k)-.50)*.025,crossX=xc+sgn*(.023+tw),h=offset+rh+.017;
   const knot=[[crossX-.025,h-.048,z-sgn*.052],[crossX-.014,h-.006,z-sgn*.071],[crossX+.015,h-.005,z-sgn*.041],[crossX+.019,h+.003,z-sgn*.011],[crossX+.008,h+.005,z+sgn*.029],[crossX-.018,h-.008,z+sgn*.046],[crossX-.033,h-.054,z+sgn*.058]];
   cord(knot,.004+hash(i,k+22)*.0027,i%3?9:8);
   const center=[crossX-.005, h+.005, z+(hash(i,k+9)-.5)*.032];
   cord(Array.from({length:17},(_,n)=>{const ph=1.18*TAU*n/16;
     return [center[0]+.017*Math.cos(ph),center[1]+.004*n/16+.007*Math.sin(ph),center[2]+.015*Math.sin(ph)];
   }),.0043,8);
   if(hash(i,k+17)>.48){
    cord([[crossX+.006,h+.002,z+sgn*.012],[crossX+.024,h-.005,z+sgn*.040],[crossX+.044+tw,h-.021,z+sgn*.058],[crossX+.057+tw,h-.042,z+sgn*(.078+Math.abs(tw))]],.0035,9);
   }
  }
 }
 // Small bamboo skids under the removable cargo mat keep it off water.
 for(let s of [-1,1]){
  part('Nẹp kê sàn hàng '+s);
  culm({a:-1.00,b:.99,r:.023,c:5,seed:83+s,xy:z=>[s*.59+.005*Math.sin(z*2),.250]},false);
 }
 const rows=21,cols=31,step=.057,hs=.267;
 for(let axis of [0,1]){
  part(axis?'Nan dọc, tấm đan':'Nan ngang, tấm đan');const runs=axis?rows:cols,spans=axis?cols:rows;
  for(let j=0;j<runs;j++){
   const rowlist=[];
   const halfW=.0238+.0016*hash(axis*60+j,1);
   for(let k=0;k<=(spans-1)*2+2;k++){
    const t=k/2-spans/2,u=t*step,v=(j-(runs-1)/2)*step;
    const lip=Math.max(0,Math.abs(t)-(spans/2-.65))/.65;
    const y=hs+(axis?1:-1)*.0043*Math.cos(Math.PI*(k/2-.5+j))+.0023*Math.cos(v*2)*Math.cos(u)-.010*lip;
    const shuffle=(hash(j,axis+161)-.5)*.010*Math.sin(k*.71);
    rowlist.push([[-halfW,-.0018],[halfW,-.0018],[halfW,.0018],[-halfW,.0018]].map(([s,d])=>axis?[v+s+shuffle,y+d,u]:[u,y+d,v+s+shuffle]));
   }
   strip(axis?rowlist:rowlist.map(r=>r.reverse()),[10+(hash(j,axis+100)>.64?2:(hash(j,axis+100)>.21?1:0))]);
  }
 }
 for(let axis of [0,1])for(let s of [-1,1]){
  const lo=step*rows/2,hi=step*cols/2;part('Nẹp viền tấm đan '+axis+' '+s);
  cord(Array.from({length:42},(_,k)=>{const t=k/41*2-1;const y=hs-.001+Math.sin(k*.59+s)*.003;
   return axis?[s*(lo+.006),y,t*hi]:[t*lo,y,s*(hi+.007)];}),.013,13);
  part('Mối bện gấu tấm đan '+axis+' '+s);
  const dist=axis?hi:lo,len=axis?lo:hi,side=axis?1:-1, wrapCount=Math.round(dist*2/.060);
  for(let k=0;k<wrapCount;k++){
   const t=(k/(wrapCount-1)*2-1)*(dist-.032);
   const bend=hash(k,axis+44+s)*.004;
   const path=Array.from({length:10},(_,i)=>{
    const ph=TAU*i/10;const e=s*(len+.005+(.015+bend)*Math.cos(ph)),h=hs-.001+.011*Math.sin(ph),p=t+.008*Math.cos(ph+i*.22);
    return axis?[e,h,p]:[p,h,e];
   });
   cord(path,.0036,k%3===0?10:13,true,5);
  }
 }
 for(let x of [-.59,.59])for(let z of [-.84,.84]){
  part('Dây giữ tấm hàng');
  cord([[x-.04,.26,z-.067],[x-.064,.293,z-.039],[x,.296,z-.003],[x+.061,.283,z+.026],[x+.051,.24,z+.061],[x+.035,.208,z+.060],[x-.042,.207,z-.05]],.0058,8,true);
 }
 part('Sào tre chống bè');culm({a:-2.21,b:2.26,r:.021,c:3,seed:101,xy:z=>[.795+.018*z,.277+.004*Math.sin(2*z)]},false);
 for(let z of [-1.87,1.82]){
  const x=.795+.018*z;
  part('Vòng cài sào');
  cord([[x-.057,.228,z-.027],[x-.043,.287,z-.031],[x-.01,.308,z-.028],[x+.029,.298,z],[x+.048,.250,z+.04],[x+.032,.22,z+.049],[x-.032,.21,z+.016]],.007,8,true);
 }
 return all;
}
export function build(T,id,{basic=false}={}){
 const group=new T.Group();group.name=id||'be-tre';
 const materials=palette.map(color=>basic?new T.MeshBasicMaterial({color,side:T.DoubleSide}):new T.MeshStandardMaterial({color,roughness:.87,side:T.DoubleSide}));
 for(const p of parts()){
  const geometry=new T.BufferGeometry(),inds=[];
  for(const i of p.f.map((_,i)=>i).sort((a,b)=>p.m[a]-p.m[b])){
   const face=p.f[i],start=inds.length;
   for(let k=1;k<face.length-1;k++)inds.push(face[0],face[k],face[k+1]);
   const last=geometry.groups.at(-1);
   if(last&&last.materialIndex===p.m[i])last.count+=inds.length-start;
   else geometry.addGroup(start,inds.length-start,p.m[i]);
  }
  geometry.setAttribute('position',new T.Float32BufferAttribute(p.v.flat(),3));
  geometry.setAttribute('uv',new T.Float32BufferAttribute(p.uv.flat(),2));
  geometry.setIndex(inds);geometry.computeVertexNormals();
  const mesh=new T.Mesh(geometry,materials);mesh.name=p.name;group.add(mesh);
 }
 return group;
}
export {palette};
