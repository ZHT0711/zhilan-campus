"""乘云楼：check_10/11 实景细化，位置沿用 wings_source.east。
平面 X 东、Z 南，Y 高；西塔正面 origin(...,-90)，法线朝西。
尺寸为影像估算；仅 chengyun() 添加本楼 parts，供整校替换 east()。
"""
from campus_source import *

PREFIX = '04 乘云楼'
FLOORS, FH, HEIGHT = 6, 3.48, 20.88
# P10/P11 支持柱身凹槽；尺寸沿用基线，以下为局部细化参数，非测绘值。
FLUTE_COUNT, FLUTE_RADIUS = 18, .018
FLUTE_LOW, FLUTE_HIGH, FLUTE_INSET = .88, 4.96, .005

def _mesh(name, x, z, angle=0):
 m = Mesh(1, PREFIX+'/'+name)
 m.origin(x,z,angle)
 return m

def _roof(m,w,d,h,x=0,z=0):
 # 栏墙上下横带和短柱之间留真实空隙，不以整片女儿墙封死。
 m.box(x,h+.07,z,w,.14,d,'b8b9b3')
 for s in (-1,1):
  for y,hh in ((h+.23,.2),(h+1.01,.15)):
   m.box(x,y,z+s*(d-.16)/2,w,hh,.16,W)
   m.box(x+s*(w-.16)/2,y,z,.16,hh,d-.32,W)
  for a in series(max(2,round(w/2.8))+1,(w-.16)/max(2,round(w/2.8)),x):
   m.box(a,h+.62,z+s*(d-.16)/2,.15,.64,.16,W)
  # 四角由长边端柱承担；短边端柱与其重叠 75 mm，故不重复生成。
  for a in series(max(2,round((d-.32)/2.8))+1,(d-.32)/max(2,round((d-.32)/2.8)),z)[1:-1]:
   m.box(x+s*(w-.16)/2,h+.62,a,.16,.64,.15,W)
  m.box(x,h+.12,z+s*(d-.16)/2,w,.08,.16,B)

def _window(m,x,y,z,w,h,n=3):
 pane(m,x,y,z,w,h,n,'526c73',False)
 for s in (-1,1):
  m.box(x+s*w/2,y,z+.072,.065,h+.1,.064,W)
  m.box(x,y+s*h/2,z+.072,w+.1,.065,.064,W)
 for a in series(n-1,w/n,x):m.box(a,y,z+.074,.049,h,.048,S)
 m.box(x,y+.12*h,z+.074,w,.05,.048,S)
 # 下部可开启的小窗格。
 for a in series(n,w/n,x):m.box(a,y-.28*h,z+.075,w/n-.035,.038,.047,S)

def _wing(name,x,z,w,d,angle,opened=True):
 m=_mesh(name,x,z,angle)
 corridor=1.89 if opened else 0
 m.box(0,HEIGHT/2,-corridor/2,w,HEIGHT,d-corridor,W)
 n=max(2,round((w-.74)/3.72));pitch=(w-.74)/n
 for j in range(FLOORS):
  y=j*FH
  if opened:
   m.name=PREFIX+'/'+name+'/敞廊'
   m.box(0,y+.09,(d-corridor)/2,w,.18,corridor,'d2cec2')
   m.box(0,y+FH-.13,d/2-.23,w,.26,.38,W)
   for a in series(n+1,pitch):m.box(a,y+FH/2,d/2-.23,.3,FH,.38,W)
   if j:
    m.box(0,y+.47,d/2-.23,w-.35,.78,.17,W)
    for dy in (.9,1.13):m.box(0,y+dy,d/2-.24,w-.35,.042,.048,S)
    for a in series(n*3,pitch/3):m.box(a,y+1.015,d/2-.24,.032,.23,.046,S)
   if j:
    for i,a in enumerate(series(n,pitch)):
     if i%3==1 or (name=="南翼" and x-a+pitch*.354+.3>=124.5):continue
     u=a-pitch*.354
     m.box(u,y+.946,d/2-.113,.48,.172,.233,'8d7052')
     for k in range(7):
      dx=(k%3-1)*.108
      m.add('sphere(1) | scale(.106,.081,.151)',u+dx,y+1.04-.087*k,d/2+.038+(.05 if k%2 else 0),'547239' if k%2 else '738d4a',k*31)
   for a in series(n,pitch):
    _window(m,a+.32,y+2.05,d/2-corridor+.04,pitch*.56,1.72,3)
    m.box(a-pitch*.34,y+1.23,d/2-corridor+.04,.83,2.26,.075,'465452')
    m.box(a-pitch*.34,y+1.28,d/2-corridor+.09,.035,2.14,.025,S)
  else:
   m.name=PREFIX+'/'+name+'/窗格与竖肋'
   for i,a in enumerate(series(9,3.64,-5.52)):
    small=i%2==1
    for sign in (-1,1):
     u=a+sign*(.61 if small else .778)
     _window(m,u,y+(2.16 if small else 1.93),d/2+.037,.54 if small else 1.29,1.19 if small else 2.04,1 if small else 2)
     if not small and j in (2,4,5) and (i+sign+j)%3!=0:
      v=y+.57
      m.box(u,v,7.758,.872,.58,.372,'d6d6cc')
      m.add('cyl(.229,.025,segs=20) | rot(90,0,0)',u-.106,v,7.957,shade)
      for dy in series(7,.055):m.box(u-.106,v+dy,7.979,.41,.017,.018,al)
      for t in (-1,1):
       m.box(u+t*.31,v-.312,7.748,.049,.044,.496,S)
       m.beam((u+t*.31,v-.59,7.52),(u+t*.31,v-.334,7.941),.038,S)
    if not j and not small:
     for t in (-1,1):m.box(a+t*1.658,HEIGHT/2,d/2+.13,.18,HEIGHT,.26,W)
   m.box(-5.5,y+.17,d/2+.015,w-11,.095,.03,B)
  # 外侧窗格也独立建模，朝向反转，不能藏在墙里。
  old=m.o;m.origin(x,z,angle+180)
  for a in series(n,pitch):_window(m,a,y+1.97,d/2+.055,pitch*.7,1.94,3)
  m.o=old
 m.name=PREFIX+'/'+name+'/屋顶开口'
 _roof(m,w,d,HEIGHT)

def _tower(north):
 z=67.5 if north else 108
 m=_mesh('北西塔' if north else '南西塔',91,z,-90)
 volumes=[(-4.5,6,6,24.36),(3,9,4.69,21.96)] if north else [(-3.6,4.8,6,24.72),(2.4,7.2,5.14,21.84)]
 for x,w,d,h in volumes:
  m.box(x,h/2,d/2,w,h,d,W)
  m.box(x,h-.95,d/2,w,.19,d,B)
  m.box(x,h+.025,d/2,w,.13,d,W)
  m.box(x,.48,d/2,w,.72,d,'aeb4ad')
  m.box(x,h-.95,d+.016,w,.19,.032,'638abc')
  # 低段的西塔屋面栏墙开口，高段保留实拍竖向塔头。
  if x>0:
   for hh in (.25,1.03):m.box(x,h+hh,d-.06,w,.16,.16,W)
   for a in series(4,(w-.16)/3,x):m.box(a,h+.64,d-.06,.16,.64,.16,W)
   m.box(x,h+.15,d-.05,w,.08,.18,B)
  else:
   m.box(x,h-2.19,d+.023,w,.11,.072,B)
 for j in range(7):_window(m,-2.66 if north else -4.56,1.96+j*3.46,6.06,1.21,2.09,2)
 side=_mesh(('北西塔' if north else '南西塔')+'/院侧窗',91,z,0 if north else 180)
 for j in range(6 if north else 7):
  _window(side,-3.39 if north else 4.31,1.96+3.46*j,7.54 if north else 6.04,1.54,2.05,2)
 for h in ([20.9] if north else [20.97,23.77]):side.box(-2.345 if north else 3,h,7.517 if north else 6.017,4.69 if north else 6,.147,.034,'638abc')
 if north:
  from lettering import nameplate;nameplate(m,'乘云楼',-5.15,17.6,6.04,1.1,6.7)
  for x,t,y in [(1.58,'学会生存',15.94),(4.52,'学会关心',12.87)]:m.label(x,y,4.72,1.52,7.49,t,'bd2219',True,'hei')
 else:
  from lettering import nameplate;nameplate(m,'乘云楼',-2.45,17.84,6.04,1.29,6.68)
  m.label(.53,12.62,5.18,1.43,13.71,'诚实勇敢活泼团结','c72018',True,'hei')
  for j in range(5):
   for x in [2.74,3.88,5.02]:
    m.box(x,4.7+3*j,5.18,.94,1.01,.048,B)
    m.front(x,4.7+3*j,5.209,.74,.81,W)
  star=[((1 if i%2==0 else .4)*sin(i*pi/5),(1 if i%2==0 else .4)*cos(i*pi/5)) for i in range(10)]
  m.add('extrude2d('+pts(star)+',0,.04) | rot(90,0,0)',3.82,18.48,5.18,'cf2822')
  m.add('extrude2d([(-.21,0),(-.86,.96),(-.47,1.49),(.02,1.71),(.01,1.35),(.61,1.76),(.54,1.18),(.94,1.29),(.54,.61),(.09,.4)],0,.05) | rot(90,0,0)',3.82,19.17,5.18,'cf2822')
  # check_10 的院内侧壁字；文字识读未定，不臆补不可辨字。
  side=_mesh('南西塔/侧壁字',91,z,180)
  side.label(1.65,13.15,6.035,1.05,10.5,'做一个有教养的人','bc2825',True,'hei')


def _column(m,x,z):
 m.cyl(x,.13,z,.56,.43,A,24)
 m.cyl(x,.56,z,.43,.14,stone,24)
 # 槽刀随柱身收分倾斜，做真实凹槽；不再用外贴条反转凹凸并穿插柱身。
 slope=(.302-.355)/4.5
 low_r=.355+(FLUTE_LOW-.7)*slope-FLUTE_INSET
 high_r=.355+(FLUTE_HIGH-.7)*slope-FLUTE_INSET
 mid_r=(low_r+high_r)/2
 dy=FLUTE_HIGH-FLUTE_LOW
 tilt=degrees(atan2(high_r-low_r,dy))
 length=hypot(dy,high_r-low_r)
 shaft='cone(.355,.302,4.5,segs=72)'
 for i in range(FLUTE_COUNT):
  a=2*pi*i/FLUTE_COUNT
  cutter='cyl('+num(FLUTE_RADIUS)+','+num(length)+',segs=12) | rot'+vec((0,tilt,degrees(a)))
  shaft+=' | cut('+cutter+',at='+vec((mid_r*cos(a),mid_r*sin(a),(FLUTE_LOW+FLUTE_HIGH)/2-2.95))+')'
 m.add(shaft,x,2.95,z,stone)
 for y,r,h in [(5.17,.39,.11),(5.28,.44,.12),(5.4,.49,.15)]:m.cyl(x,y,z,r,h,stone,24)
 m.box(x,5.61,z,1.04,.27,1.04,stone)
 m.box(x,5.82,z,1.2,.15,1.2,stone)
 # 四角卷涡、叶形冠饰：采用圆环和细长锥体，非贴图。
 for sx in (-1,1):
  for sz in (-1,1):
   m.add('torus(.115,.035) | rot(90,0,0)',x+sx*.37,5.63,z+sz*.52,stone)
   m.cyl(x+sx*.26,5.4,z+sz*.26,.11,.26,stone,8,.035)

def _cycad(m,x,z,scale=1):
 m.cyl(x,.14,z,.64*scale,.76*scale,S,24)
 m.cyl(x,.89*scale,z,.66*scale,.055,al,24)
 m.cyl(x,.92*scale,z,.54*scale,.025,'4a4432',24)
 m.cyl(x,.92*scale,z,.15*scale,1.13*scale,'6b5942',12,.21*scale)
 for i in range(12):
  a=2*pi*i/12
  def point(r,y):return (x+r*scale*cos(a),y*scale,z+r*scale*sin(a))
  a0,b,c=point(0,2.02),point(.75,2.46),point(1.48,1.87)
  m.tube(a0,b,.035*scale,'345f32',6);m.tube(b,c,.027*scale,'345f32',6)
  for j in range(1,9):
   t=j/9;r=1.45*t;y=2.04+.47*sin(pi*t)-.14*t
   p=point(r,y);length=.33*sin(pi*t)+.1
   for s in (-1,1):
    q=(p[0]+s*length*scale*cos(a+pi/2)-.14*scale*cos(a),p[1]-.09*scale,p[2]+s*length*scale*sin(a+pi/2)-.14*scale*sin(a))
    m.beam(p,q,.046*scale,'426e36',.025*scale)


def chengyun():
 _wing('南翼',113.25,108,44.5,12,180)
 _wing('东座',130,88.5,27,11,-90)
 _wing('北翼',113.25,67.5,44.5,15,0,False)
 _tower(False);_tower(True)
 m=_mesh('庭院/铺地和柱列',104.4,88.5,-90)
 m.box(.13,.085,0,26.74,.09,40.2,'d1c5ac')
 for x in (-10.4,-3.47,3.47,10.4):_column(m,x,5.4)
 # 院口保持敞开；花盆沿柱列及内院布置，不横封西侧入口。
 m.name=PREFIX+'/庭院/苏铁'
 for x,z in [(-10.4,8.2),(-3.47,8.2),(3.47,8.2),(10.4,8.2),(-11.2,-3),(11.2,-3)]:_cycad(m,x,z,1)
 m.name=PREFIX+'/庭院/圆池'
 m.cyl(0,.124,-6,5.87,.29,A,48)
 m.cyl(0,.415,-6,5.48,.042,'529292',48)
 for j in range(9):
  q=j*2.399;u=j*.53
  m.add('sphere(1) | scale(.32,.123,.082)',u*cos(q),.477,-6+u*sin(q),'e68b40' if j%2 else 'f1ddbb',j*37)

if __name__=='__main__':
 # 仅输出到本楼 QA；整校装配由调用方负责。
 parts.clear();chengyun()
 import os
 Path('qa_chengyun').mkdir(exist_ok=True)
 os.chdir('qa_chengyun')
 write('Chengyun',parts)
