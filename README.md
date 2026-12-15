# 常德芷兰实验学校 · 本部三维漫游

维护材料现已补齐：[复建说明](MAINTENANCE.md)、[Block原场景](src/Block.sculta)、[路线生成与校核](src/route_test.py)、[预览映射](src/preview-map.json)、[模型与源码索引](src/model-map.json)。安装使用 `npm ci`，网页打包使用 `npm run build`。

[打开漫游](https://zht0711.github.io/zhilan-campus/) · [四角楼内梯](https://zht0711.github.io/zhilan-campus/#stairs) · [后部内梯](https://zht0711.github.io/zhilan-campus/#rearstairs) · [文化长廊](https://zht0711.github.io/zhilan-campus/#culture) · [体育馆](https://zht0711.github.io/zhilan-campus/#glass) · [食堂](https://zht0711.github.io/zhilan-campus/#doors)

非官方学习与展示模型，基于照片和航拍估配。部分区域缺少测绘资料，门组数量、宿舍楼位、楼层与题字仍待核实。

页面含69个视角。拖动旋转，滚轮缩放，按H收起控件，按0回到全景。下载index.html可离线浏览。三维不可用时自动切换到图集。

本轮按现场说明补齐主楼内部四角楼梯，并提供开顶与近看机位。四角数量已确认；梯井位置、首跑朝向和尺寸仍按开间估配，公开资料未找到可核实的平面图。原室外两处大楼梯保留。西看台按典礼及军训照片调整两翼彩色座席、中央主席台及分段屋棚，食堂补取餐窗口和号码标牌。

[资料与校准说明](SOURCES.md)。整校60,753件、4,453组原型通过Sculta严格闭合检查。路线抽检1,680处净空、7,374点落地通过；同组等接触未穷举，常规检查仍有674条相交提示。一比一目标尚未完成。

- [整校模型](models/Campus.glb)与[分栋模型](models/)由Sculta导出，尺寸单位为米。
- src/Campus.sculta是完整建模指令。安装支持Pipe和WASM会话接口的sculta-3d后，在src下运行node export.mjs Campus full Campus 2560 iso分批严格检查并导出。
- src/viewer.js与template.html是网页源文件，发布页已内嵌Three.js、模型、预览与视角数据。仓库不包含原始照片。
