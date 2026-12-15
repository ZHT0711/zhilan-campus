import json,re,subprocess,math
from pathlib import Path
from route_test import get_boxes
from rebuild import node,cli
src=Path('RoofSeams.sculta').read_text()
solids={expr for _,expr,_ in get_boxes()}
pairs=re.findall(r'^(after_\w+|before_\w+) = (box.*)$',src,re.M)
assert len(pairs)==24
boxes={}
for name,expr in pairs:
 if name.startswith('after_'):assert expr in solids,(name,expr)
 dims,pos=[list(map(float,s.split(','))) for s in re.findall(r'\(([^()]*)\)',expr)]
 boxes[name]=[(x-w/2,x+w/2) for x,w in zip(pos,dims)]
r=subprocess.run([node,cli,'eval','--strict','--scene','RoofSeams.sculta'],capture_output=True,check=True)
Path('RoofSeams.log').write_bytes(r.stdout)
rows=[s for s in r.stdout.decode().splitlines() if 'query: clearance' in s]
assert len(rows)==12
results=[]
for s in rows:
 a,b=re.search(r'clearance\((\w+), (\w+)\)',s).groups()
 version,joint=a[:-2].split('_',1)
 overlap=[round(min(y,v)-max(x,u),6) for (x,y),(u,v) in zip(boxes[a],boxes[b])]
 area=round(math.prod(x for x in overlap if x>0),6) if overlap.count(0)==1 and min(overlap)==0 else 0
 if version=='after':assert 'CONTACT (min_dist=0.0000' in s and area>0
 elif joint.endswith('outer'):assert 'CLEAR min_dist=0.1600' in s
 results.append(dict(version=version,joint=joint,overlaps=overlap,contact_area_m2=area))
assert sum(row['version']=='after' for row in results)==6
Path('roof-seams.json').write_text(json.dumps(results,indent=2))
print('6 roof joints verified against Campus.sculta and Sculta clearance')
