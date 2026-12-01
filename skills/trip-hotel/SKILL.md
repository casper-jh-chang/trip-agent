---
name: trip-hotel
description: Use to choose where to stay — whether the traveller already named hotels, is loyal to a brand (Atour, Ji, Hilton, Hyatt, Marriott, IHG...), or has no candidates at all. Uses Ctrip as the main source and Xiaohongshu guest reports, needs a logged-in browser (see skills/trip-browser/SKILL.md). Produces hotels.json and writes the decision back to the itinerary.
---

# trip-hotel · 选酒店

## 目的
根据预算、会员身份、季节和每天去的片区，帮用户把酒店从"整个城市"缩到"每晚住哪家"，并说清楚为什么这样排。

## 输入 / 输出
- 输入：
  - `preferences.json`：`lodging`、`budget`、`dates`、`limits`；
  - 当前行程（v1 或 v2）的每日片区。
- 输出：
  - `hotels.json`：结构见 `schemas/hotels.schema.json`；
  - 回写到 `itinerary.json` 的每日 `stay` 字段和住宿相关文字。

## 流程
1. **按情况分支**（R-H1）：
   - **有指定酒店**（`lodging.fixed_hotels`）：直接跳到第 4 步，只核实这几家，并说明各自的利弊。
   - **有会员品牌**（`lodging.loyalty`）：先列出该品牌在目的地的门店，按片区和价位筛；再加 1–2 家非品牌对照，让用户看到取舍。
   - **都没有**：从第 2 步开始走完整漏斗。
2. **摸清酒店格局**（携程为主，见 `skills/trip-browser/references/ctrip_hotel.md`）：
   - 按"类型 × 片区 × 价位"汇总：国际高端、精品设计、中端连锁、民宿，分别集中在哪些片区，各自的价位区间（标注查询日期）。
   - 用小红书补充每个片区的住宿口碑：吵不吵、好不好打车、周边吃饭方不方便。
   - 对照每天的片区，判断是全程住一家，还是分段换一次（用户在 `switch_ok` 里同意才换）。
   - 输出一张格局表，**停下来让用户选方向**。例如"沙坡尾的精品酒店住 2 晚，再换到湖里的高端酒店住 2 晚"。
3. **初筛到 5–8 家**：
   - 携程看评分、评价数，以及近 3–6 个月差评集中在哪些问题；
   - 小红书看住客反映的真实问题：装修味、隔音、水压、早餐、空调制热、泳池水温、周边堵车难打车；
   - 问题集中的酒店直接排除。
4. **综合比较，缩到 2–3 家**：
   - 比较价格（带查询日期）、评分、和每天行程之间的车程（标"估算"）、设施是否满足需求、会员权益（升房、早餐、延迟退房）、季节适配（冬天看制热和室内泳池，夏天看海景和防晒）。
   - 每家写一句"适合你的理由"和一句"要注意的问题"，再给出推荐方案，**停下来让用户确认**。
5. **回写**（R-H3）：
   - `hotels.json.decision.nights` 写清楚每晚住哪家；
   - 把订房备注（高楼层、远离电梯、无装修味等）和入住检查（先闻房间有没有味道、试一下空调制热）交给 trip-planner 写进路书；
   - 换酒店那天早上先把行李送到新酒店；
   - 交给 trip-planner 按酒店位置重排每天的出发和返回时间。

## 规则
- 价格和评分一律带查询日期，价格会变（R-H2）。
- 不替用户下单、付款或登录。订房只给备注建议（R-D1）。
- 车程都标"估算"。

## 常见坑（来自厦门项目）
- 用户直接给了候选酒店（见野 + 费尔蒙 / 凯悦尚萃），这时不要再海选，只做比较。
- 冬天的厦门没有集中供暖，室内恒温泳池是加分项，"空调制热好不好"必须查。
- 订票平台上的信息可能滞后（比如机场显示还没更新），不能当成唯一证据。

## 检查清单
- [ ] 走的分支正确（指定酒店 / 会员品牌 / 完整漏斗）
- [ ] 每个候选都有评分、价格和查询日期、主要问题、车程估算
- [ ] 用户确认过方向（格局表），也确认过最终选择
- [ ] 决定已经回写到行程里，换酒店那天的行李安排也已写明

## 参考
- `skills/trip-browser/references/ctrip_hotel.md`：在携程上查酒店的步骤。
- `references/loyalty_programs.md`：常见酒店集团的会员权益要点。
