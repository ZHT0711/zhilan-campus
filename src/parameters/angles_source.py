from campus_source import *
from outline import plan,local,inset

# Plaza, Zhilan School, Liuye Avenue. x east, z south, y high (metres).
# Photo references and uncertainty are indexed in SOURCES.md and RESULT.md. One solid and
# one roof field per building. The original plan, datum and +/-31° stay fixed.
# Facade details use local u (left to right viewed from the square), v (out).

def _frame(m,x,y,z,w,h,n=2,k='507a77'):
 sgn=-1 if z<0 else 1
 half_w,half_h=w/2,h/2
 jamb,mullion,gap=.0325,.025,.0005
 # Keep the upper jamb tips. The lower rail ends just above the sill.
 left,right=-half_w-jamb,half_w+jamb
 bottom,top,tip=-half_h-.02+gap,half_h+jamb,half_h+.05
 outline=[(left,bottom),(right,bottom),(right,tip),(half_w-jamb,tip),
          (half_w-jamb,top),(-half_w+jamb,top),(-half_w+jamb,tip),(left,tip)]
 dividers=series(n-1,w/n)
 starts=[-half_w+jamb]+[u+mullion for u in dividers]
 ends=[u-mullion for u in dividers]+[half_w-jamb]
 transom=h*.27
 openings=[(l,r,b,t) for l,r in zip(starts,ends)
           for b,t in ((-half_h+jamb,transom-.025),(transom+.025,half_h-jamb))]
 holes=[pts([(l,b),(l,t),(r,t),(r,b)]) for l,r,b,t in openings]
 frame='extrude2d('+pts(outline)+',-.0375,.0375,holes=['+','.join(holes)+']) | rot(90,0,0)'
 m.add(frame,x,y,z+.044*sgn,W)
 for l,r,b,t in openings:
  m.box(x+(l+r)/2,y+(b+t)/2,z,r-l-2*gap,t-b-2*gap,.07,k)
 m.box(x,y-h/2-.07,z+.08*sgn,min(w+.18,2.675) if k=='38565f' else w+.18,.1,.22,S)

PANEL='cad0d0'
JOINT='969f9f'
CAP='929c9c'
DARK='253538'
BRASS='b68233'
# u left, right, soffit, sill, extent of granite landing, projecting facade.
# The cut into the single shell ends at the actual soffit, below the head panel.
ENTRY={-1:(-6.18,4.10,5.64,.581,5.83,5.32), 1:(-3.02,6.18,5.03,.186,5.47,5.43)}

def _box(m,l,r,b,t,v0,v1,k):
 m.box((l+r)/2,(b+t)/2,(v0+v1)/2,r-l,t-b,v1-v0,k)

def _turn(m,u,v,angle,group=None):
 # Independent face of a bay, rotating its normal out of the primary plane.
 x,y,z,a=m.o
 c,h=cos(radians(a)),sin(radians(a))
 side=Mesh(1,group or m.name)
 side.origin(x+u*c+v*h,z-u*h+v*c,a+angle,y)
 return side

def _grid(m,l,r,b,t,back,n,rails,bar=.055,trim=W,pane='437370',accents=None):
 # One perforated extrusion. Glass fits inside the holes, each transom splits
 # the jambs only once, even at the three-light corners of the tower.
 if n*(1+len(rails))>32:
  # Sculta extrude2d has a 32-hole limit. Split on the centre jamb.
  half=n//2
  mid=(l+r)/2
  for a,c,i in ((l,mid-.001,0),(mid+.001,r,half)):
   _grid(m,a,c,b,t,back,half,rails,bar,trim,pane,
         {(j,col-i):k for (j,col),k in (accents or {}).items()})
  return
 cuts=[b+bar/2,*rails,t-bar/2]
 pitch=(r-l-bar)/n
 w=pitch-bar
 holes=[]
 for j,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
  low,high=lo+bar/2,hi-bar/2
  assert high>low and w>0
  for i in range(n):
   a=l+bar+i*pitch
   holes.append(pts([(a,low),(a,high),(a+w,high),(a+w,low)]))
   k=(accents or {}).get((j,i),pane)
   _box(m,a+.001,a+w-.001,low+.001,high-.001,back+.003,back+.031,k)
 outline=pts([(l,b),(r,b),(r,t),(l,t)])
 m.add('extrude2d('+outline+',0,.067,holes=['+','.join(holes)+']) | rot(90,0,0)',0,0,back,trim)

def _panels(m,l,r,b,t,back,face,n,rows,k=PANEL):
 # Silver spandrel panels. Express the joints by exposing the darker backing.
 _box(m,l,r,b,t,back,face-.021,JOINT)
 for i in range(rows):
  low=b+(t-b)*i/rows
  for u in series(n,(r-l)/n,(l+r)/2):
   m.box(u,low+(t-b)/rows/2,face-.010,(r-l)/n-.018,(t-b)/rows-.018,.020,k)

def flat_windows(n,x,z,library):
 m=Mesh(1,n+'/外立面')
 m.origin(x,z)
 for j in range(5):
  y=2+3.61*j
  # Aerial: regular silver bays and a taller west top storey. The blue
  # building at the edge of the playing area in gallery 16 is ambiguous.
  for a in series(5,3.63):
   high=(not library and j==4)
   _frame(m,a,y+(.30 if high else 0),7.412,2.47,2.75 if high else 2.01,3,
          '405b61' if high else '4e706d')
  for a in series(10,3.42,(-8.08 if library else 8.08)):
   _frame(m,a,y,-7.412,2.56,2.01,2)
 # East edge openings on the inherited footprint. Their spacing is estimated.
 if library:
  side=_turn(m,9.375,0,90,n+'/外立面/侧面分窗')
  for j in range(5):
   for u in (-2.24,2.24):_frame(side,u,2+3.61*j,.052,1.87,2.01,2)
 _box(m,-9.28,9.28,18.51,18.61,7.361,7.515,S)
 _box(m,-9.28,9.28,.03,.51,7.361,7.426,'a2a4a1')
 _box(m,-9.28,9.28,.512,.605,7.361,7.493,S)

def _tower(m,s):
 # Separate lower, white-framed panes and upper blue-green curtain wall.
 # At the outer edge the glazing folds onto the return of the shaft.
 l,r=sorted((s*8.09,s*10.648))
 corner=_turn(m,10.65*s,5.65,90*s)
 for f,a,b,d in ((m,l,r,5.651),(corner,*sorted((0,s*2.09)),.001)):
  bays=3 if f is m else 2
  _box(f,a,b,.029,.326,d,d+.069,'9d9f99')
  _box(f,a,b,.327,.396,d,d+.146,S)
  for j in range(4):
   lo=.397+j*3.55
   hi=lo+3.10
   _grid(f,a,b,lo,hi,d,bays,[lo+1.035,lo+2.068],.062,T,'366864')
   _box(f,a,b,hi+.001,lo+3.549,d,d+.076,CAP)
  _grid(f,a,b,14.597,21.84,d,bays,[15.96,17.08,18.19,19.32,20.49],.041,'557279',
        '71b5bd' if s<0 else '648885',{(1,0):'5c888b',(4,1):'659fa4'})
  _box(f,a,b,21.842,21.944,d,d+.12,S)
 # Office louvres span a cut through both faces. No invented hole in east return.
 _box(m,*sorted((6.23*s,8.076*s)),.027,19.19,5.651,5.677,PANEL)
 _box(m,*sorted((6.23*s,8.076*s)),19.191,20.30,5.651,5.677,PANEL)
 for yy in (21.058,21.342,21.625):
  m.box(s*7.235,yy,5.731,1.586,.118,.17,S)
  if s<0:m.box(-6.13,yy,4.055,.167,.118,2.46,S)
 _box(m,*sorted((s*6.115,s*10.765)),22.116,22.266,-.84,5.825,CAP)
 _box(m,*sorted((s*6.145,s*10.735)),22.267,22.325,-.81,5.794,W)

def _porch(m,s):
 l,r,top,floor,edge,v=ENTRY[s]
 east=s>0
 mid=(l+r)/2
 # Square-facing threshold. Two distinct levels are visible at the two doors.
 _box(m,l+.002,r-.002,.023,floor,2.766,edge,'b7ada0')
 if not east:
  for i in range(4):
   front=edge+.395*i
   h=floor-.11*(i+1)
   _box(m,l+.002,r-.002,.023,h,front+.001,front+.395,A)
   _box(m,l+.002,r-.002,h+.001,h+.019,front+.334,front+.395,'c8c1b3')
 # Shopfront return, narrow header, transom and paired pulls on the door leaves.
 low=floor+.002
 beam=low+2.36
 _grid(m,l+.023,r-.023,low,beam,2.768,8,[],.064,'536062','2e3c3b')
 _box(m,l+.023,r-.023,beam+.001,beam+.235,2.768,2.875,S)
 _grid(m,l+.023,r-.023,beam+.236,top-.105,2.768,4,[],.06,'536062','293a3c')
 for u in series(4,(r-l)/4,mid):
  for x in (u-.111,u+.111):
   m.cyl(x,low+.81,2.965,.018,.62,steel,10)
   for yy in (low+.88,low+1.36):_box(m,x-.012,x+.012,yy-.013,yy+.013,2.837,2.946,steel)
 if not east:_box(m,l+.023,r-.023,low+1.185,low+1.245,2.836,2.849,'9caaaa')
 # Recess ceiling and the light rectangles just behind the columns.
 _box(m,l+.001,r-.001,top-.102,top-.002,2.767,v,'dddcd2')
 xs=(r-1.63,) if east else (mid-2.21,mid+2.21)
 axis=v-.33
 for x in xs:
  m.box(x,top-.121,axis-.82,.46,.036,.312,'a5a599')
  m.box(x,top-.15,axis-.82,.39,.02,.255,'fff6df')
  # Turned granite shoe, smooth drum and a dark two-step collar. The column
  # plaques are visible, but individual characters cannot be reliably read.
  rad=.458 if east else .397
  for bottom,height,radius,k in ((low,.092,rad+.105,'413d3b'),
        (low+.093,.089,rad+.073,'373333'),(low+.183,.065,rad+.038,'544948'),
        (low+.249,top-low-.543,rad,'c8bca7' if east else 'd6cbbb'),
        (top-.293,.10,rad+.035,'403939'),(top-.192,.088,rad+.073,'2b2928')):
   m.cyl(x,bottom,axis,radius,height,k,32)
  pw,ph=(.24,3.24) if east else (.366,3.53)
  cy=(low+top)/2
  m.box(x,cy,axis+rad+.019,pw,ph,.036,'a57538' if east else '512d25')
  for u in (x-pw/2+.015,x+pw/2-.015):m.box(u,cy,axis+rad+.044,.011,ph-.025,.012,'cd9b4a')
 # The vertical face above the columns stays flush with the upper wall.
 fascia=7.25 if east else 7.86
 _panels(m,l,r,top+.001,fascia,4.416,v,9,3,'d5d2c8')
 _box(m,l,r,top+.015,top+.085,v+.001,v+.079,steel)
 _box(m,l,r,fascia+.001,fascia+.085,4.416,v+.137,CAP)
 m.label(mid,top+1.402,v+.001,6.24 if east else 6.67,1.00 if east else .82,
         '图书馆' if east else '办公楼','9b763e' if east else BRASS)
 m.label(mid,top+.493,v+.001,4.21 if east else 5.57,.34,
         'LIBRARY' if east else 'OFFICE BUILDING','70502d',False,'latin')
 if east:
  # Recessed jamb at the right with small notice cards. No guessed wording.
  _box(m,r+.001,r+.023,.028,top-.01,4.416,v,PANEL)
  for yy,w,h,k in [(2.30,.51,.76,W),(1.81,.48,.18,'567b9c')]:
   m.box(r-.014,yy,3.65,.021,h,w,k)

def _bay(m,l,r,v0,v1,b,t):
 # The vertical bay is skewed in plan and the lights share its true normal.
 q=[(l,-4.416),(r,-4.416),(r,-v1),(l,-v0)]
 m.add('extrude2d('+pts(q)+','+num(b)+','+num(t)+')',0,0,0,PANEL)
 return _turn(m,l,v0,-degrees(atan2(v1-v0,r-l))),hypot(r-l,v1-v0)

def _office(m,n):
 l,r,top,_,_,v=ENTRY[-1]
 m.name=n+'/入口立面/横窗与折面'
 wing,w=_bay(m,l,-5.25,4.76,v,7.946,19.865)
 # Twelve divisions and one low sliding rail below the upper two transoms.
 # The narrow west return changes plane at the left end of the ribbons.
 start=7.946
 for j,(a,b) in enumerate([(8.53,10.40),(12.08,13.94),(15.46,18.55)]):
  _panels(m,-5.249,r,start,a-.001,4.416,v,11,1 if j==0 else 2)
  _box(m,-5.249,r,a,b,4.416,v-.073,'808a87')
  rails=[b-.47] if j<2 else [16.67,17.61]
  highlights=[{(0,5):'315f5a',(0,9):'346862'},
              {(0,4):'263939',(0,6):'719189',(0,10):'497d73'},
              {(0,1):'182827',(0,4):'619da0',(0,9):'20373c'}][j]
  _grid(m,-5.246,3.865,a,b,v-.072,12,rails,.054,T,'487b78',highlights)
  _box(m,3.866,r,a,b,v-.072,v,PANEL)
  _grid(wing,.074,w-.024,a,b,.002,2,rails,.054,T,'365d61')
  if j==2:
   for x in series(6,(3.865+5.246-.054)/6,(-5.246+3.865)/2):
    _box(m,x-.022,x+.022,a+.065,16.63,v-.004,v+.03,W)
  start=b+.001
 _panels(m,-5.249,r,start,19.866,4.416,v,11,1)
 for yy in (18.83,19.872):
  _box(m,-5.249,r,yy,yy+.104,v+.002,v+.129,CAP)
  _box(wing,.073,w-.032,yy,yy+.104,.002,.119,CAP)
 # A slim folded glazed slot separates the office windows and inscription pier.
 m.name=n+'/入口立面/内凹幕墙'
 _grid(m,4.112,5.479,.32,19.12,4.417,2,series(13,1.325,9.72),.043,'446368','48818a')
 # Two awning sashes tilted away from the fixed lights at their lower edge.
 for topedge in (7.02,13.645):
  for x,width,k in ((4.799,1.17,'4f8a8e'),(4.19,.045,'344849'),(5.408,.045,'344849')):
   m.add('box'+vec((width,.053,1.223))+' | rot(-14,0,0)',x,topedge-.594,4.702,k)
  _box(m,4.165,5.433,topedge-1.254,topedge-1.195,4.816,4.89,'344849')
 # Rising screen on the inscription side of the flat parapet, visible in 14.
 m.name=n+'/入口立面/斜冠与旗列'
 m.add('extrude2d([(0,0),(3.15,0),(3.15,1.61),(0,.17)],0,.21) | rot(90,0,0)',
       .85,19.342,3.541,PANEL)
 m.beam((.83,19.596,3.64),(4.058,21.07,3.64),.33,CAP,.102)
 for i in range(3):
  _box(m,2.26+.424*i,3.77,19.955+.194*i,20.047+.194*i,3.752,3.844,'697e82')
 for j,x in enumerate((-5.24,-2.64,-.16,2.39)):
  m.cyl(x,19.341,3.022,.029,3.13,S,10)
  reach=(-.61,-.96,.76,.59)[j]
  p=[(0,.0),(reach*.5,-.18),(reach,-.36+.105*j),(reach*.82,.31+.095*j),(0,1.07)]
  m.add('extrude2d('+pts(p)+',0,.026) | rot(90,0,0)',x,21.26,3.054,'d54034')

def _unit(m,x,y,z,double=False):
 # Bracket, grille and motor panel stand out from the wall, clear of the sills.
 h=1.11 if double else .58
 w=.81 if double else .91
 _box(m,x-w/2,x+w/2,y-h/2,y+h/2,z+.027,z+.408,'d2d0c6')
 for side in (-1,1):
  a=x+.305*side
  _box(m,a-.023,a+.023,y-h/2-.054,y-h/2-.002,z+.001,z+.492,'65706e')
  _box(m,a-.023,a+.023,y-h/2,y+.105,z+.001,z+.025,'65706e')
 for b in ([y-.258,y+.258] if double else [y]):
  a=x-.101
  m.tube((a,b,z+.409),(a,b,z+.447),.227,'526064',24)
  for i in range(-3,4):
   m.box(a,b+i*.061,z+.456,.416-.012*i*i,.019,.016,'b4bab3')

def _library(m,n):
 l,r,_,_,_,v=ENTRY[1]
 # User ref 2: a separate splayed window stack abuts the lettering, to the
 # LEFT of the name board. The apparent width is not the axial bay spacing.
 m.name=n+'/入口立面/左斜窗列'
 wing,w=_bay(m,-5.481,l-.003,4.57,v,.029,19.86)
 _box(wing,.19,w-.02,.034,.64,.002,.091,'a19f97')
 for j in range(5):
  y=1.98+j*3.61
  a,b=.219,w-.161
  _grid(wing,a,b,y-1.016,y+1.016,.002,2,[y+.524],.067,T,
        '446949' if not j else '344d48',{(0,1):'4d7662',(0,0):'25312f'} if j==3 else None)
  for k in (-1,1):wing.box((a+b)/2,y+k*1.073,.1,b-a+.122,.107,.195,S)
 _unit(wing,w/2-.12,7.23,.001)
 # A smaller unit projects sideways from the jamb at the first floor.
 _box(wing,w-.364,w-.076,2.276,2.894,.072,.581,'d7d8ce')
 _box(wing,w-.326,w-.111,2.334,2.841,.582,.617,'7f8a86')
 _unit(m,-9.55,4.73,5.096,True)
 m.name=n+'/入口立面/四开间'
 # Four recessed pairs, set individually into the main name-board plane.
 _box(m,l,l+.178,.187,4.927,4.416,v,'c5c8c8')
 sill=7.336
 pitch=(r-l-.36)/4
 for j in range(3):
  lo=7.89+3.61*j
  hi=lo+2.23
  _panels(m,l,r,sill,lo-.001,4.416,v,12,1)
  _box(m,l,r,lo,hi,4.416,v-.144,JOINT)
  left=l
  for i,x in enumerate(series(4,pitch,(r+l)/2)):
   _box(m,left,x-.79,lo,hi,v-.143,v,PANEL)
   _grid(m,x-.789,x+.789,lo,hi,v-.142,2,[hi-.572],.065,W,
         '3e6359',{(1,0):'394d4d',(1,1):'394d4d'})
   _box(m,x-.79,x+.79,lo-.066,lo-.001,v+.001,v+.114,S)
   left=x+.79
  _box(m,left,r,lo,hi,v-.143,v,PANEL)
  sill=hi+.001
 _panels(m,l,r,sill,19.86,4.416,v,12,2)
 _box(m,l,r,18.806,18.94,v+.002,v+.153,S)
 _box(m,l,r,19.861,19.966,4.416,v+.081,S)
 _unit(m,l+.18+pitch/2,10.78,v+.001)
 # Side-on unit at the edge of the outside shaft, clear of the corner glass.
 _box(m,7.73,8.019,8.038,8.851,5.681,6.327,'dcdbd2')
 for yy in series(8,.076,8.45):_box(m,7.78,7.977,yy-.024,yy+.024,6.33,6.349,shade)

def _inscriptions(m,s):
 left,right=sorted((-9.97*s,-5.50*s))
 _box(m,left,right,.028,.75,5.021,5.109,'adaaa2')
 _box(m,left,right,.751,.851,5.021,5.198,steel)
 _panels(m,left,right,.852,19.861,5.021,5.095,5,14)
 for yy in (18.92,19.862):_box(m,left,right,yy,yy+.103,5.096,5.233,S)
 if s<0:
  # The small vertical headings start above the large text. Pause at the
  # clause breaks, as on the photo, without inserting punctuation glyphs.
  for x,t in ((9.23,'办学理念'),(7.52,'办学宗旨')):
   m.label(x,15.42,5.097,.42,2.39,t,'ac2226',True,'kai')
  for x,a,b in ((8.55,'叩问心灵','绽放生命'),(6.72,'打好生命底色','实现生命成长')):
   for y,t in ((12.57,a),(6.31,b)):m.label(x,y,5.097,.65,5.91,t,'bd2329',True,'kai')
 else:
  # 2.jpg shows the lower three pairs in each column and the cropped title.
  # Leave off the incomplete top row and the unseen start of the heading.
  for x,t in ((-9.12,'敬业诚信友善'),(-8.03,'平等公正法治'),(-6.94,'民主文明和谐')):
   for j in range(3):m.label(x,12.89-j*2.49,5.097,.63,1.80,t[2*j:2*j+2],'a12e2f',True,'hei')
  m.label(-6.01,14.46,5.097,.465,1.73,'核心','923236',True,'kai')
  m.label(-6.01,12.70,5.097,.315,1.36,'价值观','993738',True,'hei')

def entry_windows(n,x,s,library):
 m=Mesh(1,n+'/入口立面/转角塔与幕墙')
 m.origin(x-s*8.46,66.89,-31*s)
 _tower(m,s)
 m.name=n+'/入口立面/门廊'
 _porch(m,s)
 m.name=n+'/入口立面/题字墙'
 _inscriptions(m,s)
 if library:_library(m,n)
 else:_office(m,n)

def one_building(n,s):
 # One perimeter, one entrance recess and one integrated stair tower. Keep
 # the roof field, the parapet and the body's nodes in their original order.
 def ring(q):return pts([(s*x,-z) for x,z in q])
 def slab(q,lo,hi):return 'extrude2d('+ring(q)+','+num(lo)+','+num(hi)+')'
 def field(l,r,b,t):return [local(l,b),local(r,b),local(r,t),local(l,t)]
 q=plan(1)
 l,r,soffit,*_=ENTRY[s]
 m=Mesh(1,n+'/连续主体')
 porch=field(*sorted((s*l,s*r)),2.765,8)
 tower=field(6.216,10.644,-.69,5.644)
 body=slab(q,0,19.2)+' | cut('+slab(porch,-.1,soffit)+') | add('+slab(tower,19.1,22.115)+')'
 # The office slot passes through the head and turns in the adjacent wall.
 # The library aperture is only evident from the plaza, so keep its back.
 body+=' | cut('+slab(field(6.53,7.94,-.85 if s<0 else 4.95,5.79),20.31,21.76)+')'
 if s<0:body+=' | cut('+slab(field(6.02,7.04,2.93,5.18),20.36,21.71)+')'
 m.add(body,0,0,0,W)
 m=Mesh(1,n+'/通长屋面')
 cut=' | cut('+slab(field(6.20,10.66,-.70,5.66),19,21)+')'
 m.add(slab(q,19.2,19.34)+cut,0,0,0,'96a755')
 m.add('extrude2d('+ring(q)+',19.34,19.87,holes=['+ring(inset(q,.185))+'])'+cut,0,0,0,W)
 # Only the west (office) roof shows both the rear service room and the low box.
 if s<0:
  _box(m,-49.1,-44.5,19.341,22.02,61.34,64.90,W)
  _box(m,-49.24,-44.36,22.021,22.20,61.2,65.04,'7d8883')
  for a in series(3,1.21,-46.8):m.box(a,20.84,64.928,.82,1.24,.052,'526872')
  _box(m,-71.85,-69.75,19.341,20.18,63.27,65.03,S)

def angles():
 for s in (-1,1):
  x=s*56.5;n='02 '+('办公楼' if s<0 else '图书馆')
  one_building(n,s)
  flat_windows(n,x+s*9.18,68,s>0)
  entry_windows(n,x,s,s>0)

if __name__=='__main__':
 # Standalone entry point; angles14.py also generates site and inspection views.
 parts.clear();angles()
 for key,prefix,spin in [('Office','02 办公楼',-31),('Library','02 图书馆',31)]:
  write(key,[p for p in parts if p[0].startswith(prefix)],spin=spin)
