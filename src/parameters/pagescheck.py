from pathlib import Path
import hashlib,json
from playwright.sync_api import sync_playwright
url='https://zht0711.github.io/zhilan-campus/'
errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='external-dependency Files/Google/Chrome/Application/chrome.exe',headless=True)
 p=b.new_page(accept_downloads=True);p.on('pageerror',lambda e:errors.append(str(e)))
 r=p.goto(url,timeout=100000);print(r.status,p.title(),flush=True);assert r.ok
 assert p.request.get(url,timeout=100000).body()==Path('../../zhilan-campus/index.html').read_bytes()
 p.wait_for_function("document.body.dataset.view==='0' && document.body.dataset.mode==='3d'")
 with p.expect_download() as d:p.locator('#download').click()
 data=d.value.path().read_bytes();assert data==Path('Campus.glb').read_bytes()
 count=p.locator('#strip button').count();assert count==75
 for i in range(count):
  p.locator('#v'+str(i)).evaluate('e=>e.click()')
  p.wait_for_function(f'document.body.dataset.view==="{i}" && document.body.dataset.mode==="3d"')
 for key,idx in [('doors',66),('glass',65),('dorms',64),('culture',54),('stairs',67),('rearstairs',68)]:
  p.evaluate('(k)=>location.hash=k',key);p.wait_for_function(f'document.body.dataset.view==="{idx}"')
  print(key,p.locator('#where').inner_text())
 assert not errors
 rep=dict(url=url,status=r.status,views=count,errors=errors,download_sha256=hashlib.sha256(data).hexdigest(),html_matches=True)
 print(rep);Path('pagescheck.json').write_text(json.dumps(rep,indent=2));b.close()
