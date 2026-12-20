# 常德芷兰实验学校 · 本部三维漫游（第十四版）

非官方学习与展示模型，依据照片、航拍与现场说明估配，全校一比一目标尚未完成。

第十四版本地产物为 **63 份 Sculta 场景、51 个 GLB、48 张 Sculta 预设 PNG、75 张真实网页机位截图**。原 69 个机位编号 0–68 保留，追加 69–74：体育馆开顶、体育馆屋架、9—11号取餐窗、食堂梁下设备、看台底层窗格、楼内梯踏面。

拖动旋转、滚轮缩放，按 H 收起控件，按 0 返回全景。推荐网络入口 `site.html`：HTML 为 25,930 字节，模型和图片按需加载；原 `index.html` 保留为约 58.7 MB 的离线单文件入口。三维不可用时切换图集。图集优先按实际机位索引匹配截图；75 张真实 WebGL 画布 PNG 为 1180×1180，存放于 `src/view-previews`，清洗后的映射在 `src/camera-map.json`。它们不是现场照片，与 48 张 Sculta 预设图分开计数。

[打开网络漫游](https://zht0711.github.io/zhilan-campus/site.html) · [离线单文件](index.html) · [维护与复建](MAINTENANCE.md) · [资料与校准](SOURCES.md) · [整校模型](models/Campus.glb) · [独立 Block 场景](src/Block.sculta) · [模型与源码索引](src/model-map.json) · [组白名单](src/source-groups.json) · [Sculta 预设映射](src/preview-map.json) · [真实机位截图映射](src/camera-map.json)

当前 Campus 为 **71621 实体、5418 组原型**，Sculta 严格闭合 WT=ok、NM=0、B=0。V14 路线为 **500 段环线、1680 净空、7374 落地、10413 总查询、0 失败**。四角梯专项精查 0 相交；Campus 常规检查仍有 413 条相交提示且配对未穷举，不能宣称整校零碰撞。字体/题字、一比一和宿舍楼位未实测；食堂门组仍是估配。

安装使用 Node.js 18+、Python 3，锁定 three 0.180.0、esbuild 0.28.2、sculta-3d 0.4.6。审查匹配的真实 package-lock.json 后执行：

```sh
npm ci
npm run build
npm run build:online
npm run check:online
npm run check:maintenance -- --full
```

真实截图管线在 `src/camera14`，源自开发工作区 camera14；另需 Playwright 1.66.0、Pillow 13.0.0 和调用者提供的 Chromium/Chrome。Sculta 原场景、预设映射、V12/V13 路线重跑脚本均保留，V13 精确原基线独立存放于 `src/history/v13`；更早没有当时 Git 提交的版本不伪造历史。

**最新本地 full14 已退出 0**：51 模型、48 预设逐字节通过，75 截图关联/内嵌图/源模型/bootstrap 核验及 V12/V13/V14 路线重跑全部通过。最终网页回归也退出 0：桌面三维 75/75，桌面/模拟触屏/无 WebGL 图集各 75/75 matched；89 次窄屏相机检查最大误差约 1.4472e-9，改宽 eye 位移 0。实体手机及其他浏览器未测。

当前文本采用 **LF canonical**：67 个当前文本规范为 LF，51 个 source hashes 已更新，历史文本保留原始字节；index 完全不变。LF 修正后的 **Git 快照干净复验已通过**，见 src/verification14；该证据对应 `39683fb` 的原离线入口，不自动覆盖后加的轻量入口、npm 命令、说明及压缩资源扫描。第十四版原入口已部署，14 项公开文件曾匿名 HTTP 200 且字节一致，但其大单文件线上浏览器导航超过 50 秒，未通过线上交互验收。

早期轻量入口仅改变模型/图片 I/O，不改变原 `src/viewer.js`、相机、几何与透明排序。21 个 gzip 模型解压后与原 GLB 逐字节相同，映射见 `web-assets/manifest.json`；图集沿用原已验证的实际机位 PNG，并非重新采集网络 bundle 像素。最终bundle本地完整回归通过：75三维、225次图集SHA、89次窄屏检查通过。证据与实际耗时见 [轻量入口本地验收](src/verification-online14/local-browser.json)、[独立安全检查](src/verification-online14/security.json)、[原源保护](src/verification-online14/source-integrity.json)。这是本机临时服务器结果，不是公网加载承诺。线上交互须另验，不能用部署成功或 HTTP 200 替代。

公开包不包含原照、本机私人路径、凭据、浏览器数据或记忆资料。原完整候选树与嵌入资源扫描通过7项正/负例测试；当前扫描还解压检查新增 gzip GLB 的可读元数据。模式扫描不保证发现未知编码或画面中的全部敏感内容。

首次轻量入口公网回归（`d0e9bb0`）的75三维、225次PNG SHA、89窄屏及交互通过，但原17.5MB历史页面load超过26秒，**完整回归未通过**。历史原始文件仍保留原字节；另加 [历史34机位网络入口](history/site.html)，由 `src/build-history-online.cjs` 抽取原3个gzip模型和原相机表，旧本部12.4MB gzip分4块并行加载后按原序拼接，不改变原GLB、相机或渲染操作。它属于历史旧模型，不计入当前51个Sculta GLB，也不是当前校准版。旧失败与修复后的独立公网结果分开保留。

历史入口在解析模型前校验解压后GLB的原始SHA256，拒绝损坏或被替换的模型。本轮 [本地完整回归](src/verification-history14/local-browser.json)、[历史34机位实渲染](src/verification-history14/legacy-browser.json) 和 [59项安全检查](src/verification-history14/security.json) 独立留证，不覆盖上一版证据；本地通过不等于公网加载通过。

修复版应用提交 `26c3f4e` 的 [完整公网回归](src/verification-history14/online-browser.json) 已通过：75三维、225次PNG SHA、89窄屏及交互/下载。另做 [历史34机位冷启动实渲染](src/verification-history14/online-legacy-browser.json)，34/34及两份模型下载通过，实测load约1.26秒、其后实际ready约4.34秒；均保留26秒标准。47项匿名、无版本参数HTTPS资源200且字节一致，见 [资源验收](src/verification-history14/online-resources.json)。这些时间仅为本次Headless Chrome环境，不承诺其他设备/网络速度；未证明实测一比一或跨GPU像素相同。[原失败摘要](src/verification-history14/previous-public-failure.json) 和 [证据范围](src/verification-history14/README.md) 可独立核查。该轮后续的文档与证据发布没有改变当时的应用。

## 网络交互修订 15（2026-12-16）

模型仍为第十四版，网络入口的 `runtime_revision` 更新为15。新增网络加载、键盘和面板样式模块；原63份Sculta、51个GLB、48张预设图、75张机位图、相机、路线及两份原离线HTML继续保留原字节。

模型先校验gzip与解压后GLB的SHA256，再解析渲染；下载和响应体读取有20秒期限，失败会显示图集并允许重试。快速连点「走一圈」只保留当前启动请求的一条动画。组合键、输入框与编辑内容不会误切视角；打开说明或图层面板时隐藏浮动按钮与底部导航，避免遮挡面板内容。网络页引用带完整SHA256的脚本路径，避免旧访客缓存的脚本使更新失效。

新增可重跑检查（浏览器检查另需Python Playwright与Chromium/Chrome）：

```sh
npm run check:online:runtime
npm run check:online:browser
npm run check:online
```

第十四版原验收仍对应各自提交；本次网络修订的独立证据见 [验收范围](src/verification-online15/README.md)。实体手机、字体、四角梯首跑方向和宿舍楼距仍待现场校准。

本次应用提交 `b5b51cfc15e6bf906617e63303be253a1f6c3b11` 的Pages已成功部署。真实公网75个三维机位、225次图集SHA、89次窄屏检查及交互/下载通过；三个浏览器场景实际收到的HTML和哈希脚本字节均一致。独立历史34机位与2模型下载、66项匿名HTTPS资源也通过。后续验收记录提交仅改变文档/证据，不改变已测试的应用。

## 具名几何审计 16（2026-12-16）

新增 `npm run audit:geometry -- Campus Block Dining`，默认仅Campus。工具从各自权威Sculta严格复导并核对GLB字节，将相交提示映射到group、源行号和实例摆放坐标，输出到 `.rebuild-check/geometry-audit`；不修改模型。未知对象、重复配对、过期源或GLB会失败。`npm run check:geometry:audit` 可重跑受控正反例。

本轮 **51/51独立模型严格复导且GLB逐字节一致**。Campus413、Block420、Dining78条相交提示分别完整映射；不同场景的提示不能相加成全校碰撞数。Gym、Gallery、FourStairs本次lint未报相交，但接触图覆盖限制和其他告警仍保留。全部提示默认未审定，不用删地基、抬楼或隐藏告警换取通过。统计、重点模型逐条记录与限制见 [本轮证据](src/verification-model16/README.md)。

本轮保持原网页、模型、路线和图片字节不变；没有新增现场尺寸或字体证据，也不宣称修好了所有穿插或实现实测一比一。

## 视效修订18（2026-12-16）

参考用户推荐项目的材质和光照层次，本轮为实时Sculta/Three视图加入程序化天空反射、明暗映射与受控近景阴影。主楼窗洞、长廊匾额和梁架更易分辨；体育馆玻璃保留原透明度和实例排序。说明面板可切回原始光照。此显示太阳方向不代表实拍日照，不改原几何、字体或相机。

75张真实机位图已重新采集，网络入口与离线单文件同步；48张Sculta预设图及原历史页面不变。模型、参数、相机、路线与历史402份文件相对审计16逐字节保留。104项光照单测、三项过期图片反例和真实浏览器回归通过；七个原始光照机位与修改前基线逐像素一致。证据及未验证项见 [视效18验收](src/verification-visual18/README.md)。

```sh
npm run check:visual
npm run check:visual:browser
npm run check:cameras
npm run check:online
```

浏览器脚本需已安装Playwright与Chrome，不自动下载。四角内梯方向、食堂实际门数、宿舍楼距和原字体仍待现场资料；本轮不声称实现一比一。
