"""West grandstand front from two 2025 shots. Bay count follows the existing footprint."""
from pipe_source import *


def west_front(m,base):
    # Dark open-work screens stand out from rectangular recesses. A stone sill,
    # thin reddish cap, rainwater pipes and a projecting tiled band frame them.
    m.name='21 西看台/窗洞后墙'
    m.box(0,(base+.022)/2,-.38,111,base-.022,11.86,'b6a69e')
    tile='ded3c7';metal='252932'
    m.name='21 西看台/窗间墙'
    for y,h in ((.221,.398),(2.77,.78)):
        m.box(0,y,5.93,111,h,.76,'ad9e93')
    for k,x in enumerate(series(24,4.74)):
        w= .52 if 0<k<23 else 1.25
        if not k or k==23:x+=(.365 if k else -.365)
        m.box(x,1.40,5.93,w,1.96,.76,'ab9c8f')
        for j,y in enumerate(series(4,.49,1.4)):m.box(x,y,6.332,w-.006,.484,.044,tile)
        if k in (3,8,15,20):
            m.cyl(x,.022,6.433,.055,2.698,'d5c5b9',16)
            for y in (.16,1.35,2.55):m.add('pipe(.062,.055,.044,segs=16)',x,y,6.433,'86796a')
    m.name='21 西看台/檐口与饰面'
    for x in series(185,.6):
        m.box(x,.221,6.335,.594,.389,.05,tile)
        m.box(x,2.567,6.335,.594,.367,.05,tile)
        m.box(x,2.959,6.533,.594,.387,.042,'e3d9d1')
    m.box(0,2.955,6.411,111,.41,.202,'aa9484')
    m.box(0,2.735,6.52,111,.03,.248,'f0e7db')
    m.name='21 西看台/底层窗与黑色竖格'
    for x in series(23,4.74):
        m.box(x,1.4,5.594,4.22,1.96,.088,'304151')
        for u in series(4,1.035,x):
            m.box(u,1.226,5.648,1.003,1.536,.02,'4a5963')
            m.box(u,2.182,5.648,1.003,.293,.02,'627684')
        m.box(x,.443,6.046,4.22,.046,.768,'914f38')
        for y in (.572,2.166):m.box(x,y,6.302,4.22,.052,.066,metal)
        for j,u in enumerate(series(27,.157,x)):
            m.box(u,1.369,6.302,.041 if j%13==0 else .031,1.542,.05,metal)
        for u in series(3,2.041,x):m.box(u,2.286,6.302,.044,.188,.054,metal)
    m.name='21 西看台/栏杆与压顶'
    for mid,top,width,n in ((-33,base,45,29),(0,3.260,21,14),(33,base,45,29)):
        p=width/n
        for x in series(n,p,mid):
            for side in (-1,1):m.box(x+side*(p/2-.061),top+.49,6.12,.044,.98,.052,S)
            for y in (.245,.49,.735):m.tube((x-p/2+.083,top+y,6.12),(x+p/2-.083,top+y,6.12),.018,S,12)
        m.tube((mid-width/2+.005,top+1.012,6.12),(mid+width/2-.005,top+1.012,6.12),.032,S,16)
