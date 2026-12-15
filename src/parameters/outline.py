from math import *
co,si=cos(radians(31)),sin(radians(31))
def local(u,v):return 48.04+co*u-si*v,66.89+si*u+co*v
def plan(s):
 # Walk a single perimeter, including the projecting facade and the glazed turn.
 top=(75.36-66.89-10.65*si)/co
 q=[(40.14655,60.64),(75.055,60.64),(75.055,75.36),local(10.65,top),local(10.65,5.65),local(6.21,5.65),local(6.21,4.415),local(-5.495,4.415),local(-5.495,5.02),local(-9.985,5.02)]
 return [(s*x,z) for x,z in q]
def inset(q,d):
 def unit(a,b):
  L=dist(a,b);return (a[1]-b[1])/L,(b[0]-a[0])/L
 out=[]
 for a,b,c in zip(q[-1:]+q[:-1],q,q[1:]+q[:1]):
  i,j=unit(a,b);k,l=unit(b,c);t=d/(1+i*k+j*l)
  out.append((b[0]+t*(i+k),b[1]+t*(j+l)))
 return out
