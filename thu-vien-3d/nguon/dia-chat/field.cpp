#include <cmath>
#include <algorithm>
#include <cstdint>
using namespace std;
struct V {
 float x,y,z;
 V operator+(V q)const{return {x+q.x,y+q.y,z+q.z};}
 V operator-(V q)const{return {x-q.x,y-q.y,z-q.z};}
 V operator*(float s)const{return {x*s,y*s,z*s};}
};
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static float mag(V a){return sqrtf(dot(a,a));}
static float sq(float a){return a*a;}
static float sat(float a){return min(1.f,max(0.f,a));}
static float cubic(float t){return t*t*(3-2*t);}
static float smooth(float x){return cubic(sat(.5f+.5f*x));}
static float bell(float x){return expf(-x*x);}
static float mn(float a,float b,float w){return min(a,b)-.25f*w*sq(sat(1-fabsf(a-b)/w));}
static float mx(float a,float b,float w){return -mn(-a,-b,w);}
static float mixf(float a,float b,float t){return a+t*(b-a);}
static float rnd(uint32_t h){
 h^=h>>16;h*=0x7feb352du;h^=h>>15;h*=0x846ca68bu;h^=h>>16;
 return (h>>8)*(1.f/8388608.f)-1;
}
static float noise(float x,float y,float z){
 const uint32_t Y=198491317u,Z=6542989u;
 float a=floorf(x),b=floorf(y),c=floorf(z);
 uint32_t i=uint32_t(int(a))+Y*int(b)+Z*int(c);
 x=cubic(x-a);y=cubic(y-b);z=cubic(z-c);
 auto row=[&](uint32_t j){return mixf(rnd(j),rnd(j+1),x);};
 return mixf(mixf(row(i),row(i+Y),y),mixf(row(i+Z),row(i+Y+Z),y),z);
}
// Global lithology applied to a local implicit field. The sampling grid
// is in shape units, independent from the final metric scale.
extern "C" void erode(float* field,int k,int j,int w,int h,int l,float step,float amp,float bottom){
 float seed=13.2f*k+3.891f*j;
 for(int c=0;c<l;c++)for(int b=0;b<h;b++)for(int a=0;a<w;a++){
  float &v=field[(c*h+b)*w+a];
  float x=(a-w/2)*step,y=(b-h/2)*step,z=(c-5)*step;
  if(fabsf(v)<.34f){
   float X=x+seed;
   float n=noise(3.7f*X,3.7f*y,3.7f*z),g=noise(10*X,10*y,11*z);
   float grain=noise(24*X,25*y,25*z),micro=noise(43*X,49*y,42*z);
   float d=.058f*n+.029f*g+.017f*grain+.009f*micro;
   float bed=z+(k==4?(j==2?.14f:j==1?-.29f:-.04f):.07f+.096f*j)*x-.11f*y+.04f*n;
   if(k==4||k==6||k==10||k==16||k==24||k==25||k==27||k==44||k==47){
    float layer=bed*28+sin(7*x+seed)*.56f;
    d+=.013f*sinf(layer+1.6f*n)+.008f*sinf(layer*2.45f)+.029f*noise(X*2,y*2,bed*19);
   }
   if(k==1)d-=.087f*bell((noise(12*X,11*y,z*1.1f)-.3f)*4);
   if(k==1||k==5||k==13||k==46){
    d+=.069f*noise(9*X,9*y,1.3f*z)+.026f*noise(22*X,24*y,2*z);
   }
   if(k>=28&&k<=30)d+=.028f*noise(19*X,21*y,1.8f*z)+.017f*noise(39*X,38*y,2.2f*z);
   if(k==21){
    float fold=(35+6*x)*(y-.54f*x*x+.32f*j*x)+1.8f*n+3*sin(3*y+x);
    d+=(.061f*fabsf(sinf(fold*.53f))+.021f*sinf(fold*1.4f))*smooth(.58f+1.8f*n);
   }
   if(k==17||k==19||k==22||k==23||k==34){
    float p=noise(X*11,y*11,z*11)+.41f*noise(X*21,y*21,z*21);
    d-=(k==22?.071f:k==17?.032f:k==34?.119f*smooth(n*2+.55f):.128f)*sat((p-.265f)*1.79f);
   }
   v-=amp*d;
  }
  v=mx(v,bottom-z,.033f);
 }
}
