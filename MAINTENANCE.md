# 第十四版维护与复建

2026-12-15 核对的本地产物为 **63 份 Sculta 场景、51 个 GLB、48 张 Sculta 预设 PNG、75 张真实网页机位 PNG**，历史文件不累加到当前数量。当前统计在 `src/reproducibility.json`；V12/V13 分别在 `src/history/v12`、`src/history/v13`。**最新本地 full14 和最终网页回归已通过；LF canonical 后的 Git 快照干净复验已通过；发布沿用现有公开仓库与 Pages 配置，线上状态独立验证。** 参考 SHA、预检 ready 和旧 QA fixture 本身不代表全量通过。

`src/Block.sculta` 是最终独立 Block 源，不能从 Campus 反推。全部最终 GLB 与源的 SHA256 在 `src/model-map.json`。Sculta 源内包含必要几何、材质及文字轮廓，干净仓库可直接重导，不需要实拍原照或 Windows 字体。

安装使用 Node.js 18+、Python 3。JavaScript 版本固定为 `three 0.180.0`、`esbuild 0.28.2`、`sculta-3d 0.4.6`。准备器生成 package.json，不生成 package-lock.json；维护时须审查真实锁文件与版本的一致性，再在干净候选目录执行 `npm ci`，不能伪造锁文件。

截图另需 `playwright==1.66.0`、`Pillow==13.0.0`，见 `src/camera14/requirements.txt`；可用 `python -m pip install -r src/camera14/requirements.txt` 安装。Chromium/Chrome 由调用者提供，必要时指定 `ZHILAN_CHROME`。路线只需 Python 标准库和 Sculta；可配置 `SCULTA_NODE`、`SCULTA_CLI`，校验器可用 `SCULTA_PYTHON` 选择 Python。

```sh
npm run geometry
npm run previews
npm run routes
npm run build
npm run check:maintenance -- --full
```

不带名称时重导全部 51 个模型及 48 张 Sculta 预设图。也可运行 `node src/render-models.mjs Block North Annex Tablet`、`node src/render-previews.mjs Block North Plan`。`src/export.mjs` 每批最多 2450 行严格求值，不使用 4096 行单次导出假设。model 模式导 GLB，audit 生成实际观察日志，full 另做 lint 与预设 PNG；直接调用须在场景目录执行，如 `node export.mjs Block full Block 2048 iso`。

`npm run check:rebuild`、`npm run check:previews` 独立重导并与参考逐字节比较。当前 checks.json 记录 Campus 为 2350 部件 + 69271 实例 = **71621 实体**，Prototypes 为 **5418 原型**，WT=ok、NM=0、B=0。Campus 仍有 413 条 PART_INTERSECTION 和 CONTACT_CHECK_INCOMPLETE 提示。四角梯 19507 个候选归并为 2388 组精查；候选汇总中 CONTACT 7830、CLEAR 11677、intersections 为空；仅为该专项范围零相交，不代表整校零碰撞或实测一致。

网页 `src/pack.cjs` 继承最终 pack 的资源顺序、gzip、esbuild 和换行策略。当前最终 pack 使用 LF 并清理行尾空白；不能沿用旧草稿“默认不规范化”的说法。以实际最终 HTML 的逐字节比较为标准；`ZHILAN_HTML_OUTPUT` 可指定独立输出，需要显式规范化时使用 `--normalize-html`，构建和校验保持同一策略。实际结果须见 `.rebuild-check/maintenance14.json`，参考 SHA 不是通过证据。

## 预设映射、真实机位和图集

`src/views.json` 动态取自最终 viewer 的 Three.js 机位；`src/preview-map.json` 从最终 rebuild/webpics 的 Sculta 预设映射得出，记录 key、source、view、size、output 和 SHA256。Plan 使用 Campus 的 top，GateIso 使用 Gate 的 iso；新增预设须提供独立场景并补齐映射。两类图不保证同角度，75 张真实截图不能计入 48 张预设。

75 张真实 PNG 在 `src/view-previews/view-000.png` 至 `view-074.png`，均为 1180×1180。清洗后的同一映射同时在 `src/camera-map.json` 和 `src/view-previews/camera-map.json`，不使用旧 `camera14-map.json` 契约。仅有 cameras14.json 参数或 PNG 文件不足以证明重建完成。

原 69 机位的索引 0–68 保留，标题、预设 key 和模型身份已核对；新增 69–74：

| 索引 | 标题 | key / 模型 | 锚点 |
| --- | --- | --- | --- |
| 69 | 体育馆开顶 | GymOpen | `#gymopen` |
| 70 | 体育馆屋架 | GymRoof | `#gymroof` |
| 71 | 9—11号取餐窗 | DiningDetail | `#windows` |
| 72 | 食堂梁下设备 | DiningCeiling14 | `#vents` |
| 73 | 看台底层窗格 | StandBase | `#standbase` |
| 74 | 楼内梯踏面 | FrontStairDetail | `#stairphoto` |

图集优先取 `viewpics[current]`，缺失才取 `pics[v[5]]`；页面 `viewImage=matched/preset` 表示来源。最新最终网页回归已验证桌面三维 75/75，桌面、模拟触屏、无 WebGL 图集各 75/75 matched，225 次图片 SHA 与对应 camera-map 一致。较早 webcheck.json 的 preset 和 pagescheck.json 的 69 机位属于旧证据，不能覆盖最新结果，也不能证明 V14 已上线。

## 新增截图管线

公开入口 `src/camera14` 源自本地开发的 `work/camera14`，保留 capture.py、make_map.py、verify_pack.py、instrument.cjs、capture-hook.js、requirements.txt、prepare-capture.mjs、verify-cameras.mjs。run.ps1 依赖本地环境，不投放公开包。

```sh
npm run prepare:capture
# 全新 .camera-capture 目录，保留成功/失败证据
npm run capture -- --indices all
```

只截真实网页 `#scene canvas`，CSS 1180×1180、DPR=1；等待 ready、模型及 selected/rendered 一致、calls>0，并至少等待 3 个新实际 render 帧。记录真实 eye/target/fov/aspect、PNG/GLB/执行 JS SHA。响应式窗口保持相机位置与目标，窄屏仅适配 FOV；仍须记录实际参数，不用预设参数冒充。原生只读 hook 优先；无 hook 可读取 dataset。fallback 图集、空画布、加载失败或源码错配均应拒绝；不使用摄影或 Sculta 预设图代替采集。

采集输出先保留为本地证据。公开前把 map 顶层 input 改为 `capture-bootstrap.html`，写明 Three.js Y-up 和真实网页截图性质；继续扫描 captures/statistics/console/page_errors/blocked_requests 全部字段，保留非敏感相机与哈希证据。不要直接复制私人原始 manifest。make_map.py 不自动脱敏，其输出同样须审查；最终 pack 已直接读取 camera-map，不依赖 make_map 输出。

核验后用同一批 PNG 和清洗后的 map 更新 `src/view-previews` 及 `src/camera-map.json`，再运行 `npm run build`、`npm run check:cameras` 和完整维护校验。verify_pack.py 比较 bootstrap/final 的执行 JS、解压 GLB 和图集 PNG；check:cameras 另检查机位、1180 尺寸及 bootstrap 字节重建。改变模型、JS、相机或透明排序后必须重新采集。像素重放受浏览器/GPU影响，存储 SHA 验证不代表跨 GPU 逐像素一致。

## V12/V13/V14 路线重跑

```sh
node src/prepare-routes.mjs
python src/route_test.py
node src/prepare-routes.mjs v12
python src/history/v12/route_test.py
node src/prepare-routes.mjs v13
python src/history/v13/route_test.py
```

| 版本 | 实体 | paths | walk | floor | queries | 失败 |
| --- | --- | --- | --- | --- | --- | --- |
| V12 历史 | 61027 | 500 | 1310 | 6306 | 7796 | 0 |
| V13 历史 | 60753 | 500 | 1680 | 7374 | 9404 | 0 |
| V14 当前报告 | 71621 | 500 | 1680 | 7374 | 10413 | 0 |

独立运行历史脚本时将 SCULTA_CLI 指向当前 CLI，避免历史目录默认相对路径错位。先从每版自身 Campus/Prototypes 重导真实观察日志，再查询并比较自己的 routes.expected.json，不能拿旧日志验收新几何。V14 总查询包含其他查询，不等于 paths/walk/floor 的简单相加。最新 full14 已实际重跑三版且全部 0 失败；路线由 ring/garden_points 等参数生成，只检查限定通路、净空及落地点，不是任意几何自动寻路或全校穷举。

## 参数、历史与未验证项

`src/parameters` 保留最终构造/检查脚本和必要 JSON；Sculta 内含几何、材质及 extrude2d 文字轮廓。DEPENDENCIES.json 明示照片/字体依赖；Python 描摹及 TTFont 构造链仍需合法自备外部材料，ZHILAN_FONT_DIR 指定字体。直接重导 Sculta 不需要原照/本机字体，但 Python 完整生成链本轮未验证，不能宣称无外部材料逐字节再生。

原筛选规则保留在历史 provenance/detail.py：Block 按部件全路径 startswith 选两配楼、本部、两侧玻璃廊桥、北座、东西回廊、转角楼及主楼内院；Annex 选其中两配楼及北座，North 选北座，Tablet 选文化长廊匾额。Circuit 按三层重组，Route 加路线，样间均保留实际独立 Sculta 源。

V13 精确基线提交为 `0fb21b86fad1c1de88b50fba42a735c372084264`，HTML SHA256 为 `4941d3842b05db642ba7c13f9b09f6493c3da8950466ba3414a92f710883328e`；基线是 54 场景、46 GLB、42 预设、69 机位，完整原证据留在 history/v13，不改写成 V14。V12 提交 af7a879，本地还有 d0e3589 维护提交，仓库非浅克隆。更早建模版本没有当时 Git 提交，不伪造历史；

最新 full14 日志退出码 0，maintenance14.json 的 full=true：51 个模型逐字节严格复导，48 张预设逐字节复导，三版路线重跑全部 0 失败，final HTML、75 图关联/内嵌图/源模型和 bootstrap 核验通过。models.json、previews.json、cameras.json 与该报告一致；文档代理另独立只读核对 75 图数据一致性。

最终网页代理退出码 0，桌面三维 75/75、三类图集各 75/75 matched；89 次窄屏相机检查最大误差 1.4471481790678808e-9，直接改宽 eye 位移 0。实体手机及其他浏览器未测。这些验证不代表模型实测精度或已部署。

### LF canonical 与 Git 快照复验

当前 Sculta/Python 等文本采用 LF canonical；准备器 put 在计算当前公开输出与 source SHA 前将 CRLF 规范为 LF，历史 `/history/` 文本保持原始字节。本轮已规范 67 个当前文本并更新 51 个 source hashes；不得把历史证据一并规范，或用规范前哈希验收规范后源码。当前 index 完全不变，SHA256 为 `6a14cb7e5e59062d147bf7e5f53639ddd5a64287dd7cb1f22d29fd34cc5d2259`。

上述 full14 通过与 LF 修正后的 Git 快照干净复验分开记录；后者已通过并保存于 src/verification14；模型、页面和脚本等519个核心文件在添加说明与证据后未变，523个原始快照文件在复验期间均未改写。本轮已 fetch 确认远端 d0e3589 无并发，Pages 为 legacy main 根目录、状态 built；该既有配置/状态不表示新 V14 已部署。发布沿用公开仓库与 Pages 的 main 根目录配置，

## 公开投放边界

只投放审查过的相对路径清单，不公开原照、本机路径、凭据、浏览器数据、记忆或字体二进制；不整目录复制工作区、qa、node_modules、缓存及失败采集。准备器同步三份文档，但不自动清理目标遗留内容；发布采用隔离 Git 快照，并审查完整文件树。

公开扫描须覆盖根文档、package/lock、src/历史/参数、GLB JSON 元数据、PNG 可读元数据及 HTML 解码资源。命中逐项核实，不能跳过扫描或整类排除校验器。check14 已接入 check-public.mjs，扫描根文档、锁文件、历史/参数、GLB JSON、PNG 可读元数据及 HTML 内嵌资源；模式扫描不保证发现未知编码或画面像素中的全部敏感内容。

字体/题字、一比一及宿舍楼位未实测，食堂 11 组门仍为估配。上述边界与 [资料说明](SOURCES.md) 一并保留。

## 维护补充入口

修改 viewer.js 机位后运行 `npm run update:views` 更新 src/views.json，再 prepare:capture、完整采集、清洗 map、重建与复验。Sculta 预设映射单独维护，不把新增相机截图混入 preview-map。组白名单见 src/source-groups.json，独立 Sculta 是权威源。

`check:maintenance -- --full` 在 .rebuild-check/routes-v14、routes-v12、routes-v13 内重跑，不改写历史源。手工单跑 route_test.py 会更新其目录 routes.json；可用 `node src/prepare-routes.mjs v13 --output .rebuild-check/routes-v13` 后运行该目录的脚本并设置 SCULTA_CLI，保留历史字节。

原版34机位页面保留于 history/ChangdeZhilanSchoolViewer.html，SHA256 为 243aaaf9e53184f46b6bf28292e2ca4d07ff07aba38a32adb662816165baf706；与 V13 的69机位维护基线分开。

## 轻量网络入口与独立证据范围

`site.html` 为推荐网络入口，原 `index.html` 保留约 58.7 MB 离线单文件及其已验证字节。原入口部署虽成功且14项公开文件字节一致，但线上浏览器导航超过50秒，不能称线上交互通过。轻量入口不以放宽超时掩盖问题。

```sh
npm ci
npm run build:online
npm run check:online
npm run check:public
```

`src/build-online.cjs` 从原 viewer/template、views、model-map、preview-map、camera-map 和 routes 生成25,930字节HTML、外部 `web-assets/viewer.js` 与21个按需gzip模型。依赖版本不变。原 `src/viewer.js`、GLB、相机数组、透明排序及截图均不修改；异步模型缓存保留原加载契约，无WebGL图集不下载模型，下载链接仍指向原GLB。写出前验证路径边界与已有祖先，不允许链接或同前缀兄弟目录逃逸。

`web-assets/manifest.json` 包含入口、bundle、原离线HTML/core viewer、每个压缩模型与对应原GLB、75张原机位PNG的SHA。`check:online` 重建所有输出并逐字节比较；gzip解压也必须与原模型逐字节一致。`check:public` 增加gzip解压后GLB元数据检查，不能只检查压缩字节。

75张图集PNG来自原已验证机位采集，不是网络bundle新采集的像素；核心相机与渲染逻辑未改不代表跨GPU像素一致。最终bundle本地完整回归通过：75三维、三类75图集的225次SHA、89次窄屏检查、下载、漫游、图层、锚点与历史入口均通过。耗时记录见local-browser，不作公网加载承诺。导航50秒、ready26秒及相机精度标准不放宽。实体手机、其他浏览器与公网冷启动须单独验证。

网络变体等待新模型时显示对应图片，不把旧场景配上新标题；GLTF解析失败会清理失败缓存以允许重试；异步sourceInfo固定请求时的模型名。图片加载失败降级为明确标记的 `preset-fallback`，不计为当前机位证据；预设也失败则标记 `unavailable` 并保留GLB下载。生成器对全部输入同样验证路径与祖先链接，不能先读越界文件再比SHA。独立受控故障/路径/压缩元数据测试通过，不等同于穷举所有并发与未知编码风险。

网络bundle使用同版esbuild将模板字面量编码为转义字符串，保持GLSL字符串值并通过全树Git行尾空白检查，不排除生成文件。独立对照141个Three ShaderChunk，字符串值逐字节相同；这不等于跨GPU像素验收。

新增公开证据位于 `src/verification-online14`：local-browser、security、source-integrity分开记录范围，不复制私人原始浏览器/路径夹具输出。

`src/verification14/tested-core.json` 等原519文件验证属于提交 `39683fb`；新增轻量入口以及改过的package.json、README、维护说明和扫描器不继承原快照哈希验收。新增入口的生成/回归/公开资源检查独立留证，部署仍沿用公开仓库legacy/main/根目录与 `.nojekyll`，不另建Pages工作流。

### 历史页网络伴随入口

首次轻量公网回归75三维/225图集SHA/89窄屏通过，但原17,502,987字节history HTML的load在26秒超时；独立probe观察到responseEnd=0，文档尚未传完。旧完整失败不改写成通过，也不延长其timeout。

`src/build-history-online.cjs` 作为build:online的一部分，生成约11KB的 `history/site.html` 和外部旧viewer。先验证原文件SHA `243aaaf9e53184f46b6bf28292e2ca4d07ff07aba38a32adb662816165baf706`，仅解析base64模型表与纯数字/字符串相机数据，不执行文档指令；输出3个原gzip及34项原视角映射。旧Campus约12.4MB gzip切4个≤3.2MB块并行读取，按清单次序拼接后解压，生成时验证拼接逐字节等于原gzip。完整gzip仍保留且公开扫描解压检查相同元数据；分块不是新的几何或独立模型源。

旧viewer只改模型I/O、只读 `__legacyCapture` 与历史标签/返回当前页/原版下载链接，保持旧相机表与原模型字节。历史原HTML自身完全不改，离线index仍指向原文件；网络site的classic指向新历史入口。旧3GLB是原档案legacy数据，不假称新Sculta源或当前51模型的一部分。所有输入/输出同样通过主生成器路径守卫。

网络历史页面加载完成不代表12.4MB模型已初始化，应另核实 `__legacyCapture.ready && calls>0` 与实际34个控件；不以空标题页面冒充渲染成功。原历史gzip/相机索引与摘要在 `history/web-assets/manifest.json`，原始文件可由历史网络页下载。新完整本地/公网证据与旧失败分开记录。

运行时先对解压后的每个GLB计算SHA256并与原版模型哈希比较，匹配后才创建对象URL并解析；有效GLB替换、块缺失/乱序、HTTP失败及路径链接越界均有负例。当前helper、主生成器和扫描器的59项检查全部通过，证据在 `src/verification-history14/security.json`；夹具原路径和原始异常不公开。该目录另存最新本地75机位完整回归、历史34机位实渲染及原源保护，不能用此前网络入口的旧source哈希冒充覆盖新helper。旧 `src/verification-online14` 和 `src/verification14` 保留原版本验收范围。

### 修复后的真实公网验收

应用提交 `26c3f4e83b8734811f976ebd9a58fa9bcab788d3`，Pages运行49583095117成功。新完整公网轮 `20261216-000548` 退出0：75三维、225次PNG SHA、89窄屏、原交互/锚点/下载通过；history load1.067秒、其后实际ready4.388秒，34项dock与真实calls>0均确认。此完整轮只核实历史初始机位，不冒称逐一渲染全部34个。

独立历史冷启动轮 `remote-20261216-001129` 又逐一实际渲染34/34机位及下载2份原模型，load1.263秒、其后实际ready4.338秒；实际浏览器HTML、bundle、4块与2个小模型资源的8次响应字节核对通过。另有47项匿名、无版本参数HTTPS资源全部200且与本地相同。主导航50秒、ready及历史load/ready各26秒、每场景300秒、相机误差<1e-7不变；entry_wait_s=300仅为本地文件稳定等待，本轮HTTPS不使用。

清洗后的JSON和范围索引在 `src/verification-history14`，应用commit写在每份公网证据中，源/模型不随文档发布变化。578文件的Git导出干净锁定安装、check:online/check:public及字节保护通过；该快照早于新增验收证据，不泛称覆盖之后的文档。未批准esbuild postinstall或绕过安装脚本策略。

旧公网失败只另存摘要，原私有225428失败JSON和probe保持不改；不延长超时、不用本地或HTTP200代替真实初始化。Headless Chrome/模拟触屏不代表实体手机、其他浏览器、网速保证、跨GPU三维像素等同或校园实测一比一。Campus的相交提示和字体/四角首跑/宿舍楼距等未验项仍保留。

## 网络交互修订 15

模型版本保持14，网络manifest的runtime_revision为15。src/build-online.cjs在网络变体中接入src/online-assets.mjs、src/online-keyboard.js，并把src/online-mobile.css追加在原样式之后；不改动原viewer/template及离线pack输入。新CSS采用LF canonical，公开扫描包含CSS文本。manifest记录三个新模块的源SHA。

online-assets核对压缩与原GLB的SHA、GLB长度及版本，限制响应体大小，20秒期限覆盖fetch和响应体读取。相同模型共享一个在途请求；超时或取消后，晚到的结果不能覆盖新请求或产生模型URL。解析失败清理URL与缓存，下一次点击三维模式可重试。20秒是请求期限，不是所有设备上的完整渲染速度保证。

site引用 `web-assets/viewer-<完整SHA256>.js`，manifest的bundle_output给出实际路径；viewer.js维护别名与它逐字节相同。check:online同时检查两份输出，浏览器检查也核对实际脚本路径与SHA。相同浏览器先打开缓存旧alias、再取得当前HTML的负例已复现；改为内容寻址后重新请求新版脚本。此修复不使缓存的旧HTML自动更新，也不保证所有中间缓存立即刷新。生成器保留旧哈希文件，不擅自删除仍可能被旧HTML引用的资源。

网络jump仅在自己仍是当前请求时返回启动序号，startTour核对该序号后启动动画。online-keyboard通过回调读取现有状态，过滤修饰键、已处理的事件与可编辑控件，保留普通0、左右、H及Esc行为。面板打开时隐藏actions/dock；关闭后恢复。几何、相机与透明排序保持原源。

```sh
npm run check:online:runtime
npm run check:online:browser
npm run check:maintenance
npm run check:public
```

check:online:runtime包括15项加载故障契约、全部21份真实gzip/GLB及键盘检查。check:online:browser使用临时只读回环服务器，检查损坏文件、HTTP失败、真实20秒超时后的重试、旧请求晚到、连点漫游及键盘行为，只写.rebuild-check/online15。需调用者提供Python Playwright和Chromium/Chrome，可用ZHILAN_CHROME指定浏览器。新证据在src/verification-online15，与旧verification14、verification-online14、verification-history14分开。

实际生成页面另测75个三维机位、225次PNG SHA、89次窄屏相机、下载/图层/漫游及历史入口；实体手机不包含在Headless Chrome或触屏模拟验收内。改模型或相机仍须重新采集对应PNG并跑Sculta与路线检查。

### 修订15真实公网验收

应用提交 `b5b51cfc15e6bf906617e63303be253a1f6c3b11`，既有Pages运行49717112256成功。匿名公网完整轮20261216-122032退出0：75三维、225次PNG SHA、89窄屏、交互及下载通过。桌面、模拟触屏与无WebGL图集三类新浏览器均核对实际HTML和实际内容寻址脚本响应，不拿单独资源GET冒充浏览器用到的字节。最大相机眼位误差约1.45e-9，仍按<1e-7验收。

另一公网冷启动实际渲染历史34/34机位、下载2模型并核对8次浏览器响应字节。66项无版本参数HTTPS资源与应用参考字节相同，TLS校验正常。清洗结果在 `src/verification-online15`；其后只提交证据与文档，应用、几何、路线、相机和PNG不变。导航50秒、ready/历史load/历史ready26秒和场景300秒均未放宽；测得时间不作网速保证。实体手机、其他浏览器、字体/楼梯方向、食堂实际门数与宿舍楼距仍待现场校准，Campus413条相交提示未全量解决。

## 具名几何告警审计 16

模型仍为14，网络运行时仍为15；16是维护审计编号，不是新的校园几何。工具不移动楼栋、不修改任何Sculta、GLB、路线或PNG。

```sh
npm run check:geometry:audit
npm run audit:geometry
npm run audit:geometry -- Campus Block Gym Gallery Dining Dorm FourStairs Office Library
```

默认检查Campus；额外名称必须来自 `src/model-map.json`，禁止任意输入/输出路径。每份源独立严格求值，重新导出内存GLB，核对源SHA、已存GLB及清单SHA；同时要求全部部件 `WT=ok NM=0 B=0`、声明/实例数完整。输出仅写 `.rebuild-check/geometry-audit/<名称>.json`，不更新公开源或清单。所有审计输入在写报告前再次逐字节比较，发现并发修改即失败。

报告保留原始lint与每条相交finding；将 `pN`、多实例 `iN_k` 和单实例 `iN` 绑定到具名group、源行号及声明里的摆放坐标。未知ID、越界实例、重复配对、重复声明、非字面量坐标和过期源/模型必须失败。`placement` / `explicit_move` 是源变换，不是构件质心、实测坐标或自动判断的碰撞点。当前解析器针对本仓库一行一声明的生成方言；新增多行声明或不同实例元数据时需显式扩展并加测试，不能跳过无法解析的对象。

全部相交条目初始为 `unreviewed`，group分布仅供定位，不自动豁免树木、地基或同组构件。`CONTACT_CHECK_INCOMPLETE` 原样保留；lint未报相交不等于全校零穿墙。后续几何修改仍须Sculta精确clearance、相关路线/实走、独立GLB和对应相机PNG复验。Block等独立源不能由Campus的报告代替。

本轮51/51独立模型严格复导字节一致；Campus413、Block420、Dining78条提示全部具名映射，数量不相加成全校实体碰撞数。Gym、Gallery、FourStairs本轮lint未报相交，但各自其他提示及接触图覆盖限制仍保留。完整各模型统计与重点模型逐条证据见 `src/verification-model16`。35项受控测试包括实际Sculta小场景、单实例ID、过期源/GLB/清单、重复配对及非法参数；不冒称穷举未知语法。

## 视效18的修改与补图契约

`src/visual-lighting.mjs`只控制显示，不改Sculta模型和材料颜色/透明度。程序化天空不是现场HDR；原始光照仍可切换。仅近景投影，透明玻璃不作为不透明遮挡物。不要为消除告警挪楼、修改路线或隐藏构件。

修改viewer、光照模块或template后，先 `npm run prepare:capture`，再用 `src/camera14/capture.py`对 `.rebuild-check/bootstrap.html`在新目录采集全部机位。禁止用模型名共用图片、拿预设图冒充新机位或修改旧图片SHA来掩盖过期。完成后同步75张PNG和两份camera-map，并把三份实际显示源SHA记录在映射的 `display_sources` 中。映射的输入路径仅保留仓库相对路径，公开前清理私人路径和原始浏览器输出。

再运行 `npm run build`、`npm run build:online`、`npm run check:cameras`、`npm run check:visual`、`npm run check:visual:browser`和原网络回归。更新当前 `reproducibility.json` HTML SHA，不能把旧版完整清洁复建证据变成此次已执行的证明；旧记录保留在 `historical_verification_v14`。当前模型和历史文件未改仍须逐字节核实。

机位图的像素来源是当前离线viewer；网络注入的请求、键盘和面板模块另有回归，不声称PNG都从公网再次采集。性能数据只描述本机提交耗时和主绘制次数，不拿它当GPU帧率。具体证据与限制见 `src/verification-visual18`。
