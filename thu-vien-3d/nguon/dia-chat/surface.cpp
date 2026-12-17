// Rasterise the UV charts once. All projections are in object space and
// independent of camera angle, atlas packing and the renderer used for display.
#include "field.cpp"
static V cross3(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static V unit3(V a){return a*(1.f/max(mag(a),1e-10f));}
static V blend(V a,V b,float r){return a+(b-a)*r;}
struct Pixel{uint8_t r,g,b;};
struct Corner{V p,n,mask,t;float sign,u,v;};
struct Sample{V color,grad;float rough;};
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
// Slope, drainage, lithology and mineral inclusions in a shared object space.
static Sample surfaceAt(int id,const Pixel* tex,V p,V n,V m){
 int k=id/3,j=id%3;
 float x=p.x+id*261,y=p.y,z=p.z;
 float mass=noise(x/204,y/183,z/177),grain=noise(x/17,y/14,z/11);
 float stain=noise(x/53,y/49,z/58),dust=noise(x/2,y/2,z/2);
 float run=noise((x+16*stain)/26,y/24,z/228);
 float bed=z+x*(.12f*j+.04f)-.095f*y+23*mass+8*stain+2*grain;
 bool sediment=k==4||k==6||k==10||k==16||k==17||(k>=24&&k<=27)||k>=44;
 bool crystal=k==36||k==39;
 bool polished=k==37||crystal;
 bool river=(k>=8&&k<=11)||k==18;
 bool saline=k>=12&&k<=19;
 bool cave=k>=28&&k<=31;
 V q={x+12*stain,y+16*mass,sediment?bed:z+6*stain};
 Sample a=project(tex,q,n,{0,0,1},{1,0,0},793,783,.52f);
 Sample b=project(tex+2097152,q,n,{0,0,1},{1,0,0},682,sediment?193:651,.31f);
 Sample c=project(tex+4194304,q,n,{0,0,1},{1,0,0},460,413,.17f);
 V gran={a.color.x/180,a.color.y/156,a.color.z/136};
 V slate={b.color.x/87,b.color.y/76,b.color.z/68};
 V moss={c.color.x/155,c.color.y/154,c.color.z/149};
 float w=sat((sediment?.78f:k==20?.64f:.28f)+.23f*stain+.26f*mass);
 V col=blend(gran,slate,w);
 V grad=blend(a.grad,b.grad,w);
 float wet=sat((river?.57f:saline?.32f:cave?.27f:0.f)+.61f*m.y+.25f*run+.13f*stain);
 if(saline||river)wet=sat(wet+.52f*smooth((.36f-m.x+.062f*grain)*9));
 if(sediment){
  float phase=bed*.15f+.48f*grain;
  float sand=.09f*sinf(phase)+.067f*sin(2.57f*phase)+.074f*cos(phase*.246f);
  col=col*(1+sand)+V{.07f,.048f,.021f}*sinf(phase*.41f);
 }
 if(k==1||k==2||k==5||k==13||cave||k==46)col=col*(1+.14f*run+.095f*stain);
 if(polished)col=blend(col,V{.975,.978,.98},crystal?.84f:.67f);
 float vein=.52f*x+y*.28f+z+41*mass+12*stain+3*grain+dust;
 if(k==37)vein+=.41f*y+66*noise(x/116,y/87,z/69);
 float line=bell(sinf(vein*.0094f)/(.051f+.016f*grain));
 if(!crystal&&!sediment){
  if(k==37){
   float branch=bell((vein-241-186*mass-41*stain)/6);
   float intensity=sat(.64f+.55f*mass+.37f*grain);
   col=col*(1-(.51f*line*intensity+.13f*bell(sinf(vein*.013f)/.19f)+.42f*branch));
  }
  else col=blend(col,V{1.19,1.14,1.07},line*smooth(.61f+2*mass+grain)*(river?.78f:.38f));
 }
 float edge=.5f*stain+.34f*grain+.2f*dust+.32f*mass;
 if(k==38){
  float ore=smooth((edge-.265f+.11f*run)*10);
  V inclusion=j==0?V{.34f,1.47f,1.29f}:j==1?V{1.52f,.66f,.32f}:V{1.82f,1.58f,.65f};
  col=blend(col,inclusion*(1+.26f*dust+.22f*grain),ore);
  wet=sat(wet+ore*.76f);
 }
 if(k<16||k==32||k==33||k==35){
  float cover=smooth((edge+.47f*m.y+.23f*run+.13f*n.z-.55f)*6);
  col=blend(col,moss,cover*(river?.42f:.8f));
  grad=blend(grad,c.grad,cover*.68f);
  if(!river)col=blend(col,V{1.05f,1.06f,.84f}*(1+.19f*dust),smooth((edge-.48f)*12)*.74f);
 }
 if(saline)col=col*(.95f+.21f*bell((m.x-.43f+.039f*grain)/.049f));
 float grit=polished?.024f:.085f;
 col=col*((1+grit*(dust+.74f*grain))*(1-.15f*wet));
 grad=grad*(crystal?.094f:k==37?.21f:river?.54f:1.09f)+V{grain,dust,stain}*grit;
 float rough=sat((polished?.32f:.85f)-(polished?.12f:.51f)*wet+grit*grain+.052f*stain);
 return {col,grad,rough};
}
extern "C" void raster(int k,int size,int count,const Corner* points,const unsigned* f,const Pixel* textures,Pixel* color,Pixel* tangent,Pixel* finish,uint8_t* mask){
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
   color[idx]=encode(s.color);tangent[idx]=encode(ts*.5f+V{.5,.5,.5});finish[idx]=encode({0,s.rough,0});mask[idx]=1;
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
     mask[j]=step+1;color[j]=color[t];tangent[j]=tangent[t];finish[j]=finish[t];more=true;break;
    }
   }
  }
  if(!more)break;
 }
}
