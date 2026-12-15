"""Independent courtyard candidate. Sculta is the only geometry/render engine.

Public court()/pool()/poet()/stones() and pipe_source parts stay compatible.
Only this directory is written; parent modules need a semantic merge.
"""
from pathlib import Path
import sys, os, json, hashlib, math
ROOT14=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT14/'vendor'))
sys.path.insert(0,str(ROOT14))
import court_source as baseline
from court_source import Mesh, parts, write, vec, pts, num, series, mat, ROOT, poet, pool

PARAMS=dict(pool_center_layout=[0,22],pool_outer_radius=7.70,
            statue_scale=baseline.SCALE,statue_base=baseline.BASE,
            deck_top=.183,deck_width=1.48,deck_start=1.36,deck_end=7.70,
            rear_rock_height=[2.80,3.38],waterfall_centers=[-4.12,4.12],
            historical_inner_wall=False,historical_lilies=False,
            temporary_exam_display=False)

def extract_gold():
    """Vectorize only visible warm strokes; never guess the inscription's reading."""
    cache=ROOT14/'gold-runs14.json'
    if cache.exists():return json.loads(cache.read_text(encoding='utf8'))['runs']
    from PIL import Image
    im=Image.open(ROOT14/'refs/U16.jpg').convert('RGB')
    crop=(178,603,268,655);image=im.crop(crop)
    pixels=set()
    for y in range(image.height):
        for x in range(image.width):
            r,g,b=image.getpixel((x,y))
            if r>85 and g>75 and g-b>18 and r-b>25 and abs(r-g)<20:
                pixels.add((x,y))
    # Remove isolated exposure/stone flecks, preserving real connected strokes.
    comps=[];left=set(pixels)
    while left:
        start=min(left);todo=[start];component={start};left.remove(start)
        while todo:
            x,y=todo.pop()
            for q in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if q in left:left.remove(q);component.add(q);todo.append(q)
        if len(component)>=5:comps.append(component)
    mask=Image.new('RGB',image.size,'black')
    for component in comps:
        for p in component:mask.putpixel(p,(255,215,85))
    mask.resize((900,520)).save(ROOT14/'refs/gold-mask14.png')
    # A thresholded stroke can have diagonal corner contacts. Preserve the exact
    # visible mask as separate closed rectangular runs, so no boundary loop can
    # self-touch. Sculta evaluates each solid; no boolean union is implied.
    runs=[]
    for component in comps:
        active={}
        for y in range(image.height+1):
            xs=sorted(x for x,yy in component if yy==y)
            row=[]
            for x in xs:
                if row and row[-1][1]==x:row[-1]=(row[-1][0],x+1)
                else:row.append((x,x+1))
            current=set(row)
            for interval,start_y in list(active.items()):
                if interval not in current:
                    l,r=interval;runs.append(dict(outer=[(l,start_y),(r,start_y),(r,y),(l,y)],holes=[]))
                    del active[interval]
            for interval in current:
                if interval not in active:active[interval]=y
    cache.write_text(json.dumps(dict(source='refs/U16.jpg',source_sha256=hashlib.sha256((ROOT14/'refs/U16.jpg').read_bytes()).hexdigest(),
                                     crop=list(crop),threshold='r>85 g>75 g-b>18 r-b>25 abs(r-g)<20; components>=5px',
                                     runs=runs),ensure_ascii=False,indent=2),encoding='utf8')
    return runs

def details():
    """Visible fixed rail relief and blue pool lining; inherited bay layout."""
    m=Mesh(True,ROOT+'花岗岩栏板');r=7.59;n=28;d=r*math.cos(math.pi/n)
    for i in range(1,n):
        m.origin(0,22,i*360/n)
        if i==27:
            for p in extract_gold():
                def mapped(q):return [((x-45)*.009,(26-y)*.009) for x,y in q]
                m.add('extrude2d('+pts(mapped(p['outer']))+',0,.004'+
                      (',holes=['+','.join(pts(mapped(h)) for h in p['holes'])+']' if p['holes'] else '')+
                      ') | rot(90,0,0)',0,.54,d+.083,'b5a365')
            continue
        # Distinct long blades/bamboo blades approximated from visible reliefs.
        # Hidden bays inherit repetition; neither their text nor motif is claimed.
        for j in range(5):
            x=-.39+j*.17
            if i%2:
                outline=[(x,-.19),(x+.032,-.17),(x+.16,.17-j*.014),
                         (x+.116,.065),(x+.03,-.07)]
            else:
                outline=[(x,-.19),(x+.025,-.19),(x+.05,.12),(x+.039,.13)]
            m.add('extrude2d('+pts(outline)+',0,.009) | rot(90,0,0)',0,.54,d+.082,'7c8779')
            if not i%2:
                for dy,s in [(-.07,1),(.06,-1)]:
                    leaf=[(x+.038,dy),(x+s*.13,dy+.084),(x+s*.1,dy+.017)]
                    m.add('extrude2d('+pts(leaf)+',0,.006) | rot(90,0,0)',0,.54,d+.085,'899482')

def stones():
    """Low shrubs and tiered angular outcrops, two narrow visible falls (U16)."""
    m=Mesh(True,ROOT+'叠石和树丛');m.origin(0,22)
    # Continuous rear band without the baseline's tall, evenly repeated tree poles.
    for j in range(13):
        a=math.pi*(j+.5)/13;x=5.85*math.cos(a);z=-5.62*math.sin(a)-.48
        h=3.05+.33*math.cos(3*a);rx=.91+.11*math.sin(j*1.7);ry=.72
        ring=[(-.91,-.45),(-.44,-.85),(.33,-.8),(.93,-.28),(.77,.53),(.22,.87),(-.56,.64),(-.96,.1)]
        layers=[]
        for k,(height,scale,shift) in enumerate([(-.07,1,0),(.58,1.13,.08),(1.24,.93,-.07),(2.03,.84,.12),(h,.64,-.04)]):
            layers.append((height,[(px*rx*scale+shift,py*ry*scale+.04*math.sin(j+k)) for px,py in ring]))
        m.origin(x,22+z,math.degrees(a)+90)
        m.add(baseline.loft(layers,8),0,0,0,('6f6557','877961','786c59','625b4f')[j%4])
        # Broad ledge/seam blocks are actual solids, not open surfaces.
        for k,(dy,dx,w) in enumerate([(1.16,.13,1.25),(2.01,-.06,1.02)]):
            m.box(dx,dy,.54,w,.16,.36,('8e8066','675e50')[k],bevel=.04)
        m.origin(0,22)
        if j not in (2,10):
            for k in range(2):
                m.add('sphere(1,segs=10) | scale(.62,.55,.37)',x+(-.24 if k else .23),h+.14+k*.11,z-.1,
                      ('486237','596e3b','3f5832')[j%3])
    for s in (-1,1):
        for j in range(7):
            x=s*(4.12+.074*j)
            m.add('tube([(0,0,2.68),(0,-.63,2.32),(.08,-1,1.14),(.27,-1.27,.116)],r=.023,segs=7)',
                  x,0,-3.61,('adc0b4','d1d9ce','9daea4')[j%3])
        for j in range(4):
            m.add('torus('+num(.24+j*.155)+',.015,segs=36) | scale(1,.57,.38)',s*4.29+.27,.115,-2.36,'aabdb1')
    # Keep both outer tree beds exactly as baseline: protected walk routes border them.
    old=list(parts);parts.clear()
    try:
        baseline.stones()
        retained=[p for p in parts if p[0]==ROOT+'树池与绿篱']
    finally:parts[:]=old
    parts.extend(retained)

def historical_pool():
    """Optional B08 state, NOT assumed current. Never replaces the current bridge."""
    m=Mesh(True,ROOT+'历史侧照/弧形池内壁');m.origin(0,22)
    m.add('pipe(7.55,7.48,.10,segs=112)',0,.114,0,'7088ad')
    polygon=[]
    for radius,angles in [(4.62,range(5,176,3)),(4.47,range(175,4,-3))]:
        polygon.extend((radius*math.cos(math.radians(a)),radius*math.sin(math.radians(a))) for a in angles)
    m.add('extrude2d('+pts(polygon)+',.04,.48)',0,0,-.82,'7088ad')

def lilies():
    m=Mesh(True,ROOT+'历史侧照/睡莲');m.origin(0,22)
    for j in range(30):
        a=.28+(j%10)*.23;r=5.47+(j//10)*.55
        x=r*math.cos(a);z=r*math.sin(a)
        if abs(x)<1.1:continue
        ring=[(.20*math.cos(t*math.tau/20),.20*math.sin(t*math.tau/20)) for t in range(20)]
        ring[0]=(0,0)
        m.add('extrude2d('+pts(ring)+',0,.007)',x,.114,z,('60763d','708446','809452')[j%3])

def court(temporary=False,historical=False):
    start=len(parts);pool()
    # Remove generic leaf relief and 8-sided finials: the supplied front view shows
    # square scroll-faced posts. Keep the parent posts, bay spacing and gateway.
    keep=[]
    for p in parts[start:]:
        name,e,k,pos,ang=p
        if name==ROOT+'花岗岩栏板' and (e.startswith('extrude2d(') or e.startswith('cone(0.123,') or e.startswith('cone(0.112,')):continue
        keep.append(p)
    parts[start:]=keep
    m=Mesh(True,ROOT+'花岗岩栏板')
    for i in range(28):
        m.origin(0,22,(i+.5)*360/28)
        m.box(0,1.302,7.59,.245,.23,.258,'a1a69b',bevel=.009)
        for y,r in [(1.30,.059),(1.225,.039)]:
            m.add('torus('+num(r)+',.011,segs=20) | rot(90,0,0)',0,y,7.724,'818d81')
    poet();stones();details()
    if historical:historical_pool();lilies()
    if temporary:baseline.festival()

def model(temporary=False,historical=False):
    saved=list(parts);parts.clear()
    try:court(temporary,historical);return list(parts)
    finally:parts[:]=saved

def build():
    os.chdir(ROOT14)
    items=model();write('Court14',items)
    selected=[p for p in items if p[0] not in (ROOT+'通行地面',ROOT+'地坪分缝',ROOT+'树池与绿篱')]
    write('Pond14',selected)
    write('Poet14',[p for p in items if '屈原石像'in p[0] or '题刻与基座'in p[0]])
    write('Landscape14',[p for p in items if p[0]==ROOT+'叠石和树丛'])
    # Nearest west bay, one square cap and detail carving; local-only close view.
    rail=[p for p in items if p[0]==ROOT+'花岗岩栏板' and abs(p[4]-27*360/28)<.001]
    rail += [p for p in items if p[0]==ROOT+'花岗岩栏板' and abs(p[4]-27.5*360/28)<.001]
    write('Rail14',rail,spin=-27*360/28)
    historical=model(historical=True)
    write('HistoricalPool14',[p for p in historical if p[0] not in (ROOT+'通行地面',ROOT+'地坪分缝',ROOT+'树池与绿篱')])
    before=list(parts);parts.clear()
    try:baseline.court();write('CourtBaseline14',list(parts))
    finally:parts[:]=before
    (ROOT14/'parameters14.json').write_text(json.dumps(PARAMS,ensure_ascii=False,indent=2),encoding='utf8')
    return items

if __name__=='__main__':build()
