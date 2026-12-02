---
name: trip-research
description: Use to collect and verify information about attractions, restaurants, cafes and bars for a trip in mainland China — real recommendations on Xiaohongshu (incl. 点点 AI search), business status/score/price on Dianping, facts from official sites. Needs a browser with the traveller's own logins (Ego Lite recommended; see skills/trip-browser/SKILL.md). Produces research.json. Not for hotels (use trip-hotel).
---

# trip-research · 社媒调研与核实

## 目的
像一个认真做攻略的本地朋友那样找店、选店：从真实分享里找候选，筛掉营销帖和宰客店，再去大众点评逐家核实在营业、评分、人均和营业时间。这正是本项目和其他旅行 AI 拉开差距的地方。

## 输入 / 输出
- 输入：
  - `criteria.json`：用户确认过的搜索标准（R-P9）。搜索词、硬条件、计分、允许的排除理由、"我不会用的标准"和"一定核实"的店都以它为准；
  - `preferences.json`：风格、口味、酒吧偏好、exclude；
  - 待调研清单：来自 v1 行程，或某个片区的候选需求，例如"Day 3 老城早饭 2 家"。景点按 core / near / far 三层给出（R-P8），吃饭按"第几天哪顿"给出。
- 输出：
  - `research.json`：每个地点一条记录，结构见 `schemas/research.schema.json`；
  - `sources/`：截图或文字摘录，用于追溯。

## 先选浏览器
看 `skills/trip-browser/SKILL.md`，三种方案任选：Ego Lite（推荐）、computer use、内置浏览器或 Playwright。

所有操作步骤都写在 `skills/trip-browser/references/`，与用哪个浏览器工具无关。用 Ego Lite 时，可以用 `skills/trip-browser/scripts/ego-lite/` 里的加速脚本。

## 流程
1. **按信息类型分配平台**（R-D7）：

   | 要查什么 | 去哪里查 | 操作步骤 |
   |---|---|---|
   | 口碑、真实推荐 | 小红书（帖子和评论区） | `xhs_search.md`、`xhs_read_post.md` |
   | 初筛名单 | 小红书"点点" | `diandian_ask.md`（第一步就是"新对话"） |
   | 是否营业、评分、评价数、人均、营业时间、标签、精选评价 | 大众点评 | `dianping_verify.md` |
   | 交通、开放时间、预约规则、船票 | 官方公众号、小程序、官网，以及携程 | 直接查 |
   | 现场情况（排队、施工、天气） | 抖音视频 | 只看现场，不用来查事实 |

2. **小红书**：用"城市 + 片区 + 品类 + 本地人 / 推荐 / 避雷"组合关键词，只看近 12 个月的内容。每个候选读 3–5 篇帖子，**必须读评论区**，记下发帖日期、赞数、评论数和关键评论（R-D4）。
3. **点点**：每次提问前先开"新对话"（R-D8）。问题写成"<城市><片区><品类>，本地人常去、排除商家投放和探店广告"。它给的店名只当线索，**地址一律不信**。
4. **营销识别**（R-D5），出现下列信号就降低权重或直接排除：
   - 店家或合作方自己发的帖、文案模板化；
   - 高赞，但评论区有人说"死虾""骗人""踩雷"；
   - 点点标注"疑似投放"；
   - 只在旧攻略里出现，近 12 个月没有真实分享；
   - 点评上"游客多""价格贵"一类标签占比很高。
5. **大众点评逐家核实**（R-D6）：确认在营业（没有"暂停营业"或"已关闭"），记下评分、评价数、人均、当天显示的营业时间、主要标签和次数，再摘 1–2 条精选评价（每条不超过 15 字，R-D9）。
6. **判定**：两个来源都通过，`verdict` 记为 `keep`；否则记为 `drop`，并写明原因（营销、翻车、歇业、宰客、太远、搬迁）。
   - 评价不到 50 条但评分 ≥4.5 的小众店，不能只因为"样本少"排除：判 `keep`，在 `risks` 里写"评价样本少"（R-D11）。
7. **给每个候选打标签**（字段见 `references/output_format.md`）：
   - `category`：meal / snack / bar / cafe / sight / street；
   - `tier`：景点和片区写 core / near / far；
   - `slot`：吃饭的写 `{day, meal}`；
   - `chain`：是不是连锁；
   - `local_specialty` 和 `signals`：按下一步判断；
   - `hype`、`crowd`、`score_breakdown`：按第 9 步打分。
8. **本地特色优先**（R-D13）。点评榜单只用来发现候选，不用来排序，因为榜单偏向评价多的连锁店。下列信号**任两项成立**就记 `local_specialty: true`，命中的写进 `signals`：
   - 本地独有的菜或做法（外地基本吃不到）；
   - 评论区是本地人口吻（"从小吃到大""下班常来"），不是"来旅游打卡"；
   - 开在居民区或老街，不在景区门口；
   - 不是连锁，没有外地分店；
   - 回头客多（"又来了""吃了好多年"）；
   - 老字号或开店年头长。算一项信号，但不是必需；新店满足其他任两项同样算本地特色。

   每个午饭、晚饭位至少找到 1 个本地特色候选。连锁和快餐只能做备选。本地特色的熟食、烧烤也可以当正餐候选，不要因为"像小吃"就归到零食。
9. **"网红"按品类加减分，不当成排除理由**（R-D14，细则见 `references/scoring.md`）：
   - 先看一票否决：已歇业、商家投放软文、差评集中在出品（"不好喝""不好吃""不值得"），直接 drop；
   - 再按"品类 × `photo_need`"给"网红"加减分，排队、溢价、出品各自单独计分；
   - 分数只用来排序，不用来淘汰。酒吧、咖啡馆、小吃甜品被排除时，理由只能是客流或出品；`photo_need = high` 时，正餐和景点不能因为"网红"被排除。
10. **按搜索标准核对**（R-P9）：`criteria.json` 里 `seed` 的每家都进了候选；drop 理由没用 `not_criteria` 的词；`score_breakdown` 的说明用标准里的 `signal`。发现标准没覆盖的情况、需要自己加判断时，先停下问用户，改 `criteria.json`，不要悄悄加。
11. **交出筛选清单**：把 keep 和 drop 一起交给 trip-planner，每个候选带 `score_breakdown`。drop 的理由要写到让用户能判断"这家我其实想去"。

## 规则
- R-D1 到 R-D14 全部适用。R-D11–D14 见上面第 6–9 步；R-D1–D10 是：只用用户自己的账号，不替用户输入密码，不点赞、评论、关注；遇到验证就交给用户；每个数据都带来源和查询日期；限速。
- 遇到登录墙、扫码或验证码，立刻停下，交给用户。用户回复"继续"后，**在同一个浏览器会话里恢复**，不要另开新会话绕过（见 `skills/trip-browser/references/login_handoff.md`）。

## 常见坑（来自厦门项目）
- 点点的提问曾误发进用户自己的主对话，所以每次都要先开新对话。
- 点点给出的地址有错（比如 Barista Honor 早已搬迁，它还写着旧址）。
- 旧攻略里的店：胖胖啤酒马在点评上搜不到，沙坡尾精酿观音山店也查不到营业状态。
- 有一篇"本地人推荐"帖 3000 多赞，评论区却有人说"死虾"。
- 用抖音查机场、交通这类事实不可靠，应该去官方渠道或订票平台。

## 常见坑（来自济南测试）
- 用点评"好评榜 / 销量榜"当第一道筛子，选了连锁快餐亮亮面馆。
- 只搜"老店 羊肉串"，"肥蛤 + 烧烤"这种本地吃法完全没搜到；陈氏肥蛤出现在第一篇帖子里，却被归成"熟肉小吃"。
- 搜索词里写了"排除网红打卡店"，把最对口的 THANK BAR 排掉了。
- Line 只有 10 条评价，被以"样本太薄"排除；小众店评价少是常态。

## 检查清单
- [ ] 按已确认的 `criteria.json` 搜索；`seed` 都进了候选
- [ ] 每个 keep 都至少有 1 条小红书证据和 1 条点评数据，并带查询日期
- [ ] 每个 drop 都写了原因，没有只因"网红"或"样本少"排除的
- [ ] 每个午饭、晚饭位至少 1 个 `local_specialty` 候选，命中的信号写在 `signals`
- [ ] 景点候选标了 `tier`，吃饭候选标了 `slot`，每个候选有 `score_breakdown`
- [ ] 每条引用都不超过 15 字
- [ ] 没有任何来源不明的数字
- [ ] 结果与 exclude 不冲突

## 参考
- `references/scoring.md`：本地特色信号和"网红"加减分的细则与例子。
- `references/marketing_signals.md`：营销识别的细则和例子。
- `references/output_format.md`：research.json 的字段说明，以及路书里店铺信息的写法（"评分 · 评价数 · 人均"）。
- `skills/trip-browser/references/*.md`：各平台的操作步骤。
