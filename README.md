# 常德芷兰实验学校 · 本部三维漫游（第十四版）

非官方学习与展示模型，依据照片、航拍与现场说明估配，全校一比一目标尚未完成。

第十四版本地产物为 **63 份 Sculta 场景、51 个 GLB、48 张 Sculta 预设 PNG、75 张真实网页机位截图**。原 69 个机位编号 0–68 保留，追加 69–74：体育馆开顶、体育馆屋架、9—11号取餐窗、食堂梁下设备、看台底层窗格、楼内梯踏面。

拖动旋转、滚轮缩放，按 H 收起控件，按 0 返回全景。index.html 为离线入口，三维不可用时切换图集。图集优先按实际机位索引匹配截图；75 张真实 WebGL 画布 PNG 为 1180×1180，存放于 `src/view-previews`，清洗后的映射在 `src/camera-map.json`。它们不是现场照片，与 48 张 Sculta 预设图分开计数。

[打开漫游](https://zht0711.github.io/zhilan-campus/) · [维护与复建](MAINTENANCE.md) · [资料与校准](SOURCES.md) · [整校模型](models/Campus.glb) · [独立 Block 场景](src/Block.sculta) · [模型与源码索引](src/model-map.json) · [组白名单](src/source-groups.json) · [Sculta 预设映射](src/preview-map.json) · [真实机位截图映射](src/camera-map.json)

当前 Campus 为 **71621 实体、5418 组原型**，Sculta 严格闭合 WT=ok、NM=0、B=0。V14 路线为 **500 段环线、1680 净空、7374 落地、10413 总查询、0 失败**。四角梯专项精查 0 相交；Campus 常规检查仍有 413 条相交提示且配对未穷举，不能宣称整校零碰撞。字体/题字、一比一和宿舍楼位未实测；食堂门组仍是估配。

安装使用 Node.js 18+、Python 3，锁定 three 0.180.0、esbuild 0.28.2、sculta-3d 0.4.6。审查匹配的真实 package-lock.json 后执行：

```sh
npm ci
npm run build
npm run check:maintenance -- --full
```

真实截图管线在 `src/camera14`，源自开发工作区 camera14；另需 Playwright 1.66.0、Pillow 13.0.0 和调用者提供的 Chromium/Chrome。Sculta 原场景、预设映射、V12/V13 路线重跑脚本均保留，V13 精确原基线独立存放于 `src/history/v13`；更早没有当时 Git 提交的版本不伪造历史。

**最新本地 full14 已退出 0**：51 模型、48 预设逐字节通过，75 截图关联/内嵌图/源模型/bootstrap 核验及 V12/V13/V14 路线重跑全部通过。最终网页回归也退出 0：桌面三维 75/75，桌面/模拟触屏/无 WebGL 图集各 75/75 matched；89 次窄屏相机检查最大误差约 1.4472e-9，改宽 eye 位移 0。实体手机及其他浏览器未测。

当前文本采用 **LF canonical**：67 个当前文本规范为 LF，51 个 source hashes 已更新，历史文本保留原始字节；index 完全不变。LF 修正后的 **Git 快照干净复验已通过**，见 src/verification14；发布采用现有公开仓库与 Pages 配置。已有 Pages legacy/main/根目录 built 状态不能证明新 V14 已上线。

公开候选包不含原照、本机私人路径、凭据、浏览器数据或记忆资料。完整候选树与嵌入资源已扫描，且通过7项正/负例测试；
