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
// Implicit rock surfaces in millimetres. Negative values are solid.
static float oval(float x,float y,float z,float a,float b,float c){
 return (sqrtf(sq(x/a)+sq(y/b)+sq(z/c))-1)*min(a,min(b,c));
}
static float rock(int k,float x,float y,float z){
 float f=0;
 if(z< -22)return 20;
 float broad=noise(x/149+5,y/118,z/131);
 float chip=noise(x/43,y/46,z/40);
 float rubble=4.8f*noise(x/17,y/14,z/16)+1.9f*noise(x/7,y/9,z/7);
 float bottom=-z+2+2.8f*noise(x/111,y/98,7);
 if(k==0){
  // An inclined granite boulder with two intersecting joints. The cracks
  // taper into intact rock and do not run through the bearing foot.
  float X=x+.14f*z-31,Y=y+.046f*x;
  f=oval(X,Y,z-235,727,495,527);
  for(float d:{X+.27f*Y+.075f*z-617,-X-.3f*Y+.12f*z-612,
               -Y+.31f*X+.13f*z-406,Y+.15f*X+.25f*z-472,
               -.56f*Y-.84f*X+.11f*z-554,Y*.62f-X*.79f-504,
               z+.248f*X-.13f*Y-606,z-.245f*X+.19f*Y-688,
               z+.83f*X-.32f*Y-882,z-.89f*Y-.05f*X-844,
               -z+.62f*X-.66f*Y-344,-z-.27f*X-.69f*Y-242,
               -z-.81f*X+.25f*Y-388,-z+.84f*Y-261})f=mx(f,d,29);
  f-=26*broad+10*chip+1.12f*rubble;
  float j=x-.225f*z+.37f*y-52+39*broad+10*chip+26*bell((z-367)/73)+12*noise(y/23,z/25,x/24);
  float g=12+.034f*(z-254)+6*broad+6*chip+9*bell((z-395)/64);
  float fracture=min(max(9.f,g)-fabsf(j),z-239+.19f*y+21*chip);
  float vein=y-.42f*x+.12f*z+87+31*broad+12*chip;
  fracture=max(fracture,min(12+3*chip-fabsf(vein),min(z-439+.35f*x+34*broad,x-68+.35f*y+24*chip)));
  fracture=max(fracture,min(10-fabsf(j+.62f*z-330+9*broad),min(z-325.f,-y-180.f)));
  f=mx(f,fracture,8);
  // A spalled corner and a shallow ledge where the seam reaches the surface.
  f=mx(f,.66f*X-.49f*Y+.54f*z-621+15*chip+8*broad,21);
  f=mx(f,.31f*X-.87f*Y+.23f*z-448+4*chip+1.3f*rubble,12);
  f=mx(f,-.54f*X-.63f*Y+.42f*z-565+6*chip+rubble,10);
  f=mx(f,z+.33f*X-.61f*Y-668+8*chip+1.25f*rubble,17);
  float spall=min({j+73,41-j,-Y-164,.66f*z-.43f*Y-360+.41f*j+11*chip+2*rubble});
  f=mx(f,spall,13);
 }else if(k==1){
  // Weathered sedimentary ledges. Bedding planes share a dip but differ
  // in thickness, lateral extent, fracture angle and undercut.
  float X=x+.08f*y,Y=y-.15f*x,H=z+.119f*x-.092f*y+13*broad+3*chip;
  float q=1e4f;
  for(float d:{X+.32f*Y-704,-X-.42f*Y-746,-Y+.23f*X-368,Y-.16f*X-389,
               -.66f*Y-.79f*X-645,Y*.63f-X*.85f-649,.85f*X+.66f*Y-657})q=min(q,-d);
  float edge=-q-28*broad-8*chip;
  float ledge=mx(edge+15,H-90,23);
  auto strata=[&](float low,float high,float setback,float left,float right,float front,float crack){
   float rim=mx(edge+setback+16*noise(x/86,y/80,H/30),-X-left-.37f*Y,26);
   rim=mx(rim,X-right+.12f*Y,19);
   rim=mx(rim,-Y+.18f*X-front-25*broad,24);
   float band=mx(rim,max(low-H,H-high),7);
   if(crack<900)band=mx(band,min(11.f-fabsf(X+.26f*Y+13*chip+19*broad-crack),-Y+46.f),8);
   ledge=mn(ledge,band,4);
  };
  strata(69,126,-12,679,646,373,271);
  strata(112,183,38,621,612,306,278);
  strata(168,213,-4,653,687,356,-118);
  strata(202,285,56,605,524,294,-114);
  strata(272,334,22,517,561,313,901);
  strata(321,359,109,127,393,159,238);
  float shear=X-.42f*Y+.41f*H-404+19*broad+8*chip;
  f=mx(ledge,min(11.f-fabsf(shear),H-115),7);
  f=mx(f,-z+.42f*fabsf(X)-238,32);
  f=mx(f,-.49f*X-.18f*Y+.84f*z-530+9*chip+14*broad,8);
  f=mx(f,.33f*X-.51f*Y+.87f*z-468+8*chip+16*broad,7);
  f=mx(f,-.52f*X-.63f*Y+.27f*H-402+6*chip+10*broad,7);
  f=mx(f,.65f*X+.51f*Y+.19f*H-468+5*chip+8*broad,7);
  // Recess under the projecting bed and a broken end on the upper ledge.
  float recess=min({-Y-161+.25f*X,H-164+.13f*X,246-H+.037f*X,232-X+.3f*Y,X+181-.31f*Y});
  f=mx(f,recess+6*chip+10*broad,8);
  f=mx(f,min(H-271,-Y-216-.55f*X+14*chip),8);
  f-=.86f*rubble+4*noise(x/52,y/43,H/8);
 }else{
  // Dissolution flutes, pockets and an arch in a single limestone outcrop.
  float X=x-.156f*z+72,Y=y+.116f*z-45;
  float a=oval(X+126,Y-43,z-364,314,301,692);
  float b=oval(X-207,Y+69,z-269,273,240,491);
  float c=oval(X+350,Y+91,z-171,164,195,382);
  f=mn(mn(a,b,80),c,84);
  f=mx(f,z-.41f*X+.26f*Y-1007,48);
  f=mx(f,z+.82f*X-.33f*Y-953,34);
  f=mx(f,-Y-.105f*X-.2f*z-279,52);
  float w=X+16*noise(x/52,y/81,z/164),v=Y+12*broad;
  float gullies=noise(w/57,v/47,z/338);
  float vertical=noise(w/21,v/24,z/177);
  f+=39*gullies+17*vertical+29*broad+14*chip+rubble;
  float slot=oval(X-68-.17f*Y-.17f*(z-406)+13*chip,0,z-406+.21f*Y,110,160,148);
  float hole=oval(X+186+.27f*(z-654)+14*chip,Y+207,z-689,53,133,133);
  float pit=oval(X-319,Y+198,z-322,117,124,65);
  float top=oval(X+109,Y-36,z-950,52,79,256);
  float drain=oval(X-39,Y+139,z-865,66,175,376);
  float chute=oval(X+216+.11f*(z-770)+7*chip,Y+184,z-860,31,84,211);
  float throat=oval(X-39-.22f*Y,Y+182,z-567,44,121,149);
  float erosion=min({slot,mn(hole,chute,23),pit,top,drain,throat})+9*chip+13*gullies+5*vertical;
  f=mx(f,-erosion,13);
  f=mx(f,min(11.f-fabsf(X+.46f*Y-.25f*z+214+13*broad+7*chip),z-564),13);
 }
 return mx(f,bottom,19);
}
extern "C" void volume(int k,int nx,int ny,int nz,float *o,float step,float *data){
 for(int i=0;i<nz;i++)for(int j=0;j<ny;j++)for(int a=0;a<nx;a++)
  *data++=rock(k,o[0]+step*a,o[1]+step*j,o[2]+step*i);
}
