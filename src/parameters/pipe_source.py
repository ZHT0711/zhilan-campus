"""Write Sculta-Pipe commands only. All solids, transforms, checks and previews run in Sculta."""
import math, sys, json
from math import *
from pathlib import Path
from functools import lru_cache
sys.path.insert(0,'fontpkgs')
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
class Outlines(BasePen):
 def __init__(self,g):
  super().__init__(g); self.paths=[]
 def _moveTo(self,p):self.paths.append([p])
 def _lineTo(self,p):self.paths[-1].append(p)
 def _qCurveToOne(self,b,c):
  a=self.paths[-1][-1]
  for t in (.5,1): self._lineTo(tuple(x*(1-t)**2+2*t*(1-t)*y+t*t*z for x,y,z in zip(a,b,c)))
@lru_cache(None)
def font(style):
 f=TTFont(__import__('os').environ.get('ZHILAN_FONT_DIR', 'external-fonts')+'/'+{'kai':'simkai.ttf','hei':'simhei.ttf','latin':'arialbd.ttf'}[style]);return f.getBestCmap(),f.getGlyphSet()
@lru_cache(None)
def glyph(char,style):
 cmap,gs=font(style);pen=Outlines(gs);gs[cmap[ord(char)]].draw(pen)
 def trim(p):
  a=[]
  for q in p:
   if not a or dist(a[-1],q)>6:a.append(q)
  if len(a)>1 and dist(a[0],a[-1])<6:a.pop()
  return a
 paths=[trim(p) for p in pen.paths]; paths=[p for p in paths if len(p)>2]
 def area(p):return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))
 def contains(p,t):
  x,y=t
  return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in zip(p,p[1:]+p[:1]))%2
 shapes=[]
 for p in sorted(paths,key=lambda p:-abs(area(p))):
  for outer,holes in reversed(shapes):
   if area(p)*area(outer)<0 and contains(outer,p[0]):holes.append(p);break
  else:shapes.append((p,[]))
 u,v=zip(*(q for p in paths for q in p));l,r,b,t=min(u),max(u),min(v),max(v)
 return shapes,(l+r)/2,(b+t)/2,r-l,t-b
def num(x):return f'{x:.7f}'.rstrip('0').rstrip('.') if abs(x)>.00000005 else '0'
def vec(a):return '('+','.join(map(num,a))+')'
def pts(p):return '['+','.join(map(vec,p))+']'
def series(n,sep,ctr=0):return [ctr+(i-(n-1)*.5)*sep for i in range(n)]
W='eae9e3';T='f6f6f2';S='b4bec3';F='363b40';A='9b9690';G='78905a';gold='efbd55';al='99a8ad';shade='51616b';glass='334448';B='799fce'
stone='dbd2be';jade='a8bfad';tread='918980';brite='fcfeff';steel='bfc1c4';clear='93b2b6';black='2d3133';ter='e5e2d9'
def mat(k):
 rgb=vec([int(k[i:i+2],16)/255 for i in (0,2,4)])
 ext=',metallic=.54,roughness=.27' if k in (S,steel,gold,al) else ',alpha=.29,roughness=.15' if k in (clear,'82bfc9') else ',emissive=(1,1,.95)' if k==brite else ',roughness=.66'
 return f' | mat("m{k}",color={rgb}{ext})'
parts=[]
class Mesh:
 def __init__(self,p=None,name='source'):
  self.dest=parts if p else []; self.name=name; self.origin(0,0)
 def origin(self,x,z,deg=0,y=0): self.o=x,y,z,deg
 def add(self,expr,x,y,z,k,ang=0):
  a,b,c,d=self.o;sn,cs=sin(radians(d)),cos(radians(d))
  self.dest.append((self.name,expr,k,(a+cs*x+sn*z,-c+sn*x-cs*z,y+b),d+ang))
 def box(self,x,y,z,w,h,d,k,top=None,bevel=0):
  assert min(w,h,d)>0,(w,h,d)
  self.add('box'+vec((w,d,h))+(f' | bevel(vertical,{num(bevel)},segs=3)' if bevel else ''),x,y,z,top or k)
 def front(self,x,y,z,w,h,k):self.box(x,y,z,w,h,.004,k)
 def cyl(self,x,y,z,r,h,k,n=16,r2=None):
  self.add((f'cyl({num(r)},{num(h)},segs={n})' if r2 is None else f'cone({num(r)},{num(r2)},{num(h)},segs={n})'),x,y+h/2,z,k)
 def tube(self,a,b,r,k,n=10):
  x,y,z=a;u,v,w=b
  self.add('cyl('+num(r)+','+num(dist(a,b))+',segs='+str(n)+') | rot'+vec((0,degrees(atan2(hypot(u-x,w-z),v-y)),degrees(atan2(z-w,u-x)))),(x+u)/2,(y+v)/2,(z+w)/2,k)
 def beam(self,a,b,w,k,h=None):
  x,y,z=a;u,v,q=b;tilt=degrees(atan2(v-y,hypot(u-x,q-z)))
  self.add('box'+vec((dist(a,b),w,h or w))+' | rot'+vec((0,-tilt,degrees(atan2(z-q,u-x)))),(x+u)/2,(y+v)/2,(z+q)/2,k)
 def label(self,x,y,z,w,h,txt,k,vert=False,style='kai',unused=None):
  pitch=(h if vert else w)/len(txt);depth=.04 if min(w,h)>.65 else .009 if min(w,h)>.16 else .002
  for i,ch in enumerate(txt):
   if ch.isspace():continue
   shapes,cx,cy,dx,dy=glyph(ch,style)
   scale=min((w if vert else pitch*.89)/dx,(pitch*.89 if vert else h)/dy)
   def pl(p):return pts([((a-cx)*scale,(b-cy)*scale) for a,b in p])
   q=(i-(len(txt)-1)/2)*pitch
   for outer,holes in shapes:
    self.add('extrude2d('+pl(outer)+',0,'+num(depth)+(',holes=['+','.join(map(pl,holes))+']' if holes else '')+') | rot(90,0,0)',x+(0 if vert else q),y-(q if vert else 0),z,k)
 def end(self):return self.dest
def group(name,x,zz,parent,y,mi):
 for _,expr,k,(a,b,c),ang in mi:parts.append((name,expr,k,(a+x,b-zz,c+y),ang))
def write(name,items,spin=0,shift=(0,0,0)):
 groups={};cs=cos(radians(spin));sn=sin(radians(spin))
 for sub,e,k,(x,y,z),ang in items:
  # Centred rectangular solids are invariant under a half-turn.
  if name=='Campus':
   if e.startswith('box(') and ('|' not in e or e.count('|')==1 and ' | bevel(vertical,' in e):ang=round(ang%180,7)
   if e.startswith('box(') and '|' not in e and ang>=90:
    w,d,h=e[4:-1].split(',')
    e=f'box({d},{w},{h})';ang-=90
   if e.startswith(('cone(','cyl(')) and '|' not in e:
    step=360/int(e.split('segs=')[-1].split(')')[0])
    ang=round(ang%step,7)%step
    if min(ang,step-ang)<1e-6:ang=0
   if e.startswith('torus(') and e.endswith(' | rot(90,0,0)'):ang=round(ang%180,7)
  groups.setdefault((sub,e,k,ang+spin),[]).append((cs*x-sn*y+shift[0],sn*x+cs*y+shift[1],z+shift[2]))
 out=['units("m")'];proof=list(out)
 for i,((sub,e,k,ang),pos) in enumerate(groups.items()):
  pid='p'+str(i);expr=e+(' | rot'+vec((0,0,ang)) if ang else '')+mat(k)
  if name=='Campus':
   rep=pid+' = '+expr+' | move'+vec(pos[0])+f' | group("{sub}")'
   proof.append(rep)
   out.append(rep if len(pos)==1 else 'inst('+expr+',at='+pts(pos)+f',group="{sub}",name="i{i}")')
   continue
  if name in ('Campus','Main','Circuit','Route','Bridges','TwinTest','Block') and len(pos)>1:
   out.append('inst('+expr+',at='+pts(pos[1:])+f',group="{sub}",name="i{i}")')
  if len(pos)==1 or name in ('Campus','Main','Circuit','Route','Bridges','TwinTest','Block'):
   out.append(pid+' = '+expr+' | move'+vec(pos[0])+f' | group("{sub}")')
   continue
  out.append('_'+pid+' = '+expr)
  out.append(f'{pid} = _{pid} | move'+vec(pos[0])+f' | group("{sub}")')
  if len(pos)>1:out.append(f'inst(_{pid},at='+pts(pos[1:])+f',group="{sub}",name="i{i}")')
 # Large scenes use the same strict 2450-command batches in scene.mjs.
 # This extends the input pipeline; it does not relax geometry validation.
 if len(out)>4096:print(name,'requires batched strict evaluation:',len(out))
 if name=='Campus':Path('Prototypes.sculta').write_text('\n'.join(proof)+'\n',encoding='utf8')
 Path(name+'.sculta').write_text('\n'.join(out)+'\n',encoding='utf8')
 print(name,len(items),len(groups))
