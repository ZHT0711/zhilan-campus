from court_source import *
from rebuild import node,cli
import subprocess,re
parts.clear();sculpt()
lines=['units("m")']
for i,(nm,e,k,pos,a) in enumerate(parts):
 lines.append(f'q{i} = '+e+' | move'+vec(pos))
for i in range(1,len(parts)):
 for j in range(i):
  if j==0 or i>=len(parts)-17 and j>=len(parts)-17:lines.append(f'clearance(q{i},q{j})')
src='\n'.join(lines)
Path('StoneBond.sculta').write_text(src,encoding='utf8')
pr=subprocess.run([node,cli,'eval','--strict','--scene','StoneBond.sculta'],capture_output=True)
assert pr.returncode==0,pr.stderr[:120]
s=pr.stdout.decode()
graph={i:set() for i in range(len(parts))}
for a,b,flag in re.findall(r'query: clearance\(q(\d+), q(\d+)\): (\w+)',s):
 if flag!='CLEAR':graph[int(a)].add(int(b));graph[int(b)].add(int(a))
seen={0};todo=[0]
while todo:
 for j in graph[todo.pop()]-seen:todo.append(j);seen.add(j)
for q in set(graph)-seen:
 print(q,parts[q][0],parts[q][1][:55],next((v for v in s.splitlines() if v.startswith('query: clearance(q'+str(q)+', q0)')),None))
print(len(seen),len(parts));print(s.splitlines()[1])
assert len(seen)==len(parts)
queries=len([v for v in lines if v.startswith('clearance')])
assert s.count('query: clearance(')==queries
Path('stonecheck.json').write_text(json.dumps(dict(parts=len(parts),connected_to_core=len(seen),queries=queries,isolated=[]),indent=2),encoding='utf8')
