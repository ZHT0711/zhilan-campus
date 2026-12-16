# 网络交互修订15：验收范围

模型版本仍为14。本目录的本地证据由最终生成入口、实际脚本和模块SHA绑定，不继承旧版本验收。原 `verification14`、`verification-online14`、`verification-history14` 不改写。原始夹具、路径、日志与失败采集保留在私有阶段，仅公开筛选后的摘要。

| 文件 | 实际覆盖 |
| --- | --- |
| [online-browser.json](online-browser.json) | 新匿名HTTPS浏览器，75三维/225图集SHA/89窄屏、原交互/下载，3类场景实际HTML及哈希脚本响应字节 |
| [online-history-browser.json](online-history-browser.json) | 另一个公网冷启动，历史34机位逐一渲染、2模型下载、8次实际响应字节 |
| [online-resources.json](online-resources.json) | 66项无版本参数HTTPS资源，与应用提交参考字节一致；早于本目录3份公网证据增量 |
| [local-browser.json](local-browser.json) | 本机HTTP，75三维/225图集SHA/89窄屏、下载/漫游/图层/锚点，历史初始ready |
| [runtime-browser.json](runtime-browser.json) | 9类实际Chromium故障/重试/并发/快捷键检查，含真实约20秒超时 |
| [runtime-node.json](runtime-node.json) | 15项加载检查、21份实际gzip/GLB、121项键盘契约与5个旧失败复现 |
| [mobile-layout.json](mobile-layout.json) | 无额外CSS注入的实际页面，5种视口1862项；不是实体手机 |
| [browser-cache.json](browser-cache.json) | 同一浏览器先缓存旧脚本再取得新HTML：固定别名负例与内容寻址修复对照 |
| [source-integrity.json](source-integrity.json) | 原584 tracked文件中574份保留原字节；10份允许修改，几何/图/相机/路线/离线页未改 |
| [clean-install.json](clean-install.json) | 599文件的Git index导出、正常锁定npm ci、复建/检查及导出blob保护；快照早于之后的证据/文档增量 |
| [previous-regressions.json](previous-regressions.json) | 明确保留旧问题与中间浏览器失败；不把负例改写成通过 |

真实公网验收对应应用提交 `b5b51cfc15e6bf906617e63303be253a1f6c3b11`，Pages运行49717112256成功。之后的证据/文档提交不改变应用字节，不冒称重新做过模型几何验收。三个当前场景均核对实际HTML和实际哈希脚本响应，历史页另有逐机位实渲染，不只检查HTTP200。

可重跑 `npm run check:online:runtime`、`npm run check:online:browser`、`npm run check:online`、`npm run check:maintenance`、`npm run check:public`。浏览器检查需Python Playwright与Chrome/Chromium；`ZHILAN_CHROME`可指定程序。不能拿本地通过或HTTP200冒充公网实际ready。

保持50秒导航、26秒ready/历史load/历史ready、300秒单场景与相机误差<1e-7。20秒是模型请求期限，不是所有设备完整渲染保证。PNG是模型截图，不是现场照片；字体、四角楼内梯首跑绝对朝向、食堂真实门数、宿舍楼距、实体手机与全部相交仍未验证。Campus仍有413条相交提示，未达实测一比一或全校零碰撞。
