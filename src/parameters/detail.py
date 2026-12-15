from site_source import *
from route_test import ring
def make_details():
 parts.clear();assemble()
 for key,prefix,angle in [('Stand','21 西看台',-90),('NorthCourt',('16 ','17 '),0),('Auxiliary','18.',0),('Office','02 办公楼',-31),('Library','02 图书馆',31),('Chengyun','04 乘云楼',0),('Gate','23 南门',0),('Emblem','23 南门/芷兰校徽',0),('Fold',('23 南门/Z形','23 南门/芷兰校徽'),0),('Soffit','23 南门/雨棚',0),('Gym','19 体育馆',180),('Track',('19 体育馆','20 西田径场','21 西看台','22 篮排球区'),0),('Water','26 躬行桥',0),('Pavilion','25 亭榭',0),('Dorm','14 ',0)]:
  region=[p for p in parts if p[0].startswith(prefix) and (key!='Pavilion' or p[3][0]<89)]
  if key=='Soffit':region=[(s,e+' | rot(180,0,0)',k,(x,-y,-z),a) for s,e,k,(x,y,z),a in region]
  assert region,key
  write(key,region,spin=angle)
 gym=[p for p in parts if p[0].startswith('19 体育馆/')]
 # These cutaways retain campus coordinates; the preset-only Gym preview
 # above is rotated, so it cannot be reused as an independent web asset.
 write('GymOpen',[p for p in gym if '/馆内/' in p[0] and '屋架' not in p[0]])
 write('GymRoof',[p for p in gym if '/馆内/屋架' in p[0]])
 write('StandBase',[p for p in parts if p[0].startswith('21 西看台')])
 school=[p for p in parts if p[0].startswith(('09 西配楼','10 东配楼','本部/','西玻璃廊桥/','东玻璃廊桥/','北座/','07 北座/','东回廊/','西回廊/','转角楼/','29 主楼内院/'))]
 write('Block',school)
 write('FrontLinks',[p for p in school if p[0].startswith(('东回廊/','西回廊/'))])
 # Build a single complete L1-L2 flight pair per corner for an unobstructed section.
 from campus_source import stairwell
 from rear_stairs13 import rear_stair_level
 original=list(parts);parts.clear()
 def front_pair():
  for axis in (-20.24,20.24):stairwell(LEVELS[0],LEVELS[1],axis)
 insert('本部',front_pair,0,50)
 for axis in NORTH_BAYS:
  m=Mesh(True,'北座/横廊/'+('西北' if axis<0 else '东北')+'上行楼梯')
  for f in (0,1):rear_stair_level(m,f,axis,LEVELS[:2],mirror=axis>0)
 stairs=list(parts);parts[:]=original
 decks=[p for p in school if ('通行地面' in p[0] or '横廊' in p[0] or p[0]=='转角楼/门厅')
        and not p[0].startswith('29 ') and '上行楼梯' not in p[0] and p[1].startswith('box(')
        and float(p[1].split(')',1)[0].split(',')[2])<=.36
        and (-.2<p[3][2]<.14 or 3.18<p[3][2]<3.37)]
 write('FourStairs',stairs+decks)
 write('RearStairs',[p for p in stairs if '上行楼梯' in p[0]])
 front=[p for p in stairs if '双跑楼梯' in p[0] and p[3][0]<0]
 landing=[p for p in decks if p[0].startswith('本部/') and -.2<p[3][2]<.14]
 assert landing,'The photo-style stair cutaway must retain its real landing floor'
 write('FrontStairDetail',front+landing)
 write('Annex',[p for p in school if p[0].startswith(('09 西配楼','10 东配楼','北座/','07 北座/'))])
 write('Title',[p for p in parts if p[0].startswith('23 南门/金字')])
 write('Tablet',[p for p in parts if '文化长廊/匾额' in p[0]])
 garden=[p for p in school if p[0].startswith('29 主楼内院/')]
 write('Court',garden)
 write('Poet',[p for p in garden if '屈原石像' in p[0] or '题刻与基座' in p[0]])
 write('Pond',[p for p in garden if p[0]!='29 主楼内院/通行地面' and '树池与绿篱' not in p[0] and '地坪分缝' not in p[0]])
 write('North',[p for p in school if p[0].startswith(('北座/','07 北座/'))])
 write('Yard',[p for p in school if not p[0].startswith(('09 西配楼','10 东配楼','本部/','转角楼/','东回廊/','西回廊/'))])
 write('Bridges',[p for p in school if p[0].startswith(('西玻璃廊桥/','东玻璃廊桥/','北座/','07 北座/','转角楼/','东回廊/','西回廊/'))])
 write('West',[p for p in school if p[0].startswith('西玻璃廊桥/')],spin=-90)
 parts.clear();insert('本部',lambda:southhall(2),0,50);sides(2)
 # Include exposed south facade from the same floor. Omit ceiling lights on the cut.
 parts.extend(p for p in school if '01 主楼/教学层' in p[0] and 6.65<p[3][2]<10.2)
 parts.extend(p for p in school if '01 主楼/立面与屋顶' in p[0] and p[3][2] in (15.795,) and p[3][1]<-55 and p[1].startswith('box'))
 parts[:]=[(nm,(e+' | scale(1,1,'+num(3.3/(17.75))+')' if w in (15.795,) else e),k,(u,v,8.57 if w in (15.795,) else w),a) for nm,e,k,(u,v,w),a in parts if w<10.1 or w in (15.795,)]
 write('Circuit',parts)
 m=Mesh(True,'示意线/三层步行净空轴线')
 r=ring(2);y=LEVELS[2]+.032
 for idx,((a,b),(c,d)) in enumerate(zip(r,r[1:])):
  m.beam((a,y,b),(c,y,d),.56,'f68e31',.027)
  m.cyl(a,y+.0136,b,.429,.02,'be4d22',20)
  m.cyl(a,y+.0336,b,.245,.01,'fff6e1',20)
 write('Route',parts)
if __name__=='__main__':make_details()
