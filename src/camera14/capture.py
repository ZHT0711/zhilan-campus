"""Capture actual Sculta WebGL canvas views. No download/install required.
--viewer: offline HTML; --url: live URL with read-only hook, or use --viewer-source.
All indices are zero-based. Fail-fast; successful partial results remain reviewable.
"""
import argparse, contextlib, hashlib, http.server, json, os, re, subprocess
import sys, threading, time, urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = os.environ.get('ZHILAN_CHROME') or __import__('shutil').which('google-chrome') or __import__('shutil').which('chromium') or str(Path(os.environ.get('PROGRAMFILES',''))/'Google/Chrome/Application/chrome.exe')
DATASET_ADAPTER = r'''(() => {
 if(window.__cameraCapture) return;
 const sourceInfo=async()=>{
  const b=await (await fetch(document.getElementById('download').href)).arrayBuffer(),u=new Uint8Array(b),d=new DataView(b);
  if(d.getUint32(0,true)!==0x46546c67)throw Error('Source is not GLB');
  const j=JSON.parse(new TextDecoder().decode(u.slice(20,20+d.getUint32(12,true))));
  return {sha256:Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join(''),bytes:b.byteLength,generator:j.asset?.generator};
 };
 Object.defineProperty(window,'__cameraCapture',{get:()=>{
  const s=document.body.dataset,model=document.getElementById('download').download.replace(/\.glb$/i,''),index=+s.selected;
  return {version:2,count:document.querySelectorAll('#strip button').length,index,selected:index,
   title:document.getElementById('where').textContent,model,renderModel:s.renderedAsset,
   ready:s.ready==='true'&&s.renderedAsset===model&&+s.view===index&&!!s.cameraEye&&!!s.cameraTarget,
   fallback:s.fallback==='true'||s.mode==='images',frame:+s.frame||0,calls:+s.calls||0,
   rendered:s.view===undefined?null:+s.view,sequence:index,renderSequence:+s.view,
   eye:s.cameraEye?JSON.parse(s.cameraEye):null,target:s.cameraTarget?JSON.parse(s.cameraTarget):null,
   fov:+s.cameraFov,aspect:+s.cameraAspect,statistics:{...s},sourceInfo};
 }});
})()'''

def sha(b): return hashlib.sha256(b).hexdigest()
def write_json(p, v):
    tmp = p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(v, ensure_ascii=False, indent=2), encoding='utf8')
    tmp.replace(p)

def indices(text, count):
    if not text or text == 'all': return list(range(count))
    out = []
    for part in text.split(','):
        if re.fullmatch(r'\d+-\d+', part):
            a, b = map(int, part.split('-'))
            if b < a: raise ValueError('Reversed index range: '+part)
            out.extend(range(a, b+1))
        elif part.isdigit(): out.append(int(part))
        else: raise ValueError('Invalid indices: '+part)
    out = list(dict.fromkeys(out))
    if not out or any(i < 0 or i >= count for i in out):
        raise ValueError(f'Indices outside 0..{count-1}: {out}')
    return out

def instrument(html, source, node):
    p = subprocess.run([node, str(HERE/'instrument.cjs')], input=json.dumps({'source':str(source)}),
                       text=True, encoding='utf8', capture_output=True, timeout=60)
    if p.returncode: raise RuntimeError('Viewer bundle failed: '+p.stderr[-3000:])
    result = json.loads(p.stdout)
    scripts = list(re.finditer(r'<script\b[^>]*>(.*?)</script\s*>', html, re.S|re.I))
    matches = [m for m in scripts if m.group(1).strip() == result['original'].strip()]
    if len(matches) != 1:
        raise RuntimeError('SOURCE_MISMATCH: rebuilt viewer does not exactly match HTML bundle. '
                           'Use the matching source/dependencies or have main agent append capture-hook.js and repack.')
    m = matches[0]
    return html[:m.start(1)]+result['instrumented']+html[m.end(1):], result['source_sha256']

def bundle_sha(html):
    scripts=list(re.finditer(r'<script\b[^>]*>(.*?)</script\s*>',html,re.S|re.I))
    if not scripts: raise RuntimeError('No inline viewer script')
    return sha(scripts[-1].group(1).strip().encode('utf8'))

@contextlib.contextmanager
def local_page(path, html):
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self,*a,**kw): super().__init__(*a,directory=str(path.parent),**kw)
        def log_message(self,*a): pass
        def do_GET(self):
            if urllib.parse.unquote(urllib.parse.urlsplit(self.path).path) == '/'+path.name:
                b = html.encode('utf8'); self.send_response(200)
                self.send_header('Content-Type','text/html; charset=utf-8')
                self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
            else: super().do_GET()
    server = http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thread = threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    try: yield f'http://127.0.0.1:{server.server_port}/'+urllib.parse.quote(path.name)
    finally: server.shutdown(); server.server_close(); thread.join(timeout=2)

def run(args):
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageStat
    out = Path(args.output).resolve(); out.mkdir(parents=True, exist_ok=True)
    if (out/'manifest.json').exists():
        previous=json.loads((out/'manifest.json').read_text(encoding='utf8'))
        if previous.get('captures'):
            print('FAILED: output contains previous captures; use a fresh directory',flush=True)
            return 1
    report = {'schema':1,'complete':False,'size':[1180,1180],'indices_zero_based':True,
              'requested_indices':args.indices,'frames_required':args.frames,'captures':[]}
    write_json(out/'manifest.json',report)
    errors=[]; console=[]; blocked=[]; current=None; started=time.monotonic()
    stage='input'
    def log(s): print(s,flush=True)
    with contextlib.ExitStack() as stack:
        try:
            local = Path(args.viewer).resolve() if args.viewer else None
            if args.url and args.url.startswith('file:'):
                local = Path(urllib.parse.unquote(urllib.parse.urlsplit(args.url).path).lstrip('/'))
            report['input'] = str(local) if local else args.url
            if local:
                raw=local.read_bytes(); html=raw.decode('utf-8-sig'); report['html_sha256']=sha(raw)
                report['input_viewer_bundle_sha256']=bundle_sha(html)
                source = Path(args.viewer_source).resolve() if args.viewer_source else next(
                    (p for p in [local.parent/'source/viewer.js',local.parent/'viewer.js'] if p.exists()),None)
                if '__cameraCapture' not in html and not all(k in html for k in ['renderedAsset','cameraEye','cameraTarget','cameraFov','cameraAspect']):
                    if source is None: raise RuntimeError('No read-only hook and no viewer.js; supply --viewer-source')
                    html, report['viewer_source_sha256'] = instrument(html,source,args.node)
                    report['instrumentation']='exact original bundle match; appended read-only hook in memory'
                report['executed_viewer_bundle_sha256']=bundle_sha(html)
                url=stack.enter_context(local_page(local,html))
            else: url=args.url
            pw=stack.enter_context(sync_playwright())
            stage='browser launch'
            flags=['--no-first-run','--no-default-browser-check']
            if args.disable_webgl: flags.append('--disable-webgl')
            if args.software_webgl: flags.extend(['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            # Nonpersistent context: Playwright creates an isolated temporary profile.
            browser=pw.chromium.launch(executable_path=args.chrome,headless=True,args=flags,
                                      timeout=args.timeout*1000)
            stack.callback(browser.close)
            ctx=browser.new_context(viewport={'width':1180,'height':1180},device_scale_factor=1,
                                    accept_downloads=False)
            stack.callback(ctx.close)
            page=ctx.new_page(); page.set_default_timeout(args.timeout*1000)
            page.on('pageerror',lambda e: errors.append(str(e)))
            page.on('console',lambda e: console.append({'type':e.type,'text':e.text[:500]}) if e.type in ('error','warning') else None)
            allowed=urllib.parse.urlsplit(url).netloc
            def route(r):
                u=r.request.url
                if (local or args.offline) and u.startswith(('http:','https:')) and urllib.parse.urlsplit(u).netloc != allowed:
                    blocked.append(u); r.abort(); return
                if not local and args.viewer_source and r.request.is_navigation_request() and r.request.frame == page.main_frame:
                    response=r.fetch(timeout=args.timeout*1000)
                    raw=response.body(); report['html_sha256']=sha(raw)
                    report['input_viewer_bundle_sha256']=bundle_sha(raw.decode('utf-8-sig'))
                    html, report['viewer_source_sha256']=instrument(raw.decode('utf-8-sig'),Path(args.viewer_source).resolve(),args.node)
                    report['instrumentation']='exact original bundle match; appended read-only hook in memory'
                    report['executed_viewer_bundle_sha256']=bundle_sha(html)
                    r.fulfill(response=response,body=html)
                    return
                r.continue_()
            page.route('**/*',route)
            stage='navigation / read-only hook'
            response=page.goto(url,wait_until='domcontentloaded',timeout=args.timeout*1000)
            if not local and not args.viewer_source and response:
                raw=response.body();report['html_sha256']=sha(raw)
                report['input_viewer_bundle_sha256']=bundle_sha(raw.decode('utf-8-sig'))
                report['executed_viewer_bundle_sha256']=report['input_viewer_bundle_sha256']
            page.wait_for_function("window.__cameraCapture || document.body.dataset.ready!==undefined || document.body.dataset.fallback==='true'")
            if page.evaluate("document.body.dataset.ready!==undefined && !window.__cameraCapture"):
                page.evaluate(DATASET_ADAPTER)
                report['state_adapter']='parent body.dataset; read-only adapter, executable viewer JS unchanged'
            if not page.evaluate('!!window.__cameraCapture'):
                raise RuntimeError('NO_CAPTURE_HOOK: expose capture-hook.js in viewer; WebGL may have failed')
            def state(): return page.evaluate('(()=>{const {sourceInfo,...s}=window.__cameraCapture;return s})()')
            def ready(i):
                page.wait_for_function('i=>{const s=window.__cameraCapture;return s.fallback || (s.ready && s.index===i && s.rendered===i && s.selected===i && s.calls>0)}',arg=i)
                s=state()
                if s['fallback']: raise RuntimeError(f'WEBGL_FALLBACK: index={i}; refusing preset image capture')
                return s
            initial=state(); count=initial['count']; report['view_count']=count
            chosen=indices(args.indices,count); report['selected_indices']=chosen
            report['views']=page.locator('#strip button').all_text_contents()
            if len(report['views'])!=count: raise RuntimeError('Hook/DOM view count mismatch')
            for i in chosen:
                current=i; log(f'Capturing {i} / {count-1}')
                stage='model / camera ready'
                page.locator('#v'+str(i)).evaluate('e=>e.click()')
                s=ready(i); base=s['frame']
                # Viewer renders on demand: request unchanged viewport resize, wait each actual render.
                for _ in range(args.frames):
                    stage='render frame'
                    prev=state()['frame']; page.evaluate("dispatchEvent(new Event('resize'))")
                    page.wait_for_function('n=>window.__cameraCapture.fallback || window.__cameraCapture.frame>n',arg=prev)
                    s=ready(i)
                page.evaluate("document.body.classList.add('quiet')")
                canvas=page.locator('#scene canvas'); box=canvas.bounding_box()
                if not box or any(abs(box[k]-v)>.01 for k,v in [('width',1180),('height',1180),('x',0),('y',0)]):
                    raise RuntimeError('Canvas is not exact 1180x1180 at origin: '+str(box))
                source=page.evaluate('ms=>Promise.race([window.__cameraCapture.sourceInfo(),new Promise((_,reject)=>setTimeout(()=>reject(Error("SOURCE_GLB_TIMEOUT")),ms))])',args.timeout*1000)
                if not str(source.get('generator','')).lower().startswith('sculta'):
                    raise RuntimeError('NON_SCULTA_GLB: '+str(source))
                before=state(); name=f'view-{i:03d}.png'; dest=out/name
                stage='canvas PNG screenshot'
                if dest.exists(): raise RuntimeError('Output exists; use a fresh output directory: '+str(dest))
                data=canvas.screenshot(type='png',animations='disabled',timeout=args.timeout*1000)
                after=state()
                for key in ['index','model','eye','target','fov','aspect','quaternion','sequence']:
                    if before.get(key)!=after.get(key): raise RuntimeError('Camera changed during screenshot: '+key)
                if not after['ready'] or after['fallback']: raise RuntimeError('Model became unavailable during screenshot')
                import io
                with Image.open(io.BytesIO(data)) as im:
                    if im.size!=(1180,1180): raise RuntimeError('Incorrect PNG dimensions')
                    st=ImageStat.Stat(im.convert('RGB'))
                    if max(st.stddev)<1: raise RuntimeError('BLANK_CANVAS: near-uniform image')
                    stats={'rgb_stddev':st.stddev,'rgb_mean':st.mean}
                dest.write_bytes(data)
                entry={**{k:v for k,v in after.items() if k not in ['fallback','count']},
                       'source_sha256':source['sha256'],'source_bytes':source['bytes'],
                       'source_generator':source['generator'],'output':name,'output_sha256':sha(data),
                       'output_bytes':len(data),'rendered_frames_after_ready':after['frame']-base,'pixels':stats}
                report['captures'].append(entry); write_json(out/'manifest.json',report)
                write_json(out/'camera-map.json',report)
                log(f"OK {i}: {entry['title']} / {entry['model']} {len(data)} bytes")
            if errors: raise RuntimeError('Page errors: '+str(errors))
            if blocked: raise RuntimeError('OFFLINE_DEPENDENCY: external requests were blocked: '+str(blocked))
            report['complete']=True
        except Exception as e:
            report['failure']={'index':current,'stage':stage,'type':type(e).__name__,'message':str(e)}
            try: report['last_state']=state()
            except Exception: pass
        finally:
            report.update(page_errors=errors,console=console,blocked_requests=blocked,elapsed_seconds=round(time.monotonic()-started,3))
            write_json(out/'manifest.json',report)
            write_json(out/'camera-map.json',report)
    if not report['complete']:
        log('FAILED: '+json.dumps(report['failure'],ensure_ascii=False)); return 1
    log(f"Complete: {len(report['captures'])}/{report['view_count']} requested views"); return 0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--url'); group.add_argument('--viewer',help='Offline HTML path')
    p.add_argument('--viewer-source',help='Exact matching viewer.js for in-memory instrumentation')
    p.add_argument('--output',required=True); p.add_argument('--indices',default='all',help='0-based: all or 0,22,54-56')
    p.add_argument('--chrome',default=CHROME); p.add_argument('--node',default=__import__('shutil').which('node') or 'node')
    p.add_argument('--timeout',type=float,default=45); p.add_argument('--frames',type=int,default=3)
    p.add_argument('--offline',action='store_true',help='Block external origins for URL input')
    p.add_argument('--software-webgl',action='store_true',help='Explicit isolated SwiftShader fallback')
    p.add_argument('--disable-webgl',action='store_true',help='Negative test: capture must fail')
    a=p.parse_args()
    if a.frames<1 or a.timeout<=0: p.error('--frames >= 1 and --timeout > 0 required')
    return run(a)

if __name__=='__main__': sys.exit(main())
