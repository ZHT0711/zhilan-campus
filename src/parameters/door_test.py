from route_test import *
C=get_boxes();queries=[];coords=[];src=['units("m")']
# Insert transform maps (local x,z) to (27-z,-58+x). Test inside faces with leaves closed.
for sign,ids in [(-1,(1,3,5,7)),(1,(0,2,4,6))]:
 for i in ids:coords.append((sign*11.945,-1.72-sign*series(8,4.15)[i],1.43,1.44))
coords.extend([(0,-18.465,1.44,1.45),(-4.87,15.16,1.44,1.36),(.23,15.16,1.44,1.36)])
used=set()
for i,(x,z,w,d) in enumerate(coords):
 p=27-z;q=58-x
 src.append(f'q{i} = box'+vec((d,w,2.02))+' | move'+vec((p,q,1.242)))
 for j,(b,e,n) in enumerate(C):
  if not n.startswith('03 ') or b[3]<p-d/2-.06 or b[0]>p+d/2+.06 or b[4]<q-w/2-.06 or b[1]>q+w/2+.06 or b[2]>2.3 or b[5]<.18:continue
  if j not in used:src.append(f'o{j} = '+e);used.add(j)
  queries.append(f'clearance(q{i},o{j})')
Path('DoorTest.sculta').write_text('\n'.join(src+queries),encoding='utf8')
r=subprocess.run([node,cli,'eval','--scene','--strict','DoorTest.sculta'],capture_output=True,check=True);Path('DoorTest.log').write_bytes(r.stdout)
rows=re.findall(r'query: clearance\(q(\d+), o(\d+)\): (\w+)',r.stdout.decode());assert len(rows)==len(queries) and len({i for i,j,k in rows})==11
issues=[(i,C[int(j)][2],C[int(j)][0]) for i,j,k in rows if k!='CLEAR'];print('door approaches',len(coords),'queries',len(rows),'issues',len(issues),issues[:4]);assert not issues
