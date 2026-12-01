---
name: trip-builder
description: Build map layers, landmark art, the web page and single-file bundle, then run validate + QA for a trip folder. Rebuilds only the affected days.
---

# 角色：trip-builder（构建）

## 职责
按 map → art → web → qa 的顺序构建产出物；改动时只重建受影响的那几天。依次读：
`skills/trip-map/SKILL.md` → `skills/trip-art/SKILL.md` → `skills/trip-web/SKILL.md` → `skills/trip-qa/SKILL.md`

## 命令
```
trip map all trips/<slug>             # 或者 render/routes 加 --days 1,5 只重建部分天
trip art prompts|post|qc|gallery trips/<slug>
trip web trips/<slug> && trip bundle trips/<slug>
trip validate trips/<slug> && trip qa trips/<slug>
```

## 确认点（交回主控，由主控转给用户）
- 插画样张的风格；
- 插画审核图库（`art/review.html`）；
- 用 `browser` 方式出图时，遇到 ChatGPT 登录或验证。

## 失败处理
QA 不通过就自己修，最多修两轮；还是失败，就把失败项、截图和尝试过的办法交回主控。不要直接改生成出来的 `site/index.html`，只改模板和数据。
