from gate_profile import *
from lettering import gate_title,badge
panel='ddd9d3';ink='1b292f';seam='888887';frame='c5c1b8';wall='beb7aa';carbon='213038'

def folded(m):
 m.name='23 南门/Z形通长门楣'
 m.add(profile(),0,0,0,panel)
 # Extrude panel joints up to the actual curved boundary, including both returns.
 p=outline()
 for x in series(41,1.36):
  def section(x):
   return sorted(a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(p,p[1:]+p[:1]) if min(a[0],b[0])<=x<max(a[0],b[0]))
  hit=section(x)
  for lo,hi in zip(hit[::2],hit[1::2]):
   if hi-lo<.06:continue
   if abs(x-CREST[0])<.75:hi=min(hi,CREST[1]-.972)
   if hi>lo+.05:m.box(x,(hi+lo)/2,FACE+.005,.021,hi-lo-.028,.01,seam)
 # Roof flashings follow each run. The two slopes are derived from the same section.
 m.name='23 南门/折角包边'
 # The two short horizontal joints and the line of bead heads follow the close-up.
 for x0,x1 in [(-12.03,-10.28),(-8.6,-7.5)]:
  m.box((x0+x1)/2,11.07,FACE+.004,x1-x0,.015,.008,seam)
 for a,b in zip(p[1:14],p[2:15]):
  count=max(1,round(dist(a,b)/.122))
  for j in range(count):
   t=(j+.5)/count
   m.add('cyl(.021,.02,segs=10) | rot(90,0,0)',a[0]*(1-t)+b[0]*t-.053,a[1]*(1-t)+b[1]*t,FACE+.01,steel)
 m.name='23 南门/屋面压边'
 from gate14 import roof
 roof(m)

def ceiling(m):
 m.name='23 南门/雨棚板缝与灯具'
 # local coordinates of the three rectangular ceiling fields on the sloping soffit
 slope=sqrt(1+RAMP*RAMP)
 def slab(x,z,w,d,t,drop,k):
  m.add('box'+vec((w,d,t))+' | rot'+vec((0,-degrees(atan(RAMP)),0)),x,SOFFIT+east(x)-(drop+t/2)*slope,z,k)
 # Plaster lining panels, reveal grid, spotlights. Leave the sky panels unobstructed.
 for side in (-1,1):
  for x in series(19,1.06,2.51):
   for a,b in [(4.18,4.561),(4.583,5.577),(5.599,6.082)]:slab(x,side*(a+b)/2,.015,b-a,.009,0,seam)
  for z in (4.572,5.588):slab(2.67,side*z,19.98,.022,.009,0,seam)
 for z in series(8,1.016):
  for x,w in [(-5.88,1.566),(11.52,2.203)]:slab(x,z,w,.019,.009,0,seam)
 for x in (-5.88,11.63):
  for z in series(5,2.04):
   for rad,t,drop,k in [(.105,.023,0,'68665f'),(.079,.013,.023,'fff6db')]:
    m.add('cyl('+num(rad)+','+num(t)+',segs=20) | rot'+vec((0,-degrees(atan(RAMP)),0)),x,SOFFIT+east(x)-(drop+t/2)*slope,z,k)
 m.name='23 南门/雨棚三联天幕'
 slab(2.66,0,15.49,8.34,.057,0,'4d5251');slab(2.66,0,15.26,8.16,.024,.057,'dad3c4')
 for x,clouds in zip(series(3,5.43,2.66),json.loads(Path("sky.json").read_text())):
  slab(x,0,4.32,8.02,.024,.081,'988d77');slab(x,0,4.235,7.925,.01,.105,'739fb1')
  def loop(path):return pts([((u/215-.5)*4.235,(v/395-.5)*7.925) for u,v in path])
  for level,border,holes in clouds:
   layer='extrude2d('+loop(border)+',-.006,0'+(',holes=['+','.join(map(loop,holes))+']' if holes else '')+')'
   m.add(layer+' | rot'+vec((0,-degrees(atan(RAMP)),0)),x,SOFFIT+east(x)-(.115+level*.006)*slope,0,['a3bdc3','d0d4cc','efe7d8'][level])
 for x in [-.055,5.375]:
  for z in series(7,1):slab(x,z,1.1,.012,.007,.081,'9b9388')

def rounded(w,h,r):
 return [(sx*(w/2-r)+r*cos(a),sy*(h/2-r)+r*sin(a)) for j,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for a in [(j+i/8)*pi/2 for i in range(9)]]

def window(m,x,y,z,w,h,r,trim,nx,ny):
 # A deep rounded reveal with an inset glazing field, horizontal transoms and separate sashes.
 outer=pts(rounded(w,h,r));inner=pts(rounded(w-2*trim,h-2*trim,max(.12,r-trim)))
 m.add('extrude2d('+outer+',0,.165,holes=['+inner+']) | rot(90,0,0)',x,y,z,panel)
 m.add('extrude2d('+inner+',0,.065) | rot(90,0,0)',x,y,z,'1b303b')
 dx=(w-2*trim)/nx;dy=(h-2*trim)/ny
 for i in range(1,nx):m.box(x+(i-nx/2)*dx,y,z+.096,.061,h-2*trim,.062,ink)
 for j in range(1,ny):
  for i,u in enumerate(series(nx,dx,x)):
   left=0 if i==0 else .0305
   right=0 if i==nx-1 else .0305
   m.box(u+(left-right)/2,y+(j-ny/2)*dy,z+.099,dx-left-right,.067,.068,ink)
 for i,u in enumerate(series(nx,dx,x)):
  for j,v in enumerate(series(ny,dy,y)):
   if i in (0,nx-1) and j in (0,ny-1):continue
   m.box(u,v,z+.068,dx-.073,dy-.072,.006,['274251','203949','2c4753','243e49'][(i+j*3)%4])

def wings(m):
 m.name='23 南门/西翼弧窗'
 x=-20.49
 m.box(x,4.01,-.58,12.5,7.82,10.22,wall,bevel=.43)
 m.box(x,.446,-.56,12.65,.692,10.44,ink,bevel=.49)
 window(m,x,2.04,4.53,11.94,2.41,.29,.145,9,2)
 m.box(x,5.5,4.98,13.18,4.84,.9,panel,bevel=.43)
 window(m,x,5.67,5.43,13.04,4.35,.48,.38,10,3)
 m.box(x,3.19,4.93,13.71,.36,1.42,frame,bevel=.46)
 m.box(x,9.455,-1.76,11.52,3.07,7.2,'8e8374',bevel=.37)
 for u in series(8,1.36,x):m.box(u,9.455,1.85,.018,3.05,.02,'6a6259')
 for y in series(3,.88,9.455):m.box(x,y,1.867,10.8,.016,.014,'6a6259')
 for u in series(10,1.27,x):m.box(u,10.985,4,.018,.01,4.13,seam)
 for z in series(4,1.04,4):m.box(x,10.974,z,14.25,.012,.013,seam)
 for y in (4.08,4.96,5.84,6.72):m.box(x+6.265,y,-.55,.034,.022,9.34,seam)
 for z in series(9,1.02,-.6):m.box(x+6.264,5.32,z,.03,3.88,.024,seam)
 for u in series(10,1.145,x):m.box(u,3.187,5.647,.018,.34,.014,seam)
 m.name='23 南门/东翼通高弧窗'
 x=19.74
 m.box(x,3.683,-.58,13.86,7.166,10.22,wall,bevel=.38)
 m.box(x,.491,-.52,14.03,.782,10.42,ink,bevel=.43)
 window(m,x,4.026,4.53,13.84,6.57,.514,.435,10,5)
 m.box(x,7.28,-.55,14.12,.219,10.42,panel,bevel=.36)
 m.box(x,7.945,-1.18,12.2,1.11,8.16,'746d62',bevel=.24)
 for u in (13.73,25.75):m.cyl(u,7.39,3.83,.46,SOFFIT+east(u)-7.39,panel,36)
 for z in series(8,1.18,-.63):m.box(12.797,3.7,z,.026,5.54,.016,seam)
 for y in series(6,.898,3.72):m.box(12.804,y,-.62,.012,.018,9.42,seam)
 m.box(12.77,3.95,-.51,.052,4.63,8.32,panel)
 m.box(12.73,3.95,-.51,.032,4.32,8.04,'24272a')
 m.name='23 南门/平台栏杆'
 for x,y,w,z in [(-20.49,7.92,12.28,4.44),(19.74,7.39,13.87,4.48)]:
  for dy in (.32,.56,.8):m.box(x,y+dy,z,w,.052,.058,S)
  for u in series(12,(w-.085)/11,x):m.box(u,y+.422,z-.056,.053,.844,.054,al)
  side=1 if x<0 else -1;u=x+side*(w/2-.043)
  for dy in (.32,.56,.8):m.box(u,y+dy,z-4.76,.058,.052,9.37,S)
  for v in series(8,1.168,z-5.26):m.box(u,y+.422,v,.053,.844,.054,al)

def tower(m):
 x=-9.44;z=2.15;r=2.81
 m.name='23 南门/圆柱分格与侧窗'
 m.cyl(x,.11,z,2.862,1.015,'302f30',72)
 m.cyl(x,1.125,z,r,6.48,'c6c1b9',72)
 m.cyl(x,7.605,z,r,8.365,'c7c3bb',72)
 for y in series(7,.894,4.41):m.add('torus(2.81,.012,segs=72)',x,y,z,'898681')
 for j in range(20):
  a=j*pi/10
  m.cyl(x+r*cos(a),1.125,z+r*sin(a),.011,6.267,'898681',8)
 for i in range(4):
  a=radians(4+5*i);m.add('box(.036,.248,6.16)',x+2.812*cos(a),4.205,z+2.812*sin(a),'172933',-degrees(a))
 for t in [13.4,14.22,15.04,15.86]:m.add('torus(2.81,.009,segs=72)',x,t,z,'a39f98')
 m.name='23 南门/蓝色球冠'
 m.cyl(x,15.97,z,2.854,.143,steel,72)
 y=BALL_Y;R=2.38
 m.add('sphere('+num(R)+',segs=64) | smooth(angle=42)',x,y,z,'387893')
 for j in range(2,10):
  a=j*pi/12;m.add('torus('+num(R*sin(a))+',.012,segs=64)',x,y+R*cos(a),z,'254457')
 for j in range(10):m.add('torus('+num(R)+',.012,segs=64) | rot(90,0,0)',x,y,z,'254457',j*18)

def grilles(m):
 m.name='23 南门/深色格栅门'
 # Closed appearance in the front photograph. Free-standing display geometry only.
 z=3.89
 for a,b,n in [(-14.12,-11.76,1),(-7.075,12.7,6)]:
  for x in series(n,(b-a)/n,(a+b)/2):
   w=(b-a)/n-.142
   for y,h in [(.38,.144),(.568,.07),(1.46,.064),(1.617,.081)]:m.box(x,y,z,w,h,.077,'2c2c2e')
   for u in series(15 if n>1 else 11,.199,x):m.box(u,.953,z-.057,.038,1.24,.037,'413936')
   for u in series(3,.66,x):
    m.box(u,1.018,z+.053,.541,.653,.029,'353130')
    m.box(u,1.018,z+.073,.474,.568,.011,'554943')
  for i in range(n+1):
   u=a+(b-a)*i/n
   m.box(u,.905,z,.142,1.59,.23,'282729')
   m.box(u,1.728,z,.182,.056,.263,'4b4442')

def signature(m):
 m.name='23 南门/题签残存笔画'
 x=13.02
 for u in series(3,1.47,x):
  low=LOW+east(u);high=12.61
  m.box(u,(high+low)/2,5.21,.026,high-low,.047,shade)
 for h in (12.01,12.31,12.56):m.box(x,h,5.254,3.02,.025,.04,shade)
 def path(seq):return pts([((u-174)*.0095,(49-v)*.0095) for u,v in seq])
 for a,holes in json.loads(Path('signature.json').read_text()):
  m.add('extrude2d('+path(a)+',0,.059'+(',holes=['+','.join(map(path,holes))+']' if holes else '')+') | rot(90,0,0)',x,12.284,5.274,'968363')

def entry():
 m=Mesh(1);m.origin(.55,116.55)
 folded(m);ceiling(m);wings(m);tower(m);grilles(m)
 badge()
 signature(m)
 gate_title()
if __name__=='__main__':entry();write('Gate',parts)
