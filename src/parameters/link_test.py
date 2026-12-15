from route_test import get_boxes,LEVELS,cli,node
from pathlib import Path
import subprocess,json
C=get_boxes()
solids={};probes=[];labels=[]
def slab(group,x,z,y):
 found=[(i,e) for i,(b,e,n) in enumerate(C) if n==group and b[0]<x<b[3] and b[1]<-z<b[4] and abs(b[5]-y)<.008 and b[5]-b[2]>.15]
 assert len(found)==1,(group,x,z,y,found)
 i,e=found[0];key=f'p{i}';solids[key]=e;return key
def check(a,b,desc):
 probes.append(f'clearance({a},{b})');labels.append(desc)
for s,side,wing in [(-1,'西','09 西配楼'),(1,'东','10 东配楼')]:
 for f,y in enumerate(LEVELS[:7],1):
  front=slab(side+'回廊/通行地面',s*27.35,41,y)
  check(front,slab('转角楼/门厅',s*27.35,37,y),f'{side}直廊 / L{f} / 转角楼')
  check(front,slab('本部/南楼/通行地面',s*27.35,45,y),f'{side}直廊 / L{f} / 南楼')
  check(front,slab(side+'回廊/外侧矩形间',s*32,41,y),f'{side}直廊 / L{f} / 外侧矩形间')
  if f<=5:
   back=slab(wing+'/通行地面',-27.5 if s<0 else 26,-1.06,y)
   check(back,slab('北座/横廊',s*22,-1.06,y),f'{side}短廊 / L{f} / 北楼')
   check(back,slab(wing+'/通行地面',s*34,-1.06,y),f'{side}短廊 / L{f} / 配楼')
src=chr(10).join(['units("m")']+[k+' = '+v for k,v in solids.items()]+probes)
Path('LinkTest.sculta').write_text(src,encoding='utf8')
r=subprocess.run([node,cli,'eval','--strict','--scene','LinkTest.sculta'],capture_output=True,check=True)
Path('LinkTest.log').write_bytes(r.stdout)
rows=[v for v in r.stdout.decode().splitlines() if 'query: clearance' in v]
assert len(rows)==len(labels)==62
for k,row,p in zip(labels,rows,probes):
 assert p in row.replace(' ','') and 'CONTACT (min_dist=0.0000' in row,(k,row)
Path('linkcheck.json').write_text(json.dumps(dict(interfaces=48,side_rooms=14,results=dict(zip(labels,rows))),ensure_ascii=False,indent=2),encoding='utf8')
print(len(rows),'CONTACT')
