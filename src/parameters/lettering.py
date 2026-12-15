"""Calibrate independent silhouette profiles. All solid generation is done by Sculta."""
from pipe_source import *
import numpy as np,cv2
def trace(m,mask,x,y,z,w,h,k,depth=.038,blur=.75,eps=.48,area=4,key=None):
 a=mask.astype('uint8')
 if a.max()==1:a=a*255
 a=np.pad(a,5)
 scale=6 if mask.shape[1]==129 else 3
 a=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
 a=cv2.GaussianBlur(a,(0,0),blur*scale)
 _,bw=cv2.threshold(a,125,255,cv2.THRESH_BINARY)
 paths,info=cv2.findContours(bw,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
 assert len(paths)>0
 def path(i):
  if cv2.contourArea(paths[i])<area*scale**2:return []
  p=cv2.approxPolyDP(paths[i],eps*scale,True).reshape(-1,2)
  return p.tolist() if len(p)>2 else []
 def world(p):
  return pts([(((u+.5)/scale-5)/mask.shape[1]*w-w/2,h/2-((v+.5)/scale-5)/mask.shape[0]*h) for u,v in p])
 raw=np.zeros_like(bw)
 for i,(_,_,j,parent) in enumerate(info[0]):
  if parent>=0:continue
  outer=path(i)
  if not outer:continue
  holes=[]
  while j!=-1:
   hole=path(j)
   if hole:holes.append(hole)
   j=info[0,j,0]
  cv2.fillPoly(raw,[np.array(q,np.int32) for q in [outer]+holes],255)
  m.add('extrude2d('+world(outer)+',0,'+num(depth)+(',holes=['+','.join(map(world,holes))+']' if holes else '')+') | rot(90,0,0)',x,y,z,k)
 if key:
  target=mask>=128;got=cv2.resize(raw,(mask.shape[1]+10,mask.shape[0]+10),interpolation=cv2.INTER_AREA)[5:-5,5:-5]>=128
  scores[key]=round(float(np.count_nonzero(target&got)/np.count_nonzero(target|got)),5)
scores={}
def gate_title():
 # Approximate bounding rectangles in the 1600 px close-up. Remove perspective foreshortening.
 boxes=[(188,39,295,165),(359,48,465,158),(536,47,622,157),(693,53,771,153),(834,56,921,165),(980,64,1100,163),(1152,66,1224,163),(1284,66,1391,159)]
 from gate_profile import SIGN_START,SIGN_PITCH,sign_y,east,LOW
 def X(u):return (u-241.5)*.01537/(1-.000094*(u-241.5))
 ref=X(1337.5)
 for i,(ch,(l,t,r,b)) in enumerate(zip('常德芷兰实验学校',boxes)):
  m=Mesh(1,'23 南门/金字/'+ch);m.origin(.55,116.55)
  mask=cv2.imread('traces/'+str(i)+'.png',0)
  cx=SIGN_START+7*SIGN_PITCH*X((l+r)/2)/ref
  cy=sign_y(cx)+.014*(103+.009*(l-188)-(t+b)/2)
  height=(b-t)*.01544/(1-.00018*(l-789))
  width=(X(r)-X(l))*7*SIGN_PITCH/ref
  trace(m,mask,cx,cy,5.274,width,height,gold,.095,1.52,.79,67,ch)
  m.name='23 南门/金字/背架'
  for a in [cx-.56,cx+.56]:
   foot=LOW+east(a)+.032
   top=cy+.89
   m.box(a,(top+foot)*.5,5.216,.026,top-foot,.036,'544f4b')
   shape=[(4.37,foot),(4.404,foot),(5.198,top-.32),(5.198,top-.218)]
   m.add('extrude2d('+pts(shape)+',-.013,.013) | rot(90,0,-90)',a,0,0,'544f4b')
  for q in series(6,.34,cy):m.box(cx,q,5.254,1.16,.027,.04,'544f4b')
 Path('silhouettes.json').write_text(json.dumps(scores,ensure_ascii=False,indent=2),encoding='utf8')
def badge():
 m=Mesh(1,'23 南门/芷兰校徽/徽座');m.origin(4.3,115.8,y=-.475)
 x,y=-13.19,12.34
 blue='180f64';white='fffefa'
 def disk(a,b,r,k):m.tube((x,y,a),(x,y,b),r,k,128)
 disk(6.84,6.855,.962,'384460')
 disk(6.855,6.88,.942,white)
 disk(6.88,6.897,.919,blue)
 disk(6.897,6.912,.676,'8e96cc')
 disk(6.912,6.93,.654,white)
 m.name='23 南门/芷兰校徽/上弧校名'
 # Centre the school name on the measured arc, allowing for the narrow I and wide M.
 txt='CHANGDE ZHILAN EXPERIMENTAL SCHOOL'
 widths=[.04 if ch==' ' else .092*glyph(ch,'latin')[3]/glyph(ch,'latin')[4] for ch in txt]
 gap=(radians(207)*.794-sum(widths))/(len(txt)-1)
 for j,ch in enumerate(txt):
  if ch==' ':continue
  shapes,cx,cy,dx,dy=glyph(ch,'latin')
  a=(sum(widths[:j])+widths[j]/2+j*gap)/.794-radians(102)+radians(12.3 if j>=28 else 0)
  sn=sin(a);cs=cos(a)
  def letter(p):return pts([((u-cx)*widths[j]/dx*cs+(v-cy)*.117/dy*sn,(v-cy)*.117/dy*cs-(u-cx)*widths[j]/dx*sn) for u,v in p])
  for outer,holes in shapes:m.add('extrude2d('+letter(outer)+',0,.014'+(',holes=['+','.join(map(letter,holes))+']' if holes else '')+') | rot(90,0,0)',x+.794*sn,y+.794*cs,6.897,white)
 m.name='23 南门/芷兰校徽/下弧校名'
 # At the bottom the original Chinese is only 8 px high. Restore the stroke
 # openings with Kai outlines inside the measured arc.
 for ch,angle in zip('常德芷兰实验学校',[-36,-25.7,-15.4,-5.1,5.1,15.4,25.7,36]):
  shapes,cx,cy,dx,dy=glyph(ch,'kai')
  a=radians(angle);sn=sin(a);cs=cos(a);sca=.126/max(dx,dy)
  def pl(p):return pts([(((u-cx)*cs-(v-cy)*sn)*sca,((v-cy)*cs+(u-cx)*sn)*sca) for u,v in p])
  for outer,holes in shapes:
   m.add('extrude2d('+pl(outer)+',0,.014'+(',holes=['+','.join(map(pl,holes))+']' if holes else '')+') | rot(90,0,0)',x+.791*sn,y-.791*cs,6.897,white)
 m.name='23 南门/芷兰校徽/中心标志'
 # Hand-fit smooth curves through visible stroke edges, including the pointed tail.
 def stroke(p,start,k,depth):
  m.add('extrude2d('+pts([((u-119)*.0146,(96-v)*.0146) for u,v in p])+',0,'+num(depth)+') | rot(90,0,0)',x,y,start,k)
 def loop(coords):
  p=[coords[0]]
  for a,b,c in coords[1:]:
   d=p[-1]
   for j in range(1,13):
    t=j/12
    p.append(tuple(x*(1-t)**3+3*r*t*(1-t)**2+3*s*t*t*(1-t)+y*t**3 for x,r,s,y in zip(d,a,b,c)))
  return p
 edge=loop([(70,110),((77,84),(107,66),(131,66)),((148,66),(155,75),(142,92)),((150,88),(167,81),(176,80)),((163,93),(133,105),(109,116)),((112,108),(130,78),(125,78)),((110,79),(89,92),(78,113)),((76,114),(73,113),(70,110))])[:-1]
 lower=[(75,133),(96,93),(121,85),(103,118),(130,108),(131,113),(77,135)]
 stroke(edge,6.93,white,.015)
 stroke(lower,6.945,white,.015)
 p=loop([(72,109),((81,83),(110,67),(131,67)),((149,67),(154,77),(138,95)),((153,89),(163,84),(174,81)),((158,94),(130,105),(112,113)),((116,106),(132,76),(126,76)),((108,78),(88,91),(77,111)),((75,112),(73,111),(72,109))])[:-1]
 stroke(p,6.945,blue,.03)
 stroke([(76,133),(97,94),(120,86),(102,119),(129,109),(130,112),(78,134)],6.96,blue,.024)
def plaque(m):
 a=cv2.imread('traces/3.jpg')
 def ink(l,t,r,b,red):
  B,G,R=cv2.split(a[t:b,l:r].astype(float))
  mask=(R-G>37)&(G<163) if red else (G<124)&(R<175)
  trace(m,mask,-.74+((l+r)/2-284)*.00676,4.116+(143-(t+b)/2)*.00685,3.044,(r-l)*.00676,(b-t)*.00685,'9b2a20' if red else '663a15',.016,.46,.37,1.15)
 ink(156,102,400,191,True);ink(406,105,425,166,False)
def nameplate(m,word,x,y,z,w,h):
 a=cv2.imread('traces/text.jpg')
 regions={'餐英厅':[(590,202,664,301),(746,125,827,231),(943,43,1024,152)],'乘云楼':[(1076,14,1128,77),(1082,120,1142,180),(1087,215,1153,282)],'纫兰苑':[(265,36,322,101),(264,132,320,203),(263,249,319,324)]}
 for j,(l,t,r,b) in enumerate(regions[word]):
  B,G,R=cv2.split(a[t:b,l:r].astype(float))
  mask=((R-B>30)&(R-G>1)&(G-B>9))|((B<103)&(G<134)&(R<150)&(R>B))
  if word=='餐英厅':
   mask=cv2.morphologyEx(mask.astype('uint8'),cv2.MORPH_CLOSE,np.ones((4,4),np.uint8))
   mask=cv2.warpAffine(mask,np.float32([[1,0,0],[.39,1,-(r-l)*.19]]),(r-l,b-t))
  hor=word=='餐英厅'
  trace(m,mask,x+(j-1)*(w-1.19)/2 if hor else x,y if hor else y-(j-1)*(h-w)/2,z,1.19 if hor else w, h if hor else w,gold,.049,1,.45,6)
def stone_title(m):
 mask=cv2.imread('traces/8.png',0)
 trace(m,mask,72,1.22,2.4,1.84,.86,'ac251c',.04,2.5,1.45,45)
