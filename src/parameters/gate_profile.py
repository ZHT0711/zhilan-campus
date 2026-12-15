"""Front elevation, x=East and second coordinate up. Dimensions estimated from photographs."""
from pipe_source import *
LEFT,RIGHT=-27.95,27.95
HIGH,UNDER=12.72,10.99
LOW,SOFFIT=9.59,7.46
FACE=6.09
CREST=(-9.44,11.865)
# Photo landmarks in user_refs/gate.jpg. Scale is local to the fold.
# Sloping top and underside of the east canopy continue to the far end.
RAMP=.048
BALL_Y=17.89
SIGN_START=-6.51
SIGN_PITCH=2.395
def sign_y(x):return 12.32+.046*x
def east(x):return RAMP*(x+8.63)
def bez(a,b,c,d,n=12):
 return [tuple(round((1-t)**3*f+3*t*(1-t)**2*g+3*t*t*(1-t)*h+t**3*k,6) for f,g,h,k in zip(a,b,c,d)) for t in [i/n for i in range(1,n+1)]]
def outline():
 p=[(LEFT,HIGH),(-8.0,HIGH)]
 p+=bez(p[-1],(-7.08,12.72),(-6.77,11.76),(-7.42,11.14))
 p+=[(-8.54,10.07)]
 p+=bez(p[-1],(-8.76,9.86),(-8.85,9.59),(-8.63,LOW),8)
 p+=[(RIGHT,LOW+east(RIGHT)),(RIGHT,SOFFIT+east(RIGHT)),(-12.62,SOFFIT+east(-12.62))]
 p+=bez(p[-1],(-13.81,7.21),(-14.06,8.64),(-13.31,9.21))
 p+=[(-11.52,10.48)]
 p+=bez(p[-1],(-11.29,10.65),(-11.36,UNDER),(-11.62,UNDER),8)
 return p+[(LEFT,UNDER)]
def profile(start=-FACE,end=FACE):return 'extrude2d('+pts(outline())+','+num(start)+','+num(end)+') | rot(90,0,0)'
if __name__=='__main__':print('units("m")');print('zlFold09 = '+profile()+mat('e1ded8'))
