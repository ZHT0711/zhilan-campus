from pathlib import Path
p=Path('west_stand.py');s=Path('../refine13/west_stand.py').read_text(encoding='utf8');a=s.index('def window_base');b=s.index('def tile_stage');s=s[:a]+'''from stand_front14 import west_front

'''+s[b:];s=s.replace('window_base(m);','west_front(m,BASE);');a=s.index('        for x in series(33');b=s.index('        for x in (10.55',a);s=s[:a]+s[b:];p.write_text(s,encoding='utf8')
