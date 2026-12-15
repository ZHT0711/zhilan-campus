from pipe_source import *
def glazing_panel(m,x,low,high,z,w,n=3,frame=black,top=.4,glassmat=clear):
 h=high-low;y=(low+high)/2
 edge=.052
 pitch=(w-edge)/n
 for a in series(n+1,pitch,x):m.box(a,y,z,edge,h,.095,frame)
 for a in series(n,pitch,x):
  for h1 in [low+.0295,high-.0295,high-top]:m.box(a,h1,z,pitch-edge,.059,.095,frame)
  for u,v in [(low+.059,high-top-.0295),(high-top+.0295,high-.059)]:
   if v>u:m.box(a,(u+v)/2,z,pitch-edge,v-u,.014,glassmat)
def ceiling_lamp(m,x,y,z,w=1.16):
 m.box(x,y,z,w+.09,.069,.18,al);m.box(x,y-.0535,z,w,.038,.13,brite)
def banner(m,x,y,z,left,right):
 m.box(x,y,z,.353,.91,.02,'f4f3e7')
 for i in [-1,1]:m.front(x,y+.42*i,z+.013,.35,.065,'265486')
 for shift,txt in [(-.072,left),(.072,right)]:m.label(x+shift,y+.05,z+.016,.087,.54,txt,'212927',True,'kai',False)
 m.front(x,y-.298,z+.015,.265,.044,'5c927e')
def wall_with_windows(m,lower,upper,z,total,windows,k,depth=.21):
 # Sorted tuples of center, width, bottom, top. Actual openings in the wall.
 left=-total/2
 for x,w,lo,hi in windows:
  a=x-w/2;b=x+w/2
  assert a>=left-1e-5
  if a>left:m.box((a+left)/2,(upper+lower)/2,z,a-left,upper-lower,depth,k)
  if lo>lower:m.box(x,(lo+lower)/2,z,w,lo-lower,depth,k)
  if hi<upper:m.box(x,(hi+upper)/2,z,w,upper-hi,depth,k)
  left=b
 if left<total/2:m.box((left+total/2)/2,(upper+lower)/2,z,total/2-left,upper-lower,depth,k)
def table_mesh():
 m=Mesh(name='连体餐桌 · 台面、斜撑和双长凳')
 m.box(0,.78,0,1.8,.064,.742,steel,bevel=.027);m.box(0,.724,0,1.715,.048,.665,'737779')
 for s in (-1,1):
  m.box(0,.442,s*.628,1.59,.055,.264,steel,bevel=.035)
  m.box(0,.3845,s*.628,1.46,.06,.137,'838588')
  for x in [-.577,.577]:
   # Leg profile is trimmed at the shoe, stretcher and underside of the top.
   def spine(y):return .512-(y-.072)*.327/.628
   for lo,hi in [(.072,.2775),(.3545,.7)]:
    contour=[(-s*(spine(y)+v),y) for y,v in [(lo,-.043),(lo,.043),(hi,.043),(hi,-.043)]]
    m.add('extrude2d('+pts(contour)+',-.0335,.0335) | rot(90,0,90)',x,0,0,'858889')
   m.box(x,.316,s*.49,.067,.077,.422,'888e8b')
   m.box(x,.036,s*.512,.085,.072,.115,'333632')
 return m.end()
def doors(m,x,z,width,sign=1):
 # Two independent glazed leaves, side lights and a fixed transom.
 leaf=1.02;side=(width-2*leaf)/2;edge=.061
 for u in (-1,1):
  glazing_panel(m,x+u*(leaf+side/2),.202,3.84,z,side,1,black,1.1,'42606b')
  cx=x+u*leaf/2
  for q in (-1,1):m.box(cx+q*(leaf-edge)/2,1.471,z,edge,2.538,.081,black)
  for y in (.262,2.68):m.box(cx,y,z,leaf-2*edge,.12,.081,black)
  m.box(cx,1.471,z,leaf-2*edge,2.298,.024,'48636e')
  m.box(cx,1.125,z+sign*.019,leaf-2*edge,.059,.014,'4d79a5')
  m.box(x+u*.151,1.281,z+sign*.12,.038,.662,.035,S)
  for y in (.98,1.58):m.box(x+u*.151,y,z+sign*.066,.033,.028,.108,S)
 for u in series(2,leaf,x):m.box(u,3.256,z,leaf-.056,1.032,.048,'455862')
 for u in series(3,leaf,x):m.box(u,3.256,z,.056,1.032,.08,black)
 m.box(x,3.806,z,2*leaf,.068,.08,black)

def dining():


 p=True
 m=Mesh(p,'楼上/女儿墙与屋面')
 m.box(0,10.19,0,26.4,.51,39.28,W)
 m.box(0,10.47,0,25.9,.05,38.8,'a0a398')
 for side in (-1,1):
  m.box(13.07*side,10.725,0,.22,.56,39.24,W)
  m.box(0,10.725,19.51*side,25.92,.56,.22,W)
 m.add('box(26,35.64,.29) | cut(box(3.39,5.36,1),at=(7.965,14.85,0))',0,5.06,-1.72,T)
 m=Mesh(p,'首层/后部折梯')
 m.box(7.965,2.61,-18.48,3.39,.18,1.52,tread)
 for side in (-1,1):
  x=7.965+side*.85
  for i in range(15):
   y=.203+((i+1) if side<0 else (30-i))*5.002/30
   z=-13.97-i*.25
   m.box(x,y-.1,z,1.66,.2,.25,tread)
   m.box(x,y-.013,z+.125,1.66,.026,.012,F)
   if not i%2:m.cyl(x-.78*side,y,z,.022,.94,S,10)
  for a in (.29,.57,.91):
   h0,h1=(.37,2.704) if side<0 else (5.205,2.87)
   m.tube((x-.78*side,h0+a,-13.97),(x-.78*side,h1+a,-17.47),.033,S)
 m.box(9.72,2.56,-16.5,.1,4.71,5.43,ter)
 m=Mesh(p,'楼上/侧窗和后窗')
 for side in (-1,1):
  m.origin(12.87*side,-1.72,90*side)
  upper=[(x,3.18,6.15,8.7) for x in series(8,4.15)]
  wall_with_windows(m,5.205,9.935,0,35.64,upper,W,.25)
  for x,w,b,t in upper:glazing_panel(m,x,b,t,0,w,4,black,.55,glass)
 m.origin(0,0)
 rear=[(x,3,6.28,8.85) for x in series(6,4.12)]
 wall_with_windows(m,5.205,9.935,-19.405,25.49,rear,W,.25)
 for x,w,b,t in rear:glazing_panel(m,x,b,t,-19.405,w,4,black,.55,glass)
 m=Mesh(p,'楼上/前窗与挑台')
 front=[(a,3.32,6.57,8.59) for a in series(5,3.78)]
 wall_with_windows(m,5.205,9.935,15.98,25.49,front,W,.25)
 for x,w,b,t in front:glazing_panel(m,x,b,t,16,w,4,black,.51,glass)
 for s in (-1,1):
  m.box(s*11.09,5.06,17.83,3.76,.29,3.46,W)
  for x in (9.32,12.86):m.box(s*x,7.57,17.75,.22,4.73,3.29,W)
  m.origin(s*11.09,19.45)
  panes=[(u,.0+1.54,5.865,8.945) for u in (-.928,.928)]
  wall_with_windows(m,5.205,9.935,0,3.76,panes,W,.2)
  for x,w,b,t in panes:
   m.box(x,7.405,0,w,.26,.2,W)
   for j in range(2):glazing_panel(m,x,b+1.67*j,b+1.67*j+1.41,.015,w,2,black,.38,glass)
  m.origin(0,0)
 for x in series(7,2.86):m.box(x,9.70,17.67,.19,.47,3.69,W)
 m.box(0,5.13,18.34,18.42,.36,4.48,W)

 m.box(0,5.72,20.46,18.85,1.29,.25,W)
 for y,h in [(5.83,.25),(5.55,.095)]:m.box(0,y,20.602,18.85,h,.034,'537bb7')
 for a in (-9.29,9.29):
  m.box(a,5.72,19.94,.25,1.29,.79,W)
  for y,h in [(5.83,.25),(5.55,.095)]: m.box(a+copysign(.14,a),y,19.94,.03,h,.79,'537bb7')
 m.box(0,10.19,19.689,18.76,1.48,.094,W);from lettering import nameplate;nameplate(m,'餐英厅',0,10.22,19.737,6.55,1.16)
 m=Mesh(p,'楼上/压顶与排水')
 for sign in (-1,1):
  m.box(sign*13.07,11.04,0,.287,.07,39.3,'c4c8c6')
  m.box(0,11.04,sign*19.51,25.853,.07,.276,'c4c8c6')
  for a in (-16.24,1.78,14.84):
   m.cyl(sign*13.139,.214,a,.069,9.721,'c9ceca',14)
   for h in (1.39,4.89,8.99):m.box(sign*13.035,h,a,.08,.079,.101,al)
  for a in series(8,4.15,-1.72):m.box(sign*13.084,6.105,a,.178,.09,3.29,'d4d4cc')
 for a in series(6,4.12):m.box(a,6.235,-19.619,3.12,.09,.178,'d4d4cc')
 for a in series(5,3.78):m.box(a,6.525,16.19,3.45,.09,.17,'d5d5ce')
 m.box(0,6.402,20.46,18.85,.074,.29,'cecdc7')
 for a in series(7,2.86):m.box(a,9.422,17.848,.203,.086,3.48,'dddcd4')
 # Front face tile courses on either side of the traced gold lettering.
 for a in series(157,.119):m.box(a,10.19,19.7363,.004,1.478,.0006,'bebfb9')
 for h in series(12,.119,10.19):m.box(0,h,19.7368,18.75,.004,.0004,'bebfb9')
 for h in (5.183,5.30,5.417,5.67,6.046,6.163,6.28):m.box(0,h,20.586,18.84,.007,.002,'b5b8b8')
 m=Mesh(p,'首层/地坪')
 m.box(0,.122,-1.72,26,.16,35.64,jade)
 m.box(0,.122,18.565,26.36,.16,4.93,'e0dcd2')
 for x in series(24,1.08):m.box(x,.2025,-1.72,.006,.001,35.64,'6f8379')
 for z in series(32,1.08,-1.72):m.box(0,.2035,z,26,.001,.006,'6f8379')
 m=Mesh(p,'首层/门廊')
 for x in [-11.76,-7.41,-.26,5.31,10.65]:
  m.box(x,2.552,19.38,.52,4.30,.53,'803324')
  for a in [-1,1]:m.box(x+a*.229,2.552,19.657,.024,4.30,.024,'b66c46')
  m.box(x,.302,19.38,.59,.2,.59,'904934')
  m.box(x,4.9085,19.38,.36,.413,.36,'5b2c23')
  m.box(x,4.76,17.6525,.29,.31,3.095,T)
 for x in series(6,3.47):
  m.cyl(x,4.62,17.81,.019,.31,F,7);m.cyl(x,4.57,17.81,.15,.077,al,14);m.cyl(x,4.56,17.81,.127,.023,brite,14)
 m.end()
 m=Mesh(p,'入口实墙、双扇门与洗手台')
 specs=[(-10,3.56,1.17,3.31),(-4.87,2.71,.202,3.05),(.23,2.75,.202,3.05),(4.74,2.49,1.18,3.03),(9.61,3.22,1.17,3.51)]
 wall_with_windows(m,.202,4.915,15.98,26,specs,W,.25)
 for x,w,lo,hi in specs:
  if lo>.3:glazing_panel(m,x,lo,hi,16.04,w,4)
  else:
   m.box(x,2.74,16.05,w,.63,.085,black)
   for a in [-1,1]:
    m.box(x+a*w/2,1.41,16.06,.11,2.46,.145,black)
    m.box(x+a*(w*.5-.223),1.35,16.04,.388,2.27,.043,glass)
    m.box(x+a*(w*.5-.412),1.35,16.06,.056,2.28,.064,black)
    m.box(x+a*w*.25,2.74,16.11,.327,.32,.051,'63776f')
   for u in [-1,1]:
    width=(w-.88)/2;ax=x+u*width/2
    m.box(ax,1.314,16.04,width-.007,2.224,.066,'293839')
    for edge in (-1,1):m.box(ax+edge*(width/2-.038),1.314,16.094,.069,2.224,.042,black)
    m.box(ax,1.32,16.077,width-.153,.054,.008,'355787')
    m.box(x+u*.145,1.21,16.164,.029,.554,.03,S)
    for y in (.95,1.47):m.box(x+u*.145,y,16.111,.028,.03,.076,S)
   for u in [-1,1]:m.box(x+u*(w*.5-.223),1.32,16.07,.39,.042,.036,'38587a')
 m.label(-2.05,3.831,16.142,11.85,.827,'厉行节约 反对浪费','a52a29',False,'hei')
 for x in [-7.26,-2.38,2.47,6.92]:
  m.box(x,2.22,16.16,.693,1.03,.034,'e2eae7')
  m.front(x,2.63,16.182,.62,.116,'54798e')
  for y in series(6,.097,2.21):m.front(x,y,16.186,.507,.018,'77888e')
 for a in [-8.56,3.12,12.19]:m.cyl(a,.21,16.31,.075,4.69,'cecec5',10)
 m.box(7.48,.973,16.68,8.16,.234,.905,ter);m.box(7.48,1.09,16.68,7.96,.025,.64,'838380')
 for z in [16.274,17.08]:m.box(7.48,1.19,z,8.16,.21,.082,T)
 for a in series(9,.899,7.48):
  m.cyl(a,1.24,16.29,.023,.235,S,7);m.box(a,1.465,16.45,.041,.046,.34,S);m.cyl(a,1.38,16.6,.022,.104,S,7)
 for a in series(7,1.31,7.48):m.box(a,.557,16.67,.146,.712,.66,ter)
 m.end()
 m=Mesh(p,'首层/侧窗与后墙')
 for s in [-1,1]:
  m.origin(s*12.87,-1.72,s*90)
  open_bays=(1,3,5,7) if s<0 else (0,2,4,6)
  windows=[(a,3.18,.202 if i in open_bays else 1.07,3.84 if i in open_bays else 3.89) for i,a in enumerate(series(8,4.15))]
  wall_with_windows(m,.202,4.915,0,35.63,windows,W,.248)
  for a,w,lo,hi in windows:
   if lo<.3:doors(m,a,0,w)
   else:glazing_panel(m,a,lo,hi,0,w,4,black,.64)
 m.origin(0,0)
 windows=[(-9.3,3.56,1.02,3.84),(-4.79,3.55,1.02,3.84),(0,4.78,.202,3.84),(4.79,3.55,1.02,3.84)]
 wall_with_windows(m,.202,4.915,-19.405,26,windows,W,.25)
 for a,w,lo,hi in windows:
  if lo<.3:doors(m,a,-19.42,w,-1)
  else:glazing_panel(m,a,lo,hi,-19.42,w,5,black,.66)
 m=Mesh(p,'首层/柱网与文明标牌')
 for x in (-7.88,-1.95,4.36):
  for j,z in enumerate(series(6,5.33,-2)):
   m.box(x,3.239,z,.49,2.438,.5,'efefed')
   m.box(x,1.111,z,.524,1.818,.53,ter)
   for a in series(5,.303,1.111):m.box(x,a,z,.527,.004,.533,'aca89e')
   banner(m,x,2.51,z+.262,*[('井然有序','文明礼貌'),('我做表率','自觉排队'),('反对浪费','厉行节约')][j%3])
   m.box(x,3.22,z+.3,.317,.194,.121,shade)
   m.front(x,3.22,z+.369,.263,.148,'9caaa9')
 m=Mesh(p,"首层/梁架与管线")
 for z in series(6,5.33,-2):
  if z<-13:m.origin(-3.35,0)
  w=18.92 if z<-13 else 25.62
  m.box(0,4.6865,z,w-.15,.457,.35,T)
  m.box(-1.74 if z>-13 else 0,4.145,z-.689,w-4.09 if z>-13 else w-.52,.287,.649,'343839')
  for x in series(7 if z<-13 else 8,2.68,0 if z<-13 else -1.74):
   m.add("box(.05,.666,.314) | cut(box(.09,.649,.287))",x,4.145,z-.689,"606466");m.cyl(x,4.302,z-.689,.018,.613,shade,6)
  m.origin(0,0)
  for x in series(5,4.38):
   ceiling_lamp(m,x,4.46,z+2.04)
   for u in (-.46,.46):m.cyl(x+u,4.49,z+2.04,.009,.425,al,6)
 for x in [-5.37,1.41,6.96]:
  for a in [-.106,.106]:m.tube((x+a,3.866,-13.72 if x>6 else -19.13),(x+a,3.866,15.78),.064,'323337',9)
  for z in series(10,3.45,-1.79)[2 if x>6 else 0:]:m.box(x,3.814,z,.47,.059,.05,al);m.box(x,4.326,z,.038,.95,.04,S)
 m.end()
 m=Mesh(p,'取餐窗 · 铝合金窗扇、台面和标牌')
 from dining_photo_details import PHOTO_WINDOWS,photo_window_displays,photo_window_sign
 m.origin(9.23,-1.84,-90)
 photo_anchors={}
 m.box(2.02,2.33,-.41,27.32,4.256,.78,ter)
 for x in series(4,5.33,-.16):m.box(x,4.6865,-.41,4.98,.457,.78,ter)
 m.box(-9.985,4.6865,-.41,3.31,.457,.78,ter)
 m.box(13.6675,4.6865,-.41,3.985,.457,.78,ter)
 for i,x in enumerate(series(5,5.05,1.15)):
  m.box(x,2.716,.02,4.88,2.47,.18,F);m.box(x,2.06,.125,4.83,1.93,.066,'423f39')
  m.box(x,1.097,.32,4.91,.116,.86,steel)
  m.box(x,.622,.365,4.87,.834,.586,ter)
  for j,u in enumerate(series(5,.96,x)):
   m.box(u,2.58,.18,.94,1.08,.062,'99a69e')
   m.box(u,2.57,.221,.026,1.19,.056,black)
   number=i*5+j+1
   if number in PHOTO_WINDOWS:
    photo_anchors[number]=u
    photo_window_sign(m,u,number)
   else:
    m.box(u,2.32,.264,.86,.176,.038,'b45a41')
    m.label(u,2.32,.29,.73,.115,'文明用餐','fff7dd',False,'kai',False)
    m.tube((u,2.707,.217),(u,2.707,.273),.19,'ae503b',16)
    m.label(u,2.713,.28,.255,.21,str(number).zfill(2),'fff9df',False,'latin',False)
   m.box(u,1.318,.459,.078,.331,.083,F);m.box(u,1.519,.453,.364,.221,.157,black);m.front(u,1.527,.536,.287,.149,'41908f')
 photo_window_displays(m,photo_anchors)
 m.end()
 tablet=table_mesh()
 for z in series(6,5.33,-2):
  for zz in (z-1.29,z+1.29):
   for x in [-10.67,-8.78,-6.89,-5.,-2.85,-.96,1.73,3.62,5.51]:
    if x==-10.67 and any(abs(zz-(-1.72+series(8,4.15)[i]))<1.95 for i in (1,3,5,7)):continue
    group('不锈钢餐桌',x,zz,parent=p,y=.203,mi=tablet)
 m=Mesh(p,'门厅指示牌')
 m.box(0,4.13,-19.21,1.56,.496,.066,'216e52');m.label(0,4.16,-19.161,1.04,.213,'安全出口','f9fff4',False,'hei',False)
 m.label(0,3.983,-19.16,.43,.078,'EXIT','f9fff4',False,'latin',False)
 m.end()
 from dining14 import apply14
 apply14()

if __name__=='__main__':
 dining()
 from dining14 import export14
 export14(list(parts))
