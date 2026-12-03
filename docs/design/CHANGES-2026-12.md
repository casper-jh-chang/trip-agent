# trip-agent 改进需求单（2026-12 · 济南行程复盘产出）

> 状态：**待实现**。本文只提需求，不代表已改动任何代码或规则。测试副本里对模板、research SKILL.md、package.json 的改动未被主仓库采纳；后续方案与排期见 `OPTIMIZATION-jinan-2026.md` 和 `ROADMAP.md`。
> 来源：一次真实行程（济南 4 天 3 晚，2026-12-22–25）跑完后，用户提出的改进意见。
> 读者：负责 trip-agent 的工程 agent。每条需求都写了「证据 → 期望行为 → 改动点 → 验收」，做判断时以「期望行为」为准，证据只用于解释动机。

---

## 0. 怎么用这份文档

- 需求编号 A–F，各自独立，可以分批实现。
- 每条都给了**卡点**（哪个文件、哪个函数）和**验收**（怎么证明改对了）。
- 第 4 节是可直接粘贴进 `docs/RULES.md` 的条文草案。
- 第 7 节是验收清单，建议做成回归用例。
- 没写的部分不要顺手改：这次的范围是「候选池的生成方式和判定标准」，不动 UI 视觉。
- **本文与另外两份文档的关系**：
  - `docs/design/archive/RETRO-jinan-2026.md`＝复盘（为什么改、改哪些），
  - `skills/trip-research/references/search_lessons.md`＝酒吧一项的细节，
  - `docs/design/archive/WEB-BUILD-RETRO.md`＝网页构建专项（抓取/几何/模板/QA 的问题与提速），
  - 本文＝施工单（改哪里、怎么验）。
  - 三者编号已对齐：规则号 R-*、代码项 T1–T14 全局唯一。**若未来出现冲突，以本文为准，并回头同步另外两份。**

---

## 1. 背景

一次济南行程暴露的问题不是「查不到」，而是**候选池在生成阶段就被剪掉了**：

| 现象 | 用户原话 |
|---|---|
| 推荐的景点全是教科书景点 | 「我不是第一次去了，这几个地方有点太大众了」 |
| 郊区的明水古城没被推荐 | 「你为什么不给我推荐明水古城」 |
| 酒吧漏了两家 | 「你没查到 thank bar 或者连枝吗」 |
| 正餐选了连锁快餐 | 「亮亮拉面这种连锁店…优先选择本地特色餐馆（焕新烧烤、陈氏肥蛤）」 |
| 酒店只给景点旁边两家 | 「酒店不一定要离景点非常近…奥体西路的亚朵S 为什么没有加入备选」 |
| 「网红」被一刀切排除 | 「芙蓉街同样值得去，虽然是网红但是也属于城市特色」 |

**共同根因**：判据用错了——用「评价数量/榜单」代替「本地特色」，用「网红」代替「值不值得去」，用「距离」代替「用户愿不愿意跑」，用「问一轮」代替「铺开候选」。

---

## 2. 需求

### A. intake 增加「是否首次到访」与「出片需求」

**现状**：`skills/trip-intake/references/questionnaire.md` 和 `schemas/preferences.schema.json` 里没有任何"来过几次/去过哪里"的字段，也没有"要不要拍照出片"的字段。所有行程都按"第一次来"的默认逻辑生成。

**期望行为**

1. 第 1 轮硬信息里增加两问：
   - **是否第一次来这个城市**；如果不是，上次去过哪些（多选或自由填）
   - **要不要出片**（三档：不需要 / 顺手拍 / 专程出片）
2. 写入 `preferences.json`：
   ```json
   "visit": { "first_time": false, "seen": ["趵突泉", "千佛山"], "repeat_ok": false },
   "photo_need": "some"
   ```
3. 生成规则：
   - `first_time = false` 时，**每天「标志性景点」上限 1 个**，其余配额给：生活场景（市场、老街、社区店）、近郊、小众。
   - `photo_need = "high"` 时，网红属性的**餐厅和景点**从「减分」改为「中性」（见需求 F）。
4. 没问到的按默认值处理，并写进 `assumptions[]`。

**改动点**：`skills/trip-intake/SKILL.md`（流程第 2 步）、`references/questionnaire.md`（新增两行）、`schemas/preferences.schema.json`（新增 `visit` / `photo_need`）、`skills/trip-planner/SKILL.md`（v1 骨架生成时读取这两个字段）。

**验收**
- 给定 `visit.first_time=false`，`trip-planner` 生成的 v1 骨架里，任何一天的地标类图钉不超过 1 个。
- 给定 `photo_need="high"`，研究阶段不得以「网红」为由排除候选。
- 未回答时 `preferences.assumptions` 里必须出现对应说明。

---

### B. 景点候选分三层，远郊必须有入口

**现状**：片区按"城市核心 5 公里"划分，郊区一日往返没有作为一类候选存在；同时我在没查的情况下预判"新建古城用户不会感兴趣"。结果：明水古城（章丘，40 公里）从未进入候选池。

**期望行为**

1. 景点/片区候选池固定分三层，**每层都要有候选**：

   | 层级 | 定义 | 要求 |
   |---|---|---|
   | `core` | 距住宿 ≤ 5 公里 | 每天活动的主片区 |
   | `near` | 单程 ≤ 1 小时 | 至少 1 个候选进骨架讨论 |
   | `far` | 单程 ≤ 1.5 小时，可一日往返 | 至少 1 个候选，附车程、门票、双源口碑 |

2. 每个 `near` / `far` 候选必须带：**车程（估算）+ 门票 + 营业时间 + 至少 1 条小红书真实推荐 + 点评评分**。
3. 若某一层确实没有合适候选，必须在路书里**显式写明"这层没有，原因是 X"**，不能静默省略。
4. 用户说"城市周边我也可以接受"时，`near` / `far` 两层强制启用。

**证据**：明水古城在用户提一句后 3 分钟就查到了（98 元含百脉泉、章丘站 2.8 公里、09:00–22:00）；**不是查不到，是没去查**。

**改动点**：`skills/trip-planner/SKILL.md`（v1 骨架流程）、`schemas/itinerary.schema.json`（如需要，给 day 增加 `tier`）、`skills/trip-research/SKILL.md`（候选清单来源）。

**验收**
- 给定目的地，研究结果里 `core` / `near` / `far` 三层各至少 1 条记录。
- 任一 `far` 候选缺少车程或双源证据时，`trip validate` 报 WARN。
- 骨架里若三层缺一，路书必须出现显式说明句。

---

### C. 酒吧 / 咖啡馆：不要用「网红」当排除条件

**现状**：查询里写了"排除网红打卡店"，把最对味的 THANK BAR 排掉了；同时只问了一个品类词（鸡尾酒），精酿的连枝没进池；点点只问一轮；图片型合集帖跳过未读。

**期望行为**（细节见 `skills/trip-research/references/search_lessons.md`）

1. 查询词**只排除**「商家投放 / 探店广告 / 软文」，不排除「网红」。
2. 每个品类至少用 **3 组同义词**搜：鸡尾酒 / 清吧 / 精酿 / 小酒馆 / taproom / livehouse / 威士忌吧。
3. 用点点时，**同一个新对话内至少追问一轮**「还有哪些本地人常去、但没出现在前面的」。换品类词时才开新对话（R-D8 是"提问前开新对话"，不是"问一句就换"）。
4. 合集类帖子若正文没有店名（常见文案"一张图能说的很有限"），**必须看图**再判断。
5. 评价数少但评分高的店**不得静默 drop**：判 `keep` 并标 `risks: 评价样本少`。
6. 酒吧/咖啡馆的排除只看两条：**排队和客流是否可接受**、**差评是否集中在出品**（"不好喝""不值得"）。

**改动点**：`skills/trip-research/SKILL.md`（流程 2–6 步）、`references/search_lessons.md`（已成文，作为依据）、`schemas/research.schema.json`（见需求 D 的字段）。

**验收**
- 搜索记录里能看到 ≥ 3 组品类同义词。
- 合集帖若被判为"无信息"，必须有对应的看图/识图记录。
- 评价数 < 50 且评分 ≥ 4.5 的店，`verdict` 不能是 `drop` 且 `reason` 为"样本太薄"。

---

### D. 正餐：本地特色优先，连锁/快餐降为备选

**现状**：选了亮亮面馆（4.3 · 2,898 条 · 人均 23，市中区粉面馆榜第 1）——点评榜单天然偏向评价量大的连锁和大众店。用户点名要的**焕新烧烤**从未出现，**陈氏肥蛤**在小红书首篇就出现过却被我归成"小吃"，没当正餐候选。

**期望行为**

1. 每个正餐位（午饭、晚饭）的候选池里，**至少 1 个满足「本地特色」判定**，优先级高于连锁：
   - 本地独有（外地没有 / 只有本地这么做）
   - 老字号或开了 ≥ 10 年
   - 评论区是本地口吻（"我从小吃""常来"），不是"来旅游打卡"
2. 连锁 / 快餐（含"某某面馆""某某麻辣烫"这类多店品牌）只能作为**备选**，且在路书里显式标注「连锁」。
3. 点评榜单（好评榜/销量榜）只能作为**候选发现渠道**，不能作为排序依据。
4. 每个候选必须带标签，供排序和展示使用（见第 3 节 schema）。

**为什么这次会漏**（写清楚，避免实现者重复）
- 陈氏肥蛤：出现在已读的小红书 4,536 赞长帖里，被当成"熟肉小吃"归到零食，没进正餐池。
- 焕新烧烤：全程没出现。只用了两次点点问"老店 羊肉串"——品类词把"肥蛤+烧烤"这种本地形态排除了，也没有用点评榜之外的方式发现候选。

**改动点**：`skills/trip-research/SKILL.md`（选店偏好一节）、`schemas/research.schema.json`、`tripkit/validate.py`（新增校验）。

**验收**
- 每个正餐位至少 1 条 `local_specialty: true` 的候选；没有则 `trip validate` 报 WARN。
- 连锁店被采用时，`roadbook.md` 里该行必须出现「连锁」字样。
- 用济南数据重跑，焕新烧烤 / 陈氏肥蛤 至少进入候选池（能否入选由用户定）。

---

### E. 酒店：不只给"最近的"，要给两套方案

**现状**：用户 `preferences.lodging` 写的是「300–600 / 安静 / 近地铁 / 不换店」，**没有**"必须贴着景点"。但我自己加了"老城 2 公里"的隐含约束，只给了老城两家（泉城路亚朵、北园大街亚朵）。携程首屏里出现过 CBD 的「济南CBD山东港口大厦亚朵S」（4.9 · 4,198 条 · ¥482），被按片区直接排除；用户点名的**奥体西路亚朵S**我连核都没核。

**期望行为**

1. 酒店短名单必须覆盖**至少 2 个片区**：
   - 1 个"离行程最近"的核心片区
   - 至少 1 个非核心片区（CBD / 车站 / 新区 / 新区商圈）
2. 每次给结论时输出**两套方案**：
   - **位置优先**：通勤最短，可能贵或旧
   - **舒适优先**：评分/房间/设施更好，通勤多 10–20 分钟
3. 每个候选必须带：评分、评价数、**真实日期的房价**、到每天第一站的通勤估算、主要差评问题。
4. 房价必须用行程真实日期查（携程 h5 的 `checkIn/checkOut` 参数**不生效**，要用桌面版详情页），并写明查询日期。
5. 不得把"离景点近"作为默认硬约束，除非用户明确要求。

**改动点**：`skills/trip-hotel/SKILL.md`（流程 2–4 步）、`skills/trip-browser/references/ctrip_hotel.md`（查价方式）、`schemas/hotels.schema.json`（`shortlist` 增加 `district`、`commute_to`、`scheme` 字段）。

**验收**
- 短名单里 `district` 去重后 ≥ 2 个。
- 输出包含明确标为「位置优先」「舒适优先」的两套方案。
- 房价带查询日期，且日期与行程一致。

---

### F. 「网红」按品类分级判定（取代原来的全局排除）

**现状**：我把「网红」当成全局负信号，写进查询（"排除网红打卡店"），并且把芙蓉街直接写进 `exclude`——两次都是用"网红"替代"值不值得去"。

**期望行为**

| 品类 | 默认权重 | 保留条件 | 排除信号 |
|---|---|---|---|
| **正餐** | 减分 | `photo_need = high`；或本身是城市代表菜（被拍成网红的老字号） | "好看不好吃"、差评集中在贵/一般/只适合拍照 |
| **景点** | 减分 | `photo_need = high`；或属城市肌理的历史街区（如芙蓉街） | 纯人造布景、只为拍照、差评集中在"不值票价" |
| **酒吧 / 咖啡馆** | **中性** | 排队与客流可接受 | 差评集中在**出品**："不好喝""不值得"、强制低消、排队 1 小时起 |
| **街区 / 市集** | 中性 | 有本地生活痕迹（本地人也在用） | 纯游客商业街、全是连锁与批发小商品 |

核心区分：**正餐和景点的"网红"是内容问题，酒吧咖啡馆的"网红"是流量问题。**

**改动点**：`docs/RULES.md`（新增 R-D14，草案见第 4 节）、`skills/trip-research/SKILL.md`（选店偏好）、`schemas/research.schema.json`（`hype` 字段见第 3 节）。

**验收**
- 给定 `photo_need="high"`，网红餐厅/景点不得被自动排除。
- 给定 `photo_need="none"`，网红餐厅仍可保留但必须带 `risks` 说明。
- 酒吧候选若被排除，`reason` 必须落到"排队/客流"或"出品差评"，不能写"网红"。

---

## 3. 数据结构变更

### 3.1 `schemas/preferences.schema.json`

```json
{
  "visit": {
    "type": "object",
    "properties": {
      "first_time": { "type": "boolean" },
      "seen": { "type": "array", "items": { "type": "string" } },
      "repeat_ok": { "type": "boolean" }
    }
  },
  "photo_need": { "enum": ["none", "some", "high"] },
  "exclude_kind": {
    "type": "array",
    "items": { "type": "object", "properties": {
      "name": { "type": "string" },
      "kind": { "enum": ["place", "district"] }
    } }
  }
}
```

> `exclude_kind` 的背景：`exclude` 原来是纯字符串子串匹配，"芙蓉街"既可能指"那条小吃街"也可能指"整片街区"，粒度不清会连带清空整片搜索区域。

### 3.2 `schemas/research.schema.json`

每条 `places[]` 增加：

```json
"local_specialty": { "type": "boolean" },
"chain": { "type": "boolean" },
"tier": { "enum": ["core", "near", "far"] },
"hype": { "enum": ["none", "mild", "heavy"] },
"crowd": { "enum": ["low", "ok", "heavy"] }
```

### 3.3 `schemas/hotels.schema.json`

`shortlist[]` 增加：

```json
"district": { "type": "string" },
"scheme": { "enum": ["location_first", "comfort_first"] },
"commute_to": { "type": "object" },
"price_date": { "type": "string" }
```

---

### 3.4 实现时补充的字段（2026-12-01，M2）

为了让第 7 节的用例能被 `trip validate` 机械检查，实现时多加了几个**可选**字段，旧数据不受影响：

| 文件 | 字段 | 用途 |
|---|---|---|
| research `places[]` | `category`（meal / snack / bar / cafe / sight / street） | R-D13、R-D14 按品类判断；缺省时从 `type` 文字推断 |
| research `places[]` | `slot{day, meal}` | T10 按"第几天哪顿饭"分组检查本地特色 |
| research `places[]` | `signals[]`、`risks`、`score_breakdown` | 本地特色命中了哪些信号（R-D13 信号制）；网红加减分明细（R-D14） |
| itinerary pin | `kind`（landmark 等） | T13 数地标；没填时按 `hl[]` 认地标 |

另外：R-H4 在用户指定酒店时（`lodging.fixed_hotels` 或 `hotels.branch = "fixed"`）不适用，按 R-H1 只核实那几家；房价查询日期接受 `price_date` 或已有的 `ctrip.date`。R-D11 只在排除理由是"样本少"且评分未知或 ≥4.5 时报警（已歇业等一票否决的理由不报）。

## 4. 规则条文草案（可直接粘贴进 `docs/RULES.md`）

- **R-P6**：`exclude[]` 每项必须标注粒度 `place`（地点）或 `district`（街区）。街区级排除会连带清空整片搜索区域，必须当场向用户确认边界。
- **R-P7**：intake 必须问：是否首次到访该城市、上次去过哪些、这次是否想重复、**有没有出片需求**；写入 `preferences.visit` / `preferences.photo_need`。
- **R-P8**：景点候选池分三层：核心圈（≤5km）/ 近郊（≤1h）/ 远郊一日往返（≤1.5h）；每层至少 1–2 个候选进骨架，标注车程与「值得专程」的理由；某层缺失须显式说明原因。
- **R-D11**：候选池不得静默 drop；评价数少（<50）但评分 ≥4.5 的店保留并标 `risks`。
- **R-D12**：合集类帖子正文无店名时必须读图。
- **R-D13**：正餐首选本地特色（本地独有 / 老字号 / 本地人日常）；连锁与快餐只能作备选，并在路书里显式标注「连锁」。
- **R-D14**：「网红」按品类分级判定（见第 2 节 F 的表格）。禁止用「网红」替代「值不值得去」的判断；酒吧、咖啡馆不因网红属性排除，只看客流与出品差评。
- **R-H4**：酒店短名单必须含至少 1 个非核心片区对照（CBD / 车站 / 新区），并给出「位置优先 / 舒适优先」两套方案；房价必须用行程真实日期查询并记录查询日期。

---

## 5. 技能文档变更

| 文件 | 变更 |
|---|---|
| `skills/trip-intake/SKILL.md` | 流程第 2 步增加两问（首次到访 / 出片）；规则里加"非首次时的景点配额" |
| `skills/trip-intake/references/questionnaire.md` | 题库新增 `visit.*`、`photo_need` 两行，含默认值 |
| `skills/trip-planner/SKILL.md` | v1 骨架：按三层取候选；非首次时地标配额；远郊候选必须带车程与证据 |
| `skills/trip-research/SKILL.md` | 选店偏好改为"本地特色优先"；「网红」按 R-D14；把 `search_lessons.md` 的六条并入检查清单 |
| `skills/trip-hotel/SKILL.md` | 短名单 ≥ 2 片区；输出两套方案；房价必须真实日期 |
| `skills/trip-browser/references/ctrip_hotel.md` | 明确 h5 日期参数不可信，查价用桌面版详情页并截图存档 |
| `skills/trip-art/assets/style_prompt.txt` | 首句「厦门旅行路书用」→「城市旅行路书用」 |
| `docs/design/TESTING.md` | 增加第 7 节的回归用例 |

---

## 6. 代码变更（`tripkit/`）

| 编号 | 位置 | 变更 | 对应需求 |
|---|---|---|---|
| T1 | `tripkit/osm.py` `fetch()` | 抓取前断言所有图钉都在 `fetch_bbox` 内，越界直接报错并指出图钉号 | 数据正确性 |
| T2 | `trip map routes` | 增加「两端吸附到同一节点」「单段 <50m 但直线 >500m」告警 | 数据正确性 |
| T3 | `tripkit/misc.py` `geocode_missing()` | 结果必须落在城市 bbox 内且离其他图钉 <50km，否则拒收并打印候选 | 数据正确性 |
| T4 | 同上 | 支持高德/百度地理编码（`--source`，key 走环境变量） | 数据正确性 |
| T5 | `tripkit/validate.py` | 排除词改词边界 + 类型判断；新增「孤立图钉」告警 | F、数据正确性 |
| T6 | `tripkit/qa/` | 检测 `file://` 时提示改用 `--url http://` | 验收 |
| T7 | `tripkit/templates/page.tpl.html` | 竖屏按当天图钉包围盒重算世界高度，去 `cover()` 钳制 | 验收 |
| T8 | 同上 | 窄屏（<900px）弹卡缩到约 200×150；遮挡路线改连续扣分 | 验收 |
| **T9** | `tripkit/cli.py` | 新增 `trip shortlist <trip_dir> --type hotel\|food`：按「片区 × 类型 × 价位」生成候选表骨架，缺片区直接报错 | B、E |
| **T10** | `tripkit/validate.py` | 每个正餐位无 `local_specialty: true` 候选 → WARN | D |
| **T11** | `schemas/research.schema.json` | 增加 `local_specialty`、`chain`、`tier`、`hype`、`crowd` 字段（详见第 3 节） | C、D、F |
| **T12** | `tripkit/validate.py` | 酒店短名单 `district` 去重 <2 → WARN；缺 `price_date` → WARN | E |
| **T13** | `tripkit/validate.py` | `preferences.visit.first_time === false` 时，单日地标图钉 >1 → WARN | A |
| **T14** | `tripkit/validate.py` | `research.json` 里 `tier` 三层缺任一层 → WARN | B |

> T1–T8 是上一轮已确认的技术债，本次一并排期；T9–T14 是本次新增（编号与 `RETRO-jinan-2026.md` 的 3.3 节保持一致，不改旧号）。

---

## 7. 验收测试（建议做成回归用例）

| # | 场景 | 期望 |
|---|---|---|
| 1 | `visit.first_time = false` | v1 骨架单日地标类图钉 ≤ 1；否则 `trip validate` WARN |
| 2 | 未回答是否首次到访 | `assumptions[]` 出现说明，不阻断流程 |
| 3 | `photo_need = "high"` | 网红餐厅/景点不被排除；研究结果里 `hype: heavy` 的候选保留 |
| 4 | 研究结果缺 `far` 层 | `trip validate` WARN，且路书出现显式说明句 |
| 5 | 正餐全是连锁 | `trip validate` WARN |
| 6 | 酒吧候选被 drop 且理由是"网红" | 判为不合格，必须落到客流或出品 |
| 7 | 酒店短名单只有 1 个片区 | `trip validate` WARN |
| 8 | 酒店价格无 `price_date` | `trip validate` WARN |
| 9 | 图钉在 `fetch_bbox` 外 | `trip map fetch` 直接失败并指出图钉号 |
| 10 | 地理编码结果跨城（如济南的店出合肥坐标） | 拒收并打印候选 |
| 11 | 375×812 竖屏打开 Day 2 | 全部图钉在卡片上方 |
| 12 | 762×842 打开 Day 3 并悬停 | 弹卡不压住高亮路线 |

---

## 8. 优先级与依赖

| 优先级 | 条目 | 依赖 | 说明 |
|---|---|---|---|
| **P0** | A、B、D、E 的 schema + validate 校验（T10–T14） | 无 | 纯数据层，改动小、收益直接 |
| **P0** | F 的规则条文 + research 排序逻辑 | D | 与 D 同批做，避免"本地特色"和"网红"两套判据冲突 |
| P1 | C 的搜索流程改造 | 无 | 主要是技能文档 + 检查清单 |
| P1 | T1、T3、T5 | 无 | 三个已实际发生的静默错误 |
| P2 | T7、T8 | 无 | 手机端可用性，要动取景/布局几何 |
| P3 | T2、T4、T6 | 无 | 体验增强 |
| — | 插画流程、部署 | — | 不在本次范围 |

---

## 9. 非目标

- 不改 UI 视觉（配色、字号、玻璃面板、转场）。
- 不改数据源（仍是小红书 / 点点 / 大众点评 / 携程），只改**怎么问、怎么筛、怎么记**。
- 不引入付费 API 作为必需依赖（高德/百度地理编码为可选源）。
- 不重写 `tripkit/templates/page.tpl.html` 的结构，T7/T8 只做定点修改。
