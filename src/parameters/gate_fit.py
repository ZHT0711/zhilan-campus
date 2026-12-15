from gate_profile import *
import numpy as np
# Hand-picked landmarks (east, up, south) and image coordinates.
points=[('crest',*CREST,6.25,168,222),('return_w',-12.11,UNDER,FACE,130,235),('return_e',-8.63,LOW,FACE,177,256),('cap',-7.83,HIGH,FACE,192,210),('fold_base',-13.19,SOFFIT+east(-13.19),FACE,107,291),('sphere',-9.44,17.215,2.15,185,152),('base',-9.44,.11,4.96,164,441),('left_wing',-13.97,7.425,5.595,80,283),('right_wing',12.82,6.711,4.695,527,294),('right_foot',12.725,.1,4.69,536,435),('west_sill',-13.97,3.495,5.595,72,359),('first_char',-5.425,12.875,5.37,219,221),('last_char',14.105,13.11,5.37,488,209)]
original=np.array([p[1:4] for p in points]);target=np.array([p[4:] for p in points]);
xyz=original.copy()
xyz[1]=[-11.62,UNDER,FACE];xyz[3,0]=-8.0;xyz[4]=[-12.62,SOFFIT+east(-12.62),FACE]
xyz[5,1]=BALL_Y;xyz[7,1]=7.845;xyz[8,1]=7.311
for i in [0,7]:
 x=SIGN_START+i*SIGN_PITCH
 xyz[11+i//7]=[x,sign_y(x)+.014*(103+.009*(1096 if i else 0)-(112.5 if i else 102)),5.369]
prior=np.array([2,1.6,30,0,.34,380.]);sigma=np.array([7,.9,9,.24,.15,145.])
def project(q):
 x,y,z,h,v,f=q
 forward=np.array([sin(h)*cos(v),sin(v),-cos(h)*cos(v)])
 right=np.array([cos(h),0,sin(h)])
 down=-np.cross(right,forward)
 local=(xyz-q[:3])@np.stack([right,down,forward],axis=1)
 return local[:,:2]*f/local[:,2:3]+[330,247],forward
def error(q):return np.r_[(project(q)[0]-target).flatten(),(q-prior)/sigma*3]
q=prior.copy()
for i in range(65):
 jac=np.array([(error(q+a)-error(q-a))/2e-5 for a in 1e-5*np.eye(6)]).T
 q-=np.linalg.lstsq(jac,error(q),rcond=None)[0]*.45
uv,direction=project(q);pos=q[:3]+[.55,0,116.55];aim=pos+direction*((6.09-q[2])/direction[2]);fov=degrees(2*atan(247/q[-1]))
report={'image':'gate.jpg','resolution':[660,494],'surveyed':False,'viewer':[pos.tolist(),aim.tolist(),fov],'fitted_px':{p[0]:{'target':p[4:],'reprojected':p2.round(2).tolist(),'offset':round(float(np.linalg.norm(p2-p[4:])),2)} for p,p2 in zip(points,uv)}}
xyz=original
old_uv=project(q)[0]
for i,p in enumerate(points):report['fitted_px'][p[0]]['v08_offset']=round(float(np.linalg.norm(old_uv[i]-target[i])),2)
report['mean_offset_px']={v:round(float(np.linalg.norm(a-target,axis=1).mean()),3) for v,a in [('v08',old_uv),('combined',uv)]}
print(report['viewer'],report['mean_offset_px']);print(json.dumps(report['fitted_px']))
Path('gate_fit.json').write_text(json.dumps(report,indent=2))
