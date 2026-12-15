from passage import *

def annex(n,x,z,w,d):
 # Narrow horizontal joint between the end bay and the neighbouring wing.
 s=1 if x>0 else -1
 inner=x-s*w/2;outer=x+s*w/2
 end=25 if s>0 else -26.5
 front=z+d/2;back=z-d/2
 cz=front-1.77
 porch=front-3.54
 l=x-w/2;r=x+w/2
 count=3 if s>0 else 4
 step=(w-.4)/count
 assert abs(cz+1.06)<.001
 def joint(m,v1,v2,y,t,k):
  rect(m,min(end,inner),max(end,inner),cz+v1,cz+v2,y,t,k)
 for f in range(5):
  y,t=LEVELS[f:f+2];h=t-.22
  m=Mesh(1,n+'/通行地面')
  rect(m,l,r,back,front,y-.22,y,terrazzo)
  joint(m,-1.77,1.77,y-.22,y,terrazzo)
  for v in [-1.18,1.18]:joint(m,v-.045,v+.045,y,y+.004,'a59279')
  m=Mesh(1,n+'/教室与外廊')
  for a in [outer-s*.1,inner+s*.1]:
   rect(m,a-.1,a+.1,back,front if a==outer-s*.1 else porch,y,h,W)
  for u in range(count):
   a=l+.2+u*step;b=a+step
   for face in [back+.102,front-.102]:
    for i,j in [(a,a+.235),(b-.235,b)]:rect(m,i,j,face-.102,face+.102,y,h,W)
    if s<0 and face>cz:
     if f:
      rect(m,a+.235,b-.235,face-.08,face+.08,y,y+.91,sill)
      for v in [.95,1.13]:m.box((a+b)/2,y+v,face,b-a-.47,.05,.073,S)
     rect(m,a+.235,b-.235,face-.102,face+.102,h-.32,h,W)
    else:hpanel(m,a+.235,b-.235,face,y,h,3,face>cz and f>0,False,1 if face>cz else -1)
   horizontal_wall(m,a,b,porch+.104,y,h,[(a+.24,a+1.34)])
   if u and u%2==0:rect(m,a-.093,a+.093,back+.204,porch,y,h,W)
   pathlamp(m,(a+b)/2,cz,h)
  rect(m,inner+s*.1-.1,inner+s*.1+.1,front-.204,front,y,h,W)
  m=Mesh(1,n+'/侧接短廊')
  for v in [-1,1]:
   hpanel(m,min(end,inner),max(end,inner),cz+v*1.668,y,h,2,False,False,v)
  pathlamp(m,(end+inner)/2,cz,h)
  if f==4:
   m=Mesh(1,n+'/屋面')
   rect(m,l,r,back,front,h,t+.12,G if s<0 else 'b5b4ad')
   joint(m,-1.77,1.77,h,t+.12,G)
   for v in [-1,1]:
    a,b=sorted([1.61*v,1.77*v]);joint(m,a,b,t+.12,t+.67,W)
   for p in [back+.08,front-.08]:m.box(x,t+.395,p,w,.55,.16,W)
   # Continue the inner parapet to the inside face of the short link's rear parapet.
   for a,b in [(outer-s*.08,front-.16),(inner+s*.08,porch+.16)]:
    rect(m,a-.08,a+.08,back+.16,b,t+.12,t+.67,W)
