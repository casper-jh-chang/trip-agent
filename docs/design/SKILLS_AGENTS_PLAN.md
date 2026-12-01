# trip-agent · Skills 与 Agents 设计方案

> **注意**：这是实施前写的设计文档，保留作为记录。实施时目录结构做了调整：`browser/` 合并成 `skills/trip-browser/`，`cli/` 和 `scripts/` 合并成 `bin/`，`adapters/` 拆成 `docs/harness/` 和带 frontmatter 的 `agents/`，`legacy/` 已删除（旧脚本保留在 git 历史里）。以仓库根目录的 README 和 AGENTS.md 为准。


> 配套文档：`docs/PLAN.md`（全过程复盘 + 硬性规则）。本文回答四件事：
> - 中心主旨：怎样做到"不管用户用什么 agent 都能复现"；
> - 分几个 skill、几个 agent（角色）；
> - 每个 skill 怎么写；
> - 浏览器怎么选，以及它们之间怎么协作。

## ★ 中心主旨：与 agent 无关（agent-agnostic）

开源到 GitHub 之后，用户无论用 Claude Code、Codex、Cursor、Gemini CLI、Cline、OpenCode 还是其他能读文件、跑命令的 agent，都要能做出和厦门这次一样的效果。所有设计都服从这一条。

**落到设计上的 7 条约束**：
1. **能力写在 Markdown 里，不写在某个 agent 的私有功能里**：每个 skill 是纯 Markdown 说明书（`SKILL.md`，采用开放的 Agent Skills 格式：frontmatter 里放 name 和 description）加普通脚本。任何 agent 读得懂说明书、跑得了命令就能用。
2. **确定性的工作交给脚本，不交给模型**：地图渲染、路线计算、网页注入、单文件打包、图片后处理、验收检查都做成命令行工具（Python 或 Node，统一入口 `trip <命令>`），输入输出都是文件。同一份 `itinerary.json` 不管哪个 agent 来跑，产出都一样。只有调研判断、行程编排、文案这类判断性工作才交给模型。
3. **状态全部落盘**：阶段进度、版本、待确认项都写在 `trips/<slug>/state.json`，不依赖某个 agent 的会话记忆。换一个 agent 或换一个会话，读 state 就能接着做。
4. **不依赖任何 agent 的专有工具**：核心流程不用 Claude 的 artifact、可视化组件、选项卡片、子 agent，也不用 Codex 的专有功能；和用户确认就用普通对话。专有功能只放进适配层，作为"有就更好"的增强。
5. **"多 agent"是可选的**：4 个 agent 定义的是角色，不是硬性的子进程。
   - 支持子 agent 的工具（如 Claude Code）可以并行跑调研和选酒店；
   - 只有单个 agent 的工具，就由同一个 agent 按状态机依次扮演每个角色。
   - 两种跑法产出必须一致。
6. **外部能力都做成可替换的后端，并给出降级路线**：
   - 浏览器：ego-lite、computer use、内置浏览器或 Playwright，见第 4 节；
   - 出图：api、browser、manual、svg，见 2.6 节；
   - 部署：Netlify 的 CLI 或 Drop。
   
   每种后端都写清前提和降级路线，缺了哪一项都还能跑完，只是需要人工介入的环节变多。
7. **每个 agent 都有入口文件**：根目录放 `AGENTS.md`（Codex、Cursor、Gemini CLI 等通用的约定入口），再放 `CLAUDE.md`、`.cursor/rules/`、`GEMINI.md` 等薄适配文件，内容都只是指向 `AGENTS.md`，不复制规则。另外提供 `scripts/install_skills.sh`，把 skills 链接到各 agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`）。

**验收标准**：同一个示例行程，至少用两种不同的 agent（例如 Claude Code 和 Codex）各跑一遍：
- 构建产物（地图、网页、单文件）要逐字节一致或通过同一套 QA；
- 判断性产物（路书和店铺选择）要满足同一份检查清单。

## 0. 总览：9 个 skills + 4 个 agent 角色

### Skills（"怎么做"的说明书，可被任何 agent 加载）
| # | Skill | 一句话 | 主要产出 |
|---|---|---|---|
| 1 | `trip-intake` | 问清偏好，并持续记录变更 | `preferences.json` |
| 2 | `trip-research` | 用已登录浏览器在国内平台调研、筛营销、交叉核实 | `research.json` |
| 3 | `trip-hotel` | 选酒店：格局 → 初筛 → 综合 → 确认 | `hotels.json` |
| 4 | `trip-planner` | 生成和迭代路书（v1/v2/v3/修订），并做全产物同步 | `itinerary.vN.json`、`roadbook.vN.md`、`CHANGELOG.md` |
| 5 | `trip-map` | maptoposter 渲染、补海、geocode、真实路线 | `site/map/*` |
| 6 | `trip-art` | 景点模型图的生成规格和后处理 | `site/art/*.webp` |
| 7 | `trip-web` | 把数据注入翻页地图网页模板，出单文件版 | `site/index.html`、`dist/*.html` |
| 8 | `trip-qa` | 浏览器自动验收（多尺寸、交互、数据一致性） | `qa/report.md` |
| 9 | `trip-deploy` | 打包并部署到 Netlify，做线上冒烟测试 | 公开 URL |

### Agents（"谁来做"的角色定义；支持子 agent 的工具按角色拆开跑，不支持的就由一个 agent 依次扮演）
| Agent | 角色 | 加载的 skills | 为什么单独成 agent |
|---|---|---|---|
| `trip-orchestrator` | 主 agent，直接面对用户；管阶段、确认点、变更传播 | intake、planner、deploy（以及所有 skill 的检查清单） | 需要和用户对话、做决策、持有全局状态 |
| `trip-researcher` | 调研子 agent，可按平台或片区并行起多个 | research | 浏览量大、上下文消耗大，隔离后只把结论交回 |
| `trip-hotel-scout` | 选酒店子 agent | hotel（共用 research 的浏览器规则） | 可与调研并行；产出结构化的候选清单 |
| `trip-builder` | 构建子 agent：地图、插画、网页、验收 | map、art、web、qa | 重计算、迭代多，和对话无关 |

**划分原则**：
- skill 按"可独立复用的一种能力"切；agent 按"上下文和权限边界"切。
- 凡是需要和用户确认的步骤（偏好、酒店方向、版本确认、部署公开），都留在 orchestrator；子 agent 只返回结构化结果和待确认的问题，不直接问用户。

---

## 1. 仓库与工作区约定

```
trip-agent/
  skills/<name>/SKILL.md            # 入口：触发描述 + 流程 + 规则 + 检查清单
  skills/<name>/references/*.md     # 长规则、平台操作细节、示例（按需加载）
  skills/<name>/scripts/*           # 可执行脚本（Python / Node），都能脱离任何 agent 单独运行
  skills/<name>/assets/*            # 模板、主题、prompt 等静态资源
  agents/*.md                       # 4 个角色定义（纯 Markdown：职责、输入输出、确认点）
  cli/trip                          # 统一命令入口：trip map | web | bundle | art-post | qa | deploy | state
  browser/                          # 浏览器适配层：procedures/（与工具无关的操作步骤）+ adapters/ego-lite、computer-use、builtin-playwright
  adapters/                         # 各 agent 的薄适配：claude-code/、codex/、cursor/、gemini/（子 agent 定义、安装说明）
  AGENTS.md  CLAUDE.md  GEMINI.md   # 入口文件，后两者只指向 AGENTS.md
  scripts/install_skills.sh         # 把 skills 链接到各 agent 的 skills 目录
  schemas/*.schema.json             # 数据契约，供各 skill 校验输入输出
  docs/RULES.md                     # 全局硬性规则（PLAN.md 的 B 节），所有 skill 都引用
  examples/xiamen-2026/             # 黄金样例：preferences、itinerary、md、网页
  trips/<slug>/                     # 运行时工作区（gitignore），每次旅行一个目录
```

**单次旅行的工作区** `trips/<slug>/`：
```
preferences.json  research.json  hotels.json
itinerary.v1.json  itinerary.v2.json  itinerary.v3.json  itinerary.json -> 当前版本
roadbook.v1.md  ...  roadbook.md -> 当前版本   CHANGELOG.md
site/{index.html,map/,art/}   dist/<slug>.html（单文件）   qa/report.md
sources/（原始截图和快照摘录，便于追溯）
```

**SKILL.md 统一骨架**（每个 skill 都按这个写；不能出现某个 agent 专有的工具名，涉及浏览器的步骤写成"打开、读取、点击"这类与工具无关的动作，再链接到 `browser/procedures/`）：
```markdown
---
name: trip-xxx
description: <什么时候用：触发场景 + 不该用的场景>
---
# 目的        一段话
# 输入 / 输出  读哪些文件、写哪些文件（对应 schemas）
# 流程        编号步骤，每步写清楚"做什么、用什么工具、停在哪里等确认"
# 规则        本 skill 的硬性规则（引用 docs/RULES.md 对应条目编号）
# 常见坑      这次实战踩过的坑和用户纠正过的点（逐条）
# 检查清单    完成前必须逐项打勾，可被 trip-qa 自动执行的标注 [auto]
# 参考        references/ 下的文件，说明何时读
```

---

## 2. 每个 Skill 的写法

### 2.1 `trip-intake`
- **description**：开始规划一次新旅行，或用户提出新的偏好、限制、"不喜欢/不去"时使用。
- **输入**：用户对话。**输出**：`preferences.json`（schema 见 PLAN.md C2），以及其中的 `assumptions[]`。
- **流程**：
  1. 第一轮只问 5 个硬信息：目的地、日期、出发地、同行人、交通是否已定（航班或车次、机场或车站）。
  2. 第二轮用选项问风格：自然或城市、文艺、美食、拍照、户外、staycation、节奏紧凑或松弛。
  3. 第三轮问作息和餐饮酒吧：起床时间、最早出门、午休、收工时间、口味和忌口、排队、咖啡、酒吧类型和装修偏好。
  4. 第四轮问住宿：指定酒店、会员品牌和等级、住宿类型、必备设施、能否换酒店、每晚预算。
  5. 第五轮问限制和交付：步行量、台阶、怕冷怕晒、晕船、必去、不去、固定日程（工作或网课时间块）、要不要网页、离线、公开；要网页的话，再问景点模型图怎么生成（有没有图像 API key、有没有 ChatGPT 账号、想不想自己挑图），写进 `art.backend`。
  6. 检测冲突（例如低预算 + 五星海景、紧凑节奏 + 晚起），当场列出冲突让用户取舍。
  7. 写 `preferences.json`；未答项填默认值，记进 `assumptions[]`。
- **规则**：
  - 每轮问题不超过 4 个，尽量给选项；
  - 不把没说过的偏好当成硬约束；
  - 时区必问（用于换算抢票和预约时间）。
- **常见坑**：
  - 固定日程会变（这次网课后来取消了），必须可修改并触发下游重排；
  - "不喜欢 X"要写进 `exclude[]`，之后永不再推荐。
- **检查清单**：
  - 硬信息齐全；
  - 冲突已解决；
  - `exclude[]` 和 `fixed_blocks[]` 已结构化；
  - schema 校验通过 [auto]。
- **资产**：`references/questionnaire.md`（完整题库和默认值）、`assets/preferences.example.json`（厦门反推样例）。

### 2.2 `trip-research`
- **description**：需要为景点、餐厅、酒吧收集口碑、核实营业状态、识别营销帖时使用。必须使用带用户登录态的浏览器（第 4 节三种方案任选，推荐 Ego Lite）。
- **输入**：`preferences.json`，待调研清单（来自 v1 或候选池）。**输出**：`research.json`（每个地点的证据、点评数据、结论和理由），以及 `sources/` 摘录。
- **流程**：
  1. 按信息类型分配平台：
     - 口碑和真实推荐：小红书（帖子 + 评论区）；
     - 初筛：点点 AI 搜索；
     - 营业状态、评分、人均、营业时间、标签：大众点评；
     - 交通、机场、开放规则：官方渠道和携程；
     - 抖音只看现场视频，不查事实。
  2. 小红书：看近 12 个月的 3–5 篇帖子，必须读评论区，记下赞、评数和发帖时间。
  3. 点点：**每次提问先点"新对话"**；它给出的地址一律不信，名单只作线索。
  4. 回大众点评逐家核实：在营业、评分、评价数、人均、营业时间、标签、精选评价 1–2 条（引用不超过 15 字）。
  5. 判定：两个来源都通过才"入选"，否则记为"排除"并写原因（营销、翻车、歇业、宰客、太远）。
  6. 选店偏好：本地人、居民区、地道；避开宰客和"好看不好吃"的店；酒吧另外看装修和味道。
- **规则**：
  - 不输入密码，不点赞、评论、关注、发帖；遇到登录墙或验证码就 handOff 给用户，等用户回复"继续"再恢复同一个 task space；
  - 所有数据带来源链接和查询日期，不编造；
  - 限速浏览。
- **常见坑**：
  - 点点提问误发到用户主对话（必须开新对话）；
  - 点点地址错误；
  - 旧攻略的店可能已搬迁或歇业；
  - 店家自发的高赞帖权重要调低。
- **检查清单**：
  - 每个入选项都有 ≥1 条小红书证据和点评数据；
  - 每个排除项都有原因；
  - 引用不超过 15 字；
  - 没有无来源的数字 [auto，检查字段]。
- **操作步骤**（与浏览器工具无关，放在 `browser/procedures/`，每个都写明"打开什么页面、读哪些信息、在哪一步停下交给用户"）：`xhs_search.md`、`xhs_read_post.md`、`diandian_ask.md`（第一步就是"新对话"）、`dianping_verify.md`、`ctrip_hotel.md`、`login_handoff.md`。
- **加速脚本**（可选）：用 ego-lite 时有现成脚本 `browser/adapters/ego-lite/*.mjs`，可以一条命令完成一类操作；用其他浏览器方案时，agent 按 procedure 手动操作即可，产出格式不变（同一份 research.json schema）。
- **参考**：`references/marketing_signals.md`、`references/platform_roles.md`、`references/citation_format.md`。

### 2.3 `trip-hotel`
- **description**：需要确定住宿时使用。用户有指定酒店、有会员品牌、或完全没有候选，三种情况都覆盖。
- **输入**：`preferences.json`（lodging、budget、季节）、当前行程的每日片区。**输出**：`hotels.json`（格局表、候选、决定）。
- **流程**：
  1. **分支**：
     - 有指定酒店：直接跳到第 4 步核实；
     - 有会员品牌：先列出该品牌在目的地的门店，再加 1–2 家非品牌对照；
     - 否则走完整漏斗。
  2. **格局**（携程为主）：按类型（国际高端、精品设计、中端连锁、民宿）× 片区 × 价位区间汇总；用小红书补充各片区的住宿口碑（吵不吵、打车难不难、周边吃饭方不方便）。结合每日片区，判断住一处还是分段换酒店。**停下来让用户选方向。**
  3. **初筛到 5–8 家**：看携程评分、评价数、近 3–6 个月的差评集中点，以及小红书住客问题（装修味、隔音、水压、早餐、空调制热、泳池水温）。
  4. **综合到 2–3 家**：比较价格（标注查询日期）、通勤（标"估算"）、设施匹配、会员权益（升房、早餐、延迟退房）、季节适配。每家写"适合你的理由"和"要注意的问题"，给出推荐方案。**停下来让用户确认。**
  5. **回写**：在 `hotels.json.decision` 里写每晚住哪家；输出给 planner 的"订房备注"和"入住检查"；换酒店当天安排早上先送行李。
- **规则**：
  - 携程是主数据源，所有价格和评分带查询日期；
  - 不替用户下单或付款；
  - 订房只给备注建议。
- **常见坑**：
  - 订票平台显示的机场或酒店信息可能滞后，不能当作唯一证据；
  - 冬季要看制热和室内泳池。
- **检查清单**：
  - 三个分支都能走通；
  - 每个候选都有评分、价格和日期、问题、通勤估算；
  - 决定已回写给 planner。
- **参考**：`references/ctrip_howto.md`、`references/loyalty_programs.md`（各品牌权益要点）、`references/season_factors.md`。

### 2.4 `trip-planner`
- **description**：生成或修订路书时使用。路书按 v1 骨架、v2 调研版、v3 定稿迭代；之后用户提出的任何改动也都由这个 skill 处理并同步全部产物。
- **输入**：`preferences.json`、`research.json`、`hotels.json`。**输出**：`itinerary.vN.json`（schema 见 PLAN.md C2）、`roadbook.vN.md`、`CHANGELOG.md`、给 builder 的"受影响清单"。
- **流程**：
  1. **v1**：
     - 每天一个片区；首尾两天按到达和离开时间、机场或车站位置排；
     - 作息按 wake_time 和 night_end 排；
     - 标出日落时间和占位提前量、季节注意事项；
     - 未核实项标"待核实"。
  2. **v2**：把 v1 的地点交给 researcher，并入结论，标出要替换的点。
  3. **v3**：执行替换；接入酒店；按酒店位置重排每天的出发和返回；写出发前必办（换算到用户时区）、雨天备选、避雷、来源。
  4. **修订**：
     - 解析用户改动，先更新 `preferences.json`（例如 exclude、fixed_blocks），再改行程；
     - 生成新版本，写 CHANGELOG；
     - 输出"受影响清单"：哪几天的取景、路线、模型、md、单文件、部署需要重跑。
  5. **md 版式**：
     - 总览表、出发前必办、住宿、每日（时间表 + 吃 + 喝 + 提醒）、雨天、天气与行李、避雷、来源；
     - 店名后写"评分 · 评价数 · 人均"；
     - 交付版不带修订记录和备选堆叠。
- **规则**：
  - 每个时间窗只给一家主选；
  - 不确定的事实宁可不写（年份、日落方向、门票）；
  - 车程标"估算"；
  - 交付前 md、网页数据、单文件三者一致。
- **常见坑**：
  - 改一个地点，要同步地图取景、via 路线、模型清单（这次铁路公园和湿地公园就是例子）；
  - 删掉网课这类块后，原来的时间块要重新利用。
- **检查清单**：
  - `exclude[]` 里的地点一个都没出现 [auto]；
  - 每个 pin 都有坐标和 pininfo [auto]；
  - 每天的路线顺序和时间表一致 [auto]；
  - CHANGELOG 已更新。
- **资产**：`assets/roadbook.template.md`、`references/day_logic.md`（片区、日落、季节、首尾日规则）。

### 2.5 `trip-map`
- **description**：为行程生成地图底图、每日裁切图、矢量路网和真实路线时使用。
- **输入**：`itinerary.json`（pins、via、ferry、每日片区）、主题名。**输出**：
  - `site/map/overview.webp`
  - `site/map/day{n}.webp`
  - `site/map/day{n}.vec.json`
  - `meta.json`（frames、crops、投影）
- **流程**：
  1. 根据所有 pin 的外包框加边距，自动算出整体 bbox 和每日取景 frame（替代这次手写的 FR）；跨度过大的天用更紧的边距和更高的像素宽（替代这次的 KPX）。
  2. 抓取 OSM 数据：OSMnx 设 `network_type=all`、`retain_all=True`，请求超时设 300。
  3. 补海：OSM coastline 做 polygonize，按"陆地在左"规则区分陆地和海。
  4. 用 maptoposter 主题渲染概览图和每日裁切图；文字不加任何描边或光晕。
  5. 路线：步行图，去掉 motorway 和 trunk，转为无向图；每个 pin 投影到最近的道路边；按顺序求最短路；支持 via（途经 pin）和 ferry（点线）；输出绕行系数。
  6. 矢量层：按当天裁切范围剪裁道路、水系、绿地并简化，供放大后显示。
- **规则**：
  - pin 坐标必须来自 geocode（Nominatim，或带来源的人工校正），不能估；
  - 主题色统一写入 `theme.json`，供 web 使用。
- **常见坑**：
  - maptoposter 不画海；
  - `retain_all=False` 会丢掉海岛的路；
  - 景点离路网太远会出现直线（解决办法是投影到边）；
  - 某些天的点贴近地图边缘时，web 需要允许越界（见 web 部分）。
- **检查清单**：
  - 绕行系数在 1.0–3.5 之间，异常的列出来；
  - 每段路线的首尾点和 pin 坐标一致 [auto]；
  - 渡轮段标记正确。
- **脚本**：
  - `scripts/fetch_osm.py`（来自 legacy `mtp_fetch.py`）
  - `scripts/render.py`（来自 `mtp_render.py`，参数化 bbox 和 frame）
  - `scripts/routes_vec.py`（来自 `mtp_vec.py`）
  - `scripts/geocode.py`
  - `scripts/frames.py`（新写，自动取景）

### 2.6 `trip-art`
- **description**：需要为标志性景点准备模型插画时使用（餐厅、酒吧、码头、酒店不做）。
- **背景问题**：这次 14 张模型图是用户手动在 ChatGPT（Codex）里生成、再交给我的，这是流程里唯一没被自动化的环节。用户实际的做法已经很成熟（素材在 `用户本地的 Codex 输出目录（已迁移到 `skills/trip-art/assets/` 和 `references/examples/`）`），skill 直接把这套做法固化下来：
  1. **风格母版探索**：拿一个地标（演武大桥观景平台）先试了 6 版风格（单色、陶土、黄色、低饱和黄、半透明、等轴测），选定 v6 等轴测作为"系列画风母版"图。
  2. **统一画风提示词**（`统一画风提示词.txt`）：固定投影、底板、平涂分面、线宽、色板、透明背景和禁止项，每张图都原样带上。
  3. **每张图的"本张地点与画面要点"**：写核心主体、材料色值、必须出现的元素、禁止被画成什么（如"禁止变成高塔"）、远景只能放在底板后缘。
  4. **生成时附上母版图**，并说明"附件仅是画风母版，不复制附件主体"。
  5. **manifest.json**：每张图记录 day、name、image、prompt 文件、scene、宽高、has_alpha、top_margin_max_alpha（顶边透明度，用于检查有没有背景杂色）；`style_reference` 记录母版文件名。
  6. **审核图库 index.html**：三列网格，可以切换白底、地图青灰底、浅灰底三种预览背景，专门用来查光晕和杂色。

  下面的设计把这套做法变成可插拔的生成后端：agent 能自己出图，也保留手动这条路。
- **输入**：`itinerary.json` 里的 `hl[]`（景点清单）、`theme.json`、`preferences.json` 里的 `art.backend` 设置。**输出**：
  - `site/art/<k>.webp`
  - `art/manifest.json`（每张图的来源、后端、模型、prompt、参考图、生成日期、审核状态）
  - `art/review.html`（审核图库）
- **四种生成后端**（按优先级自动选，用户也可以在 intake 时指定）：

  | 后端 | 怎么做 | 需要用户提供 | 适用 |
  |---|---|---|---|
  | `api` | 调用图像生成 API（例如 OpenAI 的 gpt-image-1，它支持透明背景、直接输出 PNG 或 WebP）；`scripts/gen_api.py` 批量生成 | 自己的 API key，存在本地环境变量或不进 git 的 `.env` 里，绝不写进仓库 | 默认推荐：能全自动、可批量、可复现 |
  | `browser` | 用第 4 节任一浏览器方案（推荐 Ego Lite）操作用户已登录的 ChatGPT 网页：开新对话 → 粘贴 prompt（和参考图）→ 等出图 → 下载 | 已登录的 ChatGPT 账号（遇到登录或验证就交给用户） | 没有 API key、但有 ChatGPT 会员的用户；和调研一样走"真人浏览器"路线 |
  | `manual` | 输出 `art/prompts.md` 和命名规则（`NN_DayX_景点名.png`），用户自己生成后放进 `art/inbox/`，skill 按文件名自动对应 | 用户手动操作 | 想自己挑图的用户；也就是这次的做法 |
  | `svg` | 用 legacy 的 SVG 等轴测程序画（iso.py、scenes.py） | 无 | 兜底：离线或没有任何图像模型时 |

- **流程**：
  1. **列清单**：从 `hl[]` 只挑地标和景点（餐厅、酒吧、码头、酒店不做）。每个景点写清画面要点（标志性建筑、颜色、周边环境），并附 1–2 张开放授权的参考照片（Wikimedia 等），用来提示建筑特征。
  2. **风格母版探索**（新目的地或新主题才需要；同一主题可以直接复用已有母版）：选一个最有代表性的地标，按 `assets/style_master.template.txt`（来自 `map-landmark-isometric-master-prompt.txt`，占位符：地点、主体范围、关键识别特征 2–3 项）生成 3–6 个风格变体，放进审核图库让用户选一张作为母版，记到 `manifest.style_reference`。
  3. **拼 prompt**：每张图的 prompt = 统一画风提示词 + "【本张地点与画面要点】"。
     - **统一画风提示词**：模板 `assets/style_prompt.txt`，来自用户的 `统一画风提示词.txt`，色值从 `theme.json` 注入。实际用的规格以这份为准：
       - 正交等轴测，两条地面轴约 ±30°，四边约 10% 安全留白；
       - 薄底板，顶面 #E4ECEA、侧面 #3B4245；
       - 平涂，光从左上来，左下正面约原色的 87%，右下侧面约 74%，不画任何投影；
       - 线条 #2E4A4A、约 1.1px；
       - 材料色板固定，铜色只做极少量点缀；
       - 水面和草地无纹理；底板外是真实透明，不画光晕或雾；
       - 禁止人物、汽车、文字、招牌、水印、定位针、边框。
     - **画面要点**：由 skill 从 research 里的景点信息自动起草，按 `references/scene_writing.md` 的写法：核心主体和材料色值、必须出现的元素、禁止被画成什么、远景处理。起草后交给用户看一眼再生成。
     - **附件**：每次都附上画风母版图；有开放授权的实景照片时，同时附上作为"地点形态参考"，并在 prompt 里分清两张图的用途：实景只定义地点形态，母版只定义画风。
  4. **批量生成**：剩下的景点按清单依次生成。每张可以出 2 个备选，失败或明显跑偏的自动重试 1 次。
  5. **自动筛查**（不合格的自动重生成，或标记给用户）：
     - 必须带 alpha 通道（has_alpha）；顶边一行的最大不透明度（top_margin_max_alpha）应接近 0，也就是四周没有背景杂色；
     - 放在页面浅色底上不能有暗色光晕（采样边缘像素检查）；
     - 构图比例接近 3:2，主体完整没有被裁掉；
     - 必须有底板（检查底部的深灰区域）。
  6. **用户审核**：生成审核图库 `art/review.html`，沿用用户 index.html 的样式（三列网格，可切换白底、地图青灰底、浅灰底），每个景点并排放备选图，标出自动筛查结果，并链接到它的 prompt 文件。用户选定或要求重画某张（可以附一句修改意见），确认后才进入网页。
  7. **后处理**：按 alpha 裁边、留 12px 边距，转成 960px 宽、质量 84 的 WebP，放进 `site/art/<k>.webp`。
  8. **写来源**：`manifest.json` 记录每张图的后端、模型、prompt 和日期。网页的"插画来源"一栏按 manifest 自动生成，如实写出用的是哪个模型（例如"由 ChatGPT 图像生成"或"由 gpt-image-1 生成"）。
- **规则**：
  - API key 只从本地环境读取，不写进仓库、日志或 manifest；
  - `browser` 后端只操作用户自己的账号，不绕过登录或验证；每次都开新对话，避免污染用户已有的聊天；
  - 生成次数和费用要在开跑前告诉用户（`api` 按张计费）；
  - 只把用户审核通过的图放进站点；
  - 改了行程（新增或换掉景点）时，只补生成新增的那几张，已通过的图不动。
- **常见坑**：
  - 透明区域的像素虽然 alpha 为 0，但 RGB 是深色的，有些查看器会把它显示成一圈黑雾。所以必须在页面实际的浅色底上检查，后处理时把透明像素的 RGB 也清掉；
  - 画面要点要写"禁止被画成什么"，否则模型会把寺庙画成通用宝塔、把双子塔放到画面正中；
  - 不同批次的图风格会漂移，所以要用确认过的样张做风格参考；
  - 图像模型会画错建筑细节，参考照片和"画面要点"要写具体。
- **检查清单**：
  - 每个 `hl.k` 都有审核通过的 webp [auto]；
  - 透明背景在浅色底上没有暗色光晕 [auto]；
  - `manifest.json` 每张图都有后端、模型、prompt 和日期 [auto]；
  - 网页来源说明与 manifest 一致 [auto]。
- **文件命名**（沿用用户的做法）：`art/Day-N/NN-slug.png`，同目录放 `NN-slug-prompt.txt`；manifest 字段也沿用用户的 manifest.json，另外新增 backend、model、date、status。
- **资产**：
  - 风格和 prompt（直接从用户的 Codex 素材迁移）：
    - `assets/style_prompt.txt`（统一画风提示词）
    - `assets/style_master.template.txt`（风格母版模板）
    - `assets/style_master/yanwu-v6-isometric.png`（这次选定的母版）
    - `references/scene_writing.md`（用 15 条画面要点作范例）
    - `references/style_exploration.md`（v1–v6 风格探索的对比和选择理由）
  - 生成后端：`scripts/gen_api.py`、`browser/procedures/chatgpt_image.md`（与工具无关的出图步骤）+ `browser/adapters/ego-lite/chatgpt_image.mjs`（可选加速脚本）、`scripts/ingest_manual.py`（按文件名对应手动放入的图）、`scripts/svg_fallback/`
  - 筛查与审核：`scripts/qc.py`（自动筛查）、`scripts/postprocess.py`、`scripts/review_gallery.py`

### 2.7 `trip-web`
- **description**：把行程数据做成翻页式地图网页，并输出单文件版时使用。
- **输入**：`itinerary.json`、`theme.json`、`meta.json`、`site/map/*`、`site/art/*`。**输出**：`site/index.html`、`dist/<slug>.html`（所有资源 base64 内联）。
- **流程**：
  1. 用模板 `assets/page.tpl.html`（来自 legacy `page2.tpl.html`）注入 DATA（来自 `gen_page2.py`，改成读 json）。
  2. 主题色和派生色：
     - 高亮色取主题强调色、同色相提亮（例如 #B87333 → #DE9A5E）；
     - 玻璃面板底色不透明度 0.2、模糊 10px；
     - 字号固定 4 级。
  3. 单文件打包：`scripts/bundle.py`。
- **模板必须保留的行为**（逐条写进 SKILL.md，任何改动都不能破坏）：
  - **翻页**：一次手势只翻一页，空闲 260ms 后才接受下一次；键盘方向键、左右滑动；hash 深链；左侧抽屉菜单，当前页高亮。
  - **转场**：flyTo 平滑缩放 + 平移，只拉远到恰好看清起点和终点；开了减少动态效果时改为淡入淡出。
  - **铺满**：任何比例下地图都铺满屏幕；靠海一侧允许越界半屏（舞台背景设为海色，地图边缘淡出）；取景扣掉卡片占用的区域。
  - **当天页缩放**：最大到整张地图、最小约 280m；放大后切换为矢量路网。
  - **滚轮分工**：地图上滚轮 = 缩放；卡片上先滚动、滚到底才翻页；左右滑 = 翻页；封面和总结页滚轮 = 翻页；缩到最远就停住。
  - **图钉**：零尺寸锚点，圆心精确落在坐标上，标签贴在旁边。
  - **hover**：只点亮"上一站到这里"那段路线，实色渐变到同色相的亮色，不闪烁；弹出玻璃详情卡（两句简介 + 小圆点列表），位置在 49 个候选里打分，避开路线、图钉和标签；手机上详情卡浮在行程卡顶部。
  - **景点大卡片**：点击行程卡里的插画小卡片，翻转飞到屏幕中央；模型占约 30%，下面是历史两段、看点 3 条和实用信息；关闭时翻回原位并交叉淡化；卡片打开期间屏蔽翻页和缩放。
  - **常驻手势提示**：放在底部翻页栏旁；窄屏放不下时改为首次进入时的提示条。
  - **其他**：隐藏滚动条；窄屏下卡片宽度 min(400px, 48vw)；翻页栏、署名、面板三者互不重叠；地图署名 OSM 和 maptoposter。
- **常见坑**（用户纠正过的）：
  - 文字描边"太土"；
  - 霓虹闪烁和刺眼的橙色被否决；
  - 透明度不够；
  - 关闭时"闪没"；
  - 图钉被标签推偏；
  - 两个元素共用 class 名导致封面日期行被隐藏；
  - SVG mask 在大倍率下失效。
- **检查清单**：交给 `trip-qa` 执行。

### 2.8 `trip-qa`
- **description**：网页或数据有任何改动后都要运行；发布或部署前必须运行。
- **输入**：`site/` 或线上 URL、`itinerary.json`、md。**输出**：`qa/report.md`（通过和失败项、截图路径）。
- **自动检查**（浏览器脚本，在 1440×900、1280×800、762×842、375×812 四种尺寸下各跑一遍）：
  1. 地图铺满（底图覆盖视口，越界侧除外）；无横向滚动；控制台无报错。
  2. 每一天的所有图钉都在可视区，且不被卡片遮挡。
  3. 图钉圆心与路线端点的偏差小于 0.5px。
  4. hover 每个图钉：只点亮来路那一段；详情卡与点亮路线零重叠。
  5. 滚轮、翻页、缩放、卡片的手势分工符合规则（用合成事件模拟真实 target）。
  6. 景点大卡片：打开居中；关闭时透明度的交叉淡化是连续的。
  7. 数据一致性：md、页面 DATA、单文件三者的地点、时间、酒店一致；`exclude[]` 里的地点没有出现。
- **注意**：
  - 浏览器面板隐藏时，rAF 和动画会被节流，测时序前先显示面板；
  - 首屏视口可能是 0×0，等 resize 后再测；
  - 合成事件要派发在真实元素上，不要派发在 window 上。
- **脚本**：`scripts/qa_run.mjs`（基于 Playwright 的无头浏览器，任何 agent、甚至 CI 都能跑，不依赖某个 agent 的内置浏览器面板）、`scripts/consistency.py`。命令行入口为 `trip qa trips/<slug>`。
- **注意**：QA 打开的是本地站点和公开网址，不需要登录态，所以统一用 Playwright。调研时需要登录态，才用第 4 节的浏览器方案。

### 2.9 `trip-deploy`
- **description**：用户要求上线或分享网页时使用。
- **输入**：`site/`。**输出**：线上 URL 和冒烟测试结果。
- **流程**：
  1. 选平台：默认 Netlify（*.netlify.app 在国内大多能打开）；说明 pages.dev 和 vercel.app 在国内经常打不开。
  2. 检查名字可用性（候选名按"目的地 + 天数/年份"组合）。
  - 部署方式有两种，选哪种都可以：
    - **Netlify CLI**：用户自己运行 `netlify login`，之后由 agent 执行 `trip deploy`。适合所有能跑命令的 agent。
    - **网页 Drop**：通过第 4 节的浏览器方案上传 zip。适合不方便装 CLI 的用户。
  3. 告知隐私风险（会暴露日期和酒店），**等用户确认平台、名字和公开范围。**
  4. 打包 zip（只放站点需要的文件）。
  5. 让用户自己登录（handOff）；然后用 Drop 上传，改名，设为公开。
  6. 匿名访问线上地址，检查主要资源返回 200，再跑一遍 `trip-qa` 的核心项。
- **规则**：
  - 不替用户登录或输入密码；
  - 公开属于对外发布，必须有用户的明确同意；
  - 后续更新用同一站点的"上传新版本"。
- **常见坑**：
  - Drop 默认部署为私有，并分配随机名；
  - 页面上有平台 badge，会遮挡卡片底部（需要说明）。

---

## 3. 每个角色的写法（`agents/*.md`）

> 角色文件是纯 Markdown，不绑定任何平台的子 agent 格式。各平台怎么用：
> - **Claude Code**：`adapters/claude-code/agents/` 放同名的子 agent 文件（frontmatter 里写 tools、model），正文 include 对应的角色文件；
> - **Codex、Gemini CLI 等单 agent 工具**：主 agent 读 `AGENTS.md`，按状态机依次加载角色文件执行；需要并行时开多个会话，每个会话负责一个调研分片，结果都写进同一个 `trips/<slug>/`；
> - **任何平台**：角色之间只通过文件交接（research.json、hotels.json、itinerary.json、state.json），不靠会话上下文。

### 3.1 `trip-orchestrator`（主 agent）
- **frontmatter**：name、description（"规划一次完整旅行：从偏好到上线网页"）、tools（全部）、model（最强）。
- **系统提示要点**：
  1. 状态机：INTAKE → V1 → RESEARCH ‖ HOTEL → V3 → MAP → ART → WEB → QA → (DEPLOY) → REVISION 循环。
  2. 每个阶段结束都设确认点，采用"复述需求 → 给可点击或可看的示例 → 用户确认"的节奏；子 agent 的待确认问题由它统一转问用户。
  3. 变更传播：收到改动 → planner 出新版本和受影响清单 → 只重跑受影响的下游 → QA → 汇报。
  4. 状态持久化在 `trips/<slug>/state.json`（当前阶段、版本、待确认项、子 agent 运行记录），中断后可以续跑。
  5. 对用户的沟通：中文、简洁；每次只问一个决策；写明哪些已验证、哪些没验证。
- **调用方式**：
  - 并行起 1–N 个 `trip-researcher`（按平台或片区切分）和 1 个 `trip-hotel-scout`；
  - 行程确认后起 `trip-builder`。

### 3.2 `trip-researcher`
- **tools**：一种浏览器方案（第 4 节）、Read、Write（只写 `trips/<slug>/research.json` 和 `sources/`）。
- **提示要点**：
  - 加载 `trip-research`；只处理分配给它的平台或片区；
  - 遇到登录或验证码，返回"需要用户操作"并停下，不绕过；
  - 最终只返回结构化结果和异常清单，不返回原始页面内容。

### 3.3 `trip-hotel-scout`
- **tools**：同 researcher。
- **提示要点**：
  - 加载 `trip-hotel`，执行到"格局表"和"2–3 家候选"两个确认点时就返回；
  - 由 orchestrator 转问用户，再按用户的选择续跑。

### 3.4 `trip-builder`
- **tools**：Bash、Read、Write、Edit、浏览器（用于 QA）。
- **提示要点**：
  - 按 map → art → web → qa 的顺序执行；
  - art 有两个确认点（样张风格、整批审核），到这两步就把审核图库交回 orchestrator，由它转给用户，确认后再继续；`browser` 后端遇到 ChatGPT 登录或验证也要交回；
  - 支持只重跑受影响的天（对应 render 和 vec 的 DAYS 参数）；
  - QA 不通过就自行修复，最多 2 轮，仍失败则把失败项交回 orchestrator。

---

## 4. 浏览器方案（调研、选酒店、browser 出图都要用）

国内平台的信息大多要登录才能看全（小红书、点点、大众点评、抖音、携程），这正是本项目和其他旅行 AI 拉开差距的地方，所以浏览器方案是关键依赖。教程里**推荐 Ego Lite**，同时支持另外两类方案。三种方案共用同一套 `browser/procedures/` 操作步骤和同一份输出 schema。

| 方案 | 怎么用 | 优点 | 缺点 |
|---|---|---|---|
| **Ego Lite（推荐）** | 安装 Ego Lite，在里面登录一次各平台；agent 通过 `ego-browser` 命令行操作（`browser/adapters/ego-lite/`） | ① 用的是用户自己的真实登录态，各平台只需登录一次；② 每个任务有独立的 task space，不打扰用户日常浏览，用户也能随时看到 agent 在做什么；③ 有"交给用户 / 接回控制"机制，处理扫码登录和验证码最顺；④ 按语义快照和选择器操作，读取文字快、省 token，适合批量读帖子和评论；⑤ 任何能跑命令的 agent 都能用 | ① 要额外安装 Ego Lite，目前支持 macOS 和 Windows；② 工具较新，社区和资料少，接口升级时要跟着更新脚本；③ 平台风控对所有方案都存在，仍需要限速 |
| **Computer use（屏幕操控）** | 用 agent 自带的 computer use 能力，直接操作用户日常用的浏览器（`browser/adapters/computer-use/` 只写注意事项，不写脚本） | ① 不用装新工具，直接沿用日常浏览器里已有的登录态；② 什么应用都能操作（包括只有 App 才有的内容，或桌面端的携程） | ① 靠截图和坐标点击，慢且贵（每一步都要截图）；② 容易点错，批量提取帖子和评论很吃力；③ 运行期间占用用户的屏幕和鼠标；④ agent 能看到整个屏幕，隐私暴露面最大；⑤ 不是所有 agent 都有这项能力 |
| **内置浏览器 / Playwright / 浏览器扩展** | 用 agent 自带的浏览器（如 Claude 的内置浏览器或 Chrome 扩展、Cursor 的浏览器、Playwright MCP），或者 `browser/adapters/builtin-playwright/` 里的 Playwright 脚本 | ① 最容易获得，多数 agent 自带或一行命令就能装；② 能直接读 DOM，速度和准确性都比截图好；③ Playwright 适合无头运行和自动化测试 | ① 内置浏览器和 Playwright 通常没有用户的登录态，要在里面重新扫码登录各平台，有的会话结束后登录就丢了；② 无头或自动化特征明显的浏览器更容易触发风控、验证码甚至封号；③ 浏览器扩展虽然有登录态，但操作的是用户正在用的浏览器，会和用户抢标签页；④ 各 agent 自带的浏览器能力差异大，操作步骤要按 procedure 手动执行 |

**通用规则**（三种方案都适用，写进 `docs/RULES.md` 和每个 procedure）：
- 只用用户自己的账号；不替用户输入密码；不点赞、评论、关注、发帖；
- 遇到登录墙、扫码或验证码，一律停下来交给用户，不绕过；
- 限速：两次翻页或打开帖子之间留出间隔，单个平台每次会话的读取量要设上限；
- 原始内容只在本地留摘录（引用不超过 15 字）和链接，不把整篇帖子写进仓库或公开产物。

**怎么选**（写进教程）：
- 有 Ego Lite：用 Ego Lite，体验和这次厦门项目一致。
- 没有 Ego Lite，agent 有内置浏览器或扩展：用它，在里面登录一次各平台。
- 只有 computer use：能做，但会慢；建议只用于少量核实，大批量调研不适合。
- 都没有：调研阶段退化为"agent 给出要搜的关键词和要看的信息，用户自己看完，把链接和摘要贴回来"，其余环节照常自动运行。

## 5. 实施顺序（对应 PLAN.md 的 M1）
1. 搭好骨架：`skills/` 9 个目录、`agents/` 4 个角色文件、`schemas/`、`docs/RULES.md`、`cli/trip`、`browser/`、`adapters/`、`AGENTS.md` 和各入口文件。
2. 先写构建侧：`trip-map`、`trip-web`、`trip-qa`（把 legacy 脚本参数化，用厦门样例做回归，结果要和线上一致）。
3. 再写数据侧：`trip-planner`（从厦门最终 md 反推出 `itinerary.json` 作为黄金样例）、`trip-intake`（反推出 `preferences.json`）。
4. 再写浏览器侧：`trip-research`、`trip-hotel`（先写与工具无关的 procedures，再写 Ego Lite 加速脚本；用 Ego Lite 和内置浏览器各实测一次：1 家店、1 家酒店）。
5. 写 `trip-art`（先做 `manual` 和 `svg` 两个后端，以及筛查、审核图库、manifest；再接 `api`，最后做 `browser`）和 `trip-deploy`。
6. 写 4 个角色文件和各 agent 的适配（先做 Claude Code 和 Codex 两套）。
7. 做跨 agent 验收：用一个新城市，分别在 Claude Code（带子 agent）和 Codex（单 agent，按状态机执行）里端到端跑一遍；两边的构建产物都要通过同一套 QA，路书都要满足同一份检查清单。
8. 写教程：README 写安装（Python 和 Node 依赖、maptoposter、Ego Lite 可选）、三种浏览器方案的选择、四种出图后端的选择，以及每个 agent 的接入步骤。

## 6. 开源注意
- **LICENSE**：选 MIT。注明 maptoposter（MIT）和 OSM（ODbL）的署名要求。
- **README**：写清楚只驱动用户自己登录的浏览器，不提供任何绕过登录或验证码的能力。
- `examples/` 里的公开内容：去掉个人信息（邮箱等）；样例行程可以保留。
