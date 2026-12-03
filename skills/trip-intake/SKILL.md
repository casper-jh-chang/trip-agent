---
name: trip-intake
description: Use at the very start of planning a new trip, or whenever the traveller adds or changes a preference, a constraint, a fixed time block, or says they dislike / don't want something. Produces and updates preferences.json. Not for researching places or writing the itinerary.
---

# trip-intake · 偏好收集

## 目的
用最少的问答把用户的出行偏好问清楚，写成 `trips/<slug>/preferences.json`。后面所有 skill 都只读这个文件，不再靠对话记忆。

## 输入 / 输出
- 输入：用户对话；如果已经有 `preferences.json`，就在它的基础上更新。
- 输出：`preferences.json`（结构见 `schemas/preferences.schema.json`，样例见 `assets/preferences.example.json`）。

## 流程
**每轮开头都写进度**，比如"第 2 轮 / 共 5 轮"，让用户知道还要答多少。一轮里问题较多时再标"（3/4）"。追问是跟着回答出现的，总轮数可能变化，变了就照实更新。

**追问跟着回答走**：只在用户的回答让某组问题变得相关时才问，不相关的一个都不问。例如：
- 用户说喝酒，才追问酒吧的品类、氛围、能不能接受精酿；不喝酒，酒吧那组整组跳过。
- 用户有指定酒店，就不问会员品牌、酒店类型和设施；没有指定，才问。
- 用户不要网页，就不问插画怎么生成。

1. 新建行程目录：运行 `trip init trips/<slug>`（slug 用"目的地拼音-年份"），再运行 `trip state trips/<slug> --stage intake`。
2. **第 1 轮，只问硬信息**：目的地、日期、出发地、同行人数和关系、所在时区、大交通是否已定（航班或车次、到达和离开的机场或车站、时间）。再加两问（R-P7）：
   - 是不是第一次来这个城市？不是的话，上次去过哪些地方，这次愿不愿意重复去？写进 `visit`。
   - 要不要出片：不需要、顺手拍、还是专程出片？写进 `photo_need`（none / some / high）。

   这两问决定候选池怎么铺：不是第一次来时，每天最多 1 个标志性景点，其余名额给生活场景、近郊和小众地点；`photo_need` 决定"网红"属性加分还是减分（R-D14）。
3. **第 2 轮，旅行风格**（给选项让用户选）：自然或城市、文艺 citywalk、美食为主、拍照、户外运动、历史人文、staycation（以酒店为中心）、购物；节奏是紧凑还是松弛。
4. **第 3 轮，作息和吃喝**：起床时间、最早出门时间、要不要午休、晚上玩到几点；口味、忌口和过敏、能不能接受排队、早餐和咖啡习惯；喝不喝酒。
   - 喝酒才追问：喜欢鸡尾酒、清吧、精酿还是 live，能不能接受精酿或小酒馆这类相近的店，看重什么样的装修，要不要海景位。
   - 这次有没有特别想吃的（比如烧烤），有没有一定要去核实的店？有的话写进 `must` 或对话记录，trip-criteria 会把它们变成"一定核实"。
5. **第 4 轮，住宿**：有没有指定酒店。
   - 有指定酒店：只记下酒店和日期，这一轮结束。
   - 没有指定：再问是哪个酒店品牌的会员、什么等级（亚朵、全季、华住、希尔顿、凯悦、万豪、洲际等）；想住民宿、精品酒店还是连锁；必须有的设施（泳池、早餐、景观、安静、近地铁）；每晚预算；能不能接受中途换一次酒店；有没有想让我核实的酒店。
6. **第 5 轮，限制和交付**：每天能走多少路、能不能爬台阶和坡、怕冷还是怕晒、晕不晕船、有没有大件行李；必去的地方、不想去或不喜欢的地方和类型；固定日程（工作、网课等不能动的时间段）；要不要网页、要不要手机离线、要不要公开部署。
   - 要网页才追问景点模型图怎么生成：有没有图像 API key、有没有 ChatGPT 账号、想不想自己挑图（写进 `art.backend`）。
7. **检查冲突**（见 R-P2），把每一处冲突列出来让用户选，比如：
   - 预算低，却要海景五星；
   - 节奏紧凑，却想晚起；
   - 带老人小孩，却每天大量步行。
8. 写入 `preferences.json`：没回答的项填默认值（见 `references/questionnaire.md`），并把它记进 `assumptions[]`。然后运行 `trip state ... --stage criteria --note "intake done"`，交给 trip-criteria 把偏好翻译成搜索标准，请用户确认后再开始搜索（R-P9）。

**行程中途的更新**：
- 用户说"不喜欢 X""不去 X"：加进 `exclude[]`，同时在 `exclude_kind[]` 里标明它是一个地点（`place`）还是一整片街区（`district`）。要排除整片街区时，先问清边界，比如"芙蓉街是整条不去，还是只是不逛小吃"（R-P6）。
- 固定日程变了：修改 `fixed_blocks[]`。
- 然后把需要重排的天交给 trip-planner 处理。

## 规则
- 每轮最多问 4 个问题，尽量给选项（R-P1）。
- 用户没说过的偏好，不能当成硬约束。没问到 `visit` 或 `photo_need` 时，把按什么默认值处理写进 `assumptions[]`，`trip validate` 会检查（R-P7）。
- 时区一定要问，抢票和预约的时间都要按用户所在时区换算（R-T4）。

## 常见坑
- 固定日程（比如网课、会议）会变，变了要写回 `fixed_blocks[]`，让下游重新安排（R-P5）。
- 用户中途说"不喜欢 X"，之后的任何版本都不能再出现 X（R-P4）。
- 用户事先已经定好酒店时，不要再海选（见 trip-hotel）。
- 不问"是不是第一次来"，推荐的就会全是教科书景点，用户只能一个个否掉。
- 不问出片需求，就没法判断网红店该不该进候选。
- 用户说不去某条街，先问清是整条街都不去，还是只不逛街上的小吃：写成整条街，会把街上对口的店一起排除（`exclude_kind`）。

## 检查清单
- [ ] 硬信息齐全（目的地、日期、交通、时区），并问过是否第一次来和出片需求
- [ ] 所有冲突都已由用户确认
- [ ] `exclude[]`（含 `exclude_kind[]` 粒度）、`fixed_blocks[]`、`lodging.loyalty[]` 都已结构化
- [ ] `assumptions[]` 列出了所有默认值
- [ ] 每轮都标了进度，追问只在相关时出现
- [ ] 已运行 `trip state` 并推进到 criteria

## 参考
- `references/questionnaire.md`：完整题库、选项和默认值。
- `assets/preferences.example.json`：格式样例，只看字段怎么填，内容按你的用户写。格式定义见 `schemas/preferences.schema.json`。
