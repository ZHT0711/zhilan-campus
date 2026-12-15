from pathlib import Path
import json,struct,subprocess,re
from rebuild import node,cli
def data(n):return json.loads(Path(n+'.json').read_text(encoding='utf8'))
def scan(n):
 raw=Path(n+'.glb').read_bytes()
 assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
 ns=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])['nodes']
 names={v['name']:v for v in ns if 'children' in v}
 assert not any('钟面' in k or '教学组团 · 后楼' in k for k in names)
 if n in ['Campus','Gate','Emblem']:
  badge=names['芷兰校徽']
  counts={ns[i]['name']:len(ns[i]['children']) for i in badge['children']}
  assert counts=={'上弧校名':31,'下弧校名':42,'中心标志':4,'徽座':5},counts
 if n in ['Campus','Block','Annex','North']:
  roof=names['北座']
  assert {ns[i]['name'] for i in roof['children']}=={'横廊','屋面'}
  assert len(names['屋面']['children'])>=6
 if n in ['Campus','Gate','Title']:
  assert {ns[i]['name'] for i in names['金字']['children']}==set('常德芷兰实验学校')|{'背架'}
 if n in ['Campus','Block','Annex']:
  for w in ['09 西配楼','10 东配楼']:
   assert {ns[i]['name'] for i in names[w]['children']}=={'通行地面','教室与外廊','侧接短廊','屋面'}
 if n in ['Campus','FrontLinks','Block']:
  for k in ['西回廊','东回廊']:
   assert {ns[i]['name'] for i in names[k]['children']}=={'通行地面','直廊窗带','屋面','外侧矩形间'}
 return sum('mesh'in node for node in ns)
report={n:scan(n) for n in ['Campus','Block','Gate','Emblem','North','Annex','Title']}
lines=Path('Gate.sculta').read_text(encoding='utf8').splitlines()
base=next(v for v in lines if '芷兰校徽/徽座' in v)
source='\n'.join([lines[0],lines[1],base,'clearance(p0,'+base.split()[0]+')'])
r=subprocess.run([node,cli,'eval','--strict','--scene','-'],input=source.encode(),capture_output=True,check=True)
q=next(v for v in r.stdout.decode().splitlines() if 'query:' in v)
assert 'TOUCH' in q or 'min_dist=0.0000' in q,q
report['mount']=q
assert not data('checks')['Emblem']['warnings']
assert len(data('silhouettes'))==8 and min(data('silhouettes').values())>.97
routes=data('routes')
assert not routes['errors'] and routes['walk']==1680 and routes['floor']==7374
assert len(routes['loop_points'])==6
for loop in routes['loop_points']:
 for s in (-1,1):
  assert [s*27.35,38.25] in loop and [s*27.35,44.39] in loop
assert not data('checks')['FrontLinks']['warnings'].get('PART_INTERSECTION')
report['FrontLinks']=scan('FrontLinks')
assert report['FrontLinks']==758
from route_test import get_boxes
solids=get_boxes()
for s,side in [(-1,'西'),(1,'东')]:
 windows=[b for b,e,n in solids if n==side+'回廊/直廊窗带']
 assert windows and all(25.62<=s*(b[0]+b[3])/2<26.01 for b in windows),side
print(report)
Path('detailcheck.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
