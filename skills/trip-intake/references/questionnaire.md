# 偏好问卷题库

每一题都列出字段名、可选项和默认值。没回答的题用默认值，同时写进 `assumptions[]`。

**什么时候问**：没有特别说明的题每次都问。下面这些只在条件满足时追问，不满足就整组跳过：

| 追问 | 条件 |
|---|---|
| bar.types[] / vibe、能否接受精酿或小酒馆 | `bar.drinks` 为是 |
| lodging.loyalty[] / kind[] / must_have[] / switch_ok、想核实的酒店 | 没有 `lodging.fixed_hotels` |
| visit.seen[] / repeat_ok | `visit.first_time` 为否 |
| art.backend | 要网页（`deliverables.web`） |

**进度**：每轮开头写"第 n 轮 / 共 m 轮"，追问较多时再写"（3/4）"。追问让轮数变了，就照实更新。

| 字段 | 问题 | 选项 / 格式 | 默认值 |
|---|---|---|---|
| destination[] | 去哪里（可以多城） | 城市名 | 必答 |
| origin | 从哪里出发 | 城市名 | 必答 |
| dates.start / end | 出发和返回日期 | YYYY-MM-DD | 必答 |
| tz | 你现在在哪个时区 | IANA，例如 America/Chicago | 和目的地相同 |
| visit.first_time / seen[] / repeat_ok | 是不是第一次来？上次去过哪些？这次愿不愿意重复去？ | 是 / 否；地点列表；是 / 否 | 按第一次来处理，写进 assumptions |
| photo_need | 要不要出片 | none（不需要）、some（顺手拍）、high（专程出片） | some，写进 assumptions |
| party.size / type | 几个人，什么关系 | 独自、情侣、朋友、家庭、带老人、带小孩 | 2，情侣或朋友 |
| transport.mode | 大交通 | 飞机、高铁、自驾 | 必答 |
| transport.arrive / depart | 到达和离开的站点及时间 | {station, time} | 未定，按中午到、下午走排 |
| transport.local | 市内怎么走 | 打车、地铁公交、步行、骑行、租车 | 打车加步行 |
| budget | 预算 | 总预算，或每人每天；住宿每晚多少；餐饮每天多少 | 中等：住宿每晚 400–800 元 |
| style[] | 旅行风格（可多选） | nature, city, artsy, food, photo, outdoor, history, staycation, shopping | city, food |
| pace | 节奏 | relaxed（松弛）、balanced（适中）、packed（紧凑） | balanced |
| wake_time / earliest_out | 几点起床，最早几点出门 | HH:MM | 08:00 / 09:00 |
| nap | 要不要午休 | 是 / 否 | 否 |
| night_end | 晚上最晚玩到几点 | HH:MM | 22:00 |
| food.taste | 口味偏好 | 辣、甜、清淡、都行 | 都行 |
| food.avoid[] / allergies[] | 忌口和过敏 | 列表 | 空 |
| food.queue_ok | 能不能接受排队 | 不排、30 分钟以内、愿意排 | 30 分钟以内 |
| food.coffee | 喜欢咖啡、甜品吗 | 是 / 否 | 是 |
| bar.drinks | 喝不喝酒 | 是 / 否 | 否（选否就不安排酒吧） |
| bar.types[] / vibe | 喜欢什么样的酒吧 | 鸡尾酒、精酿、清吧、live；装修风格；海景 | 鸡尾酒、安静 |
| lodging.fixed_hotels[] | 已经定好的酒店 | 名称和日期 | 空 |
| lodging.loyalty[] | 酒店会员 | {brand, tier} | 空 |
| lodging.kind[] | 想住什么类型 | 国际高端、精品设计、中端连锁、民宿 | 精品加中端 |
| lodging.must_have[] | 必须有的设施 | 泳池、早餐、景观、安静、近地铁、停车 | 安静 |
| lodging.switch_ok | 能不能中途换一次酒店 | 是 / 否 | 是（行程跨片区时才换） |
| limits | 身体限制 | walk_km、能否爬台阶、怕冷、怕晒、晕船、大件行李 | 每天步行 10 公里 |
| must[] / exclude[] | 必去 / 不去 | 地点或类型 | 空 |
| exclude_kind[] | 每个"不去"是一个地点还是一整片街区 | {name, kind: place / district} | place；district 必须当场确认边界 |
| fixed_blocks[] | 不能动的时间段 | {date, from, to, what} | 空 |
| deliverables | 要哪些产出 | md / web / offline / public | md + web + offline，不公开 |
| art.backend | 景点模型图怎么生成 | api / browser / manual / svg | 有 API key 用 api；否则有 ChatGPT 账号用 browser；都没有用 manual；不想要配图用 svg |

## 冲突提示示例
- 预算每晚 300 元，却要"海景 + 泳池"：给出两个选项，提高预算，或者放弃海景。
- 节奏选了紧凑，起床时间却是 10:00：问用户以哪个为准。
- 带小孩，每天步行超过 12 公里：建议降低步行量。
- 不是第一次来，`must[]` 里却全是标志性景点：问用户是想重温，还是换成生活场景和近郊。
