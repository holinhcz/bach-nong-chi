/* Two independent kitchen models; unit: meter, up: Y. */
const TAU=Math.PI*2;
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const mix=(a,b,t)=>a+(b-a)*t;

export function build(T,id,{basic=false}={}){
  if(id==='thau-nhom')return basin(T,basic);
  if(id==='ro-tre-kin')return basket(T,basic);
  throw Error('Unknown kitchen model '+id);
}

function buffers(T,p,colors,idx,packed=false){
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(p,3));
  if(colors){
    if(packed){const out=new Uint8Array(colors.length/3*4);for(let i=0,j=0;i<colors.length;i+=3,j+=4){for(let k=0;k<3;k++)out[j+k]=Math.round(clamp(colors[i+k],0,1)*255);out[j+3]=255;}g.setAttribute('color',new T.BufferAttribute(out,4,true));}
    else g.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  }
  g.setIndex(idx);g.computeVertexNormals();return g;
}
function add(T,group,name,geometry,material){
  const m=new T.Mesh(geometry,material);m.name=name;m.castShadow=true;m.receiveShadow=true;group.add(m);return m;
}
function ring(T,r,t,y,n,g,group,material,name){
  const m=add(T,group,name,new T.TorusGeometry(r,t,n,g),material);
  m.rotation.x=-Math.PI/2;m.position.y=y;return m;
}

function basin(T,basic){
  const group=new T.Group();group.name='Thau nhôm gõ tay';
  // Continuous section through bottom, outside, folded bead and inner surface.
  const outline=[
    [.0001,0],[.081,0],[.094,0],[.103,0],[.107,.0007],[.115,.003],
    [.125,.007],[.134,.012],[.144,.020],[.153,.030],[.162,.043],[.170,.055],[.179,.071],
    [.187,.087],[.194,.103],[.198,.112],[.199,.115],
    [.200,.1178],[.2025,.1197],[.2051,.1191],[.207,.1174],[.2072,.1147],
    [.2063,.1124],[.2041,.1112],[.2017,.1119],[.1997,.1139],
    [.198,.1138],[.1964,.1112],[.1922,.1026],[.185,.0865],[.1762,.0703],
    [.1672,.0547],[.1593,.0428],[.1500,.030],[.1412,.0208],[.1319,.0138],
    [.1232,.0095],[.116,.0068],[.111,.0056],[.096,.0048],[.078,.0047],[.050,.0047],[.0001,.0047]
  ];
  const nr=basic?52:84,p=[],col=[],idx=[];
  const dark=new T.Color(0x85898d),light=new T.Color(0xb8bfc4),edge=new T.Color(0xd2d7da);
  const place=(r,y,j,ri)=>{
    const a=TAU*j/nr;
    const t=clamp((y-.007)/.111,0,1), body=(r>.109&&ri<17)||(ri>26&&r>.109);
    const fac=Math.sin(a*8+.38)*.00032+Math.sin(a*17+1.6)*.00017;
    const wave=body?(Math.sin(a*17+ri*.69)*Math.cos(a*9-ri*.81)+.36*Math.sin(a*33-ri*1.9))*.00044:0;
    const rr=r+fac*t+wave;
    const yy=y+(y>.105 ?(.00037*Math.sin(a*7+.7)+.00016*Math.cos(a*15)) : 0);
    p.push(rr*Math.cos(a),yy,rr*Math.sin(a));
    const use=.052*Math.sin(a*5+ri*1.4)+.038*Math.sin(a*17-ri)+.027*Math.cos(a*30+ri*1.5);
    const depth=ri<5?.19:ri>=36?.70:ri<17?.43+.21*t:.64;
    const c=dark.clone().lerp(light,clamp(depth+use,.04,.9));
    if(ri>=17&&ri<=26)c.lerp(edge,ri<=21?.61:.22);
    col.push(c.r,c.g,c.b);
  };
  for(let i=0;i<outline.length;i++)for(let j=0;j<nr;j++)place(...outline[i],j,i);
  for(let i=0;i<outline.length-1;i++)for(let j=0;j<nr;j++){
    const a=i*nr+j,b=i*nr+(j+1)%nr,c=a+nr,d=b+nr;idx.push(a,c,b,b,c,d);
  }
  // The underside and wet interior share a closed double-sided thickness; visible normals face out.
  const geom=buffers(T,p,col,idx,!basic);
  if(geom.attributes.normal.getY((outline.length-2)*nr)<0){
    for(let i=0;i<idx.length;i+=3)[idx[i+1],idx[i+2]]=[idx[i+2],idx[i+1]];
    geom.setIndex(idx);geom.computeVertexNormals();
  }
  const alloy = new T.MeshStandardMaterial({vertexColors:true,roughness:basic?.78:.43,metalness:basic?0:.67,side:T.FrontSide});
  add(T,group,'Lòng thau hai mặt và vành cuộn',geom,alloy);
  const footMat=new T.MeshStandardMaterial({color:0x888980,roughness:.58,metalness:basic?0:.55});
  ring(T,.096,.0012,.0012,basic?5:7,basic?40:72,group,footMat,'Gân chân dập');
  return group;
}

function basket(T,basic){
  const group=new T.Group();group.name='Rổ tre đan sít';
  const H=.120, radAt=y=>.106+.079*Math.pow(clamp(y/H,0,1),.80);
  const n=basic?48:64, rows=basic?15:20;
  const pal=new T.Color(0xbc955e),shade=new T.Color(0x856642),stripe=new T.Color(0xcfac75);
  const weaveMat=new T.MeshStandardMaterial({vertexColors:true,roughness:.94,metalness:0,side:T.DoubleSide});
  const floorR=.107, floorY=.0036;
  const piece=(name,gen)=>{
    const p=[],c=[],ix=[];
    gen((x,y,z,h)=>{
      p.push(x,y,z);const q=shade.clone().lerp(pal,clamp(h,.07,.99));c.push(q.r,q.g,q.b);return p.length/3-1;
    },(a,b,c,d)=>{ix.push(a,b,c,b,d,c);});
    return add(T,group,name,buffers(T,p,c,ix,!basic),weaveMat);
  };
  // Dense basket floor: orthogonal ribbons alternately cross on top, clipped to the circular bottom.
  piece('Đáy tre đan nong mốt',(v,q)=>{
    const pitch=basic?.0078:.00625,nf=Math.floor(floorR/pitch);
    for(let orient=0;orient<2;orient++)for(let lane=-nf;lane<=nf;lane++){
      const b=lane*pitch,w=Math.min(pitch*.46,(floorR-Math.abs(b))*.67);
      const reach=Math.sqrt(Math.max(0,floorR*floorR-(Math.abs(b)+w)**2));
      const segs=Math.ceil(reach*2/pitch);
      let prev;
      for(let k=0;k<=segs;k++){
        const t=mix(-reach,reach,k/Math.max(1,segs));
        const y=floorY+.00064*Math.cos(Math.PI*t/pitch+Math.PI*(lane+orient));
        const xy=(a,ls)=>orient?v(a,y,ls,.79+.10*Math.cos(lane*2.1+orient)) :v(ls,y,a,.70+.11*Math.cos(lane*2.2));
        const now=[xy(t,b-w),xy(t,b+w)];
        if(prev)q(prev[0],prev[1],now[0],now[1]);prev=now;
      }
    }
  });
  const low=.0044,high=.1140,dy=(high-low)/rows;
  piece('Nan ngang đan sít quanh thân',(v,q)=>{
    for(let row=0;row<rows;row++){
      const y0=low+(row+.51)*dy, half=dy*.48;
      let first, prev;
      for(let j=0;j<n;j++){
        const a=j*TAU/n, pulse=((row+j)%2===0?1:-1),w=.00114*pulse;
        const y=y0+.00026*Math.sin(5*a+row*.37);
        const polar=(d,shift)=>{
          const yy=y+d,r=radAt(yy)+w+shift+.00048*Math.cos(a*4+.5)*yy/H;
          return v(r*Math.cos(a),yy,r*Math.sin(a),.69+.112*pulse+.09*Math.sin(row*1.32+a*2.7)+.045*Math.cos(a*11+row));
        };
        const now=[polar(-half,0),polar(half,0)];
        if(j===0)first=now;
        if(prev)q(prev[0],prev[1],now[0],now[1]);prev=now;
      }
      q(prev[0],prev[1],first[0],first[1]);
    }
  });
  piece('Nan dọc luồn qua từng lớp',(v,q)=>{
    for(let k=0;k<n;k++){
      let prev;
      const baseAngle=TAU*k/n;
      for(let j=0;j<=rows+1;j++){
        const y=j===0?floorY:j===rows+1?high:low+(j-.5)*dy;
        const a=baseAngle+.0015*Math.sin(k*3.4+y*36);
        const lift=(j===0||j===rows+1?0:(((k+j-1)%2===0)?-1:1))*.00136;
        const r=radAt(y)+lift+.00048*Math.cos(a*4+.5)*y/H, h=.73+.12*Math.cos(k*3.7)+.085*((k+j)%2);
        const w=Math.min(.00198,Math.PI*r/n*.74)/r;
        const p=[v(r*Math.cos(a-w),y,r*Math.sin(a-w),h-.05),v(r*Math.cos(a+w),y,r*Math.sin(a+w),h+.07)];
        if(prev)q(prev[0],prev[1],p[0],p[1]);prev=p;
      }
    }
  });
  // Two bamboo hoops capture the cut tips; wrap stitches loop under and over the hoops.
  const rimr=radAt(high);
  const rimMat=new T.MeshStandardMaterial({color:stripe,roughness:.88}), footmat=new T.MeshStandardMaterial({color:0x997547,roughness:.96});
  ring(T,rimr,.0043,.1157,basic?7:9,basic?48:64,group,rimMat,'Cạp tre ngoài');
  ring(T,rimr-.0048,.0029,.1149,basic?6:8,basic?48:64,group,rimMat,'Cạp tre trong');
  ring(T,.1038,.0025,.0025,8,basic?40:64,group,footmat,'Vành kê dưới đáy');
  piece('Mối lạt quấn cạp',(v,q)=>{
    const ns=basic?26:36,sg=basic?7:8;
    for(let i=0;i<ns;i++){
      const a=i*TAU/ns;let first,prev;
      for(let k=0;k<sg;k++){
        const t=k*TAU/sg,r=rimr-.0020+.0076*Math.cos(t),y=.1152+.0054*Math.sin(t),b=a+.009*Math.sin(t);
        const w=.00125/r,h=.32+.135*Math.cos(i*3.3);
        const p=[v(r*Math.cos(b-w),y,r*Math.sin(b-w),h),v(r*Math.cos(b+w),y,r*Math.sin(b+w),h+.11)];
        if(k===0)first=p;
        if(prev)q(prev[0],prev[1],p[0],p[1]);prev=p;
      }
      q(prev[0],prev[1],first[0],first[1]);
    }
  });
  return group;
}
