---
name: trip-web
description: Use to build the interactive roadbook web page from itinerary.json and the rendered map layers — paged day-by-day map with fly-to transitions, zoom, hover-lit routes, glass popups and flip-out landmark cards — plus a single offline HTML file. Runs `trip web` and `trip bundle`. Read the behaviour list before changing the template.
---

# trip-web · 翻页地图网页

## 目的
把行程数据做成和厦门这次一样的网页：
- 每天一页，像翻 PPT 一样切换；
- 背景是地图，切换日期时有平移加缩放的镜头转场；
- 悬停景点时，点亮从上一站过来的路线，并弹出玻璃详情卡；
- 点击行程卡里的插画小卡片，会翻出一张景点大卡片。

另外再打包一个可以离线打开的单文件版本。

## 输入 / 输出
- 输入：`itinerary.json`、`build/meta.json`、`build/proj.json`、`site/map/*`、`site/art/*`。
- 输出：`site/index.html`；`dist/<slug>.html`（单文件版，所有资源内联）。

## 流程
1. 先跑完 trip-map 和 trip-art（`site/art/<k>.webp` 要齐全）。
2. `trip web trips/<slug>`：把数据注入模板 `tripkit/templates/page.tpl.html`，并按地图主题自动换掉整站配色。高亮色取主题强调色的同色相提亮。
3. `trip bundle trips/<slug>`：生成单文件离线版。
4. `trip validate trips/<slug>`，然后按 trip-qa 做验收。
5. 在浏览器里打开 `site/index.html`，至少看一遍封面、某一天的页面和一张景点卡片。

## 模板必须保留的行为（改模板前逐条核对，trip-qa 会自动测）
| 编号 | 行为 |
|---|---|
| R-V6 | 一次手势只翻一页（滚轮停 260ms 后才接受下一次）；键盘方向键、手机左右滑动都能翻页；网址带 hash 深链（#day3）；左侧抽屉菜单，当前页高亮 |
| R-V6 | 转场用 fly-to：平移和缩放同时进行，只拉远到恰好看清起点和终点；开了"减少动态效果"就改成淡入淡出 |
| R-V5 | 任何窗口比例下地图都铺满；`map.overrun` 里的那几侧可以超出地图边缘半屏（背景是海色，地图边缘淡出）；取景时扣掉卡片占用的区域 |
| — | 当天页可以缩放：最远到整张地图，最近约 280 米；放大到一定程度后，切换成矢量路网 |
| R-V7 | 滚轮分工：地图上 = 缩放；卡片上先滚动内容，滚到底才翻页；左右滑 = 翻页；封面和总结页 = 翻页；缩到最远就停住 |
| R-V8 | 图钉是零尺寸锚点：圆点的圆心正好落在坐标上，标签只是贴在旁边 |
| R-V9 | 悬停只点亮"上一站到这里"那一段：从实色渐变到同色相的亮色，不闪烁；弹出玻璃详情卡，位置从 49 个候选里打分选出，避开路线、图钉和标签；手机上详情卡浮在行程卡顶部 |
| R-V10 | 景点大卡片：点击行程卡里的插画小卡片翻转打开；模型约占 30%；正文是历史两段、看点 3 条和实用信息；关闭时翻回原位并交叉淡化；卡片打开期间屏蔽翻页和缩放 |
| — | 手势提示常驻在底部翻页栏旁；窄屏放不下时，改为首次进入时短暂提示 |
| R-V4 / R-V12 | 玻璃面板底色不透明度 0.2、模糊 10px；字号最多 4 级；隐藏滚动条；手机上不能横向滚动；翻页栏、署名、面板互不重叠 |
| R-V2 / R-V3 | 文字不加描边或光晕；高亮色同色相提亮，不闪烁 |

## 改模板时的规则
- 只改 `tripkit/templates/page.tpl.html`，不要直接改生成出来的 `site/index.html`（下次构建会被覆盖）。
- 新增的类名不要和已有类名冲突。厦门这次 `.hint` 撞名，把封面的日期行隐藏了。
- 改完必须跑 `trip qa`。

## 常见坑（用户在厦门项目里纠正过的）
- 地图文字加白色描边"太土"。
- 路线高亮试过霓虹闪烁、和图钉同步闪烁、#FF5C00 荧光橙，都被否决。最终定为同色相提亮、不闪烁。
- 玻璃面板"透明度不够"，前后调了两轮，从 0.6 降到 0.34，再降到 0.2。
- 景点卡片关闭时"翻到背面然后闪没"太突兀，改成交叉淡化；模型图太大，缩到卡片的 30%。
- 标签放在左边的图钉，圆点被文字宽度推偏，后来改成零尺寸锚点。
- SVG 遮罩在大倍率缩放下会失效，所以矢量层只在放大超过当天默认视野时才淡入。
- 浏览器面板在后台时，动画会被降频，这时做时序检查不准，要把窗口放到前台再测。
