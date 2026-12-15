from pathlib import Path

def patch(name,fn):
    path=Path(name);s=path.read_text(encoding='utf8');path.write_text(fn(s),encoding='utf8')
patch('inner_stair.py',lambda s:s.replace('outer_edge-.047','outer_edge-.027').replace(',.023,.963',',.018,.963').replace('.968,.036','.968,.029').replace('rail=post+side*(.023+r)','rail=post-side*(.018+r)'))
def main(s):
    a=s.index('def stairwell');b=s.index('def southhall',a)
    return s[:a]+'''from inner_stair import south

def stairwell(y,nxt,x):
    south(Mesh(True,'南楼/双跑楼梯'),y,nxt,x,ground=y==LEVELS[0],terminal=nxt==LEVELS[6])

'''+s[b:]
patch('campus_source.py',main)
def rear(s):
    a=s.index('def _flight');b=s.index('def _guard_platform',a)
    s=s[:a]+'''from inner_stair import flight,screen,compass


'''+s[b:]
    s=s.replace('        if index==len(levels)-1:', '''        m.name=parent+'/平台拼花'
        compass(m,axis,y,-4.34)
        if index==len(levels)-1:
            m.name=parent+'/后梯井护栏' ''')
    s=s.replace('_flight(m,lower_x,OPENING_SOUTH,HALF_PLATFORM_SOUTH,y,mid,ground=index==0)','flight(m,lower_x,OPENING_SOUTH,HALF_PLATFORM_SOUTH,y,mid,FLIGHT_WIDTH,hand,ground=index==0,outer=True)')
    s=s.replace('_flight(m,upper_x,HALF_PLATFORM_SOUTH,OPENING_SOUTH,mid,top)', '''flight(m,upper_x,HALF_PLATFORM_SOUTH,OPENING_SOUTH,mid,top,FLIGHT_WIDTH,-hand,outer=True)
        m.name=parent+'/中缝花格'
        screen(m,axis,y,top,OPENING_SOUTH)''')
    return s.replace("_STEP = '918980'","_STEP = '978e87'").replace("_EDGE = '333234'","_EDGE = '2f2b2b'")
patch('rear_stairs13.py',rear)
patch('route_test.py',lambda s:s.replace("n.endswith(('后梯下跑','后梯上跑'))","n.endswith(('后梯下跑','后梯上跑','前梯下跑','前梯上跑'))").replace('(.855 if j>=12 else -.853)','(.854 if j>=12 else -.854)').replace('50.116-j*.33 if j<12 else 46.496','50.115-j*.33 if j<12 else 46.485').replace('-.853,45.506','-.854,45.506').replace('+.855,45.506','+.854,45.506'))
