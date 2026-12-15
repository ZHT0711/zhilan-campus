"""Main courtyard in metres. X east, Z south, Y up in the layout. Sculta is Z up."""
from pipe_source import *
from random import Random
# Pixel measurements from the front photograph. Row, left and right silhouette, estimated half depth and centre offset.
SECTIONS=[(28, 118, 128, 5, 0), (45, 117, 130, 6, 0), (47, 114, 135, 12, 0), (51, 108, 141, 16, 1), (58, 102, 146, 20, 2), (66, 99, 149, 23, 1), (76, 100, 148, 24, 0), (83, 99, 150, 23, 0), (93, 102, 146, 22, 1), (102, 108, 141, 20, 3), (114, 100, 142, 21, 4), (120, 93, 151, 27, 3), (128, 78, 163, 33, 1), (136, 68, 170, 38, 0), (155, 64, 178, 42, 0), (176, 60, 183, 46, 0), (198, 57, 191, 47, 0), (211, 55, 198, 48, 0), (219, 54, 204, 49, 1), (235, 50, 214, 50, 0), (248, 50, 215, 48, 0), (257, 44, 212, 48, 0), (275, 39, 207, 50, 0), (286, 38, 204, 53, 0), (311, 38, 209, 57, 0), (334, 38, 212, 60, 0), (359, 37, 210, 63, 0), (384, 40, 210, 64, 0), (408, 39, 207, 67, 0), (434, 39, 204, 68, 0), (456, 40, 205, 69, 0), (477, 41, 201, 69, 0), (480, 54, 192, 69, 0), (489, 48, 197, 72, 0), (502, 37, 205, 74, 0)]
SCALE=.0118
BASE=2.568
STONE='dbd5c5';LIGHT='e9e3d5';WARM='c8beab';DARK='918671'
def local(u,v,d):return ((u-123)*SCALE,BASE+(502-v)*SCALE,d*SCALE)
def section(v):
 for l,r in zip(SECTIONS,SECTIONS[1:]):
  if l[0]<=v<=r[0]:
   return [a+(b-a)*(v-l[0])/(r[0]-l[0]) for a,b in zip(l[1:],r[1:])]
 raise ValueError(v)
def relief(u,v,a):
 def hill(x,y,w,h):return exp(-((u-x)/w)**2-((v-y)/h)**2)
 # Low relief on a loft, with a separate hand, book, hair knot and free sleeve edges.
 depth=10*hill(123,80,4,10)+4*hill(123,92,9,7)+12*hill(119,111,10,15)+14*hill(103,124,15,8)
 for s in (-1,1):depth+=5*hill(123+s*10,66,8,3)-4*hill(123+s*10,72,6,3)+2*hill(123+s*12,79,6,4)
 if v>118:
  depth+=14*hill(143,238,22,26)+24*hill(68,300,20,28)+19*hill(56,280,19,55)+17*hill(184,251,26,51)
  hem=425-.38*(u-100)+24*sin((u-119)*.043)*min(1,max(0,(u-119)/18))+max(0,u-138)*.89
  depth+=9*hill(u,hem,1,5)-8*hill(u,hem+10,1,6)
  depth+=7*hill(u,178-.19*(u-87),1,4)+6*hill(u,200-.15*(u-82),1,3)
  depth+=6*hill(91+.32*(v-243),342,6,90)+4*hill(126+.29*(v-256),337,4,81)
 return depth*min(1,max(0,cos(a)*4))
def outline(v,a):
 l,r,d,c=section(v)
 x=(l+r)*.5+(r-l)*.5*sin(a)
 if v>118:d+=min(1,(v-118)/110)*(3.7*sin(a*10+v*.017)+2.7*sin(a*15-v*.009)+2.5*sin(a*6))
 return (round((x-123)*SCALE,5),round(-(c+d*cos(a)+relief(x,v,a))*SCALE,5))
def loft(sections,n):
 return 'loft(['+','.join('('+num(z)+','+pts(p)+')' for z,p in sections)+'],segs='+str(n)+')'
def sculpt():
 m=Mesh(True,'29 主楼内院/屈原石像/石衣');m.origin(0,22)
 n=76
 rows=sorted(set([p[0] for p in SECTIONS]+list(range(48,130,2))+list(range(130,502,4))),reverse=True)
 rings=[((502-v)*SCALE,[outline(v,tau*j/n) for j in range(n)]) for v in rows]
 m.add(loft(rings,n)+' | smooth(angle=48)',0,BASE,0,STONE)
 # The camera-facing surface follows the same section data used for the loft.
 def front(u,v,inc=0):
  l,r,d,c=section(v);a=asin(max(-1,min(1,(2*u-l-r)/(r-l))))
  return -outline(v,a)[1]/SCALE+inc
 def stone(u,v,dep,rx,ry,rz,k=LIGHT,rot=0):
  x,y,z=local(u,v,dep)
  m.add('sphere(1,segs=16) | scale'+vec((rx*SCALE,rz*SCALE,ry*SCALE))+(' | rot'+vec((0,rot,0)) if rot else '')+' | smooth(angle=54)',x,y,z,k)
 def line(points,r,k=LIGHT):
  p=[local(x,y,d) for x,y,d in points]
  m.add('tube('+pts([(x,-z,y) for x,y,z in p])+',r='+num(r*SCALE)+',segs=9) | smooth(angle=54)',0,0,0,k)
 def ridge(p,r,k=LIGHT,off=0):
  q=[]
  for a,b in zip(p,p[1:]):
   n=max(1,floor(dist(a,b)/max(2.8,2.55*r)))
   for j in range(n):
    x,v=[u+(w-u)*j/n for u,w in zip(a,b)]
    q.append((x,v,front(x,v,off)))
  x,v=p[-1];q.append((x,v,front(x,v,off)))
  line(q,r,k)
 m.name='29 主楼内院/屈原石像/面容与冠髻'
 for s in (-1,1):
  ridge([(123+s*4,67),(123+s*9,64),(123+s*16,65),(123+s*19,69)],1.36,WARM)
  ridge([(123+s*5,72),(123+s*10,70),(123+s*15,72)],.95,DARK)
  stone(123+s*10,71,front(123+s*10,71),1.38,1.32,1.51,'7b715c')
  stone(123+s*22,80,7,3,6,3.5,WARM)
  ridge([(123+s*2,86),(123+s*6,86),(123+s*10,93),(123+s*13,99)],1.6,WARM)
  ridge([(123+s*19,70),(123+s*18,60),(123+s*12,55),(123,53)],1.41,LIGHT)
 stone(123,81,front(123,81)-1.7,3.77,5.34,4.53)
 ridge([(118,92),(123,91),(128,92)],1.06,DARK,.27)
 for i in range(6):
  x=112+i*4.05
  ridge([(x,97+abs(i-2.5)*1.3),(x+.8,106),(x-3,114),(x-9,120),(x-19,124),(x-23,127)],1.92,STONE if i%2 else WARM)
 m.name='29 主楼内院/屈原石像/衣襟与广袖'
 for p,r in [
  ([(75,135),(94,146),(117,165)],2.4), ([(159,126),(146,144),(117,162),(93,177),(82,199)],2.8),
  ([(78,201),(95,191),(128,186),(153,188)],1.82), ([(79,218),(101,202),(124,200),(151,202)],1.65),
  ([(80,163),(76,210),(82,267),(68,280)],2.37), ([(157,161),(174,204),(183,221)],2.19),
  ([(142,245),(156,294),(183,333),(205,349),(198,405),(193,439)],4.7),
  ([(159,237),(178,291),(202,320),(205,345)],3.64),
  ([(54,256),(75,261),(82,277),(80,311),(64,336),(43,355),(43,433)],3.22),
  ([(82,305),(73,375),(50,447),(43,468)],2.58),
  ([(100,294),(132,365),(151,410)],2.32), ([(120,257),(166,352),(196,455)],2.64),
  ([(49,453),(63,436),(104,419),(143,411),(160,405)],3.08),
  ([(123,416),(145,445),(160,445),(175,422),(200,458)],3.25),
  ([(59,483),(85,459),(106,457),(142,482),(177,479),(193,487)],2.37)]:
  ridge(p,r,LIGHT,-.51)
 m.name='29 主楼内院/屈原石像/左手书卷与右手'
 stone(69,294,front(69,294)+.4,14.24,12.32,10.83)
 for i in range(4):
  u=60+i*6.1
  stone(u,307,front(u,307)+5.1,3.29,10.55-i*.41,5.36,STONE,-3)
 stone(156,237,front(156,237)+2,13.21,15.32,11.03)
 m.tube(local(131,217,72),local(159,265,73),.078,WARM,24)
 m.tube(local(130.3,215.8,72),local(131,217,72),.056,DARK,24)
 for i in range(4):
  u,v=135+i*2.46,235+i*5
  line([(u,v,78),(u+5,v-4,81),(u+12,v-8,80),(u+19,v-9,74),(u+23,v-7,66)],2.75,LIGHT)
  stone(u,v,78,2.83,2.74,2.81)
 line([(147,227,71),(143,222,75),(139,221,74)],3.8,STONE)
def pedestal():
 m=Mesh(True,'29 主楼内院/题刻与基座');m.origin(0,22)
 for y,h,w,d,k in [(.064,.50,3.04,2.72,'8c8c84'),(.564,.102,2.54,2.19,'c1bdb2'),(.666,.184,2.29,2.06,'76726e'),(.85,.827,2.18,1.75,'a5a39c'),(1.677,.891,2.253,1.82,'bcbab3')]:
  m.box(0,y+h/2,0,w,h,d,k,bevel=.015)
 for x in series(20,.112):
  for y in series(2,.076,.758):m.box(x,y,1.032,.039,.037,.007,'534f47')
 # Trace the large engraved brush strokes from the photograph, keeping the narrow gaps.
 strokes=[
 [(42,12),(46,10),(50,11),(53,14),(48,16),(45,21),(44,18),(46,14)],
 [(21,48),(24,42),(35,28),(39,18),(40,21),(37,27),(30,35)],
 [(39,22),(46,21),(50,22),(48,25),(41,25)],
 [(42,26),(46,27),(45,30),(50,32),(45,35),(43,41),(51,39),(56,34),(60,35),(61,43),(58,44),(56,40),(45,46),(34,50),(37,46),(42,43),(39,42),(34,44),(38,40),(41,35),(35,35),(36,33),(43,31)],
 [(77,46),(80,40),(92,24),(98,14),(94,13),(99,11),(102,13),(100,15),(96,18),(87,32)],
 [(91,28),(98,24),(107,22),(111,24),(105,30),(102,33),(102,30),(108,24),(97,27)],
 [(91,30),(94,30),(98,28),(102,28),(101,31),(96,32),(95,34),(101,33),(104,34),(102,38),(100,39),(102,43),(99,49),(96,47),(98,46),(98,39),(94,40),(94,37),(97,36),(97,35),(92,37)],
 [(95,40),(93,46),(91,45),(92,41)],[(106,39),(113,41),(115,44),(113,45),(106,41)]]
 for row in strokes:
  m.add('extrude2d('+pts([((x-67)*SCALE,(35-v)*SCALE) for x,v in row])+',0,.006) | rot(90,0,0)',0,2.119,.91,'393332')
 m.label(0,1.585,.875,1.282,.095,'前340年—前278年','544d43',False,'kai')
def draw(name,fn):
 parts.clear();fn();write(name,parts)
def poet():
 pedestal();sculpt()


ROOT='29 主楼内院/'
def pool():
 m=Mesh(True,ROOT+'通行地面');m.origin(0,22)
 # An actual void in the paving. The north edge follows the inside face of the cross passage.
 corners=[(-22.74,-22.39),(20.34,-22.39),(20.34,15.15),(-22.74,15.15)]
 hole=[(7.70*cos(i*tau/112),7.70*sin(i*tau/112)) for i in range(112)]
 m.add('extrude2d('+pts(corners)+',.022,.132,holes=['+pts(hole)+'])',0,0,0,'bd8d73')
 m=Mesh(True,ROOT+'地坪分缝');m.origin(0,22)
 for z in series(60,.62,3.6):
  gap=sqrt(max(0,7.75**2-z*z))
  for l,r in [(-22.74,-gap),(gap,20.34)]:m.box((l+r)/2,.1327,z,r-l,.0014,.011,'a47b69')
 for x in series(34,1.24,-1.2):
  gap=sqrt(max(0,7.75**2-x*x))
  for t,b in [(-15.15,-gap),(gap,22.39)]:m.box(x,.1325,(b+t)/2,.011,.001,b-t,'a47b69')
 m=Mesh(True,ROOT+'圆池');m.origin(0,22)
 m.cyl(0,.022,0,7.55,.042,'456962',112)
 m.cyl(0,.064,0,7.55,.048,'53847d',112)
 m.add('pipe(7.70,7.55,.108,segs=112)',0,.076,0,'747774')
 m.add('pipe(7.685,7.405,.051,segs=112) | cut(box(1.54,.44,.20),at=[(0,-7.54,0)])',0,.1555,0,'a19e95')
 m=Mesh(True,ROOT+'花岗岩栏板');r=7.59;n=28;step=tau/n;span=2*r*sin(step/2);d=r*cos(step/2)
 # Reserve the entire south-facing bay for the boardwalk.
 k='91958f';g='a9ada6'
 for i in range(n):
  m.origin(0,22,(i+.5)*360/n)
  m.box(0,.695,r,.218,1.028,.236,k,bevel=.012)
  m.box(0,1.242,r,.248,.066,.26,g,bevel=.009)
  m.cyl(0,1.275,r,.123,.084,'818982',8,.106)
  m.cyl(0,1.359,r,.112,.117,g,8,.06)
  m.add('torus(.067,.013,segs=16) | rot(90,0,0)',0,1.117,r+.119,'737c74')
  if not i:continue
  m.origin(0,22,i*360/n)
  m.box(0,.539,d,span-.229,.628,.134,k)
  m.box(0,.24,d,span-.245,.098,.187,g)
  m.box(0,.856,d,span-.241,.068,.162,g)
  m.box(0,.965,d,.111,.15,.14,g)
  m.box(0,1.094,d,span-.243,.108,.208,g,bevel=.009)
  m.box(0,.574,d+.070,1.211,.463,.012,'86918a')
  # Slender relief leaves based on the visible carved panels.
  leaf=[(-.39,-.175),(-.221,-.02),(-.02,.182),(-.146,-.012),(.19,.14),(-.094,-.046),(.31,.081),(.017,-.054),(.4,-.122),(-.105,-.09)]
  m.add('extrude2d('+pts(leaf)+',0,.014) | rot(90,0,0)',0,.54,d+.076,'9fa8a2')
 # Underframe, sleepers and recessed boards, flush with the approach at the last bay.
 m=Mesh(True,ROOT+'栈桥/通行地面');m.origin(0,22)
 start=1.36;end=7.70;nd=39;step=(end-start)/nd
 m.box(0,.132,(start+end)/2,1.466,.042,end-start,'663832')
 for i,z in enumerate(series(nd,step,(start+end)/2)):
  m.box(0,.168,z,1.48,.03,step-.003,('b36d52','b87459','ab654e','c07e61')[i%4])
 for z in (2.2,4.2,6.2):
  for s in (-1,1):m.box(s*.51,.0875,z,.131,.047,.134,'563631')
 m=Mesh(True,ROOT+'栈桥/交叉护栏')
 def bal(cx,z,a,w,n):
  m.origin(cx,22+z,a)
  u=w/n;k='783b36'
  for x in series(n+1,u):
   m.box(x,.729,0,.092,1.092,.096,k)
   m.box(x,1.319,0,.108,.088,.107,'8c443e',bevel=.006)
  for y in [.359,.742,1.164]:
   for x in series(n,u):m.box(x,y,0,u-.092,.073,.083,k)
  for x in series(n,u):
   for s in [-1,1]:
    m.beam((x-s*(u/2-.057),.391,s*.025),(x+s*(u/2-.057),1.131,s*.025),.046,k)
 for s in [-1,1]:
  bal(.699*s,4.42,90,5.96,6)
  bal(3.061*s,1.44,0,4.54,4)
  m.origin(0,22);m.box(s*3.065,.153,1.44,4.64,.06,.186,'67362e')
  for x in series(5,1.135,3.061*s):m.box(x,.073,1.44,.125,.1,.141,'67362e')
def stones():
 rng=Random(19)
 m=Mesh(True,ROOT+'叠石和树丛');m.origin(0,22)
 for j in range(18):
  a=pi*(j+.5)/18
  x=5.9*cos(a);z=-5.56*sin(a)
  ht=2.6+.72*cos(3*a)+rng.uniform(-.42,.42)
  # Faceted, overlapping rock outcrops seated below water.
  for t in (0,1):
   k=rng.choice(['6c6153','776959','514e40','675c50','88796a'])
   h=ht*(.57 if t else 1)
   m.add('sphere(1,segs=7) | scale'+vec((.86,.68,h*.63))+' | rot'+vec((6,(j%4-1.5)*10,13*j))+' | bisect(normal=(0,0,1),offset='+num(-.45*h)+',clear_inner=true)',x*(1-.19*t),h*.45+.064,z*(1-.24*t)-.82,k)
  if j not in (1,2,3):
   m.cyl(x,.064,z-.8,.093,ht+.42,'675039',8)
   for dx,dz,dy,sz in [(-.4,.17,-.29,1.1),(.18,.15,.35,1.04),(.52,-.36,-.31,.81),(-.25,.13,.81,.71)]:
    m.add('sphere(1,segs=9) | scale'+vec((sz,.83*sz,.77*sz)),x+dx,ht+.28+dy,z+dz-1.06,rng.choice(['335633','456239','516f3a','5c743f']))
 for s in [-1,1]:
  for j in range(7):
   x=(4.12+.074*j)*s
   m.add('tube([(0,0,2.68),(0,-.63,2.32),(.08,-1,1.14),(.27,-1.27,.116)],r=.023,segs=7)',x,0,-3.61,('84afac','acccce','7ba4a5')[j%3])
  for j in range(4):
   m.add('torus('+num(.24+j*.155)+',.015,segs=36) | scale(1,.57,.38)',s*4.29+.27,.115,-2.36,'95bcb6')
 m=Mesh(True,ROOT+'树池与绿篱')
 for s in [-1,1]:
  cx=-16.46 if s<0 else 14.96
  m.origin(cx,19.27)
  m.box(0,.223,0,6.7,.182,16.6,'b2aa9a',bevel=1.32)
  m.box(0,.316,0,6.38,.026,16.28,'728749',bevel=1.18)
  for z in series(8,1.733):
   for x in (-2.17,2.17):
    m.add('sphere(1,segs=10) | scale(1.08,1.1,.66)',x,.822,z,rng.choice(['4b6a35','576d3b','557342']))
  for z in (-4.84,4.84):
   m.cyl(0,.329,z,.158,3.36,'674e35',9,.089)
   for i in range(5):
    a=tau*i/5
    m.tube((0,1.77,z),(.96*cos(a),2.86+.15*i,z+.96*sin(a)),.065,'674e35',7)
    m.add('sphere(1,segs=10) | scale(1.39,1.42,1.61)',1.16*cos(a),3.42+i*.194,z+1.16*sin(a),rng.choice(['426132','527038','5b773d']))
   m.add('sphere(1,segs=12) | scale(1.75,1.65,1.42)',0,4.97,z,'5b773d')
def festival():
 m=Mesh(True,ROOT+'送考布置');m.origin(0,22)
 for x,txt in zip([-4.72,-2.41,2.41,4.72],['芷兰','加油','高考','大捷']):
  m.box(x,3.37,.46,2.16,1.42,.064,'b4172c')
  m.label(x,3.37,.496,1.94,1.14,txt,'fff7e9')
  for s in [-1,1]:m.cyl(x+s*.98,.064,.46,.028,2.596,'ad9062',9)
 for i in list(range(1,9))+list(range(20,28)):
  m.origin(0,22,i*360/28)
  m.cyl(0,.064,6.99,.022,2.267,W,8)
  m.cyl(0,2.331,6.99,.043,.081,gold,8,.012)
  m.add('extrude2d([(0,0),(-.376,-.98),(-.154,-.942),(-.02,-1.02)],0,.026) | rot(90,0,0)',0,2.307,6.99,'c61726')
def court():
 pool();poet();stones();festival()
if __name__=='__main__':draw('Court',court)
