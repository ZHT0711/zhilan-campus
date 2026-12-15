from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,hashlib,json,time,traceback,math
from datetime import datetime
root=Path(__file__).resolve().parent
file=root/'ChangdeZhilanSchoolViewer.html'
shots=root.parent/'webqa14'
shots.mkdir(exist_ok=True)
output=root/('webtest14-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')
url=sys.argv[1] if len(sys.argv)>1 else file.as_uri()
report={'url':url,'started':datetime.now().isoformat(),'screenshots':str(shots),'failures':[]};errs=[]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
protected=[file,root/'viewer.js',root/'pack.cjs',root/'camera-proof14.json',root/'view-previews/camera-map.json',*sorted((root/'history').rglob('*.html'))]
before={str(p.relative_to(root)):sha(p) for p in protected}
report['protected_before']=before
report['html_bytes']=file.stat().st_size
camera_map=json.loads((root/'view-previews/camera-map.json').read_text(encoding='utf8'))
captures={r['index']:r for r in camera_map['captures']}

def capture_state(page,i):
 page.wait_for_function(f'window.__cameraCapture?.ready && window.__cameraCapture.index==={i} && window.__cameraCapture.rendered==={i} && document.body.dataset.mode==="3d"')
 state=page.evaluate('({...window.__cameraCapture,sourceInfo:undefined})')
 assert state['calls']>0 and not state['fallback'],state
 assert state['statistics']['viewImage']=='matched',state
 return state

def camera_check(page,i):
 state=capture_state(page,i)
 error=math.dist(state['eye'],state['presetEye'])
 target_error=math.dist(state['target'],state['presetTarget'])
 assert error<1e-7,{'index':i,'eye':state['eye'],'presetEye':state['presetEye'],'error':error}
 assert target_error<1e-7,{'index':i,'target_error':target_error}
 return {'index':i,'title':state['title'],'eye':state['eye'],'presetEye':state['presetEye'],'eye_error':error,'target_error':target_error,'fov':state['fov'],'presetFov':state['presetFov'],'aspect':state['aspect'],'calls':state['calls'],'browser_size':page.evaluate('({innerWidth,innerHeight,clientWidth:document.documentElement.clientWidth,clientHeight:document.documentElement.clientHeight})')}

def gallery_check(page,label):
 assert page.locator('#strip button').count()==75
 rows=[];report[label+'_gallery']=rows
 for i in range(75):
  page.locator('#v'+str(i)).evaluate('e=>e.click()')
  page.wait_for_function(f'document.body.dataset.view==="{i}" && document.body.dataset.selected==="{i}" && document.body.dataset.mode==="images" && document.body.dataset.viewImage==="matched" && document.getElementById("photo").complete && document.getElementById("photo").naturalWidth>0')
  result=page.locator('#photo').evaluate('''async e=>{
   const b=Uint8Array.from(atob(e.src.split(',')[1]),c=>c.charCodeAt(0));
   const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
   return {sha256:hash,width:e.naturalWidth,height:e.naturalHeight,alt:e.alt,matched:document.body.dataset.viewImage};
  }''')
  assert result['sha256']==captures[i]['output_sha256'],{'index':i,**result}
  assert [result['width'],result['height']]==camera_map['size'],{'index':i,**result}
  rows.append({'index':i,**result})
  if i in [0,36,74]:page.screenshot(path=str(shots/f'{label}-gallery-{i}.jpg'),type='jpeg',quality=90)
 print(label,'matched gallery',len(rows),flush=True)

def narrow_check(page):
 rows=[];report['narrow_camera']=rows
 assert page.locator('#strip button').count()==75
 for i in range(75):
  page.locator('#v'+str(i)).evaluate('e=>e.click()')
  rows.append({'width':390,**camera_check(page,i)})
  if i in [0,8,22,36,44,74]:page.screenshot(path=str(shots/f'touch-camera-{i}.jpg'),type='jpeg',quality=90)
 for width in [320,540]:
  previous=capture_state(page,74)
  page.set_viewport_size({'width':width,'height':844})
  page.wait_for_function(f'window.__cameraCapture?.aspect===innerWidth/innerHeight && document.documentElement.clientWidth==={width}')
  resized=camera_check(page,74)
  resize_error=math.dist(resized['eye'],previous['eye'])
  assert resize_error<1e-7,{'width':width,'resize_eye_error':resize_error}
  rows.append({'width':width,'resize_eye_error':resize_error,**resized})
  for i in [0,8,22,36,44,74]:
   page.locator('#v'+str(i)).evaluate('e=>e.click()')
   rows.append({'width':width,**camera_check(page,i)})
   if i==0:page.screenshot(path=str(shots/f'touch-width-{width}.jpg'),type='jpeg',quality=90)
 page.set_viewport_size({'width':390,'height':844})
 print('narrow cameras',len(rows),'max eye error',max(r['eye_error'] for r in rows),flush=True)
def webtest(b,label,w,h,blocked=False):
 page=b.new_page(viewport={'width':w,'height':h},is_mobile=w<600,has_touch=w<600,offline=url.startswith('file:'),accept_downloads=True)
 page.set_default_timeout(26000)
 page.on('pageerror',lambda e:errs.append(label+': '+str(e)[:320]))
 page.on('console',lambda e:print(e.type,e.text[:190],flush=True) if e.type in ['warning','error'] else None)
 page.goto(url,wait_until='domcontentloaded',timeout=50000)
 page.wait_for_function("document.body.dataset.view==='0'")
 def data():return page.evaluate('({...document.body.dataset})')
 print(label,data(),flush=True)
 current=data()
 assert page.locator('#where').inner_text()=='本部全景'
 assert not page.locator('#waiting').is_visible()
 assert page.locator('#go').is_visible()
 if blocked:
  assert data()['mode']=='images';page.locator('#go').click()
  page.wait_for_function('document.body.dataset.view==="6"')
  page.wait_for_function('document.getElementById("photo").naturalWidth>0')
  page.locator('#next').click();page.locator('#plus').click();assert data()['view']=='7'
  gallery_check(page,label)
  report['offline_images']=75
  with page.expect_download() as dw:page.locator('#download').click()
  assert dw.value.path().read_bytes()==(root/(captures[74]['model']+'.glb')).read_bytes()
  report['fallback_download_match']=True
  report[label]=data();page.close();return
 assert int(current['festival'])>30 and current['showFestival']=='true',current
 assert current['mode']=='3d' and int(current['calls'])>0
 page.locator('#go').click()
 page.wait_for_function("document.body.dataset.tour==='playing' && +document.body.dataset.distance>0")
 page.locator('#play').click()
 page.wait_for_function("document.body.dataset.tour==='paused'")
 for i in range(6):
  page.locator('#floor').select_option(str(i))
  assert str(i+1) in page.locator('#where').inner_text()
 page.locator('#scrub').evaluate("e=>{e.value=568;e.dispatchEvent(new Event('input'))}")
 print('scrub',page.locator('#progress').text_content(),page.locator('#where').text_content(),flush=True)
 assert page.locator('#progress').text_content()=='57%'
 page.locator('#exit').click();page.wait_for_function("document.body.dataset.view==='1'")
 page.locator('#garden').click()
 page.wait_for_function("document.body.dataset.tour==='playing' && +document.body.dataset.distance>0")
 assert page.locator('#floor').input_value()=='6'
 page.locator('#scrub').evaluate("e=>{e.value=1000;e.dispatchEvent(new Event('input'))}")
 assert '屈原像栈桥' in page.locator('#where').text_content()
 page.locator('#exit').click()
 page.wait_for_function("document.body.dataset.view==='1'")
 page.locator('#layers').click();page.locator('#lfestival').uncheck()
 assert data()['showFestival']=='false'
 page.locator('#lfestival').check();assert data()['showFestival']=='true'
 page.locator('#layers').click()
 page.locator('#mode').click();page.wait_for_function("document.body.dataset.mode==='images'")
 page.locator('#mode').click();page.wait_for_function("document.body.dataset.mode==='3d'")
 page.locator('#info').click();assert page.locator('#classic').is_visible()
 page.locator('#info').click()
 page.locator('#emblemShortcut').click()
 page.wait_for_function('document.body.dataset.view==="36"')
 assert page.locator('#where').inner_text()=='南门校徽'
 if w<600:
  page.screenshot(path=str(shots/'emblemMobile.jpg'),type='jpeg',quality=90)
  narrow_check(page)
  page.locator('#mode').click();page.wait_for_function('document.body.dataset.mode==="images"')
  gallery_check(page,label)
  page.locator('#mode').click();capture_state(page,74)
 if w>600:
  page.keyboard.press('0');page.wait_for_function("document.body.dataset.view==='0'")
  page.locator('#layers').click();page.locator('#ltrees').uncheck();page.locator('#all').click();page.locator('#layers').click()
  with page.expect_download() as dw:page.locator('#download').click()
  assert dw.value.path().read_bytes()==(root/'Campus.glb').read_bytes()
  assert dw.value.suggested_filename=='Campus.glb'
  report['download_match']=True
  count=page.locator('#strip button').count()
  report['desktop_3d_views']=[]
  for i in range(count):
   page.locator('#v'+str(i)).evaluate('e=>e.click()')
   page.wait_for_function(f'document.body.dataset.view==="{i}" && document.body.dataset.mode==="3d"')
   state=capture_state(page,i)
   report['desktop_3d_views'].append({'index':i,'model':state['model'],'calls':state['calls'],'viewImage':state['statistics']['viewImage']})
   page.screenshot(path=str(shots/f'v{i}.jpg'),type='jpeg',quality=92)
  assert count==75
  page.locator('#mode').click();page.wait_for_function('document.body.dataset.mode==="images"')
  gallery_check(page,label)
  page.locator('#mode').click();capture_state(page,74)
  for idx,key in enumerate(['frontwest','fronteast','rear','links','inside','aerial','plaza','officeplan','libraryplan','culture', 'artwall', 'passage', 'corner', 'seats', 'cywing', 'canteen', 'dormroof', 'courtwing', 'smallwing','dorms','glass','doors','stairs','rearstairs','gymopen','gymroof','windows','vents','standbase','stairphoto'],45):
   page.evaluate('(k)=>location.hash=k',key)
   page.wait_for_function(f'document.body.dataset.view==="{idx}" && document.body.dataset.mode==="3d"')
   capture_state(page,idx)
   page.keyboard.press('h');page.screenshot(path=str(shots/(key+'.jpg')),type='jpeg',quality=94);page.keyboard.press('h')
  page.locator('#north').click()
  page.wait_for_function('document.body.dataset.view==="26"')
  for anchor,i in [('main',8),('gate',22),('emblem',36),('office',27),('library',28),('gym',29),('east',30),('title',34),('north',15),('annex',37),('tablet',40),('fold',41),('soffit',42),('westgate',43)]:
   page.evaluate('(a)=>location.hash=a',anchor)
   page.wait_for_function(f'document.body.dataset.view==="{i}"')
  page.set_viewport_size({'width':1320,'height':988})
  page.evaluate('location.hash="match"')
  page.wait_for_function('document.body.dataset.view==="44"')
  page.keyboard.press('h')
  capture_state(page,44)
  page.screenshot(path=str(shots/'gateMatch.jpg'),type='jpeg',quality=96)
  page.keyboard.press('h')
  report['desktop_before_history']=data()
  page.locator('#info').click();page.locator('#classic').click();page.wait_for_url('**/history/ChangdeZhilanSchoolViewer.html');report['history']=page.title()
  print('all views' ,count,flush=True)
  report['view_count']=count;report['download_match']=True
 report[label]=report.pop('desktop_before_history',data());page.close()
try:
 assert report['html_bytes']==58690539,report['html_bytes']
 proof=json.loads((root/'camera-proof14.json').read_text(encoding='utf8'))
 assert proof['passed'] and proof['captured']==proof['view_count']==75
 assert camera_map['complete'] and camera_map['view_count']==len(captures)==75
 assert set(captures)==set(range(75))
 for r in captures.values():
  assert sha(root/'view-previews'/r['output'])==r['output_sha256']
  assert sha(root/(r['model']+'.glb'))==r['source_sha256']
 report['camera_mapping_sha_match']=True
 with sync_playwright() as pw:
  chrome='external-dependency Files/Google/Chrome/Application/chrome.exe'
  for label,w,h,blocked in [('desktop',1280,820,False),('touch',390,844,False),('fallback',920,740,True)]:
   b=None
   try:
    b=pw.chromium.launch(executable_path=chrome,headless=True,args=['--disable-webgl'] if blocked else [])
    report['browser_version']=b.version
    webtest(b,label,w,h,blocked)
   except Exception:
    error=traceback.format_exc();report['failures'].append({'scenario':label,'traceback':error});print(error,flush=True)
   finally:
    if b:b.close()
except Exception:
 error=traceback.format_exc();report['failures'].append({'scenario':'setup','traceback':error});print(error,flush=True)
finally:
 report['errors']=errs
 report['protected_after']={str(p.relative_to(root)):sha(p) for p in protected}
 report['protected_unchanged']=before==report['protected_after']
 if not report['protected_unchanged']:report['failures'].append({'scenario':'concurrent_change','message':'受保护输入在测试期间发生变化，结果不能用于本包验收。'})
 report['finished']=datetime.now().isoformat()
 report['exit_code']=int(bool(report['failures'] or errs))
 output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 print('errors',errs,'exit_code',report['exit_code'],'report',str(output),flush=True)
sys.exit(report['exit_code'])
