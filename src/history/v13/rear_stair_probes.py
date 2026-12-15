from route_support import *
REAR_STAIR_AXES = (-22.44, 20.88)
REAR_BRIDGE_AXES = (-24.45, 22.05)
REAR_STAIR_LEVELS = (.132, 3.37, 6.92, 10.47, 14.02, 17.57)
ROOM_NORTH, ROOM_SOUTH, ROOM_WIDTH = -12.35, -3.55, 8.12
OPENING_NORTH, OPENING_SOUTH, OPENING_WIDTH = -10.80, -5.14, 3.72
HALF_PLATFORM_SOUTH = -9.10
FLIGHT_WIDTH, FLIGHT_OFFSET, TREAD = 1.72, .89, .33
STEPS_PER_FLIGHT = 12
FLOOR_THICKNESS, STAIR_THICKNESS = .22, .20
BYPASS_OFFSET, BYPASS_SOUTH, BYPASS_NORTH = 2.82, -4.30, -11.50
_FLOOR = 'd7cebc'
_STEP = '918980'
_EDGE = '333234'
_GUARD = 'e0e6e5'

def rear_stair_probes(axes=REAR_STAIR_AXES, bridge_axes=REAR_BRIDGE_AXES,
                      levels=REAR_STAIR_LEVELS, *, mirror_east=False):
    """Return route_test records (tag, kind, x, z, y, width, depth)."""
    rows=[]

    def segment(tag,a,b,y,w):
        x,z=a
        u,v=b
        if a!=b:
            rows.append((tag,'walk',(x+u)/2,(z+v)/2,y,abs(x-u) or w,abs(z-v) or w))
        count=max(1,round((abs(x-u)+abs(z-v))/.35))
        for j in range(count+1):
            q=j/count
            rows.append((tag,'floor',x+(u-x)*q,z+(v-z)*q,y,.05,.05))

    for x,bridge in zip(axes,bridge_axes,strict=True):
        side=-1 if x<0 else 1
        offset=-FLIGHT_OFFSET if mirror_east and side>0 else FLIGHT_OFFSET
        for f,y in enumerate(levels):
            tag=f'{"RearNW" if side<0 else "RearNE"}/L{f+1}'
            segment(tag+'/bridge-join',(bridge,7.30),(bridge,5.08),y,1.2)
            segment(tag+'/corridor-turn',(bridge,5.08),(x,5.08),y,1.2)
            segment(tag+'/approach',(x,5.08),(x,BYPASS_SOUTH),y,1.2)
            bypass=x+side*BYPASS_OFFSET
            segment(tag+'/bypass-in',(x,BYPASS_SOUTH),(bypass,BYPASS_SOUTH),y,1.2)
            segment(tag+'/bypass',(bypass,BYPASS_SOUTH),(bypass,BYPASS_NORTH),y,1.2)
            segment(tag+'/bypass-out',(bypass,BYPASS_NORTH),(x,BYPASS_NORTH),y,1.2)
            top_floor=f==len(levels)-1
            lanes=([offset] if not top_floor else [])+([-offset] if f else [])
            for lane in lanes:
                segment(tag+'/landing-turn',(x,BYPASS_SOUTH),(x+lane,BYPASS_SOUTH),y,1.45)
                segment(tag+'/landing-to-step',(x+lane,BYPASS_SOUTH),(x+lane,OPENING_SOUTH+.028),y,1.50)
            if top_floor:
                continue
            count=2*STEPS_PER_FLIGHT
            rise=(levels[f+1]-y)/count
            for j in range(count):
                u=j%STEPS_PER_FLIGHT
                low=j<STEPS_PER_FLIGHT
                z=OPENING_SOUTH-(u+.5)*TREAD if low else HALF_PLATFORM_SOUTH+(u+.5)*TREAD
                foot=(x+(offset if low else -offset),z,y+(j+1)*rise)
                step=f'{tag}/step{j+1}'
                rows.append((step,'walk',*foot,1.50,.30))
                rows.append((step,'floor',*foot,.045,.045))
            mid=y+STEPS_PER_FLIGHT*rise
            turn=(OPENING_NORTH+HALF_PLATFORM_SOUTH)/2
            segment(tag+'/half-in',(x+offset,HALF_PLATFORM_SOUTH+.045),(x+offset,turn),mid,1.50)
            segment(tag+'/half-turn',(x+offset,turn),(x-offset,turn),mid,1.50)
            segment(tag+'/half-out',(x-offset,turn),(x-offset,HALF_PLATFORM_SOUTH-.045),mid,1.50)
    return rows
