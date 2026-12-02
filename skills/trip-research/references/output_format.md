# research.json 字段说明与路书里的写法

```json
{
  "queried": "2026-12-01",
  "places": [
    {
      "name": "涠霖甜品（大学路店）", "type": "dessert", "area": "沙坡尾", "day_hint": 1,
      "verdict": "keep",                     
      "reason": "小红书多篇真实推荐；点评核实在营业",
      "xhs": [{"url": "https://www.xiaohongshu.com/explore/...", "date": "2026-11-03", "likes": 210, "comments": 35, "signal": "real", "quote": "糖藕必点"}],
      "dianping": {"url": "https://www.dianping.com/shop/...", "score": 4.6, "reviews": 2134, "price": 20, "hours": "12:30 开门", "tags": [["甜品不会齁甜", 195]], "quotes": ["期待放平一些"]},
      "category": "snack", "tier": "core", "slot": {"day": 1, "meal": "lunch"},
      "chain": false, "local_specialty": true, "signals": ["本地独有做法", "本地口吻评论"],
      "hype": "mild", "crowd": "ok", "risks": "",
      "score_breakdown": [["网红（甜品 · 顺手拍）", 0], ["本地口吻评论", 1], ["排队 20 分钟以内", 0]],
      "address": "大学路 91 号 C104", "lon": null, "lat": null
    }
  ]
}
```

- `verdict`：只能是 `keep` 或 `drop`。
- `signal`：标记帖子性质，取 `real`（真实分享）、`marketing`（营销）或 `mixed`（拿不准）。
- `quote`：每条引用不超过 15 字。
- `lon` / `lat`：先留空，由 trip-planner 定稿时用 `trip geocode` 填。
- `category`：meal（正餐）、snack（小吃甜品早餐）、bar、cafe、sight（景点）、street（街区市集）。不写时 validate 会从 `type` 推断，推断不了的规则就不检查。
- `tier`：景点和片区的距离层级，core（≤5 公里）、near（单程 ≤1 小时）、far（单程 ≤1.5 小时、可一日往返）（R-P8）。
- `slot`：吃饭候选属于第几天的哪顿，`meal` 取 breakfast / lunch / dinner / late。validate 按 lunch 和 dinner 检查本地特色（R-D13）。
- `local_specialty` / `signals`：本地特色信号任两项成立时为 true，`signals` 写命中了哪几项（R-D13）。
- `chain`：连锁店为 true；入选时路书那一行要写"连锁"。
- `hype` / `crowd`：网红程度 none / mild / heavy，客流 low / ok / heavy（R-D14）。
- `risks`：保留下来的候选有什么要提醒的，比如"评价样本少"（R-D11）。
- `score_breakdown`：每一项加减分，`[说明, 分数]`，给用户看的筛选清单用它（R-D14）。

## 路书里的写法（roadbook.md）
```
- **涠霖甜品（大学路店）**：4.6 · 2134 条 · 20 元，厦门大学片区甜品榜第 1 名。大学路 91 号 C104，在巷子里。查询当天 12:30 开门。
  - 11-03 评价："……"（不超过 15 字）
```
顺序固定为"评分 · 评价数 · 人均"，再写地址、营业时间，最后是 1–2 条代表性评价。
