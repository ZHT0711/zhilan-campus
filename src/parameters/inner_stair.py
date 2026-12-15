"""Photo 11: terrazzo with a dark return, metal rail, curled divider, tiled dado.
Dimensions and symmetry are estimates. World plan z is south, y is height.
Each colour band has a continuous stepped profile. Ends butt against the slabs.
"""
from pipe_source import *

TREAD=.33
N=12
FSTART=.28
FTURN=FSTART-N*TREAD
FEND=-5.31
FX=.854
FCL='978e87'
EDGE='2f2b2b'
GRILLE='927b60'
# Photo 11 supports this proportion and a six-point inlay. The photo is not
# located to a campus corner; reuse across the four inserts is an estimate.
EDGE_RATIO=.13091
COMPASS_PETALS=6


def flight(m,x,start,finish,bottom,top,width,hand,ground=False,outer=False):
    step=(finish-start)/N
    rise=(top-bottom)/N
    assert abs(abs(step)-TREAD)<1.e-6
    profile=[]
    for j in range(N):
        profile.extend([(start+j*step,(j+1)*rise),(start+(j+1)*step,(j+1)*rise)])
    thick=.20
    profile.append((finish,top-bottom-thick))
    if ground:
        profile.append((start+(finish-start)*thick/(top-bottom),0))
        profile.append((start,0))
    else:profile.append((start,-thick))
    outer_edge=width/2
    inner=outer_edge-width*EDGE_RATIO
    for a,b,k in ((-outer_edge,-inner,EDGE),(-inner,inner,FCL),(inner,outer_edge,EDGE)):
        m.add('extrude2d('+pts(profile)+','+num(-b)+','+num(-a)+') | rot(90,0,-90)',x,bottom,0,k)
    # Support cylinders sit on the steps. The rails mount beside the posts.
    # The top rail returns over the post line, secondary tubes are offset to it.
    for side in ((-hand,hand) if outer else (-hand,)):
        post=x+side*(outer_edge-.027)
        for j in (0,4,8,11):
            # Seat against the rounded profile. Reserve a micrometre for Pipe's transform precision.
            m.cyl(post,bottom+rise*(j+1)+1.e-6,start+step*(j+.5),.018,.963-1.e-6,S,16)
        for h,r in ((.304,.014),(.505,.014),(.706,.014),(.968,.029)):
            rail=post-side*(.018+r)
            def endpoint(i):return (rail,bottom+rise*(i+1)+h,start+step*(i+.5))
            m.tube(endpoint(-.32),endpoint(11.32),r,S,16)


def screen(m,axis,base,top,start):
    # Bars, ties and scrolls are set in consecutive planes around the centre.
    n=24;step=.162;mid=start-N*TREAD/2
    depth=n*step
    for z in series(n+1,step,mid):
        m.box(axis-.008,(top+base)/2,z,.015,top-base,.015,GRILLE)
    for h in (.15,1.13,2.13,top-base-.13):
        m.box(axis+.006,base+h,mid,.013,.027,depth+.015,'836d52')
    # A flat rolled scroll with a curved hook, laid out in the vertical plane.
    # The gap between consecutive stems leaves room for the bend.
    for side in (-1,1):
        arc=[(side*(.154+.038*cos(t*pi/12)),.563+.055*sin(t*pi/12)) for t in range(13)]
        contour=[(side*.002,.001),(side*.015,.001)]+arc+[(side*.130,.563)]+[(side*(.154+.024*cos(t*pi/12)),.563+.041*sin(t*pi/12)) for t in range(11,-1,-1)]
        expr='extrude2d('+pts(contour)+',.014,.024) | rot(90,0,-90)'
        for z in series(8,step*3,mid):m.add(expr,axis+.0365,base+1.13,z,GRILLE)


def compass(m,x,y,z):
    # Six inlaid kites. Radius, phase and four-corner reuse remain estimates.
    for j in range(COMPASS_PETALS):
        a=j*2*pi/COMPASS_PETALS
        outline=[(r*cos(a+t),r*sin(a+t)) for r,t in ((0,0),(.379,-pi/COMPASS_PETALS),(.754,0),(.379,pi/COMPASS_PETALS))]
        m.add('extrude2d('+pts(outline)+',0,.002)',x,y,z,('91b3af','d8c6a6')[j%2])


def south(m,base,top,axis,*,ground=False,terminal=False):
    parent=m.name
    hand=1 if axis<0 else -1
    mid=(top+base)/2
    cap=top-(.36 if ground else .22)
    m.name=parent+'/墙面与釉面砖'
    # The floor aperture is 3.36 m clear. Keep the tiles outside its edges.
    m.box(axis,(base+cap)/2,-5.43,3.68,cap-base,.24,W)
    for s in (-1,1):
        m.box(axis+s*1.769,(base+cap)/2,-1.38,.142,cap-base,7.86,W)
        for j in range(4):
            for z in series(24,7.86/24,-1.38):
                m.box(axis+s*1.689,base+.157+j*.314,z,.018,.311,7.86/24-.003,'dfddd6' if (j+int(abs(z)*3))%3 else 'e4e1d9')
    m.name=parent+'/转角平台'
    m.box(axis,mid-.1,(FEND+FTURN)/2,3.36,.20,FTURN-FEND,'d9d1c0')
    m.name=parent+'/拼花'
    compass(m,axis,base,1.51)
    if terminal:compass(m,axis,top,1.51)
    m.name=parent+'/前梯下跑'
    flight(m,axis+hand*FX,FSTART,FTURN,base,mid,1.626,hand,ground)
    m.name=parent+'/前梯上跑'
    flight(m,axis-hand*FX,FTURN,FSTART,mid,top,1.626,-hand)
    m.name=parent+'/中缝花格'
    screen(m,axis,base,top,FSTART)
    m.name=parent
