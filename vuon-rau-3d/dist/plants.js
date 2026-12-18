import {Vector3 as V,Color} from './lib/three.module.min.js'
export const list=[
 ['muop-huong','Mướp hương','Luffa aegyptiaca','Dây leo','Lá có thùy nông và gân tỏa chân vịt. Hoa vàng mọc trên giàn, trái dài có sọc dọc và vết hoa khô ở chóp.'],
 ['kho-qua','Khổ qua','Momordica charantia','Dây leo','Lá xẻ sâu. Những u nổi phủ khắp vỏ. Khi chín, trái ngả cam và tách thành ba mảnh để lộ lớp áo hạt đỏ.'],
 ['dua-leo','Dưa leo','Cucumis sativus','Dây leo','Lá nhám hình tim, chóp nhọn. Trái non giữ hoa vàng ở đầu, vỏ xanh có vân sáng và gai nhỏ.'],
 ['dau-dua','Đậu đũa','Vigna unguiculata subsp. sesquipedalis','Dây leo','Thân tự quấn quanh cọc. Lá kép ba lá chét, hoa tím nhạt dạng cánh bướm, trái mọc thành cặp trên cuống dài.'],
 ['bi-do','Bí đỏ','Cucurbita moschata','Thân bò','Dây bò lan từ gốc, lá lớn có vệt bạc ở giao điểm gân. Hoa hình phễu, cuống có cạnh và nở rộng ở đáy trái.'],
 ['ca-tim','Cà tím','Solanum melongena','Cây bụi','Thân phân cành, lá phủ lông mịn, hoa tím có bao phấn vàng. Đài xanh ôm lấy đầu trái tím bóng.'],
 ['dau-bap','Đậu bắp','Abelmoschus esculentus','Thân đứng','Phiến lá xẻ thùy, hoa vàng nhạt có tâm màu rượu vang. Quả có cạnh nổi, mọc chếch lên từ nách lá.']
]
const pi=Math.PI,tau=pi*2,{sin,cos,exp,sqrt,pow,abs,min,max}=Math
const v=(...a)=>new V(...a),Y=v(0,1,0),X=v(1),Z=v(0,0,1),rad=a=>v(cos(a),0,sin(a))
const unit=a=>a.clone().normalize(),cross=(a,b)=>v().crossVectors(a,b).normalize()
function add(p,...args){let q=p.clone();for(let i=0;i<args.length;i+=2)q.addScaledVector(args[i],args[i+1]);return q}
const lerp=(p,q,f)=>p.clone().lerp(q,f),col=s=>new Color(s),blend=(a,b,t)=>a.clone().lerp(b,min(1,max(0,t))),tone=(c,k)=>c.clone().multiplyScalar(k)
const basis=d=>cross(d,abs(d.y)<.88?Y:Z),fan=(x,y,a)=>add(v(),x,cos(a),y,sin(a))
export const labels={Frame:'Giàn tre',Vine:'Thân và cuống',Coil:'Tua cuốn',Leaf:'Lá',Bloom:'Hoa và nụ',Fruit:'Quả'}
export function grow(sp,stage,lod=0){
 let seed=3371+sp*3749+stage*937,adult=stage===2,young=!stage,trellis=sp<4
 const rand=(a=0,b=1)=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return a+(b-a)*seed/4294967296}
 const meshes={},sample={},stats={leaves:0,flowers:0,fruits:0},jobs=[],obstacles=[]
 for(let k in labels)meshes[k]={p:[],c:[],f:[]}
 const {Frame,Vine,Coil,Leaf,Bloom,Fruit}=meshes
 function study(kind,fn,override=false){
  if(sample[kind]&&!override)return fn()
  let before=Object.values(meshes).map(o=>o.f.length);fn()
  let parts={}
  Object.entries(meshes).forEach(([k,o],i)=>{if(o.f.length>before[i])parts[k]=[before[i],o.f.length-before[i]]})
  if(Object.keys(parts).length)sample[kind]=parts
 }
 function grid(o,n,m,surface,loop=false){
  if(lod){
   // Keep the authored shape and all the connected parts. Resample only the surface grids.
   const f=lod===1?.7:.47
   n=Math.max(Math.min(n,2),Math.round(n*f))
   m=Math.max(Math.min(m,loop?4:3),Math.round(m*f))
  }
  const offset=o.p.length/3,w=m+(loop?0:1)
  for(let i=0;i<=n;i++)for(let j=0;j<w;j++){
   let [p,c]=surface(i/n,j/m,i,j)
   o.p.push(p.x,p.y,p.z);o.c.push(c.r,c.g,c.b)
   if(i<n&&j<m){
    let a=offset+i*w+j,b=offset+i*w+(j+1)%w
    o.f.push(a,b,a+w,b,b+w,a+w)
   }
  }
 }
 function tube(o,at,r,c,n=8,m=7,shape=null){
  let h,x,y,p,base,wide
  grid(o,n,m,(t,s,i,j)=>{
   if(j===0){
    p=at(t);h=unit(at(min(1,t+.0004)).sub(at(max(0,t-.0004))))
    x=x?unit(add(x,h,-x.dot(h))):basis(h);y=cross(h,x)
    base=typeof c==='function'?c(t):c;wide=typeof r==='function'?r(t):r
   }
   const a=tau*s,w=wide*(shape?shape(t,a):1)
   return [add(p,x,w*cos(a),y,w*sin(a)),tone(base,.955+.045*cos(3*a+t))]
  },true)
 }
 function line(o,p,q,r,c,m=7){tube(o,t=>lerp(p,q,t),r,c,1,m)}
 function arc(o,p,q,b,r,c,n=8,m=7){
  let at=t=>add(lerp(p,q,t),b,4*t*(1-t));tube(o,at,r,c,n,m);return at
 }
 function ball(o,p,d,l,r,c,m=9,k=6,flat=1){
  let x=basis(d),y=cross(d,x)
  grid(o,k,m,(t,s)=>{let w=r*sin(pi*(.0003+t*.9994));return [add(p,d,-l*cos(pi*t),x,w*cos(tau*s),y,w*flat*sin(tau*s)),tone(c,.78+.28*t)]},true)
 }
 const stem=col(['#68913f','#628144','#7c9943','#4a813b','#72883a','#797044','#718439'][sp])
 const tip=col('#a1bf4c'),oak=col('#9b7443')
 function joint(p,r,c=stem){ball(Vine,p,Y,r*1.2,r*1.06,c,8,5)}
 function cane(p,q,r){
  const d=unit(q.clone().sub(p)),length=p.distanceTo(q)
  tube(Frame,t=>lerp(p,q,t),t=>r*(1-.1*t),t=>blend(col('#976e3e'),col('#c6a366'),.22+.47*t+.065*sin(t*39)),14,13,(t,a)=>1+.024*cos(a*7+t))
  for(let t=rand(.1,.18);t<length-.01;t+=rand(.23,.34)){
   const u=add(p,d,t)
   tube(Frame,f=>add(u,d,.014*(f-.5)),f=>r*(1.03-.085*t/length+.093*sin(pi*f)),f=>blend(col('#674421'),col('#cfac6d'),sin(pi*f)),4,12)
  }
  for(let [end,s] of [[p,-1],[q,1]]){
   tube(Frame,t=>add(end,d,s*.001*t),t=>r*(s===1?.9:1)*(1-.995*t),t=>t<.34?col('#d8b478'):col('#654625'),4,13)
  }
 }
 function tie(p,d,r){
  let x=basis(d),y=cross(d,x)
  tube(Frame,t=>add(p,fan(x,y,t*tau*4.1),r,d,.023*(t-.5)),.003,col('#8d5b2b'),44,5)
  ball(Frame,add(p,x,r),d,.008,.005,col('#705131'))
  for(let s of [-1,1])line(Frame,add(p,x,r),add(p,x,r+.009,Y,-.028,Z,s*.011),.0017,oak)
 }
 function curl(p,anchor,d,r,loose=false){
  let x=basis(d),y=cross(d,x),a=rand(0,tau),b=fan(x,y,a)
  let q=add(anchor,b,r)
  let at=arc(Coil,p,q,add(v(),Y,.019,Z,.008),.0014,tip)
  tube(Coil,t=>add(anchor,fan(x,y,a+t*tau*(loose?1.8:2.75)),r*(loose?1-.86*t:1),d,t*(loose?.012:.044)),t=>.00134-.00081*t,tip,48,5)
  tube(Coil,t=>add(at(.42),Y,.045*t,fan(X,Z,11*t),.009*sin(pi*t)),t=>.00105-.00069*t,tip,20,4)
 }
 function petal(o,p,d,e,l,w,bend,colors,fold=.18){
  const side=cross(d,e)
  grid(o,12,10,(t,s)=>{
   let z=s*2-1,swell=pow(max(0,sin(pi*pow(t,1.52))),.57),a=blend(colors[0],colors[1],t**.72)
   let q=add(p,d,l*(t+fold*.42*z*z*swell),e,l*(bend*t**1.6+fold*(.4*cos(8*z)*t*t-.77*z*z)*swell),side,w*z*(.026+swell))
   return [q,tone(a,.95+.07*cos(15*z+t)+.046*cos(38*z+3*t))]
  })
 }
 function flower(p,a,s=1,bud=false){
  const e=rad(a),d=unit(add(e,Y,[.78,.73,.43,.6,1.26,-.56,1.3][sp]))
  const q=add(p,e,.046*s,Y,(sp===5?-.009:.065)*s),len=[.046,.023,.026,.032,.067,.032,.058][sp]*s
  arc(Bloom,p,q,add(v(),Y,.015*s),.0021*s,stem)
  let x=basis(d),y=cross(d,x)
  for(let i=0;i<5;i++)petal(Bloom,q,d,fan(x,y,i*tau/5),len*.45,len*.098,.62,[stem,tip],.088)
  const gold=[col('#ff9b08'),col('#ffeb37')],hues=sp===4?[col('#eb6806'),col('#ffb61a')]:sp===5?[col('#a665be'),col('#d8acfa')]:sp===6?[col('#7e1429'),col('#fff6a6')]:sp===3?[col('#c7a3ea'),col('#f4ddff')]:gold
  if(bud){ball(Bloom,add(q,d,len*.34),d,len*.39,len*.17,blend(tip,hues[1],.52));return}
  stats.flowers++
  if(sp===3){
   petal(Bloom,q,d,Y,len,len*.78,1.03,hues,.26)
   for(let k of [-1,1])petal(Bloom,q,d,unit(add(v(),x,k,Y,-.3)),len*1.1,len*.36,.42,[col('#8956c2'),col('#ccb0f3')])
   petal(Bloom,q,d,add(v(),Y,-1),len*.94,len*.3,.36,[col('#efde85'),col('#fcf5da')]);return
  }
  let n=sp===5?6:5
  for(let i=0;i<n;i++){
   let ph=i*tau/n, opening=rand(.88,1.11)
   grid(Bloom,13,14,(t,u)=>{
    let z=2*u-1,ang=ph+(z*(sp===6?.85:.63)*(.86+.23*sin(t*pi))+.19*t)
    let v1=fan(x,y,ang),point=sp===5?.54:sp===0?.37:sp===2?.49:.22
    let width=(.099+.91*pow(t,sp===4?1.91:.89))*(1-point*z*z*t**3)*opening
    let rise=(sp===4?1.18:sp===6?.68:.39)*sin(t*1.79)+.127*z*z*t+.025*sin(z*10+i)*t*t
    let c=blend(hues[0],hues[1],sp===6?min(1,max(0,(t-.28)*7)):t)
    return [add(q,d,len*rise,v1,len*width),tone(c,.95+.083*sin(z*20+i*.22)+.051*cos(32*z-t))]
   })
  }
  let peak=add(q,d,len*(sp===6?.98:sp===4?1.09:.53))
  line(Bloom,q,peak,len*.094,col('#eca523'),9)
  for(let j=0;j<(sp===6?26:9);j++){
   let f=fan(x,y,2.4*j),r=len*(sp===6?.064:.14)
   let m=add(peak,f,r,d,sp===6?-len*.41*j/26:len*.035*cos(j))
   ball(Bloom,m,d,len*(sp===5?.177:.058),len*.047,col(j%3?'#ffd239':'#fba11e'),7,4)
  }
 }
 function blossom(p,a,size,bud=false){
  if(!bud)study('Bloom',()=>flower(p,a,size))
  else flower(p,a,size,true)
 }

 function fruit(p,a,scale=1,ripe=false,open=false){
  const e=rad(a),S=scale,baseColor=col(['#4d8b2d','#70b937','#367839','#49942f','#db8127','#502061','#84a739'][sp])
  const length=[.462,.234,.224,.516,.243,.206,.155][sp]*S
  let base=add(p,e,(sp===4?.112:sp===5?.048:.028)*S,Y,(sp===6?.031:-.069)*S)
  if(sp===4)base=add(p,e,.184*S),base.y=.197*S
  let bend=add(v(),e,.019*S,Y,sp===4?.052:.018)
  const radius=[.037,.041,.028,.0057,.161,.044,.016][sp]*S
  const r=[.0058,.0032,.0043,.0022,.012,.0054,.0047][sp]*S
  arc(Fruit,p,base,bend,t=>r*(1+.54*t**3),blend(stem,oak,.28),10,9)
  let d=unit(add(v(),Y,sp===6?1:-1,e,[.099,.125,.119,.057,.0,.23,.38][sp]))
  const lat=basis(d),side=cross(d,lat)
  if(open){
   stats.fruits++
   let center=add(base,Y,-.074*S)
   for(let j=0;j<3;j++){
    let f=tau*j/3+.085
    function flesh(t,u,h=0){
     let b=rad(f+u*(1.03-.39*t)),k=t**2
     let w=(.009+.034*sin(t*pi*.87)+.095*k)*S+h
     return add(base,b,w,Y,-(.245*t-.14*t**4-.026*u*u*t)*S)
    }
    for(let sh=0;sh<2;sh++)grid(Fruit,28,16,(t,u)=>{
     let z=2*u-1
     return [flesh(t,z,sh?-.006*S:.002*S*sin(t*46+2*z)),blend(col(sh?'#ffb93c':'#ff7414'),col('#ffdd45'),.23+.28*cos(z*16+t*4))]
    })
    for(let k of [-1,1])tube(Fruit,t=>flesh(t,k,-.003*S),.0033*S,col('#ff9b19'),22,6)
    for(let k=0;k<6;k++){
     const t=.13+.71*k/6
     let m=flesh(t,k%2?.22:-.24,-.013*S)
     ball(Fruit,m,Y,.0144*S,.0103*S,col(k%2?'#d7210c':'#ef330c'),11,8)
    }
    for(let k=0;k<52;k++)ball(Fruit,flesh(rand(.16,.95),rand(-.9,.9)),Y,.005*S,.0034*S,col('#f79818'),6,4)
   }
   const pulp=add(base,Y,-.092*S)
   ball(Fruit,pulp,Y,.089*S,.023*S,col('#ffc157'),12,8)
   for(let k=0;k<23;k++){
    let t=(k+.45)/23
    const m=add(base,Y,-(.046+.125*t)*S,rad(k*2.4),.023*S)
    ball(Fruit,m,Y,.016*S,.011*S,col(k%3?'#ed1c0c':'#af1812'),10,7)
   }
   obstacles.push([center,.076*S]);return
  }
  for(let sign of sp===3?[-1,1]:[0]){
   stats.fruits++
   let curve=rand(-.12,.12),maturity=rand(.0,1),hue=blend(baseColor,tip,ripe?.02:.29)
   if(sp===1)hue=blend(col('#59a733'),col('#b9d946'),maturity*.62)
   if(sp===4)hue=ripe?blend(col('#a9521b'),col('#ee9e36'),maturity):col('#51843d')
   if(sp===5)hue=blend(col('#2c0d42'),col('#792577'),maturity*.65)
   function at(t){
    let w=(sp===4?0:curve)*t*t*length
    return add(base,d,length*t*(1+sign*.041),lat,w+sign*S*(.008*sin(t*6)+.024*t),side,.009*S*sin(pi*t),X,-sign*.009*S*sin(t*1.88))
   }
   function shape(t){
    let s=max(.00001,sin(t*pi))
    return radius*(
    sp===0?(.09+.96*s**.325)*(.59+.45*t):
    sp===1?.037+s**.67:
    sp===2?.055+.98*s**.26:
    sp===3?(.14+.86*s**.21)*(.98+.108*cos(t*82)):
    sp===4?s**.63:
    sp===5?.043+sin(pi*t**1.46)**.45:
    (.08+.94*(1-t)**.63)*(.36+.64*(1-exp(-t*24))))
   }
   function skin(t,b){
    let c=cos(b*(sp===0?10:sp===4?11:sp===6?5:8)+t*.48)
    let variation=sp===0?.027*c:sp===1?.051*c+.04*cos(b*16+t*3)*sin(t*61):sp===4?.117*c:sp===6?.17*c:sp===2?.025*c:.01*c
    let w=shape(t)*(1+variation)
    let pos=add(at(t),lat,w*cos(b),side,w*sin(b))
    if(sp===4){
     pos.y=max(.001,S*(.118+.115*cos(pi*t)-.034*cos(2*pi*t)))
    }
    let shade=.94+.071*c+.043*sin(23*b+t*.84)+.036*cos(t*11+b*4)
    let color=tone(hue,shade)
    if(sp===0||sp===2)color=blend(color,col('#b9ce63'),max(0,c)**7*(sp===0?.29:.31*t**1.46)+.13*t**4)
    if(sp===4)color=blend(color,col(ripe?'#ffe29b':'#cbda90'),.047+.116*(1-c)**2+.06*sin(22*b+t*14))
    if(sp===5)color=blend(color,col('#b75e9e'),.039+.141*t+.025*sin(24*b+t*3))
    return [pos,color]
   }
   grid(Fruit,sp===3?57:38,[40,36,26,10,66,32,25][sp],(t,s)=>skin(t,s*tau),true)
   for(let t of [.1,.28,.47,.65,.82,.95])obstacles.push([at(t),shape(t)*1.06])
   if(sp===1||sp===2){
    for(let i=0;i<(sp===1?207:84);i++){
     let t=rand(.04,.96),b=i*2.39996+rand(-.135,.135)
     let [q,h]=skin(t,b),w=shape(t)*rand(.095,.18)
     if(sp===1)ball(Fruit,q,d,w*1.63,w,tone(h,rand(.91,1.32)),7,5,.91)
     else{
      let f=fan(lat,side,b)
      ball(Fruit,q,d,.0021*S,.00171*S,tone(h,1.56),5,4)
      line(Fruit,q,add(q,f,.0034*S),t=>S*(.00074-.00063*t),col('#d9d29c'),4)
     }
    }
   }
   if(sp===4)tube(Fruit,t=>add(base,Y,.036*S*t),t=>S*(.019-.009*t),oak,5,12,(t,a)=>1+.124*cos(5*a))
   if(sp===5||sp===6){
    for(let j=0;j<6;j++){
     let b=tau*j/6
     grid(Fruit,10,6,(t,u)=>{
      let q=.006+(sp===6?.17:.29)*t,theta=b+(u-.5)*(1.43-1.34*t**2),surf=skin(q,theta)[0]
      return [add(surf,fan(lat,side,theta),S*(.0015+.004*t**5)),tone(stem,1.11-.22*abs(u-.5))]
     })
    }
   }else if(sp!==4){
    let end=at(1)
    for(let j=0;j<5;j++)petal(Fruit,end,d,fan(lat,side,j*tau/5),S*.01,.003*S,.5,[col('#92673d'),col('#593c25')],.36)
   }
  }
 }
 function bear(p,a,s,ripe,open=false){
  study('Fruit',()=>fruit(p,a,s,ripe,open),open)
 }

 const pending=[]
 function foliage(q,angle,size,tilt=0,pale=false){
  let area=sp===3?.071:[.131,.098,.123,0,.165,.106,.137][sp]
  let r=area*size,dir=rad(angle)
  const u=add(q,dir,r*rand(.52,.89),Y,r*(sp===4?rand(.9,1.53):rand(.22,.85)))
  if(u.y<r*.66)u.y=r*.71
  arc(Vine,q,u,add(v(),Y,rand(-.012,.018),dir,.013),t=>(.023-.011*t)*r,stem,7,6)
  joint(u,.016*r)
  function enqueue(p,a,w,b){
   const phase=rand(0,tau),tint=pale?rand(.58,.93):rand(.025,.68)
   pending.push({p,a,w,b,phase,tint,twist:rand(-.38,.38),age:adult&&rand()<.056&&!pale})
  }
  if(sp===3){
   for(let j=-1;j<=1;j++){
    let a=angle+j*1.27
    let z=add(u,rad(a),r*(j===0?.42:.245),Y,r*(j===0?.15:.025))
    line(Vine,u,z,.00122,stem)
    enqueue(z,a,r*(j?.81:1),tilt+rand(-.24,.31))
   }
  }else enqueue(u,angle,r,tilt+rand(-.24,.29))
 }
 function drawLeaf(job,index){
  const {p,a,w,b,phase,tint,twist,age}=job
  const lobes=[.195,.398,.108,.024,.083,.11,.26][sp],amp=[1.9,2.23,1.99,1.52,2.26,1.66,2.21][sp]
  const depth=[1.47,1.37,1.57,1.81,1.39,1.84,1.5][sp],width=[1.13,1.17,1.05,.73,1.14,.94,1.18][sp]
  const palette=[['#205c2e','#87bc39'],['#236533','#95cd3e'],['#235f37','#84ba43'],['#175631','#86bf4f'],['#215535','#77984a'],['#375f35','#95b650'],['#235a2d','#90bc4e']][sp]
  const base=age?col('#a09a39'):blend(col(palette[0]),col(palette[1]),tint**1.52)
  let head,side,normal,dip,factor
  function setup(turn,lift,scale,roll=0){
   let e=rad(a+turn),u=Y.clone(),d=b+lift
   head=add(v(),e,cos(d),u,sin(d))
   let h=cross(Y,e),g=cross(head,h)
   side=add(v(),h,cos(twist+roll),g,sin(twist+roll));normal=cross(head,side)
   dip=.246+.072*sin(phase);factor=w*scale
  }
  function profile(s){
   const f=amp*s,z=abs(s),lobed=cos((sp===1?6:sp===5?7:5)*pi*s+.13*sin(4*s+phase))
   const waves=1-lobes*pow(.5-.5*lobed,2.1)
   let edge=(sp===3?.006:.033)*sin(34*pi*s+phase)+.036*sin(12*s+phase)
   return (1-.525*z**1.56)*(1-.977*z**9)*(waves+edge)
  }
  function coord(t,s,D=0){
   let h=profile(s),theta=s*amp,l=t*h
   let z=abs(s),crimp=(sp===3?.012:.037)*cos(25*s+phase+t*3)*sin(t*pi)
   let r=factor*l
   let y=(.134*abs(sin(theta))+.052*sin(8*s+t*3+phase)+crimp)*l
   y-=dip*l*l*(1+.48*cos(theta))+.082*t**3*l*sin(14*s+phase)
   return add(p,head,r*depth*cos(theta),side,r*width*sin(theta),normal,y*factor+D)
  }
  let best=1e12,params
  for(let k=0;k<30;k++){
   let offset=k%2?1:-1
   let opt=[k===0?0:offset*(.132+.18*(k%6)),k===0?0:((k*5)%9-4)*.142,k<17?1:k<25?.89:.76,k<8?0:.23*offset]
   setup(...opt)
   const ctr=coord(.55,0),r=factor*.72
   let cost=k*.021
   for(let [x,R] of obstacles){
    let d=ctr.distanceTo(x)
    if(d<r+R)cost+=3.5*(1-d/(r+R))**2
   }
   for(let [x,R] of jobs){
    let d=ctr.distanceTo(x)
    if(d<r+R)cost+=3*(1-d/(r+R))**2
   }
   for(let j=-7;j<=7;j++){
    let u=coord(.999,j/7)
    if(u.y<.005)cost+=100-20*u.y
   }
   if(cost<best){best=cost;params=opt}
   if(best<.041)break
  }
  setup(...params)
  jobs.push([coord(.55,0),factor*.72])
  function blade(){
   if(sp===3||sp===5){
    function coordP(t,z,r=0){
     let half=width*pow(max(0,sin(pi*t**.83)),.81)*(.96-.24*t)
     if(sp===5)half*=1+.12*sin(t*25+z*.83)+.027*sin(t*62)
     const y=.127*z*z*half+(.061*sin(23*t-5*abs(z)+phase)-.071*t)*abs(z)*half-.36*t*t+.023*sin(6*t)*z
     const u=add(p,head,t*depth*factor,side,(half+.003)*z*factor,normal,y*factor+r)
     u.y=max(.002,u.y)
     return u
    }
    grid(Leaf,sp===5?33:19,12,(t,s)=>{
     let z=2*s-1,lit=.89+.1*cos(3*z)+.055*cos(25*t-5*abs(z)+phase)+.045*sin(12*t+2*z)
     return [coordP(t,z),tone(base,lit)]
    })
    let rib=blend(base,col('#d9d589'),.58)
    tube(Leaf,t=>coordP(t,0,.00016),t=>factor*(.013-.012*t),rib,17,5)
    for(let j=0;j<6;j++)for(let k of [-1,1]){
     let a=.064+.127*j+.012*k
     tube(Leaf,t=>coordP(a+.194*t,k*.906*t**.79,.00017),t=>factor*(.006-.005*t),rib,8,4)
    }
    stats.leaves++
    return
   }
   const nx=sp===1?90:70
   grid(Leaf,10,nx,(t,u)=>{
    const z=2*u-1
    let light=.87+.23*t+.047*sin(32*z+phase+t*7)+.065*sin(15*z-6*t+phase)+.036*cos(61*z+phase+12*t)
    if(sp===4)light+=.46*pow(max(0,sin(t*29+phase+sin(z*36)*2)),4)*max(0,cos(z*5*pi))**2
    const color=blend(tone(base,light*(.93+.076*sin(t*36+z*19)*cos(z*38))),col('#d9d581'),age&&t>.88?.31:.063*abs(z))
    let point=coord(.001+.999*t,z)
    point.y=max(.002,point.y)
    return [point,color]
   })
   let veins=sp===3?2:sp===1?4:3
   const mid=blend(base,col('#d6dd8c'),.48)
   for(let j=-veins;j<=veins;j++){
    let s=j/(sp===1?6:sp===3?4:5)
    let along=t=>coord(t*.955,s,.00022)
    tube(Leaf,along,t=>factor*(.0109-.0097*t)*(j?.7:1),mid,9,4)
    for(let k of [-1,1])for(let q=0;q<(j?1:4);q++){
     let start=.18+q*(j?.26:.141),f1=along(start)
     let f2=coord(start+.165,s+k*(j?.089:.147),.00015)
     arc(Leaf,f1,f2,normal.clone().multiplyScalar(.0012),t=>factor*(.0038-.0031*t),blend(base,mid,.72),4,3)
    }
   }
   stats.leaves++
  }
  if(index===Math.floor(pending.length*.53))study("Leaf",blade)
  else blade()
 }

 function tower(){
  const h=young?.87:1.76,w=young?.56:1.017,z=young?.32:.47
  const heights=young?[.35,.69]:[.52,1.02,1.51]
  for(let s of [-1,1]){
   for(let f of [-1,1]){
    let low=v(s*w,0,f*z),high=v(s*w,h+.152,f*z)
    cane(low,high,.0249)
    for(let t of heights){
     let q=v(s*w,t,f*z)
     tie(q,Y,.026)
    }
    tie(add(high,Y,-.113),Y,.029)
   }
   for(let t of heights)cane(v(s*(w+.032),t,-z-.089),v(s*(w+.032),t,z+.089),.014)
   cane(v(s*w,h,-z-.118),v(s*w,h,z+.118),.021)
   cane(v(-w-.132,h+.032,s*z),v(w+.132,h+.032,s*z),.019)
   for(let f of [-1,1]){
    let p=v(s*(w-.017),h-.36,z*f),q=v(s*(w-.39),h+.022,z*f)
    cane(p,q,.013);tie(p,Y,.026);tie(q,X,.025)
   }
  }
  for(let f of [-.16,.16])cane(v(-w-.124,h+.03,f),v(w+.124,h+.03,f),.016)
  for(let j=young?-2:-3;j<=(young?2:3);j++){
   let x=(young?.224:.296)*j
   cane(v(x,h+.062,-z-.134),v(x,h+.062,z+.134),.0135)
   for(let s of [-1,1])tie(v(x,h+.053,s*z),Z,.022)
  }
  for(let s of [-1,1])for(let f of [-1,1]){
   let a=s===1?0:pi,tall=young?rand(.46,.83):h
   const at=t=>v(s*w+.032*cos(t*16+.6),t*tall,z*f+.032*sin(t*16+.6))
   tube(Vine,at,t=>.007-.003*t,t=>blend(stem,tip,.52*t),56,9)
   let n=young?6:16
   for(let i=1;i<=n;i++){
    let b=i/n,p=at(b),theta=a+(i%2?1:-1)*rand(.7,2.27)
    joint(p,.0053)
    foliage(p,theta,(young?.66:1.04)*rand(.81,1.17)*(young&&i>=n-1?.61:1),young?.14:-.03,i>=n-1)
    if(i%3===1)curl(p,v(s*w,p.y+.039,z*f),Y,.0267)
    if(!young&&i%4===2){
     let e=rad(theta),q=add(p,e,rand(.099,.183),Y,.117)
     let f1=arc(Vine,p,q,Y.clone().multiplyScalar(.03),.0037,stem)
     foliage(f1(.49),theta+1.31,.76,.14);foliage(q,theta,.83,.05)
     if(i!==2)blossom(q,theta,.83,i===6&&s<0)
     if(adult&&i===6&&s*f>0)bear(q,theta,.71,true)
    }
   }
   if(young){curl(at(1),add(at(1),Y,.075,Z,.038),Y,.016,true);continue}
   let end=at(1),axis=v(s*w,h+.089,f*z)
   arc(Vine,end,axis,rad(a).multiplyScalar(.042),.0042,stem)
   let steps=adult?12:8
   let reach=(s===f?1.45:1.31)*(adult?1:.71)
   const path=t=>v(s*(w-t*reach),h+.089+.042*sin(12*t),f*z+.079*sin(t*13))
   tube(Vine,path,t=>.005-.0028*t,stem,44)
   for(let i=0;i<=steps;i++){
    let b=i/steps,p=path(b),angle=f*pi/2+(i%2?-1:1)*rand(.11,1.23)
    joint(p,.005)
    foliage(p,angle,rand(.91,1.33),rand(-.54,.16),i>=steps-1)
    if(i%3===0)curl(p,v(p.x,h+.032,f*z),X,.021)
    if(i%2===0){
     let q=add(p,Z,-f*rand(.31,.49),X,-s*.19,Y,rand(-.014,.09))
     let part=arc(Vine,p,q,rad(a).multiplyScalar(.07),t=>.004-.0015*t,stem,10)
     for(let k=1;k<=3;k++){
      let u=part(k/3)
      foliage(u,angle+pi+rand(-1.2,1.2),rand(.87,1.32),rand(.07,.52),k===3)
     }
     if(i%4===0)blossom(q,angle,rand(.9,1.18))
    }
    if(i%3===1||i===steps)blossom(p,angle,rand(.93,1.2),i===steps&&f<0)
   }
   if(adult){
    // Free lateral spilling over the rail, with progressively smaller new leaves.
    for(let b of [.092,.635]){
     const origin=path(b),drop=rand(.295,.69)
     let trail=t=>add(origin,X,-s*(.21*t+.077*sin(t*5)),Z,f*(.197*sin(t*2.12)+.067*t),Y,.051*sin(t*pi)-drop*t**1.61)
     tube(Vine,trail,t=>.0036-.0024*t,stem,20,6)
     for(let k=1;k<=6;k++)foliage(trail(k/6),f*1.57+(k%2?1.12:-1.09),1.13-k*.076,-.56,k>4)
     curl(trail(1),add(trail(1),X,.067,Y,-.05),X,.018,true)
     blossom(trail(.4),f*1.57,.83,b>.4)
    }
   }
   let sites=adult?(f>0?[.155,.479,.828]:[.293,.67]):[.42]
   for(let [j,t] of sites.entries()){
    let o=path(t),q=add(o,Z,f*(.16+.04*j),Y,-.098)
    if(f<0)q.z=o.z+.168
    arc(Vine,o,q,add(v(),Z,f*.03,Y,.035),.0038,stem)
    let long=adult?(.8+.41*rand()):.5
    bear(q,a+.79,long,adult,adult&&sp===1&&s===-1&&f>0&&j===1)
   }
   curl(path(1),add(path(1),Y,.099,Z,f*.085),Y,.021,true)
  }
 }
 function beans(){
  const count=5,h=young?.87:1.95
  for(let i=0;i<count;i++){
   let a=tau*i/count+.31,e=rad(a),r=add(v(),e,young?.316:.571)
   const d=unit(add(v(),Y,h,e,young?-.266:-.52)),x=basis(d),y=cross(d,x)
   const point=t=>add(r,d,t)
   cane(point(0),point(young?1.09:2.23),.0175)
   if(i===0)tie(v(0,young?.897:1.989,0),Y,.073)
   const height=young?rand(.41,.74):rand(1.89,2.11)
   const at=t=>add(point(t*height),fan(x,y,19*t*height+.34*sin(9*t)),.021)
   tube(Vine,at,t=>.004-.0019*t,stem,young?42:137,8)
   let n=young?4:15
   for(let j=1;j<=n;j++){
    let p=at(j/n),ang=a+rand(-1.13,1.12)
    foliage(p,ang,young?.76:1.33,.12,j===n)
    if(!young&&j%2===1){
     let q=add(p,rad(ang),rand(.103,.27),Y,rand(.042,.19))
     let f=arc(Vine,p,q,add(v(),Y,.055),.003,stem)
     foliage(f(.43),ang+1.14,1.19,.07)
     foliage(q,ang,1.12,.19)
     if(j>3)blossom(q,ang,1.13,j===13)
     if((adult&&j>=5&&j<=11&&j!==7)||(!adult&&j===9))bear(q,ang,adult?rand(.74,1.16):.52,adult)
    }
   }
   let apex=at(1),tipPos=add(apex,e,.128,Y,.094)
   arc(Vine,apex,tipPos,add(v(),Y,.051),t=>.0022-.0016*t,tip)
   foliage(tipPos,a,.47,.33,true)
  }
 }
 function pumpkin(){
  let n=young?2:adult?7:5
  for(let i=0;i<n;i++){
   let a=tau*i/n+rand(-.1,.1),p=v(0,.018,0),len=young?4:adult?10:8
   for(let j=0;j<len;j++){
    let z=j%2?-1:1,ang=a+rand(-.45,.45)
    let q=add(p,rad(ang),rand(.11,.171));q.y=.013+.023*rand()+.143*(j/len)**8
    if(!j) p.y=0
    let side=ang+1.41*z
    arc(Vine,p,q,add(v(),Y,.015,rad(side),.02),.009-.005*j/len,stem)
    joint(q,.008)
    foliage(q,side,(young?.73:1)*rand(.71,1.28),rand(.16,.55),j===len-1)
    if(!young&&j===4){
     const branch=add(q,rad(side),.42,Y,.017)
     let runner=arc(Vine,q,branch,add(v(),rad(a),.063,Y,.006),t=>.006-.003*t,stem,14)
     for(let k=1;k<=4;k++){
      let anchor=runner(k/4)
      joint(anchor,.005)
      foliage(anchor,side+1.28*(k%2?1:-1),rand(.89,1.13),.44,k===4)
     }
     curl(branch,add(branch,Y,.034,rad(side),.087),X,.024,true)
    }
    if(j%3===2)curl(q,add(q,rad(ang),.097,Y,.049),rad(side),.024,true)
    if(!young&&j===(i%2?5:7))blossom(q,side,rand(1,1.32))
    if(!young&&j===len-2&&i%2===0)bear(q,ang+z*.31,adult?rand(.85,1.22):.55,adult&&i!==2)
    p=q
   }
  }
 }
 function bush(){
  const ok=sp===6,H=(ok?[.26,.97,1.41]:[.18,.57,.71])[stage]
  function shoot(p,theta,length,n,width,main){
   let e=rad(theta),f=cross(Y,e)
   function path(t){
    return add(p,Y,t*length,e,length*(main?.056:.64)*t*(1.18-.19*t),f,length*.029*sin(t*7))
   }
   tube(Vine,path,t=>width*(1-.77*t),t=>blend(col(ok?'#76653b':'#75505a'),stem,t),26,11)
   for(let i=1;i<=n;i++){
    let t=i/n,q=path(t),a=theta+i*2.39996+rand(-.38,.38)
    joint(q,width*(1.22-.73*t))
    let size=(main?1.22:.96)*(young?.61:1)*rand(.88,1.26)*(1-.44*t**5)
    foliage(q,a,size,rand(-.24,.31)+.27*t,t>.93)
    if(young)continue
    if(main&&i>=2&&i<(ok?6:9)){
     shoot(q,a+.16,H*rand(.41,.71),ok?6:7,width*.58,false)
    }
    let flowerPoint=ok?i===n-1:i===n-1||main&&i===n-3
    if(flowerPoint)blossom(q,a+.78,rand(.87,1.29))
    if(i===n)blossom(q,a+1,.67,true)
    if(adult&&(ok?i>=(main?6:3)&&i<n-1:i===(main?7:4)||i===6&&!main&&rand()<.49)||!adult&&i===n-2&&main){
     let b=a+.66,m=add(q,rad(b),ok?.018:.092,Y,.013)
     arc(Vine,q,m,add(v(),Y,.016),.0043,stem)
     bear(m,b,adult?rand(.69,1.11):.54,adult)
    }
   }
  }
  shoot(v(),.61,H,young?7:ok?15:11,young?.006:ok?.018:.013,true)
 }
 if(sp<3)tower()
 else if(sp===3)beans()
 else if(sp===4)pumpkin()
 else bush()
 pending.forEach(drawLeaf)
 return {meshes,sample,stats}
}

