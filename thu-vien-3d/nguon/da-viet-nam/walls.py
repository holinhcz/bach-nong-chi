from outcrops import *

def sea(s):
 j=s.j;U=s.r.uniform
 # Three sloping courses of keyed armour stone with an oversized toe.
 width=[5.35,6.8,4.87,7.8,8.3][j];rows=[3,3,4,4,5][j]
 for row in range(rows):
  n=round(width/U(.69,.93))
  sizes=U(.63,1.34,n);sizes*=width/sum(sizes);x=-width*.5
  for u,w in enumerate(sizes):
   h=U(.62,.93)*[1.2,1,.98,.88,.91][row]
   a=x+.5*w;x+=w
   y=row*.541+U(-.094,.094)
   z=.342*row
   q=plate(s,[a,y,z],[w*1.117,U(.82,1.12),h],6,.12,.421,U(-.39,.39),s.r.choice(['5d5e57','7b746d','717271','66665f','837f79']))
   q[:,0]+=.19*(q[:,2]-z)*(-1)**u
   q[:,2]+=.26*(q[:,1]-y)*np.clip((q[:,2]-z)/.3,0,1)
   if row>0:q[:,2]+=.18*(q[:,1]-y)
   if j==3:q[:,1]+=.076*q[:,0]**2
   if row==0 and (u%2==0 or j==4):
    s.stone([a,-.49+(.076*a*a if j==3 else 0),0],[w*.78,.67,U(.31,.58)],6,'rock',U(-.5,.5))
 # Bearing body behind the rubble.
 q=s.block([0,.53*(rows-1)*.59,0],[width*.936,.51*rows,.39*rows],9,.04,tone='504b41',tag=6)
 q[:,2]*=np.clip((q[:,1]+.21)/(.51*rows),.083,1)
 if j==3:q[:,1]+=.076*q[:,0]**2
