---
name: trip-map
description: Use to produce the trip's map layers — maptoposter-style overview and per-day crops, sea from the OSM coastline, geocoded pins and real street routes between stops (vector layers for zoom). Runs the `trip map` commands; works the same in any agent. Not for page layout (trip-web).
---

# trip-map · 地图与真实路线

## 目的
把 `itinerary.json` 里的图钉变成一张风格统一的城市地图：一张全城总览图，每天一张局部精细图，再加上可以缩放的矢量路网，以及沿真实街道走的路线。

## 输入 / 输出
- 输入：`itinerary.json`（`map.*`、每天的 `pins`、`routes.via`、`routes.ferry`）。
- 输出：
  - `site/map/overview.webp`：全城总览图；
  - `site/map/day{n}.webp`：每天的局部精细图；
  - `site/map/day{n}.vec.json`：矢量路网和路线；
  - `build/meta.json`、`build/proj.json`：取景范围和投影参数，trip-web 会用到。

## 流程
1. **准备环境**（第一次运行时）：`pip install -r requirements.txt`。依赖 osmnx、geopandas、matplotlib、pyproj、pillow、networkx。
2. **确认坐标**：所有图钉都必须有 `lon` / `lat`，缺了就运行 `trip geocode trips/<slug>`（Nominatim）。运行后逐个检查候选结果，绝不估坐标。
3. **定范围**：
   - `map.bbox` 不写时，按全部图钉外扩 20%；
   - 每天的取景范围按当天的图钉自动计算，也可以用 `frame_ll` 手动指定；
   - 哪几侧是开阔海面，就写进 `map.overrun`，这几侧允许超出地图边缘半屏。
4. **跑命令**：
   ```
   trip map fetch  trips/<slug>             # 路网、水系、绿地、海岸线（有缓存，第二次会很快）
   trip map render trips/<slug>             # 总览图 + 每天的局部图
   trip map routes trips/<slug>             # 矢量层 + 路线；输出每段的距离和绕行系数
   ```
   只改了某几天时，加 `--days 1,5`，只重做这几天。
5. **看路线报告**：绕行系数超过 3.5、又不是 via 段的，多半是坐标错了，或者两点之间其实要坐船。这时去改坐标，或者把这一段写进 `routes.ferry` / `routes.via`，然后重跑。

## 规则
- 主题从 `tripkit/themes/` 里选（来自 maptoposter）。整站配色都跟着这个主题走（R-V1）。
- 渲染的地图上不画任何文字；地名由网页叠加，不加描边（R-V2）。
- 路线规则（R-V11）：
  - 用步行路网，去掉 motorway 和 trunk，忽略单行道限制；
  - 图钉先投影到最近的道路边上，再求最短路；
  - 渡轮段画成弧线、点线显示；
  - 需要途经某点的段（比如回酒店取行李）写进 `routes.via`。

## 常见坑（来自济南测试）
- `map.fetch_bbox` 北界 36.695 漏掉了章丘的两个图钉，路网里没有章丘的路，Day 3 路线被算成 0.3 公里，重抓花了 15 分钟。现在 `trip map fetch` 下载前、`trip map routes` 计算前都会检查图钉是否越界，越界直接报错并列出图钉号（R-D15）。新增远郊图钉后，记得放大 `fetch_bbox`。

## 常见坑（来自厦门项目）
- maptoposter 不画海，必须用 OSM 海岸线补出来，规则是"陆地在海岸线的左侧"。`fetch` 已经自动处理。
- osmnx 默认 `retain_all=False`，海岛（比如鼓浪屿）上的路会整片丢掉，所以必须设成 True（已内置）。
- 景点直接对最近的路网节点，会出现横穿山体的直线，所以要先投影到最近的道路边上（已内置）。
- 不去掉高速路的话，路线会被吸到快速路上，绕行很远（已内置）。
- 一天的行程覆盖大半个城市时，局部图如果还按普通倍数外扩，分辨率反而比总览图低。这时会自动收紧外扩、提高像素宽度。
- 坐标靠近地图边缘、外侧又是海时，手机上图钉会被卡片挡住，所以要在 `map.overrun` 里打开对应的一侧。

## 检查清单
- [ ] 所有图钉都有经 geocode 或人工核实的坐标
- [ ] `trip map routes` 没有报绕行异常，或者异常段都已经用 ferry / via 解释清楚
- [ ] 每天的局部图都覆盖了当天全部图钉
- [ ] 换主题后重跑 `trip web`，整站配色跟着变
