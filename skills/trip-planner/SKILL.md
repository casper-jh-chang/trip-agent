---
name: trip-planner
description: Use to write or revise the trip itinerary and roadbook — v1 skeleton from preferences, v2 after research, v3 after hotels, and every later change the traveller asks for. Owns itinerary.json, roadbook.md, CHANGELOG.md and tells the builder which days must be rebuilt. Not for collecting reviews (trip-research) or rendering maps/pages (trip-map, trip-web).
---

# trip-planner · 路书编排与版本迭代

## 目的
把偏好、调研结论和酒店决定排成每天的行程，写出可以直接拿去用的路书（`roadbook.md`）和网页的数据源（`itinerary.json`）。之后的每次修改都由这个 skill 处理，并保证所有产出物同步更新。

## 输入 / 输出
- 输入：`preferences.json`、`research.json`、`hotels.json`、`state.json`。
- 输出：
  - `itinerary.vN.json` 和 `itinerary.json`（当前版本，结构见 `references/itinerary_format.md`）；
  - `roadbook.vN.md` 和 `roadbook.md`（模板见 `assets/roadbook.template.md`）；
  - `CHANGELOG.md`；
  - 一份"受影响清单"，交给 builder 决定要重建哪些天。

## 流程
### v1 骨架
1. **先铺三层候选，再划片区**（R-P8）。景点和片区候选分三层，每层至少列 1 个：
   - `core`：离住宿 5 公里以内（还没定酒店时，按主片区中心算），每天活动的主片区从这里出；
   - `near`：单程 1 小时以内；
   - `far`：单程 1.5 小时以内、可以一日往返。

   near 和 far 的候选写上车程（估算）、门票、营业时间、双源口碑（小红书 + 点评）和"值得专程"的理由。某一层确实没有合适的，在路书总览下面写一行说明，例如"- 远郊：这层没有，原因是单程都超过 1.5 小时"。没查过的地方不要先下判断，比如没查就认定"新建的古城用户不会感兴趣"，这样会漏掉值得专程去的地方。
2. 按 `references/day_logic.md` 划分片区：每天只在一个片区活动（R-T1）。首尾两天根据到达和离开的时间、机场或车站的位置来排（R-T2）。
   - `preferences.visit.first_time` 为 `false` 时，每天最多 1 个标志性景点（R-P7）。在图钉上标 `kind: "landmark"`，其余名额给生活场景（市场、老街、社区店）、近郊和小众地点。`visit.seen[]` 里的地方不再排，除非 `repeat_ok` 为 `true`。插画卡片 `hl[]` 的图钉也算地标，所以这种天 `hl[]` 最多 1 个。
3. 每天按 `wake_time` 和 `night_end` 排出时间表：上午、午饭、下午、日落、晚饭、晚上。需要看日落的地方，写上日落时间和提前多久去占位（R-T3）。
4. 每个时间段只放一个主选（R-T5）。还没核实的地方，在 `notes` 里标"待核实"。避开 `exclude[]` 里的地点，把 `must[]` 里的地点排进去，`fixed_blocks[]` 的时间段留空。
5. 写出 `itinerary.v1.json` 和 `roadbook.v1.md`，向用户复述骨架（三层候选、片区划分、每天的主线），确认后进入下一步。

### v2 调研版
6. 把 v1 里的地点清单交给 trip-research（可以按平台或片区分开并行）。吃饭的需求按"第几天哪顿"给出，让 research 在每个候选上写 `slot`。拿到 `research.json` 后，把结论合并进来，标出需要替换的地方。

### v3 定稿版
7. 执行替换：drop 掉的店，从 research 里同一片区、同一品类的 keep 候选中补上。每个午饭、晚饭位优先选本地特色（`local_specialty`）；只能选连锁店时，路书那一行写"连锁"（R-D13）。
   给用户看结论之前，先列出"筛掉了什么、为什么"的清单（景点、饭店、酒吧、酒店各一份，附 `score_breakdown`），让用户能发现漏掉的候选。
8. 接入 trip-hotel 的决定，按酒店位置重排每天的出发和返回时间；换酒店那天早上先把行李送到新酒店。
9. 每个图钉都要有：
   - 坐标：没有坐标就运行 `trip geocode`，绝不估算；
   - `info`：两句以内的简介，加上"时间、营业、门票（有才写）、人均"等小圆点列表，不照抄百科；
   - 标签方向 `side`：图钉挨得近时，左右错开。
10. 每天挑出地标和景点（`hl[]`）做插画卡片，写清 `card` 的各项：time、en、p（历史两段）、see（看点 3 条）、facts（实用信息），并写好给 trip-art 用的 `scene`（画面要点）。拿不准的事实不写（R-D3）。
11. 写路书的其余部分：出发前必办（按用户时区换算，R-T4）、住宿、雨天备选、天气与行李、避雷、来源。天气部分用 `trip weather trips/<slug>` 生成，直接贴进路书：离出发超过 7 天时它给的是历史同期均值并会注明，不要改写成"晴""多云"这类预报口吻（R-T7）。交付版里不写修订记录，也不堆备选。
12. 运行 `trip validate trips/<slug>`，零错误后再交给 builder。

### 修订（任何时候）
13. 解析用户的改动：
    - 先更新 `preferences.json`。例如"不喜欢 X"加进 `exclude`，固定日程变了就改 `fixed_blocks`。
    - 再改行程，生成新版本（`itinerary.v(N+1).json`、`roadbook.v(N+1).md`），在 `CHANGELOG.md` 里写一行。
14. 写出受影响清单（R-T6）：
    - 哪几天的地点变了，就要重新取景并重算路线：`trip map render --days`、`trip map routes --days`；
    - 新增或删掉了地标，就要补画或删除插画；
    - 网页、单文件版、线上部署每次都要重建。

    把清单交给 builder，同时写进 `state.json` 的 `pending`。

## 规则
- R-T1 到 R-T6、R-P3 到 R-P8、R-D13、R-C3 都适用。
- 车程标"估算"；价格和营业时间都带查询日期。
- 用户说不喜欢的东西，换掉时要给出替代方案和理由，替代的地方优先选同一片区、步行可达的。用户觉得删掉可惜的地方，找一天顺路的放回去，不要直接丢掉。

## 常见坑
- 改一个地点，要同步改地图取景、路线（via）、插画清单和路书：漏改一处，网页和路书就对不上。每次改完都跑 `trip validate`。
- 删掉一个固定时间块（比如网课）后，空出来的时间段要重新安排，不要留空。
- 店名后面用"评分 · 评价数 · 人均"的格式；交付版本里不要写"相对上一版改了什么"。
- 历史类文案只用通行的说法。年份、朝向、门票拿不准就不写：错的事实比没写更伤信任。
- 片区不要只在老城几公里内找：远郊值得专程的地方会从头到尾进不了候选。三层候选（core / near / far）就是为此设的。
- 用户不是第一次来，就不要排满教科书景点（R-P7）。
- 给结论前一定先列筛选清单：偏差往往藏在没给用户看的那份清单里。

## 检查清单
- [ ] `trip validate` 零错误（exclude、图钉编号和坐标、info、卡片字段、md 和数据一致）
- [ ] 每天只在一个片区活动，首尾两天和航班或车次对得上
- [ ] core / near / far 三层都有候选，缺层的在路书里写了原因
- [ ] 不是第一次来时，每天最多 1 个地标
- [ ] 给结论前列过"筛掉了什么、为什么"
- [ ] 酒店已回写，换酒店那天的行李已安排
- [ ] CHANGELOG 已更新，受影响清单已交给 builder

## 参考
- `references/itinerary_format.md`：itinerary.json 的字段说明（网页、地图、插画都读它）。
- `references/day_logic.md`：片区划分、日落、季节、首尾日的排法。
- `assets/roadbook.template.md`：路书模板。
- `assets/blank_trip/`：`trip init` 用的空白文件。
- `schemas/itinerary.schema.json`：itinerary.json 的格式定义，`trip validate` 按它检查。
