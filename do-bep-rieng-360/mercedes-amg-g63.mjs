// 2025 G 63 inspired display mesh. Metres, Y up, front +Z. Four wheel contacts at Y=0.
export const dimensions={wheelbase:2.89,overallLength:4.873,roof:1.970,bodyWidth:1.984};
export function build(T,id,{basic=false,light=false}={}){
const lo=basic||light, pi=Math.PI, V=a=>new T.Vector3(...a);
const root=new T.Group();root.name=id||'mercedes-amg-g63';
root.userData.wheelCenters=[];
const mats={};
const M=(name,c,r=.68,m=0,p={})=>{const a=basic?new T.MeshBasicMaterial({color:c}):new T.MeshStandardMaterial({color:c,roughness:r,metalness:m,...p});a.name=name;return mats[name]=a};
const body=M('Sơn đen than kim loại',0x34383e,.55,.29), hood=M('Sơn nắp ca-pô',0x3c4148,.57,.27), flank=M('Vòm và mặt cửa graphite',0x32383e,.61,.20);
const black=M('Nhựa đen mờ',0x15191d,.85), rubber=M('Cao su hông lốp',0x202227,.92), tread=M('Cao su gai lốp',0x15181b,.96), gap=M('Khe ghép gầm và cửa',0x080b0e,.96);
const gun=M('Hợp kim mâm xám tối',0x454b52,.62,.51), alloy=M('Mép tiện kim loại',0x91999e,.54,.53), chrome=M('Nẹp hợp kim sáng',0xb2b6ba,.54,.49), disc=M('Thép đĩa phanh',0x777771,.70,.42);
const wind=M('Kính chắn gió ám khói',0x3b4b53,.54,.03,{transparent:true,opacity:.60,depthWrite:false,side:T.DoubleSide});
const sideglass=M('Kính cửa sẫm',0x35444c,.54,.02,{transparent:true,opacity:.66,depthWrite:false,side:T.DoubleSide});
const masked=M('Mặt kính phản nhẹ',0x445761,.66,.08), seat=M('Da ghế nâu sẫm',0x4a3731,.87), seam=M('Chỉ bọc ghế',0x795649,.82);
const lightSilver=M('Thấu kính bạc',0x697983,.62,.22), led=M('Vòng dẫn sáng trắng',0xf0f4ee,.48,.07);
const red=M('Đèn hậu đỏ',0xa31b20,.58,.03), red2=M('Đường sáng đèn hậu',0xed4141,.55,.06), darkRed=M('Nền cụm đèn đỏ tối',0x44151b,.62), amber=M('Xi nhan góc mui',0xdb963e,.64), caliper=M('Heo phanh đỏ AMG',0xb02626,.66,.16);
const inner=black.clone();inner.name='Lòng chắn bùn đen mờ';inner.side=T.DoubleSide;
const treadMark=tread.clone();treadMark.name='Vân rãnh cao su';treadMark.side=T.DoubleSide;
const group=(n)=>{const g=new T.Group();g.name=n;root.add(g);return g;};
let g=group('01 Thân xe, vòm bánh, khung kính');
function mesh(n,z,m,xyz=[0,0,0]){const o=new T.Mesh(z,m);o.name=n;o.position.set(...xyz);g.add(o);return o;}
function box(n,d,p,m){return mesh(n,new T.BoxGeometry(...d),m,p)}
function bevel(n,d,p,m,b=.024){
 const [w,h,l]=d;b=Math.min(b,w*.22,h*.22,l*.22);
 const shape=new T.Shape();const a=w/2-b,c=h/2-b;
 shape.moveTo(-a,-c);shape.lineTo(a,-c);shape.lineTo(a,c);shape.lineTo(-a,c);shape.closePath();
 const geo=new T.ExtrudeGeometry(shape,{depth:l-b*2,bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelSegments:lo?1:3,curveSegments:1});
 geo.translate(0,0,b-l/2);return mesh(n,geo,m,p);
}
function rod(n,a,b,r,m,r2=r,k=lo?10:18){
 let A=V(a),B=V(b),d=B.clone().sub(A);const o=mesh(n,new T.CylinderGeometry(r2,r,d.length(),k),m,A.add(B).multiplyScalar(.5).toArray());o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());return o;
}
function bar(n,a,b,w,t,m,k=false){
 let A=V(a),B=V(b),d=B.clone().sub(A);const p=A.add(B).multiplyScalar(.5).toArray();
 const o=k?bevel(n,[w,d.length(),t],p,m,Math.min(w,t)*.15):box(n,[w,d.length(),t],p,m);
 o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());return o;
}
function face(n,pts,m){
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pts.flat(),3));
 const ix=[];for(let j=1;j<pts.length-1;j++)ix.push(0,j,j+1);
 geo.setIndex(ix);geo.computeVertexNormals();return mesh(n,geo,m);
}
function tube(n,points,r,m,seg=lo?12:24){
 const path=new T.CatmullRomCurve3(points.map(V));return mesh(n,new T.TubeGeometry(path,seg,r,lo?5:8,false),m);
}
function torus(n,r,w,p,m,axis='z'){
 const o=mesh(n,new T.TorusGeometry(r,w,lo?5:8,lo?26:52),m,p);
 if(axis==='x')o.rotation.y=pi/2;return o;
}
// Eight corner stations for shaped, joined bonnet and roof volumes.
function chamfer(n,sections,m){
 const p=sections.flatMap(([y,hx,b,f,a])=>[
   [-hx+a,y,b], [hx-a,y,b], [hx,y,b+a], [hx,y,f-a],
   [hx-a,y,f], [-hx+a,y,f], [-hx,y,f-a], [-hx,y,b+a]
 ]).flat(), ix=[];
 for(let j=1;j<sections.length;j++)for(let k=0;k<8;k++){
 const A=(j-1)*8+k,B=(j-1)*8+(k+1)%8,C=j*8+k,D=j*8+(k+1)%8;ix.push(A,C,B,B,C,D);}
 for(let k=1;k<7;k++)ix.push(0,k,k+1,(sections.length-1)*8,(sections.length-1)*8+k+1,(sections.length-1)*8+k);
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(p,3));geo.setIndex(ix);
 // Split faces so large flat panels remain flat when light sweeps across.
 const q=geo.toNonIndexed();q.computeVertexNormals();return mesh(n,q,m);
}
bevel('Sàn lõi giữa hai hốc bánh',[1.24,.31,4.35],[0,.65,.016],body,.052);
chamfer('Đai thân liền dưới cửa kính',[[.76,.843,-2.183,2.238,.109],[.832,.888,-2.20,2.254,.073],[1.192,.883,-2.190,2.239,.052],[1.247,.854,-2.177,2.218,.066]],body);
chamfer('Ca-pô dập nổi và mép vát',[[1.236,.842,.715,2.222,.069],[1.325,.829,.705,2.218,.074],[1.386,.682,.716,2.154,.097]],hood);
chamfer('Múi giữa nắp ca-pô',[[1.373,.532,.769,2.103,.10],[1.400,.490,.808,2.035,.12]],hood);
chamfer('Tấm mui cong nhẹ trên máng nước',[[1.896,.825,-2.126,.530,.075],[1.940,.833,-2.130,.527,.067],[1.968,.794,-2.101,.488,.078]],body);
bevel('Mắt gió mép mui trước',[1.62,.035,.086],[0,1.916,.555],flank,.010);
const w0=.855,w1=.791,Y0=1.244,Y1=1.906, rear=-2.108,front=.849;
function sideX(y){return w0+(w1-w0)*(y-Y0)/(Y1-Y0);}
for(const s of [-1,1]){
 const sx=y=>s*sideX(y);
 const panels=[
   [rear+.077,-1.368,-1.382,rear+.082],
   [-1.313,-.421,-.481,-1.328],
   [-.367,.752,.526,-.435]
 ];
 for(let j=0;j<3;j++){
  const [a,b,c,d]=panels[j], y=1.287,Y=1.861;
  // Both windings for opaque CPU fallback and a double-sided smoked glass.
  const pts=[[sx(y),y,a],[sx(y),y,b],[sx(Y),Y,c],[sx(Y),Y,d]];
  const f=s<0?pts:pts.slice().reverse();
  const o=face('Kính hông '+s+' · '+(j+1),f,basic?masked:sideglass);o.renderOrder=4;
 }
 for(const [z1,z2,w] of [[rear+.012,rear+.016,.080],[-1.343,-1.354,.064],[-.399,-.454,.063],[front,.507,.088]]){
  bar('Trụ cửa kính và gioăng '+s,[sx(1.247),1.247,z1],[sx(1.901),1.901,z2],.052,w,flank,true);
 }
 bar('Gờ mui chắn nước',[s*.819,1.908,-2.107],[s*.820,1.908,.509],.035,.034,black,true);
 bar('Nẹp đáy kính cửa',[s*.861,1.259,-2.129],[s*.860,1.259,.749],.042,.057,black,true);
 bar('Nẹp bên hông đen',[s*.889,1.016,-2.126],[s*.894,1.016,2.147],.028,.054,black,true);
 for(const [name,z] of [['Cửa trước',-.398],['Cửa sau',-1.347],['Đường giáp dè trước',.809]]){
  bar('Khe đứng '+name,[s*.893,.769,z],[s*.894,1.251,z],.003,.0053,gap);
 }
 for(const z of [-1.33,-.382]){
  bevel('Tay mở cửa nổi chữ nhật',[.042,.050,.151],[s*.902,1.119,z+.122],black,.008);
  bevel('Nút khoá chìa nhỏ',[.009,.025,.032],[s*.927,1.122,z+.068],gun,.004);
 }
 for(const z of [-.42,.793])for(const y of [.826,1.180]){
  bevel('Bản lề cửa lộ ngoài',[.061,.055,.093],[s*.889,y,z],flank,.010);
  rod('Trục đứng bản lề',[s*.921,y-.033,z+.003],[s*.921,y+.033,z+.003],.011,gun);
 }
 bevel('Bậc lên xuống hai cửa',[.226,.077,1.675],[s*.842,.509,-.155],black,.017);
 bevel('Mép nhôm bậc dọc',[.022,.031,1.62],[s*.959,.514,-.155],gun,.006);
 for(let v=0;v<(lo?12:24);v++)box('Gờ bám trên bậc',[.131,.007,.012],[s*.864,.550,-.895+v*(lo?.133:.066)],rubber);
 // True spatial arch lips, drawn around the tire sweep.
 for(const C of [-1.445,1.445]){
  const p=[],i=[],S=lo?18:37,fmin=.175,flen=pi-2*fmin;
  for(let j=0;j<=S;j++){
   const a=fmin+flen*j/S;const si=Math.sin(a),co=Math.cos(a);
   for(const [r,x] of [[.426,.989],[.452,.994],[.532,.938],[.540,.890]])p.push(s*x,.412+r*si,C+r*co);
   if(j)for(let k=0;k<3;k++){const A=(j-1)*4+k,B=A+1,C=j*4+k,D=C+1;if(s>0)i.push(A,C,D,A,D,B);else i.push(A,D,C,A,B,D);}
  }
  const z=new T.BufferGeometry();z.setAttribute('position',new T.Float32BufferAttribute(p,3));z.setIndex(i);z.computeVertexNormals();mesh('Vòm bánh hộp loe '+s+' '+C,z,flank).material=flank;
  // The curved inner lip is a sheet across the well rather than a loose rail.
  const lining=[],ix=[];
  for(let j=0;j<=S;j++){
    const a=fmin+flen*j/S, Y=.412+.425*Math.sin(a), Z=C+.425*Math.cos(a);
    lining.push(s*.989,Y,Z,s*.647,Y,Z);
    if(j){const k=(j-1)*2;ix.push(k,k+1,k+3,k,k+3,k+2);}
  }
  const liner=new T.BufferGeometry();liner.setAttribute('position',new T.Float32BufferAttribute(lining,3));liner.setIndex(ix);
  liner.computeVertexNormals();mesh('Gối lót hốc bánh tối luôn nối về sườn',liner,inner);
  const lip=[];for(let j=0;j<=S;j++){const a=fmin+flen*j/S;lip.push([s*.993,.412+.428*Math.sin(a),C+.428*Math.cos(a)]);}
  tube('Gờ hốc bánh'+s,lip,.011,black,lo?12:34);
 }
 for(const [z,l] of [[-2.102,.306],[0,1.842],[2.080,.299]])
  bevel('Mảnh ốp sườn nối sát gờ hốc',[.122,.215,l],[s*.886,.655,z],flank,.028);
 bar('Gối gương gắn vào cửa',[s*.831,1.372,.631],[s*.997,1.427,.654],.064,.065,black,true);
 bevel('Cụm gương chiếu hậu',[.216,.169,.147],[s*1.027,1.473,.665],flank,.036);
 bevel('Gương chiếu hậu phản nhẹ',[.172,.130,.009],[s*1.030,1.476,.585],masked,.016);
 bevel('Xi nhan trên gương',[.140,.018,.012],[s*1.055,1.464,.738],led,.006);
}
const glassFront=[[-.780,1.292,.840],[.780,1.292,.840],[.744,1.873,.527],[-.744,1.873,.527]];
const wf=face('Kính chắn gió trước đứng',glassFront,basic?masked:wind);wf.renderOrder=7;
const wg=face('Kính cửa sau',[[.760,1.309,-2.147],[-.760,1.309,-2.147],[-.716,1.846,-2.113],[.716,1.846,-2.113]],basic?masked:sideglass);wg.renderOrder=5;
for(let i=0;i<4;i++)bar('Gioăng kính chắn gió',glassFront[i],glassFront[(i+1)%4],.037,.030,black,true);
for(const s of [-1,1]){
 bar('Cần gạt kính trước',[s*.657,1.304,.849],[s*.214,1.386,.805],.016,.015,black);
 bar('Lưỡi gạt kính',[s*.519,1.343,.827],[s*.077,1.413,.794],.014,.013,black);
 bar('Trụ cố định kính sau',[s*.781,1.267,-2.149],[s*.746,1.903,-2.120],.099,.061,flank,true);
}
bevel('Viền trên kính sau',[1.52,.057,.056],[0,1.881,-2.121],flank,.013);

// Actual volumes behind the glass: seats, dash and steering wheel.
g=group('02 Khoang xe sau kính');
bevel('Sàn khoang xe',[1.52,.055,2.76],[0,.818,-.593],black,.018);
bevel('Tấm trần bên trong',[1.53,.055,2.54],[0,1.886,-.719],black,.017);
bevel('Táp-lô bo đầu dọc kính',[1.55,.221,.337],[0,1.139,.557],black,.057);
bevel('Màn hình kép trên táp-lô',[.811,.142,.040],[-.269,1.300,.485],gun,.013);
bevel('Mặt kính màn hình',[.786,.113,.009],[-.269,1.307,.461],masked,.008);
const steer=torus('Vô lăng da',.142,.019,[-.479,1.190,.388],black);
rod('Trục lái',[-.479,1.164,.558],[-.479,1.187,.375],.028,black);
for(const x of [-.475,.475]){
 bevel('Đệm ghế trước',[.451,.145,.465],[x,.968,-.019],seat,.055);
 const back=bevel('Tựa lưng ghế',[.453,.528,.142],[x,1.236,-.270],seat,.047);back.rotation.x=-.15;
 bevel('Gối tựa đầu trước',[.240,.169,.128],[x,1.584,-.309],seat,.035);
 for(const q of [-.157,.157])bar('Đường chỉ tựa ghế',[x+q,1.055,-.209],[x+q,1.449,-.255],.006,.009,seam);
}
bevel('Băng ghế sau',[1.379,.147,.474],[0,.968,-1.262],seat,.048);
bevel('Tựa băng ghế sau',[1.385,.440,.157],[0,1.189,-1.525],seat,.049);
for(const x of [-.48,0,.48])bevel('Gối đầu băng ghế',[.221,.153,.140],[x,1.500,-1.543],seat,.035);
bevel('Bệ điều khiển giữa hai ghế',[.291,.262,.860],[0,.998,-.115],black,.036);

// Fascia: recessed louvers, lamp optic rings and corner repeaters.
g=group('03 Mặt trước, lưới AMG và đèn tròn');
bevel('Ốp vuông mặt trước',[1.716,.440,.109],[0,1.058,2.222],body,.048);
bevel('Lỗ ca-lăng nan dọc khoét đen',[1.020,.352,.051],[0,1.093,2.269],gap,.037);
const grill=[[-.44,.928,2.297],[-.495,.947,2.297],[-.525,1.190,2.297],[-.488,1.245,2.297],
[.488,1.245,2.297],[.525,1.190,2.297],[.495,.947,2.297],[.44,.928,2.297],[-.44,.928,2.297]];
tube('Viền mảnh ca-lăng',grill,.010,gun,lo?14:28);
for(let j=0;j<15;j++){
 const x=(j-7)*.063;
 const o=bevel('Nan sáng ca-lăng AMG',[.023,.276,.046],[x,1.097,2.294],alloy,.007);o.rotation.z=x*.046;
}
rod('Nền logo giữa ca-lăng',[0,1.096,2.304],[0,1.096,2.328],.116,black);
function badge(n,x,y,z,dir,R){
 torus(n+' · vòng',R,.0066,[x,y,z],chrome);
 for(let j=0;j<3;j++){
  const a=pi/2+2*pi*j/3, dx=R*.95*Math.cos(a),dy=R*.95*Math.sin(a);
  const o=bar(n+' · tia '+(j+1),[x,y,z],[x+dx,y+dy,z],.009,.009,chrome,true);o.scale.x=1.1;
 }
}
badge('Biểu tượng ba cánh trước',0,1.096,2.337,1,.101);
for(const s of [-1,1]){
 const x=s*.699,y=1.125;
 bevel('Ốp đèn chữ nhật bo góc',[.341,.354,.057],[x,y,2.269],flank,.026);
 rod('Chóa đèn tròn',[x,y,2.287],[x,y,2.323],.148,gap);
 torus('Gioăng đèn tròn',.140,.010,[x,y,2.320],gun);
 rod('Mặt thấu kính ban ngày',[x,y,2.318],[x,y,2.333],.113,lightSilver);
 torus('Vòng LED trắng tròn',.114,.011,[x,y,2.337],led);
 rod('Cầu projector',[x,y+.008,2.327],[x,y+.008,2.352],.045,masked,.040);
 torus('Viền projector',.044,.004,[x,y+.008,2.351],alloy);
 bar('Dải cắt sáng trong chóa',[x-.085,y-.038,2.340],[x+.085,y-.036,2.340],.012,.008,chrome);
 bevel('Chân đèn báo rẽ trên dè',[.142,.050,.198],[s*.763,1.315,1.990],black,.013);
 bevel('Chụp xi nhan hổ phách',[.120,.050,.161],[s*.763,1.347,1.991],amber,.014);
 for(const z of [1.943,2.002,2.052])box('Vạch lăng kính xi nhan',[.107,.004,.003],[s*.763,1.373,z],chrome);
}
bevel('Cản trước vuông thể thao',[1.930,.299,.211],[0,.664,2.266],flank,.055);
bevel('Họng gió thấp ở giữa',[.905,.167,.030],[0,.663,2.360],gap,.023);
for(const s of [-1,1]){
 bevel('Hốc gió cạnh cản',[.331,.170,.023],[s*.686,.684,2.352],gap,.028);
 for(const y of [.643,.686,.727])bevel('Vây ngang hốc gió cạnh',[.262,.017,.033],[s*.688,y,2.368],gun,.005);
}
for(const y of [.619,.661,.703])box('Lưới ngang thấp',[.842,.010,.025],[0,y,2.370],black);
bevel('Tấm trượt dưới cản trước',[.964,.058,.142],[0,.521,2.318],gun,.009);

// Upright tail with horizontal segmented optics, external hinges and spare.
g=group('04 Mặt sau và bánh dự phòng');
bevel('Cửa hậu đứng mở ngang',[1.640,.636,.083],[0,.985,-2.179],body,.031);
bevel('Cản sau với bậc rộng',[1.897,.226,.202],[0,.607,-2.228],flank,.045);
bevel('Mép nhựa bậc cốp',[1.406,.036,.137],[0,.727,-2.277],black,.012);
bevel('Khung biển sau trống',[.422,.133,.024],[0,.642,-2.344],black,.013);
for(const s of [-1,1]){
 const x=s*.728,y=.806;
 bevel('Nền đèn hậu ngang',[.281,.096,.055],[x,y,-2.240],darkRed,.015);
 bevel('Vỏ đèn hậu đỏ',[.253,.067,.028],[x,y,-2.276],red,.013);
 for(const h of [-.019,.019])box('Vạch LED hậu',[.199,.012,.007],[x,y+h,-2.293],red2);
 bevel('Phản quang ở góc cản',[.109,.024,.013],[s*.798,.609,-2.338],red,.007);
 for(const h of [.903,1.197])bevel('Bản lề cửa sau',[.083,.079,.038],[s*.749,h,-2.233],flank,.010);
}
bevel('Đèn phanh ngang cao',[.416,.028,.033],[0,1.878,-2.147],red2,.007);
bar('Gạt kính hậu',[.722,1.787,-2.152],[.780,1.435,-2.170],.018,.018,black);
bevel('Tay kéo cửa hậu',[.185,.048,.035],[-.614,1.072,-2.239],black,.009);
rod('Giá bánh dự phòng bắt cửa',[0,1.097,-2.169],[0,1.097,-2.266],.215,gun);
rod('Hông bánh dự phòng',[0,1.107,-2.211],[0,1.107,-2.402],.368,rubber,.366,lo?32:72);
torus('Vành bao bánh dự phòng',.352,.028,[0,1.107,-2.444],gun);
rod('Nắp bánh dự phòng đen',[0,1.107,-2.397],[0,1.107,-2.482],.343,body,.337,lo?28:68);
torus('Nẹp mảnh quanh nắp bánh',.314,.005,[0,1.107,-2.486],alloy);
badge('Biểu tượng bánh dự phòng',0,1.107,-2.491,-1,.075);

// Underbody, real visible axle/suspension paths and twin side exhausts.
g=group('05 Gầm và pô hông');
for(const x of [-.427,.427]){
 bevel('Dầm dọc chassis',[.111,.149,4.22],[x,.537,.02],black,.014);
 for(const [z,y] of [[1.329,.408],[-1.445,.403]]){
 bar('Tay treo từ chassis ra moay-ơ',[x,.565,z-.263],[x/.427*.743,y,z],.078,.070,gun);
 rod('Ống giảm xóc có đế',[x/.427*.664,y+.012,z],[x/.427*.544,.748,z-.135],.041,black,.034);
 }
}
bevel('Tấm chắn dầu máy',[.799,.114,.977],[0,.470,1.523],gun,.041);
bevel('Vỏ hộp số và đai đỡ',[.488,.147,.625],[0,.421,.548],black,.041);
rod('Trục truyền cầu sau',[0,.438,.310],[0,.409,-1.400],.061,gun);
rod('Ống trục cầu sau',[-.802,.409,-1.445],[.802,.409,-1.445],.057,black);
bevel('Bầu vi sai trung tâm',[.337,.241,.273],[0,.407,-1.445],black,.065);
for(const s of [-1,1]){
 for(const z of [-.715,-.859]){
  const p0=[s*.446,.454,z+.405],p1=[s*.738,.460,z+.009],p2=[s*.956,.448,z];
  tube('Ống xả hông hướng dưới bậc',[p0,[s*.596,.454,z+.116],p1,p2],.037,gun);
  rod('Vành đầu ống xả',[s*.917,.448,z],[s*.996,.448,z],.042,alloy,.038,lo?12:24);
  rod('Miệng ống xả rỗng nhìn ngoài',[s*.996,.448,z],[s*.997,.448,z],.028,gap,.028,16);
 }
}
// Wheels: same floor and axle coordinates, machined wheel centers, pads and real radial grooves.
g=group('06 Bánh xe và phanh');
for(const s of [-1,1])for(const z of [-1.445,1.445]){
 const x=.835*s,y=.410;root.userData.wheelCenters.push([x,y,z]);
 const profile=[[.270,-.120],[.307,-.139],[.362,-.142],[.394,-.119],[.410,-.091],[.410,.090],[.394,.119],[.362,.142],[.307,.139],[.270,.120],[.270,-.120]].map(p=>new T.Vector2(...p));
 const tire=mesh('Thân lốp radial',new T.LatheGeometry(profile,lo?34:72),rubber,[x,y,z]);tire.rotation.z=pi/2;
 torus('Vòng đúc hông lốp',.361,.006,[x+s*.142,y,z],tread,'x');
 torus('Đường nổi nhỏ thành lốp',.330,.003,[x+s*.141,y,z],tread,'x');
 torus('Vành mâm đúc rỗng',.275,.016,[x+s*.135,y,z],gun,'x');
 torus('Mép phay viền mâm',.280,.004,[x+s*.149,y,z],alloy,'x');
 rod('Đĩa phanh trong vành',[x+s*.034,y,z],[x+s*.049,y,z],.241,disc,.241,lo?28:50);
 torus('Biên đĩa phanh',.227,.004,[x+s*.053,y,z],gun,'x');
 bevel('Cụm heo phanh đỏ',[.051,.092,.118],[x+s*.077,y+.193,z+.067],caliper,.014);
 for(let j=0;j<5;j++){
   let a=j*2*pi/5+.092;
   for(const d of [-.14,.14]){
    const b=a+d;
    const A=[x+s*.128,y+.083*Math.cos(a),z+.083*Math.sin(a)];
    const B=[x+s*.137,y+.262*Math.cos(b),z+.262*Math.sin(b)];
    bar('Chấu kép mâm AMG',A,B,.030,.033,gun,true);
    bar('Cạnh tiện trên chấu',[A[0]+s*.014,A[1],A[2]],[B[0]+s*.014,B[1],B[2]],.009,.010,alloy);
   }
 }
 rod('Nắp moay-ơ bánh',[x+s*.111,y,z],[x+s*.153,y,z],.079,gun,.073);
 torus('Vòng moay-ơ mâm',.058,.003,[x+s*.154,y,z],alloy,'x');
 for(let j=0;j<5;j++){
  const a=j*2*pi/5;const Y=y+.047*Math.cos(a),Z=z+.047*Math.sin(a);
  rod('Ốc bánh chỉnh tâm',[x+s*.147,Y,Z],[x+s*.159,Y,Z],.011,chrome,.009,6);
 }
 // Group broken chevron grooves into one mesh per tire to avoid phone draw overhead.
 const p=[],it=[],N=lo?24:52;
 for(let j=0;j<N;j++)for(const k of [-2,-1,0,1,2]){
  if(!k&&j%2)continue;
  const A=(j+(Math.abs(k)%2?.22:.02))*2*pi/N, xx=x+k*.035, n=p.length/3,r=.4110,w=.015;
  for(const [dx,dt] of [[-w,-.014],[w,.005],[w,.020],[-w,.001]])p.push(xx+dx,Math.max(0,y+r*Math.cos(A+dt)),z+r*Math.sin(A+dt));
  it.push(n,n+1,n+2,n,n+2,n+3);
 }
 const tireBits=new T.BufferGeometry();tireBits.setAttribute('position',new T.Float32BufferAttribute(p,3));tireBits.setIndex(it);tireBits.computeVertexNormals();mesh('Rãnh gai lốp chữ V',tireBits,treadMark);
}
return root;
}
