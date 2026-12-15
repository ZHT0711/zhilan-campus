"""Evidence-bounded V14 additions. Python writes Sculta only; no shared scene.

Integration: call apply14() immediately after dining_source.dining().
Coordinates use the existing Mesh convention (x, height, depth), metres.
New details are restricted to the photographed serving / dining area.
"""
from pathlib import Path
import json, hashlib
import pipe_source as ps
from pipe_source import Mesh, parts, series, write, steel, al, F, T, jade, ter

PREFIX = '14实证/'


def photo_ceiling():
    """2022 fig 2 + 2024 fig 2: dark suspended runs, bottom vent patches.

    Keep baseline duct solids and hangers; add shallow surfaces only in two
    middle bays. Green flexible connectors and clipped pipe joints are visible.
    Repetition and dimensions within this small patch remain estimates.
    """
    m = Mesh(True, PREFIX+'梁下黑色设备/底面风口')
    for depth in (-.024, 5.306):
        # Baseline bottom is 4.0015 m; recesses are a visual surface treatment.
        for x in series(4, 2.68, 2.28):
            m.box(x, 3.997, depth, .305, .009, .255, 'babebb')
            m.box(x, 3.9905, depth, .245, .004, .195, '414746')
            for offset in series(4, .047):
                m.box(x, 3.987, depth+offset, .219, .003, .012, '78817f')
    m = Mesh(True, PREFIX+'梁下黑色设备/绿色柔性接头与管箍')
    for depth in (-.024, 5.306):
        # Exposed end at x=9.025; existing duct width and depth preserved.
        m.box(8.84, 4.145, depth, .22, .295, .661, '4e8c79')
        for x in (8.72, 8.96):
            m.box(x, 4.145, depth, .018, .302, .67, al)
        # Pipe clips hug existing 0.128 m diameter black paired pipes.
        for x in (6.854, 7.066):
            m.tube((x,3.866,depth-.055), (x,3.866,depth+.055), .0675, 'c17842', 12)


def serving_attachments():
    """2024 fig 2: round white wall accessory, mirror-like monitor trim.

    Classification of the round attachment is deliberately left unspecified.
    Do not invent extra menus, text, windows or doors.
    """
    from dining_photo_details import PHOTO_WINDOWS
    anchors = {}
    for i,x in enumerate(series(5,5.05,1.15)):
        for j,u in enumerate(series(5,.96,x)):
            n=i*5+j+1
            if n in PHOTO_WINDOWS: anchors[n]=u
    m = Mesh(True, PREFIX+'取餐区/圆盘附件与线槽')
    m.origin(9.23,-1.84,-90)
    u=anchors[9]-.69
    m.box(u,3.914,.144,.12,.154,.04,'d9dad3')
    m.tube((u,3.914,.168),(u,3.914,.201),.083,'eeede6',24)
    m.tube((u,3.914,.203),(u,3.914,.211),.063,'d4d9d5',24)
    m.box(u-.104,3.574,.147,.022,.52,.017,'cbd2cd')
    # The photographed tilted monitor is already present in V13.
    return anchors


def dining_lane():
    """2022 fig 2: red / white floor boundary; 2024 fig 2: counter aisle.

    Limit the marking to 9.60 metres of the current estimated serving aisle.
    It is neither a new barrier nor an asserted complete floor plan.
    """
    m=Mesh(True,PREFIX+'就餐区/红白地坪标线（局部估配）')
    for x in (6.50,8.35):
        for j in range(30):
            m.box(x,.2035,-6.60+(j+.5)*.32,.035,.002,.31,
                  'b65451' if j%2==0 else 'eeece2')


def apply14():
    """Append once without renaming or moving any V13 component."""
    if any(p[0].startswith(PREFIX) for p in parts):
        raise RuntimeError('apply14 called twice')
    photo_ceiling()
    anchors=serving_attachments()
    dining_lane()
    return anchors


def evidence_machine():
    """2024-11 fig 1: isolated chopping-machine visual proxy.

    The photograph establishes presence, not dimensions or kitchen location.
    This independent vignette must NOT be inserted into the campus by default.
    Tray, housing, sloped control face and buttons follow the visible outline.
    """
    m=Mesh(name='照片设备样件/切配设备（不定位）')
    m.box(0,.39,0,1.1,.68,.58,steel,bevel=.016)
    for x in (-.42,.42):
        m.box(x,.07,0,.06,.14,.47,'737c80')
    m.box(.10,.818,.02,.93,.052,.64,steel)
    m.box(.10,.761,.02,.72,.062,.46,'818b8d')
    for x in (-.365,.565): m.box(x,.91,.02,.018,.16,.64,steel)
    for z in (-.292,.332): m.box(.10,.91,z,.894,.16,.016,steel)
    # Slanted panel contour: construction estimate, independent of the main model.
    m.add('extrude2d([(-.32,.68),(.0,.68),(-.055,.91),(-.26,.91)],-.22,.22) | rot(90,0,90)',
          -.28,0,.37,'92999a')
    m.box(-.36,.855,.61,.16,.065,.025,'3d484b')
    for x,c in ((-.51,'c54841'),(-.20,'b5c7b6')):
        m.tube((x,.853,.613),(x,.853,.628),.023,c,16)
    # Model comparison mat; no room, door or operational layout asserted.
    m.box(0,-.028,0,1.8,.05,1.3,'dedfd8')
    return m.end()


def audit(base, revised):
    additions=revised[len(base):]
    assert revised[:len(base)] == base, 'V13 component mutation'
    assert additions and all(p[0].startswith(PREFIX) for p in additions)
    protected=('入口实墙','首层/侧窗与后墙','取餐窗','门厅指示牌','首层/门廊')
    for prefix in protected:
        assert [p for p in base if p[0].startswith(prefix)] == [p for p in revised if p[0].startswith(prefix)]
    # From existing table envelope and counter-front envelope, not regulatory criteria.
    table_right=5.51+.9
    counter_face=9.23-.32-.86/2
    data={
        'unit':'metre', 'baseline_parts':len(base), 'revised_parts':len(revised),
        'added_parts':len(additions), 'baseline_components_unchanged':True,
        'door_groups_added':0, 'door_count_verified':False,
        'baseline_estimated_door_groups':{'front':2,'side':8,'rear':1,'total':11},
        'baseline_door_group_note':'仅现有模型统计，不是实拍门数；全数沿用估配',
        'menu_display_additions':0, 'menu_display_geometry_unchanged':True,
        'serving_aisle_estimated_clear_width':round(counter_face-table_right,4),
        'floor_marking_bottom_gap_above_floor':.0005,
        'floor_marking_segments':60,
        'vent_patch_count':8,
        'new_entrance_obstacles':0,
        'kitchen_machine_in_main_model':False,
        'dimensions_measured_on_site':False,
    }
    Path('checks14.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    return data


def export14(revised):
    base=[p for p in revised if not p[0].startswith(PREFIX)]
    audit(base,revised)
    write('Dining',revised)
    # Keep photo ceilings visible in the cutaway; omit upper floors and left wall.
    def keep(p):
        return not p[0].startswith(('楼上','首层/门廊','入口实墙')) and not (
            p[0]=='首层/侧窗与后墙' and p[3][0]<-12.5)
    write('DiningOpen',[p for p in revised if keep(p)],spin=90)
    # Existing screen/detail selection, extended only by new neighbouring attachments.
    detail=[p for p in revised if
            (p[0].startswith('取餐窗') and p[3][2]<4.45 and 1.7<p[3][1]<6.8) or
            (p[0]=='不锈钢餐桌' and 1.7<p[3][1]<6.8 and p[3][0]>.4) or
            (p[0].startswith('首层/柱网') and p[3][0]>0 and 1.7<p[3][1]<6.8) or
            (p[0].startswith((PREFIX+'取餐区',PREFIX+'就餐区')) and 1.7<p[3][1]<6.8 and p[3][0]>0)]
    write('DiningDetail',detail+[
        ('地坪','box(10,6.4,.16)',jade,(5,4.1,.122),0),
        ('窗后','box(.78,5.3,4.71)',ter,(9.64,4.15,2.563),0)],spin=90)
    ceiling=[p for p in revised if
          (p[0].startswith(('首层/梁架','首层/柱网',PREFIX+'梁下')) and -9<p[3][1]<6)
          or (p[0]=='不锈钢餐桌' and -8<p[3][1]<5)]
    write('DiningCeiling14',ceiling,spin=90)
    write('DiningCeilingUnderside14',[(n,e+' | rot(180,0,0)',k,(x,-y,-z),-a)
          for n,e,k,(x,y,z),a in ceiling],spin=90)
    # Isolated underside inspection, cropped by Sculta CSG; never merged into campus.
    duct=next(p for p in base if p[0]=='首层/梁架与管线' and
              p[1]=='box(21.53,0.649,0.287)' and abs(p[3][1]-.024)<1e-6)
    n,e,k,pos,a=duct
    ventclose=[(n,e+' | intersect(box(7,.8,.5),at=(7.49,0,0))',k,pos,a)]
    ventclose += [p for p in revised[len(base):] if p[0].startswith(PREFIX+'梁下')
                  and p[3][0]>2.5 and abs(p[3][1]-.024)<.2
                  and not p[1].startswith('cyl')]
    write('DiningVentClose14',[(n,e+' | rot(180,0,0)',k,(x,-y,-z),-a)
          for n,e,k,(x,y,z),a in ventclose],spin=90)
    write('DiningEntrance14',[p for p in revised if
          p[0].startswith(('入口实墙','首层/门廊')) or
          (p[0].startswith('楼上/前') or p[0]=='楼上/女儿墙与屋面' and p[3][1]<-15)])
    write('DiningKitchenEvidence14',evidence_machine())
    Path('parts14.json').write_text(json.dumps(revised,ensure_ascii=False),encoding='utf8')
    # Scene coordinate mapping for merge, before any model-specific spin.
    camera=[
        {'name':'入口双门与通道','eye':[0,-25,2.1],'target':[-1.8,-16,2.0],'fov':50},
        {'name':'9至11号取餐窗','eye':[5.4,3.7,2.2],'target':[9.03,3.7,2.72],'fov':48},
        {'name':'梁下设备与就餐区','eye':[3,-5,2.0],'target':[5,1,3.85],'fov':60},
    ]
    Path('cameras14.json').write_text(json.dumps({'frame':'Sculta pre-spin XYZ; +Z up',
        'cameras':camera,'campus_transform':'沿用原建筑放置，未改动校园坐标'},ensure_ascii=False,indent=2),encoding='utf8')


if __name__=='__main__':
    import dining_source
    parts.clear()
    dining_source.dining()
    export14(list(parts))
