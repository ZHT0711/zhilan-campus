from passage import *
import random
rng=random.Random(21)
base,roads,trees=json.loads(Path('layout.json').read_text(encoding='utf8'))
def insert(prefix,fn,x,z,ang=0,y=0,omit=()):
 off=len(parts);fn();tmp=parts[off:];del parts[off:]
 m=Mesh(True);m.origin(x,z,ang,y)
 for nm,e,k,(u,v,w),a in tmp:
  if nm in omit:continue
  m.name=prefix+'/'+nm;m.add(e,u,w,-v,k,a)
def pane(m,x,y,z,w,h,n=3,k='506673',detail=True):
 m.box(x,y,z,w,h,.068,k)
 m.box(x,y-h/2,z+.034,w+.091,.095,.204,al)
 if detail:
  for t in series(n-1,w/n,x):m.box(t,y,z+.04,.063,h,.039,S)
  m.box(x,y+.23*h,z+.04,w,.055,.04,S)
def terrace(m,w,d,y,x=0,z=0,k=G):
 m.box(x,y+.066,z,w,.132,d,k)
 for a in (-1,1):
  m.box(x,y+.354,z+a*(d-.17)/2,w,.64,.17,W)
  m.box(x+a*(w-.17)/2,y+.354,z,.17,.64,d-.34,W)
def shrub(m,x,y,z,r,k):
 m.add('sphere(1) | scale'+vec((r,r*.86,r*.8)),x,y,z,k)
from inner_stair import south

def stairwell(y,nxt,x):
    south(Mesh(True,'南楼/双跑楼梯'),y,nxt,x,ground=y==LEVELS[0],terminal=nxt==LEVELS[6])

def southhall(f):
 y,top=LEVELS[f:f+2];ceil=top-.22
 m=Mesh(1,'南楼/通行地面')
 if f==0:
  rect(m,-31,31,-5.61,7.51,y-.22,y,graphite)
 else:
  d=13.12 if f==1 else 11.34;z0=-5.61+d/2
  expr='box'+vec((62,d,.36 if f==1 else .22))+' | cut(box(3.36,5.59,1),at='+pts([(x,z0+2.515,0) for x in (-20.24,20.24)])+')'
  if f==1:expr+=' | cut(box(7,4.64,1),at=[(-28.03,-4.74,0),(28.03,-4.74,0)])'
  m.add(expr,0,y-(.18 if f==1 else .11),z0,terrazzo)
  for a in (2.748,5.26):m.box(0,y+.002,a,49.04 if f==1 else 61.36,.004,.208,'a68976')
  for x in series(41 if f==1 else 51,1.18):m.box(x,y+.001,4,.008,.002,2.29,shade)
 m=Mesh(1,'南楼/两侧通道')
 for s in (-1,1):
  # L7 reaches the south wings only. The lower six floors continue north.
  m.box(s*30.82,(y+ceil)/2,.047 if f>1 else -1.155,.28,ceil-y,11.309 if f>1 else 8.91,W)
  for l,r in [(22.08,25.64),(29.06,30.68)]:
   m.box(s*(l+r)/2,(y+ceil)/2,-5.498,r-l,ceil-y,.224,W)
  m.box(s*27.35,ceil-.21,-5.498,3.42,.42,.224,W)
  for a in (-3.49,.59,3.64):pathlamp(m,27.35*s,a,ceil,90)
  for z in series(6,1.22,-1.36):m.box(27.35*s,y+.001,z,3.24,.002,.012,shade)
  if f>1:
   m.box(24.431*s,(y+ceil)/2,-1.412,.229,ceil-y,7.949,T)
   horizontal_wall(m,22.08*s if s>0 else -24.32,24.32 if s>0 else -22.08,2.45,y,ceil,[(23.15*s-.49,23.15*s+.49)])
  if f<6:stairwell(y,top,s*20.24)
  else:
   m.box(s*20.24,(y+ceil)/2,-5.448,3.68,ceil-y,.238,W)
   for a in (18.49,21.99):m.box(s*a,(y+ceil)/2,-1.41,.18,ceil-y,7.84,W)
 if f==0:
  for a in (-1,1):
   if a<0:
    for l,r in ((-18.4,-6.24),(-4.84,-2.928)):m.box((l+r)/2,(ceil+y)/2,-1.526,r-l,ceil-y,8.041,W)
   else:m.box(a*10.664,(ceil+y)/2,-1.526,15.472,ceil-y,8.041,W)
   for x in (4.61,8.19,11.83,15.5):
    if a<0 and x==4.61:pane(m,-3.86,1.71,-5.59,1.56,1.88)
    else:pane(m,x*a,1.71,-5.59,2.82,1.88)
  return
 # Windows sit inside the openings. Interior transverse walls terminate behind the corridor.
 m=Mesh(1,'南楼/教室和门洞')
 for a,b in [(-18.4,-7.36),(-7.36,7.36),(7.36,18.4)]:
  if f==3 and a==7.36:continue
  count=round((b-a)/3.68)
  for i in range(count):
   x=a+3.68*i
   rect(m,x,x+.382,-5.61,-5.406,y,ceil,W)
   hpanel(m,x+.382,x+3.298,-5.508,y,ceil,4,False,False,-1)
   rect(m,x+3.298,x+3.68,-5.61,-5.406,y,ceil,W)
  rect(m,a,a+.154,-5.406,2.365,y,ceil,W)
  left=a
  # two open doorways on the long outside corridor
  for j in range(count):
   x=a+j*3.68
   if j in (0,count-1):
    horizontal_wall(m,x,x+1.51,2.469,y,ceil,[(x+.282,x+1.334)])
    hpanel(m,x+1.51,x+3.48,2.469,y,ceil,2)
   else:
    horizontal_wall(m,x,x+.503,2.469,y,ceil,[])
    hpanel(m,x+.503,x+3.48,2.469,y,ceil,3)
   rect(m,x+3.48,x+3.68,2.365,2.573,y,ceil,W)
  if b==7.36:rect(m,-.082,.082,-5.406,2.365,y,ceil,W)
 if f==3:
  n=len(parts);insert('南楼/推定教室',classroom,14.72,0,0,y,('教室/外栏','教室/地面'))
  parts[n:]=[p for p in parts[n:] if p[3][2]<y+3.33]
 for x in series(11,4.29):pathlamp(m,x,4,ceil)
BAYS=[(3.030,6.180,1),(8.664,11.771,-1),(12.456,15.558,1),(18.058,21.191,-1),(21.854,24.982,1)]
CORNICE,HEAD,BANNER_TOP,BANNER_BASE=25.76,3.04,25.65,7.99
def mainblock():
 bays=BAYS
 m=Mesh(1,'01 主楼/底层')
 for s in [-1,1]:

  for x in [3.11,7.64,12.17,16.7,21.23]:
   if s<0 and x in (7.64,12.17):continue
   m.box(s*x,1.62,5.81,.53,3.24,.68,graphite)
   m.box(s*x,1.64,6.168,.34,2.77,.062,cedar)
   if x<16.7 and s>0:
    a=s*(x+2.25);frame(m,a,1.59,2.536,4.07,2.64)
    if x in (7.64,21.23):pane(m,a,1.48,2.64,2.89,2.48)
    else:
     for v in (-1.17,0,1.17):frame(m,a+v,1.57,2.63,.88,1.68)

 insert('01 主楼/推定位置',gallery,-8.29,4.89)
 for f in range(7):southhall(f)
 m=Mesh(1,'01 主楼/教学层')
 for j in range(6):
  y=3.37+j*3.55
  m.box(0,y+(HEAD+3.55)/2,5.39,49.964,3.55-HEAD,.67,W)
  for s in [-1,1]:
   for l,r,side in bays:
    x=s*(l+r)/2;w=r-l;u=side*s
    if not j:continue
    rad=.51
    pts1=[(-w/2,.82),(-w/2,0),(w/2-rad,0)]+[(w/2-rad+rad*sin(i*pi/16),rad-rad*cos(i*pi/16)) for i in range(1,9)]+[(w/2,.82)]
    m.add('extrude2d('+pts([(a*u,b) for a,b in pts1])+',0,.238) | rot(90,0,0)',x,y,5.505,'89a6d3')
    poly=[(0,0),(-rad,0)]+[(-rad+rad*sin(i*pi/16),-rad+rad*cos(i*pi/16)) for i in range(1,9)]
    m.add('extrude2d('+pts([(a*u,b) for a,b in poly])+',0,.634) | rot(90,0,0)',x+u*w/2,y+HEAD,5.09,W)
    m.add('extrude2d('+pts([(a*u,-b) for a,b in poly])+',0,.256) | rot(90,0,0)',x+u*w/2,y,5.411,W)
    m.box(x,y+.819,5.53,w,.052,.284,'ced2cd')
    for h in (.86,1.06):m.box(x,y+h,5.65,w,.042,.044,S)
    for a in (-.44,0,.44):m.box(x+a*w,y+.936,5.65,.036,.265,.04,S)

  if j:
   for a,b in zip([(-2.11,5.61),(-1.49,6.19),(1.49,6.19)],[(-1.49,6.19),(1.49,6.19),(2.11,5.61)]):
    for dy,h,d,k in [(.45,1.27,.28,W),(1.228,.052,.061,S),(3.238,.624,.33,W)]:m.beam((a[0],y+dy,a[1]),(b[0],y+dy,b[1]),d,k,h)
    for q in (0,.5):m.tube((a[0]*(1-q)+b[0]*q,y+1.08,a[1]*(1-q)+b[1]*q),(a[0]*(1-q)+b[0]*q,y+1.22,a[1]*(1-q)+b[1]*q),.019,S)
   m.add('extrude2d([(-2.18,-5.46),(-1.52,-6.3),(1.52,-6.3),(2.18,-5.46)],-.21,0)',0,y,0,terrazzo)
 m=Mesh(1,'01 主楼/立面与屋顶')
 for s in [-1,1]:
  for l,r in [(2.11,bays[0][0])]+[(a[1],b[0]) for a,b in zip(bays,bays[1:])]+[(bays[-1][1],31)]:
   m.box(s*(l+r)/2,15.795,5.38,r-l,17.75,.69,W)
  m.cyl(26.22*s,6.46,5.81,.053,CORNICE-6.46,'77899a',12)
  for h in series(6,3.55,16.02):m.cyl(26.22*s,h,5.81,.072,.073,al,12)
  for x in (7.414,16.808):m.cyl(x*s,6.47,5.798,.048,1.6,shade,10)
  # End return windows flank the circulation line, clear of both bridge doors.
  for i in range(1,6):
   y=LEVELS[i+1]
   for x,w in ((25.31,1.4),(29.63,2.07)):
    m.box(x*s,y+1.56,2.57,w,3.12,.21,W)
    pane(m,x*s,y+1.84,2.71,w-.27,1.77,2)
  # Close the underside of each solid end pier over the open second-floor deck.
  m.box(27.991*s,6.665,5.39,6.018,.51,.67,W)
  for x in (6.58,11.93,16.02):
   m.box(x*s,5.125,2.59,.47,.89,.04,shade);m.front(x*s,5.125,2.613,.39,.8,ter)
   for j in range(5):m.front(x*s,5.255-j*.066,2.617,.29,.024,'8a8077')
 m.box(0,24.559,.06,62,.222,11.34,T)
 m.box(0,24.74,.03,61.96,.14,11.28,G)
 m.box(0,(24.67+CORNICE)/2,5.38,62,CORNICE-24.67,.69,W)
 m.box(0,25.205,-5.5115,62,1.07,.197,W)
 for sign in [-1,1]:m.box(30.898*sign,25.205,-.1895,.204,1.07,10.447,W)
 m.box(0,CORNICE-.024,5.39,62,.048,.76,al)
 m.add('extrude2d([(-2.11,-5.62),(-1.52,-6.34),(1.52,-6.34),(2.11,-5.62)],24.18,25.94)',0,0,0,W)
 for a in (-2.39,2.39):m.box(a,16.14,5.739,.061,19.21,.048,'89969c')
 m.box(0,3.89,7.45,49.05,1.15,.36,W);m.box(0,4.54,7.47,49.2,.08,.08,S)
 for x in series(41,1.2):m.cyl(x,4.36,7.47,.029,.2,S,6)
 for s in [-1,1]:
  m.origin(24.53*s,5.47,90*s)
  for j in range(10):
   h=3.37-.171*(j+1);m.box(0,h-.108,(j+.5)*.365,4.2,.216,.365,A)
  for x in (-2.04,2.04):
   m.beam((x,3.69,0),(x,1.98,3.65),.21,W,.88)
   m.beam((x,4.31,0),(x,2.6,3.65),.08,S,.08)
  m.box(0,1.475,4.95,4.21,.37,2.62,W)
  m.box(-2.04*s,2.061,4.225,.212,.831,1.15,W)
  for dy in (2.6,2.806):m.box(-2.04*s,dy,4.225,.062,.062,1.15,S)
  m.origin(s*32.56,5.47);m.box(0,1.48,0,6.52,.36,4.2,W)
  for j in range(10):m.box(0,1.555-.1528*(j+1),2.1+(j+.5)*.446,6.5,.21,.446,A)
  for a in (-3.2,3.2):m.beam((a,2,2.1),(a,.46,6.56),.22,W,.87)
  m.box(0,2.05,-2.04,6.48,.81,.23,W)
  for a in (-3.2,3.2):
   m.beam((a,2.66,2.1),(a,1.132,6.56),.071,S)
   for t in range(6):m.cyl(a,2.39-.3056*t,2.1+.892*t,.027,.275,S,8)
   if a*s>0:m.box(a,2.04,0,.197,.81,4.2,W)
  m.beam((0,1.34,2.1),(0,-.188,6.56),6.39,W,.296)
  m.box(2.09*s,.704,-1.12,.53,1.24,1.27,graphite)
  m.beam((s*.31,.22,-1.12),(s*2.08,1.34,-1.12),.58,W,.39)
  m.box(-s*2.63,2.01,2.025,1.19,.81,.17,W)
  m.box(-s*2.63,2.054,2.12,.49,.194,.022,'ad4d54')
  m.origin(s*24.53,5.47,s*90)
  m.beam((0,2.972,0),(0,1.262,3.65),4.147,W,.32)
  for t in (-2.04,2.04):
   for a in range(6):m.cyl(t,4-.342*a,.73*a,.024,.32,S,8)
   m.beam((t,4.516,0),(t,2.806,3.65),.058,S)
 m.origin(0,0);
 for a,b in [(-22.675,-13.02),(-3.55,22.675)]:m.box((a+b)/2,3.28,7.81,b-a,.25,.54,'afb0a4')
 for x in series(78,.55):
  if abs(x)>3.8:
   k=rng.choice(['547641','759044','537031'])
   if x< -13.4 or x> -3.2:shrub(m,x,3.54,7.94,.37,k)
 for s in (-1,1):
  for u in series(5,4.06,12.71):
   if -13.6<s*u< -3.2:continue
   m.add('sphere(1,segs=10) | scale(.56,.29,.406)',s*u,3.54,7.985,'476836')
   for j in (-1,0,1):m.add('sphere(1,segs=8) | scale(.078,.069,.236)',s*u+j*.156,3.26,8.099,'547441')
 m.cyl(0,3.39,8,.063,19.46,S)
 m.add('sphere(.096)',0,22.89,8,gold)
 # Solid folded flag with a gently curved free edge.
 def wave(a):return .08+.11*sin(a*pi*1.3)*min(1,a)
 for j in range(24):
  a=j*.097;b=a+.097
  m.beam((a,21.905-.042*a,8+wave(a)),(b,21.905-.042*b,8+wave(b)),.024,'ca2135',1.47)
 for a,h,r,theta in [(.365,22.24,.206,0),(.716,22.56,.072,.3),(.86,22.38,.072,.7),(.86,22.14,.072,.15),(.716,21.962,.072,.17)]:
  star=[(r*(1 if i%2==0 else .38)*sin(i*pi/5+theta),r*(1 if i%2==0 else .38)*cos(i*pi/5+theta)) for i in range(10)]
  m.add('extrude2d('+pts(star)+',0,.011) | rot(90,0,0)',a,h,8.038+wave(a),'ffd045')
 m=Mesh(1,'01 主楼/实拍学期条幅')
 m.box(0,3.99,8.156,7.04,1.02,.04,'bc2839');m.label(0,4,8.177,6.45,.72,'新学期 新起点 新收获','fff8eb',False,'hei')
 for x,w,txt in zip([-28.6,-16.805,-7.415,7.415,16.805,28.6],[3.11,2,2,2,2,3.11],['传沅澧正脉赋芷兰华章','精益求精赓续辉煌','精神抖擞育芷滋兰','精诚团结共担使命','精行俭德继往开来','携天地才情润湖湘气韵']):
  mid=(BANNER_TOP+BANNER_BASE)/2
  m.box(x,mid,5.812,w,BANNER_TOP-BANNER_BASE,.064,'ce657e');m.label(x,mid,5.845,w*.74,14.91,txt,'fff9ee',True,'hei')
if __name__=='__main__':
 mainblock();write('Main',parts)
