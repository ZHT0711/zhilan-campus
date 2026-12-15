from math import *
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
def uv(x,z):return 710+1.9144*x+.0788*z,690-.0788*x+1.9144*z
def draw(new):
 a,r,t=json.loads(Path('layout.json' if new else 'base10.json').read_text(encoding='utf8'))
 angles={b['id']:b['ground_xy_orientation_equivalent']['angle_deg'] for b in json.loads(Path('dormfit.json').read_text(encoding='utf8'))['buildings']}
 paths=[]
 def poly(q,cl=''):
  paths.append('<polygon class="'+cl+'" points="'+' '.join('%.3f,%.3f'%uv(x,z) for x,z in q)+'"/>')
 def box(x,z,w,d,angle=0,cl=''):
  s,c=sin(radians(angle)),cos(radians(angle));poly([(x+i*c+j*s,z-i*s+j*c) for i,j in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]],cl)
 for n,x,z,w,d in a:
  if n.split()[0] in ('07','09','10','13','14','15','16','17','04A','04B','04C','18.1','18.2'):box(x,z,w,d,angles.get(n.split()[0],0) if new else 0)
 for x in (-22.44,20.88):box(x,-7.95,8.12,8.8)
 for x,end in [(-24.45,-26.5),(22.05,25)]:
  box(x,18.3,3.42,22.9);box(end+copysign(1,x),-1.06,2,3.54)
 box(0,50,62,11.34)
 for s in (-1,1):
  x=-24.45 if s<0 else 22.05
  box((x+s*(46.29 if new else 44.6))/2,34,(48 if new else 46.31)-abs(x)+1.71,8.5);box(s*29.7,41.32,8.12,6.14)
  if new:
   from outline import plan
   poly(plan(s))
  else:
   box(s*65.68,68,18.75,14.72)
   box(s*48.04+.7*sin(radians(31*s)),66.89-.7*cos(radians(31)),18.48,10.29,-31*s)
 box(106,-26.5 if new else -24.94,44,7.6,0,'sport')
 for x,z,w,d in r:box(x,z,w,d,0,'road')
 return ''.join(paths)
if __name__=='__main__':
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path='external-dependency Files/Google/Chrome/Application/chrome.exe')
  for key,x,y,w,h,n in [('dorm',800,448,199,345,4),('north',600,630,215,111,6),('east',800,589,200,112,6),('south',538,732,340,132,4),('court',845,772,166,157,5)]:
   p=b.new_page(viewport={'width':w*n,'height':h*n},offline=True)
   p.goto(Path('traces/map0_18.jpg').resolve().as_uri())
   for new in (False,True):
    html=f'<svg viewBox="{x} {y} {w} {h}" width="{w*n}" height="{h*n}" style="position:fixed;top:0;left:0" xmlns="http://www.w3.org/2000/svg"><style>polygon{{stroke:{"#4effd2" if new else "#ffaf55"};fill:none;stroke-width:{2/n}}}.road{{stroke:white;stroke-dasharray:1 1;opacity:.64}}.sport{{stroke:#ff75bb}}</style><image href="map0_18.jpg" width="1280" height="1280"/>{draw(new)}</svg>'
    p.evaluate('(s)=>{document.body.innerHTML=s}',html);p.wait_for_function('document.querySelector("svg")!=null');p.wait_for_timeout(230);p.screenshot(path=key+('After' if new else 'Before')+'.jpg',quality=94)
   p.close()
  b.close()
