---
name: trip-criteria
description: Use right after trip-intake and before any searching. Translates the traveller's preferences into explicit search criteria per category (sights, meals, snacks, bars, cafes, hotels) — what to search, hard filters, scoring, allowed drop reasons, what NOT to use as a criterion, places that must be verified — each tagged with where it came from, then gets the traveller's confirmation. Produces criteria.json and criteria.md. Re-run when preferences change.
---

# trip-criteria · 搜索标准

## 目的
这个项目的核心：**把用户的需求清楚地翻译成搜索时的评价标准**。济南测试里的四个漏洞（明水古城、亮亮面馆、THANK BAR、奥体亚朵 S）都不是搜不到，而是 agent 搜索时用了自己的标准（榜单、不网红、离景点近），用户事先看不到。这一步把标准写下来，请用户确认，之后调研和选酒店都按它来，`trip validate` 也按它检查（R-P9）。

## 输入 / 输出
- 输入：`preferences.json`，以及用户在对话里说过的原话。
- 输出：
  - `criteria.json`：机器读的标准，结构见 `schemas/criteria.schema.json`；
  - `criteria.md`：给用户看、请用户确认的那一页，由 `trip criteria render` 从 JSON 生成，不手写。
- 完整示例：`examples/xiamen-2026/trip/criteria.md` 和同目录的 `criteria.json`。

## 流程
1. **生成草稿**：运行 `trip criteria draft trips/<slug>`。它从 `preferences.json` 和默认规则生成 `criteria.json` 和 `criteria.md`：
   - 只生成用户需要的品类。用户不喝酒就没有酒吧，不喝咖啡就没有咖啡馆，指定了酒店就只核实那几家。
   - "网红"的分数按 `photo_need` 从加减分表里取（R-D14）。
   - 用户没回答的项会变成"我的提议"（`proposals` 里的 `A*`），并在 `open_questions` 里列出要问用户的问题。
   - `must`（必去）写成景点的一条覆盖要求，由行程保证排进去；`seed`（一定核实）只用于用户点名的具体店和酒店，它们必须进调研候选。
   - 已有 `criteria.json` 时不会覆盖。
2. **补上用户的原话**：草稿只看得到 `preferences.json`。把用户在对话里说过、和搜索有关的话补进去：
   - 写进 `sources`，编号 `U1`、`U2`……，内容尽量用原话；
   - 每条据此新增或修改的标准，在 `from` 里引用它。

   例子：用户说"想吃烧烤"，就在正餐的 `coverage` 加一条"至少 1 顿烧烤"，`from: ["U3"]`。用户点名"焕新烧烤、陈氏肥蛤"，就写进正餐的 `seed`，表示这两家必须进候选去核实，能不能入选看核实结果。
3. **补搜索词**：按当地吃法和用户的说法补 `queries`。不要窄化成一个菜名，比如济南只搜"老店 羊肉串"，就漏掉了肥蛤配烧烤。
4. **写"我不会用的标准"**（`not_criteria`）：把你可能会自作主张的判断明确写出来，并在 `terms` 里写上排除理由里不该出现的词。例如酒吧写"网红打卡店"，酒店写"老城几公里内"。
5. **标出你自己定的东西**：用户没给具体数字、你替他定的，都写进 `proposals`（`A*`），并在 `open_questions` 里问一句。例子："近地铁"由你定成"步行 10 分钟以内"。这样它不会被当成用户的要求。
6. **生成页面给用户看**：运行 `trip criteria render trips/<slug>`，把 `criteria.md` 发给用户。请用户先回答"先确认"那几个问题，再看每类标准有没有不对的地方。
7. **按用户的回答修改**：把答案写回 `criteria.json`（比如 `photo_need` 改成 `answered`，删掉已回答的 `open_questions`），再 render 一次。
8. **确认**：用户说可以以后，运行 `trip criteria confirm trips/<slug>`。还有没回答的问题，或者有对不上的来源编号时，它会拒绝确认。然后运行 `trip state trips/<slug> --stage v1 --note "criteria confirmed"`。

## 规则
- 每条标准都必须写 `from`：`P*` 是 preferences 字段，`U*` 是用户原话，`D*` 是默认规则，`A*` 是你的提议（R-P9）。
- 不要从默认规则里删掉条目来迁就搜索结果。用户明确不同意某条默认规则时，改它，并在 `sources` 里记下用户的原话。
- 用户中途改了偏好（比如"不去芙蓉街小吃""想喝精酿"），先更新 `preferences.json` 和 `criteria.json`，再继续搜索。改动大时重新给用户确认。
- 调研和选酒店时：
  - 每个候选的 `score_breakdown` 用这里的 `signal` 作为说明；
  - drop 的理由不能用 `not_criteria` 里的词；
  - `seed` 里的每家都要进候选。

  `trip validate` 会以 `[R-P9]` 开头报出违反的地方。

## 常见坑（来自济南测试）
- 搜索词里写了"排除网红打卡店"，这是 agent 自己的审美，用户没要求过。
- 酒店"老城 2 公里内"是 agent 自己加的半径，用户只说了"安静、近地铁"。
- 用户点名的店（焕新烧烤、陈氏肥蛤、奥体西路亚朵 S）没有进候选。

## 检查清单
- [ ] `criteria.md` 已发给用户，"先确认"的问题都已回答
- [ ] 用户在对话里说过的相关原话都已写进 `sources`（`U*`），并被标准引用
- [ ] 每个品类都写了"我不会用的标准"
- [ ] `trip criteria confirm` 已执行，`confirmed: true`

## 参考
- `docs/RULES.md`：R-P9，以及标准里引用的默认规则 R-D5、R-D6、R-D11、R-D13、R-D14、R-P7、R-P8、R-H1、R-H4。
- `skills/trip-research/references/scoring.md`：本地特色信号和"网红"加减分的细则。
- `examples/xiamen-2026/trip/criteria.md`：厦门示例。
