// Orthographic, opaque CPU fallback for browsers without a WebGL context.
// Render actual triangles front-to-back with a per-pixel depth buffer, not an SVG painter sort.
export class PenRaster{
 constructor(T){
  this.T=T;
  this.domElement=document.createElement('canvas');
  this.domElement.setAttribute('aria-label','Mô hình 3D, kéo để xoay');
  this.ctx=this.domElement.getContext('2d',{alpha:false});
  if(!this.ctx)throw Error('Canvas 2D unavailable');
  this.vp=new T.Matrix4();
 }
 setSize(w,h){
  const scale=Math.min(1,(this.maxSide??620)/Math.max(w,h));
  const W=Math.max(1,Math.round(w*scale)),H=Math.max(1,Math.round(h*scale));
  if(this.W===W&&this.H===H)return;
  this.W=this.domElement.width=W;this.H=this.domElement.height=H;
  this.image=this.ctx.createImageData(W,H);
  this.pix=new Uint32Array(this.image.data.buffer);this.depth=new Float32Array(W*H);this.back=null;
 }
 pack(r,g,b){return (255<<24)|(b<<16)|(g<<8)|r;}
 collect(scene){
  const T=this.T,p=new T.Vector3(),c=new T.Color(),L=new T.Vector3(-.33,.8,.5).normalize();
  scene.updateMatrixWorld(true);this.objects=[];this.scene=scene;this.back=null;
  const cache=new WeakMap(),fineCache=new WeakMap(),Uv=new T.Vector2();
  const toLinear=new Float32Array(256);for(let i=0;i<256;i++){const x=i/255;toLinear[i]=x<=.04045?x/12.92:((x+.055)/1.055)**2.4;}
  function bitmap(map,limit=192){
   if(!map?.image)return null;
   if(cache.has(map))return cache.get(map);
   let out=null;try{
    const img=map.image,canvas=document.createElement('canvas'),w=img.width,h=img.height;
    if(w&&h){
     const d=Math.min(1,limit/Math.max(w,h));canvas.width=Math.max(1,Math.round(w*d));canvas.height=Math.max(1,Math.round(h*d));
     const cx=canvas.getContext('2d',{willReadFrequently:true});cx.imageSmoothingQuality='high';cx.drawImage(img,0,0,canvas.width,canvas.height);
     out={d:cx.getImageData(0,0,canvas.width,canvas.height).data,w:canvas.width,h:canvas.height};map.updateMatrix();
    }
   }catch{}
   cache.set(map,out);return out;
  }
  scene.traverseVisible(o=>{
   if(!o.isMesh||(this.depthOnly&&o.userData.grass))return;
   const g=o.geometry,a=g.getAttribute('position'),color=g.getAttribute('color'),uv=g.getAttribute('uv');
   if(!a?.count)return;
   const w=new Float32Array(a.count*3), screen=new Float32Array(w.length),iattr=g.getIndex();
   for(let i=0;i<a.count;i++){
    p.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);
    w[i*3]=p.x;w[i*3+1]=p.y;w[i*3+2]=p.z;
   }
   const n=iattr?.count??a.count,tris=new Int32Array(n*4/3);let k=0;
   const at=i=>3*(iattr?iattr.getX(i):i);
   let fine=null;
   let glaze=null,paintNormals=null,glassShade=null;const ns=g.getAttribute("normal");
   const groups=Array.isArray(o.material)?g.groups:[{start:0,count:n,materialIndex:0}];
   for(const s of groups){
    const m=Array.isArray(o.material)?o.material[s.materialIndex]:o.material;
    if(!m?.visible||m.opacity<.12)continue;
    const f=m.color??new T.Color(1,1,1),alpha=m.transparent&&m.opacity<.75;
    const gAlpha=m.transmission>.15?Math.round(255*Math.min(.45,.11+.25*(1-m.transmission)+.11*m.roughness)):alpha?Math.round(m.opacity*220):0;
    const accurate=!this.depthOnly&&o.userData.fineTexture&&uv&&!Array.isArray(o.material);
    const sample=uv&&!this.depthOnly?bitmap(m.map,accurate?(o.userData.terrain?2048:88):192):null;
    if(accurate&&sample){
     const xy=new Float32Array(uv.count*2);
     for(let i=0;i<uv.count;i++){
      Uv.set(uv.getX(i),uv.getY(i));m.map.transformUv(Uv);
      xy[2*i]=Uv.x*(sample.w-1);xy[2*i+1]=Uv.y*(sample.h-1);
     }
     let tex=fineCache.get(m);
     if(!tex){
      tex=new Uint32Array(sample.d.length/4);
      const tinted=f.r<.99||f.g<.99||f.b<.99;
      const rf=Math.pow(f.r,.44),gf=Math.pow(f.g,.44),bf=Math.pow(f.b,.44);
      for(let i=0;i<tex.length;i++){const k=i*4;tex[i]=tinted?this.pack(Math.round(sample.d[k]*rf),Math.round(sample.d[k+1]*gf),Math.round(sample.d[k+2]*bf)):this.pack(sample.d[k],sample.d[k+1],sample.d[k+2]);}
      fineCache.set(m,tex);
     }
     fine={xy,w:sample.w,h:sample.h,tex,detail:o.userData.soilDetail?bitmap(o.userData.soilDetail,512):null};
    }
    for(let i=Math.max(s.start,g.drawRange.start);i+2<Math.min(n,s.start+s.count,g.drawRange.start+g.drawRange.count);i+=3){
     const u=at(i),v=at(i+1),z=at(i+2);
     const ax=w[v]-w[u],ay=w[v+1]-w[u+1],az=w[v+2]-w[u+2];
     const bx=w[z]-w[u],by=w[z+1]-w[u+1],bz=w[z+2]-w[u+2];
     const nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx;
     const len=Math.hypot(nx,ny,nz);if(len<1e-10)continue;
     const dot=(nx*L.x+ny*L.y+nz*L.z)/len;
     const light=this.sunStyle?.value ? .68+.39*Math.max(0,dot)+.045*Math.max(0,-dot) : .78+.25*Math.max(0,dot)+.05*Math.max(0,-dot);
     c.copy(f);
     if(sample&&!fine){
      const p=u/3,q=v/3,j=z/3;
      Uv.set((uv.getX(p)+uv.getX(q)+uv.getX(j))/3,(uv.getY(p)+uv.getY(q)+uv.getY(j))/3);
      m.map.transformUv(Uv);
      const xx=Math.max(0,Math.min(sample.w-1,Math.floor(Uv.x*sample.w))),yy=Math.max(0,Math.min(sample.h-1,Math.floor(Uv.y*sample.h))),base=(yy*sample.w+xx)*4;
      c.r*=toLinear[sample.d[base]];c.g*=toLinear[sample.d[base+1]];c.b*=toLinear[sample.d[base+2]];
     }
     if(color&&m.vertexColors){
      const x=u/3,y=v/3,j=z/3;
      c.r*=(color.getX(x)+color.getX(y)+color.getX(j))/3;
      c.g*=(color.getY(x)+color.getY(y)+color.getY(j))/3;
      c.b*=(color.getZ(x)+color.getZ(y)+color.getZ(j))/3;
     }
     c.multiplyScalar(light);if(m.emissive){const e=Math.min(1.1,m.emissiveIntensity*.34);c.r+=m.emissive.r*e;c.g+=m.emissive.g*e;c.b+=m.emissive.b*e;}c.convertLinearToSRGB();
     const cc=x=>Math.round(Math.max(0,Math.min(1,x))*255);
     // On 2D fallback glass is a softly tinted opaque surface, keeping exact shape and occlusion.
     const glass=x=>alpha?x*.72+.13:x;
     if(gAlpha){glaze??=new Uint8Array(Math.ceil(n/3));glaze[k/4]=gAlpha;}
     const isCabinGlass=gAlpha>0&&/^2[23] · /.test(m.name);
     if(isCabinGlass){glassShade??=new Uint8Array(Math.ceil(n/3));glassShade[k/4]=1;}
     if(ns&&((m.clearcoat>.12&&m.transmission<.1)||isCabinGlass)){
      paintNormals??=new Float32Array(n);
      const ix=u/3,iy=v/3,iz=z/3,t=k/4*3;
      const x=ns.getX(ix)+ns.getX(iy)+ns.getX(iz),y=ns.getY(ix)+ns.getY(iy)+ns.getY(iz),zz=ns.getZ(ix)+ns.getZ(iy)+ns.getZ(iz),l=Math.hypot(x,y,zz)||1;
      paintNormals[t]=x/l;paintNormals[t+1]=y/l;paintNormals[t+2]=zz/l;
     }
     tris[k++]=u;tris[k++]=v;tris[k++]=z;tris[k++]=this.pack(cc(glass(c.r)),cc(glass(c.g)),cc(glass(c.b)));
    }
   }
   let dynamic=false,ancestor=o;while(ancestor){dynamic||=ancestor.userData.motion===true;ancestor=ancestor.parent;}
   const rigidIndex=o.userData.rigidBone??o.parent?.userData.rigidBone;
   if(k)this.objects.push({o,dynamic,rigidIndex,glaze,paintNormals,glassShade,w:Float32Array.from({length:a.count*3},(_,i)=>(i%3===0?a.getX(Math.floor(i/3)):i%3===1?a.getY(Math.floor(i/3)):a.getZ(Math.floor(i/3)))),screen,tris:tris.subarray(0,k),fine});
  });
  if(this.cacheStatic)this.objects.sort((a,b)=>Number(a.dynamic)-Number(b.dynamic));
 }
 render(scene,camera){
  if(!this.W)return;
  if(this.scene!==scene)this.collect(scene);
  scene.updateMatrixWorld(true);camera.updateMatrixWorld(true);
  const VP=this.vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
  const camDir=new this.T.Vector3(0,0,1).applyQuaternion(camera.quaternion);
  const coatH=new this.T.Vector3(-.45,.84,.34).normalize().add(camDir).normalize(), J=new this.T.Vector3(.60,.55,-.39).normalize().add(camDir).normalize();
  const matrixN=new this.T.Matrix3();
  const {pix,depth,W,H}=this,hw=W*.5,hh=H*.5;
  const bg=scene.background?.isColor?scene.background.clone().convertLinearToSRGB():new this.T.Color(.79,.87,.75);const sky=this.pack(Math.round(bg.r*255),Math.round(bg.g*255),Math.round(bg.b*255));
  const key=this.cacheStatic?VP.elements.map(x=>x.toFixed(5)).join(','):null;
  const hit=key&&this.back?.key===key;
  if(hit){pix.set(this.back.pix);depth.set(this.back.depth);}else{pix.fill(sky);depth.fill(Infinity);}
  let captured=false;
  let pane=null;
  if(this.objects.some(o=>o.glaze)){
   if(!this.pane||this.pane.depth.length!==pix.length)this.pane={depth:new Float32Array(pix.length),color:new Uint32Array(pix.length),alpha:new Uint8Array(pix.length)};
   pane=this.pane;pane.depth.fill(Infinity);pane.alpha.fill(0);
  }
  const Mtx=this.tmp??=new this.T.Matrix4(),temp=new Float32Array(12);
  const shadows=this.shadowInfo;
  const light=shadows?new this.T.Matrix4().multiplyMatrices(shadows.vp,VP.clone().invert()).elements:null;
  function shadeAll(){
   if(!light)return;
   const side=shadows.side,sd=shadows.depth,cut=.0052;
   for(let y=0;y<H;y++){
    const sy=1-2*(y+.5)/H;
    let u=light[0]*(1/W-1)+light[4]*sy+light[12],v=light[1]*(1/W-1)+light[5]*sy+light[13],z=light[2]*(1/W-1)+light[6]*sy+light[14];
    const dx=2*light[0]/W,dy=2*light[1]/W,dz=2*light[2]/W;
    for(let x=0,n=y*W;x<W;x++,n++,u+=dx,v+=dy,z+=dz){
     const q=depth[n];if(!Number.isFinite(q))continue;
     const U=Math.round((u+light[8]*q+1)*.5*(side-1)),V=Math.round((1-v-light[9]*q)*.5*(side-1));
     if(U<2||V<2||U>=side-2||V>=side-2)continue;
     const D=z+light[10]*q-cut,k=V*side+U;
     const s=+(sd[k]<D)+ +(sd[k+1]<D)+ +(sd[k-1]<D)+ +(sd[k+side]<D)+ +(sd[k-side]<D);
     if(s){const a=pix[n],f=1-s*.054;pix[n]=(255<<24)|(Math.round(((a>>>16)&255)*(f+.019))<<16)|(Math.round(((a>>>8)&255)*f)<<8)|Math.round((a&255)*(f-.011));}
    }
   }
  }
  function draw(ax,ay,az,bx,by,bz,cx,cy,cz,c,fine,u,v,j,gAlpha=0){
    const y1=by-ay,y2=cy-ay,x1=bx-ax,x2=cx-ax,d=x1*y2-y1*x2;
    if(!Number.isFinite(d)||Math.abs(d)<.015)return;
    const xmin=Math.max(0,Math.ceil(Math.min(ax,bx,cx)-.5)),xmax=Math.min(W-1,Math.floor(Math.max(ax,bx,cx)-.5));
    const ymin=Math.max(0,Math.ceil(Math.min(ay,by,cy)-.5)),ymax=Math.min(H-1,Math.floor(Math.max(ay,by,cy)-.5));
    if(xmax<xmin||ymax<ymin)return;
    const i1=y2/d,i2=-y1/d,j1=-x2/d,j2=x1/d;
    let U,V,Us,Vs,Ut,Vt,closer=false;
    if(fine){
     const {xy}=fine,I=u/3*2,J=v/3*2,K=j/3*2;
     U=xy[I];V=xy[I+1];Us=xy[J]-U;Vs=xy[J+1]-V;Ut=xy[K]-U;Vt=xy[K+1]-V;
     closer=!!fine.detail&&Math.max(Math.abs(Us*i1+Ut*i2),Math.abs(Vs*i1+Vt*i2),Math.abs(Us*j1+Ut*j2),Math.abs(Vs*j1+Vt*j2))<.8;
    }
    for(let y=ymin;y<=ymax;y++){
     const dy=y+.5-ay,dx=xmin+.5-ax;
     let s=dx*i1+dy*j1,t=dx*i2+dy*j2,n=y*W+xmin;
     for(let x=xmin;x<=xmax;x++,n++,s+=i1,t+=i2){
      if(s<-.000001||t<-.000001||s+t>1.000001)continue;
      const q=az+s*(bz-az)+t*(cz-az);
      if(gAlpha&&pane){
        if(q>=-1.001&&q<=1&&q<pane.depth[n]){
         pane.depth[n]=q;pane.color[n]=c;pane.alpha[n]=gAlpha;
        }
        continue;
       }
      if(q>=-1.001&&q<=1&&q<depth[n]){
       depth[n]=q;
       if(fine){
        const tx=Math.max(0,Math.min(fine.w-1,U+s*Us+t*Ut)),ty=Math.max(0,Math.min(fine.h-1,V+s*Vs+t*Vt));
        if(closer){
         const x0=tx|0,y0=ty|0,k=y0*fine.w+x0,kx=x0<fine.w-1?1:0,ky=y0<fine.h-1?fine.w:0,xx=tx-x0,yy=ty-y0;
         const a=fine.tex[k],b=fine.tex[k+kx],c=fine.tex[k+ky],d=fine.tex[k+ky+kx];
         const {detail}=fine,u=tx*40/fine.w,v=ty*35.38/fine.h;
         const g=((v-(v|0))*detail.h|0)*detail.w+((u-(u|0))*detail.w|0);
         const lift=1+Math.max(-.23,Math.min(.23,(detail.d[g*4+1]-103)/290));
         const blend=shift=>{
          const aa=(a>>>shift)&255,bb=(b>>>shift)&255,cc=(c>>>shift)&255,dd=(d>>>shift)&255;
          return Math.min(255,Math.round((((aa+(bb-aa)*xx)*(1-yy)+(cc+(dd-cc)*xx)*yy)*lift)));
         };
         pix[n]=(255<<24)|(blend(16)<<16)|(blend(8)<<8)|blend(0);
        }else pix[n]=fine.tex[((tx+.5)|0)+((ty+.5)|0)*fine.w];
       }else pix[n]=c;
      }
     }
    }
  }
  for(const {o,w,screen:a,tris,dynamic,fine,rigidIndex,glaze,paintNormals,glassShade} of this.objects){
   if((hit&&!dynamic)||(this.skipMotion&&dynamic))continue;
   if(key&&!hit&&!captured&&dynamic){
    shadeAll();this.back={key,pix:pix.slice(),depth:depth.slice()};captured=true;
   }
   let obj=o,visible=true;while(obj){if(!obj.visible){visible=false;break;}obj=obj.parent;}if(!visible)continue;
   let world=o.matrixWorld;
   if(o.isSkinnedMesh&&Number.isInteger(rigidIndex)){
    const boneWorld=o.skeleton.bones[rigidIndex].matrixWorld,boneRest=o.skeleton.boneInverses[rigidIndex];
    world=(this.skinMatrix??=new this.T.Matrix4()).copy(o.matrixWorld).multiply(o.bindMatrixInverse).multiply(boneWorld).multiply(boneRest).multiply(o.bindMatrix);
   }
   const M=Mtx.multiplyMatrices(VP,world).elements;
   const soft=o.isSkinnedMesh&&!Number.isInteger(rigidIndex),pt=soft?(this.skinPoint??=new this.T.Vector3()):null;
   const posed=soft?(o.userData.cpuPose??=new Float32Array(w.length)):w;
   if(soft)for(let i=0;i<w.length;i+=3){pt.set(w[i],w[i+1],w[i+2]);o.applyBoneTransform(i/3,pt);posed[i]=pt.x;posed[i+1]=pt.y;posed[i+2]=pt.z;}
   for(let i=0;i<w.length;i+=3){
    const x=posed[i],y=posed[i+1],z=posed[i+2];
    a[i]=M[0]*x+M[4]*y+M[8]*z+M[12];
    a[i+1]=M[1]*x+M[5]*y+M[9]*z+M[13];
    a[i+2]=M[3]*x+M[7]*y+M[11]*z+M[15];
   }
   if(camera.isOrthographicCamera){
    for(let i=0;i<a.length;i+=3){
     const x=posed[i],y=posed[i+1],z=posed[i+2];a[i]=(a[i]+1)*hw;a[i+1]=(1-a[i+1])*hh;a[i+2]=M[2]*x+M[6]*y+M[10]*z+M[14];
    }
    const N=paintNormals?matrixN.getNormalMatrix(world).elements:null;
    for(let k=0;k<tris.length;k+=4){const u=tris[k],v=tris[k+1],j=tris[k+2]; let rgb=tris[k+3],alpha=glaze?.[k/4]??0;
     if(N){
      const i=k/4*3,x=paintNormals[i],y=paintNormals[i+1],z=paintNormals[i+2];
      const X=N[0]*x+N[3]*y+N[6]*z,Y=N[1]*x+N[4]*y+N[7]*z,Z=N[2]*x+N[5]*y+N[8]*z;
      const p=Math.max(0,X*coatH.x+Y*coatH.y+Z*coatH.z),q=Math.max(0,X*J.x+Y*J.y+Z*J.z);
      let e=.19*p**20+.085*q**14+.058*p**5;
      if(glassShade?.[k/4]){
       const facing=Math.min(1,Math.abs(X*camDir.x+Y*camDir.y+Z*camDir.z));
       alpha=Math.round(255*(.086+.33*(1-facing)**3.15+.095*p**26));e=.12*p**26;
      }
      if(e>.003)rgb=this.pack(Math.min(255, (rgb&255)*(1-e)+249*e)|0,Math.min(255, ((rgb>>8)&255)*(1-e)+230*e)|0,Math.min(255, ((rgb>>16)&255)*(1-e)+230*e)|0);
     }
     draw(a[u],a[u+1],a[u+2],a[v],a[v+1],a[v+2],a[j],a[j+1],a[j+2],rgb,fine,u,v,j,alpha);}
    continue;
   }
   const N=camera.near,F=camera.far,C=(F+N)/(F-N),D=2*F*N/(F-N);
   for(let k=0;k<tris.length;k+=4){
    const u=tris[k],v=tris[k+1],z=tris[k+2],c=tris[k+3];
    const A=a[u+2],B=a[v+2],G=a[z+2];
    if(A<N&&B<N&&G<N)continue;
    if(A>=N&&B>=N&&G>=N){
     draw((1+a[u]/A)*hw,(1-a[u+1]/A)*hh,C-D/A,(1+a[v]/B)*hw,(1-a[v+1]/B)*hh,C-D/B,(1+a[z]/G)*hw,(1-a[z+1]/G)*hh,C-D/G,c);continue;
    }
    let len=0,pr=z;
    for(let j=0;j<3;j++){
     const q=j===0?u:j===1?v:z,P=a[pr+2],Q=a[q+2];
     if((P<N)!==(Q<N)){
      const t=(N-P)/(Q-P);
      temp[len++]=(1+(a[pr]+(a[q]-a[pr])*t)/N)*hw;temp[len++]=(1-(a[pr+1]+(a[q+1]-a[pr+1])*t)/N)*hh;temp[len++]=-1;
     }
     if(Q>=N){temp[len++]=(1+a[q]/Q)*hw;temp[len++]=(1-a[q+1]/Q)*hh;temp[len++]=C-D/Q;}
     pr=q;
    }
    if(len>=9)draw(temp[0],temp[1],temp[2],temp[3],temp[4],temp[5],temp[6],temp[7],temp[8],c);
    if(len===12)draw(temp[0],temp[1],temp[2],temp[6],temp[7],temp[8],temp[9],temp[10],temp[11],c);
   }
  }
  if(pane)for(let i=0;i<pix.length;i++){
   if(!pane.alpha[i]||pane.depth[i]>depth[i])continue;
   const fg=pane.color[i],bg=pix[i],w=pane.alpha[i]/255,R=w*(fg&255)+(1-w)*(bg&255),G=w*((fg>>>8)&255)+(1-w)*((bg>>>8)&255),B=w*((fg>>>16)&255)+(1-w)*((bg>>>16)&255);
   pix[i]=(255<<24)|(B<<16)|(G<<8)|R;
  }
  if(!this.depthOnly)this.ctx.putImageData(this.image,0,0);
 }
}
