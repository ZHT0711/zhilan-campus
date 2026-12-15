from gate_profile import *
from rebuild import node,cli
import subprocess,re,struct
# Verify both notches are open in the middle of the solid and at either end.
# Test material at the diagonal span and at both arms of the Z.
source=['units("m")','body = '+profile()];wanted=[]
for y in (-5.96,0,5.96):
 for x,z,inside in [(-16,11.7,True),(-12.9,10.56,False),(-12.9,9.21,True),(-8.09,10.13,False),(-8.09,11.92,True),(-10.26,10.12,True),(5,9,True),(5,10.42,False)]:
  q='q'+str(len(wanted));source.extend([q+' = box(.16,.12,.16,at='+vec((x,y,z))+')','clearance(body,'+q+')']);wanted.append(inside)
Path('FoldProbe.sculta').write_text('\n'.join(source))
r=subprocess.run([node,cli,'eval','--strict','--scene','FoldProbe.sculta'],capture_output=True,check=True)
rows=re.findall(r'query: clearance\(body, q(\d+)\): (\w+)',r.stdout.decode())
print(rows[:8]);assert len(rows)==len(wanted)
assert all((res!='CLEAR')==wanted[int(i)] for i,res in rows)
for key in ['Campus','Gate','Fold']:
 raw=Path(key+'.glb').read_bytes();ns=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])['nodes']
 shape=next(n for n in ns if n.get('name')=='Z形通长门楣')
 assert sum('mesh' in ns[j] for j in shape['children'])==45
checks=json.loads(Path('checks.json').read_text())
for n in ('Fold','Soffit'):assert not checks[n]['warnings'].get('PART_INTERSECTION')
assert checks['Gate']['parts']+checks['Gate']['instances']==1061
# v14 replaces ten roof/cap pieces with one skin and four flashings.
for file in ('Gate','Campus'):
 raw=Path(file+'.glb').read_bytes();ns=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])['nodes']
 roof=next(n for n in ns if n.get('name')=='屋面压边')
 assert len(roof['children'])==5
for file in ['Gate','Campus']:
 raw=Path(file+'.glb').read_bytes();ns=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])['nodes']
 assert len(next(n for n in ns if n.get('name')=='题签残存笔画')['children'])==12
Path('foldcheck.json').write_text(json.dumps(dict(probes=rows,expected_inside=wanted,section_vertices=len(outline()),dimensions_m=[RIGHT-LEFT,2*FACE],sections=[-5.96,0,5.96],source='gate.jpg / redgate.jpg / aerial.jpg',surveyed=False),indent=2))
