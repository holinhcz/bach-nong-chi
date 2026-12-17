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
 Sample a=project(tex,q,n,{0,0,1},{1,0,0},726,layer?482:697,.21f);
 Sample b=project(tex+2097152,q,n,{0,0,1},{1,0,0},590,layer?335:552,.84f);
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
  float pit=smooth((pore-.406f+.13f*mass)*7);
  col=col*(1-.54f*pit+.115f*bell((pore-.316f)/.1f));
  grad=grad+V{sand,grit,oxide}*(bell((pore-.436f)/.193f)*1.7f);
  if(k==51)col=blend(col,V{.56,.39,.32},.82f*smooth((oxide+mass+grit-.76f)*6));
 }
 if(k==52){
  float split=.33f*x-.85f*y+.61f*z;
  float core=smooth((split-721+116*mass+46*oxide+10*grit)*.053f);
  col=blend(col,V{.346f,.577f,.735f}*(.89f+.11f*grit+.12f*mass),core);
  rough-=.26f*core;
 }
 if(k==87){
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
  if(k==55||k==92||k==89||k==91||k==103||k==88||k==102){
   float feldspar=smooth((grit-.31f*sand+.4f*mass-.14f)*6);
   col=blend(col,k==55?V{1,.71,.61}:V{1,.947,.84},feldspar*(k==55?.69f:.39f));
   col=col*(1-.35f*smooth((oxide-grit+.41f*salt-.64f)*7));
   if(k==92)grad=grad+V{grit,sand,salt}*.61f;
  }
 }

 if(k==50){
  col=col*(.921f+.066f*grit+.053f*oxide-.21f*crystal*smooth(mass*5));
  grad=grad+V{sand,salt,grit}*.13f;
 }
 if(k==53||k==54||k==82){
  col=col*(.91f+.17f*mass+.21f*drip-.22f*bell((m.x-.17f)/.05f));
  rough-=.21f*sat(1-3*m.x);
 }
 if(k==57||k==81){
  float f=k==81?x-.32f*z+.19f*y:z-x*(j==3?.28f:.044f)-34*sin(x*.003f+.3f*j)+11*oxide;
  float r=noise(X/270,y/231,f/9);
  col=col*(.93f+.28f*r+.146f*oxide+.11f*drip);
  grad.z+=.3f*r;
 }
 if(k==58){
  float fold=z+.21f*x+125*sin(.0042f*x+.002f*y+mass*.96f)+29*oxide+4*grit;
  float mafic=noise(X/248,y/280,fold/68)+.46f*noise(X/181,y/225,fold/15);
  col=col*(.92f-.64f*smooth((mafic-.09f)*4)+.17f*mafic+.129f*grit);
  rough-=.28f*smooth((mafic+.26f)*6);
 }
 if(k==62){
  float bed=z+.14f*x+18*mass+3*grit;
  float f=bed+x*.21f*sin(floorf(bed/208)*1.53f+1);
  float layers=noise(X/345,y/311,f/17);
  col=col*(.975f+.17f*layers+.166f*noise(X/330,y/324,bed/89)+.13f*sand);
  grad.z+=.2f*layers;
 }
 if(k==63){
  float seam=noise(X/210,y/151,(z+.059f*x+11*mass)/12);
  rough=.54f-.373f*smooth((seam+.19f*oxide)*6);
  col=col*(.878f+.23f*seam+.26f*grit-.33f*drip);
 }
 if(k==59){
  col=tag==5?V{.93,.91,.88}*(.945f+.154f*oxide+.08f*grit):col*(.847f+.17f*grit+.18f*sand);
  if(tag==5)rough-=.32f;
 }
 if(k==60){
  rough=.41f+.13f*mass+.08f*grit;
  col=col*(.951f+.093f*oxide-.12f*crystal);
 }
 if(k==112)col=blend(col,V{1,.977,.946},smooth((m.x-.42f+oxide*.39f+grit*.15f)*8)*.47f);
 if(k==61){
  float line=(j==1?z-345:x+(.18f*j-.17f)*z)+.19f*y+119*mass+21*oxide+4*grit;
  if(j==2)line=fabsf(line)-133;
  float quartz=smooth((29+20*oxide+18*mass-fabsf(line))/12)+.54f*bell((line-151*mass)/9);
  quartz+=.81f*bell((line+.47f*z-277+29*oxide)/12)*smooth((z-600)/25);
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
 if(tag==1){
  float grains=.28f*grit+.19f*sand+.16f*mass;
  col=col*(1+grains);
  grad=grad+V{grit,sand,oxide}*.46f;
  if(k==67||k==114||k==111){
   float wet=smooth((.21f-m.x+.045f*mass+.022f*grit)*15);
   rough-=wet*.58f;col=col*(1-.24f*wet);
  }
  if(k==87)col=V{col.x*.78f,col.y*.91f,col.z}*(.91f+.21f*oxide+.21f*m.x);
  if(k==100||k==99)col=blend(col,V{.81,.81,.8}*(1+.27f*grit+.27f*sand+.14f*salt),.62);
 }
 if(tag==2){col=V{.98,.97,.91}*(1+.12f*grit+.12f*oxide);rough=.39f+.12f*mass;}

 if(tag==3)col=V{.87,.83,.76}*(1+.34f*drip+.13f*grit);
 if(tag==6)col=V{.7,.68,.64}*(.93f+.21f*oxide+.22f*grit);
 if(k==64||k==65||k==66||k==73||k==78||k==79||k==93||k==94||k==101||k==105||k==106||k==117){
  float stain=smooth((.57f-m.x+.3f*oxide+.16f*drip)*3)*smooth((drip+mass-.21f)*3);
  col=col*(1-.33f*stain+.13f*oxide+.085f*grit);
  if(k==65||k==105||k==106){
   float tide=.397f-m.x+.021f*oxide+.012f*grit;
   col=blend(col,V{.49,.441,.32}*(1+.22f*grit),smooth(tide*15)*.46f);
   col=col*(1+.24f*bell(tide/.039f));
   if(k==106)col=blend(col,V{.96,.93,.82},smooth((m.x+.47f*grit+.41f*mass-.92f)*7)*.69f);
  }
 }
 if(k==68||k==115){
  float ring=bell((sqrtf(x*x+y*y)-301.f)/41)*smooth(10*(m.x-.91f));
  col=col*(1-.26f*ring+.13f*grit);rough-=.32f*ring;
 }
 if(k==69){
  float ash=smooth((m.x+.19f*grit-.789f)*6);
  col=blend(col,V{1,.97,.91},ash*.79f);rough-=.23f*ash;
 }
 if(k==70||k==72||k==89||k==90||k==102||k==103||k==116||k==118){
  float lane=bell((x+71*mass+35*oxide)/303.f)*sat(n.z);
  float worn=lane*smooth((sand+.58f)*6);
  col=col*(.93f+.16f*worn+.084f*oxide);
  rough-=worn*.32f;
  if(k==70||k==118)col=col*(1-.211f*smooth((.31f-m.x+.068f*grit)*14));
 }
 if(k==71){
  float mark=bell((atan2f(y,x)+1.36f-.17f*j)/.195f)*smooth((m.x-.891f)*24);
  col=col*(1+.13f*drip-.18f*mark);rough-=.43f*mark;
 }
 if(k==74){
  float scratches=noise(x/148,y/3,z/3);
  col=col*(1-.16f*bell(x/336)*sat(n.z)+.19f*scratches);
  grad.y+=.24f*scratches;
  rough+=.46f*(1-sat(n.z));
 }
 if(k==75){
  float bowl=sat((.73f-m.x)*3)*sat(n.z);
  col=col*(1+.11f*drip-.23f*bowl+.07f*grit);
  grad=grad*(1.41f-bowl);rough-=.18f*bowl;
 }
 if(k==76)col=col*(1-.105f*bell((m.x-.48f)/.061f)*sat(-n.y)*bell(x/282));
 if(k==91)rough=.145f+.41f*(1-sat(n.z))+.035f*grit;
 if(k==80||k==86||k==95){
  float broken=smooth((n.x+n.z*.35f+.09f*grit-.49f)*7);
  col=col*(.89f+.27f*broken+.19f*mass+.16f*oxide);
  rough-=.18f*broken;
 }
 if(k==83||k==109){
  float strip=bell((x+.21f*y+33*mass)/138.f);
  float scour=k==83?strip:smooth((m.x-.58f+.25f*oxide+.08f*grit)*7);
  col=blend(col,V{.936,.89,.838}*(.89f+.24f*oxide+.13f*grit),scour*.84f);
  if(k==109){
   float algae=1-scour;
   col=blend(col,V{.38,.677,.189}*(1+.31f*drip+.24f*mass),algae*.71f);
   rough=.188f+.43f*scour+.063f*oxide;grad=grad*(.32f+.57f*scour);
  }else rough-=.417f*scour;
 }
 if(k==84||k==104||k==113){
  float damp=smooth((.21f-m.x+.046f*grit)*13);
  col=col*(1-.28f*damp+.14f*oxide+.094f*grit);
  if(k==113)rough-=.44f*sat(damp+.4f);
 }
 if(k==108||k==107){
  float rim=bell((m.x-(k==108?.51f:.31f)+.019f*grit+.018f*oxide)/.021f);
  col=col*(1+.324f*rim+.124f*drip);
 }
 if(k==110&&tag==2){col=col*(.934f+.21f*oxide-.41f*sat(m.y*5));rough=.63f+.11f*grit;}
 if(k==85&&tag==3){
  float furrow=noise((X+11*oxide)/11,y/10,z/154)+.45f*grit;
  col=col*(.95f+.28f*furrow-.17f*bell((furrow+.45f)/.11f));
  grad=grad+V{furrow,sand,grit}*.5f;
 }
 if(k>=119){
  float mineral=smooth((drip+.47f*oxide+.36f*mass-.46f)*6);
  float streak=.11f*drip+.093f*grit+.074f*oxide;
  col=col*(1+streak-.247f*mineral*sat(1.37f-m.x));
  if(tag==7){col=col*(.968f+.17f*grit+.153f*drip);rough=.689f+.071f*grit;}
  if(k==122){
   float level=.269f-m.x+.014f*oxide;
   rough-=.39f*smooth(16*level);
   col=col*(1-.34f*smooth(19*level)+.21f*bell(level/.021f));
  }
  if(k==121||k==120)rough-=.26f*bell((m.x-.49f)/.133f);
 }
 if(tag==4){col=V{.91,.91,.93}*(1+.073f*sand);rough=.24f;}
 col=col*(1+(.083f*sand+.044f*salt+.06f*grit)*(.5f+w*.6f));
 return {col,grad+V{grit,sand,salt}*(w*.092f),sat(rough),0};
}
