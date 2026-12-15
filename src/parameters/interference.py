from route_test import *
import itertools
def groupkey(n):
 k=n.split('/')[0]
 if k.startswith('02 ') or k.startswith('04 '):return '/'.join(n.split('/')[:2])
 if k.startswith('31 '):return n if '铺装' in n else None
 if k.startswith('市政'):return None
 return k
def run(C,fn):
 bins=collections.defaultdict(list);G=[groupkey(c[2]) for c in C];pairs=[]
 for i,(b,e,n) in enumerate(C):
  t=G[i]
  if not t:continue
  cells=list(itertools.product(range(floor(b[0]/5),floor(b[3]/5)+1),range(floor(b[1]/5),floor(b[4]/5)+1)))
  for j in sorted(set(j for c in cells for j in bins[c])):
   u=G[j]
   if t==u:continue
   a=C[j][0]
   if min(a[3],b[3])-max(a[0],b[0])>.012 and min(a[4],b[4])-max(a[1],b[1])>.012 and min(a[5],b[5])-max(a[2],b[2])>.012:pairs.append((i,j))
  for c in cells:bins[c].append(i)
 print('candidates',len(pairs),flush=True)
 out=collections.defaultdict(list)
 for k in range(0,len(pairs),1150):
  q=pairs[k:k+1150]
  src=['units("m")']+[f'_p{i} = '+C[i][1] for i in sorted(set(itertools.chain(*q)))]+[f'clearance(_p{i},_p{j})' for i,j in q]
  r=subprocess.run([node,cli,'eval','--strict','--scene','-'],input='\n'.join(src).encode(),capture_output=True)
  if r.returncode:raise RuntimeError(r.stderr.decode()[:500])
  data=re.findall(r'query: clearance\(_p(\d+), _p(\d+)\): (\w+)',r.stdout.decode())
  assert len(data)==len(q)
  for x,y,s in data:
   i,j=int(x),int(y)
   out[' + '.join(sorted([G[i],G[j]]))].append([s,i,j])
 report={'pairs':len(pairs),'intersections':sum(r[0]=='INTERSECTING' for a in out.values() for r in a),'groups':out}
 for g,a in sorted(out.items()):print(g,len(a),dict(collections.Counter(t[0] for t in a)))
 Path(fn+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
 print('intersections',report['intersections'])
if __name__=='__main__':run(get_boxes(),sys.argv[1])
