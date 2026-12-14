# 常德芷兰实验学校 · 本部三维漫游

[打开漫游](https://zht0711.github.io/zhilan-campus/) · [文化长廊](https://zht0711.github.io/zhilan-campus/#culture) · [东区楼距](https://zht0711.github.io/zhilan-campus/#dorms) · [体育馆](https://zht0711.github.io/zhilan-campus/#glass) · [食堂](https://zht0711.github.io/zhilan-campus/#doors)

非官方学习与展示模型，基于照片和航拍估配。部分区域缺少测绘资料，门组数量、宿舍楼位、楼层与题字仍待核实。请勿用作工程或导航依据。

页面含 67 个视角。拖动旋转，滚轮缩放，按 H 收起控件，按 0 回到全景。下载 index.html 可离线浏览。三维不可用时自动切换到图集。

- [整校模型](models/Campus.glb) 和 [分栋模型](models/) 由 Sculta 导出，尺寸单位为米。
- src/Campus.sculta 是完整建模指令。安装支持 Pipe 和 WASM 会话接口的 sculta-3d 后，在 src 下运行 node export.mjs Campus full Campus 2560 iso 分批严格检查并导出。
- src/viewer.js 与 template.html 是网页源文件，发布页已内嵌 Three.js、模型、预览与视角数据。仓库不包含原始照片。
