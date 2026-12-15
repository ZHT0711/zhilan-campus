from pathlib import Path
import json,sys,base64
from playwright.sync_api import sync_playwright
out=Path(sys.argv[1]).resolve()
fit=json.loads(Path('gate_fit.json').read_text())
labels='校徽中心 西侧内角 东侧内角 高檐折点 低檐折点 蓝球中心 柱脚 西窗顶角 东窗顶角 东翼底角 西窗下沿 常字中心 校字中心'.split()
def data(p):return 'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode()
rows=''.join(f'<tr><td>{label}</td><td>{v["v08_offset"]:.2f}</td><td>{v["offset"]:.2f}</td></tr>' for label,v in zip(labels,fit['fitted_px'].values()))
text='''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>南门实拍对照 · 芷兰实验学校</title><style>
*{box-sizing:border-box}body{margin:22px auto 40px;padding:0 18px;max-width:960px;color:#163947;background:#f4f5f1;font:15px/1.65 system-ui}header,nav{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}h1{font-size:clamp(18px,4vw,26px);margin:0}a{color:#185956}figure{margin:14px 0;position:relative;overflow:hidden;border-radius:10px;touch-action:pan-y;cursor:ew-resize}img{display:block;width:100%;user-select:none;pointer-events:none}#real{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}#line{position:absolute;bottom:0;top:0;width:2px;left:50%;background:white;box-shadow:0 0 5px #0009}input{width:100%;accent-color:#165f58}button{font:inherit;cursor:pointer;padding:6px 14px;background:white;color:#17464c;border:1px solid #9fbebd;border-radius:20px}table{width:100%;background:white;border-collapse:collapse;text-align:right}td,th{padding:5px 14px;border-bottom:1px solid #dde5e4}td:first-child,th:first-child{text-align:left}summary{cursor:pointer;font-weight:bold}p{margin:12px 0}section{display:grid;grid-template-columns:1fr 1fr;gap:10px}section b{display:block;padding:8px 12px;background:white}section img{border-radius:0 0 8px 8px}
</style><header><h1>常德芷兰实验学校 · 南门</h1><a href="ChangdeZhilanSchoolViewer.html#match">查看三维机位 ↗</a></header>
<figure><img id="model" alt="本次修订模型" src="MODEL"><img id="real" alt="南门实拍" src="REAL"><div id="line"></div></figure>
<nav><button onclick="set(100)">实拍</button><button onclick="set(50)">左右对照</button><button onclick="set(0)">本次修订</button></nav><input type="range" id="bar" aria-label="实拍覆盖比例" value="50" min="0" max="100" step="0.1">
<p>拖动分隔线检查 Z 形斜段和两侧凹口。蓝球下的圆牌为芷兰校徽。注意柱脚、东翼窗高和右侧低檐的差异。石狮与路面标线尚未复原，背景主楼采用另一时期的照片。</p>
<details><summary>查看 13 个位置的投影偏差（像素）</summary><p>基于 660 × 494 的原图，手工选点，以本次修订拟合相机后固定机位回算第八版。点位与模型参数用同一张图估计，仅用于外观校准。本次修订在独立测绘中的误差未知。</p><table><tr><th>参照点</th><th>第八版</th><th>本次修订</th></tr>ROWS<tr><th>平均</th><th>14.71</th><th>5.81</th></tr></table></details>
<script>const q=s=>document.querySelector(s),f=q('figure');function set(v){q('#bar').value=v;v=q('#bar').value;q('#real').style.clipPath='inset(0 '+(100-v)+'% 0 0)';q('#line').style.left=v+'%'}q('#bar').oninput=e=>set(e.target.value);function move(e){const r=f.getBoundingClientRect();set(100*(e.clientX-r.x)/r.width)}f.onpointerdown=e=>{f.setPointerCapture(e.pointerId);move(e)};f.onpointermove=e=>{if(f.hasPointerCapture(e.pointerId))move(e)}</script></html>'''
page=out/'南门实拍对照.html'
page.write_text(text.replace('14.71',str(fit['mean_offset_px']['v08'])).replace('5.81',str(fit['mean_offset_px']['combined'])).replace('ROWS',rows).replace('MODEL','preview/gateMatch.jpg').replace('REAL','preview/gate.jpg'),encoding='utf8')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='external-dependency Files/Google/Chrome/Application/chrome.exe',headless=True)
 t=b.new_page(offline=True,viewport={'width':1050,'height':990});t.goto(page.as_uri());assert t.evaluate('Array.from(document.images).every(x=>x.naturalWidth>0)')
 for label,v in [('实拍','100'),('本次修订','0'),('左右对照','50')]:
  t.get_by_role('button',name=label).click();assert t.locator('#bar').input_value()==v
 t.locator('summary').click();assert t.locator('tr').count()==15
 t.set_viewport_size({'width':390,'height':844});assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
 t.locator('a').click();t.wait_for_function('document.body.dataset.view==="44" && document.body.dataset.mode==="3d"');b.close()
 print('Offline photo, model, slider, data, 390px layout, #match OK')
