"""West athletics stand. Sculta, metres. See photo_evidence.json for the sight lines.
Span and placement are retained from the orthophoto. Heights are photo estimates.
Local x runs south to north, z toward the pitch, y up.
"""
from pipe_source import *

BASE=3.16
HALF=10.5
BAY=15
COLORS=('5297bf','eaba51','9eba99')
ROWS=12
NR=24

from stand_front14 import west_front

def tile_stage(m):
    m.name='21 西看台/主席台与拼缝'
    m.box(0,3.201,.64,21,.082,11.28,'dbd2c7')
    # The podium is clear across the full central bay. Two recessed side doors.
    for x,w in [(0,15.74),(-9.715,1.57),(9.715,1.57)]:
        m.box(x,6.362,-2.32,w,6.24,.42,'d5cfc6')
    for s in (-1,1):
        m.box(s*8.4,7.51,-2.32,1.06,3.944,.42,'d5cfc6')
        m.box(s*8.4,4.39,-2.41,1.06,2.296,.092,'a39f99')
        m.box(s*8.4,4.366,-2.341,.956,2.21,.046,'cecac0')
        m.box(s*8.03,4.36,-2.274,.041,.33,.088,S)
    for j,x in enumerate(series(20,1.05)):
        for k in range(6):
            if k<2 and j in (0,1,2,3,16,17,18,19):continue
            m.box(x,3.762+1.04*k,-2.091,1.041,1.031,.038,'e7e4df')
    for s in (-1,1):
        for k in range(2):
            for x,w in ((7.08,1.567),(9.715,1.561)):
                m.box(s*x,3.762+1.04*k,-2.091,w,1.031,.038,'e7e4df')
    # Blank display: the phrase in the ceremony image was temporary.
    m.box(0,10.012,-2.31,21,1.06,.47,'3e3e41')
    for u in series(14,1.488):m.box(u,10.012,-2.055,1.482,.94,.04,'2d292b')
    for x in series(14,1.497):
        for z in series(5,1.63,2.11):m.box(x,3.251,z,1.488,.018,1.621,'e7ded4')

def terraces(m):
    for s in (-1,1):
        m.name='21 西看台/分区座席'
        for j in range(ROWS):
            top=BASE+.38*(j+1);z=5.34-.84*j
            m.box(s*33,(BASE+top)/2,z,45,top-BASE,.84,'aeada5')
            for band,color in enumerate(COLORS):
                x=s*(HALF+(band+.5)*BAY)
                m.box(x,top+.052,z,13.36,.104,.27,'586872')
                for u in series(NR,.556,x):
                    m.box(u,top+.168,z,.537,.128,.492,color,bevel=.03)
                    m.box(u,top+.317,z-.212,.537,.17,.06,color,bevel=.019)
            for offset,width in [(10.9,.8),(25.5,1.56),(40.5,1.56),(55.1,.8)]:
                m.box(s*offset,top+.095,z-.21,width,.19,.42,'cac8b9')
                m.box(s*offset,top+.193,z-.043,width,.006,.06,'ead9a6')
        m.name='21 西看台/分区栏杆'
        for x in (10.55,55.45):
            for j in range(ROWS):m.box(s*x,BASE+.38*(j+1)+.515,5.42-.84*j,.047,1.03,.043,S)
            for h in (.48,1.02):
                m.beam((s*(x+.06),BASE+.38+h,5.42),(s*(x+.06),BASE+.38*ROWS+h,5.42-.84*(ROWS-1)),.073,S,.05)
        m.name='21 西看台/后墙'
        m.box(s*33,5.93,-4.573,45,5.54,.446,W)
        m.box(s*33,8.765,-4.573,45,.13,.466,'bcb9ac')

def rib(span,curve,deep,n):
    # Perforated web with closed triangular cells. Chords follow the roof arc.
    h=span/2;pitch=span/n
    xs=[-h+pitch*i/2 for i in range(2*n+1)]
    outline=[(x,curve(x)-deep) for x in xs]+[(x,curve(x)) for x in reversed(xs)]
    holes=[]
    for i in range(2*n-1):
        a,b,c=xs[i:i+3];edge=.095
        p=[(a+edge,curve(a+edge)-deep+.087),(c-edge,curve(c-edge)-deep+.087),(b,curve(b)-.087)] if i%2==0 else [(a+edge,curve(a+edge)-.087),(c-edge,curve(c-edge)-.087),(b,curve(b)-deep+.087)]
        holes.append(pts(p))
    return 'extrude2d('+pts(outline)+',-.052,.052,holes=['+','.join(holes)+']) | rot(90,0,0)'

def awning(m,cx,width,low,rise,depth,legs):
    half=width/2; mid=not cx
    name='21 西看台/'+('中央挑檐' if mid else '翼棚')
    def curve(x):return low+rise*(x/half)**2
    segments=24 if mid else 32
    xs=series(segments+1,width/segments)
    def skin(z,d,t,k):
        path=[(x,curve(x)) for x in xs]+[(x,curve(x)+t) for x in reversed(xs)]
        m.add('extrude2d('+pts(path)+','+num(-d/2)+','+num(d/2)+') | rot(90,0,0)',cx,0,z,k)
    m.name=name+'/弧形屋面'
    skin(.52,14.24,.193,'e2e5de')
    for z in (-6.679,7.719):skin(z,.158,.282,'f7f4e5')
    # Arc trusses clear the transverse webs by separating their ends in depth.
    m.name=name+'/钢网架'
    chord=rib(width,curve,depth,12 if mid else 16)
    for z in (-6.49,7.49):m.add(chord,cx,0,z,'788688')
    for x in legs:
        floor=BASE; bottom=min(curve(x-.053),curve(x+.053),curve(0) if abs(x)<.053 else 100)-depth
        m.name=name+'/钢网架'
        m.add(rib(13.876,lambda a:0,depth,7)+' | rot(0,0,90)',cx+x,bottom+depth,.5,'818c90')
        m.name=name+'/立柱'
        # Coloured skirting and light upper shaft; top plate follows the web.
        m.box(cx+x,(floor+8.05)/2,-5.57,.64,8.05-floor,.67,'786b60')
        m.box(cx+x,(8.05+bottom-.18)/2,-5.57,.588,bottom-.18-8.05,.621,'e2dfd5')
        m.box(cx+x,bottom-.09,-5.57,.855,.18,.78,al)

def west_stand(m):
    west_front(m,BASE);tile_stage(m);terraces(m)
    for s in (-1,1):awning(m,s*32.25,47.4,11.98,2.09,1.18,series(7,7.32))
    awning(m,0,26.4,15.08,2.36,1.32,[-7.7,0,7.7])

if __name__=='__main__':
    m=Mesh(True);m.origin(-167.1,-37,90);west_stand(m)
    write('Stand',parts,spin=-90)
