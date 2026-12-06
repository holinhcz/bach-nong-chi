const cached=new WeakMap();
const hash=(x,y)=>{const n=Math.imul(x+173,1580030173)^Math.imul(y+379,944331979);return ((Math.imul(n^(n>>>15),2246822519)>>>0)%65521)/65521;};
const smooth=t=>t*t*(3-2*t);
function noise(x,y){
 const a=Math.floor(x),b=Math.floor(y),u=smooth(x-a),v=smooth(y-b);
 const l=hash(a,b)*(1-u)+hash(a+1,b)*u, r=hash(a,b+1)*(1-u)+hash(a+1,b+1)*u;
 return l*(1-v)+r*v;
}
const sat=x=>Math.max(0,Math.min(1,x));
const kinds={
 wood:[.83,.79],bamboo:[.74,.72],cloth:[.92,.91],paint:[.51,.66],rubber:[.85,.9],iron:[.54,.73],leather:[.72,.76]
};
function maps(T,kind,strength){
 let cache=cached.get(T);if(!cache)cached.set(T,cache=new Map());
 const key=kind+":"+strength;
 if(cache.has(key))return cache.get(key);
 const N=kind==='wood'||kind==='bamboo'||kind==='cloth'?384:192;
 const pixels=new Uint8Array(N*N*4),rm=new Uint8Array(N*N*4);
 const [r0,r1]=kinds[kind],tau=Math.PI*2;
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){
  const p=(j*N+i)*4,u=i/N,v=j/N,n=hash(i,j)-.5;
  const stain=noise(u*6+3,v*7+1)-.5, medium=noise(u*23+11,v*22+4)-.5;
  let value=0,r=r0;
  if(kind==='wood'||kind==='bamboo'){
   // Faint cut fibres, with slow curvature along the longitudinal axis. No repeating fat
   // stripes or knots independently stamped onto all beams.
   const drift=(noise(u*1.8+4,v*3+7)-.5)*.049+.011*Math.sin(tau*u*.85+.6);
   const y=v+drift,fibre=noise(u*5.5+11,y*146)-.5;
   const early=noise(u*4.3+12,y*73)-.5,late=noise(u*5.7+3,y*101)-.5;
   const split=Math.pow(sat(.38+.83*early+.54*late),4);
   value=.054*fibre+.105*early-.068*split+.023*stain+.025*n;
   if(kind==='bamboo')value*=.68;
   r=r0+.08*(fibre-late);
  }else if(kind==='cloth'){
   const warp=Math.sin(tau*u*127),weft=Math.sin(tau*v*127),weave=(warp*weft+.44*(warp+weft))*.012;
   value=weave+.029*stain+.016*medium+.019*n;r=r0+.04*medium;
  }else if(kind==='leather'){
   value=.028*stain+.053*medium+.053*n-.019*Math.max(0,hash(i>>1,j>>1)-.72)*3;r=r0+.1*medium;
  }else if(kind==='rubber'){
   value=.039*stain+.028*medium+.055*n;r=r0+.073*medium;
  }else if(kind==='iron'){
   value=.056*stain+.055*medium+.054*n+.035*(noise(u*7,v*89)-.5);r=r0+.14*medium;
  }else{
   // Paint is a coating, not a second grain or dust layer.
   value=.025*stain+.023*medium+.023*n;r=r0+.064*medium;
  }
  const tonal=Math.round(254*sat(.952+value*strength)),rough=Math.round(255*sat(r0+(r-r0)*strength));
  pixels[p]=tonal;pixels[p+1]=tonal;pixels[p+2]=tonal;pixels[p+3]=255;
  rm[p]=255;rm[p+1]=rough;rm[p+2]=255;rm[p+3]=255;
 }
 const tex=(arr,srgb)=>{
  const t=new T.DataTexture(arr,N,N,T.RGBAFormat);
  t.name='Vật liệu '+kind+(srgb?' · màu':' · nhám');
  t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;
  t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;
  t.anisotropy=4;t.generateMipmaps=true;t.needsUpdate=true;return t;
 };
 const result=[tex(pixels,true),tex(rm,false)];cache.set(key,result);return result;
}
const norm=s=>s.toLowerCase().replace(/[đ]/g,'d').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
function kindFor(id,name,multi,mat){
 if(mat.transparent||mat.opacity<.98||mat.emissiveIntensity>0&&mat.emissive?.getHex()>0)return;
 const role=mat.userData?.finishRole??mat.userData?.role;
 if(role==='none')return;
 if(Object.hasOwn(kinds,role))return role;
 const s=norm(name+' '+mat.name+' '+(role||'')),co=mat.color;
 if(/kinh|glass|glaz|lens|optic|den pha|canh quat|reflect|chrome|inox|lamp|ceramic|mat dong ho|emblem|cao quang/.test(s))return;
 if(/vai|canvas|woven|tarpaulin|tarps?|tam bat|mai bat|bat mui|roll.*bat|tam mui|luoi dan|woven mat|lat dan/.test(s))return 'cloth';
 if(/lop |tire|tyre|pneu|cao su|gai lop|rubber/.test(s)&&!multi)return 'rubber';
 if(/yen|selle|dossier passager|assise passager|da boc|upholster|seat cushion|seat back/.test(s))return 'leather';
 if(/ong tre|culm|bamboo|dau tre|than tre|sao chong/.test(s))return 'bamboo';
 if(/van |goi mui|khung go|wood|lat san|chan ghe|mat ghe|dau cang go|cang go|boong|san ham|goi truc go|ghe doc|handrail wood|suon ghe/.test(s)&&!multi)return 'wood';
 if(!co)return;
 const {r,g,b}=co, mx=Math.max(r,g,b);
 if(/bat|canopy/.test(s)&&['xe-tai-mui-bat','do-ngang-co-mui'].includes(id)&&mx>.045&&(!multi||r>g*.99))return 'cloth';
 if(/pneu|tire|lop|wheel|banh (sau|truoc)/.test(s)&&mx<.095)return 'rubber';
 if(r>g*1.36&&g>b*1.4&&g>r*.32&&r>.065&&
    ['xe-bo-keo','xe-keo-tay','xe-ba-gac','may-cay-tay','xe-loi-may','ghe-chai','ghe-duoi-tom','do-ngang-co-mui','xuong-vo-lai','xe-tai-mui-bat','be-tre'].includes(id))return 'wood';
 if(/san|sling|moay|bearing|riv(et|et)|dinh|mong|truc|bu long|oc |axle|nut |drive|sha(ft|ck)|spring|nh(i|y)p|gia may|nhom|dong co|dan dong|moteur|motor|carter|engine|dau may/.test(s)&&mx<.43)return 'iron';
 if(mx<.014)return;
 return mx<.085?'iron':'paint';
}
function project(T,o,kind,geometry,objectIndex){
 const g=geometry,a=g.getAttribute('position'),b=new T.Box3(),p=new T.Vector3(),mat=o.matrixWorld;
 for(let i=0;i<a.count;i++)b.expandByPoint(p.fromBufferAttribute(a,i).applyMatrix4(mat));
 const d=b.getSize(new T.Vector3()),xyz=['x','y','z'];xyz.sort((a,b)=>d[b]-d[a]);
 const u=xyz[0],v=xyz[1],w=xyz[2],wood=kind==='wood'||kind==='bamboo';
 const tile=wood?new T.Vector2(1.8,.33):kind==='cloth'?new T.Vector2(.8,.8):new T.Vector2(.74,.74);
 const uv=new Float32Array(2*a.count);
 const offset=(hash(objectIndex,53)-.5)*.78, offsetV=(hash(objectIndex,43)-.5)*.83;
 for(let i=0;i<a.count;i++){
  p.fromBufferAttribute(a,i).applyMatrix4(mat);
  uv[i*2]=p[u]/tile.x+offset;
  uv[i*2+1]=(p[v]+p[w]*.47)/tile.y+offsetV;
 }
 g.setAttribute('uv',new T.BufferAttribute(uv,2));
}
// Only mark where each material is exposed to work, not all over the part.
// Keep this as vertex tint so it is baked into the download, not a viewer effect.
function contactWear(T,id,o,geometry,kind,name){
 const tag=norm(name), a=geometry.getAttribute('position'), col=geometry.getAttribute('color');
 if(!a||Array.isArray(o.material))return;
 const woodFloor=kind==='wood'&&/van san|lat san|van man tren|cargo board|floor wood|deck plank/.test(tag);
 const grip=kind==='wood'&&/cang go|tay nam|handle|shaft.*grip/.test(tag)&&o.userData.finishKeepUV;
 const rubber=kind==='rubber'&&/lop|pneu|tire|tyre|cao su/.test(tag);
 const hull=kind==='paint'&&id==='xuong-vo-lai'&&/than vo|vo ngoai|vo composite|day vo|hull shell/.test(tag);
 if(!woodFloor&&!grip&&!hull&&!rubber)return;
 const mat=o.material;if(!mat?.isMeshStandardMaterial||mat.transparent)return;
 const b=new T.Box3(), p=new T.Vector3(), dims=new T.Vector3();
 for(let i=0;i<a.count;i++)b.expandByPoint(p.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld));
 dims.copy(b.max).sub(b.min);
 const addr=new Float32Array(a.count*3),uv=geometry.getAttribute('uv');
 for(let i=0;i<a.count;i++){
  p.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);
  const y=(p.y-b.min.y)/Math.max(.00001,dims.y);
  let w=0;
  if(woodFloor){
   // The bevel that receives contact is light; underside keeps its author's tone.
   w=.05*smooth(sat((y-.35)/.65))-.014;
  }else if(grip&&uv){
   const u=uv.getX(i);
   w=.065*smooth(sat((u-.79)*5));
  }else if(hull){
   w=-.10*(1-smooth(sat(y*2.4)));
  }else if(rubber){
   // Tread and outer sidewalls remain distinct without random pale spots.
   const edge=Math.min(1,Math.abs(y-.5)*2);
   w=.034*edge-.016;
  }
  const j=i*3;
  addr[j]=sat((col?col.getX(i):1)*(1+w)/1.07);
  addr[j+1]=sat((col?col.getY(i):1)*(1+w*(hull?.93:.91))/1.07);
  addr[j+2]=sat((col?col.getZ(i):1)*(1+w*(hull?.65:.71))/1.07);
 }
 geometry.setAttribute('color',new T.BufferAttribute(addr,3));
 mat.vertexColors=true;mat.color.multiplyScalar(1.07);
}
export function finishVehicle(T,id,group,{basic=false,light=false}={}){
 if(basic)return group;
 group.updateMatrixWorld(true);
 let count=0;
 group.traverse(o=>{
  if(!o.isMesh||!o.geometry?.attributes?.position)return;
  count++;
  const multi=Array.isArray(o.material), names=[o.name,o.parent?.name].filter(Boolean).join(' ');
  let firstKind=null;
  const attach=m=>{
   if(!m?.isMeshStandardMaterial||m.map)return m;
   const explicit=m.userData?.finishRole??o.userData.finishRole;
   const k=explicit==='none'?undefined:Object.hasOwn(kinds,explicit)?explicit:kindFor(id,names,multi,m);
   if(!k)return m;
   firstKind??=k;
   const v=Number(m.userData?.finishStrength??o.userData.finishStrength??1);
   const strength=Number.isFinite(v)?Math.max(.25,Math.min(1,Math.round(v*4)/4)):1;
   const clone=m.clone(),[map,rough]=maps(T,k,strength);
   clone.map=map;if(!light){clone.roughnessMap=rough;clone.metalnessMap=rough;}
   clone.name=m.name||('Bề mặt '+k);
   const jitter=hash(count,9)-.5;
   const variation=(k==='wood'||k==='bamboo')&& !multi ?.065:.01;
   clone.color.multiplyScalar(1.095+variation*jitter);
   clone.roughness=1;
   return clone;
  };
  o.material=multi?o.material.map(attach):attach(o.material);
  if(firstKind){
   const newGeometry=o.geometry.clone();
   // Preserve author UVs whenever any authored map already uses them.
   const customMaterial=(multi?o.material:[o.material]).some(m=>m.map&&!m.map.name.startsWith('Vật liệu '));
   const keepUV=customMaterial||o.userData.finishKeepUV||(multi?o.material:[o.material]).some(m=>m?.userData?.finishKeepUV);
   if(!keepUV||!newGeometry.getAttribute('uv'))project(T,o,firstKind,newGeometry,count);
   contactWear(T,id,o,newGeometry,firstKind,names);
   o.geometry=newGeometry;
  }
 });
 return group;
}
