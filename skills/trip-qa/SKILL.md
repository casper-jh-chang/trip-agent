---
name: trip-qa
description: Use after any change to the itinerary, map, art or page template, and always before delivering or deploying. Runs data consistency checks (`trip validate`) and browser acceptance tests at four window sizes (`trip qa`, Playwright), or the same checks pasted into any agent's browser.
---

# trip-qa · 验收

## 目的
把网页必须满足的行为（`docs/RULES.md` 里的 R-V 系列）变成自动检查，保证每次改动后都不回退，任何 agent 产出的网页都达到同样的标准。

## 两层检查
1. **数据一致性**：`trip validate trips/<slug>`，检查以下几项：
   - `exclude` 里的地点没有出现；
   - 图钉按游览顺序编号，每个都有坐标和 info；
   - 时间表、地标、卡片字段都能对上；
   - `roadbook.md` 提到了每一个图钉；
   - `site/index.html` 不是过期的旧版本。
2. **网页验收**：`trip qa trips/<slug>`，用 Playwright 无头浏览器，在 1440×900、1280×800、762×842、375×812 四种窗口下各跑一遍 `tripkit/qa/checks.js`，报告写到 `qa/report.md`。
   - 传行程目录时，它会自动在本地起 http 服务（R-C5）；改完先用 `--only 375x812` 只跑一个尺寸，最后再全量跑。
   - 检查时会拦下 Google Fonts，用系统字体。中国大陆通常打不开 Google Fonts，这样测出来的就是国内用户看到的样子，结果也不受网络波动影响。
   - 依赖由 `bin/setup`（Windows `bin\setup.cmd`）装好；`trip doctor` 的 `browser QA` 一行是 PASS 就能跑。它直接用电脑上的 Chrome 或 Edge，没有时才用 Playwright 自带的 Chromium。
   - 没有 node 环境时，用 agent 自带的浏览器打开页面，把 `tripkit/qa/checks.js` 的全部内容粘贴到页面里执行，再运行 `await window.__tripQA()`，读取返回的报告。每种窗口尺寸都要跑一遍。

## 自动检查的内容（对应 docs/RULES.md）
- 封面地图铺满窗口；没有横向滚动；翻页栏不压住地图署名和封面面板；封面的日期行可见（R-V5、R-V12）。
- 每一天的所有图钉都在地图区域内，不被行程卡挡住（R-V5）。
- 路线端点和图钉圆心的偏差小于 0.5px（R-V8）。
- 悬停每个图钉时，只点亮"上一站到这里"那一段；详情卡不挡住被点亮的路线（R-V9）。
- 在地图上滚动滚轮是缩放，不会翻页（R-V7）。
- 景点大卡片居中打开，模型约占 30%；打开期间滚轮和方向键都不会翻页；关闭时有交叉淡化（R-V10）。
- 页面没有控制台报错。

## 规则
- 每次汇报都要写明：跑了哪些检查、在哪些窗口尺寸下跑的、哪些通过、哪些失败、哪些没验证（R-C2）。
- 页面在后台运行时，浏览器会降低动画帧率。检查脚本会先测帧率：低于 20fps 时，自动延长等待时间，并把时序相关的检查标为"跳过"。看到"跳过"就把窗口放到前台再跑一遍。
- 首屏时窗口尺寸可能还是 0×0，要等到触发 resize 后再测（Playwright 不受这个影响）。
- 合成事件要派发到真实的页面元素上，不要派发到 window 上，否则结果不可信。

## 失败时怎么办
- 只有数据问题：交回 trip-planner 修改。
- 网页行为问题：修改 `tripkit/templates/page.tpl.html`，然后重跑 `trip web` 和 `trip qa`。
- 同一个问题修两轮还没过：把失败项和截图交给用户决定。
