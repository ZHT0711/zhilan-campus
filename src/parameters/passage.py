"""Circulation layout in metres. Plan axes x east, z south. Vertical coordinate y.
All primitives, cuts and transforms are written to Sculta-Pipe.
"""
from teaching_source import *
from rear_stairs13 import rear_stair_level,rear_stair_lamp_x
LEVELS=[.132,3.37,6.92,10.47,14.02,17.57,21.12,24.67]
AXES=(-24.45,22.05)
DECK=3.42
NORTH=6.85
SPLIT=29.75
BACK=38.25
SOUTH=44.39
FRONT_ENTRY=27.35
FRONT_TURN=FRONT_ENTRY
NORTH_BAYS=(-22.44,20.88)
REAR_EDGE=-12.35
FRAME='e0e6e5'; sill='7396c7'; tinted='82bfc9'; trim='6b8185'; terrazzo='d7cebc'
def rect(m,l,r,n,s,b,t,k):
 assert r>l and s>n and t>b
 m.box((l+r)/2,(t+b)/2,(n+s)/2,r-l,t-b,s-n,k)
def pathlamp(m,x,z,y,angle=0):
 m.add('box(1.21,.19,.075)',x,y-.0375,z,FRAME,angle)
 m.add('box(1.15,.14,.024)',x,y-.087,z,brite,angle)
def link(name,x,start,end,f,bays=7,span=DECK):
 y,top=LEVELS[f:f+2];ceil=top-.22;h=ceil-y
 pitch=(end-start)/bays;d=end-start
 m=Mesh(1,name+'/通行地面')
 m.box(x,y-.11,(start+end)/2,span,.22,d,terrazzo)
 for s in (-1,1):
  m.box(x+s*(span*.5-.39),y+.002,(start+end)/2,.134,.004,d,'a59279')
 for j in range(bays):
  z=start+pitch*(j+.5)
  if j%2==1 or bays<3:pathlamp(m,x,z,ceil,90)
  for a in (-.25,.25):m.box(x,y+.001,z+a*pitch,span-.935,.002,.011,'857e70')
 m=Mesh(1,name+'/白砖框架')
 for s in (-1,1):
  a=x+s*(span/2-.112)
  m.box(a,ceil-.158,(start+end)/2,.224,.316,d,W)
  m.box(a+s*.113,ceil-.284,(start+end)/2,.018,.041,d,B)
  portal=f==0 and bays==7 and x*s<0
  lim=end-pitch if portal else end
  m.box(a,y+.111,(start+lim)/2,.224,.222,lim-start,W)
  m.box(a+s*.051,y+.493,(start+lim)/2,.102,.542,lim-start,sill if f else 'a0a7a3')
  m.box(a,y+.782,(start+lim)/2,.217,.036,lim-start,FRAME)
  for j in range(bays+1):
   iz=start+j*pitch
   w=.329 if j%2==0 else .219
   if j in (0,bays):w=.195;iz+=w*(.5 if j==0 else -.5)
   m.box(a,y+(h-.316+.8)*.5,iz,.224,h-.316-.8,w,W)
   if portal and j==bays:m.box(a,y+.4,iz,.224,.8,w,W)
   if f:m.box(a+s*.109,y+.4,iz,.043,.8,w,W)
 m=Mesh(1,name+'/银框玻璃')
 for s in (-1,1):
  a=x+s*(span/2-.112)
  portal=f==0 and bays==7 and x*s<0
  lim=end-pitch if portal else end
  for j in range(bays-int(portal)):
   left=start+j*pitch+(.195 if j==0 else .1645 if j%2==0 else .1095)
   right=start+(j+1)*pitch-(.195 if j==bays-1 else .1645 if j%2==1 else .1095)
   mid=(left+right)*.5;w=right-left
   lo=y+.80;hi=ceil-.316
   for z in [left+.024,mid,right-.024]:m.box(a,(hi+lo)/2,z,.078,hi-lo,.048,FRAME)
   for aa,bb in [(left+.048,mid-.024),(mid+.024,right-.048)]:
    for v in [lo+.022,hi-.022,hi-.44]:m.box(a,v,(aa+bb)*.5,.068,.044,bb-aa,FRAME)
    m.box(a+s*.022,(lo+hi-.418)*.5,(aa+bb)*.5,.021,hi-lo-.506,.038,trim)
    for u,v in [(lo+.044,hi-.462),(hi-.418,hi-.044)]:
     m.box(a,(u+v)*.5,(aa+bb)*.5,.016,v-u,bb-aa,tinted)
   # radiused return at outer edge of each paired bay in courtyard photos
   rad=.36
   curve=[(0,0),(-rad,0)]+[(-rad+rad*sin(k*pi/16),-rad+rad*cos(k*pi/16)) for k in range(1,9)]
   for side in (-1,1):
    m.add('extrude2d('+pts([(u*side,v) for u,v in curve])+',-.034,.034) | rot(90,0,-90)',a+s*.077,hi,right if side==1 else left,W)
    if f:m.add('extrude2d('+pts([(u*side,-v) for u,v in curve])+',-.015,.015) | rot(90,0,-90)',a+s*.118,y+.222,right if side==1 else left,W)
  a-=s*.173
  for ht in (1.015,1.165):m.tube((a,y+ht,start),(a,y+ht,lim),.018,S,10)
  for j in range(2*(bays-int(portal))):
   m.cyl(a,y,start+(j+.5)*pitch/2,.019,1.165,S,10)
 if f==5:
  m=Mesh(1,name+'/檐口')
  m.box(x,top-.11,(start+end)*.5,span+.16,.22,d,al)
  m.box(x,top+.05,(start+end)*.5,span-.13,.1,d,'c8d2ce')
  for s in (-1,1):m.box(x+s*(span*.5+.004),top+.117,(start+end)*.5,.132,.234,d,W)
def hpanel(m,a,b,z,y,t,n=3,balcony=False,ac=False,sgn=1):
 # A window panel with real openings between the adjacent piers.
 w=b-a;x=(a+b)*.5
 lo=y+.98;hi=t-.28;mid=hi-.49
 rect(m,a,b,z-.102,z+.102,y,lo,W)
 rect(m,a,b,z-.102,z+.102,hi,t,W)
 if balcony:
  m.box(x,y+.625,z+sgn*.12,w,.675,.036,'719ad1')
  rad=.39
  arc=[(0,0),(-rad,0)]+[(-rad+rad*sin(i*pi/16),-rad+rad*cos(i*pi/16)) for i in range(1,9)]
  for side in (-1,1):
   m.add('extrude2d('+pts([(u*side,v) for u,v in arc])+',-.048,.048) | rot(90,0,0)',x+side*w/2,hi,z+sgn*.048,W)
   if w<3.6:m.add('extrude2d('+pts([(u*side,-v) for u,v in arc])+',-.008,.008) | rot(90,0,0)',x+side*w/2,y+.2875,z+sgn*.146,W)
  m.box(x,y+.983,z+sgn*.14,w,.051,.12,FRAME)
  for u in (.092,.24):m.box(x,lo+u,z+sgn*.179,w,.031,.04,S)
  for q in series(3,w*.409,x):m.box(q,lo+.128,z+sgn*.179,.032,.257,.044,S)
 for u in (lo+.03,mid,hi-.03):m.box(x,u,z,w,.06,.075,FRAME)
 for u in series(n-1,w/n,x):m.box(u,(lo+hi)/2,z,.054,hi-lo-.12,.069,FRAME)
 m.box(x,(lo+hi)/2,z-sgn*.053,w,hi-lo,.024,'7194a3')
 if ac:
  m.box(x,y+.851,z+sgn*.386,.884,.69,.401,'d2d2c9')
  m.box(x,y+.445,z+sgn*.351,1.01,.12,.517,trim)
  m.tube((x-.093,y+.854,z+sgn*.59),(x-.093,y+.854,z+sgn*.621),.265,shade,16)
  for v in series(7,.068,y+.854):m.box(x-.093,v,z+sgn*.631,.49,.019,.018,al)
def horizontal_wall(m,l,r,z,y,t,openings):
 a=l
 for p,q in sorted(openings):
  if p>a:rect(m,a,p,z-.104,z+.104,y,t,W)
  rect(m,p,q,z-.104,z+.104,y+2.61,t,W)
  for x in (p-.037,q+.037):m.box(x,y+1.285,z,.074,2.57,.26,trim)
  m.box((p+q)/2,y+2.59,z,q-p+.148,.04,.26,trim)
  a=q
 if a<r:rect(m,a,r,z-.104,z+.104,y,t,W)
def north(f):
 y,t=LEVELS[f:f+2];h=t-.22
 m=Mesh(1,'北座/横廊')
 rect(m,-26.5,25,-3.55,NORTH,y-.22,y,terrazzo)
 for a in (-26.4,24.90):
  if f==5:m.box(a,(y+h)/2,1.65,.2,h-y,10.4,W)
  else:
   rect(m,a-.1,a+.1,-3.55,-2.36,y,h,W)
   rect(m,a-.1,a+.1,.24,6.85,y,h,W)
   rect(m,a-.1,a+.1,-2.36,.24,h-.36,h,W)
 horizontal_wall(m,-26.3,24.8,3.475,y,h,[(x-.537,x+.537) for x in (-16,-10.8,-4.66,4.66,10.8,16)]+[(x-1.34,x+1.34) for x in NORTH_BAYS])
 for x in [-19.2,-7.6,0,7.6,19.2]:
  rect(m,x-.085,x+.085,-3.342,3.371,y,h,W)
 for x in series(13,3.61,-.78):
  if any(abs(x-k)<.01 for k in NORTH_BAYS):rect(m,x-1.316,x+1.316,-3.55,-3.346,h-.36,h,W)
  else:hpanel(m,x-1.316,x+1.316,-3.448,y,h,3,False,False,-1)
  for s in (-1,1):m.box(x+s*1.56,(y+h)*.5,-3.448,.488,h-y,.204,W)
 for a,b in ((-26.3,-24.244), (22.684,24.8)):rect(m,a,b,-3.55,-3.346,y,h,W)
 # 3 + 2 + 2 + 3 bays.
 xs=[(-19.01,2.71),(-15.45,3.79),(-11.93,2.74),(-6.96,2.68),(-3.62,2.71),(2.67,2.72),(5.91,2.68),(10.69,2.71),(14.27,3.84),(17.91,2.75)]
 left=AXES[0]+DECK/2
 for j,(x,w) in enumerate(xs):
  a,b=x-w/2,x+w/2
  rect(m,left,a,NORTH-.204,NORTH,y,h,W)
  if not f and j in (2,4,5,7):
   horizontal_wall(m,a,b,NORTH-.102,y,h,[(x-.98,x+.98)])
  else:hpanel(m,a,b,NORTH-.102,y,h,4 if w>3 else 3,f>0,f>0 and j not in (1,8))
  left=b
 rect(m,left,AXES[1]-DECK/2,NORTH-.204,NORTH,y,h,W)
 for a,b in [(-26.3,AXES[0]-DECK/2),(AXES[1]+DECK/2,24.8)]:
  rect(m,a,b,NORTH-.204,NORTH,y,h,W)
 for a in AXES:
  rect(m,a-1.71,a+1.71,NORTH-.205,NORTH,h-.352,h,W)
 for a in series(10,5,-.81):pathlamp(m,a,5.06,h)
 for a in (-19.54,18.75):m.cyl(a,y,7.12,.072,h-y+.22,al)
 # Short rear projections at the two ends of the dome block, visible in both images.
 for s,axis in zip((-1,1),NORTH_BAYS):
  l,r=axis-4.06,axis+4.06
  m.name="北座/横廊/"+("西北上行楼梯" if s<0 else "东北上行楼梯")
  rear_stair_level(m,f,axis,mirror=s>0)
  m.name="北座/横廊"
  for u in (l,r-.2):rect(m,u,u+.2,REAR_EDGE,-3.55,y,h,W)
  for u in (l+.2,r-1.43):rect(m,u,u+1.23,REAR_EDGE,REAR_EDGE+.204,y,h,W)
  hpanel(m,l+1.43,r-1.43,REAR_EDGE+.102,y,h,4,False,False,-1)
  pathlamp(m,rear_stair_lamp_x(axis),-7.6,h)
  if f==5:
   rect(m,l,r,REAR_EDGE,-3.55,h,t+.2,G)
   for u in (l,r-.16):rect(m,u,u+.16,REAR_EDGE,-3.55,t+.2,t+.84,W)
   rect(m,l+.16,r-.16,REAR_EDGE,REAR_EDGE+.16,t+.2,t+.84,W)
   cx=axis+2.18*s
   m.box(cx,t+1.27,-8.78,3.21,2.14,5.27,W)
   m.box(cx,t+2.415,-8.78,3.41,.15,5.47,'858783')
   for dx in (-.91,0,.91):m.box(cx+dx,t+1.36,-6.126,.67,.91,.038,'536572')
 if f==5:
  m=Mesh(1,'北座/屋面')
  rect(m,-26.5,25,-3.55,NORTH,h,t+.2,G)
  m.box(-.75,t+.52,NORTH-.08,51.5,.64,.16,W)
  # Meet the inner return walls across their full thickness at the roof break.
  rect(m,NORTH_BAYS[0]+4.06-.16,NORTH_BAYS[1]-4.06+.16,-3.55,-3.39,t+.2,t+.84,W)
  for a in [-26.42,24.92]:rect(m,a-.08,a+.08,-3.55,NORTH-.16,t+.2,t+.84,W)
  for a,b in [(-26.495,AXES[0]-1.79),(AXES[0]+1.79,AXES[1]-1.79),(AXES[1]+1.79,24.995)]:
   rect(m,a,b,NORTH,NORTH+.082,t-.216,t-.032,B)
RETURN_WIDTH=4.7
WING_EDGE=48.0
WING_LEVELS=7
def front_link(s,f):
 # Straight internal route with a broader, grey-capped outer return.
 y,t=LEVELS[f:f+2];h=t-.22
 name='东回廊' if s>0 else '西回廊'
 m=Mesh(1,name+'/通行地面')
 def run(u):return s*FRONT_ENTRY,BACK+(SOUTH-BACK)*u
 def strip(a,b,l,r,lo,hi,k):
  x,z=run(a);rect(m,x+l,x+r,z,run(b)[1],lo,hi,k)
 strip(0,1,-1.71,1.71,y-.22,y,terrazzo)
 for v in [-1.12,1.12]:strip(0,1,v-.045,v+.045,y,y+.004,'a59279')
 for u in [.25,.75]:pathlamp(m,*run(u),h,90)
 for side in [-s]:
  def edge(a,b,p,q,lo,hi,k):strip(a,b,*sorted([p*side,q*side]),lo,hi,k)
  m.name=name+'/直廊窗带'
  for p,q,lo,hi,k in [(1.48,1.71,y,y+.28,W),(1.52,1.695,y+.28,y+.87,sill),(1.47,1.71,y+.87,y+.94,FRAME),(1.48,1.71,h-.32,h,W)]:edge(0,1,p,q,lo,hi,k)
  # Split glazing and transoms on the courtyard side only.
  last=0
  for j in range(7):
   w=.016 if j%2==0 else .004
   a,b=max(0,j/6-w),min(1,j/6+w)
   if j:
    edge(last,a,1.59,1.616,y+.94,h-.76,tinted)
    edge(last,a,1.548,1.652,h-.76,h-.705,FRAME)
    edge(last,a,1.59,1.616,h-.705,h-.32,tinted)
   edge(a,b,1.48 if j%2==0 else 1.537,1.71 if j%2==0 else 1.66,y+.94,h-.32,W if j%2==0 else FRAME)
   edge(max(0,j/6-.004),min(1,j/6+.004),1.425,1.48,y+.94,y+1.212,S)
   last=b
  for ht in [1.02,1.17]:edge(0,1,1.375,1.425,y+ht,y+ht+.042,S)
 m.name=name+'/外侧矩形间'
 def bay(a,b,n,p,lo,hi,k=W):
  rect(m,*sorted((s*(FRONT_ENTRY+1.71+a),s*(FRONT_ENTRY+1.71+b))),n,p,lo,hi,k)
 w=RETURN_WIDTH
 bay(0,w,BACK,SOUTH,y-.22,y,terrazzo)
 bay(0,w,SOUTH-.2,SOUTH,y,h)
 bay(w-.2,w,BACK,SOUTH-.2,y,h)
 bay(0,.2,BACK,40.32,y,h)
 bay(0,.2,42.32,SOUTH-.2,y,h)
 bay(0,.2,40.32,42.32,y+2.6,h)
 pathlamp(m,s*(FRONT_ENTRY+1.71+w/2),41.32,h,90)
 if f==WING_LEVELS-1:
  m.name=name+'/屋面'
  strip(0,1,-1.71,1.71,h,t+.12,G)
  strip(0,1,*sorted([-1.55*s,-1.71*s]),t+.12,t+.67,W)
  bay(0,w,BACK,SOUTH,h,t+.17)
  bay(0,w,BACK,SOUTH,t+.17,t+.33,'8d8c82')
  for a in (0,w-.15):bay(a,a+.15,BACK,SOUTH-.06,t+.33,t+.83)
  for z in (BACK,SOUTH-.21):bay(.15,w-.15,z,z+.15,t+.33,t+.83)

def elbow(f,idx):
 s=(-1,1)[idx];cx=AXES[idx];lo,hi=LEVELS[f:f+2];h=hi-.22
 m=Mesh(1,'转角楼/门厅')
 end=FRONT_TURN*s
 x0,x1=sorted([s*(abs(cx)-1.71),WING_EDGE*s])
 rect(m,x0,x1,SPLIT,BACK,lo-.22,lo,terrazzo)
 # Inner side, outside wall and lateral classroom bays share the same landing.
 for x in (x0+.108,x1-.108):rect(m,x-.108,x+.108,SPLIT,BACK,lo,h,W)
 for z,port in [(SPLIT+.102,cx),(BACK-.102,end)]:
  left=port+1.71*s
  stop=(WING_EDGE-.216)*s
  if z>34:
   # The projection occupies the first bay, with no glass behind it.
   outside=left+s*RETURN_WIDTH
   rect(m,*sorted([left,outside]),z-.102,z+.102,lo,h,W)
   left=outside
   rect(m,*sorted([42.2*s,stop]),z-.102,z+.102,lo,h,W)
   stop=42.2*s
  n=2 if z>34 else 5
  step=(stop-left)/n
  for j in range(n):
   a,b=sorted([left+j*step,left+(j+1)*step])
   rect(m,a,a+.214,z-.102,z+.102,lo,h,W)
   hpanel(m,a+.214,b-.214,z,lo,h,3,f>0 and z>34,False,1 if z>34 else -1)
   rect(m,b-.214,b,z-.102,z+.102,lo,h,W)
  if z>34:
   a,b=sorted([s*(abs(cx)-1.494),port-s*1.71])
   rect(m,a,b,z-.102,z+.102,lo,h,W)
  if f==6 and z<34:
   # No bridge at this height. Continue the glazed wall over the lower portal.
   hpanel(m,port-1.71,port+1.71,z,lo,h,3,False,False,-1)
  else:m.box(port,h-.18,z,DECK,.36,.204,W)
 m.box(s*30.38,(h+lo)/2,31.117,.18,h-lo,2.32,W)
 m.box(s*30.38,(h+lo)/2,36.97,.18,h-lo,2.152,W)
 for a in (cx,32*s,37*s,42*s):pathlamp(m,a,34.28,h)
 for a in (31.33,36.16,41.06,45.91):
  m.box(s*a,(h+lo)*.5,31.164,.24,h-lo,.24,W)
  m.box(s*a,(h+lo)*.5,36.89,.24,h-lo,.24,W)
 if f==WING_LEVELS-1:
  m=Mesh(1,'转角楼/屋面')
  rect(m,x0,x1,SPLIT,BACK,h,hi,G)
  rect(m,x0,x1,SPLIT,SPLIT+.206,hi,hi+.61,W)
  for l,r in [(x0,end-1.71-(RETURN_WIDTH if s<0 else 0)),(end+1.71+(RETURN_WIDTH if s>0 else 0),x1)]:rect(m,l,r,BACK-.206,BACK,hi,hi+.61,W)
  for a in (x0+.097,x1-.097):m.box(a,hi+.305,34,.194,.61,8.088,W)
def sides(f):
 if f<6:north(f)
 for i,x in enumerate(AXES):
  if f<6:link('西玻璃廊桥' if not i else '东玻璃廊桥',x,NORTH,SPLIT,f)
  elbow(f,i)
  front_link(1 if i else -1,f)
if __name__=='__main__':
 sides(2);write('TwinTest',parts)
