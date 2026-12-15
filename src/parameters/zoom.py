from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='external-dependency Files/Google/Chrome/Application/chrome.exe',headless=True)
 for key,file,x,y,w,h,n in [('north','map0_18',600,630,215,111,6),('east','map0_18',800,545,190,368,3),('front','aerial',270,210,540,221,2),('south','map0_18',538,732,340,132,4)]:
  p=b.new_page(viewport={'width':w*n,'height':h*n},offline=True)
  p.goto((Path('traces')/(file+'.jpg')).resolve().as_uri())
  p.evaluate('([x,y,w])=>{document.querySelector("img").style.cssText="position:absolute;max-width:none;max-height:none;width:"+w+"px;left:-"+x+"px;top:-"+y+"px;margin:0;height:auto;"}',[x*n,y*n,(1280 if 'map' in file else 1080)*n])
  p.screenshot(path=key+'Zoom.jpg',quality=95)
  p.close()
 b.close()
