"""Indoor arena in metres. Photo correspondences are documented in RESULT.md.
Facing the track from inside, the stage is placed on the left as in b-04.
The orientation, row counts, section profiles and levels are a fit to the v13 shell.
"""
from math import cos, pi, sin
from pipe_source import W, S, al, brite, clear, num, pts, series, vec

O = (-131, 91)
BASE = 5.92
FLOOR = 6.0
TAN = 'd6ac80'
WALL = 'dbba8c'
GRAY = '687985'
RED, YELLOW, BLUE = 'c8354a', 'f1d667', '206eb2'
INK = '293d52'
STEEL = '71919f'
IVORY = 'e7e4db'


def _view(m, name, angle=180):
    m.name = '19 体育馆/馆内/' + name
    m.origin(*O, angle)


def _slab(m, x0, x1, z0, z1, lo, hi, k):
    m.box((x0+x1)/2, (lo+hi)/2, (z0+z1)/2, x1-x0, hi-lo, z1-z0, k)


def _rail(m, a, b, z, y, h=.79):
    n = max(2, round((b-a)/.34))
    m.box((a+b)/2, y+h-.026, z, b-a, .052, .061, IVORY)
    for u in series(n, (b-a)/n, (a+b)/2):
        m.box(u, y+(h-.052)/2, z, .032, h-.052, .032, IVORY)


def _chair(m,x,y,z,k):
    # Cross-section of a single moulded seat. Rotate the extrusion into the row axis.
    section = [(0,.11),(.09,.11),(.13,.18),(.49,.18),(.49,.255),
               (.125,.255),(.082,.463),(.015,.46),(.04,.24),(0,.22)]
    # 2D X -> local +Y (depth toward the court), 2D Y -> Z, extrusion -> X.
    m.add('extrude2d('+pts(section)+',0,.464) | rot(90,0,90)',x-.232,y,z+.25,k)


def _tread(m,a,b,z,y,h,base,k,stairs=False):
    _slab(m,a,b,z,z+.8,base,y,GRAY if stairs else 'adac9f')
    if stairs:
        _slab(m,a,b,z+.4,z+.8,y,y+h*.5,'87939a')
        _slab(m,a,b,z,z+.042,y,y+.012,IVORY)
        _slab(m,a,b,z+.4,z+.442,y+h*.5,y+h*.5+.012,IVORY)
        return
    n = int((b-a+.0001)/.506)
    _slab(m,a+.04,b-.04,z+.585,z+.65,y,y+.11,'4c5156')
    for u in series(n,.506,(a+b)*.5):
        _chair(m,u,y,z+.4,k)


def _tiers(m, main, angle):
    _view(m, '双层看台' if main else '端部座席', angle)
    # Positive depth points towards the exterior on every side. Tunnels remain open
    # through the full lower plinth and have a lintel and short flanking cheeks.
    front = 10.4 if main else 18.6
    edge = 21.6 if main else 10.4
    gates = (-6.4,6.4) if main else (0,)
    low = 8.49
    back = front+6.4
    cursor = -edge
    for g in gates:
        _slab(m,cursor,g-1,front,back,BASE,low,WALL)
        _slab(m,g-1,g+1,front,back,8.24,low,TAN)
        for s in (-1,1):
            m.box(g+s*1.055,7.12,front-.055,.11,2.24,.11,TAN)
        cursor = g+1
    _slab(m,cursor,edge,front,back,BASE,low,WALL)
    if main:
        blocks = [(-21.6,-15.6,YELLOW),(-14.4,-7.6,YELLOW),(-5.2,5.2,RED),
                  (7.6,14.4,YELLOW),(15.6,21.6,YELLOW)]
        aisles = [-15,15]
    else:
        colors = [YELLOW,BLUE] if angle==180 else [BLUE,YELLOW]
        blocks = [(-10.4,-7.4,colors[0]),(-6.2,-1.2,BLUE),(1.2,6.2,BLUE),(7.4,10.4,colors[1])]
        aisles = [-6.8,6.8]
    for a,b,k in blocks:
        _rail(m,a,b,front+.069,low+.055)
    for j in range(8):
        z = front+.8*j
        y = low+.055+j*.342
        for a,b,k in blocks:
            _tread(m,a,b,z,y,.342,low,k)
        for u in aisles:
            _tread(m,u-.6,u+.6,z,y,.342,low,None,True)
        for g in gates:
            if j>=3:
                _tread(m,g-1.2,g+1.2,z,y,.342,low,RED if main else BLUE)
            else:
                for s in (-1,1):
                    m.box(g+1.1*s,(low+y+.31)/2,z+.4,.20,y+.31-low,.8,TAN)
                    _rail(m,g+1.1*s-.078,g+1.1*s+.078,z+.4,y+.31,.54)
    last = low+.055+7*.342
    if not main:
        _slab(m,-edge,edge,back,back+1.1,last-.22,last,TAN)
        _rail(m,-edge,edge,back+1.04,last,.92)
        return
    # A high cross aisle separates the two banks. Upper seats run blue–yellow–red–yellow–blue.
    _view(m,'上层座席', angle)
    top = last+.99
    for a,b in [(-edge,-15.6),(-14.4,14.4),(15.6,edge)]:
        _slab(m,a,b,back,back+1.5,top-.33,top,WALL)
    for a,b in [(-21.6,-15.6),(-14.4,-7.6),(-5.2,5.2),(7.6,14.4),(15.6,21.6)]:
        _slab(m,a,b,back,back+.22,BASE,top-.33,WALL)
        _rail(m,a,b,back+.06,top)
    for g in gates:
        _slab(m,g-1.2,g+1.2,back,back+.22,8.24,top-.33,WALL)
        _rail(m,g-1.2,g+1.2,back+.06,top)
    for x in aisles:
        for j in range(5):
            z=back+.3*j
            _slab(m,x-.6,x+.6,z,z+.3,last-.19,last+.198*(j+1),'8b9aa2')
    blocks = [(-21.6,-15.6,BLUE),(-14.4,-7.6,YELLOW),(-6.4,6.4,RED),
              (7.6,14.4,YELLOW),(15.6,21.6,BLUE)]
    for j in range(12):
        z=back+1.5+j*.8
        y=top+.34+j*.38
        for a,b,k in blocks:
            _tread(m,a,b,z,y,.38,top-.33,k)
        for x in (-15,-7,7,15):
            _tread(m,x-.6,x+.6,z,y,.38,top-.33,None,True)
            for t in (-1,1):
                m.box(x+.565*t,y+.54,z+.64,.042,.7,.042,IVORY)
    last = top+.34+11*.38
    _slab(m,-edge,edge,27.9,29.48,last-.26,last,TAN)
    _rail(m,-edge,edge,29.41,last,.88)
    for x in (-19.5,-11.4,0,11.4,19.5):
        m.box(x,(BASE+top-.33)/2,27.15,.54,top-.33-BASE,.54,WALL)
    for j in range(3):
        m.box(0,top-.57,19.1+2.62*j,43.2,.48,.34,'ad997d')



def interior(m):
    _court(m)
    _stage(m)
    _roof(m)
    _services(m)
    _tiers(m, True, 90)
    for angle in (0,180):
        _tiers(m, False, angle)
        _hoop(m,angle)
    m.origin(*O,180)


def _arc_line(m,r,center,s,ang):
    rings = []
    for radius,order in [(r+.028, range(49)), (r-.028, range(48,-1,-1))]:
        for i in order:
            t=ang*(i/24-1)
            rings.append((radius*sin(t),-s*(center-radius*cos(t))))
    m.add('extrude2d('+pts(rings)+',0,.009)',0,FLOOR,0,IVORY)


def _court(m):
    _view(m,'运动木地板与场线')
    for i,x in enumerate(series(100,.208)):
        m.box(x,5.96,0,.208,.08,37.2,('d7a065','dea76b','dfa86b','d69d5d','e0af75')[i%5])
    y=FLOOR+.0045
    m.add('pipe(1.828,1.772,.009,segs=64)',0,y,0,IVORY)
    for s in (-1,1):
        m.box(s*7.528,y,0,.056,.009,28.112,IVORY)
        m.box(s*4.665,y,0,5.67,.009,.056,IVORY)
        m.box(0,y,s*14.028,15,.009,.056,IVORY)
        m.box(0,y,s*8.2,4.9,.009,.056,IVORY)
        _arc_line(m,1.8,8.17,s,pi/2)
        _arc_line(m,6.75,12.425,s,1.36)
        for t in (-1,1):
            m.box(t*2.422,y,s*11.114,.056,.009,5.772,IVORY)
            end = 12.425-6.722*cos(1.36)
            m.box(t*6.75*sin(1.36),y,s*(14+end)/2,.056,.009,14-end,IVORY)
            for z in (9.46,10.36,11.21,12.08):
                m.box(t*2.56,y,s*z,.22,.009,.056,IVORY)


def _hoop(m,angle):
    _view(m,'篮架',angle)
    m.box(0,6.17,16.04,1.18,.34,1.86,INK,bevel=.08)
    m.box(0,7.14,15.63,.73,1.6,.81,'264770',bevel=.075)
    # Continuous swan-neck bracket behind the glass backboard.
    profile=[(-15.98,7.94),(-15.98,8.27),(-13.92,9.44),(-12.84,9.44),
             (-12.84,9.24),(-13.87,9.24),(-15.32,7.94)]
    m.add('extrude2d('+pts(profile)+',0,.26) | rot(90,0,90)',-.13,0,0,al)
    m.box(0,9.425,12.8,1.8,1.05,.08,clear)
    for s in (-1,1):
        m.box(s*.925,9.425,12.8,.05,1.05,.095,INK)
        m.box(0,9.425+s*.55,12.8,1.9,.05,.095,INK)
        m.box(s*.306,9.315,12.749,.033,.426,.022,W)
        m.box(0,9.315+s*.2295,12.749,.645,.033,.022,W)
    m.box(0,9.05,12.687,.162,.036,.146,'c8482c')
    m.add('pipe(.244,.219,.04,segs=32)',0,9.05,12.37,'c7422d')
    for n in range(12):
        t=n*pi/6
        m.tube((.23*cos(t),9.027,12.37+.23*sin(t)),
               (.145*cos(t),8.684,12.37+.145*sin(t)),.009,IVORY,6)
    m.add('pipe(.158,.132,.023,segs=24)',0,8.6695,12.37,IVORY)



def _stage(m):
    _view(m,'舞台台口与帷幕',-90)
    # k-01 / j-01. Warm wall with glazed side openings, deep portal, dark display wings.
    _slab(m,-12,12,10.4,24,BASE,6.96,'a47753')
    for x in series(40,.6):
        m.box(x,7,17.2,.6,.08,13.6,'d09a69')
        m.box(x,6.48,10.376,.594,.923,.048,'b38159')
    for s in (-1,1):
        for j in range(6):
            z=10.4+.34*j
            m.box(s*12.79,(BASE+6.12+.184*j)/2,z+.17,1.58,6.12+.184*j-BASE,.34,'bd875c')
        m.box(s*9.98,13.72,12.88,1.36,13.36,1.16,'83313a')
        m.box(s*9.98,13.72,12.26,1.36,13.36,.08,'92313f')
        for u in series(8,.19,8.54*s):
            m.cyl(u,7.04,13.86,.094,8.56,'931628' if abs(u)>8.55 else 'ac1d2c',10)
        m.box(s*8.54,11.32,14.024,1.54,8.56,.14,'650e21')
        m.box(s*8.56,7.64,11.88,.69,1.2,.56,'22252b')
        for y in (7.4,7.91):
            m.add('cyl(.213,.038,segs=20) | rot(90,0,0)',s*8.56,y,11.581,'151b23')
    m.box(0,19.72,12.84,18.6,1.36,1.24,'913140')
    m.box(0,17.32,14.024,18.6,3.44,.14,'6a0b1f')
    for x in series(96,.193):
        m.cyl(x,15.6,13.86,.094,3.44,'9a162a',10)
    m.box(0,18.24,18.78,18.6,.18,8.8,'232735')
    m.box(0,12.595,23.38,18.6,11.11,.34,'272834')
    m.box(0,10.62,23.11,10.4,6.15,.2,'35425a')
    for s in (-1,1):
        for x in (6.35,8.15):
            m.box(x*s,10.62,22.96,1.55,6.15,.5,'404555')
        m.box(s*9.4,12.595,18.84,.2,11.11,9.48,'383342')
    m.box(0,21.15,12.9,21.32,1.5,.54,WALL)
    _view(m,'舞台侧墙与显示屏',-90)
    for s in (-1,1):
        x=15.03*s
        m.box(15.7*s,6.48,12.9,7.4,1.12,.54,WALL)
        for lo,hi in [(7.04,8.72),(10.36,12.48),(14.12,17.77),(19.41,21.9)]:
            _slab(m,x-4.37,x+4.37,12.63,13.17,lo,hi,WALL)
        for y in (9.54,13.3,18.59):
            for u,w in [(-3.37,2),(0,1.46),(3.37,2)]:
                m.box(x+u,y,12.90,w,1.64,.54,WALL)
            for u in (x-1.55,x+1.55):
                m.box(u,y,12.98,1.64,1.64,.08,clear)
                m.box(u,y,12.89,.06,1.64,.10,S)
                for d in (-.425,.425):
                    m.box(u+d,y+.28,12.89,.79,.047,.10,S)
        m.box(x,15.93,12.425,6.72,2.73,.41,'303236')
        m.box(x,15.93,12.201,6.4,2.42,.038,'222737')
    _view(m,'舞台灯桥',-90)
    for z in (10.1,15.6):
        m.box(0,15.24,z,18.6 if z>12 else 21.2,.155,.18,'242933')
        for x in series(5,4.4):
            top = 18.15 if z>12 else 22.02
            m.box(x,(top+15.3175)/2,z,.035,top-15.3175,.035,'424553')
        for x in series(14,1.5):
            m.cyl(x,14.7725,z,.171,.39,'23272f',12)
            m.cyl(x,14.7325,z,.138,.04,brite,12)



def _chords(m, xs, zs, y):
    for x in xs:
        for z in zs:
            m.box(x,y,z,.46,.2,.46,'77929e')
            if x!=xs[-1]:
                m.box(x+2.5,y,z,4.54,.145,.135,STEEL)
            if z!=zs[-1]:
                m.box(x,y,z+2.5,.135,.145,4.54,STEEL)


def _roof(m):
    # j-04: square space grid, alternate pale ceiling panels, suspended high-bay lamps.
    _view(m,'屋架上下弦')
    _chords(m,series(13,5),series(11,5),22.12)
    _chords(m,series(12,5),series(10,5),24.58)
    _view(m,'屋架斜腹杆')
    length=2.5*2**.5
    web=[(.095,0),(.23,0),(length-.095,2.26),(length-.23,2.26)]
    for x in series(12,5):
        for z in series(10,5):
            for u in (-1,1):
                for v in (-1,1):
                    # Bearing at both node caps. Split at the joint, no overlap at the apex.
                    a=45*u if v==1 else 180-45*u
                    m.add('extrude2d('+pts(web)+',-.04,.04) | rot(90,0,0)',
                          x-v*2.5,22.22,z+u*2.5,STEEL,a)
    _view(m,'屋架吊板与高棚灯')
    for i,x in enumerate(series(13,5)):
        for j,z in enumerate(series(11,5)):
            if i in (0,12) or j in (0,10) or (abs(x)<=5 and abs(z)>16):continue
            # The backstage column line and stage-light suspension bay are open.
            # Do not fill these cells: panels/lamp drops would intersect columns
            # or the bridge hangers. The grid chords remain continuous above.
            if x==25 or (x in (10,15) and abs(z)<=10):continue
            m.box(x,21.91,z,.064,.22,.064,S)
            m.box(x,21.75,z,3.18,.1,3.18,'e4dcc9' if (i+j)%3 else 'dfd5bf')
            for dx in (-.793,.793):
                m.box(x+dx,21.689,z,.019,.022,3.17,'cfbfa6')
            if (i+j)%2==0:
                m.cyl(x,21.14,z,.038,.56,STEEL,8)
                m.cyl(x,20.89,z,.246,.25,'5f7780',16,.088)
                m.cyl(x,20.863,z,.214,.027,brite,16)


def _services(m):
    # b-04, gym-04 and j-04: high clerestory, deep piers, paired horizontal
    # pipe runs with a return and multiple rectangular air terminals below.
    for ang in (0,180):
        _view(m,'端窗内柱与风口',ang)
        z=26.69 if ang==0 else 27.66
        for x in (-25,-20,-12,-4,4,12,20,25):
            m.box(x,13.97,z,.61,16.1,.65,WALL)
            m.box(x,23.35,z,.61,2.66,.65,WALL)
        for y in (13.14,18.52):
            m.box(0,y,z-.47,50.61,.415,.29,WALL)
        for x in series(3,8):
            for u in series(3,2.16,x):
                m.box(u,12.6725,z-.46,1.69,.52,.27,'b5c6c9')
                for v in (u-.465,u+.465):
                    m.add('cyl(.09,.038,segs=10) | rot(90,0,0)',v,12.67,z-.306,GRAY)
                for h in (12.394,12.343):
                    m.box(u,h,z-.46,1.61,.037,.26,al)
        _view(m,'双管回弯',ang)
        for j in (0,1):
            x=13.46-.38*j
            y=13.85+.33*j
            high=17.69+.34*j
            m.box(0,y,z-.74,2*x-.155,.155,.155,'f1d197')
            for s in (-1,1):
                m.box(s*x,(y+high)/2,z-.74,.155,high-y+.155,.155,'f1d197')
                length=25-x-.0775
                m.box(s*(25-length/2),high,z-.74,length,.155,.155,'f1d197')
    _view(m,'看台后排内柱',90)
    for x in series(9,5):
        m.box(x,13.97,30,.62,16.1,.58,WALL)
    for y in (17.56,19.28):
        m.box(0,y,29.55,40.62,.31,.32,WALL)
    for u in series(5,5):
        m.box(u,18.145,29.54,1.64,.86,.28,'b3c4c9')
        for y in series(6,.095,18.145):
            m.box(u,y,29.38,1.36,.048,.04,GRAY)
    _view(m,'后台框架',-90)
    for z in (25,30):
        for x in series(9,5):
            m.box(x,13.97,z,.62,16.1,.58,WALL)
        for y in (10,14.5,19):
            m.box(0,y,z-.48,40.62,.4,.38,WALL)
    for y in (10,14.5,19):
        m.box(0,y,27.31,40.62,.23,4.04,'c8c8bc')
