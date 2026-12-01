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
      "address": "大学路 91 号 C104", "lon": null, "lat": null
    }
  ]
}
```

- `verdict`：只能是 `keep` 或 `drop`。
- `signal`：标记帖子性质，取 `real`（真实分享）、`marketing`（营销）或 `mixed`（拿不准）。
- `quote`：每条引用不超过 15 字。
- `lon` / `lat`：先留空，由 trip-planner 定稿时用 `trip geocode` 填。

## 路书里的写法（roadbook.md）
```
- **涠霖甜品（大学路店）**：4.6 · 2134 条 · 20 元，厦门大学片区甜品榜第 1 名。大学路 91 号 C104，在巷子里。查询当天 12:30 开门。
  - 11-03 评价："……"（不超过 15 字）
```
顺序固定为"评分 · 评价数 · 人均"，再写地址、营业时间，最后是 1–2 条代表性评价。
