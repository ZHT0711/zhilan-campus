"""Bounded Chromium checks for network failures, retry, tour ownership and shortcuts.
Needs Python Playwright and Chromium/Chrome; writes only .rebuild-check/online15.
Uses a temporary loopback server. It does not alter models or publish anything.
"""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright
from datetime import datetime, timezone
import gzip, hashlib, json, os, shutil, threading, time

REPO=Path(__file__).resolve().parents[1]
OUT=REPO/'.rebuild-check'/'online15'
assert OUT.resolve().is_relative_to(REPO.resolve()), 'Output escapes repository'
OUT.mkdir(parents=True,exist_ok=True)
run=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest=json.loads((REPO/'web-assets/manifest.json').read_text(encoding='utf8'))
camera=json.loads((REPO/'src/camera-map.json').read_text(encoding='utf8'))
assert manifest['runtime_revision']==15
assert sha((REPO/'site.html').read_bytes())==manifest['html_sha256']
assert sha((REPO/'web-assets/viewer.js').read_bytes())==manifest['bundle_sha256']
assert manifest['bundle_output']=='web-assets/viewer-'+manifest['bundle_sha256']+'.js'
assert sha((REPO/manifest['bundle_output']).read_bytes())==manifest['bundle_sha256']
assert '<script src="'+manifest['bundle_output']+'" defer></script>' in (REPO/'site.html').read_text(encoding='utf8')
protected=[REPO/'index.html',REPO/'src/viewer.js',REPO/'src/template.html',
 REPO/'site.html',REPO/'web-assets/viewer.js',REPO/manifest['bundle_output'],REPO/'web-assets/manifest.json',
 REPO/'src/online-assets.mjs',REPO/'src/online-keyboard.js',REPO/'src/online-mobile.css',
 REPO/'src/camera-map.json',REPO/'src/views.json',REPO/'src/routes.json',
 *sorted((REPO/'models').glob('*.glb')),*sorted((REPO/'src').rglob('*.sculta')),
 *sorted((REPO/'src/previews').glob('*.png')),*sorted((REPO/'src/view-previews').glob('*.png')),
 *sorted((REPO/'history').rglob('*'))]
protected=[p for p in protected if p.is_file()]
before={p.relative_to(REPO).as_posix():sha(p.read_bytes()) for p in protected}
original=(REPO/'models/Route.glb').read_bytes()
metadata=json.loads(original[20:20+int.from_bytes(original[12:16],'little')])
generator=metadata['asset']['generator'].encode()
changed=original.replace(generator,generator[:-1]+(b'A' if generator[-1:]!=b'A' else b'B'),1)
assert len(changed)==len(original) and changed!=original
faults={};requests=[]
report={'runtime_revision':15,'scope':'Headless Chromium on temporary loopback HTTP',
 'limits':{'navigation_s':50,'ready_s':26,'scenario_s':300,'runtime_request_ms':20000},
 'entry_sha256':manifest['html_sha256'],'bundle_sha256':manifest['bundle_sha256'],
 'cases':[],'failures':[],'page_errors':[]}

class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def end_headers(self):
  self.send_header('Cache-Control','no-store');super().end_headers()
 def do_GET(self):
  requests.append(self.path);fault=faults.get(self.path)
  if not fault:return super().do_GET()
  mode=fault['mode']
  if mode=='missing':return self.send_error(404)
  if mode=='http':return self.send_error(503)
  if mode=='hang':
   fault['started']=time.monotonic();fault['gate'].wait(30)
   payload=(REPO/self.path.lstrip('/')).read_bytes()
  elif mode=='gzip':payload=gzip.compress(changed)
  elif mode=='raw':payload=changed
  else:raise ValueError('Unknown fixture')
  try:
   self.send_response(200);self.send_header('Content-Length',str(len(payload)))
   self.end_headers();self.wfile.write(payload)
  except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass

server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(REPO)))
server.daemon_threads=True
threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)+'/site.html'
deadline=time.monotonic()+300
browser=None
def page_at(anchor=''):
 assert time.monotonic()<deadline,'Scenario budget exceeded'
 context=browser.new_context(viewport={'width':1280,'height':820},accept_downloads=True)
 page=context.new_page();page.set_default_timeout(26000)
 page.on('pageerror',lambda error:report['page_errors'].append(str(error)[:300]))
 response=page.goto(url+anchor,wait_until='domcontentloaded',timeout=50000)
 assert response and response.status==200
 return page,context
def ready(page,index):
 page.wait_for_function(f'window.__cameraCapture?.ready && window.__cameraCapture.index==={index} && window.__cameraCapture.rendered==={index}')
 assert page.evaluate('document.body.dataset.assetLoad')=='verified'
def image_ready(page,index,kind='matched'):
 page.wait_for_function(f'document.body.dataset.mode==="images" && document.body.dataset.selected==="{index}" && document.body.dataset.viewImage==="{kind}" && document.getElementById("photo").complete && document.getElementById("photo").naturalWidth>0')
def check(name,fn):
 started=time.monotonic()
 try:
  result=fn();report['cases'].append({'name':name,'passed':True,'seconds':round(time.monotonic()-started,3),**(result or {})})
  print('PASS '+name,flush=True)
 except Exception as error:
  report['cases'].append({'name':name,'passed':False,'seconds':round(time.monotonic()-started,3)})
  report['failures'].append({'name':name,'error':type(error).__name__+': '+str(error)[:500]})
  print('FAIL '+name+': '+str(error)[:200],flush=True)
 finally:
  for fault in faults.values():
   if 'gate' in fault:fault['gate'].set()
  faults.clear()
  for context in list(browser.contexts):context.close()

def tour_ownership():
 results=[]
 for clicks in [1,2,5]:
  page,_=page_at();ready(page,0)
  result=page.evaluate('''async clicks=>{
   let id=1000000;const queued=new Map;
   window.requestAnimationFrame=fn=>{queued.set(++id,fn);return id};
   window.cancelAnimationFrame=id=>queued.delete(id);
   for(let i=0;i<clicks;i++)document.getElementById('go').click();
   await new Promise(resolve=>setTimeout(resolve,100));
   const counts=new Map;for(const fn of queued.values())counts.set(fn,(counts.get(fn)||0)+1);
   return {clicks,tour:document.body.dataset.tour,queue_size:queued.size,duplicate_callback_count:Math.max(0,...counts.values())};
  }''',clicks)
  assert result['tour']=='playing' and result['duplicate_callback_count']==1,result
  results.append(result);page.context.close()
 return {'starts':results}
def rejected_model(mode):
 faults['/web-assets/Route.glb.gz']={'mode':mode}
 page,_=page_at('#route');image_ready(page,6)
 state=page.evaluate('({...document.body.dataset})')
 assert 'checksum mismatch' in state['loadError'] and 'loadedRoute' not in state,state
 assert page.locator('#download').get_attribute('href')=='models/Route.glb'
 assert not page.evaluate('window.__cameraCapture.ready')
 return {'load_error':state['loadError'],'download_preserved':True,'parsed_changed_model':False}
def retry_http():
 faults['/web-assets/Route.glb.gz']={'mode':'http'}
 page,_=page_at('#route');image_ready(page,6)
 assert 'HTTP 503' in page.evaluate('document.body.dataset.loadError')
 faults.clear();page.locator('#mode').click();ready(page,6)
 source=page.evaluate('window.__cameraCapture.sourceInfo()')
 assert source['sha256']==sha(original)
 assert page.evaluate('document.body.dataset.fallback')=='false'
 assert page.locator('#download').get_attribute('href').startswith('blob:')
 return {'retry_source_sha256':source['sha256'],'fallback_cleared':True}
def retry_timeout():
 fault={'mode':'hang','gate':threading.Event()};faults['/web-assets/Route.glb.gz']=fault
 page,_=page_at('#route');image_ready(page,6)
 elapsed=time.monotonic()-fault['started']
 assert 19<=elapsed<=26,elapsed
 assert 'timed out' in page.evaluate('document.body.dataset.loadError')
 fault['gate'].set();faults.clear();page.locator('#mode').click();ready(page,6)
 assert page.evaluate('window.__cameraCapture.sourceInfo()')['sha256']==sha(original)
 return {'actual_timeout_s':round(elapsed,3),'retry_passed':True}
def gallery_fallback(unavailable=False):
 view=camera['captures'][0];faults['/src/view-previews/'+view['output']]={'mode':'missing'}
 if unavailable:faults['/src/previews/Campus.png']={'mode':'missing'}
 page,_=page_at('#photos')
 if unavailable:
  page.wait_for_function('document.body.dataset.viewImage==="unavailable"')
  assert '未载入' in page.locator('#photo').get_attribute('alt')
 else:
  image_ready(page,0,'preset-fallback')
  assert page.locator('#photo').get_attribute('src')=='src/previews/Campus.png'
 faults.clear();page.locator('#reset').click();image_ready(page,0)
 return {'explicit_state':'unavailable' if unavailable else 'preset-fallback','matched_retry':True}
def switch_during_load():
 fault={'mode':'hang','gate':threading.Event()};faults['/web-assets/Gate.glb.gz']=fault
 page,_=page_at('#gate')
 page.wait_for_function('document.body.dataset.selected==="22"')
 page.evaluate('location.hash="route"');ready(page,6)
 fault['gate'].set();faults.clear()
 page.wait_for_timeout(200)
 state=page.evaluate('({...window.__cameraCapture,sourceInfo:undefined})')
 assert state['ready'] and state['index']==6 and state['model']=='Route',state
 assert page.locator('#download').get_attribute('download')=='Route.glb'
 return {'selected':6,'rendered_model':state['model'],'stale_selection_discarded':True}
def keyboard():
 page,_=page_at('#photos');image_ready(page,0)
 page.locator('#v4').evaluate('e=>e.click()');image_ready(page,4)
 result=page.evaluate('''()=>{
  const body=document.body;
  const modified=new KeyboardEvent('keydown',{key:'ArrowRight',ctrlKey:true,bubbles:true,cancelable:true});body.dispatchEvent(modified);
  const afterModified=body.dataset.selected;
  const cancel=e=>e.preventDefault();body.addEventListener('keydown',cancel,{once:true});
  const prevented=new KeyboardEvent('keydown',{key:'ArrowLeft',bubbles:true,cancelable:true});body.dispatchEvent(prevented);
  const afterPrevented=body.dataset.selected;
  const normal=new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true,cancelable:true});body.dispatchEvent(normal);
  return {afterModified,afterPrevented,afterNormal:body.dataset.selected,normalPrevented:normal.defaultPrevented};
 }''')
 assert result=={'afterModified':'4','afterPrevented':'4','afterNormal':'5','normalPrevented':True},result
 page.evaluate('''()=>{const editor=document.createElement('div');editor.id='editor-test';editor.contentEditable='true';document.body.append(editor);editor.focus()}''')
 page.keyboard.press('h');assert page.locator('#editor-test').inner_text()=='h'
 assert not page.evaluate('document.body.classList.contains("quiet")')
 assert page.evaluate('document.body.dataset.selected')=='5'
 page.evaluate('''()=>{const area=document.createElement('textarea');area.id='textarea-test';area.value='abc';document.body.append(area);area.focus()}''')
 page.keyboard.press('ArrowRight');assert page.evaluate('document.body.dataset.selected')=='5'
 page.locator('#info').focus();page.keyboard.press('Space');assert page.locator('#infoSheet').is_visible()
 page.keyboard.press('Escape');assert not page.locator('#infoSheet').is_visible()
 page.locator('#mode').click();ready(page,5)
 page.locator('#go').click();page.wait_for_function('document.body.dataset.tour==="playing"')
 page.locator('#floor').select_option('1');page.locator('#floor').focus();page.keyboard.press('Escape');ready(page,1)
 assert page.evaluate('document.body.dataset.tour')=='off'
 return {'modified_and_prevented_ignored':True,'editable_input_preserved':True,'button_space_and_escape_passed':True,'floor_select_escape_exits_tour':True}

try:
 with sync_playwright() as pw:
  chrome=os.environ.get('ZHILAN_CHROME') or shutil.which('google-chrome') or shutil.which('chromium') or str(Path(os.environ.get('PROGRAMFILES',''))/'Google/Chrome/Application/chrome.exe')
  launch={'headless':True,'timeout':50000}
  if Path(chrome).is_file():launch['executable_path']=chrome
  browser=pw.chromium.launch(**launch);report['browser']=browser.version
  for name,fn in [('rapid tour ownership',tour_ownership),('changed gzip rejected',lambda:rejected_model('gzip')),
   ('changed raw GLB rejected',lambda:rejected_model('raw')),('HTTP failure retry',retry_http),
   ('actual 20-second deadline and retry',retry_timeout),('missing view PNG fallback',gallery_fallback),
   ('both PNGs missing and retry',lambda:gallery_fallback(True)),('switch while old model loads',switch_during_load),('keyboard behavior',keyboard)]:check(name,fn)
  browser.close()
finally:
 for fault in faults.values():
  if 'gate' in fault:fault['gate'].set()
 server.shutdown();server.server_close()
 after={p.relative_to(REPO).as_posix():sha(p.read_bytes()) for p in protected}
 report['protected_files']=len(before);report['protected_unchanged']=before==after
 report['passed']=len(report['cases'])==9 and all(r['passed'] for r in report['cases']) and not report['page_errors'] and before==after
 (OUT/('browser-'+run+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps({'passed':report['passed'],'checks':len(report['cases']),'protected_unchanged':report['protected_unchanged'],'report':'.rebuild-check/online15/browser-'+run+'.json'}),flush=True)
raise SystemExit(0 if report['passed'] else 1)
