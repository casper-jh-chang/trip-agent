# 优化路线图（Roadmap）

两条输入，合并去重后按里程碑排期：

| 输入 | 时间 | 结论 | 详细文档 |
|---|---|---|---|
| **TripStar 对照**：用 [TripStar](https://github.com/1sdv/TripStar) 生成同一份厦门行程并读它的代码 | 2026-12-01 | 我们赢在攻略质量（调研、核实、片区路线、网页），它赢在工程化（测试、类型约束、体检、部署、产品形态） | 本文第二部分"不学的" |
| **济南测试**：DeepSeek harness 真实跑完济南 4 天行程 | 2026-12-01 | 问题集中在候选池怎么筛（替用户做判断）、静默数据错误、手机端网页、构建返工 | `OPTIMIZATION-jinan-2026.md`（42 项）、`CHANGES-2026-12.md`（施工单） |

编号说明：`#n` = `OPTIMIZATION-jinan-2026.md` 的问题号；`T1–T14` = CHANGES 的代码项；`R-*` = 规则号。
状态：`[ ]` 待做　`[~]` 进行中　`[x]` 完成。每个里程碑开工前再确认一次；每批一个独立 commit。

---

## 第一部分：里程碑

### M1 · 测试底座（先于一切代码改动）
- [x] `tests/`（pytest，完全离线）；每个测试开头写明"防的是哪次真实踩坑"（学 TripStar）
- [x] 回归样本：厦门黄金样例 + 济南真实数据（`tests/fixtures/jinan-2026/`，只带 JSON、路书和投影元数据，按用户决定原样放入）
- [x] `pyproject.toml`：`trip` 可 `pip install` 后作为命令使用
- [x] GitHub Actions：`pytest` + `trip validate` + `trip compare`
- [x] `bin/trip` 自动使用同目录 `.venv`（#33）

### M2 · P0 数据层：schema + 规则 + 校验
- [x] schema（CHANGES 第 3 节，另加两个可选字段）
  - preferences：`visit{first_time, seen[], repeat_ok}`、`photo_need`、`exclude_kind[]`
  - research：`local_specialty`、`chain`、`tier`、`hype`、`crowd`，另加 `slot{day, meal}`、`score_breakdown`
  - hotels.shortlist：`district`、`scheme`、`commute_to`、`price_date`
  - itinerary pin：可选 `kind`（缺省按 `hl[]` 认地标）
- [x] `docs/RULES.md`：R-P6、R-P7、R-P8、R-D11、R-D12、R-D13（本地特色信号制）、R-D14（网红加减分表）、R-H4
- [x] `trip validate` 新增警告（T10–T14 + 需求 A/B/D/E/F，对应 #1–#8、#13–#17）
- [ ] TripStar 的教训：价格、预算改成数字并校验加总；门票等事实无来源时警告（M2 未做，和 M6 结构化预算一起做）

### M3 · P0 技能文档
- [x] intake：首次到访、去过哪些、是否重复、出片需求（#1、#2）
- [x] planner：三层候选 core / near / far、非首次地标配额、缺层显式说明（#4、#5）
- [x] research：本地特色信号、网红加减分表、一票否决、筛选清单与 `score_breakdown`（#6–#8、#13、#14、#41），新增 `references/scoring.md`
- [x] hotel：≥2 片区、位置优先 / 舒适优先两套方案、桌面版查价并截图（#15–#17）
- [x] art：`style_prompt.txt` 首句改"城市旅行路书用"，等轴测 / 透明底 / 无倒影提到首句（#39）
- [x] TESTING.md 加 CHANGES 第 7 节用例

### M3.5 · 搜索标准（项目核心原则，2026-12-02 用户提出）
> 把用户的需求清楚地翻译成搜索时的评价标准。示例：`docs/design/criteria-example/`。
- [x] `schemas/criteria.schema.json`；每条标准写来源：用户说的（P/U）、默认规则（D）、agent 的提议（A，单独列出待确认）
- [x] `trip criteria draft / render / confirm`：从偏好生成草稿（只生成用户需要的品类）、生成确认页、有未答问题时拒绝确认
- [x] `trip validate` 新规则 R-P9：没有或未确认标准、`seed` 没进候选、排除理由用了"我不会用的标准"、来源编号对不上
- [x] 新 skill `trip-criteria`；流程改为 intake → criteria → v1；问卷标进度、追问跟着回答走
- [ ] 偏好问卷在开搜前问到用户的关键原话（济南示例里有 8 条是中途纠正才得到的），靠下一次真实测试检验
- [ ] 后续：说清楚"我的提议"为什么要单列（用户说可以后续再优化）
- [ ] 后续：**降低"搜索标准"这一步的使用门槛**（2026-12-02 用户担心）。对普通用户来说，开搜前要读、要理解一整页标准，会提高使用门槛。以后要找更好的办法，候选方向：
  - 默认只给用户看要回答的几个问题，以及 agent 替他做的决定，完整标准页折叠起来，想看再点开；
  - 把确认融进偏好问卷的最后一轮，不单独多出一步；
  - 用大白话的一两句话概括每类标准（"饭店：优先本地老店，连锁只当备选"），不展示字段和来源编号；
  - 用户没有异议时默认接受，搜索过程中遇到标准没覆盖的情况再问

### M4 · P1 静默错误 + 搜索流程
- [x] **T1** 抓取前断言图钉都在 `fetch_bbox` 内，越界报错列图钉号（#18 / R-D15）——**最先做**
- [x] **T3** 地理编码须在城市范围内且距其他图钉 <50 公里，否则拒收（#19 / R-D16）
- [x] **T5** 排除词按词边界 + place/district；孤立图钉（>30 公里）警告（#3、#19）
- [x] 需求 C：≥3 组同义词、点点同对话追问、合集帖看图、查询不写审美排除（#9–#12）
- [x] 事实双源或"待核实"（#22）；`crop_params` / `frame_ll` 不改相机写进文档（#25）；模板改动按公共资产变更提交（#27 / R-C6）；证据截图存 `sources/`（#42）

### M5 · P2 网页与提速（从原模板重新设计，不沿用测试副本的改法）
- [x] **T7** 竖屏按当天图钉包围盒取景（#23）；**T8** 窄屏弹卡自适应 + 遮挡连续扣分（#24）；采样点为空时实时采样（#26）。检查标准不放宽
- [ ] 后续优化：窄屏桌面布局下，弹卡在地图上放不下时浮到右侧行程卡上（R-V15，2026-12-02 用户同意先这样做）。这是临时取舍，以后找更好的方案，比如窄屏时把行程卡收成可折叠的侧栏、弹卡改成固定在地图底部的信息条，或者调整取景给弹卡留出空间
- [x] QA：自动起停 http 服务（#28 / T6）、失败输出图钉号和坐标（#29）、`--only`（#30）、报告带运行时间、写在 `trips/<slug>/qa/report.md`（#31）
- [x] **`trip doctor`**：解释器、依赖、缓存目录、Playwright、浏览器方案、OSM 连通、出图 Key，逐项 PASS/WARN/FAIL（#32–#36，合并 TripStar 的 check-credentials 思路；缺配置时停下、不编造，R-D3）
- [ ] 提速：抓取缓存命中、`trip build --days`、`trip map check`、`trip web --watch`（#37）

### M6 · 产品补位（来自 TripStar 对照）
- [ ] **天气规则**：出发前 7 天内用预报；更远用历史同期均值并标注（TripStar 给 24 天后写了连续 5 天"晴、25°"）
- [ ] **结构化预算**：数字 + 类别 + 来源，总结页自动生成明细
- [ ] **配图规则**：禁止拿搜索结果首图当配图（肖像权、版权）
- [ ] **Docker 镜像**（可选安装方式，保留 pip）：只放确定性步骤（map、web、bundle、art post/qc、validate、qa、compare），调研和选酒店不进容器；多架构（amd64 + arm64）推 ghcr.io；教程加一页
- [ ] **仓库门面**：`.env.example`、CONTRIBUTING、PR 模板、CHANGELOG、README 加 mermaid 流程图、英文 README

### P3 · 记录，暂不排期
- [ ] T2 绕行告警（#21）、T4 高德 / 百度地理编码（#20）
- [ ] 插画：照搬母版的判断（#38 / R-A5）、`trip art grab`（#40）
- [ ] 从用户纠正里调权重（`OPTIMIZATION-jinan-2026.md` 13.3）
- [ ] 英文路书、多城市行程、网页里追问 AI、Web 产品形态（异步任务 + 进度 + 历史 + 编辑导出，调研仍在用户本地浏览器）、跨行程偏好记忆

### 待测
- [ ] DeepSeek harness 济南测试已完成（2026-12-01），结论见上；M1 完成后用 `trip compare` 和测试自动对照黄金样例

---

## 第二部分：明确不学的（TripStar）
- 用逆向出来的小红书签名脚本加 Cookie 直接抓接口：违反平台条款、容易失效，和 R-D1 冲突
- 一次性让 LLM 生成整份行程的大 JSON，再靠修复代码兜底
- 直接用搜索结果的第一张图做景点配图
- 把"每天 2–3 个景点、一天三顿"写死在模板里
