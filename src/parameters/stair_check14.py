"""Audit every pair touching an interior stair, even inside a single building.
Compare the full set before/after using the same conservative bounds. Single
translation equivalence only, keep rotations, mirrors and shape differences.
"""
from route_test import get_boxes, node, cli, Path, json, num, vec, re, subprocess
from collections import defaultdict,Counter
import itertools,sys,os

def indoors(n):return '双跑楼梯' in n or '上行楼梯' in n

def test(source):
    origin=Path.cwd();os.chdir(source)
    solids=get_boxes();os.chdir(origin)
    unique=defaultdict(list);grid=defaultdict(list);seen=set()
    defs={};forms={}
    def shape(i):
        if i not in forms:
            body,v=solids[i][1].rsplit(' | move(',1)
            forms[i]=(defs.setdefault(body,len(defs)),tuple(map(float,v[:-1].split(','))))
        return forms[i]
    def cells(bb):
        return itertools.product(*(range(int((bb[k]-.012)//2),1+int((bb[k+3]+.012)//2)) for k in range(3)))
    for i,(bb,e,n) in enumerate(solids):
        if not indoors(n):continue
        for key in cells(bb):grid[key].append(i)
    for j,(b,e,n) in enumerate(solids):
        if b[3]<-28 or b[0]>28 or b[1]>13 or b[4]<-54:continue
        for i in {u for key in cells(b) for u in grid.get(key,())}:
            if i==j or (indoors(n) and i>j):continue
            a=solids[i][0]
            if any(a[k+3]+.012<b[k] or b[k+3]+.012<a[k] for k in range(3)):continue
            p,u=shape(i);q,v=shape(j)
            unique[(p,q,vec([y-x for x,y in zip(u,v)]))].append((i,j))
    count=Counter();hits=Counter();cases={};joins=Counter();shapes=list(defs);pairs=list(unique)
    print(source,len(pairs),'unique',sum(map(len,unique.values())),'candidates',flush=True)
    for offset in range(0,len(pairs),650):
        block=pairs[offset:offset+650]
        todo=sorted({j for p,q,v in block for j in (p,q)})
        code=['units("m")']+[f'_p{j} = '+shapes[j] for j in todo]
        code.extend(f'_q{idx} = _p{q} | move'+v for idx,(p,q,v) in enumerate(block))
        code.extend(f'clearance(_p{p},_q{idx})' for idx,(p,q,v) in enumerate(block))
        result=subprocess.run([node,cli,'eval','--strict','--scene','-'],input=chr(10).join(code).encode(),capture_output=True,check=True)
        answers=re.findall(r'query: clearance\([^)]*\): (\w+)',result.stdout.decode())
        assert len(answers)==len(block)
        for state,k in zip(answers,block):
            count[state]+=len(unique[k])
            for i,j in unique[k]:
                names=[solids[ii][2].rsplit('/',1)[-1] for ii in (i,j)]
                tag=' + '.join(sorted(names))
                if state=='INTERSECTING':
                    hits[tag]+=1
                    cases.setdefault(tag,[(solids[ii][2],solids[ii][1][:60],solids[ii][0]) for ii in (i,j)])
                if state=='CONTACT' and ('下跑' in tag or '上跑' in tag):joins[tag]+=1
    print(count,hits.most_common(10),joins,flush=True)
    return dict(total=sum(indoors(n) for b,e,n in solids),candidates=sum(count.values()),unique=len(unique),states=count,intersections=hits,examples=cases,contacts=joins)

if __name__=='__main__':
    old=len(sys.argv)>1 and sys.argv[1]=='before'
    rep=test('../refine13' if old else '.')
    Path('stair-before14.json' if old else 'stair-audit14.json').write_text(json.dumps(rep,ensure_ascii=False,indent=2),encoding='utf8')
    if not old:assert rep['states'].get('INTERSECTING',0)==0
