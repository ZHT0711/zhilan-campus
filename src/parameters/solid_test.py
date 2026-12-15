import json,struct,collections
from pathlib import Path
from route_test import get_boxes,subprocess,node,cli
report={}
for file,buildings in [('Campus',['办公楼','图书馆']),('Office',['办公楼']),('Library',['图书馆'])]:
 b=Path(file+'.glb').read_bytes();l=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+l]);N=g['nodes']
 def read(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];fmt='<'+{5123:'H',5125:'I',5126:'fff',5121:'B'}[a['componentType']]
  start=l+28+v.get('byteOffset',0)+a.get('byteOffset',0)
  return [struct.unpack_from(fmt,b,start+j*v.get('byteStride',struct.calcsize(fmt))) for j in range(a['count'])]
 for building in buildings:
  parent=next(n for n in N if n['name']=='02 '+building)
  children={N[i]['name']:N[i] for i in parent['children']}
  assert not {'直翼','折翼'}&children.keys()
  assert len(children['连续主体']['children'])==1
  for group in ['连续主体','通长屋面']:
   n=N[children[group]['children'][0]];p,=g['meshes'][n['mesh']]['primitives'];V=read(p['attributes']['POSITION']);I=[V[i] for i, in read(p['indices'])]
   edges=collections.Counter();adj=collections.defaultdict(set)
   for j in range(0,len(I),3):
    u,v,w=I[j:j+3]
    for a,c in [(u,v),(v,w),(w,u)]:edges[tuple(sorted([a,c]))]+=1;adj[a].add(c);adj[c].add(a)
   todo=[I[0]];seen=set()
   while todo:
    k=todo.pop()
    if k not in seen:seen.add(k);todo.extend(adj[k]-seen)
   assert len(seen)==len(adj) and set(edges.values())=={2}
   report[file+building+group]=dict(vertices=len(seen),triangles=len(I)//3,components=1,open_edges=0)
C=get_boxes();pitch=next(e for b,e,n in C if n.startswith('35 ') and b[3]-b[0]>43);dorm=next(e for b,e,n in C if n.startswith('14 东区') and b[3]-b[0]>49 and b[5]-b[2]>19)
source='units("m")\na = '+pitch+'\nb = '+dorm+'\nclearance(a,b)'
q=subprocess.run([node,cli,'eval','--strict','--scene','-'],input=source.encode(),capture_output=True,check=True).stdout.decode()
report['court']=next(line for line in q.splitlines() if 'query:' in line);assert 'CLEAR min_dist=' in report['court'] and float(report['court'].split('min_dist=')[1].split()[0])>=.825
assert json.loads(Path('after.json').read_text(encoding='utf8'))['intersections']==0
Path('solidcheck.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(report)
