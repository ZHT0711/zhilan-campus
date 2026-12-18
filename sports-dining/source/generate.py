# -*- coding: utf-8 -*-
"""Emit self-contained Sculta scenes in metres (Z up). Python only writes Sculta-Pipe commands."""
from pathlib import Path
from math import sin,cos,pi,atan2,degrees,sqrt,acos
import re,hashlib,json,gzip
D=Path(__file__).resolve().parent
raw=gzip.decompress((D/'original.sculta.gz').read_bytes())
assert hashlib.sha256(raw).hexdigest()=='658ae657c8635b29584bd8d5bdfe26f788414ca63be8959b97836e8a9361c5ba'
base=raw.decode('utf8').splitlines()[1:]
assert len(base)==5418
# 本轮可调参数。参照旧工程坐标，绝对尺寸未测绘。
STRIPES=26
TERRACE=['4f96ce','edbb56','85bab9'] # 从主席台向外
ROWS=12
TURF=['447957','79a65c']
BOWL_R=.222
ID=6000
def n(v):return f'{v:.7f}'.rstrip('0').rstrip('.') if abs(v)>5e-8 else '0'
def v(a):return '('+','.join(map(n,a))+')'
def pts(a):return '['+','.join(map(v,a))+']'
def paint(k):
 color=v([int(k[i:i+2],16)/255 for i in (0,2,4)])
 finish=',metallic=.39,roughness=.32' if k in ['b6c5cb','9baeb6','d0d9df','83969d','d7e0e6'] else ',roughness=.63'
 return f'mat("ref{k}",color={color}{finish})'
def tint(i,k):return re.sub(r'mat\("[^\n]+?\)(?=,at=| \| move)',paint(k),base[i],count=1)
def positions(l):return [tuple(map(float,p)) for p in re.findall(r'\(([-.\d]+),([-.\d]+),([-.\d]+)\)',l.split('at=[')[1])]
def group(l):return re.search(r'group[=(]"([^"]+)"',l)[1]
def seq(n0,p,c):return [c+(j-(n0-1)/2)*p for j in range(n0)]
def box(*d):
 assert min(d)>0
 return 'box'+v(d)
def cyl(r,h,N=24):return f'cyl({n(r)},{n(h)},segs={N})'
def pipe(r,b,h,N=48):return f'pipe({n(r)},{n(b)},{n(h)},segs={N})'
def extr(a,z,t,holes=[]):return 'extrude2d('+pts(a)+','+n(z)+','+n(t)+(',holes=['+','.join(map(pts,holes))+']' if holes else '')+')'
def roundbox(w,d,h,r):return box(w,d,h)+f' | bevel(vertical,{n(r)},segs=3)'
def tilt(rx,ry=0,rz=0):return ' | rot'+v([rx,ry,rz])
def rod(a,b,r):
 x,y,z=[e-f for e,f in zip(b,a)];h=sqrt(x*x+y*y+z*z)
 return cyl(r,h,10)+tilt(0,degrees(acos(z/h)),degrees(atan2(y,x))),tuple((e+f)*.5 for e,f in zip(a,b))
class Scene:
 def __init__(self,title):self.title=title;self.obj={}
 def add(self,g,expr,k,*xyz):self.obj.setdefault((self.title+'/'+g,expr,k),[]).append(xyz)
 def b(self,g,k,pos,d):self.add(g,box(*d),k,*pos)
 def line(self,g,k,a,b,r):
  e,t=rod(a,b,r);self.add(g,e,k,*t)
 def lines(self):
  global ID
  res=[]
  for (g,e,k),a in self.obj.items():
   ID+=1;q=e+' | '+paint(k)
   if len(a)==1:res.append(f'p{ID} = {q} | move{v(a[0])} | group("{g}")')
   else:res.append(f'inst({q},at={pts(a)},group="{g}",name="i{ID}")')
  return res
white='f6f6ed';silver='b6c5cb';gray='738894';ink='283943'
changes={};omit=set()
def change(i,k):
 changes[i]=tint(i,k);assert changes[i]!=base[i]
# 运动场。由控制点生成弧线及折返标记。
f=Scene('20 西田径场');cx=-114.5;cy=41.5
change(4405,'56826a');change(4406,'ac4641')
for i in range(4407,4416):change(i,'f5e4ce')
omit.update([4416,4417]);d=106.7/STRIPES
for j,y in enumerate(seq(STRIPES,d,cy)):
 a=y-d/2-cy;b=y+d/2-cy
 def edge(t):return min(35.04,sqrt(37.21**2-max(0,abs(t)-38)**2))
 breaks=[a]+[t for t in (i*.25 for i in range(-214,215)) if a<t<b and abs(t)>50.4]+[b]
 q=[(edge(t),t) for t in breaks];q=q+[(-x,t) for x,t in q[::-1]]
 f.add('双色人造草坪',extr(q,.114,.136),TURF[j%2],cx,cy,0)
def arc(r,a,b,m=40):return [(r*cos(a+(b-a)*j/m),r*sin(a+(b-a)*j/m)) for j in range(m+1)]
for t in [-1,1]:
 # 田径场两端半圆内场，留出球门后的红色硬质训练带
 path=arc(36.95,.535,pi-.535,64)
 f.add('端区草地',extr([(x,y*t) for x,y in path],.114,.128),'58885e',cx,cy+t*38,0)
 a=acos(5.61/9.15);ring=arc(9.22,-a,a)+arc(9.08,a,-a)
 f.add('禁区弧线',extr(ring,.136,.158)+tilt(0,0,-90*t),white,cx,cy+t*39.75,0)
 f.add('点球点',cyl(.18,.021),white,cx,cy+t*39.75,.1465)
 for s in [-1,1]:
  f.add('角球弧',extr([(x*s,y*t) for x,y in arc(1.065,pi,1.5*pi,18)+arc(.935,1.5*pi,pi,18)],.136,.157),white,cx+s*33.1,cy+t*50.75,0)
 for i in range(10):f.b('球门横网','dce1d8',(cx,cy+t*(50.75+1.91*(i+.5)/10),2.59-2.44*(i+.5)/10),(7.26,.014,.014))
 # 横场训练小门。开口朝球场，斜撑及网绳向外收。
 for x in [-135.2,-93.8]:
  y=cy+t*51.12
  for u in [-1,1]:
   f.b('训练门/框',white,(x+u*1.55,y,1.06),(.079,.079,1.848));f.line('训练门/支撑',white,(x+u*1.55,y+t*.04,1.94),(x+u*1.55,y+t*1.16,.18),.034)
   f.b('训练门/框',white,(x+u*1.55,y+t*.62,.171),(.07,1.14,.07))
  f.b('训练门/框',white,(x,y,2.024),(3.18,.08,.08));f.b('训练门/框',white,(x,y+1.16*t,.171),(3.03,.067,.07))
  for u in seq(14,.21,x):f.line('训练门/网绳','dce1d8',(u,y+t*.04,1.99),(u,y+t*1.16,.205),.008)
 for x in seq(6,8.15,cx):
  y=cy+t*54.42
  for k in (-1,1):f.b('端区训练线','f6d8c7',(x,y+k*.81,.121),(8.15,.048,.014));f.b('端区训练线','f6d8c7',(x+k*3.9,y,.121),(.05,1.56,.014))
for y in seq(110,.68,cy):f.b('直道内缘/排水缝','662f2d',(-151.59,y,.12),(.085,.32,.012))
f.add('中点',cyl(.2,.02),white,cx,cy,.167)
# 直道旁的看台前缘与录像中可见的青色尽端场坪
f.b('看台前沿','54786b',(-160.23,37,.057),(.45,111,.07))
# 运动场外侧长廊，独立柱、挑檐、分缝与停车位
f.b('南端车棚/地坪','849299',(-166.65,-29.3,.052),(13.3,21.5,.06))
for y in seq(6,3.56,-29.3):
 for x in [-171.65,-164.3]:f.add('南端车棚/柱',cyl(.096,2.868,12),silver,x,y,1.516)
 f.b('南端车棚/檩条',gray,(-167.55,y,3.025),(9.8,.105,.15))
for y in seq(9,2.36,-29.3):f.b('南端车棚/地面分区',white,(-166.7,y,.088),(6.05,.076,.012))
for j,x in enumerate(seq(2,4.95,-167.55)):
 g='南端车棚/折板';sg=1 if j==1 else -1
 f.add(g,box(4.98,21.2,.11)+tilt(0,sg*6.5),'c7d6da',x,-29.3,3.444)
for y in seq(14,1.49,-29.3):f.add('南端车棚/止车墩','sphere(.21,segs=12)','dce1db',-160.55,y,.292)
# 连续看台。以实景确认的色带替换旧版逐座靠背，保留旧版翼棚弧线和后排立柱。
s=Scene('21 西看台');omit.update(range(4480,4503));omit.update(range(4443,4449));omit.update(range(4454,4462));omit.update(range(4471,4477))
for i in [4440,4441,4442,4449,4450,4451,4452]:change(i,'d1c9c3' if i in (4440,4441,4442,4452) else 'e2dcd5')
for i in [4507,4517]:change(i,'f4f6f7')
for i in [4508,4518]:change(i,'fcfdfd')
for i in [4511,4521]:change(i,'554f51')
change(4479,'b7bcc7');change(4467,'adb1ba');change(4468,'aaaeb7')
# 17 跨，端墙、告示牌、格栅、中央开口。
for y in [-17.75,91.75]:s.b('底层/端墙','ded9d0',(-161.17,y,1.40),(.76,1.5,1.96))
pitch=108/17
for j,y in enumerate(seq(17,pitch,37)):
 if j<16:
  s.b('底层/窗间墙','d8d5cd',(-161.17,y+pitch/2,1.4),(.76,.4,1.96))
  if j in (3,6,9,12):s.add('底层/雨落管',cyl(.057,2.698,16),'ebe8e1',-160.663,y+pitch/2,1.371)
 w=pitch-(.2 if j in [0,16] else .4);y+=(-.1 if j==0 else .1 if j==16 else 0)
 if j in (0,1,2,14,15,16):
  s.b('底层/实墙','d2cdca',(-161.17,y,1.4),(.76,w,1.96))
  if j in (0,16):
   s.b('底层/端部门框','939da5',(-160.766,y,1.4),(.048,2,1.96));s.b('底层/端部双门','3c4c59',(-160.734,y,1.36),(.016,1.87,1.88));s.b('底层/门缝',silver,(-160.708,y,1.36),(.036,.058,1.88))
  if j in (2,14):
   s.b('底层/公告栏','bb5148',(-160.755,y,1.52),(.07,3.55,1.44));s.b('底层/公告栏',white,(-160.715,y,1.44),(.01,3.43,1.18))
 else:
  s.b('底层/窗后衬','202936',(-161.495,y,1.4),(.11,w,1.96));s.b('底层/窗台','b9c1bf',(-161.055,y,.453),(.77,w,.066))
  if j not in (7,8,9):
   for yy in seq(34,w/34,y):s.b('底层/黑色竖格','303640',(-160.83,yy,1.433),(.052,.029,1.894))
  for z in [1.28,2.21]:s.b('底层/横栏','75838d',(-160.785,y,z),(.038,w,.042))
# 主席台开口沿用旧门洞，移除旧门扇，补入框套及深色凹面。
for y in [28.6,45.4]:
 s.b('主席台/侧门进深','46505a',(-169.73,y,4.39),(.20,1.06,2.296))
 for u in (-.5,.5):s.b('主席台/门框',white,(-169.42,y+u,4.39),(.42,.06,2.296))
 s.b('主席台/门框',white,(-169.42,y,5.508),(.42,.94,.06))
for j in range(6):
 for a,b in ([(26.5,28.07),(29.13,44.87),(45.93,47.5)] if j<2 else [(26.5,47.5)]):
  count=round((b-a)/.657);w=(b-a)/count
  for y in seq(count,w,(a+b)/2):s.b('主席台/墙面板','e9e7e5',(-169.191,y,3.762+1.04*j),(.038,w-.013,1.025))
for t in (-1,1):
 for j in range(ROWS):
  h=.38*(j+1);x=-161.76-.84*j
  for band,c in enumerate(TERRACE):
   y=37+t*(18+15*band);s.b('分色台阶/'+['蓝','黄','青'][band],c,(x,y,3.16+h/2),(.84,15,h))
   if j%2==0:s.b('分色台阶/排号牌',['24629a','b58235','4a9989'][band],(x+.424,y,3.16+h-.19),(.008,.48,.22))
  for a in [10.97,25.5,40.5,55.03]:
   y=37+t*a;w=.7 if a in (10.97,55.03) else .86
   s.b('通道/半级踏步','7b95a9',(x-.21,y,3.16+h+.095),(.42,w,.19));s.b('通道/防滑边','e3e4de',(x-.059,y,3.16+h+.194),(.063,w,.008))
# 由屋盖曲线控制下弦和交叉杆，两向布置
for cy0,span,lo,rise,deep,N in [(4.75,47.4,11.98,2.09,1.18,24),(69.25,47.4,11.98,2.09,1.18,24),(37,26.4,15.08,2.36,1.32,14)]:
 # 每一跨以带三角孔的闭合实体建模，端部精确止于横桁架。
 ys=seq(7,7.32,cy0) if span>30 else [29.3,37,44.7]
 def zz(y):return lo+rise*((y-cy0)*2/span)**2
 for y0,y1 in zip(ys,ys[1:]):
  a=y0+.052;b=y1-.052
  def bot(y):return zz(y0)+(zz(y1)-zz(y0))*(y-y0)/(y1-y0)-deep+.065
  def top(y):return zz(y)-.075
  ys2=seq(9,(b-a)/8,(a+b)/2)
  q=[(y,bot(y)) for y in ys2]+[(y,top(y)) for y in ys2[::-1]]
  holes=[]
  for j in range(7):
   l,c,r=ys2[j:j+3];l+=.103;r-=.103
   if j%2==0:holes.append([(l,bot(l)+.064),(r,bot(r)+.064),(c,top(c)-.061)])
   else:holes.append([(l,top(l)-.064),(r,top(r)-.064),(c,bot(c)+.061)])
  for x in seq(6,2.05,-166.6):s.add('檐下网架/纵向桁架',extr(q,-.033,.033,holes)+tilt(90,0,90),'95a4aa',x,0,0)
# 北面五环在近景为平面宽边带，保留旧支座中心，改为扁平环形截面。
g=Scene('19 体育馆')
for i,k in zip([4603,4605,4607,4608,4610],['297fbc','272f36','bd263e','e6b43b','22755b']):
 change(i,k);changes[i]=changes[i].replace('torus(2.17,.178,segs=48)',pipe(2.325,1.994,.356,80))
for i in [4581,4582,4583]:change(i,'6896ac')
for i in [4587,4588]:change(i,'87b6ce')
for i in [4584,4589,4590,4591,4594,4595,4596,4597]:change(i,'d5deda')
for i in [4579,4580,4585,4586]:change(i,'a2b2bc')
# 近景中横窗下方可见的外机及设备搁板
for x in [-139.7,-138.2,-136.7]:
 g.b('北幕墙/设备搁板','82939b',(x,-61.921,18.326),(1.45,.598,.068))
 g.add('北幕墙/室外机',roundbox(1.16,.432,.783,.045),'e7e6dd',x,-61.947,18.7515)
 g.add('北幕墙/风扇',cyl(.298,.027,40)+tilt(90),gray,x+.154,-61.7175,18.764)
 for r in (.092,.175,.246,.303):g.add('北幕墙/风扇',pipe(r,r-.013,.017)+tilt(90),white,x+.154,-61.6955,18.764)
 for a in [0,45,90,135]:g.add('北幕墙/风扇',box(.624,.016,.014)+tilt(0,a),white,x+.154,-61.679,18.764)
 for i in range(6):g.b('北幕墙/检修口','b0bec2',(x-.392,-61.721,18.63+i*.038),(.173,.02,.015))
# 食堂保留柱距和窗口。沿既有风管增设红色紧固环及黑色支管，按视频补上桌面陈设。
h=Scene('03 餐英厅');change(1466,'c7ccc5')
for i in [1772,1774]:change(i,'b6c5cb')
for i in [1689,1692]:
 change(i,'272c32')
 for x,y,z in positions(base[i]):
  for u in range(6):h.add('首层/管道连接箍',pipe(.079,.064,.058,18)+tilt(0,90),'af4133',14.77+u*4.72,y,z)
for x in [17.63,28.29,38.95]:
 h.add('首层/横向支管',cyl(.046,18.7,16)+tilt(90),'353b3e',x,59.85,3.672)
 for y in [50.934,56.484,63.264]:
  h.add('首层/横向支管',cyl(.038,.084,14),'353b3e',x,y,3.76)
  h.add('首层/横向支管',pipe(.059,.046,.046,18)+tilt(90),'af4133',x,y+.38,3.672)
for j,(x,y,z) in enumerate(positions(base[1772])):
 if j%4==1 or j%7==6:continue
 for u in [-1,1]:
  if u>0 and j%3==0:continue
  xx=x+.128*u; yy=y+u*.493
  h.add('桌面/分格餐盘',roundbox(.298,.39,.026,.032),'83969d',xx,yy,1.028)
  for a,b,w,d in [(-.05,0,.163,.341),(.087,-.089,.089,.155),(.087,.089,.089,.155)]:
   h.add('桌面/分格餐盘',roundbox(w,d,.005,.018),'cdd7d7',xx+a,yy+b,1.0435)
  for a in [-.012,.012]:h.b('桌面/筷子','b28a60',(xx-.038,yy+a,1.0495),(.179,.007,.007))
 if j%3:
  h.add('桌面/水杯',cyl(.048,.181,20),'7b9ca6',x,y,1.1055);h.add('桌面/杯盖',cyl(.051,.023,20),'b44a38',x,y,1.2075)
# 按相邻构件的包围尺寸裁短搭接。保留门窗、梁、吊杆及设备的数量和分组。
def fix(i,*edits):
 l=changes.get(i,base[i]);assert group(l).startswith('03 餐英厅/')
 for old,new in edits:
  assert old in l,(i,old);l=l.replace(old,new)
 changes[i]=l
# 首阶下沿与地坪顶面齐平，其余踏步沿用原厚度，保留原顶标高。
steps=positions(base[1397]);sx,sy,sz=steps[0]
fix(1397,(pts(steps),pts(steps[1:])))
h.b('首层/后部折梯/起步','918980',(sx,sy,(sz+.1+.202)/2),(.25,1.66,sz+.1-.202))
fix(1572,('0.056,0.08','0.050,0.08'))
posts=positions(base[1572]);changes[1572]=changes[1572].replace(pts(posts),pts([(x+(.025 if i%3==2 else -.025 if i%3==0 else 0) if i<12 else x+(.025 if i%3==0 else -.025 if i%3==2 else 0),y,z) for i,(x,y,z) in enumerate(posts)]))
# 两块上亮按移动后的竖框净距重算，前后两面窗的编号方向相反。
panes=positions(base[1571]);uprights=positions(changes[1572]);centres=[]
for i,(x,y,z) in enumerate(panes):
 j=i//2*3+i%2
 a,b=uprights[j][0],uprights[j+1][0]
 assert abs(abs(a-b)-.995)<1e-6
 centres.append(((a+b)/2,y,z))
fix(1571,('0.964,0.048','0.945,0.048'),(pts(panes),pts(centres)))
fix(1570,('0.108,0.028','0.0905,0.028'),('70.936','70.92725'),('45.064','45.07275'))
fix(1605,('box(0.533,0.527,0.004)','box(0.533,0.527,0.004) | cut(box(0.5301,0.5241,0.008))'))
fix(1631,('0.121,0.317','0.1,0.317'))
fix(1684,(',49.24,',',49.5,'));fix(1685,(',49.24,',',49.5,'))
fix(1686,('0.009,0.425','0.009,0.4205'),('4.7025','4.70475'),(',48.78,',',49.04,'),(',49.7,',',49.96,'))
fix(1690,(',3.814)',',3.7725)'))
fix(1691,('0.038,0.95','0.038,0.999'),(',4.326)',',4.3015)'))
# 梁穿过窗上封板处，两侧板材各自作为独立实体，避免断开的壳。
omit.update((1694,1696))
for x,y,z in positions(base[1694])+[(15.1725,48.36,4.6865)]:
 end=x<16
 width,offset=(3.985,.5025) if end else (4.98,0)
 for a,b in [(-width/2,offset-.175),(offset+.175,width/2)]:
  h.b('取餐窗/梁侧封板','e5e2d9',(x+(a+b)/2,y,z),(b-a,.78,.457))
fix(1697,('0.18,2.47','0.112,2.47'),(',48.79,',',48.806,'))
fix(1698,('0.066,1.93','0.057,1.87'),(',48.895,2.06)',',48.8905,2.09)'))
fix(1699,('0.86,0.116','0.77,0.116'),(',49.09,',',49.135,'))
fix(1702,('0.026,0.056','0.026,0.006'),(',48.991,',',48.984,'))
fix(1716,('0.083,0.331','0.083,0.2535'),(',1.318)',',1.28175)'))
fix(1795,('0.661,0.22,0.295)','0.661,0.22,0.295) | cut(box(0.6491,0.25,0.2871))'))
fix(1796,('0.67,0.018,0.302)','0.67,0.018,0.302) | cut(box(0.6491,0.025,0.2871))'))
fix(1797,('cyl(0.0675,0.11,segs=12)','pipe(0.0675,0.065,0.11,segs=24)'))
# 独立设备示意。照片可辨外壳、投料口、排风圈、显示器、状态灯、接盘和台面。
kitchen=Scene('食堂设备');k=kitchen
st='b6c5cb';dk='283238';face='e2e6e5';steel='d0d9df';gr='22833e'
k.add('操作台',roundbox(1.59,1.32,.091,.026),'d3d1c2',0,-.19,-.0455)
k.add('操作台',roundbox(1.55,1.28,.022,.021),'879691',0,-.19,-.102)
for x in (-.287,.287):
 for y in (-.289,.289):k.add('机脚',cyl(.039,.065),dk,x,y,.0325)
k.add('机箱/下盖',roundbox(.683,.722,.036,.038),gray,0,0,.083)
k.add('机箱/主体',roundbox(.68,.68,.478,.033),'c0c9c8',0,.02,.34)
k.add('机箱/上盖',roundbox(.69,.726,.068,.034),steel,0,0,.613)
for x in [-.273,.273]:k.add('投料口/圆角边柱',roundbox(.136,.087,.478,.034),st,x,-.3635,.34)
k.b('投料口/上缘',face,(0,-.354,.476),(.41,.068,.206));k.b('投料口/暗腔','1b2328',(0,-.329,.237),(.41,.018,.272))
k.b('投料口/托板',gray,(0,-.38,.119),(.409,.084,.036));k.add('投料口/煎板',roundbox(.327,.11,.022,.019),'323638',0,-.393,.148)
k.b('投料口/翻板',dk,(0,-.436,.377),(.41,.096,.012));k.add('投料口/把手',cyl(.012,.374,16)+tilt(0,90),dk,0,-.515,.379)
for x in [-.169,.169]:k.b('投料口/把手',dk,(x,-.4935,.379),(.013,.019,.011))
k.b('投料口/绿色铭牌',gr,(0,-.392,.534),(.41,.008,.086))
letters=json.loads((D/'sign.json').read_text('utf8'))
for ch,u in zip('智能语音煎蛋机',seq(7,.054,0)):
 parts,dx,dy,w,h0=letters[ch];scale=.0455/max(w,h0)
 def points(p):return [((x-dx)*scale,(y-dy)*scale) for x,y in p]
 for a,holes in parts:k.add('投料口/铭牌字形',extr(points(a),0,.0018,[points(q) for q in holes])+tilt(90),white,u,-.396,.534)
# 左侧的扇罩、接料斜槽和狭长检修口
k.add('侧面/风扇',cyl(.091,.009,48)+tilt(0,90),dk,-.3445,-.067,.328)
for r in [.024,.041,.057,.073,.087]:k.add('侧面/风扇',pipe(r,r-.0028,.003,48)+tilt(0,90),st,-.3505,-.067,.328)
for a in [45,135]:k.add('侧面/护圈',box(.003,.222,.004)+tilt(a),st,-.3535 if a==45 else -.3565,-.067,.328)
for y in [-.158,.024]:
 for z in [.237,.419]:k.add('侧面/护圈',cyl(.009,.02,12)+tilt(0,90),gray,-.350,y,z)
k.b('侧面/检修口',dk,(-.347,-.226,.328),(.014,.069,.198));k.b('侧面/落料口',dk,(-.345,.112,.352),(.01,.141,.168))
for t in [-1,1]:k.b('侧面/落料口',st,(-.382,.112+t*.0755,.319),(.084,.009,.107))
k.add('侧面/落料口',box(.118,.130,.009)+tilt(0,-21),steel,-.407,.112,.246)
for z in [.139,.548]:k.b('侧面/密封条',dk,(-.344,.02,z),(.008,.606,.013))
# 控制屏与面板
k.add('机头/控制盒',roundbox(.624,.286,.165,.017),face,0,.039,.7295)
k.add('机头/触控边框',roundbox(.203,.032,.137,.01),dk,0,-.12,.728)
k.b('机头/显示屏','acdfea',(0,-.1375,.728),(.18,.003,.115))
for i,x in enumerate(seq(3,.053,0)):
 for j,z in enumerate(seq(3,.031,.728)):
  k.b('机头/触控键',['35bfba','de718b','f2bf51','408cb9'][(i+2*j)%4],(x,-.140,z),(.045,.002,.021))
for t in [-1,1]:
 k.add('机头/按钮',cyl(.02,.016,24)+tilt(90),gray,t*.164,-.112,.726);k.add('机头/按钮',pipe(.017,.0115,.004)+tilt(90),'57ec8b' if t<0 else 'e96548',t*.164,-.122,.726)
# 接料盘与浅碗
k.add('接盘',cyl(BOWL_R,.012,64),st,.05,-.601,.006)
k.add('接盘',pipe(BOWL_R,BOWL_R-.007,.069,64),steel,.05,-.601,.0465)
k.add('接盘',pipe(BOWL_R+.006,BOWL_R-.009,.006,64),st,.05,-.601,.084)
for x,y in [(-.023,-.567),(.128,-.606)]:
 k.add('接盘/煎蛋','sphere(1,segs=24) | scale(.072,.064,.009)','fff1cd',x,y,.021);k.add('接盘/蛋黄','sphere(1,segs=20) | scale(.029,.029,.011)','f6ab28',x,y,.041)
k.add('蛋壳碗',cyl(.122,.008,48),'86baae',-.565,-.212,.004)
for i in range(12):
 r=.122+(i+1)*.0055;k.add('蛋壳碗',pipe(r,r-.009,.013,48),'9ddbcc',-.565,-.212,.0145+.013*i)
k.add('蛋壳碗',pipe(.192,.178,.009,48),'c3e7d7',-.565,-.212,.1685)
for j in range(4):
 x=-.565+.065*cos(j*pi/2);y=-.212+.065*sin(j*pi/2)
 k.add('蛋壳碗/蛋壳','sphere(1,segs=16) | scale(.033,.034,.044)','f1d0ac',x,y,.052)
# 将增量移植到整校并从相同坐标裁出独立场景
new=f.lines()+s.lines()+g.lines()+h.lines()
old=[changes.get(i,l) for i,l in enumerate(base) if i not in omit]
allparts=old+new
assert all(group(base[i]).startswith(('03 餐英厅','19 体育馆','20 西田径场','21 西看台')) for i in omit|set(changes))
def select(prefixes):return [l for l in allparts if group(l).startswith(prefixes)]
def emit(name,ls):
 ids=[(re.search('name="(\\w+)"',l)[1] if l.startswith('inst(') else l.split(' ')[0]) for l in ls]
 assert len(set(ids))==len(ids)
 (D/(name+'.sculta')).write_text('units("m")\n'+'\n'.join(ls)+'\n',encoding='utf8',newline='\n')
 print(name,len(ls),sum(len(l.rsplit(',at=[',1)[1].split('],group=')[0].split('),(')) if l.startswith('inst(') else 1 for l in ls))
emit('Campus',allparts)
emit('Stand',select('21 西看台'))
emit('Gym',select('19 体育馆'))
emit('Field',select(('20 西田径场','21 西看台')))
emit('Hall',[l for l in select('03 餐英厅') if not any(k in group(l) for k in ('/楼上/','/入口实墙','/首层/门廊'))])
emit('Kitchen',kitchen.lines())
print('baseline changes',len(changes),'replaced',len(omit),'new',len(new))
