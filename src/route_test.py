from route_support import *
import re, subprocess,sys,collections
from route_support import node,cli
from rear_stair_probes import rear_stair_probes
def ring(f):
 z=54.86 if not f else 53.94
 t=[(27.35,52.08),(23.33,52.08),(23.33,z)] if f<2 else [(27.35,z)]
 t=[(FRONT_TURN,34.26),(FRONT_TURN,BACK),(FRONT_ENTRY,SOUTH)]+t
 return [(-24.45,5.08),(22.05,5.08),(22.05,34.26)]+t+[(-a,b) for a,b in reversed(t)]+[(-24.45,34.26),(-24.45,5.08)]
def probes():
 P=[]
 def add(i,x,z,y,w,d,kind):
  P.append((i,kind,x,z,y,w,d))
 def seg(i,a,b,y,w=1.2):
  x,z=a;u,v=b
  add(i,(x+u)/2,(z+v)/2,y,abs(u-x)+w,abs(v-z)+w,'walk')
  count=ceil(dist(a,b)/.5)
  for j in range(count+1):
   q=j/count
   add(i,x+q*(u-x),z+q*(v-z),y,.08,.08,'floor')
 for f in range(6):
  r=ring(f)
  for j,(a,b) in enumerate(zip(r,r[1:])):
   n=36 if {a[1],b[1]}=={BACK,SOUTH} else 1
   def pt(k):return tuple(x+(v-x)*k/n for x,v in zip(a,b))
   for k in range(n):seg(f'L{f+1}/ring{j+1}/{k}',pt(k),pt(k+1),LEVELS[f])
 for f in range(5):
  for idx,(s,edge,inner,cz,x) in enumerate([(-1,-26.5,-28.5,-1.06,-43),(1,25,27,-1.06,42)]):
   axis=NORTH_BAYS[idx]
   r=[(AXES[idx],5.08),(axis,5.08),(axis,cz),(edge,cz)]+[(edge+(inner-edge)*j/36,cz) for j in range(1,37)]+[(x,cz)]
   for j,(a,b) in enumerate(zip(r,r[1:])):seg(f'L{f+1}/annex{s}/{j}',a,b,LEVELS[f])
 P.extend(rear_stair_probes(NORTH_BAYS,AXES,LEVELS[:6],mirror_east=True))
 for f in range(7):
  y=LEVELS[f]
  if f==6:
   for s in (-1,1):
    x=s*FRONT_ENTRY
    seg(f'L7/wing{s}/entry',(x,53.94),(x,SOUTH),y)
    seg(f'L7/wing{s}/link',(x,SOUTH),(x,BACK),y)
    seg(f'L7/wing{s}/landing',(x,BACK),(x,34.26),y)
    seg(f'L7/wing{s}/hall',(x,34.26),(s*45,34.26),y)
  if f==6:seg('L7/cross',(-27.35,53.94),(27.35,53.94),y)
  for s in (-1,1):
   for q in (-1,1):
    x=s*20.24+.854*q
    seg(f'L{f+1}/door{s}_{q}',(x,54.86 if f==0 else 53.94),(x,50.807),y,.91)
   if f==6:continue
   rise=LEVELS[f+1]-y
   seg(f'L{f+1}/turn{s}',(s*20.24-.854,45.506),(s*20.24+.854,45.506),y+rise*.5,.96)
   for j in range(24):
    x=s*20.24+s*(.854 if j>=12 else -.854)
    z=50.115-j*.33 if j<12 else 46.485+(j-12)*.33
    for kind in ('walk','floor'):add(f'L{f+1}/stair{s}/{j+1}',x,z,y+(j+1)*rise/24,.91,.311 if kind=='walk' else .11,kind)
 for s in (-1,1):
  # Check the outer flight, intermediate platform, and return onto level two.
  for j in range(10):
   for k in ('walk','floor'):
    add(f'outer{s}/A{j}',s*(24.53+(j+.5)*.365),55.47,3.37-.171*(j+1),.347,1.1,k)
    add(f'outer{s}/B{j}',s*32.56,57.57+(j+.5)*.446,1.66-.1528*(j+1),1.1,.432,k)
  seg(f'outer{s}/turnA',(28.76*s,55.47),(32.56*s,55.47),1.66,1.08)
  seg(f'outer{s}/turnB',(32.56*s,55.47),(32.56*s,57.01),1.66,1.08)
  seg(f'outer{s}/access',(23.33*s,53.94),(23.33*s,55.47),3.37,1.08)
  seg(f'outer{s}/join',(23.33*s,55.47),(23.97*s,55.47),3.37,1.08)
 # Ground floor approaches from the cross passages and both side bridges.
 for s in [-1,1]:
  cx=-24.45 if s<0 else 22.05
  portal=-3.62 if s<0 else 2.67
  seg('garden/north'+str(s),(portal,5.08),(portal,10.4),.132)
  seg('garden/bend'+str(s),(portal,10.4),(s*9.65,10.4),.132)
  seg('garden/edge'+str(s),(9.65*s,10.4),(9.65*s,31.6),.132)
  seg('garden/bridge'+str(s),(cx,28.59),(s*9.65,28.59),.132)
  seg('garden/south'+str(s),(9.65*s,31.6),(0,31.6),.132)
 seg('garden/gateway',(0,54.86),(0,30.305),.132)
 add('garden/threshold',0,29.7,.183,1.2,.4,'walk')
 seg('garden/planks',(0,29.10),(0,24.07),.183)
 for i in range(39):add('garden/plank'+str(i),0,23.36+6.34*(i+.5)/39,.183,.08,.08,'floor')
 return P
def get_boxes():
 data=Path('Prototypes.log').read_text(encoding='utf8')
 bounds={int(i):[float(v) for v in (a+','+b).split(',')] for i,a,b in re.findall(r'^- p(\d+): .*?bbox=\[([^\]]+)\]\.\.\[([^\]]+)\]',data,re.M)}
 src=Path('Prototypes.sculta').read_text(encoding='utf8')
 g={}
 for i,e,o,sub in re.findall(r'^p(\d+) = (.+) \| move\(([^)]+)\) \| group\("(.+)"\)',src,re.M):
  g[int(i)]=[e.split(' | mat(')[0],sub,[tuple(map(float,o.split(',')))]]
 # Every repeated prototype is checked separately, including material and orientation.
 actual=Path('Campus.sculta').read_text(encoding='utf8').splitlines()[1:]
 reps=src.splitlines()[1:]
 assert len(actual)==len(reps)==len(g)
 for i,(line,rep) in enumerate(zip(actual,reps)):
  if line==rep:continue
  geom,sub,orig=g[i]
  expr=rep.split(' = ',1)[1].rsplit(' | move(',1)[0]
  start='inst('+expr+',at=['
  end=f'],group="{sub}",name="i{i}")'
  assert line.startswith(start) and line.endswith(end)
  coords=[tuple(map(float,q.split(','))) for q in re.findall(r'\(([^()]+)\)',line[len(start):-len(end)])]
  assert coords[0]==orig[0]
  g[i][2]=coords
 full=Path('Campus.log').read_text(encoding='utf8')
 assert len(bounds)==len(g) and sum(len(j[2]) for j in g.values())==sum(map(int,re.search(r'parts=(\d+) insts=(\d+)',full).groups()))
 C=[]
 for i,(expr,sub,positions) in g.items():
  p=positions[0]
  for q in positions:
   bd=[v-p[j%3]+q[j%3] for j,v in enumerate(bounds[i])]
   C.append((bd,expr+' | move'+vec(q),sub))
 return C
def audit():
 C=get_boxes();print(len(C),'solids',flush=True)
 # Select candidates conservatively from Sculta-reported world bounds, with extra padding for rounded output.
 buckets=collections.defaultdict(list)
 for j,(bb,e,n) in enumerate(C):
  a,b,c,d,g,h=bb
  if a>49 or d< -53 or b>14 or g< -63:continue
  for i in range(floor((a-.04)/3),1+floor((d+.04)/3)):
   for k in range(floor((b-.04)/3),1+floor((g+.04)/3)):
    buckets[(i,k)].append(j)
 P=probes();batches=[];queries=[];solids={}
 todo=collections.defaultdict(list)
 for idx,(tag,kind,x,z,y,w,d) in enumerate(P):
  lo,hi=(y+.024,y+(2.20 if tag.startswith('Rear') else 2.05)) if kind=='walk' else (y-.026,y+.011)
  bb=(x-w/2,-z-d/2,lo,x+w/2,-z+d/2,hi)
  q='box'+vec((w,d,hi-lo))+' | move'+vec((x,-z,(hi+lo)/2))
  candidates=set()
  for u in range(floor(bb[0]/3),floor(bb[3]/3)+1):
   for v in range(floor(bb[1]/3),floor(bb[4]/3)+1):candidates.update(buckets[u,v])
  for j in sorted(candidates):
   ob,e,n=C[j]
   if any(ob[a]>bb[3+a]+.018 or ob[3+a]<bb[a]-.018 for a in range(3)):continue
   if kind=='floor' and not any(k in n for k in ('通行地面','横廊','门厅','双跑楼梯','立面与屋顶')):continue
   stepped=n.endswith(('后梯下跑','后梯上跑','前梯下跑','前梯上跑')) and e.startswith('extrude2d(')
   if kind=='floor' and not stepped and abs(ob[5]-y)>.008:continue
   if len(queries)+len(solids)>3400:
    batches.append((solids,queries));solids={};queries=[]
   solids['q'+str(idx)]=q;solids['o'+str(j)]=e
   queries.append(f'clearance(q{idx},o{j})')
 batches.append((solids,queries))
 for ix,(obj,qs) in enumerate(batches):
  source='\n'.join(['units("m")']+[k+' = '+v for k,v in obj.items()]+qs)
  log=subprocess.run([node,cli,'eval','--strict','--scene','-'],input=source.encode(),capture_output=True)
  if log.returncode:raise RuntimeError(log.stderr.decode()[:400])
  values=re.findall(r'query: clearance\(q(\d+), o(\d+)\): (\w+)',log.stdout.decode())
  assert len(values)==len(qs),(len(values),len(qs))
  for i,j,result in values:
   if result!='CLEAR':todo[int(i)].append(int(j))
 errors=[]
 for ix,(tag,kind,x,z,y,w,d) in enumerate(P):
  if (kind=='floor')!=bool(todo[ix]):
   errors.append((tag,kind,round(x,4),round(z,4),round(y,4),[(C[j][2],C[j][0]) for j in todo[ix][:3]]))
 report={'engine':'Sculta --strict clearance','objects':len(C),'garden_walk':sum(p[0].startswith('garden/') and p[1]=='walk' for p in P),'garden_floor':sum(p[0].startswith('garden/') and p[1]=='floor' for p in P),'queries':sum(len(q) for _,q in batches),'paths':len([1 for q in P if '/ring' in q[0] and q[1]=='walk']),'walk':sum(1 for p in P if p[1]=='walk'),'floor':sum(1 for p in P if p[1]=='floor'),'errors':errors,'loop_points':[ring(i)for i in range(6)],'garden_points':[[0,54.86],[0,31.6],[-9.65,31.6],[-9.65,10.4],[-3.62,10.4],[-3.62,5.08],[2.67,5.08],[2.67,10.4],[9.65,10.4],[9.65,31.6],[0,31.6],[0,24.4]],'height':LEVELS[:7]}
 report['upper_points']=[[-45,34.26],[-27.35,34.26],[-27.35,BACK],[-27.35,SOUTH],[-27.35,53.94],[27.35,53.94],[27.35,SOUTH],[27.35,BACK],[27.35,34.26],[45,34.26]]
 Path('routes.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 print(report['walk'],report['floor'],report['queries'],len(errors))
 for error in errors[:16]:print(error)
 if errors:sys.exit(1)
if __name__=='__main__':audit()
