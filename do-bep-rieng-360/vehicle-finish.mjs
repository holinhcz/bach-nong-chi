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
function maps(T,kind){
 let cache=cached.get(T);if(!cache)cached.set(T,cache=new Map());
 if(cache.has(kind))return cache.get(kind);
 const N=kind==='wood'||kind==='bamboo'||kind==='cloth'?384:192;
 const pixels=new Uint8Array(N*N*4),rm=new Uint8Array(N*N*4);
 const [r0,r1]=kinds[kind],tau=Math.PI*2;
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){
  const p=(j*N+i)*4,u=i/N,v=j/N,n=hash(i,j)-.5;
  const stain=noise(u*6+3,v*7+1)-.5, medium=noise(u*23+11,v*22+4)-.5;
  let value=0,r=r0;
  if(kind==='wood'||kind==='bamboo'){
   const slope=(noise(u*3+4,v*7+7)-.5)*.075+Math.sin(tau*u*1.4)*.009;
   const x=v+slope;
   const grain=noise(u*(kind==='bamboo'?5:8),x*105)-.5;
   const streak=noise(u*4+17,x*52+.8)-.5;
   const stripe=Math.pow(.5+.5*Math.sin(tau*(x*(kind==='bamboo'?73:44)+noise(u*7,x*36)*.75)),5);
   value=(kind==='bamboo'?.17:.29)*streak+.18*grain-.09*stripe+.14*stain+.042*n;
   r=r0+r1*.17*(grain-stain);
  }else if(kind==='cloth'){
   const warp=Math.cos(tau*u*87),weft=Math.cos(tau*v*87),weave=(warp*weft+.38*(warp+weft))*.028;
   value=weave+.23*stain+.10*medium+.047*n;r=r0+.12*stain;
  }else if(kind==='leather'){
   value=.1*stain+.085*medium+.072*n-.045*Math.max(0,hash(i>>1,j>>1)-.72)*3;r=r0+.18*medium;
  }else if(kind==='rubber'){
   value=.17*stain+.065*medium+.085*n;r=r0+.17*medium;
  }else if(kind==='iron'){
   value=.23*stain+.15*medium+.086*n+.055*(noise(u*7,v*89)-.5);r=r0+.27*medium+.13*stain;
  }else{
   value=.13*stain+.066*medium+.035*n;r=r0+.3*medium+.16*stain;
  }
  const tonal=Math.round(254*sat(.905+value)),rough=Math.round(255*sat(r));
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
 const result=[tex(pixels,true),tex(rm,false)];cache.set(kind,result);return result;
}
const norm=s=>s.toLowerCase().replace(/[đ]/g,'d').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
function kindFor(id,name,multi,mat){
 if(mat.transparent||mat.opacity<.98||mat.emissiveIntensity>0&&mat.emissive?.getHex()>0)return;
 const s=norm(name+' '+mat.name),co=mat.color;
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
   const k=kindFor(id,names,multi,m);
   if(!k)return m;
   firstKind??=k;
   const clone=m.clone(),[map,rough]=maps(T,k);
   clone.map=map;if(!light){clone.roughnessMap=rough;clone.metalnessMap=rough;}
   clone.name=m.name||('Bề mặt '+k);
   const v=hash(count,9)-.5;
   clone.color.multiplyScalar(1.19+(k==='wood'||k==='bamboo'?.13:.045)*v);
   clone.roughness=1;
   return clone;
  };
  o.material=multi?o.material.map(attach):attach(o.material);
  if(firstKind){
   const newGeometry=o.geometry.clone();
   // Preserve author UVs whenever any authored map already uses them.
   const customMaterial=(multi?o.material:[o.material]).some(m=>m.map&&!m.map.name.startsWith('Vật liệu '));
   if(!customMaterial||!newGeometry.getAttribute('uv'))project(T,o,firstKind,newGeometry,count);
   o.geometry=newGeometry;
  }
 });
 return group;
}
