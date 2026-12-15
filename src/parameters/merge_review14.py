"""Apply the reviewed, disjoint v14 changes with exact-context guards."""
from pathlib import Path
import argparse, hashlib, json, re, shutil

ROOT = Path(__file__).resolve().parent
DONORS = ROOT.parent / 'review14'
PATCHES = [('gym', 'MERGE.patch'), ('gallery', 'merge14.patch'),
           ('angles', 'angles14.patch'), ('dorm', 'dorm14.patch'),
           ('gate', 'entry14.patch'), ('chengyun', 'chengyun.patch')]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def parse(path):
    lines = path.read_text(encoding='utf8').splitlines()
    i = 0
    while i < len(lines):
        if not lines[i].startswith('--- '):
            i += 1
            continue
        old = lines[i][4:].split('\t')[0]
        i += 1
        assert lines[i].startswith('+++ '), path
        new = lines[i][4:].split('\t')[0]
        name = new.removeprefix('b/')
        assert Path(name).name == name and name.endswith('.py'), name
        i += 1
        hunks = []
        while i < len(lines) and not lines[i].startswith('--- '):
            if not lines[i].startswith('@@ '):
                i += 1
                continue
            assert re.match(r'@@ -\d+(?:,\d+)? \+\d+(?:,\d+)? @@', lines[i]), lines[i]
            i += 1
            before, after = [], []
            while i < len(lines) and not lines[i].startswith(('@@ ', '--- ')):
                line = lines[i]
                if line.startswith((' ', '-')):
                    before.append(line[1:])
                if line.startswith((' ', '+')):
                    after.append(line[1:])
                if line and line[0] not in ' +-\\':
                    raise ValueError((path, line))
                i += 1
            hunks.append((before, after))
        yield name, old == '/dev/null', hunks

def locations(lines, fragment):
    return [i for i in range(len(lines) - len(fragment) + 1)
            if lines[i:i+len(fragment)] == fragment]

def main(apply=False):
    staged, baseline, records = {}, {}, []
    for task, filename in PATCHES:
        for name, added, hunks in parse(DONORS / task / filename):
            target = ROOT / name
            if name not in staged:
                baseline[name] = target.read_bytes() if target.exists() else None
                staged[name] = target.read_text(encoding='utf8') if target.exists() else ''
            lines = staged[name].splitlines()
            for before, after in hunks:
                if added:
                    assert not before
                    if lines == after:
                        continue
                    assert not lines, ('Existing new file differs', name)
                    lines = after
                else:
                    hits = locations(lines, before)
                    if not hits and len(locations(lines, after)) == 1:
                        continue
                    assert len(hits) == 1, ('Context conflict; no files written', name, len(hits), before[:2])
                    pos = hits[0]
                    lines[pos:pos+len(before)] = after
            staged[name] = '\n'.join(lines) + '\n'
            records.append(dict(task=task, file=name, patch=filename))
    for task, name in [('gate', 'gate14.py'), ('courtyard', 'court14.py'),
                       ('courtyard', 'gold-runs14.json')]:
        target = ROOT / name
        data = (DONORS / task / name).read_text(encoding='utf8')
        if target.exists():
            assert target.read_text(encoding='utf8') == data, ('New file differs', name)
        baseline[name] = target.read_bytes() if target.exists() else None
        staged[name] = data
        records.append(dict(task=task, file=name))
    # Keep the established festival layer and its user-visible toggle. The
    # permanent landscape geometry still comes from the new court module.
    name = 'wings_source.py'
    old = ' from court_source import court\n court()'
    new = ' from court14 import court\n court(temporary=True)'
    if old in staged[name]:
        assert staged[name].count(old) == 1
        staged[name] = staged[name].replace(old, new)
    else:
        assert new in staged[name]
    for name, text in staged.items():
        if name.endswith('.py'):
            compile(text, name, 'exec')
        elif name.endswith('.json'):
            json.loads(text)
    report = {'applied': apply, 'changes': records,
              'files': {n: {'before': sha(baseline[n]) if baseline[n] is not None else None,
                             'after': sha(t.encode('utf8'))} for n, t in staged.items()},
              'festival_layer_preserved': True}
    if apply:
        backup = ROOT / '.merge14-backup'
        backup.mkdir(exist_ok=True)
        for name, text in staged.items():
            if baseline[name] is not None and not (backup / name).exists():
                (backup / name).write_bytes(baseline[name])
            (ROOT / name).write_text(text, encoding='utf8', newline='\n')
        (ROOT / 'merge-review14.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    main(parser.parse_args().apply)
