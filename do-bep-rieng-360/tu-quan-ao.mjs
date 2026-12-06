/** Upright two-leaf Nam Bộ wardrobe. Metres; front +Z, ground Y=0. */
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
const mix=(a,b,t)=>a+(b-a)*t;
const sat=x=>clamp(x,0,1);
const smooth=(a,b,x)=>{const t=sat((x-a)/(b-a));return t*t*(3-2*t);};

export function build(T,id,{basic=false,light=false}={}){
 if(id!=='tu-quan-ao')throw RangeError('Mẫu không tồn tại: '+id);
 const airy=basic||light;
 const root=new T.Group();root.name='Tủ áo gỗ hai cánh';
 root.userData.dimensions='Cao 1,80 m × rộng 1,14 m × sâu 0,57 m';
 const frame=new T.Group();frame.name='Thùng và khung tủ';root.add(frame);
 const inside=new T.Group();inside.name='Kệ và suốt treo bên trong';root.add(inside);
 const wood=new T.MeshStandardMaterial({vertexColors:true,color:0xffffff,roughness:basic?.91:.76});
 wood.name='Gỗ nâu mật dầu mờ';
 const woodDark=new T.MeshStandardMaterial({vertexColors:true,color:0xffffff,roughness:basic?.94:.84});
 woodDark.name='Gỗ vai và hậu tủ tối';
 const bronze=new T.MeshStandardMaterial({color:0x70583d,roughness:.69,metalness:basic?0:.49});
 bronze.name='Đồng cũ sẫm';
 const worn=new T.MeshStandardMaterial({color:0xa88752,roughness:.7,metalness:basic?0:.42});
 worn.name='Đồng mòn mép';
 const black=new T.MeshStandardMaterial({color:0x45382a,roughness:.90,metalness:basic?0:.2});
 black.name='Lòng vít và khe kim loại';
 const iron=new T.MeshStandardMaterial({color:0x646159,roughness:.78,metalness:basic?0:.52});
 iron.name='Suốt thép tròn đã cũ';
 const base=new T.Color(0x8e5933),crest=new T.Color(0xb27a47),vein=new T.Color(0x613a23),toe=new T.Color(0x815131);
 let next=2;
 function add(group,name,g,m,x=0,y=0,z=0){
   const o=new T.Mesh(g,m);o.name=name;o.position.set(x,y,z);
   o.castShadow=true;o.receiveShadow=true;group.add(o);return o;
 }
 // Six independently sampled faces, with shared analytic normals at the soft edge.
 function board(g,name,xyz,dims,b=.003,axis=1,tint=0,back=false){
   const h=dims.map(x=>x*.5);
   const bR=Math.min(b,...h.map(x=>x*.43));
   const c=h.map(x=>x-bR);
   const pos=[],norm=[],color=[],ind=[];
   const seed=next++*.87629;
   function samples(d){
     const out=airy?[-h[d],-c[d]]:[-h[d],-h[d]+bR*.49,-c[d]];
     const cuts=Math.max(1,Math.ceil(c[d]*2/(d===axis?(airy?.22:.118):(airy?.073:.046))));
     for(let k=1;k<cuts;k++)out.push(mix(-c[d],c[d],k/cuts));
     out.push(c[d]);if(!airy)out.push(h[d]-bR*.49);out.push(h[d]);
     return out;
   }
   const steps=[samples(0),samples(1),samples(2)];
   for(let d=0;d<3;d++)for(const sign of [-1,1]){
      const u=(d+1)%3,v=(d+2)%3,uu=steps[u],vv=steps[v],off=pos.length/3;
      for(const j of vv)for(const i of uu){
        const point=[0,0,0];point[d]=h[d]*sign;point[u]=i;point[v]=j;
        const trim=point.map((x,k)=>clamp(x,-c[k],c[k]));
        const dir=point.map((x,k)=>x-trim[k]);
        const ln=Math.hypot(...dir);for(let k=0;k<3;k++)dir[k]/=ln;
        const p=trim.map((x,k)=>x+bR*dir[k]);pos.push(...p);norm.push(...dir);
        const along=p[axis];
        const fa=(axis+1)%3,fb=(axis+2)%3;
        const cross=p[fa]+.69*p[fb];
        const thread=cross*94+seed*.68+.61*Math.sin(along*6.1+seed)+.28*Math.cos(cross*31-along*4.4+seed);
        const grain=.35+.14*Math.sin(thread)+.067*Math.sin(thread*2.3+.83)+.057*Math.cos(cross*16+seed);
        const silk=.046*Math.cos(along*10.9+cross*23+seed)+.033*Math.sin(along*21.1+seed*.51);
        const late=Math.pow(.5+.5*Math.sin(thread*1.21+1.3),4);
        const bevel=1-Math.abs(dir[d]);
        const shade=base.clone().lerp(crest,sat(grain+silk+tint*.54+(basic?.13:0)));
        shade.lerp(vein,sat(.063+.11*late+(back?.12:0)));
        shade.lerp(toe,(1-smooth(-h[axis],-h[axis]+.09,along))*.088);
        shade.multiplyScalar((1+tint)*(.99+.12*bevel));
        color.push(shade.r,shade.g,shade.b);
      }
      for(let j=0;j<vv.length-1;j++)for(let i=0;i<uu.length-1;i++){
       const a=off+j*uu.length+i,b=a+1,c=a+uu.length,d=c+1;
       if(sign>0)ind.push(a,b,d,a,d,c);else ind.push(a,d,b,a,c,d);
      }
   }
   const geo=new T.BufferGeometry();
   geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
   geo.setAttribute('normal',new T.Float32BufferAttribute(norm,3));
   if(airy)geo.setAttribute('color',new T.Float32BufferAttribute(color,3));
   else{
     const packed=new Uint8Array(color.length/3*4);
     for(let i=0,j=0;i<color.length;i+=3,j+=4){for(let k=0;k<3;k++)packed[j+k]=Math.round(sat(color[i+k])*255);packed[j+3]=255;}
     geo.setAttribute('color',new T.BufferAttribute(packed,4,true));
   }
   geo.setIndex(ind);
   return add(g,name,geo,back?woodDark:wood,...xyz);
 }
 function pipe(g,name,a,b,r,mat,n=airy?10:18,r2=r){
   const delta=new T.Vector3(...b).sub(new T.Vector3(...a));
   const pos=a.map((x,i)=>(x+b[i])*.5);
   const m=add(g,name,new T.CylinderGeometry(r2,r,delta.length(),n),mat,...pos);
   m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),delta.normalize());return m;
 }
 function shortPlate(g,name,x,y,z,w,h,d,mt=bronze){
   const m=add(g,name,new T.BoxGeometry(w,h,d),mt,x,y,z);return m;
 }
 // Fixed shell: posts, end boards, tongued back boards, transoms and cap.
 for(const s of [-1,1]){
   const suffix=s<0?' trái':' phải';
   board(frame,'Trụ tiền'+suffix,[s*.541,.911,.232],[.054,1.620,.052],.0038,1,.035);
   board(frame,'Trụ hậu'+suffix,[s*.535,.909,-.223],[.060,1.624,.070],.0032,1,-.05);
   board(frame,'Vách hông gỗ'+suffix,[s*.542,.904,-.002],[.028,1.544,.436],.003,1,-.023);
   for(const y of [.174,1.635])
     board(frame,'Xà ngang hông'+suffix,[s*.555,y,-.003],[.020,.078,.467],.0025,2,-.068);
   for(const z of [-.226,.219]){
      // Feet are planted blocks, beveled but not suspended from the kickboard.
      board(frame,'Chân tủ'+suffix+(z>0?' trước':' sau'),[s*.522,.059,z],[.077,.118,.077],.006,1,-.08);
   }
   for(const y of [.288,1.428,1.568])
     board(inside,'Gờ kê kệ'+suffix,[s*.512,y,-.013],[.023,.027,.424],.0025,2,-.065);
 }
 for(let k=0;k<6;k++){
   board(frame,'Ván lưng ghép '+(k+1),[(-2.5+k)*.169,.918,-.243],[.168,1.516,.024],.0018,1,-.07-.014*(k%3),true);
 }
 board(frame,'Đáy thùng tủ',[0,.169,-.013],[1.048,.032,.476],.0028,0,-.052);
 board(frame,'Nẹp chân trước',[0,.114,.237],[1.031,.078,.041],.003,0,-.083);
 board(frame,'Mép chân tủ vê tròn',[0,.154,.251],[1.032,.015,.039],.004,0,.015);
 board(frame,'Đà ngang trên mặt trước',[0,1.709,.225],[1.045,.068,.074],.0043,0,.023);
 board(frame,'Tấm nóc khớp khung',[0,1.750,-.008],[1.112,.031,.515],.0048,0,.028);
 board(frame,'Phào mái gỗ',[0,1.770,-.003],[1.140,.030,.535],.0075,0,.092);
 board(frame,'Gờ soi dưới phào',[0,1.754,.252],[1.112,.013,.045],.0032,0,-.041);
 board(frame,'Mặt đỉnh tủ',[0,1.792,-.005],[1.112,.016,.520],.0043,0,.049);
 // Solid lower shelf and separate top storage shelf. No locked-in props.
 board(inside,'Kệ dưới gác đồ gấp',[0,.309,-.022],[1.042,.030,.448],.0031,0,.014);
 board(inside,'Kệ trên chia ngăn',[0,1.452,-.024],[1.042,.033,.438],.0028,0,.021);
 board(inside,'Nẹp trước kệ dưới',[0,.310,.207],[1.035,.027,.020],.0039,0,.074);
 board(inside,'Nẹp trước kệ trên',[0,1.453,.199],[1.035,.028,.021],.0039,0,.085);
 pipe(inside,'Suốt treo áo bằng thép',[-.516,1.326,.011],[.516,1.326,.011],.014,iron);
 for(const s of [-1,1]){
   const side=s<0?' trái':' phải';
   pipe(inside,'Bát gắn suốt'+side,[s*.525,1.326,.011],[s*.499,1.326,.011],.023,worn);
   for(const dz of [-.013,.013])pipe(inside,'Đầu vít bát suốt'+side,[s*.501,1.343,.011+dz],[s*.496,1.343,.011+dz],.0025,black,6);
 }
 // Recessed panel leaf with independent front-edge hinge groups.
 root.userData.doorNames=[];
 for(const s of [-1,1]){
   const n=s<0?' trái':' phải',t=-s;
   const leaf=new T.Group();leaf.name='Bản lề động cánh'+n;leaf.position.set(s*.510,0,.278);
   leaf.userData.hingeSide=s;leaf.userData.openAngle=1.66;root.userData.doorNames.push(leaf.name);root.add(leaf);
   const wt=.504,low=.168,high=1.668,H=high-low;
   const elm=new T.Group();elm.name='Cánh tủ gỗ'+n;leaf.add(elm);
   for(const [u,uName] of [[.024,' phía bản lề'],[wt-.022,' phía gặp cánh']]){
     board(elm,'Thanh đứng cánh'+n+uName,[t*u,(low+high)*.5,-.014],[.045,H,.028],.0039,1,.017+(u<.10?.015:0));
   }
   for(const [y,w,title,col] of [[low+.030,.060,'Hạ cánh',-.004],[.610,.059,'Đố ngang phân ô',.051],[high-.028,.056,'Thượng cánh',.018]]){
     board(elm,title+n,[t*wt*.5,y,-.014],[wt-.085,w,.026],.0039,0,col);
   }
   // The panels sit behind the framed face; the bevelled center is proud of the groove, not the rails.
   for(const [y,h,title] of [[.404,.360,'Ô ván dưới'],[1.126,.979,'Ô ván dài trên']]){
     const panelW=.416;
     board(elm,title+n,[t*wt*.5,y,-.019],[panelW,h,.023],.008,1,-.065);
     board(elm,'Tấm soi nổi '+title.toLowerCase()+n,[t*wt*.5,y,-.0064],[.372,h-.045,.0122],.0051,1,.062);
     for(const sy of [-1,1]){
       board(elm,'Nẹp soi ngang '+title.toLowerCase()+n,[t*wt*.5,y+sy*(h*.5-.010),-.014],[.402,.010,.009],.0018,0,.028);
       board(elm,'Nẹp soi dọc '+title.toLowerCase()+n,[t*(wt*.5+sy*.202),y,-.014],[.010,h-.015,.009],.0018,1,.021);
     }
   }
   for(const y of [.290,.892,1.549]){
      // Rear leaves of the butt hinges stay with their post; the moving arm stays on its door.
      shortPlate(frame,'Lá bản lề cố định'+n,s*.532,y,.259,.021,.054,.005,bronze);
      shortPlate(elm,'Lá bản lề cánh'+n,t*.016,y,-.001,.017,.051,.006,bronze);
      pipe(leaf,'Chốt xoay cánh'+n,[0,y-.032,0],[0,y+.032,0],.0047,bronze,airy?9:16);
      for(const dy of [-.016,.016]){
         pipe(frame,'Đầu vít bản lề'+n,[s*.533,y+dy,.262],[s*.533,y+dy,.265],.0033,worn,airy?6:10);
         pipe(elm,'Đầu vít bản lề chuyển động'+n,[t*.020,y+dy,.002],[t*.020,y+dy,.0044],.0029,worn,airy?6:10);
      }
   }
   const u=t*(wt-.028),yo=.906;
   shortPlate(elm,'Mã đồng tay kéo'+n,u,yo,0,.027,.076,.007,bronze);
   for(const dy of [-.027,.027])pipe(elm,'Đầu đinh tay kéo'+n,[u,yo+dy,.004],[u,yo+dy,.007],.0031,worn,airy?6:10);
   pipe(elm,'Chốt treo khuyên'+n,[u-.010,yo+.013,.013],[u+.010,yo+.013,.013],.0045,worn);
   const ring=add(elm,'Khuyên kéo đồng'+n,new T.TorusGeometry(.0148,.0038,airy?6:10,airy?16:28),worn,u,yo-.009,.021);
   ring.scale.set(.85,1.2,1);ring.rotation.x=.23;
 }
 return root;
}
