# 跨 agent 复现测试

目标：用一个**不是 Claude** 的 agent（这次用 DeepSeek harness），只依靠仓库里的 `AGENTS.md`、skills 和 `./bin/trip`，从头复现厦门这次的效果；再用 `trip compare` 逐个阶段对比，找出差距出在哪一步，据此修改 skills。

## 准备
1. 安装并配置好 agent（DeepSeek harness），工作目录设为仓库根目录。
2. 安装依赖：按 `docs/guide/01-install.md` 的 macOS 或 Windows 一节装好，`trip doctor` 没有 FAIL。Windows 上开场白里加一句"文档里的 `./bin/trip` 一律改用 `bin\trip.cmd`"。
3. 浏览器：最好装 Ego Lite，并在里面登录小红书、大众点评、携程。如果 agent 没法用浏览器，调研阶段会退化为"用户手动提供链接和摘要"，这本身也是测试的一部分，需要记录下来。

## 测试 A：完整流程（从偏好问卷开始）
把下面这段话原样发给 agent：

> 请读 AGENTS.md，按流程帮我规划一次旅行，行程目录用 trips/xiamen-ds。
> 2026-12-25 到 12-29，济南飞厦门，高崎机场进出，第一天中午到。两个人，朋友。我现在在芝加哥。
> 预算不限。喜欢城市文艺、本地美食、拍照，想去鼓浪屿、环岛路骑行、海边看日落。
> 吃饭只要本地人、居民区里的地道店，不要营销帖和宰客店。喝酒，喜欢有装修风格、味道好的小酒馆和海边 bar。
> 酒店已经定了：12/25、12/26 住亚朵见野沙坡尾海景店，12/27、12/28 住厦门航空费尔蒙。
> 不喜欢铁路文化公园。要网页、要离线版，景点模型图用 manual 方式（我自己生成）。

过程中 agent 问到的问题，都按 `examples/xiamen-2026/trip/preferences.json` 的内容回答。到插画环节时，让 agent 运行 `trip art prompts` 后先暂停；然后把 `examples/xiamen-2026/site/art/` 拷到 `trips/xiamen-ds/art/inbox/` 当作"用户生成的图"，再让它继续。

## 测试 B：只测构建（排除调研的随机性）
> 请读 AGENTS.md。把 examples/xiamen-2026/trip 复制到 trips/xiamen-build，把 examples/xiamen-2026/site/art/*.webp 放进 trips/xiamen-build/site/art/，然后按 trip-builder 角色构建地图、网页和单文件版，并跑 validate 和 qa。

## 对比与记录
```bash
./bin/trip compare trips/xiamen-ds        # 生成 trips/xiamen-ds/qa/compare.md
./bin/trip qa trips/xiamen-ds             # 生成 trips/xiamen-ds/qa/report.md
```
另外人工记录以下几项：
- agent 有没有读 `AGENTS.md`、`RULES.md` 和各个 SKILL.md；
- 哪些步骤卡住了、哪里理解错了；
- 有没有违反规则（比如编造数字、点赞、不经同意就推进到下一步）；
- token 用量和总耗时；
- 生成的路书和网页，与厦门版相比主观上差在哪里。

把 `compare.md`、`report.md` 和这份人工记录交回来，我们据此修改 skills（每一处修改都要对应一条记录）。

## 回归用例（来自 2026-12 济南测试）

济南测试的数据放在 `tests/fixtures/jinan-2026/`，下面的用例都写成了离线的 pytest（`tests/test_candidate_rules.py`），运行 `pytest` 就会跑。编号对应 `docs/design/CHANGES-2026-12.md` 第 7 节。

| # | 场景 | 期望 | 状态 |
|---|---|---|---|
| 1 | `visit.first_time = false`，某天 2 个地标 | `[R-P7]` 警告，指出是哪一天 | 已自动化 |
| 2 | 没问是否第一次来、出片需求，也没写 assumptions | `[R-P7]` 警告；写进 assumptions 后不再报 | 已自动化 |
| 3 | `photo_need = high`，正餐因"网红"被排除 | `[R-D14]` 警告 | 已自动化 |
| 4 | 调研缺 far 层，路书没写原因 | `[R-P8]` 警告；路书写了"远郊：这层没有，原因是……"后不再报 | 已自动化 |
| 5 | 午饭位只有连锁店 | `[R-D13]` 警告，指出是哪天哪顿 | 已自动化 |
| 6 | 酒吧因"网红"被排除 | `[R-D14]` 警告；理由是客流或出品时不报 | 已自动化 |
| 7 | 酒店短名单只有 1 个片区 | `[R-H4]` 警告（用户指定酒店时不报） | 已自动化 |
| 8 | 房价没有查询日期 | `[R-H4]` 警告 | 已自动化 |
| 9 | 图钉在 `fetch_bbox` 外 | `trip map fetch` 直接失败并列出图钉号 | M4（T1） |
| 10 | 地理编码结果跨城（济南的店定到合肥） | 拒收并打印候选 | M4（T3） |
| 11 | 375×812 打开 Day 2 | 全部图钉在卡片上方 | M5（T7） |
| 12 | 762×842 打开 Day 3 并悬停 | 弹卡不压住高亮路线 | M5（T8） |

用例 1–8 只能证明 `validate` 会报警。agent 在调研时有没有真的按规则做（比如真的铺开三层候选、真的去找本地特色），要靠下一次真实行程测试，用上面"对比与记录"的方法人工检查。
