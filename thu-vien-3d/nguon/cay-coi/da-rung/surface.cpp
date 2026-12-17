// Rasterise the UV charts once. All projections are in object space and
// independent of camera angle, atlas packing and the renderer used for display.
#include "stone.cpp"
static V cross3(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static V unit3(V a){return a*(1.f/max(mag(a),1e-10f));}
static V blend(V a,V b,float r){return a+(b-a)*r;}
struct Pixel{uint8_t r,g,b;};
struct Corner{V p,n,mask,t;float sign,u,v;};
struct Sample{V color,grad;};
static Pixel encode(V c){
 auto b=[](float x){return (uint8_t)(sat(x)*255+.5f);};
 return {b(c.x),b(c.y),b(c.z)};
}
static V tile(const Pixel* image,float u,float v){
 float x=u*1024,y=v*1024;
 int i=floorf(x),j=floorf(y);
 auto texel=[&](int a,int b){
  Pixel c=image[(b&1023)*1024+(a&1023)];return V{float(c.r),float(c.g),float(c.b)};
 };
 return blend(blend(texel(i,j),texel(i+1,j),x-i),blend(texel(i,j+1),texel(i+1,j+1),x-i),y-j);
}
static Sample project(const Pixel* tex,V p,V normal,V axis,V across,float width,float length,float shift){
 V right=cross3(axis,across);
 float x=dot(p,across)/width+.16f,y=dot(p,right)/width+.75f,z=-dot(p,axis)/length+shift;
 V w={sq(sq(dot(normal,right))),sq(sq(dot(normal,across))),sq(sq(dot(normal,axis)))};
 w=w*(1.f/(w.x+w.y+w.z));
 Sample s={};
 auto layer=[&](float u,float v,float a,V U,V Vdown){
  if(a<.001f)return;
  V g=tile(tex+1024*1024,u,v);
  s.color=s.color+tile(tex,u,v)*a;
  s.grad=s.grad+(U*(g.x-127.5f)-Vdown*(g.y-127.5f))*(a/max(g.z-127.5f,56.f));
 };
 layer(x,z,w.x,across,axis*(-1));
 layer(y,z+.18f,w.y,right,axis*(-1));
 layer(x,y,w.z,across,right);
 return s;
}
// Weathering and stains painted in 3D before projection to the UV atlas.
static Sample surfaceAt(int k,const Pixel* tex,V p,V n,V m){
 float x=p.x,y=p.y,z=p.z;
 float broad=noise(x/122+5,y/135,z/161);
 float stain=noise(x/43,y/36,z/48),grain=noise(x/12,y/11,z/10);
 float grit=noise(x/1.67f,y/1.53f,z/1.74f);
 V q=p+V{12*stain,13*broad,7*stain+2*grain};
 if(k==1)q.z+=x*.119f-y*.092f;
 Sample a=project(tex,q,n,{0,0,1},{1,0,0},k==3?260:612,k==3?253:635,.316f);
 Sample b=project(tex+2097152,q,n,{0,0,1},{1,0,0},760,k==1?233:610,.107f);
 Sample c=project(tex+4194304,q,n,{0,0,1},{1,0,0},544,503,.487f);
 float patches=smooth((m.x+.32f*stain+.22f*grain+.18f*grit-.59f)*4.4f);
 if(k==3)patches=0;
 float crack=smooth((.48f-b.color.x/105.f)*10);
 V gran={a.color.x/176,a.color.y/148,a.color.z/127};
 V slate={b.color.x/83,b.color.y/73,b.color.z/65};
 V moss={c.color.x/156,c.color.y/152,c.color.z/148};
 float w=sat((k==1?.79f:.22f)+.24f*broad+.19f*stain);
 V col=blend(gran,slate,w);
 V grad=blend(a.grad-V{.098f,.098f,0},b.grad,w);
 if(k==1){
  float phase=q.z*.43f+1.76f*grain+.15f*grit;
  col=col*(1+.075f*sinf(phase)+.075f*sinf(phase*.38f));
 }
 if(k==2)col=col*(.95f+.16f*noise(x/19,y/25,z/112));
 // Near-white quartz, interrupted at the boundaries of mineral beds.
 float seam=x*.31f+y*.27f+z+12*stain+3*grain+.97f*grit;
 if(k==3)seam=1.32f*x+.22f*y+z+4*stain+1.3f*grain;
 float vein=bell(sinf(.016f*seam+1.3f)/.037f)*smooth(3*broad+.75f*grain);
 col=blend(col,V{.99,.95,.86},vein*(k==3?.72f:.46f));
 if(k!=3){
  col=blend(col,moss,patches*.89f);
  grad=blend(grad,c.grad,patches*.78f);
  float lichen=smooth((.55f*stain+.34f*grain+.22f*grit+.28f*broad-.40f)*12);
  col=blend(col,V{.83,.88,.82}*(.95f+.24f*grit),lichen*.69f);
 }
 col=col*((1+.09f*grit+.07f*grain)*(1-.23f*crack));
 grad=grad*(k==3?.65f:1.36f)+V{grain,grit,stain}*.096f;
 return {col,grad};
}
extern "C" void raster(int k,int size,int count,const Corner* points,const unsigned* f,const Pixel* textures,Pixel* color,Pixel* tangent,uint8_t* mask){
 for(int i=0;i<count;i++){
  auto a=points[f[3*i]],b=points[f[3*i+1]],c=points[f[3*i+2]];
  float x=a.u*size-.5f,y=a.v*size-.5f,bx=b.u*size-.5f,by=b.v*size-.5f,cx=c.u*size-.5f,cy=c.v*size-.5f;
  int l=max(0,(int)ceilf(min({x,bx,cx}))),r=min(size-1,(int)floorf(max({x,bx,cx})));
  int top=max(0,(int)ceilf(min({y,by,cy}))),bottom=min(size-1,(int)floorf(max({y,by,cy})));
  bx-=x;by-=y;cx-=x;cy-=y;
  float D=bx*cy-by*cx;
  if(fabsf(D)<1.e-10f)continue;
  for(int j=top;j<=bottom;j++)for(int h=l;h<=r;h++){
   float u=((h-x)*cy-(j-y)*cx)/D,v=(bx*(j-y)-by*(h-x))/D;
   if(u<-.00001f||v<-.00001f||u+v>1.00001f)continue;
   auto interp=[&](V A,V B,V C){return A+(B-A)*u+(C-A)*v;};
   V n=unit3(interp(a.n,b.n,c.n)),t=interp(a.t,b.t,c.t);
   t=unit3(t-n*dot(n,t));
   V bitan=cross3(n,t)*a.sign;
   Sample s=surfaceAt(k,textures,interp(a.p,b.p,c.p),n,interp(a.mask,b.mask,c.mask));
   V ts=unit3({dot(t,s.grad),dot(bitan,s.grad),1});
   int idx=j*size+h;
   color[idx]=encode(s.color);tangent[idx]=encode(ts*.5f+V{.5,.5,.5});mask[idx]=1;
  }
 }
 // Grow a gutter for filtering and JPEG blocks. Do not use a black atlas background.
 for(int step=1;step<=12;step++){
  bool more=false;
  for(int j=0;j<size*size;j++)if(!mask[j]){
   for(int d:{-size,size,-1,1}){
    int t=j+d;
    if(t<0||t>=size*size||(abs(d)==1&&t/size!=j/size))continue;
    if(mask[t]&&mask[t]<=step){
     mask[j]=step+1;color[j]=color[t];tangent[j]=tangent[t];more=true;break;
    }
   }
  }
  if(!more)break;
 }
}
