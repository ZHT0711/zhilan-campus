from dining_source import *
wood='865038';graphite='41484b';paper='f1e6ca';cedar='562922'
def frame(m,x,y,z,w,h,k=paper):
 m.box(x,y,z,w,h,.049,black)
 m.front(x,y,z+.027,w-.056,h-.056,k)
 m.front(x,y,z+.032,w-.128,h-.128,'d7c9aa')
from culture import gallery
def classroom():
 m=Mesh(True,'教室/地面')
 m.box(-1.84,-.112,-1.48,11.04,.224,8.14,'a09f9a')
 m.box(0,-.112,4.16,14.72,.224,3.14,stone)
 for a in (2.75,5.44):m.box(0,.003,a,14.72,.006,.232,'a18479')
 for a in series(13,1.15):m.box(a,.002,4.1,.008,.004,2.65,F)
 m=Mesh(True,'教室/后墙')
 m.origin(-1.84,0)
 rear=[(x,2.94,.91,2.95) for x in series(3,3.49)]
 wall_with_windows(m,0,3.33,-5.425,11.04,rear,T)
 for x,w,b,t in rear:
  glazing_panel(m,x,b,t,-5.42,w,4,al,.49)
  m.tube((x-1.56,3.05,-5.19),(x+1.56,3.05,-5.19),.022,F)
  for s in (-1,1):
   for j in range(6):
    a=x+s*(1.5-j*.082);mid=x+s*(1.495-j*.033);z=-5.19+.032*(j%2)
    k=['706964','938a7f'][j%2]
    m.beam((a,3.05,z),(mid,1.46,z),.067,k,.103)
    m.beam((a,.68,z),(mid,1.46,z),.067,k,.103)
   m.box(x+1.414*s,1.46,-5.19,.245,.064,.187,'604637')
 m.box(-5.4,1.665,-1.41,.24,3.33,7.83,T)
 m.box(-5.26,1.74,-1.42,.052,1.42,4.91,al)
 m.box(-5.226,1.74,-1.42,.016,1.31,4.77,'254542')
 m.box(-5.187,1,-1.42,.146,.045,4.83,al)
 m.box(-4.53,.082,-1.42,1.46,.164,5.73,'ab8863')
 m.box(-4.51,.59,-1.35,.63,.86,1.37,'a47a52');m.box(-4.51,1.054,-1.35,.72,.07,1.49,wood)
 m=Mesh(True,'教室/走廊侧')
 m.origin(-1.84,0)
 openings=[(-4.43,1.08,0,2.77),(-2.21,1.72,1.18,2.77),(.14,1.72,1.18,2.77),(2.49,1.72,1.18,2.77),(4.42,1.08,0,2.77)]
 wall_with_windows(m,0,3.33,2.47,11.04,openings,T)
 for x,w,b,t in openings:
  if b:
   glazing_panel(m,x,b,t,2.49,w,2,al,.27)
  else:
   for s in [-1,1]:m.box(x+s*w/2,1.39,2.47,.06,2.78,.243,al)
   glazing_panel(m,x,2.23,2.77,2.49,w,1,al,.29)
   m.box(x+copysign(.49,x),1.09,1.96,.063,2.18,1.02,'786048')
   m.box(x+copysign(.49,x),1.66,1.93,.069,.728,.56,glass)
   m.box(x,.009,2.47,1.08,.018,.212,al)
 for y in series(4,.296,.59):m.box(.01,y,2.584,7.735,.29,.017,ter)
 for x in series(26,.284):m.box(x,.59,2.594,.004,1.17,.003,'c2bdb3')
 for x in (-1.04,1.32):frame(m,x,2,2.611,.422,.784)
 m.tube((-3.56,.926,2.683),(3.56,.926,2.683),.022,S)
 for x in series(5,1.73):m.tube((x,.926,2.585),(x,.926,2.683),.02,S)
 for x,k,r in [(-2.96,F,.058),(-1.47,shade,.094),(-1.22,'bab5a8',.113),(-.92,black,.09),(-.44,'28253a',.109),(-.11,F,.066),(2.64,'4c505c',.081)]:
  m.tube((x,.947,2.706),(x,.706,2.772),.009,black)
  m.cyl(x,.21,2.772,.012,.502,k,10,r)
  for a in range(6):m.tube((x,.22,2.772),(x+r*cos(a*pi/3),.714,2.772+r*sin(a*pi/3)),.004,al,6)
 m=Mesh(True,'教室/桌椅')
 for i,x in enumerate(series(8,.994,-1.16)):
  for j,z in enumerate(series(6,1.11,-1.41)):
   m.box(x,.747,z,.439,.052,.682,'c5a074',bevel=.035)
   m.box(x,.619,z,.389,.192,.591,'79746b')
   m.box(x+.39,.429,z,.37,.051,.39,'ad845c',bevel=.028)
   m.box(x+.563,.746,z,.049,.234,.393,'ad845c')
   for a in (-1,1):
    m.box(x,.326,z+a*.264,.046,.641,.041,shade)
    m.box(x,.023,z+a*.264,.436,.046,.046,shade)
    for b in [-.138,.138]:m.cyl(x+.39+b,.007,z+a*.145,.014,.7 if b>0 else .412,shade,8)
   if (j+i)%3:
    for q in range((i+j)%3+1):
     m.box(x,.785+.026*q,z+.064,.24,.024,.34,['e2d0a7','658990','c58260'][q])
 m=Mesh(True,'教室/顶面')
 m.box(-1.84,3.44,-1.48,11.04,.22,8.14,T)
 m.box(0,3.44,4.16,14.72,.22,3.14,W)
 for x in series(5,3.52):
  m.box(x,3.23,4.16,.22,.201,3.14,T)
  m.cyl(x,3.094,4.1,.123,.035,brite)
 for x in series(4,2.48,-1.84):
  ceiling_lamp(m,x,3.149,2.717)
  for z in series(3,2.27,-1.38):
   ceiling_lamp(m,x,3.04,z)
   for s in [-.46,.46]:m.cyl(x+s,3.066,z,.009,.264,F,6)
 m.box(-1.84,3.207,2.722,10.86,.085,.143,shade)
def stairs():
 m=Mesh(True,'楼梯/平台')
 m.box(5.52,1.666,-5.424,3.68,3.33,.246,T)
 for x in [3.76,7.28]:
  m.box(x,1.666,-1.38,.16,3.33,7.84,W)
  for y in series(4,.32,.64):m.box(x,y,-1.38,.188,.314,7.84,ter)
 m.box(5.52,-.11,1.436,3.68,.22,2.31,stone)
 m.box(5.52,1.662,-4.48,3.37,.226,1.625,stone)
 m.box(5.52,3.44,1.436,3.36,.22,2.31,stone)
 m.box(5.52,-.11,-2.631,3.68,.22,5.82,stone)
 for i in range(8):
  q=i*pi/4
  points=[(r*cos(q+a),r*sin(q+a)) for r,a in [(0,0),(.44,-pi/8),(.87,0),(.44,pi/8)]]
  m.add('extrude2d('+pts(points)+',0,.003)',5.394,0,1.475,['88adab','baac91'][i%2])
 m=Mesh(True,'楼梯/两跑与不锈钢扶手')
 for u in (0,1):
  x=4.667+1.708*u
  def pos(t):return (t*3.55/24+1.775*u, .116-t*.33 if not u else -3.504+t*.33)
  for j in range(12):
   y,z=pos(j);y+=3.55/24
   m.box(x,y-.121,z,1.626,.181,.33,'a49f97')
   m.box(x,y-.015,z,1.27,.03,.33,tread)
   for s in [-1,1]:m.box(x+s*.724,y-.015,z,.178,.03,.33,'262526')
   if j in (0,4,8,11):m.cyl(x+(.76 if not u else -.76),y,z,.026,.945,S,12)
  for dy in (.29,.49,.69,.93):
   a,b=pos(0);c,d=pos(11);xx=x+(.76 if not u else -.76)
   m.tube((xx,a+.148+dy,b),(xx,c+.148+dy,d),.039 if dy>.9 else .016,S,14)
  a,b=pos(0);c,d=pos(11)
  m.beam((x,a-.065,b),(x,c-.065,d),1.62,'c5c2bc',.15)
 m=Mesh(True,'楼梯/中缝花格')
 for z in series(24,.164,-1.69):
  m.cyl(5.52,.087,z,.009,3.429,'a1886b',7)
 for y in [.134,1.155,2.41,3.474]:m.box(5.52,y,-1.69,.025,.024,3.86,'8e7352')
 for z in series(7,.504,-1.69):
  for s in (-1,1):
   m.tube((5.52,1.17,z),(5.52,1.74,z+.206*s),.01,'a1886b')
   path=[(0,.206*s*sin(j*pi/16),.13*cos(j*pi/16)) for j in range(12)]
   m.add('tube('+pts(path)+',r=.01)',5.52,1.61,z,'a1886b')
if __name__=='__main__':
 gallery()
 m=Mesh(True,'文化长廊/分栋剖段')
 m.box(0,.057,0,9.36,.15,5.31,graphite);m.box(2.75,.057,-6.58,1.4,.15,7.85,graphite)
 m.box(0,3.19,0,9.36,.36,5.24,W);m.box(2.75,3.19,-6.54,1.4,.36,7.84,W)
 # Keep the same wall top/footprint; its old bottom crossed the slab by .055 m.
 m.box(0,3.9175,2.48,9.36,1.095,.52,W)
 for x in (1.97,3.53):m.box(x,1.571,-6.41,.16,2.878,8.04,W)
 write('Gallery',parts)
 parts.clear();classroom();stairs()
 m=Mesh(True,'教室/外栏')
 m.box(0,.44,5.609,14.72,.88,.236,'85a3d1')
 for a in (.93,1.08):m.tube((-7.36,a,5.61),(7.36,a,5.61),.02,S)
 for x in series(13,1.2):m.cyl(x,.863,5.61,.021,.22,S)
 write('Study',parts)
 write('Corridor',[p for p in parts if p[0]=='教室/走廊侧' or (p[0]=='教室/地面' and p[3][1]<-2.61) or (p[0]=='教室/顶面' and 2.6<-p[3][1]<3.1)],spin=3)
 write('StudyOpen',[p for p in parts if p[0] not in ('教室/顶面','教室/走廊侧','教室/外栏')])
 write('Stairs',[p for p in parts if p[0].startswith('楼梯') and not (p[0]=='楼梯/平台' and p[3][2]>3.4)],spin=18)
