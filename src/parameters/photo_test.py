"""Reproducible image-space fit, not a survey. Inputs from the 1706x1280 front photograph."""
import numpy as np, struct,hashlib
from campus_source import *
from collections import Counter
u=np.array([216,302,320,405,470,552,570,650,713,793,943,1019,1079,1153,1169,1241,1300,1371,1386,1456])
l,mid,r=48,867,1589
a=(2*mid-l-r)/(r-l)
ref=31*(u-mid)/(r-mid+a*(r-u))
old=[3.03,6.18,8.65,11.77,12.46,15.56,18.05,21.20,21.86,24.98]
new=[q for l,r,_ in BAYS for q in (l,r)]
anchors=[([595,502,410,319,227],[516,425,333,240,148],106,568),([576,492,407,324,239],[503,418,334,252,169],130,548)]
def fit(bounds,head,roof,banner):
 xs=np.array([-x for x in reversed(bounds)]+bounds)
 xerr=xs-ref
 yh=[];yr=[];yb=[]
 for sill,top,cap,hem in anchors:
  # Vertical linear fit at each outer bay, conditional on the current 3.55 m step.
  f=np.polyfit(LEVELS[2:7],sill,1)
  yh.extend(np.polyval(f,np.array(LEVELS[2:7])+head)-top)
  yr.append(np.polyval(f,roof)-cap);yb.append(np.polyval(f,banner)-hem)
 return {k:round(float(np.mean(np.abs(v))),5)for k,v in [('x_MAE_percent_width',xerr*100/62),('window_head_MAE_px',yh),('roof_MAE_px',yr),('outer_banner_hem_MAE_px',yb)]}
prev=fit(old,3.23,25.474,7.65);now=fit(new,HEAD,CORNICE,BANNER_BASE)
mainblock();assert sum(p[2]=='89a6d3' and p[0]=='01 主楼/教学层' for p in parts)==50
assert sum(p[2]=='ce657e' for p in parts)==6
assert BANNER_TOP<CORNICE
# Mirrored edges share a median interval. Keep the absolute residual visible, including ties.
for k in now:
 print(k,prev[k],now[k])
assert all(now[k]<prev[k] for k in now if k.endswith('_px'))
strict_improvement={k:now[k]<prev[k] for k in now}
print('Strict improvement by measure',strict_improvement)
assert now['x_MAE_percent_width']==prev['x_MAE_percent_width'], 'Reassess horizontal tie when updating measurements'
raw=Path('Campus.glb').read_bytes();d=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
count=sum('mesh'in n for n in d['nodes']);checks=json.loads(Path('checks.json').read_text())
assert count==sum(checks['Campus'][k] for k in ('parts','instances'))==json.loads(Path('routes.json').read_text())['objects']
assert all(v['WT']=='ok' and v['NM']==v['B']==0 for v in checks.values())
report=dict(strict_improvement=strict_improvement,photo='user_refs/main.jpg',width_px=1706,height_px=1280,assumptions='scaled to a 62 m facade and 3.55 m pitch, symmetric, fitted landmarks only',top_row_x=u.tolist(),outer_rows=anchors,v05=prev,v06=now,mesh_nodes=count,sha256=hashlib.sha256(raw).hexdigest())
Path('photo_fit.json').write_text(json.dumps(report,indent=2));print(prev,now,count)
