from route_test import *
C=get_boxes()
# Along the new passage, a one-metre-wide uninterrupted route from plaza to courtyard.
box=(-6.04,-57.42,.158,-5.04,-44.41,2.21)
probes=['units("m")','q = box(1,13.01,2.052) | move(-5.54,-50.915,1.184)']
for i,(b,e,n) in enumerate(C):
 if all(b[k]<box[k+3]+.03 and b[k+3]>box[k]-.03 for k in range(3)):
  probes.extend([f'a{i} = '+e,f'clearance(q,a{i})'])
Path('CultureTest.sculta').write_text('\n'.join(probes),encoding='utf8')
r=subprocess.run([node,cli,'eval','--strict','--scene','CultureTest.sculta'],capture_output=True,check=True)
Path('CultureTest.log').write_bytes(r.stdout)
rows=re.findall(r'query: clearance\(q, a(\d+)\): (\w+)',r.stdout.decode());assert len(rows)==(len(probes)-2)//2
errors=[(C[int(i)][2],C[int(i)][0]) for i,t in rows if t!='CLEAR']
print('gallery clearance',len(rows),errors[:3]);assert not errors
assert any('文化长廊/柱联' in n and 'box' in e for b,e,n in C)
