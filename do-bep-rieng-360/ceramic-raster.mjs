// Orthographic, opaque CPU fallback for browsers without a WebGL context.
// Render actual triangles front-to-back with a per-pixel depth buffer, not an SVG painter sort.
export class CeramicRaster{
 constructor(T){
  this.T=T;
  this.domElement=document.createElement('canvas');
  this.domElement.setAttribute('aria-label','Mô hình 3D, kéo để xoay');
  this.ctx=this.domElement.getContext('2d',{alpha:false});
  if(!this.ctx)throw Error('Canvas 2D unavailable');
  this.vp=new T.Matrix4();
 }
 setSize(w,h){
  const scale=Math.min(1,510/Math.max(w,h));
  const W=Math.max(1,Math.round(w*scale)),H=Math.max(1,Math.round(h*scale));
  if(this.W===W&&this.H===H)return;
  this.W=this.domElement.width=W;this.H=this.domElement.height=H;
  this.image=this.ctx.createImageData(W,H);
  this.pix=new Uint32Array(this.image.data.buffer);this.depth=new Float32Array(W*H);
 }
 pack(r,g,b){return (255<<24)|(b<<16)|(g<<8)|r;}
 collect(scene){
  const T=this.T,p=new T.Vector3(),c=new T.Color(),L=new T.Vector3(-.33,.8,.5).normalize();
  scene.updateMatrixWorld(true);this.objects=[];this.scene=scene;
  scene.traverseVisible(o=>{
   if(!o.isMesh)return;
   const g=o.geometry,a=g.getAttribute('position'),color=g.getAttribute('color');
   if(!a?.count)return;
   const w=new Float32Array(a.count*3), screen=new Float32Array(w.length),iattr=g.getIndex();
   for(let i=0;i<a.count;i++){
    p.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);
    w[i*3]=p.x;w[i*3+1]=p.y;w[i*3+2]=p.z;
   }
   const n=iattr?.count??a.count,tris=new Int32Array(n*4/3);let k=0;
   const uv=g.getAttribute('uv'), maps=[], faces=[];
   const at=i=>3*(iattr?iattr.getX(i):i);
   const groups=Array.isArray(o.material)?g.groups:[{start:0,count:n,materialIndex:0}];
   for(const s of groups){
    const m=Array.isArray(o.material)?o.material[s.materialIndex]:o.material;
    if(!m?.visible||m.opacity<.12)continue;
    const f=m.color??new T.Color(1,1,1),alpha=m.transparent&&m.opacity<.75;
    let map=null;
    if(uv&&m.map?.image){
      const im=m.map.image,W=im.width,H=im.height,c=document.createElement('canvas');
      c.width=W;c.height=H;
      const ctx=c.getContext('2d',{willReadFrequently:true});ctx.drawImage(im,0,0,W,H);
      map={W,H,data:ctx.getImageData(0,0,W,H).data,flip:m.map.flipY};
    }
    for(let i=Math.max(s.start,g.drawRange.start);i+2<Math.min(n,s.start+s.count,g.drawRange.start+g.drawRange.count);i+=3){
     const u=at(i),v=at(i+1),z=at(i+2);
     const ax=w[v]-w[u],ay=w[v+1]-w[u+1],az=w[v+2]-w[u+2];
     const bx=w[z]-w[u],by=w[z+1]-w[u+1],bz=w[z+2]-w[u+2];
     const nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx;
     const len=Math.hypot(nx,ny,nz);if(len<1e-10)continue;
     const dot=(nx*L.x+ny*L.y+nz*L.z)/len;
     const light=m.isMeshBasicMaterial?1:.78+.25*Math.max(0,dot)+.05*Math.max(0,-dot);
     c.copy(f);
     if(color&&m.vertexColors){
      const x=u/3,y=v/3,j=z/3;
      c.r*=(color.getX(x)+color.getX(y)+color.getX(j))/3;
      c.g*=(color.getY(x)+color.getY(y)+color.getY(j))/3;
      c.b*=(color.getZ(x)+color.getZ(y)+color.getZ(j))/3;
     }
     c.multiplyScalar(light).convertLinearToSRGB();
     const cc=x=>Math.round(Math.max(0,Math.min(1,x))*255);
     // On 2D fallback glass is a softly tinted opaque surface, keeping exact shape and occlusion.
     const glass=x=>alpha?x*.72+.13:x;
     faces.push(map?{map,light:Math.pow(light,1/2.2)}:null);
     tris[k++]=u;tris[k++]=v;tris[k++]=z;tris[k++]=this.pack(cc(glass(c.r)),cc(glass(c.g)),cc(glass(c.b)));
    }
   }
   if(k)this.objects.push({w,screen,tris:tris.subarray(0,k),faces,uv});
  });
 }
 render(scene,camera){
  if(!this.W)return;
  if(this.scene!==scene)this.collect(scene);
  camera.updateMatrixWorld(true);
  const M=this.vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse).elements;
  const {pix,depth,W,H}=this,hw=W*.5,hh=H*.5;
  pix.fill(this.pack(236,236,229));depth.fill(Infinity);
  for(const {w,screen:a,tris,faces,uv} of this.objects){
   for(let i=0;i<w.length;i+=3){
    const x=w[i],y=w[i+1],z=w[i+2];
    a[i]=(M[0]*x+M[4]*y+M[8]*z+M[12]+1)*hw;
    a[i+1]=(1-M[1]*x-M[5]*y-M[9]*z-M[13])*hh;
    a[i+2]=M[2]*x+M[6]*y+M[10]*z+M[14];
   }
   for(let k=0;k<tris.length;k+=4){
    const u=tris[k],v=tris[k+1],z=tris[k+2],c=tris[k+3];
    const ax=a[u],ay=a[u+1],az=a[u+2],bx=a[v],by=a[v+1],bz=a[v+2],cx=a[z],cy=a[z+1],cz=a[z+2];
    const y1=by-ay,y2=cy-ay,x1=bx-ax,x2=cx-ax,d=x1*y2-y1*x2;
    if(Math.abs(d)<.001)continue;
    const xmin=Math.max(0,Math.ceil(Math.min(ax,bx,cx)-.5)),xmax=Math.min(W-1,Math.floor(Math.max(ax,bx,cx)-.5));
    const ymin=Math.max(0,Math.ceil(Math.min(ay,by,cy)-.5)),ymax=Math.min(H-1,Math.floor(Math.max(ay,by,cy)-.5));
    if(xmax<xmin||ymax<ymin)continue;
    const material=faces[k/4],map=material?.map;
    const u0=map?uv.getX(u/3):0,v0=map?uv.getY(u/3):0;
    const us=map?uv.getX(v/3)-u0:0,ut=map?uv.getX(z/3)-u0:0;
    const vs=map?uv.getY(v/3)-v0:0,vt=map?uv.getY(z/3)-v0:0;
    const i1=y2/d,i2=-y1/d,j1=-x2/d,j2=x1/d;
    for(let y=ymin;y<=ymax;y++){
     const dy=y+.5-ay,dx=xmin+.5-ax;
     let s=dx*i1+dy*j1,t=dx*i2+dy*j2,n=y*W+xmin;
     for(let x=xmin;x<=xmax;x++,n++,s+=i1,t+=i2){
      if(s<-.000001||t<-.000001||s+t>1.000001)continue;
      const q=az+s*(bz-az)+t*(cz-az);
      if(q>=-1&&q<=1&&q<depth[n]){
       depth[n]=q;
       if(!map){pix[n]=c;continue;}
       const uu=u0+us*s+ut*t,vv=v0+vs*s+vt*t;
       const iy=Math.max(0,Math.min(map.H-1,Math.floor((map.flip?1-vv:vv)*map.H)));
       const ix=Math.max(0,Math.min(map.W-1,Math.floor(uu*map.W))),j=(iy*map.W+ix)*4;
       const L=material.light;pix[n]=this.pack(map.data[j]*L|0,map.data[j+1]*L|0,map.data[j+2]*L|0);
      }
     }
    }
   }
  }
  this.ctx.putImageData(this.image,0,0);
 }
}
