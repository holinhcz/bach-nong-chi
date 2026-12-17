// Rasterise the UV charts once. All projections are in object space and
// independent of camera angle, atlas packing and the renderer used for display.
#include "wood.cpp"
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
 // Two planes share an axis along the fibres. At broken ends the third
 // plane picks up short transverse grain. Normal slopes follow each plane.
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
static Sample surfaceAt(int k,const Pixel* tex,V p,V n,V m){
 float x=p.x,y=p.y,z=p.z;
 V axis={1,0,0},across={0,1,0};
 V q=p;
 if(k<2){
  float a=x/760;
  q.y-=k?59*sinf(4*a+.9f)-19*a:-83*sinf(2.7f*a+.52f)+24*sinf(5*a);
  q.z-=k?21*sinf(4.8f*a+.6f)-24*a:22*sinf(6*a+.5f)-36*a;
  if(k==0){
   float knot=bell((x-405)/85)*bell((z-341)/80)*smooth(-y/90);
   q.z+=38*knot*tanhf((z-341)/18);
  }
 }else{
  axis={0,0,1};across={1,0,0};
  float t=z/672;
  q.x-=66*t-31*sinf(t*4);q.y-=39*sinf(4*t);
 }
 float coarse=noise(x/75,y/67,z/63),mid=noise(x/22,y/19,z/24),grit=noise(x/3,y/3,z/3);
 q=q+V{5*mid,9*coarse+3*mid,7*coarse+3*mid};
 float coverage=smooth(2.65f*(m.x-.47f)+.72f*mid+.34f*grit);
 // Torn wood has denser latewood along eccentric growth rings.
 float radius=k==2?hypotf(q.x-36,q.y+11):hypotf(q.y-23,q.z-208);
 float rings=sinf(.79f*radius+.75f*mid+.31f*grit+.036f*p.z);
 float late=smooth((rings-.51f)*2.3f)*(1-coverage)*sat(-m.y)*(1-m.z);
 Sample bark=project(tex,q,n,axis,across,461,621,.217f*k);
 Sample wood=project(tex+2097152,q,n,axis,across,297,486,.38f*k);
 // Follow the changing direction at the branch collars or buttress roots.
 if(m.z>.01f){
  V branch= k==2 ? (z>248?V{-.75f,.41f,.66f}:V{x,y,-135}) :
     (k?V{.59f,.14f,.83f}:(x<0?V{-.49f,-.32f,.91f}:(y<-120?V{.3f,-.84f,.46f}:V{.3f,.68f,.75f})));
  if(k==2&&z<=248){
   float ang=atan2f(y,x);
   q=V{ang*200.05776f,z,sqrtf(x*x+y*y)};
   branch={0,0,1};
   n=V{dot(n,{-sinf(ang),cosf(ang),0}),n.z,dot(n,{cosf(ang),sinf(ang),0})};
  }
  V a=unit3(branch),b=unit3(cross3(a,{0,1,0}));
  Sample collar=project(tex,q,n,a,b,419,542,.46f);
  if(k==2&&z<=248){
   float ang=atan2f(y,x);
   V g=collar.grad;
   collar.grad={g.z*cosf(ang)-g.x*sinf(ang),g.z*sinf(ang)+g.x*cosf(ang),g.y};
  }
  bark.color=blend(bark.color,collar.color,m.z);
  bark.grad=blend(bark.grad,collar.grad,m.z);
  wood.color=blend(wood.color,collar.color*1.11f,m.z*.8f);
  wood.grad=blend(wood.grad,collar.grad*.57f,m.z);
 }
 V b=bark.color,w=wood.color;
 V rind={b.x/139,b.y/127,b.z/107},sap={w.x/149,w.y/139,w.z/129};
 V albedo=blend(sap,rind,coverage)*(1-.23f*late);
 V grad=blend(wood.grad*1.47f,bark.grad*.81f,coverage);
 float pits=noise(x/1.53f,y/1.53f,z/1.53f);
 float crust=smooth((coarse+.4f*mid+.25f*grit+.23f*pits-.48f)*10)*coverage;
 albedo=blend(albedo,V{.77,.86,.84}*(.92f+.21f*grit),crust*.72f);
 float rotten=sat(m.y)*smooth((grit+.65f*mid+.39f*pits-.36f)*7);
 albedo=albedo*((1-.37f*rotten)*(1+.09f*pits+.09f*grit));
 grad=grad+V{pits,grit,mid}*(.11f+rotten*.33f);
 return {albedo,grad};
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
