// Local-space stratification. p uses a common isotropic scale and m carries
// relative height, measured concavity and auxiliary material identity.
static Sample surfaceAt(int id,const Pixel* tex,V p,V n,V m){
 int k=id/10,j=id%10,tag=int(m.z+.5f);
 float x=p.x,y=p.y,z=p.z,X=x+431.f*k+121*j;
 float mass=noise(X/240,y/275,z/209),oxide=noise(X/61,y/58,z/76);
 float grit=noise(X/14,y/16,z/12),sand=noise(X/4,y/4,z/3),salt=noise(X/2,y/2,z/2);
 float drip=noise((X+oxide*14)/31,y/24,z/231);
 bool layer=k==57||k==58||k==62||k==63||k==81;
 bool coast=(k>=105&&k<=114),wetland=coast||k==64||k==65||k==66||k==70||k==71||k==79||k==83;
 bool urban=k>=88&&k<=104;
 bool carved=k>=115||k==68||k==74||k==75||k==71;
 bool polish=k==50||k==91||k==74;
 float w=polish?.12f:urban?.43f:carved?.59f:.94f;
 float band=z+x*(j==3?.48f:.12f)-y*.16f+29*mass+7*oxide+2*grit;
 V q={X+15*oxide+8*mass,y+11*oxide,layer?band:z+8*mass};
 Sample a=project(tex,q,n,{0,0,1},{1,0,0},726,layer?261:697,.21f);
 Sample b=project(tex+2097152,q,n,{0,0,1},{1,0,0},590,layer?164:552,.84f);
 V gran={a.color.x/175,a.color.y/157,a.color.z/134}, slate={b.color.x/88,b.color.y/78,b.color.z/72};
 float bias=sat((layer?.77f:.24f)+.22f*oxide+.21f*mass);
 V col=blend({.98f,.977f,.968f},blend(gran,slate,bias),w*.74f);
 V grad=blend(a.grad,b.grad,bias)*w;
 float rough=.804f+.067f*oxide+.052f*sand-.126f*m.y;
 float crystal=bell(sinf((band+94*mass+34*oxide+4*sand)*.009f)/.065f);
 if(k==49||k==50||k==60||k==68||k==91||k==103||k==115||k==118||k==119||k==121){
  if(k==50)col=col*(1-(.21f+.18f*grit)*crystal-.078f*mass);
  else col=blend(col,V{1.23,1.19,1.1},crystal*smooth(oxide*3+mass)*.84f);
 }
 if(k==51||k==56||k==112){
  float pore=noise(X/23,y/19,z/30)+.41f*grit+.34f*sand+.17f*mass;
  float pit=smooth((pore-.376f)*7);
  col=col*(1-.54f*pit+.115f*bell((pore-.316f)/.1f));
  grad=grad+V{sand,grit,oxide}*(bell((pore-.436f)/.193f)*1.7f);
  if(k==51)col=blend(col,V{.56,.39,.32},.82f*smooth((oxide+mass+grit-.76f)*6));
 }
 if(k==52||k==87){
  col=blend(col,V{.47,.58,.69},smooth((mass+.32f*grit+.49f*oxide-.22f)*5)*.89f);
  col=col*(1+.18f*oxide);
 }
 if(k==53||k==54||k==82){
  col=col*(.95f+.15f*drip+.096f*oxide+.11f*crystal);
 }
 if(k==55||k==91||k==92||k==89||k==88||k==102||k==103){
  float mica=smooth((-sand+.36f*grit-.34f)*10);
  float quartz=smooth((sand+.41f*grit-.29f)*8);
  col=col*(1-.65f*mica+.39f*quartz);
  rough-=.25f*mica;
  if(k==55)col=blend(col,V{1,.78,.69},smooth((grit+oxide-.44f)*5)*.56f);
 }
 if(layer){
  float phase=band*.126f+2*mass+.36f*grit;
  if(k==58)phase+=4.8f*sin(x*.012f+.003f*y+mass)+3.2f*oxide+4.3f*sin(y*.007f+z*.011f+mass*2)+2.2f*drip;
  if(k==62)phase+=x*.039f*sinf(floorf(band/173)*2);
  col=col*(.954f+(k==58?.209f:.129f)*sin(phase)+.08f*sin(phase*2.37f));
  grad.z+=.12f*cos(phase);
  if(k==63){rough=.43f+.28f*grit;col=col*(1+.27f*drip);}
 }
 if(k==59){
  // Rounded clasts inside the finer matrix, with an oxidised border.
  float dist=4,tint=0;
  V r={X/104,y/97,z/71};
  for(int c=-1;c<=1;c++)for(int t=-1;t<=1;t++)for(int u=-1;u<=1;u++){
   float h=floor(r.x)+u,l=floor(r.y)+t,f=floor(r.z)+c;
   float tone=noise(h,l,f);
   V center={h+.5f+.23f*noise(h+73,l,f),l+.5f+.23f*noise(h,l+171,f),f+.5f+.24f*noise(h,l,f+297)};
   float d=mag(center-r)/(.38f+.148f*tone);
   if(d<dist){dist=d;tint=noise(h-27,l,f);}
  }
  col=blend(col,blend({.49,.53,.61},{1.21,1.14,1.03},.5f+.5f*tint),smooth((1-dist)*12)*.85f);
  col=col*(1-.31f*bell((dist-1)/.063f));
 }
 if(k==61){
  float line=(j==1?z-345:x+(.18f*j-.17f)*z)+.19f*y+119*mass+21*oxide+4*grit;
  if(j==2)line=fabsf(line)-133;
  float quartz=smooth((49+27*oxide-fabsf(line))/12)+.54f*bell((line-151*mass)/9);
  col=blend(col,{1.3,1.32,1.36},sat(quartz)*.89f);rough-=.32f*sat(quartz);
 }
 if(k==69)col=col*(.54f+.39f*smooth((.69f-m.x+.17f*oxide)*6));
 if(k==75)rough-=.38f*smooth(n.z+.31f);
 if(polish)rough=.239f+.057f*grit;
 float line=(k==108?.51f:k==110?.69f:.31f)+.046f*oxide+.018f*grit-m.x;
 if(wetland){
  float damp=smooth(line*15);
  col=col*(1-.285f*damp);
  rough-=.48f*damp;
  if(coast)col=col*(1+.29f*bell(line/.042f));
 }
 if(!urban&&k>=64&&tag==0&&k!=75&&k!=74){
  float flora=smooth((oxide+.53f*mass+.4f*grit+.46f*m.y+.22f*drip-(k==83||k==109?.219f:.49f))*5);
  if(k!=83&&k!=109)flora*=sat(1.2f-m.x*1.13f);
  if(flora>.01f){
   Sample moss=project(tex+4194304,q,n,{0,0,1},{1,0,0},384,413,.2f);
   V green={moss.color.x/205,moss.color.y/149,moss.color.z/245};
   col=blend(col,green,flora*.85f);grad=blend(grad,moss.grad*1.28f,flora*.86f);
  }
 }
 if(carved)col=col*(1+.09f*drip+.053f*oxide);
 if(tag==1)col=V{.87,.82,.78}*(1+.16f*grit+.14f*oxide+.095f*sand);
 if(tag==2)col=V{.98,.97,.91}*(1+.12f*grit);
 if(tag==3)col=V{.87,.83,.76}*(1+.34f*drip+.13f*grit);
 if(tag==4){col=V{.91,.91,.93}*(1+.073f*sand);rough=.24f;}
 col=col*(1+(.083f*sand+.044f*salt+.06f*grit)*(.5f+w*.6f));
 return {col,grad+V{grit,sand,salt}*(w*.092f),sat(rough),0};
}
