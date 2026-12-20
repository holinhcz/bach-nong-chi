import {Matrix4} from '../vuon-rau-3d/dist/lib/three.module.min.js'
// Canvas fallback for browsers with WebGL disabled. Depth-tested triangle rasterization.
export function software(canvas){
 const ctx=canvas.getContext('2d'), cache=new WeakMap()
 let w,h,img,z,buf
 function setSize(x,y){
  let ratio=Math.min(1000/Math.max(x,y),devicePixelRatio)
  w=canvas.width=Math.round(x*ratio);h=canvas.height=Math.round(y*ratio)
  img=ctx.createImageData(w,h);buf=new Uint32Array(img.data.buffer);z=new Float32Array(w*h)
 }
 function render(scene,camera){
  camera.updateMatrixWorld()
  let e=new Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse).elements
  const wire=scene.userData.wire
  buf.fill(0);z.fill(0)
  if(scene.userData.floor){
   // Project each 10 cm grid line, clip it to the near plane, then blend its edge.
   function project(x,y){
     return [e[0]*x+e[8]*y+e[12],e[1]*x+e[9]*y+e[13],e[3]*x+e[11]*y+e[15]]
   }
   function stamp(x,y,alpha){
     if(x<0||x>=w||y<0||y>=h)return
     const k=y*w+x,opacity=Math.round(alpha*132)
     if(opacity>(buf[k]>>>24))buf[k]=(opacity<<24)|0x798967
   }
   function line(a,b){
     if(a[2]>b[2])[a,b]=[b,a]
     if(b[2]<=camera.near)return
     if(a[2]<camera.near){
       let f=(camera.near-a[2])/(b[2]-a[2])
       a=a.map((v,j)=>v+(b[j]-v)*f)
     }
     let x0=(1+a[0]/a[2])*w*.5,y0=(1-a[1]/a[2])*h*.5
     let x1=(1+b[0]/b[2])*w*.5,y1=(1-b[1]/b[2])*h*.5
     const steep=Math.abs(y1-y0)>Math.abs(x1-x0)
     if(steep){[x0,y0]=[y0,x0];[x1,y1]=[y1,x1]}
     if(x0>x1){[x0,x1]=[x1,x0];[y0,y1]=[y1,y0]}
     const slope=(y1-y0)/(x1-x0||1)
     for(let x=Math.max(0,Math.ceil(x0));x<=Math.min(x1,steep?h-1:w-1);x++){
       const f=y0+(x-x0)*slope,y=Math.floor(f)
       if(steep){stamp(y,x,1-f+y);stamp(y+1,x,f-y)}
       else{stamp(x,y,1-f+y);stamp(x,y+1,f-y)}
     }
   }
   for(let i=-30;i<=30;i++){
     line(project(i/10,-3),project(i/10,3))
     line(project(-3,i/10),project(3,i/10))
   }
  }
  for(let o of scene.children){
   if(!o.geometry?.attributes.color||!o.geometry.index||!o.visible)continue
   let g=o.geometry,attr=g.attributes,p=attr.position.array,i=g.index.array
   if(!cache.has(g)){
    const colors=new Uint32Array(p.length/3),norm=attr.normal.array,col=attr.color.array
    for(let a=0,j=0;a<p.length;a+=3,j++){
      let x=norm[a],y=norm[a+1],u=norm[a+2],light=.44+.18*y+.77*Math.max(0,x*.55+y*.7-u*.43)+.66*Math.max(0,-x*.43+y*.53+u*.72)
      let shade=k=>Math.min(255,Math.round(Math.pow(col[4*j+k]*light/65535,.45)*255))
      colors[j]=shade(0)|(shade(1)<<8)|(shade(2)<<16)|0xff000000
    }
    cache.set(g,{colors,v:new Float32Array(p.length)})
   }
   let {colors,v}=cache.get(g)
   for(let a=0;a<p.length;a+=3){
     let x=p[a],y=p[a+1],u=p[a+2],iz=1/(e[3]*x+e[7]*y+e[11]*u+e[15])
     v[a]=(1+(e[0]*x+e[4]*y+e[8]*u+e[12])*iz)*w*.5
     v[a+1]=(1-(e[1]*x+e[5]*y+e[9]*u+e[13])*iz)*h*.5;v[a+2]=iz
   }
   for(let l=0;l<i.length;l+=3){
     const a=3*i[l],b=3*i[l+1],d=3*i[l+2]
     if(v[a+2]<=0||v[b+2]<=0||v[d+2]<=0)continue
     const ax=v[a],ay=v[a+1],bx=v[b],by=v[b+1],cx=v[d],cy=v[d+1]
     const minx=Math.max(0,Math.ceil(Math.min(ax,bx,cx))),maxx=Math.min(w-1,Math.floor(Math.max(ax,bx,cx)))
     if(maxx<minx)continue
     const miny=Math.max(0,Math.ceil(Math.min(ay,by,cy))),maxy=Math.min(h-1,Math.floor(Math.max(ay,by,cy)))
     if(maxy<miny)continue
     const den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
     if(!den)continue
     const area=Math.abs(den)
     const dr=Math.abs(by-cy)+Math.abs(cx-bx),ds=Math.abs(cy-ay)+Math.abs(ax-cx),dt=Math.abs(ay-by)+Math.abs(bx-ax)
     const span=area/Math.max(dr,ds,dt)
     const shade=attr.normal.array[a+1]*.22+.71
     const ink=.32+.63*Math.min(1,Math.max(0,(span-.7)/2.8))
     for(let y=miny;y<=maxy;y++)for(let x=minx;x<=maxx;x++){
       let r=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/den
       let s=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/den
       if(r<0||s<0||r+s>1)continue
       const ix=y*w+x,depth=r*v[a+2]+s*v[b+2]+(1-r-s)*v[d+2]
       if(depth>z[ix]){
         z[ix]=depth
         if(!wire)buf[ix]=colors[i[l]]
         else{
          let dist=area*Math.min(r/dr,s/ds,(1-r-s)/dt)
          let f=shade*(1-ink*Math.max(0,Math.min(1,(.8-dist)/.64)))
          buf[ix]=0xff000000|((40+159*f)<<16)|((41+169*f)<<8)|(12+133*f)
         }
       }
     }
   }
  }
  ctx.putImageData(img,0,0)
 }
 return {render,setSize,setPixelRatio(){}}
}
