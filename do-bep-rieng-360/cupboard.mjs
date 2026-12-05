export function build(T){
 const root=new T.Group();root.name='Tủ bếp gỗ bốn cánh';
 const V=(x,y,z)=>new T.Vector3(x,y,z);
 const aged=new T.MeshStandardMaterial({color:0xffffff,vertexColors:true,roughness:.86});
 const brass=new T.MeshStandardMaterial({color:0x9d7e4f,roughness:.59,metalness:.53});
 const pin=new T.MeshStandardMaterial({color:0x65523e,roughness:.68,metalness:.43});
 const oldWood=0x93633e, honey=0xad794e, pale=0xae8156, agedDeep=0x775339, inside=0x946d4c;
 let k=0;
 function obj(parent,g,m,x,y,z,name){
  const mesh=new T.Mesh(g,m);mesh.position.set(x,y,z);mesh.name=name;mesh.castShadow=mesh.receiveShadow=true;parent.add(mesh);return mesh;
 }
 function wood(group,w,h,d,x,y,z,base,name,axis='y',bevel=.006){
  const longest=Math.max(w,h,d),seg=n=>Math.max(2,Math.ceil(n/longest*6));
  const geo=new T.BoxGeometry(w,h,d,seg(w),seg(h),seg(d)),ps=geo.getAttribute('position'),colors=[];
  const dims=[w/2,h/2,d/2],bij=Math.min(w,h,d,bevel*2.8)*.35,baseColor=new T.Color(base),seed=++k*.746;
  for(let i=0;i<ps.count;i++){
   const p=V(ps.getX(i),ps.getY(i),ps.getZ(i));
   for(let j=0;j<3;j++){
    const v=p.getComponent(j),n=Math.abs(v/dims[j]);
    if(n>.49 && n<.9999)p.setComponent(j,Math.sign(v)*(dims[j]-(dims[j]-Math.abs(v))*.48));
   }
   const q=p.clone().clamp(V(-dims[0]+bij,-dims[1]+bij,-dims[2]+bij),V(dims[0]-bij,dims[1]-bij,dims[2]-bij));
   const normal=p.clone().sub(q).normalize();p.copy(q.addScaledVector(normal,bij));
   ps.setXYZ(i,p.x,p.y,p.z);
   const a=axis==='x'?p.x:axis==='z'?p.z:p.y, b=axis==='x'?p.z+p.y*.48:axis==='z'?p.y+p.x*.47:p.x+p.z*.83;
   const warp=b+.00095*Math.sin(a*21+seed)+.0014*Math.sin(a*8.2+seed*2.6);
   const value=.98+.09*Math.sin(warp*131+seed*4)+.047*Math.cos(warp*510+seed*13)+.022*Math.sin(a*31+warp*333);
   colors.push(...baseColor.clone().multiplyScalar(value).toArray());
  }
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.computeVertexNormals();
  return obj(group,geo,aged,x,y,z,name);
 }
 function dowel(group,r,h,x,y,z,name){
  const o=obj(group,new T.CylinderGeometry(r,r*1.02,h,10),brass,x,y,z,name);return o;
 }
 function shaft(group,a,b,r,mat,name){
  const p=V(...a),q=V(...b),d=q.clone().sub(p),c=p.clone().lerp(q,.5);
  const o=obj(group,new T.CylinderGeometry(r,r,d.length(),10),mat,c.x,c.y,c.z,name);
  o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());return o;
 }
 // Bốn chân liền trụ, vai trên và hông ghép ván. Mặt trước là +Z.
 for(const x of [-.462,.462])for(const z of [-.178,.179]){
  wood(root,.060,1.46,.060,x,.730,z,oldWood,'Chân và trụ gỗ liền');
 }
 for(const x of [-.475,.475])for(let i=0;i<5;i++){
  wood(root,.023,1.304,.076,x,.784,-.153+i*.077,i%2?inside:oldWood,'Ván hông đứng');
 }
 for(let i=0;i<9;i++){
  wood(root,.105,1.298,.020,(i-4)*.104,.786,-.197,i%3===0?0x846043:0x906647,'Ván hậu tủ');
 }
 for(const [i,y] of [.137,.575,.935,1.291].entries()){
  if(i===3)continue;
  for(let n=0;n<5;n++){
   wood(root,.908,.026,.075,0,y,-.158+n*.077,n%3===1?inside:pale,'Ván sàn ngăn tủ','x');
  }
  wood(root,.948,.035,.038,0,y+.003,.167,agedDeep,'Đà đỡ sàn','x');
 }
 wood(root,.973,.044,.043,0,1.454,.181,oldWood,'Đà trên mặt tủ','x');
 wood(root,.964,.034,.037,0,.575,.193,oldWood,'Đà phân ngăn mặt trước','x');
 for(let i=0;i<5;i++)wood(root,1.032,.035,.092,0,1.477,-.189+i*.0923,i%2?0xa87750:honey,'Mặt nóc ghép ván','x',.008);
 // Cánh trên có ô thoáng ghép nan, cánh dưới pano kín.
 const doors=[];
 for(const upper of [true,false])for(const side of [-1,1]){
  const inward=-side,width=.442,mid=inward*width/2,ht=upper?.832:.408;
  const pivot=new T.Group();pivot.name='Cánh '+(upper?'trên ':'dưới ')+(side<0?'trái':'phải');pivot.position.set(side*.449,upper?1.017:.352,.214);root.add(pivot);
  pivot.userData.hingeSide=side;doors.push(pivot);
  const thick=.026,arf=.043;
  for(const x of [inward*.024,inward*(width-.022)]){
   wood(pivot,arf,ht,thick,x,0,0,honey,'Khung đứng của cánh');
  }
  for(const y of [-ht/2+arf/2,ht/2-arf/2]){
   wood(pivot,width-.084,arf,thick,mid,y,0,oldWood,'Khung ngang của cánh','x');
  }
  if(upper){
   // Nan gỗ nhỏ, còn khe thoáng thật và nhìn thấy ngăn bên trong.
   for(let i=0;i<18;i++){
    const x=mid+(i-8.5)*.0182;
    wood(pivot,.0095,ht-.084,.011,x,0,-.004,i%3===0?0xa27047:inside,'Nan thoáng đứng');
   }
   for(const y of [-.176,.183])
    wood(pivot,width-.085,.018,.013,mid,y,-.011,oldWood,'Thanh ghì nan','x');
  }else{
   for(let i=0;i<5;i++){
    const x=mid+(i-2)*.071;
    wood(pivot,.070,ht-.084,.012,x,0,-.004,i%2===0?pale:honey,'Pano ghép đứng');
   }
   for(const y of [-ht/2+.064,ht/2-.064])
    wood(pivot,width-.090,.012,.009,mid,y,.004,oldWood,'Nẹp pano','x');
  }
  for(const y of [-ht*.36,ht*.36]){
   obj(pivot,new T.BoxGeometry(.026,.055,.004),brass,inward*.010,y,.017,'Lá bản lề');
   dowel(pivot,.0056,.066,inward*.0004,y,.019,'Trục bản lề');
   for(const dy of [-.016,.016]){
    const o=dowel(pivot,.0028,.0024,inward*.017,y+dy,.020,'Đinh tán');o.rotation.x=Math.PI/2;
   }
  }
  const hx=inward*(width-.042),hy=upper?-.248:.093;
  for(const dy of [-.032,.032])shaft(pivot,[hx,hy+dy,.012],[hx,hy+dy,.027],.006,brass,'Chốt tay nắm');
  shaft(pivot,[hx,hy-.032,.027],[hx,hy+.032,.027],.0065,pin,'Tay nắm cánh tủ');
 }
 root.userData.doorNames=doors.map(o=>o.name);
 root.updateMatrixWorld(true);
 return root;
}
