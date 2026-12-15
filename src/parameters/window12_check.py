"""Compare the original and revised _frame on the real corner-building inputs."""
import ast
from collections import Counter
from itertools import combinations
from pathlib import Path
import os
import re
import subprocess

import angles_source as angles
from rebuild import cli, node
from site_source import assemble


ROOT = Path(__file__).resolve().parent
AUDIT = ROOT / 'window12-audit'
ORIGINAL = ROOT / 'traces/angles_baseline.py'
LINE_LIMIT = 4096


def baseline_frame():
    original = ast.parse(ORIGINAL.read_text(encoding='utf8'))
    revised = ast.parse((ROOT / 'angles_source.py').read_text(encoding='utf8'))
    for tree in (original, revised):
        frame = next(item for item in tree.body if getattr(item, 'name', '') == '_frame')
        tree.body.remove(frame)
        if tree is original:
            baseline = ast.Module(body=[frame], type_ignores=[])
    assert ast.dump(original) == ast.dump(revised)
    namespace = vars(angles).copy()
    exec(compile(baseline, str(ORIGINAL), 'exec'), namespace)
    return namespace['_frame']


def collect(build, frame):
    windows = []
    generated = []

    def capture(m, x, y, z, w, h, n=2, k='507a77'):
        windows.append((m.name, m.o, x, y, z, w, h, n, k))
        start = len(m.dest)
        frame(m, x, y, z, w, h, n, k)
        generated.extend(m.dest[start:])

    saved = angles._frame
    rng_state = angles.rng.getstate()
    angles._frame = capture
    angles.parts.clear()
    try:
        build()
        return windows, generated, angles.parts[:]
    finally:
        angles._frame = saved
        angles.rng.setstate(rng_state)
        angles.parts.clear()


def val(expr):
    return tuple(map(float, expr[expr.index('(')+1:expr.index(')')].split(',')))


def sample(label, frame, z, w, h, n, color, render):
    m = angles.Mesh()
    frame(m, 0, 0, z, w, h, n, color)
    items = m.end()
    lines = ['units("m")']
    for i, (_, expr, k, pos, _) in enumerate(items):
        lines.append(f'p{i} = {expr} | move{angles.vec(pos)}' + angles.mat(k))
    pairs = list(combinations(range(len(items)), 2))
    lines += [f'clearance(p{i},p{j})' for i,j in pairs]
    path = AUDIT / f'{label}.sculta'
    path.write_text('\n'.join(lines) + '\n', encoding='utf8')
    args = [node, cli, 'eval', '--strict', '--critique', '--scene']
    if render:
        args += ['--render', path.with_suffix('.png'), '--size', '900',
                 '--view', 'front' if z > 0 else 'back']
    result = subprocess.run([*args, path], capture_output=True, check=True, encoding='utf8')
    path.with_suffix('.log').write_text(result.stdout, encoding='utf8')
    assert len(re.findall(r'^- p\d+:.*WT=ok NM=0 B=0 ', result.stdout, re.M)) == len(items)
    rows = re.findall(r'query: clearance\(p(\d+), p(\d+)\): (\w+)', result.stdout)
    assert len(rows) == len(pairs)
    counts = Counter(state for _, _, state in rows)
    volume = 0
    if all(expr.startswith('box(') for _, expr, *_ in items):
        for i, j in pairs:
            a, b = items[i], items[j]
            overlap = [max(0, min(x+dx/2,y+dy/2)-max(x-dx/2,y-dy/2))
                       for x,y,dx,dy in zip(a[3],b[3],val(a[1]),val(b[1]))]
            volume += angles.prod(overlap)
    assert 'WT=ok' in result.stdout
    return len(items), counts, volume


def main():
    old = baseline_frame()
    new = angles._frame
    a, aa, original = collect(assemble, old)
    b, bb, revised = collect(assemble, new)
    assert a == b
    set_a, set_b = set(aa), set(bb)
    assert len(set_a) == len(aa) and len(set_b) == len(bb)
    assert [item for item in original if item not in set_a] == [item for item in revised if item not in set_b]
    AUDIT.mkdir(exist_ok=True)
    counts = []
    for label, items in (('before', original), ('after', revised)):
        target = AUDIT / label
        target.mkdir(exist_ok=True)
        os.chdir(target)
        try:
            angles.write('Campus', items)
            counts.append(len(Path('Campus.sculta').read_text(encoding='utf8').splitlines()))
        finally:
            os.chdir(ROOT)
    assert counts[1] < counts[0]
    print('Campus lines including units:', counts, 'single-batch difference:', LINE_LIMIT-counts[1])
    for name in ('办公楼','图书馆'):
        expected = {'前面':5,'背面':10}
        if name == '图书馆':
            expected['侧面'] = 2
        for side, count in expected.items():
            tally = Counter(round(y,2) for group, _, _, y, z, *_ in a
                            if name in group and '/外立面' in group
                            and side == ('侧面' if '侧面' in group else '前面' if z>0 else '背面'))
            assert sorted(tally.items()) == [(round(2+3.61*j,2), count) for j in range(5)]
            print(name, side, sorted(tally.items()))
    types = Counter((z>0,w,h,n,k) for _, _, _, _, z,w,h,n,k in a)
    print('total windows:', len(a), 'sampled types:', len(types))
    total = 0
    for i, ((front,w,h,n,k), quantity) in enumerate(sorted(types.items())):
        z = .5 if front else -.5
        before = sample(f'before-{i}', old, z, w,h,n,k, n in (3,12))
        after = sample(f'after-{i}', new, z, w,h,n,k, n in (3,12))
        assert after[1] == {'CLEAR': after[0]*(after[0]-1)//2}
        total += before[1]['INTERSECTING'] * quantity
        print(f'{i} {w}x{h} n={n} front={front} quantity={quantity}', before, after)
    print('same-window intersecting pairs:', total, '-> 0')


if __name__ == '__main__':
    main()
