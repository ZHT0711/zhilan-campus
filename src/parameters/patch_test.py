from pathlib import Path
p=Path('stand_test.py');s=p.read_text();s=s.replace("input='\n'.join","input=chr(10).join");s=s[:s.index('for i,a,b in re.findall')]+r"for i,a,b in re.findall(r'^- p(\d+): .*?bbox=\[([^\]]+)\]\.\.\[([^\]]+)\]',data,re.M)}"+s[s.index('\n    assert len(bb)'):];s=s.replace('clearance([^)]*): (w+)',r'clearance\([^)]*\): (\w+)');p.write_text(s)
