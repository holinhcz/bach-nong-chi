// Check tapered shoot segments against a spatial hash of previously planted wood.
#include <vector>
#include <unordered_map>
#include <cmath>
#include <algorithm>
using namespace std;
struct V{double x,y,z;
V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
V operator*(double s)const{return {x*s,y*s,z*s};}
double dot(V b)const{return x*b.x+y*b.y+z*b.z;}};
struct Seg{V p,q;double r,t;};
static unordered_map<long, vector<Seg>> bins;
static double clamp1(double x){return max(0.,min(1.,x));}
static double cost(const Seg &s,const Seg &t,V center,double skip){
 V d=s.q-s.p,e=t.q-t.p,r=s.p-t.p;
 double a=d.dot(d),b=d.dot(e),c=e.dot(e),f=e.dot(r),g=d.dot(r);
 double den=a*c-b*b;
 double h=den>1e-21?clamp1((b*f-c*g)/den):0;
 double k=clamp1((f+b*h)/c);
 h=clamp1((b*k-g)/a);
 V delta=r+d*h-e*k,off=s.p+d*h-center;
 double rad=s.r+(s.t-s.r)*h+t.r+(t.t-t.r)*k;
 if(off.dot(off)<skip*skip)return 0;
 double u=delta.dot(delta)/(rad*rad);
 return u<1.22?1.32-u:0;
}
extern "C" void resetGrid(){bins.clear();}
extern "C" double test(const Seg *s,int count,int add,const V *center,double skip){
 double score=0;
 for(int j=0;j<count;j++,s++){
  double w=max(s->r,s->t)*1.2;
  auto lo=[w](double a,double b){return (int)floor(8*(min(a,b)-w));};
  auto hi=[w](double a,double b){return (int)floor(8*(max(a,b)+w));};
  for(int x=lo(s->p.x,s->q.x);x<=hi(s->p.x,s->q.x);x++)
  for(int y=lo(s->p.y,s->q.y);y<=hi(s->p.y,s->q.y);y++)
  for(int z=lo(s->p.z,s->q.z);z<=hi(s->p.z,s->q.z);z++){
   long key=1000000L*x+1000*y+z;
   if(add)bins[key].push_back(*s);
   else if(auto it=bins.find(key);it!=bins.end())for(auto &t:it->second)score+=cost(*s,t,*center,skip);
  }
 }
 return score;
}
