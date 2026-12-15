"""Verify capture evidence and build index-keyed gallery data (no model-key reuse)."""
import argparse, base64, csv, hashlib, io, json, struct, sys
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest',required=True); p.add_argument('--output',required=True)
    p.add_argument('--embed',action='store_true',help='Store PNG base64 in viewPics.js')
    p.add_argument('--data-uri',action='store_true',help='Optional full data URL; parent defaults to bare base64')
    p.add_argument('--variable',default='viewpics',choices=['viewpics','viewPics'],help='Parent pack uses viewpics')
    p.add_argument('--prefix',default='captures',help='Relative PNG URL prefix for external mode')
    p.add_argument('--allow-partial',action='store_true',help='Only for smoke evidence; full gallery requires all indices')
    a=p.parse_args(); manifest=Path(a.manifest).resolve(); m=json.loads(manifest.read_text(encoding='utf8'))
    rows=m['captures']; count=m['view_count']; got=[r['index'] for r in rows]
    if not m['complete']: raise ValueError('Capture run failed; cannot publish its mapping')
    if len(got)!=len(set(got)): raise ValueError('Duplicate view index')
    full=set(got)==set(range(count))
    if not full and not a.allow_partial: raise ValueError(f'Need all {count} indices; got {got}')
    pics={}; pngbytes=0; b64bytes=0
    for r in rows:
        path=(manifest.parent/r['output']).resolve()
        if not path.is_relative_to(manifest.parent): raise ValueError('PNG escapes manifest directory')
        b=path.read_bytes()
        if hashlib.sha256(b).hexdigest()!=r['output_sha256']: raise ValueError('PNG SHA mismatch: '+str(path))
        if b[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',b[16:24])!=(1180,1180): raise ValueError('Invalid PNG dimensions')
        if not r['ready'] or r['calls']<=0 or r['rendered']!=r['index'] or r['rendered_frames_after_ready']<m['frames_required']:
            raise ValueError('Incomplete renderer evidence')
        if not r['source_generator'].lower().startswith('sculta'): raise ValueError('Source is not Sculta')
        encoded=base64.b64encode(b).decode('ascii'); pngbytes+=len(b); b64bytes+=len(encoded)
        pics[str(r['index'])]=('data:image/png;base64,' if a.data_uri else '')+encoded if a.embed else a.prefix.rstrip('/')+'/'+r['output']
    out=Path(a.output).resolve(); out.mkdir(parents=True,exist_ok=True)
    (out/'viewPics.js').write_text('const '+a.variable+'='+json.dumps(pics,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    mapping={'schema':1,'full_gallery':full,'count':count,'index_base':0,'embedded':a.embed,'entries':rows}
    (out/'view-map.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf8')
    fields=['index','title','model','eye','target','fov','source_sha256','output','output_sha256','output_bytes']
    with (out/'view-map.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for r in rows: w.writerow({k:json.dumps(r[k],ensure_ascii=False) if isinstance(r[k],list) else r[k] for k in fields})
    storage={'captured':len(rows),'total_views':count,'png_bytes':pngbytes,'base64_bytes':b64bytes,
             'viewPics_js_bytes':(out/'viewPics.js').stat().st_size,
             'estimated_full_png_bytes':round(pngbytes/len(rows)*count),
             'estimated_full_base64_bytes':round(b64bytes/len(rows)*count),
             'estimate_note':'Extrapolation from selected samples, not final full-gallery size'}
    (out/'storage.json').write_text(json.dumps(storage,indent=2),encoding='utf8')
    print(json.dumps(storage)); return 0
if __name__=='__main__':
    try: sys.exit(main())
    except Exception as e: print('FAILED: '+str(e),file=sys.stderr); sys.exit(1)
