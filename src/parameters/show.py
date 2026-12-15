from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
out=Path(sys.argv[1]).resolve();page=out/'广场两侧校准.html'
page.write_text('''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>办公楼与图书馆｜航拍校准</title>
<style>*{box-sizing:border-box}body{background:#f1f3ec;color:#183931;margin:0;font:16px/1.7 system-ui,"Microsoft YaHei",sans-serif}main{max-width:1360px;margin:auto;padding:3vw}header,nav{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}h1,h2,p{margin:0}h1{font-size:clamp(24px,3vw,42px)}h2{font-size:21px}small{color:#56756b;letter-spacing:.14em}section{border-radius:12px;margin-top:22px;background:white;padding:20px}img{width:100%;display:block;border-radius:5px}a,button{display:inline-block;color:#174738;background:#fff;border:1px solid #bfd1c7;padding:6px 13px;border-radius:6px;text-decoration:none;cursor:pointer;font:inherit}header a,button[aria-pressed=true]{background:#185544;color:white}figure{margin:10px 0 0}figcaption{display:flex;justify-content:space-between;align-items:center;padding-bottom:8px}p{margin:10px 0;color:#496359}.grid{display:grid;gap:16px;grid-template-columns:1fr 1fr}.grid figure{min-width:0}#compare{margin-top:15px}.ref{aspect-ratio:2.2;object-fit:cover}details{margin-top:15px}summary{cursor:pointer}@media(max-width:760px){.grid{grid-template-columns:1fr}section{padding:12px}button,a{font-size:14px;padding:5px 8px}nav{gap:5px}}</style>
<main><header><div><small>常德芷兰实验学校　/　柳叶大道本部</small><h1>广场两侧的折角楼</h1></div><a href="ChangdeZhilanSchoolViewer.html#plaza">进入三维漫游 ↗</a></header>
<section><h2>西侧办公楼，东侧图书馆</h2><p>从南向北看。每栋楼都有一片连续的绿色屋面，外墙在玻璃窗带处转向广场。点击近景可放大查看。</p><div class="grid">'''+''.join(f'<figure><figcaption><b>{label}</b><a href="ChangdeZhilanSchoolViewer.html#{k}plan">旋转查看 ↗</a></figcaption><a style="display:block;border:0;padding:0" href="preview/{k}plan.jpg"><img src="preview/{k}plan.jpg" alt="{label}模型"></a><img style="margin-top:8px" class="ref" src="preview/{r}.png" alt="{label}航拍局部"></figure>' for k,label,r in [('office','办公楼','west'),('library','图书馆','east')])+'''</div><p>下排为斜航拍放大图。屋面转折、窗列与入口位置依照照片估计，屋顶设备和背面细节仍需核实。</p></section>
<section><nav><h2>正射影像放大四倍</h2><div><button data-k="Zoom">原图</button> <button data-k="Before">修改前</button> <button data-k="After" aria-pressed="true">修改后</button></div></nav><img id="compare" src="preview/southAfter.jpg" alt="屋面边界与航拍叠图"><p>橙线为旧版分块轮廓，绿色为新版外轮廓，白色虚线为道路。切换时注意两边折角处。影像取自已有的 Esri World Imagery 底图，屋顶投影有偏移，线条只用于核对形状与位置。</p><img src="preview/plaza.jpg" alt="两侧楼栋和广场"></section>
<section><h2>模型检查</h2><p>整校与分栋 GLB 均已复核。两栋楼各有一个连续主体和一片连续屋面，均无开边。楼顶设备、窗框和门头单独保留。尺寸、字形和颜色尚未完成实测核验。</p><nav><a href="Campus.glb">整校 GLB</a><a href="models/Office.glb">办公楼 GLB</a><a href="models/Library.glb">图书馆 GLB</a><a href="航拍对照.html">主楼接廊对照</a><a href="南门实拍对照.html">南门实拍对照</a></nav></section></main>
<script>const buttons=document.querySelectorAll('button');for(const b of buttons)b.onclick=()=>{document.getElementById('compare').src='preview/south'+b.dataset.k+'.jpg';for(const t of buttons)t.setAttribute('aria-pressed',String(b===t))}</script></html>''',encoding='utf8')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='external-dependency Files/Google/Chrome/Application/chrome.exe');p=b.new_page(offline=True)
 for w in (1280,390):
  p.set_viewport_size({'width':w,'height':820});p.goto(page.as_uri());assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  for k in ('Zoom','Before','After'):
   p.locator(f'button[data-k="{k}"]').click();p.wait_for_function('Array.from(document.images).every(x=>x.complete&&x.naturalWidth>0)');assert k in p.locator('#compare').get_attribute('src')
  for a in p.locator('a').all():assert (out/a.get_attribute('href').split('#')[0]).is_file()
 b.close()
print('Comparison desktop/mobile passed')
