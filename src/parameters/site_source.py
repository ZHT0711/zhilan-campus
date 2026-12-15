from wings_source import *
def inset(m,y,z,w,h,d,k):
 # Reserve both stair landings in the paving.
 m.add('box'+vec((w,d,h))+''.join(' | cut(box(7.5,10,1,at='+vec((s*32.56,z-57.3,0))+'))' for s in (-1,1)),0,y,z,k)
def ground():
 m=Mesh(1,'31 场地/边界')
 m.add('extrude2d([(-197,-125),(149,-125),(149,125),(134,133),(-174,133),(-182,116),(-200,-66)],-3.72,.022)',0,0,0,'93aa6d')
 m.box(-24,-1.852,154.75,346,3.734,59.5,'c8bda6')
 for a,b in [((-178,-128),(136,-128)),((141,-121),(141,120)),((-181,-119),(-197,72)),((-197,72),(-194,123)),((-194,123),(-30,123)),((30,123),(141,123))]:
  m.beam((a[0],1,a[1]),(b[0],1,b[1]),.31,'d9d2c6',2)
  m.beam((a[0],2.09,a[1]),(b[0],2.09,b[1]),.46,shade,.21)
 m=Mesh(1,'31 场地/柳叶大道')
 m.box(-24,.028,155.6,345.92,.03,37.81,'626567')
 m.box(-24,.184,155.6,345.95,.283,2.95,'7e9251')
 for s in [-1,1]:
  for a in [1.68,18.67]:m.box(-24,.059,155.6+s*a,345.88,.032,.13,W)
  for a in [5.9,10.15,14.42]:
   for x in series(44,7.72,-24):m.box(x,.057,155.6+s*a,3.25,.03,.145,W)
 for x in series(33,10.36,-24):m.box(x,.59,155.6,10.18,.58,1.62,'608043',bevel=.46)
 m=Mesh(1,'31 场地/道路与铺装')
 for x,z,w,d in roads:
  ax=d>w;extra={-64.1:3.1,-6.01:4.95,54.45:5.3,79.85:2.43}.get(x,5.4);m.box(x,.046,z,w+(extra if ax else 0),.049,d+(0 if ax else 2.3 if x==-118.2 else 2.9 if x==97 else 4.6),'cbc0ad')
  m.box(x,.078,z,w,.017,d,'64696c')
  for t in series(int(max(w,d)/6.1),6.1):m.box(x+(0 if ax else t),.092,z+(t if ax else 0),.135 if ax else 2.31,.012,2.31 if ax else .135,'e3c688')
 for x,z,w,d in [(0,81.635,73,48.25),(0,115,65,21),(-48,83.6,67,11.7),(50,82.64,47,9.5),(0,-14.5,109,4.22),(-57,15,5.21,60),(46,14.875,5,29.75),(-50.38,43,33.24,7.2),(45.13,44,22.74,5.22),(83.7,88.5,1.2,26.98),(63,116.4,118,4.51),(79.4,116.9,6.48,4.6),(-36.3,63,.8,24),(36.3,63,.8,24),(23,-76,51,4.3),(47,-91.75,1.9,26.5),(-1,132,47,10),(91.25,21,24.5,3.45),(123.75,21,26.5,3.45),(87,15,3.67,14),(97.4,14,9.8,2.95)]:
  if z==81.635:
   inset(m,.074,z,w,.076,d,'c6b8a9')
  else:m.box(x,.074,z,w,.076,d,'c6b8a9')
 inset(m,.121,80.49,73,.02,45.1,'9ab1ad');m.box(0,.138,92.06,73,.013,6.24,'747877')
 for x in series(11,6.21):m.box(x,.135,81,.24,.009,49,'bc9067')
 for z in series(8,6.21,81):m.box(0,.136,z,72,.009,.24,'ba9368')
 # Front plaza. Recessed joints and two-colour tiled borders kept below the landing level.
 for x in series(12,6.21):
  for u in (-.16,.16):m.box(x+u,.139,80.47,.066,.009,44.9,'ac756d')
 for z in series(7,6.21,81):
  for u in (-.16,.16):m.box(0,.14,z+u,72,.009,.066,'ac756d')
 for x in (-20.85,-15.55,10.54,20.85):
  m.box(x,.432,60.21,4.53,.601,1.89,'a1543f',bevel=.44)
  m.box(x,.739,60.21,4.29,.038,1.63,'4c4439',bevel=.38)
  m.cyl(x,.74,60.21,.118,3.15,'70583e',10,.061)
  for h,r in [(1.49,1.48),(2.31,1.17),(3.17,.92),(3.84,.61)]:
   for t in (-1,1):
    m.beam((x,h-.35,60.21),(x+t*r*.67,h,60.21),.079,'675039')
    m.add('sphere(1,segs=12) | scale'+vec((.64*r,.65*r,.307)),x+t*.54*r,h,60.21,'47653b')
 m=Mesh(1,'32 场地/行道树')
 PAVED=set(json.loads(Path('paved.json').read_text()))
 for j,(x,z,r) in enumerate(trees):
  r=max(.75,round(r*4)/4)*1.85;k=['4f743f','658344','537841','809a4f','4c7545'][j%5]
  m.cyl(x,.0705 if j in PAVED else .022,z,.116*r,2.84*r,'714d39',8)
  if j%6==0:
   for q in range(3):m.cyl(x,(1.46+q*.74)*r,z,(1.07-q*.138)*r,2.07*r,k,9,.04)
  else:
   for a,b,c,t in [(0,3.44,0,1.07),(.573,2.64,.29,.79),(-.48,2.78,-.21,.92),(.031,2.62,-.64,.79)]:
    m.add('sphere(1,segs=8) | scale'+vec((t*r,t*r,t*1.07*r)),x+a*r,b*r,z+c*r,k)
 m=Mesh(1,'31 场地/花池')
 for x,z,r in [(-53,94,9.04),(49,95,9.41),(15,-40,2.2),(103,-89,5.7),(-75,102,4.3)]:
  m.cyl(x,.082,z,r,.16,A,32);m.cyl(x,.242,z,r-.32,.056,'728e54',32)
  for i in range(12):
   a=i*pi/6;shrub(m,x+(r-.93)*sin(a),.648,z+(r-.93)*cos(a),.716,'596f3a')
 m=Mesh(1,'36 西侧站亭');m.origin(-48,134.1)
 m.box(0,3.249,0,15,.27,3.29,'577173')
 for x in series(5,3.41):m.box(x,1.59,-.96,.154,3.15,.15,shade)
 for x in series(4,3.41):m.box(x,1.82,-.96,3.18,2.22,.1,'8ea6a6');m.box(x,.62,-.46,2.7,.155,.6,wood)
def athletics():
 m=Mesh(1,'20 西田径场');m.origin(-114.5,-41.5)
 m.box(0,.057,0,91,.07,167,'658775')
 def stadium(r):return pts([(r*cos(i*pi/54),38+r*sin(i*pi/54)) for i in range(55)]+[(-r*cos(i*pi/54),-38-r*sin(i*pi/54)) for i in range(55)])
 m.add('extrude2d('+stadium(45.45)+',.092,.114)',0,0,0,'b65443')
 for j in range(9):
  r=37.42+j*.96
  m.add('extrude2d('+stadium(r+.059)+',.114,.126,holes=['+stadium(r-.059)+'])',0,0,0,'f8e7cd')
 for i,z in enumerate(series(18,106.7/18)):m.box(0,.125,z,70.08,.022,106.7/18,'72934e' if i%2 else '56783e')
 m.box(0,.146,0,66.2,.022,.144,T)
 m.add('pipe(9.21,9.07,.018,segs=64)',0,.147,0,T)
 for s in [-1,1]:
  m.box(s*33.1,.146,0,.147,.022,101.5,T);m.box(0,.146,s*50.75,66.2,.022,.14,T)
  for b,q in [(40.3,16.5),(18.32,5.5)]:
   m.box(0,.146,s*(50.75-q),b,.022,.13,T)
   for a in [-1,1]:m.box(a*b/2,.146,s*(101.5-q)/2,.126,.022,q,T)
  for a in (-3.66,3.66):
   m.cyl(a,.15,s*50.75,.073,2.44,T,8);m.beam((a,.15,s*52.66),(a,2.59,s*50.75),.08,T)
  m.box(0,2.59,s*50.75,7.42,.141,.147,T)
  for a in series(31,.24):m.beam((a,.15,s*52.66),(a,2.59,s*50.75),.016,'bcbfb4')
  for j in range(8):m.box(s*(37.9+j*.96),.129,s*(37.2-j*2.93),.95,.018,.083,T)
  for t in [-1,1]:
   x,z=s*40.9,t*67.8;m.cyl(x,.1,z,.255,17.41,T,16,.149)
   m.box(x,17.72,z,4.41,.12,.16,S)
   for count,y in [(7,17.43),(5,18.05)]:
    for u in series(count,.638,x):
     m.box(u,17.74,z,.07,.86,.083,al)
     m.tube((u,y,z),(u,y-.092,z-.34*t),.245,shade,12);m.tube((u,y-.092,z-.34*t),(u,y-.103,z-.382*t),.217,brite,12)
 m=Mesh(1,'21 西看台');m.origin(-167.1,-37,90)
 from facades import shell,canopy
 from west_stand import west_stand
 west_stand(m)
 m=Mesh(1,'22 篮排球区')
 m.box(-35.5,.065,-93.5,46.74,.085,62.27,'627793');m.box(-35.5,.065,-51.43,46.74,.085,21.78,'ad6657')
 for x in series(3,15.53,-35.5):
  for z in (-109.29,-77.71):
   m.origin(x,z);m.box(0,.12,0,14.74,.023,29.27,'d8a869')
   m.cyl(0,.132,0,1.74,.013,'af6251',36)
   m.add('pipe(1.78,1.70,.017)',0,.15,0,T);m.box(0,.15,0,14.41,.026,.073,T)
   for s in [-1,1]:
    m.box(7.19*s,.149,0,.072,.021,27.8,T);m.box(0,.149,s*13.84,14.42,.021,.073,T)
    m.box(0,.141,11.11*s,4.81,.016,5.41,'af6251')
    m.add('pipe(1.8,1.71,.019)',0,.154,8.41*s,T)
    m.box(0,.165,8.41*s,4.81,.022,.078,T)
    for a in [-2.4,2.4]:m.box(a,.159,11.11*s,.073,.022,5.41,T)
    m.box(0,1.32,14.53*s,.247,2.37,.307,black);m.box(0,.82,14.53*s,.38,1.44,.418,'ecc848')
    m.beam((0,2.42,14.53*s),(0,3.49,12.59*s),.145,black)
    m.box(0,3.65,12.59*s,1.81,1.11,.077,clear);m.add('pipe(.264,.225,.036)',0,3.19,12.29*s,'cc321b')
    for t in (-1,1):
     m.box(t*.306,3.4,12.542*s,.035,.455,.016,T)
     m.box(0,3.4+t*.21,12.542*s,.642,.035,.016,T)
    for i in range(10):
     q=i*tau/10
     m.tube((.24*cos(q),3.17,12.29*s+.24*sin(q)),(.139*cos(q+.45),2.81,12.29*s+.139*sin(q+.45)),.009,W,6)
    m.add('pipe(.146,.132,.019)',0,2.81,s*12.29,W)
 for x in series(4,11.28,-35.5):
  m.origin(x,-51.43);m.box(0,.12,0,9.74,.026,19.34,'6f9982')
  for s in [-1,1]:
   m.box(4.52*s,.145,0,.066,.019,17.86,T);m.box(0,.144,8.93*s,9.1,.019,.067,T);m.box(0,.143,3*s,9.09,.019,.063,T)
   m.cyl(s*4.91,.12,0,.083,2.53,'193c6c',10)
  for u in series(92,.105):m.box(u,2.01,0,.009,1.01,.009,'31404c')
  for y in series(11,.1,2.01):m.box(0,y,0,9.78,.012,.012,'273643')
  m.box(0,2.51,0,9.81,.073,.051,T)
 m=Mesh(1,'19 体育馆');m.origin(-131,91,180)
 shell(m)
def garden():
 m=Mesh(1,'07 北座/圆顶')
 m.cyl(0,21.32,.99,2.41,1.365,W,36)
 m.add('sphere(2.46) | scale(1,1,1.089) | cut(box(6,6,6,at=(0,0,-3)))',0,22.835,.99,'e5e4de');m.cyl(0,22.76,.99,2.49,.15,al,36)
 for x,z,k in ((83,.88,W),(95,-94,'352a28')):
  m=Mesh(1,'25 亭榭');m.origin(x,z)
  m.box(0,.37,0,5.1,.61,5.07,A)
  for a in (-1.88,1.88):
   for b in (-1.88,1.88):
    m.cyl(a,.66,b,.23,3.87,k);m.cyl(a,.67,b,.34,.39,A,16,.26);m.cyl(a,4.11,b,.29,.47,k,16,.39)
  for i in range(3):m.box(0,.2+i*.19,3.4-i*.347,2.26,.19,.35,A)
  for i in range(4):
   m.origin(x,z,i*90)
   m.box(0,4.25,1.88,4.27,.46,.44,k)
   for a in series(13,.33):m.box(a,4.56,1.94,.132,.296,.49,cedar)
   if i:
    m.box(0,1.42,1.88,3.76,.116,.159,k)
    for a in series(13,.27):m.box(a,1.05,1.88,.069,.746,.077,k)
  m.origin(x,z)
  # Raised corners on concentric square tile courses.
  for j in range(10):
   size=6.75-.655*j;h=4.76+.067*j+.013*j*j
   m.box(0,h,0,size,.173+.021*j,size,'4e616c',bevel=.075)
  for i in range(4):
   m.origin(x,z,i*90)
   for t in (-1,1):
    for j in range(4):
     u=j*.844;v=u+.844
     m.beam((t*u,4.79+.64*(u/3.376)**3,3.32),(t*v,4.79+.64*(v/3.376)**3,3.32),.257,'475361',.238)
   for u in series(23,.291):
    m.tube((u,4.818+.64*(abs(u)/3.376)**3,3.39),(.65*u,5.25,2.17),.061,'697481',8)
    m.tube((.65*u,5.25,2.17),(.037*u,6.54,.14),.061,'697481',8)
   if i:
    m.box(0,1.062,1.69,3.69,.101,.49,'955338')
    for u in series(17,.211):m.beam((u,1.098,1.83),(u,1.71,1.968),.05,'82472e')
    m.box(0,1.71,1.968,3.75,.062,.075,'82472e')
  m.origin(x,z)
  if x==83:
   from heritage12 import pavilion
   pavilion(m)
  m.cyl(0,6.46,0,.256,.464,shade,12,.14)
 m=Mesh(1,'26 躬行桥');m.origin(107,14)
 m.box(0,.071,0,6.15,.102,19,'599395')
 for s in (-1,1):
  m.box(3.24*s,.184,0,.42,.32,19.66,A);m.box(0,.166,9.67*s,6.91,.35,.39,A)
 from heritage12 import water
 water(m)
 m=Mesh(1,'27 日晷与奋进石')
 m.add('sphere(1) | scale(1.43,1.12,.94)',94,.72,1.2,W)
 m.tube((94,1.501,.55),(94,1.981,1.2),1.23,'d3cbb9',36)
 # Align the rings, dial strokes and gnomon to the same inclined plane.
 m.tube((94,1.981,1.2),(94,2.84,2.363),.036,gold)
 for r in (.284,.36,.854,1.129):m.add('torus('+num(r)+',.012,segs=48) | rot(53.555,0,0)',94,1.989,1.211,shade)
 for j in range(24):
  a=j*tau/24
  def dial(r):return (94+r*cos(a),1.995+.804*r*sin(a),1.218-.594*r*sin(a))
  m.tube(dial(.413 if j%2==0 else .909),dial(1.082),.014,shade,6)
 m.add('extrude2d([(-1.18,.06),(-1.61,.83),(-1.72,1.41),(-1.54,1.77),(-1.18,2.07),(-.64,2.14),(-.51,2.56),(-.27,2.65),(.89,1.96),(1.55,1.34),(1.73,.92),(1.69,.08)],-.72,.62) | rot(90,0,0)',72,0,1.78,'677055')
 from lettering import stone_title;stone_title(m)
 for t in (-1,1):
  for a in series(21,.269,72):m.box(a,.286,1.78+t*1.95,.062,.46,.062,W)
  for h in (.17,.393):m.box(72,h,1.78+t*1.95,5.45,.048,.039,W)
 m=Mesh(1,'35 乒乓球场')
 m.box(106,.086,-26.5,44,.128,7.6,'739881')
 for x in series(11,4,106):m.box(x,.155,-26.5,.064,.01,7.57,T)
 for x in series(10,4,106):
  m.origin(x,-26.5,90);m.box(0,.92,0,2.74,.071,1.525,'3b61a2');m.box(0,1.034,0,.017,.166,1.7,'913b3a')
  for z in [-.731,0,.731]:m.box(0,.959,z,2.73,.007,.021,T)
  for a in (-1,1):
   for b in (-1,1):m.beam((a*.81,.865,b*.58),(a*1.09,.15,b*.58),.079,'993b32')
def bridge():
 m=Mesh(1,'24 柳叶大道天桥/钢梁')
 m.box(0,5.58,0,5.6,1.02,47.6,al);m.box(0,6.095,0,4.07,.01,47.6,'ce683e')
 for s in [-1,1]:
  m.box(2.42*s,6.101,0,.758,.021,47.6,'aeafb0')
  m.tube((s*2.049,7.356,-21.675),(s*2.049,7.356,21.675),.049,S,16)
  for z in series(27,1.66692308):m.box(s*2.057,6.72,z,.057,1.26,.062,S)
  for z in series(26,1.66692308):m.box(s*2.05,6.733,z,.019,1.096,1.604,clear)
  z=s*23.8
  for u in [-1.45,1.45]:
   m.cyl(u,.1,z,.657,5.14,W,24);m.cyl(u,4.65,z,.72,.45,'b9b4ac',24,.93)
  m.box(0,5.54,z,5.6,1.1,4.7,al);m.box(0,6.103,z,5.61,.014,4.68,'ce683e')
  m.tube((-2.8,7.356,z+2.31*s),(2.8,7.356,z+2.31*s),.049,S,12)
  for x in series(5,1.4):m.box(x,6.72,z+2.31*s,.052,1.246,.056,S)
 m=Mesh(1,'24 柳叶大道天桥/弧顶')
 def ht(z):return 9.678+.413*cos(z*tau/6.8)
 for s in (-1,1):
  x=s*2.463
  for i,z in enumerate(series(15,3.4)):
   a=ht(z)-.16
   m.box(x,(a+6.08)/2,z,.35,a-6.08,.293,T)
   if i<14:m.beam((x,a-.04 if i%2==0 else 6.11,z),(x,6.11 if i%2==0 else ht(z+3.4)-.2,z+3.4),.242,T,.3)
 for i in range(140):
  a=-23.8+i*.34;b=a+.34;u=ht(a);v=ht(b)
  m.beam((0,u,a),(0,v,b),5.24,'6299c1',.12)
  for s in (-1,1):m.beam((s*2.53,u-.193,a),(s*2.53,v-.193,b),.28,T,.36)
  if i%5==0:m.box(0,u-.112,a,5.15,.174,.136,T)
 for sign in [-1,1]:
  for s in [-1,1]:
   m=Mesh(1,'24 柳叶大道天桥/梯道');m.origin(0,23.8*sign,90*s)
   dy=(6.106-.16)/2
   for j in range(2):
    y=6.106-dy*j;a=2.8+j*7.64;b=a+5.44
    for i in range(18):m.box(0,y-(i+1)*dy/18-.12,a+(i+.5)*5.44/18,3.8,.24,5.44/18,'c77148')
    m.box(0,y-dy-.243,b+1.1,3.81,.486,2.2,'c77148')
    m.beam((0,y-.39,a),(0,y-dy-.39,b),3.81,T,.39)
    m.beam((0,y+3.14,a),(0,y+3.14-dy,b),4.01,'6198be',.14)
    m.box(0,y+3.14-dy,b+1.1,4.01,.14,2.2,'6198be')
    if not j:m.cyl(0,.11,b+1.1,.56,y-dy-.56,T,18)
    for x in [-1.81,1.81]:
     for o in [0,.5,1]:m.box(x,y+1.47-dy*o,a+o*5.44,.11,3.29,.124,T)
     for h in [.18,1.16,3.12]:
      m.beam((x,y+h,a),(x,y+h-dy,b),.11,T)
      m.box(x,y+h-dy,b+1.1,.111,.109,2.2,T)
def assemble():
 insert('本部',mainblock,0,50)
 for j in range(WING_LEVELS):sides(j)
 insert('03 餐英厅',dining,27,-58,-90)
 schools();east();gate();ground();athletics();garden()
 insert('市政',bridge,54,155.6)
if __name__=='__main__':
 bridge();write('Bridge',parts);parts.clear()
 assemble();write('Campus',parts)
