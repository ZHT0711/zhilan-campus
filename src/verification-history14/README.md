# 历史入口修复：验收范围

本目录单独记录应用提交 `26c3f4e83b8734811f976ebd9a58fa9bcab788d3` 的修复。原 `../verification14`、`../verification-online14` 不改写；后续仅文档/证据提交不代表又做了一次模型或浏览器回归。

| 文件 | 实际覆盖 |
| --- | --- |
| [online-browser.json](online-browser.json) | 新匿名HTTPS浏览器，75三维、225PNG SHA、89窄屏、原交互/下载；历史load和初始实际ready |
| [online-legacy-browser.json](online-legacy-browser.json) | 另一冷启动HTTPS浏览器，历史34个机位逐一真实渲染、2份原模型下载、8次浏览器响应字节 |
| [online-resources.json](online-resources.json) | 47个无版本参数HTTPS资源，匿名200、与该应用提交的参考字节一致；gzip解压/分块哈希对应原模型 |
| [local-browser.json](local-browser.json) | 同版本本机临时HTTP，75/225/89和历史初始ready；不是公网证据 |
| [legacy-browser.json](legacy-browser.json) | 同版本本机临时HTTP，历史34机位和2模型下载 |
| [security.json](security.json) | 实际helper/主生成器/运行时/扫描器的59项受控断言；不公开夹具原路径/异常 |
| [source-integrity.json](source-integrity.json) | 原Sculta源、GLB、相机、PNG、离线index及历史原档案字节保护 |
| [clean-install.json](clean-install.json) | 578个staged文件的Git导出快照、干净锁定安装、网络复建与公开扫描；早于本目录新增公网证据 |
| [previous-public-failure.json](previous-public-failure.json) | **刻意保留passed=false**：旧d0e9bb0指向17.5MB原历史页，load26秒超时，完整公网轮失败 |

实际历史模型与旧相机表来自原归档，不计入当前51个Sculta模型；原归档SHA保持 `243aaaf9e53184f46b6bf28292e2ca4d07ff07aba38a32adb662816165baf706`。旧viewer仅改变模型I/O、只读捕获接口和历史标签/链接，解析前核对原模型SHA。

保留50秒主导航、26秒主ready/历史load/历史ready、300秒单场景和相机误差<1e-7。独立历史轮的load约1.26秒、其后ready约4.34秒只是本次测试值，不是网速或设备承诺。

所有模型/相机/PNG保持既有版本；图片是已验证的模型机位图，不是现场照片。未验证实体手机、其他浏览器、跨GPU像素等同、全部相交或实测一比一。字体、楼梯首跑绝对朝向和宿舍楼距仍待现场资料。
