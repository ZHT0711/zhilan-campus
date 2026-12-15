"""19 体育馆 • Sculta, metres. North on the track, east to the forecourt.
Keep the v13 origin and roof perimeter. Photo keys and inferred dimensions in RESULT.md.
"""
from math import cos, radians, sin
from pipe_source import A, S, W, al, gold, num, pts, series, shade, vec

CENTER = (-131, 91)
BLUE = '82bfc9'       # pipe_source.mat writes BLEND, alpha .29
TRIM = '728fa3'
SKIN = 'b8c6cf'
STEEL = '718895'


def _face(m, name, angle=180):
    m.name = '19 体育馆/' + name
    m.origin(*CENTER, angle)


def _arc(sign, radius):
    return [(sign * (27.18 + radius*sin(radians(a))), 25.26 + radius*cos(radians(a)))
            for a in range(0, 91, 5)]


def _plan(m, loop, low, high, color):
    p = pts([(x, -z) for x, z in loop])
    m.add(f'extrude2d({p},0,{num(high-low)})', 0, low, 0, color)


def _upright(m, loop, z, depth, color):
    m.add(f'extrude2d({pts(loop)},0,{num(depth)}) | rot(90,0,0)', 0, 0, z, color)


def _slabs(m):
    _face(m, '基座及层板')
    loop = [(-30.7, -27.35)] + _arc(-1, 3.52)[::-1] + _arc(1, 3.52) + [(30.7, -27.35)]
    _plan(m, loop, .022, .2, 'a2afb6')
    _plan(m, loop, 5.64, 5.92, 'b9baba')
    _plan(m, loop, 24.68, 24.82, 'ccd2d3')
    for x in series(9, 6.32):
        for z in series(7, 7.95):
            m.box(x, 2.92, z, .55, 5.44, .55, 'bdc3c2')
    for z in series(7, 7.95):
        m.box(0, 5.4, z+.64, 61.4, .48, .54, 'abb6b9')


def _vestibule(m):
    _face(m, '北门柱廊')
    m.box(0, 2.92, 28.66, 54.36, 5.44, .24, 'd7dad7')
    m.box(0, 6.525, 28.66, 54.36, 1.21, .24, SKIN)
    for x in series(9, 6.32):
        m.cyl(x, .022, 29.48, .57, .378, A, 24)
        m.cyl(x, .4, 29.48, .47, 6.16, W, 24)
        m.cyl(x, 6.56, 29.48, .47, .31, W, 24, .69)
        if abs(x) < 22:
            u = x + 1.86
            m.box(u, 1.545, 28.827, 1.93, 2.69, .094, '293943')
            for t in (-1, 1):
                m.box(u+t*.48, 1.49, 28.886, .899, 2.52, .024, '3c5159')
                m.box(u+t*.096, 1.26, 28.921, .033, .424, .046, S)
    for s in (-1, 1):
        for j in range(8):
            m.box(s*15.91, 3.15+.105*j, 28.81, 1.54, .059, .06, shade)
    m.box(0, 7, 29.41, 53, .26, 1.26, 'c5c9c9')


def _window(m, x, lo, hi, w, cols, rows, z=28.78):
    # Glazing and rails share edges. Leave the front surface free for the applied fins.
    dx = (w-.07)/cols
    for u in series(cols+1, dx, x):
        m.box(u, (lo+hi)/2, z+.076, .07, hi-lo, .152, TRIM)
    for u in series(cols, dx, x):
        for y in rows:
            m.box(u, y, z+.076, dx-.07, .08, .152, TRIM)
        for a,b in zip([lo]+[y+.04 for y in rows], [y-.04 for y in rows]+[hi]):
            m.box(u, (a+b)/2, z+.042, dx-.07, b-a, .084, BLUE)


def _north(m):
    _face(m, '北幕墙')
    for x in series(5, 5.34):
        _window(m, x, 7.13, 17.88, 5.34, 4, series(7, 1.39, 12.5))
    for x in series(6, 5.34):
        m.box(x, 13.31, 29.151, .29, 12.36, .438, al)
    for x in series(5, 7.29):
        _window(m, x, 18.87, 21.29, 6.68, 5, [20.63])
    for x in series(4, 7.29):
        m.box(x, 20.08, 28.66, .61, 2.42, .24, SKIN)
    m.box(0, 18.375, 28.66, 26.7, .99, .24, SKIN)
    m.box(0, 22.985, 28.66, 54.36, 3.39, .24, SKIN)
    for x in series(35, 1.57):
        m.box(x, 22.985, 28.79, .023, 3.39, .02, '849bad')
    m.box(0, 22.985, 28.808, 54.36, .024, .016, '849bad')
    for s in (-1, 1):
        for low, high, left, right in [(7.13,11.15,13.35,27.18), (11.15,18.87,13.35,22.52),
                                       (18.87,20.51,17.92,22.52), (20.51,21.29,17.92,27.18)]:
            m.box(s*(left+right)/2, (low+high)/2, 28.66, right-left, high-low, .24, SKIN)
        for x in (14.13,15.7,17.27,18.84,20.41,21.98):
            hi = 18.87 if x < 18 else 21.29
            m.box(s*x, (7.13+hi)/2, 28.79, .023, hi-7.13, .02, '849bad')
        for y in series(8,1.68,14.15):
            left = 13.35 if y < 18.87 else 17.92
            right = 27.18 if y < 11.15 else 22.52
            m.box(s*(left+right)/2, y, 28.808, right-left, .024, .016, '849bad')


def _rings(m):
    _face(m, '五环与支座')
    # Same centres in elevation. Stagger the mounting planes so neighbouring tori clear.
    for x,y,z,k in [(-4.52,15.86,29.96,'215caa'), (0,15.86,29.59,'20242b'),
                    (4.52,15.86,29.96,'c12136'), (-2.26,13.94,30.33,'e6b12c'),
                    (2.26,13.94,30.7,'28845d')]:
        m.add('torus(2.17,.178,segs=48) | rot(90,0,0)', x, y, z, k)
        h = y + (2.17 if y>15 else -2.17)
        m.box(x, h, (28.932+z-.178)/2, .115, .1, z-.178-28.932, STEEL)



def _corners(m):
    _face(m, '北角弧窗')
    for s in (-1, 1):
        def band(a,b,lo,hi,k):
            _plan(m, _arc(s, a) + _arc(s, b)[::-1], lo, hi, k)
        for lo,hi in [(.2,5.64), (5.92,11.15), (20.51,24.68)]:
            band(3.28,3.52,lo,hi,SKIN)
        # A solid jamb and a tapered first pane follow the photograph's sloped reveal.
        _upright(m, [(s*22.52,11.15),(s*24.62,20.51),(s*22.52,20.51)],28.54,.24,SKIN)
        _upright(m, [(s*22.52,11.15),(s*22.65,11.15),(s*24.75,20.51),(s*24.62,20.51)],28.78,.185,al)
        for j in range(6):
            lo = 11.15 + 1.56*j
            a = 22.653 + .35*j
            for dy,h,d,k in [(0,1.45,.105,BLUE),(1.45,.11,.185,al)]:
                b = a+dy*.35/1.56
                _upright(m, [(s*b,lo+dy),(s*27.18,lo+dy),(s*27.18,lo+dy+h),
                             (s*(b+h*.35/1.56),lo+dy+h)],28.78,d,k)
                band(3.52,3.52+d,lo+dy,lo+dy+h,k)
            for x in [24.93,26.05,27.15]:
                m.box(s*x,lo+.725,28.921,.054,1.45,.072,TRIM)
            for v in (30,60):
                u,z = _arc(s,3.661)[v//5]
                m.add('box(.054,.072,1.45)',u,lo+.725,z,TRIM,s*v)


def glazing(m):
    # Tangencies at the two north corners, mitres at the south corners.
    for side,ang,edge,span,n,ctr in [('东',90,30.7,52.61,32,-1.045),
                                     ('西',-90,30.7,52.61,32,1.045),
                                     ('南',0,27.35,61.4,36,0)]:
        _face(m, side+'幕墙', ang)
        dx,dy = (span-.08)/n, 24.48/14
        for i,x in enumerate(series(n+1,dx,ctr)):
            m.box(x,12.44,edge+.086,.08,24.48,.172,'94abba')
            if i%4 == 0:
                m.box(x,12.44,edge+.25,.17 if 0<i<n else .08,24.48,.156,'c3cfd6')
        for x in series(n,dx,ctr):
            for j,y in enumerate(series(14,dy,12.44)):
                k = '346289' if j in (0,3,13) else (BLUE if j%3 else '93b2b6')
                m.box(x,y,edge+.051,dx-.08,dy-.078,.102,k)
            for y in series(13,dy,12.44):
                m.box(x,y,edge+.086,dx-.08,.078,.172,TRIM)
            for y in (.2195,24.6605):
                m.box(x,y,edge+.086,dx-.08,.039,.172,TRIM)
    _face(m,'南角收边')
    for s in (-1,1):
        m.box(s*30.786,12.44,-27.436,.172,24.48,.172,'94abba')


def _lattice(m,length,count,edge):
    # Sheared webs with horizontal end faces seat on the chords without overlapping them.
    dx = length/count
    for t in (0,2.38):
        z = edge-t
        m.box(0,22.83,z,length,.127,.155,shade)
        m.box(0,24.74,z,length,.16,.155,al)
        for s in (-1,1):
            d = s*dx/2
            p = [(0,0),(s*.105,0),(d,1.7665),(d-s*.105,1.7665)]
            web = 'extrude2d('+pts(p)+',0,.091) | rot(90,0,0)'
            for x in series(count,dx):
                m.add(web,x,22.8935,z-.0455,STEEL)
    for x in series(count,dx):
        for h in [22.83,24.74]:
            m.box(x,h,edge-1.19,.107,.119,2.225,S)


def canopy(m):
    _face(m,'挑檐与屋面')
    m.box(0,25.215,0,73.23,.79,65.41,'a8b4ba')
    for u in series(86,.845):
        m.box(u,25.647,0,.093,.074,65.34,'c4cdd0')
    for s in (-1,1):
        for u in series(43,1.7):
            m.box(u,25.26,s*32.861,1.675,.54,.312,'c5cfd4',bevel=.085)
        m.box(s*36.73,25.1,0,.23,.296,65.27,al)
        for x in series(3,4.55):
            m.box(x,25.83175,16.34*s,2.9,.2955,21.65,'7295af')
            for z in series(12,1.79,16.34*s):
                m.box(x,25.995,z,2.91,.031,.058,S)
    for a in (0,180,90,-90):
        _face(m,'挑檐桁架',a)
        if abs(a)==90:
            _lattice(m,60.025,23,36.15)
        else:
            _lattice(m,73.08,28,32.47)
    _face(m,'旗杆')
    for x in series(3,2.31,-6.9):
        h = 22.4 if abs(x+6.9)<.01 else 21.85
        m.cyl(x,.12,32.01,.176,.54,al,16)
        m.cyl(x,.66,32.01,.068,h-.54,S,12)
        m.add('sphere(.113)',x,h+.233,32.01,gold)


def shell(m):
    """Single athletics entry: replaces the complete old gym-only tail.

    Retains CENTER, roof outline and curtain-wall tangent points; emits both
    envelope and photographed interior. Do not call glazing/canopy a second time.
    """
    _slabs(m)
    _vestibule(m)
    _north(m)
    _rings(m)
    _corners(m)
    glazing(m)
    canopy(m)
    _face(m, '馆内')

    from gym14 import interior
    interior(m)
