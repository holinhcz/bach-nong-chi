// Implicit timber, coordinates in millimetres. Negative values are solid.
// Branch collars, buttresses and trunk share one surface. The cut, bark,
// sapwood and cavity fields also control colour at the extracted surface.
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
static float blob(V p,V c,float a,float b,float d){
 V q=p-c;return (sqrtf(sq(q.x/a)+sq(q.y/b)+sq(q.z/d))-1)*min(a,min(b,d));
}
static float limb(V p,V a,V b,float r,float s){
 V v=b-a,q=p-a;float t=sat(dot(q,v)/dot(v,v));
 return mag(q-v*t)-mixf(r,s,t);
}
static float root(V p,V a,V b,float r,float s,float h){
 p.z/=h;a.z/=h;b.z/=h;
 return limb(p,a,b,r,s);
}
struct Detail{float type,groove,grain,hue,age,layer,branch;};
static float timber(int k,V p,Detail *info=nullptr){
 float x=p.x,y=p.y,z=p.z;
 if(!info && (z< -14 || (k!=2 && z>720)))return 14;
 float side,end,inside=-1e4f,branch=9999,twig=-9999,scar=-9999,R;
 float u,v,w;
 const float broad=noise(x/117,y/105,z/154);
 const float crag=noise(x/31+12,y/29,z/33);
 if(k<2){
  float q=x/760;
  float cy=k? 59*sinf(4*q+.9f)-19*q : -83*sinf(q*2.7f+.52f)+24*sinf(5*q);
  float cz=k? 222+21*sinf(4.8f*q+.6f)-24*q : 195+22*sinf(6*q+.5f)-36*q;
  float Y=y-cy,Z=z-cz;
  float a=atan2f(Z,Y);
  R=k?246-29*q+21*cosf(8*q+.4f):198-38*q+21*cosf(6*q-2)+31*bell((x+310)/134);
  float ridges=10*sinf(3*a+x*.002f)+8*cosf(7*a+x*.004f)+6*sinf(12*a+.8f*sinf(5*q));
  side=sqrtf(sq(Y*.97f)+sq(Z*1.035f))-R-ridges-13*broad;
  // Off-axis fractures: broad shears with short torn fibres across one flank.
  float split=noise(Y/51,Z/39,12+k);
  float shreds=noise(Y/12,Z/11,2.3f);
  float angle=Y*.21f-Z*.09f;
  float plus=(k?580:739)+angle+split*49+shreds*13;
  float minus=(k?614:742)-Z*.27f+Y*.14f+split*38+shreds*15;
  if(!k){
   plus+=74*smooth((Y+.38f*Z-24)/20)-78*smooth((Z-.16f*Y-61)/9);
   plus+=bell((Y-72)/68)*(45*shreds+18*split);
   // Open checks following fibres, not a set of spokes around a pole.
   scar=min(x-587-64*split, 8+7*split-fabsf(Y+.32f*Z-42+11*split+5*shreds));
   scar=max(scar,min(x-675+66*split,6-fabsf(Y+.25f*Z+57+15*split)));
   branch=limb(p,{-233,55,258},{-326,-41,480},112,79);
   branch=mn(branch,limb(p,{-322,-40,459},{-486,-73,676},81,52),49);
   branch=mn(branch,limb(p,{-352,-52,495},{-331,-111,638},55,29),23);
   twig=z-576-.42f*(x+410)+22*noise(x/22,y/13,4)+crag*8;
   branch=mx(branch,twig,4);
   float b=limb(p,{209,-67,221},{316,146,486},100,44);
   float bcut=z-412-.57f*(y-120)+19*noise(x/16,y/21,3);
   if(b<branch)twig=bcut;
   branch=mn(branch,mx(b,bcut,6),24);
   float stub=limb(p,{357,-143,275},{429,-328,365},92,55);
   float scut=-y-297+.44f*(z-348)+13*noise(x/14,z/17,7);
   if(stub<branch)twig=scut;
   branch=mn(branch,mx(stub,scut,7),21);
   // A swollen branch scar curves fibres above and below the node.
   float knot=bell((x-402)/105)*bell((z-341)/106)*smooth(-Y/90);
   u=x+52*knot;v=Y+28*knot;w=Z+42*knot*tanhf((Z-85)/18);
  }else{
   plus+=69*split-107*bell((Y+92)/64)*smooth(Z/38);
   minus+=57*noise(Y/55,Z/48,7)+40*smooth((Y-Z)/28);
   float ey=Y-54*sinf(x*.008f+.24f)+24*q,ez=Z-19*cosf(x*.01f)-22;
   float chamber=133+32*sinf(x*.009f-1.13f)-38*bell((x-140)/107)+23*broad;
   float bore=sqrtf(sq(ey*.91f)+sq(ez))-chamber-19*noise(x/96,ey/52,ez/55)-8*crag;
   V local={x,Y,Z};
   float collapse=blob(local,{-84,-147,113},213,174,106);
   collapse=mn(collapse,blob(local,{-221,-176,52},131,148,85),34);
   collapse=mn(collapse,blob(local,{98,-212,161},115,82,99),17);
   collapse+=22*broad+19*crag;
   float breakaway=blob(local,{523,-173,5},175,107,76)+17*crag;
   inside=-mn(mn(bore,collapse,37),breakaway,14);
   scar=min(x-504,9-fabsf(Z+28+.34f*Y+15*split));
   branch=limb(p,{295,88,392},{435,119,578},82,43);
   twig=z-518-.23f*(x-419)+26*noise(x/24,y/18,2);
   branch=mx(branch,twig,6);
   u=x;v=Y;w=Z;
  }
  end=max(x-plus,-x-minus);
  // Keep the underside domed between three low bearing points.
  float bed=19+8*sinf(.009f*x+k)+8*noise(x/83,y/74,7)+sq(Y/35);
  bed-=39*bell((x+443)/90)+43*bell((x-503)/102)+12*bell((x+110)/76);
  side=mx(side,bed-z,19);
 }else{
  float t=z/672,cy=39*sinf(4*t),cx=66*t-31*sinf(t*4);
  float X=x-cx,Y=y-cy;
  float a=atan2f(Y,X);
  R=216-45*t+56*bell(z/292);
  side=sqrtf(sq(X*.91f)+sq(Y))-R-22*sinf(3*a+1.7f*t)-12*sinf(6*a-2*t)-23*broad;
  // Large buttress on the left, two forked low roots and a broken rear root.
  auto add=[&](V A,V B,float r,float s,float h,float m){
   side=mn(side,root(p,A,B,r,s,h),m);
  };
  add({-109,-31,198},{-373,-133,78},132,86,1.63f,92);
  add({-322,-115,86},{-524,-98,38},93,66,1.19f,52);
  add({-507,-102,43},{-670,-203,-7},63,31,1.02f,32);
  add({-426,-124,42},{-492,-352,-17},54,25,1.24f,26);
  add({-7,-161,109},{120,-347,42},131,80,1.41f,92);
  add({94,-327,54},{83,-484,6},72,47,1,36);
  add({95,-403,19},{222,-572,-2},42,17,.92f,27);
  add({72,-418,22},{-74,-540,-24},42,26,1,19);
  add({141,-38,172},{363,-74,62},119,83,1.68f,78);
  add({342,-60,68},{492,-169,24},80,51,1.17f,61);
  add({472,-151,32},{636,-127,-15},46,36,1,34);
  add({291,-53,48},{468,58,-16},67,22,1.1f,25);
  add({84,155,174},{292,326,51},119,107,1.36f,61);
  add({269,295,46},{289,472,-14},88,36,1.05f,33);
  add({-119,129,107},{-322,351,32},113,68,1.2f,63);
  add({-317,334,41},{-494,389,-26},61,31,1.2f,38);
  float high=smooth((X*.54f+Y-24)/110);
  float torn=25*noise(X/37,Y/42,4)+14*noise(X/14,Y/17,3);
  float rim=436+190*high+81*noise(X/136,Y/117,2)+torn*(.48f+high);
  rim+=151*bell((X-66)/59)*smooth((Y-105)/46);
  rim-=127*bell((X+79)/91)*smooth((-Y-51)/55);
  end=z-rim;
  float bore=sqrtf(sq((X+24-32*sinf(z/100))*.86f)+sq(Y+26))-106-15*sinf(5*a+z*.012f)-28*broad-15*crag;
  inside=-mx(bore,109+18*crag-z,36);
  inside=-mn(-inside,blob(p,{-95,-125,402},91,156,127)+19*crag,19);
  scar=min(z-307+38*broad,9-fabsf(X+.3f*Y-123+15*crag));
  branch=limb(p,{-153,101,318},{-359,207,493},97,54);
  twig=-x-304+(z-466)*.34f+15*noise(z/22,y/14,1);
  branch=mx(branch,twig,6);
  u=z;v=X;w=Y;
 }
 float B=side;
 side=mn(side,branch,57);
 if(branch<B+62){
  float flow=sat(.5f+(B-branch)/124);
  v=mixf(v,x+.53f*z,flow);w=mixf(w,y+.19f*z,flow);u=mixf(u,z,flow);
  if(branch<B)end=twig;
 }
 if(!info && (side>80||inside>68||end>120))return 20;
 // Distinct scales for fluting, fractured plates and peeled sapwood.
 float swirl=11*noise(u/93,v/69,w/70)+6*crag;
 float A=v+swirl,C=w+swirl*.63f;
 float grain=noise(u/132,A/24,C/27);
 float fine=noise(u/56,A/9,C/9);
 float crack=smooth((fabsf(grain+.17f*fine)-.13f)*-10);
 float age=noise(u/225,v/105,w/106)+.29f*crag;
 float raw=smooth((age-.22f)*4);
 float ridge=(1-.69f*raw)*(6.5f*grain+4.7f*fine-9.5f*crack)+4*crag-11*raw;
 side-=ridge;
 float result=mx(mx(side,end,k==0?5:13),inside+4*fine,9);
 result=mx(result,scar,3);
 float floor=-z+1.6f+.94f*noise(x/121,y/126,7);
 result=mx(result,floor,k==2?24:8);
 if(info){
  float type=0;
  if(end>side-4)type=1;
  if(inside>max(side,end)-5||scar>result-4)type=2;
  *info={type,crack,grain+fine*.51f,broad,age,raw,branch-B};
 }
 return result;
}
extern "C" void volume(int k,int nx,int ny,int nz,float *o,float step,float *data){
 for(int i=0;i<nz;i++)for(int j=0;j<ny;j++)for(int a=0;a<nx;a++)
  *data++=timber(k,{o[0]+step*a,o[1]+step*j,o[2]+step*i});
}
extern "C" void detail(int k,int n,V *p,Detail *d){
 for(int i=0;i<n;i++) timber(k,p[i],d+i);
}
