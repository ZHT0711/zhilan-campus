from west_stand import *
from rebuild import node,cli
from itertools import chain
from collections import Counter,defaultdict
import subprocess,re

def sculta(src):
    p=subprocess.run([node,cli,'eval','--strict','--scene','-'],input=chr(10).join(src).encode(),capture_output=True)
    if p.returncode:raise RuntimeError(p.stderr.decode()[:540])
    return p.stdout.decode()

def check():
    m=Mesh(True);west_stand(m)
    forms={};solids=[]
    for group,expr,k,pos,ang in parts:
        assert ang==0
        tag=forms.setdefault(expr,len(forms));solids.append((tag,pos,group))
    src=['units("m")']+[f'p{j} = '+expr for expr,j in forms.items()]
    data=sculta(src);bb={int(i):list(map(float,(a+','+b).split(','))) for i,a,b in re.findall(r'^- p(\d+): .*?bbox=\[([^\]]+)\]\.\.\[([^\]]+)\]',data,re.M)}
    assert len(bb)==len(forms)==data.count('WT=ok NM=0 B=0')
    boxes=[[b+pos[i%3] for i,b in enumerate(bb[tag])] for tag,pos,_ in solids]
    # Conservative bounds, Sculta reports min/max rounded to 0.01m. Compare every repeated pair up to translation.
    pairs=defaultdict(list);active=[]
    for i in sorted(range(len(boxes)),key=lambda i:boxes[i][0]):
        a=boxes[i];active=[j for j in active if boxes[j][3]+.0101>=a[0]]
        for j in active:
            b=boxes[j]
            if a[4]+.0101<b[1] or b[4]+.0101<a[1] or a[5]+.0101<b[2] or b[5]+.0101<a[2]:continue
            t,p,_=solids[i];u,q,_=solids[j];pairs[(t,u,vec([y-x for x,y in zip(p,q)]))].append((i,j))
        active.append(i)
    queries=list(pairs);c=Counter();errors=[];ex=list(forms)
    print('stand',len(solids),len(queries),sum(map(len,pairs.values())),flush=True)
    for a in range(0,len(queries),300):
        qs=queries[a:a+300];defs=sorted(set(chain.from_iterable((i,j) for i,j,v in qs)))
        src=['units("m")']+[f'_p{j} = '+ex[j] for j in defs]+[f'_q{k} = _p{j} | move'+v for k,(i,j,v) in enumerate(qs)]
        data=sculta(src+[f'clearance(_p{i},_q{k})' for k,(i,j,v) in enumerate(qs)])
        stats=re.findall(r'query: clearance\([^)]*\): (\w+)',data);assert len(stats)==len(qs)
        for status,q in zip(stats,qs):
            c[status]+=len(pairs[q]);i,j=pairs[q][0]
            if status not in ('CLEAR','CONTACT'):errors.append([status,len(pairs[q]),solids[i],solids[j],ex[q[0]][:48],ex[q[1]][:48]])
    report=dict(total=len(solids),tested_pairs=sum(c.values()),unique_queries=len(queries),results=c,discrepancies=errors)
    Path('standcheck.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(c,errors[:3]);assert not errors
if __name__=='__main__':check()
