"""Verify bootstrap/final viewer JS and all Sculta assets unchanged; link capture hashes."""
import argparse, base64, gzip, hashlib, json, re, sys
from pathlib import Path
from capture import bundle_sha
def load(p):
    html=Path(p).read_bytes().decode('utf-8-sig')
    m=re.search(r'const assets=(\{.*?\}),pics=',html,re.S)
    if not m: raise ValueError('Expected pack.cjs assets JSON')
    assets=json.loads(m.group(1))
    return html,{k:hashlib.sha256(gzip.decompress(base64.b64decode(v))).hexdigest() for k,v in assets.items()}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bootstrap',required=True); p.add_argument('--final',required=True)
    p.add_argument('--manifest',required=True);p.add_argument('--output',required=True)
    p.add_argument('--allow-partial',action='store_true',help='Smoke validation only')
    a=p.parse_args(); bh,ba=load(a.bootstrap);fh,fa=load(a.final)
    if ba!=fa: raise ValueError('Sculta asset set or GLB SHA changed between packs')
    if bundle_sha(bh)!=bundle_sha(fh): raise ValueError('Viewer JS changed between bootstrap and final pack')
    m=json.loads(Path(a.manifest).read_text(encoding='utf8'))
    if not m['complete']: raise ValueError('Capture failed')
    indices=[r['index'] for r in m['captures']]
    if len(indices)!=len(set(indices)): raise ValueError('Duplicate capture index')
    if not a.allow_partial and set(indices)!=set(range(m['view_count'])):
        raise ValueError('Full capture required')
    if m.get('input_viewer_bundle_sha256')!=bundle_sha(bh): raise ValueError('Capture input JS does not match bootstrap')
    if m.get('instrumentation'):
        raise ValueError('Final verification requires native bootstrap hook; in-memory adapter is smoke-only')
    vm=re.search(r'(?:const\s+|,)view[Pp]ics=(\{.*?\})(?:;|,routes=)',fh,re.S)
    if not vm: raise ValueError('Final pack needs index-keyed viewpics (or viewPics) JSON')
    view_pics=json.loads(vm.group(1))
    for r in m['captures']:
        if ba.get(r['model'])!=r['source_sha256']: raise ValueError('Captured model SHA differs: '+r['model'])
        b=(Path(a.manifest).parent/r['output']).read_bytes()
        if hashlib.sha256(b).hexdigest()!=r['output_sha256']: raise ValueError('Captured PNG changed')
        value=view_pics.get(str(r['index']))
        if not value: raise ValueError('Final gallery missing view index '+str(r['index']))
        if value.startswith('data:image/png;base64,'): final_png=base64.b64decode(value.split(',',1)[1])
        elif re.fullmatch(r'[A-Za-z0-9+/]+={0,2}',value): final_png=base64.b64decode(value)
        else:
            path=(Path(a.final).resolve().parent/value).resolve()
            if not path.is_relative_to(Path(a.final).resolve().parent): raise ValueError('External gallery path escapes final package')
            final_png=path.read_bytes()
        if hashlib.sha256(final_png).hexdigest()!=r['output_sha256']: raise ValueError('Final gallery PNG differs from capture')
    result={'passed':True,'viewer_bundle_sha256':bundle_sha(bh),'source_glb_sha256':ba,'captured':len(m['captures']),'view_count':m['view_count']}
    Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print('Verified unchanged model/JS and capture hashes')
if __name__=='__main__':
    try:main()
    except Exception as e:print('FAILED: '+str(e),file=sys.stderr);sys.exit(1)
