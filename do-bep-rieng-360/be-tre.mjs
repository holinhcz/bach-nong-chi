const palette=['#9e944e','#aea05b','#89894c','#baaa65','#7c793f','#d8bb7c','#715b36','#795333','#b88951','#d0ac70','#bd975e','#836640'];
export function parts(){
 const out=[]; let o;
 function part(name){o={name,v:[],f:[],m:[]};out.push(o)}
 function ringStrip(rings,colors,closed=false){
  let start=o.v.length,n=rings[0].length;o.v.push(...rings.flat());
  for(let j=0;j<rings.length-(closed?0:1);j++)for(let k=0;k<n;k++){
   let a=start+j*n,b=start+(j+1)%rings.length*n,l=(k+1)%n;
   o.f.push([a+k,a+l,b+l,b+k]);o.m.push(colors[j%colors.length]);
  }
 }
 const tau=2*Math.PI;
 function culm(x,h,a,b,r,c,p,across=false){
  let rr=[],cc=[];function row(t,s,col){let radius=r*s*(1-.065*(t-a)/(b-a));rr.push(Array.from({length:20},(_,k)=>{let u=radius*Math.cos(tau*k/20),v=radius*Math.sin(tau*k/20);return across?[t,h+v,x-u]:[x+u,h+v,t]}));cc.push(col)}
  row(a+.065,.63,6);row(a,.67,5);row(a,1,c);
  for(let t=a+p;t<b-.06;t+=r>.055?.46:.355){row(t-.015,1,c);row(t-.009,1.053,4);row(t,1.062,3);row(t+.009,1.025,c);row(t+.018,1,c)}
  row(b,1,5);row(b,.67,6);row(b-.065,.63,6);
  ringStrip(rr,cc); // recessed diaphragms close both hollow ends
  for(let [t,s] of [[a+.065,1],[b-.065,-1]]){let ring=rr[t===a+.065?0:rr.length-1],base=o.v.length;o.v.push(...ring);o.f.push(Array.from({length:20},(_,k)=>base+(s===1?19-k:k)));o.m.push(6)}
 }
 const norm=v=>{let d=Math.hypot(...v);return v.map(i=>i/d)},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 function cord(path,r,col,loop=false){let rings=path.map((p,i)=>{let a=path[loop?(i+path.length-1)%path.length:Math.max(0,i-1)],b=path[loop?(i+1)%path.length:Math.min(path.length-1,i+1)],t=norm(b.map((n,j)=>n-a[j])),u=norm(cross([0,0,1],t)),v=cross(t,u);return Array.from({length:8},(_,k)=>p.map((n,j)=>n+r*(u[j]*Math.cos(k*tau/8)+v[j]*Math.sin(k*tau/8))))});ringStrip(rings,[col],loop)}
 for(let i=-5;i<=5;i++){part('Ong tre '+(i+6));let len=2.6-.017*i*i+.036*Math.sin(i*8);culm(i*.172,.086,-len,len+.045*Math.cos(i),.082,[0,1,2,3][(i+5)%4],.22+.1*Math.sin(i*5))}
 for(let z of [-1.82,-.78,.78,1.82]){part('Dam ngang '+z);culm(z,.207,-1,1,.044,2,.18,true);
 for(let i=-5;i<=5;i++){part('Lat buoc '+z+' / '+(i+6));for(let j of [-1,1]){
 let path=Array.from({length:48},(_,k)=>{let a=k*tau/48,s=Math.sin(a),c=Math.cos(a);return [i*.172+.086*c,.086+(s<0?.087:.169)*s,z+j*(.020+.037*(1-Math.max(0,s)))+.022*c]});cord(path,.0065,7,true)}}}
 // interlaced strips, with thickness and alternating crossings
 for(let axis of [0,1]){part(axis?'Nan doc':'Nan ngang');let runs=axis?19:29,count=axis?29:19;
 for(let j=0;j<runs;j++){let rows=[];for(let k=0;k<=(count-1)*4+4;k++){let u=(k/4-count/2)*.06,v=(j-(runs-1)/2)*.06,h=.261+(axis?1:-1)*.004*Math.cos(Math.PI*(k/4-.5+j));
 rows.push([[-.028,-.002],[.028,-.002],[.028,.002],[-.028,.002]].map(([s,d])=>axis?[v+s,h+d,u]:[u,h+d,v+s]))}
 if(!axis)rows=rows.map(r=>r.reverse());ringStrip(rows,[9+(j%2)])}}
 for(let z of [-1.82,1.82]){part('Gia gai sao '+z);cord([[.824,.238,z],[.824,.296,z],[.80,.354,z]],.019,11);cord([[.824,.275,z],[.857,.312,z],[.878,.35,z]],.017,11)}
 part('Sao chong');culm(.837,.336,-2.24,2.19,.023,1,.21);
 return out;
}
export function build(T,id,{basic=false}={}){
 let g=new T.Group();g.name=id||'be-tre';let mats=palette.map(color=>basic?new T.MeshBasicMaterial({color,side:T.DoubleSide}):new T.MeshStandardMaterial({color,roughness:.84,side:T.DoubleSide}));
 for(let p of parts()){let geo=new T.BufferGeometry(),pos=[],indices=[],colors=[];let sorted=p.f.map((_,i)=>i).sort((a,b)=>p.m[a]-p.m[b]);for(let i of sorted){let face=p.f[i];let start=pos.length/3;for(let v of face)pos.push(...p.v[v]);let n=indices.length;for(let k=1;k<face.length-1;k++)indices.push(start,start+k,start+k+1);let last=geo.groups.at(-1);if(last&&last.materialIndex===p.m[i])last.count+=indices.length-n;else geo.addGroup(n,indices.length-n,p.m[i])}
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setIndex(indices);geo.computeVertexNormals();let m=new T.Mesh(geo,mats);m.name=p.name;g.add(m)}return g
}
export {palette};
