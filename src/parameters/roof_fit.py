"""Fit a south-facing camera to hand-read landmarks on the enlarged aerial crop."""
from pathlib import Path
import numpy as np,json,math
marks=[('frontW',-31,25.76,55.76,251,342),('frontE',31,25.76,55.76,1039,342),('backW',-26.5,21.96,6.85,373,142),('backE',25,21.96,6.85,902,142),('west',-46.31,21.73,38.25,74,254),('east',46.31,21.73,38.25,1206,254),('sill',0,6.92,55.73,645,557),('annexW',-45,18.24,.71,184,150),('annexE',43.5,18.24,.71,1087,151)]
from passage import WING_EDGE,LEVELS,WING_LEVELS,BACK
xyz=np.array([v[1:4]for v in marks]);uv=np.array([v[4:]for v in marks])
def project(q):
 x,y,z,theta,f=q
 sn,cs=np.sin(theta),np.cos(theta);delta=xyz-q[:3]
 values=delta@np.array([[1,0,0],[0,-cs,-sn],[0,sn,-cs]])
 return values[:,:2]*f/values[:,2:]+[640,304]
anchors=[0,1,2,3,6,7,8]
def err(q):return (project(q)-uv)[anchors].ravel()
q=np.array([0.,102.,230.,.39,2100.])
for i in range(60):
 jac=np.array([(err(q+d)-err(q-d))/2e-5 for d in 1e-5*np.eye(5)]).T
 q-=np.linalg.lstsq(jac,err(q),rcond=None)[0]*.5
x,y,z,t,f=q
view=[q[:3].tolist(),[x,y-(z-23)*math.tan(t),23],math.degrees(2*math.atan(410/f))]
def score():
 delta=project(q)-uv
 return {'reprojected':project(q).round(2).tolist(),'mean_error_px':round(float(np.linalg.norm(delta,axis=1).mean()),2),'eave_y_px':round(float(abs(delta[4:6,1]).mean()),2),'eave_xy_px':round(float(np.linalg.norm(delta[4:6],axis=1).mean()),2)}
report={'crop':'aero.png','surveyed':False,'viewport':[1280,820],'offset_y':106,'viewer':view,'camera_anchors':[marks[i][0] for i in anchors],'v10_landmarks':marks.copy(),'v10_same_camera':score()}
for label,edge,ht in [('width_only',WING_EDGE,21.73),('level_only',46.31,LEVELS[WING_LEVELS]+.61),('merged',WING_EDGE,LEVELS[WING_LEVELS]+.61)]:
 for i,s in [(4,-1),(5,1)]:
  xyz[i]=s*edge,ht,BACK
  marks[i]=(marks[i][0],*xyz[i],*marks[i][4:])
 report[label]=score()
report.update(score(),landmarks=marks)
assert report['eave_xy_px']<min(report[k]['eave_xy_px'] for k in ['width_only','level_only','v10_same_camera'])
print({k:report[k]['eave_xy_px'] for k in ['v10_same_camera','width_only','level_only','merged']})
Path('roof_fit.json').write_text(json.dumps(report,indent=2))
