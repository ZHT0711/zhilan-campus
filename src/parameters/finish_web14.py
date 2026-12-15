"""Keep the old 69 view IDs and append six v14 inspection views."""
from pathlib import Path
import json, shutil

ROOT=Path(__file__).resolve().parent

def update(name, old, new):
    p=ROOT/name; text=p.read_text(encoding='utf8')
    if new in text:
        return
    assert text.count(old)==1,(name,old[:80])
    p.write_text(text.replace(old,new),encoding='utf8',newline='\n')

update('template.html','const assets=__assets__,pics=__pics__,routes=__routes__;',
       'const assets=__assets__,pics=__pics__,viewpics=__viewpics__,routes=__routes__;')
update('template.html','<h2>校园楼栋与文化长廊</h2>',
       '<h2>校园楼栋与文化长廊</h2><p><a href="#gymopen">体育馆开顶</a>　<a href="#gymroof">网架</a>　<a href="#windows">9—11号取餐窗</a>　<a href="#vents">梁下设备</a>　<a href="#standbase">看台底层</a>　<a href="#stairphoto">楼内梯踏面</a></p>')
update('template.html','北侧暂按五层、南侧按七层连通，北楼环线为六层。',
       '北楼环线与后两座内梯为六层，南楼及前两座内梯为七层。四角分布依据现场说明，轴位和首跑方向仍待图证。')
for name in ('webtest.py','pagescheck.py'):
    p=ROOT/name; text=p.read_text(encoding='utf8').replace('count==69','count==75')
    p.write_text(text,encoding='utf8',newline='\n')
update('webtest.py',"'doors','stairs','rearstairs'],45)",
       "'doors','stairs','rearstairs','gymopen','gymroof','windows','vents','standbase','stairphoto'],45)")
update('webtest.py','if i in [8,15,22,23,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43]:',
       'if i in [8,15,22,23,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,69,70,71,72,73,74]:')
history=ROOT/'history'/'ChangdeZhilanSchoolViewer.html'
if not history.exists():
    source=ROOT.parents[1]/'zhilan-campus'/'history'/'ChangdeZhilanSchoolViewer.html'
    assert source.exists(),source
    history.parent.mkdir(exist_ok=True);shutil.copyfile(source,history)
parameters=dict(photo_index=11,located_to_corner=False,surveyed=False,
                compass_petals=6,edge_ratio=.13091,
                south_width_m=1.626,north_width_m=1.72,
                south_edge_m=1.626*.13091,north_edge_m=1.72*.13091,
                four_corner_detail_reuse='unverified estimate from one photograph',
                first_flight_directions='not confirmed by a floor plan')
(ROOT/'stair-params14.json').write_text(json.dumps(parameters,ensure_ascii=False,indent=2),encoding='utf8')
print('75 views; original 69 IDs and anchors preserved; history copied unchanged')
