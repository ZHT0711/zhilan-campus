from campus_source import *
from lettering import nameplate
# Aperture groups read west to east on aerial.jpg. They are not room counts.
_DORM_GROUPS={'13':(2,4,4,4,2),'14':(2,4,4,2),'15':(10,)}
# Dark bands on map0_18, in fractions of local roof length, relative to centre.
# For 17 the origin is the middle of the N-S wing and local +X is south.
_DORM_BANKS={
 '13':((-.47,-.30),(-.20,-.10),(.10,.36)),
 '14':((-.46,-.055),(.08,.17)),
 '15':((-.46,-.14),(-.03,.46)),
 '16':((-.05,.25),),
 '17':((-.465,.05),),
}
_DORM_COVERS={'13':-.02,'14':.37,'15':-.085,'16':-.21,'17':.24}


def _dorm_pane(m,x,bottom,face,width,height,panes,tint='506673'):
 # Place the glazing against the backing, with the sill and muntins on
 # separate faces. A transom fits the gaps between the verticals.
 y=bottom+height/2
 m.box(x,y,face+.034,width,height,.068,tint)
 m.box(x,bottom-.033,face+.078,width,.066,.156,al)
 if not panes:return
 pitch=width/panes
 for a in series(panes-1,pitch,x):m.box(a,y,face+.083,.056,height,.03,S)
 for i,a in enumerate(series(panes,pitch,x)):
  left=a-pitch/2+(.028 if i else 0)
  right=a+pitch/2-(.028 if i<panes-1 else 0)
  m.box((left+right)/2,y+.23*height,face+.083,right-left,.054,.03,S)


def _dorm_terrace(m,w,d,h,roof):
 m.box(0,h+.066,0,w,.132,d,roof)
 for side in (-1,1):
  m.box(0,h+.403,side*(d-.17)/2,w,.542,.17,W)
  m.box(side*(w-.17)/2,h+.403,0,.17,.542,d-.34,W)


def _north_wing(m,code,w,d,h,f,roof):
 # Same counts and opening centres as v13. Trim overlapping slab,
 # window, parapet and post solids to their actual contact planes.
 gallery=code=='17';depth=1.89 if gallery else 0
 n=max(2,round((w-.74)/3.72));pitch=(w-.74)/n;fh=h/f
 face=d/2-depth
 m.box(0,h/2,-depth/2,w,h,d-depth,W)
 _dorm_terrace(m,w,d,h,roof)
 if code=='16':
  for a in series(n,pitch):m.box(a-pitch/2,h/2,face+.081,.22,h,.162,W)
 for j in range(f):
  y=j*fh
  if gallery:
   m.box(0,y+.08,(d-depth)/2,w,.16,depth,W)
   for a in series(n+1,pitch):m.box(a,y+fh/2+.08,d/2-.24,.31,fh-.16,.43,W)
  for i,a in enumerate(series(n,pitch)):
   if gallery:
    _dorm_pane(m,a+.45,y+1.135,face,pitch*.55,1.75,2)
    m.box(a-pitch*.32,y+1.3175,face+.035,.836,2.315,.07,'414745')
    if j:
     width=pitch-.31
     m.box(a,y+.57,d/2-.205,width,.82,.144,B)
     m.box(a,y+1.243,d/2-.213,width,.047,.05,S)
     m.box(a,y+1.09975,d/2-.213,.034,.2395,.041,S)
   else:
    tint=rng.choice(['495b68','4a6166','66757c'])
    _dorm_pane(m,a,y+fh*.285,face,pitch*.77,fh*.55,3 if w>16 else 0,tint)
    cap=.095 if code=='16' else .07
    width=pitch*(.82 if code=='16' else .8)
    m.box(a,y+fh*.835+cap/2,face+.066,width,cap,.132,'f2f0eb')
   m.box(a,y+2.01,-d/2-.06,pitch*.72,1.89,.12,'576873')
   m.box(a,y+2.01,-d/2-.132,.064,1.89,.024,al)
  for side in (-1,1):
   for a in (-2.24,2.24):m.box(side*(w/2+.02325),y+1.998,a,.0465,1.91,1.87,'58717c')



def _dorm_front(m,code,w,d,h,f,roof):
 # Keep the v13 random stream and the unobserved rear window grid intact.
 original=max(2,round((w-.74)/3.72))
 back_pitch=(w-.74)/original
 groups=_DORM_GROUPS[code]
 fh=h/f
 colors=['7a8192','d1c7a5','ca9385','586478']
 palette=[[]]+[[rng.choice(colors) for i in range(3*((original+1)//2))] for j in range(1,f)]
 for j in range(f):
  for a in series(original,back_pitch):
   m.box(a,j*fh+2.01,-d/2-.06,back_pitch*.72,1.89,.12,'576873')
   m.box(a,j*fh+2.01,-d/2-.135,.064,1.89,.03,al)
 if code=='15':
  # Ten dark groups in each of the three visible upper rows. The same rhythm
  # below the occluding roof and the shallow reveals are estimates.
  recess=.36
  m.box(0,h/2,-recess/2,w,h,d-recess,W)
  _dorm_terrace(m,w,d,h,roof)
  pitch=(w-3.2)/sum(groups)
  for s in (-1,1):
   m.box(s*(w/2-.80),h/2,d/2-recess/2,1.60,h,recess,W)
   m.box(s*(w/2-.32),h/2,d/2+.06,.44,h,.12,'d4d8d7')
  for j in range(f):
   y=j*fh
   lower,upper=.92,fh-.59
   for lo,hi in [(0,lower),(upper,fh)]:
    m.box(0,y+(lo+hi)/2,d/2-recess/2,w-3.2,hi-lo,recess,W)
   for a in series(sum(groups),pitch):
    _dorm_pane(m,a,y+lower+.066,d/2-recess,pitch*.8,upper-lower-.066,3,'526772')
    for s in (-1,1):
     m.box(a+s*.45*pitch,y+(lower+upper)/2,d/2-recess/2,.10*pitch,upper-lower,recess,W)
  return

 # 13 and 14: short end balconies, paired middle bays, inset joints.
 # 14 west return in U9: ~41/93 storey band, 55/99 eave and 6/99 stripe.
 # The dimensions on 13 are borrowed, including the fascia profile.
 depth=1.89
 wall=d/2-depth
 blue='6384b4'
 top=1.30; soffit=.60; band=.205; stripe=.13
 sill=1.22; slab=.29
 m.box(0,h/2,-depth/2,w,h,d-depth,W)
 m.box(0,h+.066,-depth/2,w,.132,d-depth,roof)
 m.box(0,h+.403,-d/2+.085,w,.542,.17,W)
 for s in (-1,1):
  m.box(s*(w/2-.085),h+(.132+top)/2,(-depth+.17)/2,.17,top-.132,d-depth-.17,W)
  m.box(s*(w/2+.006),h+stripe,-depth/2,.012,band,d-depth,blue)
 n=sum(groups); pitch=w/n; gap=pitch*.38; offset=0
 for q,count in enumerate(groups):
  start=-w/2+offset*pitch
  end=start+count*pitch
  l=start+(gap/2 if q else 0)
  r=end-(gap/2 if q<len(groups)-1 else 0)
  mid=(l+r)/2; span=r-l; bay=span/count
  edge=d/2+(.19 if q in (0,len(groups)-1) else .55)
  front=(edge+wall)/2; reach=edge-wall
  # Narrow, set-back separator between adjacent projecting groups.
  if q:
   m.box(start,h/2,wall+.09,gap,h,.18,'bdc5ca')
   m.box(start,h+top/2,wall+.09,gap,top,.18,W)
   m.box(start,h+stripe,wall+.186,gap,band,.012,blue)
  m.box(mid,h+(.132-soffit)/2,front,span,.132+soffit,reach,W)
  m.box(mid,h+(top+.132)/2,edge-.095,span,top-.132,.19,W)
  m.box(mid,h+stripe,edge+.006,span,band,.012,blue)
  for s in (-1,1):
   a=mid+s*(span/2-.084)
   m.box(a,h+(top+.132)/2,front-.095,.168,top-.132,reach-.19,W)
   trim=.192 if (s<0 and q) or (s>0 and q<len(groups)-1) else 0
   m.box(mid+s*(span/2+.006),h+stripe,front+trim/2,.012,band,reach-trim,blue)
  for j in range(f):
   y=j*fh
   # Full-height return behind the aperture, then a solid wrap at sill height.
   lo=y-(slab if j else 0); hi=y+.13
   m.box(mid,(lo+hi)/2,front,span,hi-lo,reach,W)
   m.box(mid,y+(.13+sill)/2,edge-.085,span,sill-.13,.17,'e5e8e7')
   ceiling=y+fh-(soffit if j==f-1 else slab)
   rise=ceiling-(y+.13)
   for s in (-1,1):
    a=mid+s*(span/2-.084)
    m.box(a,y+.13+rise/2,wall+.285,.168,rise,.57,W)
    m.box(a,y+(.13+sill)/2,(wall+.57+edge-.17)/2,.168,sill-.13,reach-.74,W)
   if count==4:
    m.box(mid,y+.13+rise/2,front-.085,.17,rise,reach-.17,W)
    for k in range(8):
     m.box(mid+.25,ceiling-.18-k*.091,edge-.28,.33,.033,.042,al)
   # 14 west end, two lower grilles visible from the side (user_refs/9).
   if code=='14' and not q and j<2:
    z0=wall+.57; z1=edge; y0=y+sill
    for a in series(10,(z1-z0)/10,(z0+z1)/2):
     m.box(l+.036,(y0+ceiling)/2,a,.032,ceiling-y0,.028,'bac5c7')
    for v in (.20,.74):
     m.box(l+.064,y0+v*(ceiling-y0),(z0+z1)/2,.024,.03,z1-z0,'bac5c7')
    if j==0:
     for a in series(4,.30,(z0+z1)/2):
      for sign in (-1,1):
       bar=l+.099+.0115*sign
       m.beam((bar,y0+.58,a-.15*sign),(bar,y0+.93,a+.15*sign),.023,al)
   for i,a in enumerate(series(count,bay,mid)):
    _dorm_pane(m,a+.41,y+1.15,wall,bay*.52,1.66,2)
    m.box(a-bay*.305,y+1.31,wall+.035,.82,2.30,.07,'414745')
    if j and not i%2:
     m.box(a,y+2.74,edge-.58,2.53,.048,.045,al)
     for sh in (-1,1):
      m.box(a+sh*1.13,(ceiling+y+2.764)/2,edge-.58,.033,ceiling-y-2.764,.033,al)
     for k in range(3):
      m.box(a-.76+k*.66,y+2.316,edge-.58,.45,.80,.032,palette[j][(offset+i)//2*3+k])
    if j:
     m.cyl(a,lo-.035,edge-.56,.103,.035,brite,10)
  offset+=count


def building(index,x,z,w,d,h,f,ang=0,style='plain',roof=G):
 m=Mesh(1,index);m.origin(x,z,ang)
 code=index.split()[0]
 if (code,style) in (('16','rib'),('17','open'),('18.1','plain')):
  _north_wing(m,code,w,d,h,f,roof)
  _dorm_equipment(m,code,w,d,h)
  return
 if style=='dorm' and code in _DORM_GROUPS:
  _dorm_front(m,code,w,d,h,f,roof)
  _dorm_equipment(m,code,w,d,h)
  return
 depth=1.89 if style in ('open','dorm') else 0;fh=h/f
 m.box(0,h/2,-depth/2,w,h,d-depth,W)
 terrace(m,w,d,h,k=roof)
 n=max(2,round((w-.74)/3.72));pitch=(w-.74)/n
 eave_blue='6e8dbe';coping='f2f0eb'
 if depth:
  for a in series(n+1,pitch):m.box(a,h/2,d/2-.24,.31,h,.43,W)
 for j in range(f):
  y=j*fh
  if style=='dorm':
   m.box(0,y+.06,(d-depth)/2,w,.12,depth,W)
   for q in range(4):
    a=(q-1.5)*w/4;span=w/4-.49;edge=d/2+(.57 if q%2 else .19)
    m.box(a,y+.081,edge-.45,span,.162,.9,W)
    if j:
     m.box(a,y+.586,edge-.084,span,1.001,.168,'e2e5e5')
     m.box(a,y+1.1125,edge-.084,span,.052,.168,coping)
     for t in (-1,1):m.box(a+t*(span/2-.073),y+.612,edge-.73,.146,1.05,1.127,W)
     for u in series(3,span/3,a):m.cyl(u,y-.079,edge-.51,.115,.055,brite,10)
    if j==1 and q in (0,3):
     # The lower end bays have light metal guards in the entrance photograph.
     guard_x=a+(-1 if q==0 else 1)*(span/2-.91)
     for u in series(8,.16,guard_x):m.box(u,y+1.679,edge-.213,.026,1.08,.028,al)
     m.box(guard_x,y+2.236,edge-.213,1.19,.034,.041,al)
    if j==f-1:
     m.box(a,h+.14,edge-1,span,.28,2,W)
     m.box(a,h+.5,edge-.1,span,.45,.19,W)
     m.box(a,h+.385,edge-.001,span,.09,.008,eave_blue)
   if j==f-1:
    for t in (-1,1):m.box(t*w/2,h+.385,0,.008,.09,d-.39,eave_blue)
  elif depth:
   m.box(0,y+.08,(d-depth)/2,w,.16,depth,W)
   if j:
    m.box(0,y+.52,d/2-.205,w-1,.92,.144,B if style=='open' else W)
    m.box(0,y+1.243,d/2-.213,w-1,.047,.05,S)
    for a in series(n,pitch):m.box(a,y+1.09975,d/2-.213,.034,.2395,.041,S)
  for i,a in enumerate(series(n,pitch)):
   b=d/2-depth+.032
   if depth:
    pane(m,a+.45,y+2.01,b,pitch*.55,1.75,2)
    m.box(a-pitch*.32,y+1.32,b,.836,2.31,.07,'414745')
    if style=='dorm' and j and i%2==0:
     m.box(a,y+2.88,d/2-.37,2.85,.055,.05,al)
     for k in range(3):m.box(a-.86+k*.65,y+2.41,d/2-.37,.47,.9,.033,rng.choice(['7a8192','d1c7a5','ca9385','586478']))
   else:
    pane(m,a,y+fh*.56,b,pitch*.77,fh*.55,3,rng.choice(['495b68','4a6166','66757c']),w>16)
    if style=='blue' and j:
     m.box(a,y+.63,b+.06,pitch*.84,.9,.11,B,bevel=.045)
     m.box(a,y+1.3,b+.162,pitch*.87,.05,.058,S)
    if style=='rib' and j==0:m.box(a-pitch/2,h/2,b,.22,h,.26,W)
    if style=='rib':m.box(a,y+fh*.835+.058,b+.038,pitch*.82,.095,.133,coping)
    if code in ('18.1','18.2','18.3','18.4'):
     m.box(a,y+fh*.835+.041,b+.028,pitch*.8,.07,.1,coping)
   m.box(a,y+2.01,-d/2-.045,pitch*.72,1.89,.12,'576873')
   m.box(a,y+2.01,-d/2-.114,.064,1.89,.06,al)
  for s in [-1,1]:
   if d>9 and style!='dorm':
    positions=series(max(2,int((d-2)/3.6)),3.6) if code in ('18.5','18.6') else (-2.24,2.24)
    for a in positions:
     m.box(s*(w/2+.011),y+1.998,a,.071,1.91,1.87,'58717c')
     if code in ('18.5','18.6'):
      m.box(s*(w/2+.034),y+1.004,a,.116,.076,2.04,coping)

 _dorm_equipment(m,code,w,d,h)


def _dorm_equipment(m,code,w,d,h):
 banks=_DORM_BANKS.get(code,())
 if banks:
  tilt=12;sn,cs=sin(radians(tilt)),cos(radians(tilt))
  panel_rotation=' | rot'+vec((tilt,0,0))
  panel_w,panel_d,panel_t=2.62,2.40,.095
  center=.485
  # Wedge top follows the underside of the tilted panel, above the roof slab.
  foot_depth=.12
  def underside(p):return center-p*sn/cs-panel_t/(2*cs)
  for l,r in banks:
   count=max(1,round(((r-l)*w-panel_w)/2.86)+1)
   for a in series(count,2.86,(l+r)*w/2):
    for u in ((-1.65,1.65) if code=='17' else (-2.84,0,2.84)):
     m.add('box'+vec((panel_w,panel_d,panel_t))+panel_rotation,a,h+center,u,'435564')
     for seam in (-panel_w/6,panel_w/6):
      m.add('box(.018,2.4,.008)'+panel_rotation,a+seam,h+center+.0515*cs,u+.0515*sn,'6f8290')
     for offset in (-.82,.82):
      near,far=offset-foot_depth/2,offset+foot_depth/2
      support=[(-.132,-near),(-.132,-far),(-underside(far),-far),(-underside(near),-near)]
      m.add('extrude2d('+pts(support)+',-1.08,1.08) | rot(0,90,0)',a,h,u,'929c9f')
  # Low service covers occupy the open roof ends or the break in the banks.
  cover_x=_DORM_COVERS[code]*w
  m.box(cover_x,h+.303,0,1.56,.342,1.74,'d0cec4')
  m.box(cover_x,h+.503,0,1.76,.058,1.94,'8d9390')
 elif code.startswith('18.'):
  if code=='18.3':
   m.box(-w*.246,h+.148,d*.21,w*.42,.032,d*.48,'a76e63')
  elif code=='18.4':
   m.box(w*.225,h+.148,0,w*.47,.032,d*.83,'7189a3')
  elif code in ('18.5','18.6'):
   m.box(0,h+.15,0,w-.78,.036,d-1.06,'d5d4cb')
   for a in series(int((d-2)/4.2),4.2):m.box(0,h+.174,a,w-.78,.012,.045,'b2b4ad')
  else:
   for a in (-.22,.22):m.box(a*w,h+.203,-d*.08,w*.34,.142,d*.44,'929b9c')
dorm_angles={b['id']:b['recommended_mesh']['angle_deg'] for b in json.loads(Path('dormfit.json').read_text(encoding='utf8'))['buildings']}
def schools():
 for n,x,z,w,d in base:
  id=n.split(' ')[0]
  if id in ('05','06','07','11','12'):continue
  elif id in ('09','10'):
   from extensions import annex
   annex(n,x,z,w,d)
  elif id in ('13','14','15','16','17') or id.startswith('18.'):
   f=([6,6,3,2,1,1][int(id[-1])-1] if id.startswith('18.') else 4 if id in ('16','17') else 6)
   style='open' if id in ('17',) else 'dorm' if id in ('13','14','15') else 'rib' if id in ('16',) else 'plain'
   building(n,x,z,d if id=='17' else w,w if id=='17' else d,3.48*f,f,dorm_angles.get(id,0),style,'b5b4ad')
 m=Mesh(1,'14 阳台楼/题字');_,x,z,w,d=next(b for b in base if b[0].startswith('14 '));m.origin(x,z,dorm_angles['14']-90)
 # 纫芷苑 (U9 and public court record). Keep the original crop key in lettering.py.
 nameplate(m,'纫兰苑',-.41,16.31,w/2+.024,1.02,5.14)
 from angles_source import angles
 angles()
def east():
 from chengyun_source import chengyun
 chengyun()
def gate():
 from entry_source import entry
 entry()
 from court14 import court
 court(temporary=True)
if __name__=='__main__':
 insert('本部',mainblock,0,50);insert('03 餐英厅',dining,27,-58,-90)
 schools();east();gate();write('Buildings',parts)
