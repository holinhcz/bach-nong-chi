export function build(T,id,{basic=false}={}){
 if(id!=='kieng-noi-dat')throw new RangeError(id);
 const root=new T.Group();root.name='Kiềng kê nồi đất';
 const iron=new T.MeshStandardMaterial({color:0xffffff,vertexColors:true,roughness:.89,metalness:basic?0:.40});
 const base=new T.Color(0x57524b),ash=new T.Color(0x787066),wear=new T.Color(0x382a22);
 function add(group,g,name,offset=0){
  const p=g.getAttribute('position'),c=[];
  for(let i=0;i<p.count;i++){
   const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
   const t=.26+.15*Math.sin(81*x+37*z+offset)+.07*Math.cos(128*z+71*y+offset);
   const r=.11+.10*Math.sin(203*x+301*y+407*z+offset);
   c.push(...base.clone().lerp(ash,t).lerp(wear,r).multiplyScalar(.94+.1*Math.sin(174*z+83*y)).toArray());
  }
  g.setAttribute('color',new T.Float32BufferAttribute(c,3));
  const o=new T.Mesh(g,iron);o.name=name;o.castShadow=o.receiveShadow=true;group.add(o);return o;
 }
 // Gờ vành kê nồi giữ nguyên một lỗ giữa, không có mặt kín che lòng bếp.
 const n=basic?32:56,v=[],indices=[];
 const profile=[[.074,.008],[.076,.006],[.103,.006],[.106,.008],[.106,.012],[.104,.014],[.077,.014],[.074,.012]];
 for(const [r,y] of profile)for(let i=0;i<n;i++){
  const a=i/n*Math.PI*2;v.push(r*Math.cos(a),y,r*Math.sin(a));
 }
 for(let j=0;j<profile.length;j++)for(let i=0;i<n;i++){
  const a=j*n+i,b=j*n+(i+1)%n,c=((j+1)%profile.length)*n+i,d=((j+1)%profile.length)*n+(i+1)%n;
  indices.push(a,c,b,b,c,d);
 }
 const ring=new T.BufferGeometry();ring.setAttribute('position',new T.Float32BufferAttribute(v,3));ring.setIndex(indices);ring.computeVertexNormals();
 add(root,ring,'Vòng kê đáy nồi');root.userData.ringTop=.014;
 const rad=[Math.PI/2-.99,Math.PI/2+.99,Math.PI*1.50];
 for(let i=0;i<rad.length;i++){
  const beam=new T.Group();beam.name='Nhánh kiềng '+(i+1);beam.rotation.y=-rad[i];root.add(beam);
  const arm=add(beam,new T.BoxGeometry(.125,.008,.026,5,1,2),'Thanh đỡ hướng tâm',i);arm.position.set(.159,.010,0);
  const shoe=add(beam,new T.BoxGeometry(.043,.010,.053,3,1,3),'Chân kê trên chấu',i+.4);shoe.position.set(.206,.005,0);
  const surround=add(beam,new T.BoxGeometry(.009,.009,.014,2,1,2),'Gờ chặn trượt thấp',i+2);surround.position.set(.106,.015,0);
  const peg=add(beam,new T.CylinderGeometry(.0048,.0057,.0028,basic?8:14), 'Đầu tán trên thanh',i+.7);peg.position.set(.214,.0151,0);
 }
 return root;
}
