"""Real Chromium daylight/original, transparency, tour and narrow-screen checks.
Uses installed Playwright/Chrome, a temporary loopback server and no remote assets.
Render-submit timings are CPU/driver observations, not GPU frame-rate promises.
"""
import argparse, hashlib, json, os, shutil, statistics, threading, time
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'.rebuild-check/visual18'
OUT.mkdir(parents=True,exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--baseline',type=Path,help='Optional previous 1180-square actual-camera PNG directory')
args=parser.parse_args()
report={'passed':False,'cases':[],'performance':[],'page_errors':[],
 'timing_scope':'CPU/driver render-submit duration and observed render requests; not measured GPU FPS'}

class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def end_headers(self):
  self.send_header('Cache-Control','no-store');super().end_headers()

server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)))
thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
url=f'http://127.0.0.1:{server.server_port}/site.html'

def check(name,condition):
 if not condition:raise AssertionError(name)
 report['cases'].append(name)

try:
 with sync_playwright() as pw:
  chrome=os.environ.get('ZHILAN_CHROME') or shutil.which('google-chrome') or shutil.which('chromium') or str(Path(os.environ.get('PROGRAMFILES',''))/'Google/Chrome/Application/chrome.exe')
  browser=pw.chromium.launch(executable_path=chrome,headless=True,args=['--no-first-run','--no-default-browser-check'])
  ctx=browser.new_context(viewport={'width':1180,'height':1180},device_scale_factor=1)
  page=ctx.new_page();page.set_default_timeout(45000)
  page.on('pageerror',lambda e:report['page_errors'].append(str(e)))
  page.goto(url,wait_until='domcontentloaded')
  def state():return page.evaluate('({...document.body.dataset})')
  def ready(index):
   page.wait_for_function("i=>{const s=document.body.dataset;return s.ready==='true'&&+s.view===i&&+s.selected===i&&+s.calls>0&&s.fallback!=='true'}",arg=index)
  def frame():
   n=int(state().get('frame',0));page.evaluate("dispatchEvent(new Event('resize'))")
   page.wait_for_function('n=>+document.body.dataset.frame>n',arg=n)
  def select(i):page.locator(f'#v{i}').evaluate('e=>e.click()');ready(i);frame()
  def mode(wanted):
   if state()['lighting']!=wanted:
    previous=int(state()['frame']);page.locator('#lighting').evaluate('e=>e.click()')
    page.wait_for_function("v=>+document.body.dataset.frame>v[0]&&document.body.dataset.lighting===v[1]",arg=[previous,wanted])
   check('lighting '+wanted,state()['lighting']==wanted)
  for i in [1,8,17,54,55,56,65]:
   select(i);mode('daylight');a=state()
   check(f'{i} bounded 1024 shadow map',a['shadowMapSize']=='1024' and float(a['shadowRadius'])<=72)
   camera=[a[k] for k in ['cameraEye','cameraTarget','cameraFov','cameraAspect']]
   samples={}
   for appearance in ['daylight','original']:
    mode(appearance)
    rows=[]
    for _ in range(12):frame();rows.append(float(state()['renderSubmitMs']))
    s=state();samples[appearance]={'median_render_submit_ms':statistics.median(rows),'max_render_submit_ms':max(rows),'draw_calls':int(s['calls']),
     'shadow_cache':'steady-state, no scene/camera-target change'}
    check(f'{i} {appearance} camera unchanged',[s[k] for k in ['cameraEye','cameraTarget','cameraFov','cameraAspect']]==camera)
    if appearance=='original':check(f'{i} original disables shadows',s['shadows']=='false')
   fresh=[]
   for _ in range(3):
    mode('original');mode('daylight');s=state();fresh.append({'render_submit_ms':float(s['renderSubmitMs']),'draw_calls':int(s['calls'])})
   samples['fresh_shadow_updates']=fresh
   # Three resets info after its shadow pass: this is the main-pass count only.
   check(f'{i} main-pass draw count stable',all(r['draw_calls']==samples['original']['draw_calls'] for r in fresh))
   samples['draw_count_scope']='main pass; Three resets counters after shadows; fresh submit timings include driver submission, not GPU completion'
   report['performance'].append({'index':i,**samples})
   if args.baseline:
    mode('original')
    page.evaluate("document.body.classList.add('quiet')")
    png=page.locator('#scene canvas').screenshot(type='png',animations='disabled')
    baseline=(args.baseline/f'view-{i:03d}.png').read_bytes()
    # Decode PNGs so compression metadata cannot masquerade as a pixel change.
    from PIL import Image
    import io
    old=Image.open(io.BytesIO(baseline)).convert('RGBA');new=Image.open(io.BytesIO(png)).convert('RGBA')
    check(f'{i} original exact baseline pixels',old.size==new.size and old.tobytes()==new.tobytes())
    page.evaluate("document.body.classList.remove('quiet')")
   mode('daylight')
  select(65)
  check('gym transparent instancing still sorted',int(state()['sortedGlass'])>0)
  select(0);check('distant overview disables shadows',state()['shadows']=='false')
  # A real retained Sculta download, not a screenshot or regenerated geometry.
  select(1)
  with page.expect_download() as request:page.locator('#download').click()
  download=request.value
  check('current GLB download name',download.suggested_filename=='Block.glb')
  check('download exact Sculta bytes',sha(Path(download.path()).read_bytes())==sha((ROOT/'models/Block.glb').read_bytes()))
  # Original controls/route remain in use; exercise all floors including garden.
  page.locator('#go').click();page.wait_for_function("document.body.dataset.tour==='playing'")
  page.locator('#play').click();page.wait_for_function("document.body.dataset.tour==='paused'")
  for floor in range(7):
   page.locator('#floor').select_option(str(floor))
   page.locator('#scrub').evaluate("e=>{e.value='450';e.dispatchEvent(new Event('input'))}")
   frame();s=state()
   check(f'route floor {floor} renders',s['ready']=='true' and s['tour']=='paused' and float(s['distance'])>0)
   check(f'route floor {floor} finite camera',all(__import__('math').isfinite(v) for v in json.loads(s['cameraEye'])))
  page.locator('#exit').click();ready(1)
  # Shadow invalidation after a layer change is covered by actual render completion.
  page.locator('#layers').click();page.locator('#lfestival').uncheck();frame()
  check('festival layer remains hideable',state()['showFestival']=='false')
  page.locator('#lfestival').check();frame()
  page.keyboard.press('Escape')
  ctx.close()
  for width,height in [(390,844),(768,1024),(1440,900)]:
   context=browser.new_context(viewport={'width':width,'height':height},is_mobile=width<800,has_touch=width<800)
   p=context.new_page();p.set_default_timeout(45000)
   p.on('pageerror',lambda e:report['page_errors'].append(str(e)))
   p.goto(url+'#culture',wait_until='domcontentloaded')
   p.wait_for_function("document.body.dataset.ready==='true'&&document.body.dataset.view==='54'")
   p.locator('#info').click()
   p.locator('#lighting').click()
   p.wait_for_function("document.body.dataset.lighting==='original'")
   p.locator('#lighting').click()
   p.wait_for_function("document.body.dataset.lighting==='daylight'")
   check(f'{width} light switch accessible',p.locator('#lighting').get_attribute('aria-pressed')=='true')
   check(f'{width} no horizontal overflow',p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   p.keyboard.press('Escape')
   p.screenshot(path=str(OUT/f'ui-{width}.png'))
   context.close()
  browser.close()
 check('no page errors',not report['page_errors'])
 report['passed']=True
finally:
 server.shutdown();server.server_close();thread.join(timeout=3)
 (OUT/'runtime.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps({'passed':report['passed'],'checks':len(report['cases']),'page_errors':len(report['page_errors'])}))
