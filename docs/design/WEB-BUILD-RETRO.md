# 网页开发专项复盘：问题与提速建议

> 范围：从 `trip map fetch` 到 `trip qa` 通过的整段网页构建（map → art → web → bundle → qa）。
> 样本：济南 2026 四日行程，2026-12-01 实际构建。
> 目的：**提速**（同样的构建从 ~2.5 小时压到 30 分钟以内）+ **规则优化**（把踩过的坑写成检查项）。


> **仓库现状说明（2026-12-01 合入主仓库时加）**：本文写于 DeepSeek harness 的测试副本。测试中它对 `tripkit/templates/page.tpl.html`、`skills/trip-research/SKILL.md`、`package.json` 做过的改动**未被采纳**，主仓库里这些文件仍是原版。文中提到的 `applyDay()`、"已在 `placePop()` 里改为…" 等描述的是测试副本，不是主仓库现状。优先级和字段以 `CHANGES-2026-12.md` 为准；后续方案见 `OPTIMIZATION-jinan-2026.md`。
---

## 1. 结论摘要

| 结论 | 说明 |
|---|---|
| 时间黑洞是**抓取**和**几何调试**，不是写页面 | 两次 `fetch` 合计约 24 分钟；竖屏相机和弹卡调试约 40 分钟 |
| 最贵的一类错误是**静默错误** | `fetch_bbox` 漏掉章丘，路线算成 0.3 公里，靠人眼发现 |
| 最耗时的一类浪费是**改错图层** | 用 `crop_params` / `frame_ll` 去修页面的相机行为，白试两轮 |
| QA 本身不慢，**重跑链路**慢 | 每次改数据都要 fetch→render→routes→web→bundle→qa 全跑 |

---

## 2. 耗时分布（实测，非估算）

| 阶段 | 实测 | 说明 |
|---|---|---|
| 依赖安装（venv + osmnx/geopandas） | ~4 min | 一次性 |
| Playwright + Chromium 下载 | ~2 min | 100.8 MiB |
| `trip map fetch` 第 1 次 | **529 s**（23,091 节点 / 58,788 边） | 北界漏掉章丘 |
| `trip map fetch` 第 2 次 | **923 s**（28,715 节点 / 73,165 边） | 补北界后重抓 |
| `trip map render` ×3（全量 / 局部） | ~3 min | 每次 5 张图，3000×2400 |
| `trip map routes` ×3 | ~1 min | 含一次绕行告警 |
| `trip web` + `trip bundle` ×5 | ~2 min | bundle 4.5–5.4 MB |
| `trip qa` ×6（4 尺寸） | **~15 min** | 每次 2–3 min |
| 竖屏相机 + 弹卡调试 | **~40 min** | 三轮模板修改，最终一项仍未解决 |
| 插画（ChatGPT） | ~15 min | 2 张都不可用 |

---

## 3. 问题清单

### 3.1 环境与工具链

| # | 现象 | 根因 | 当时的代价 | 建议 |
|---|---|---|---|---|
| E1 | 第一次 `trip map fetch` 秒退：`timeout: command not found` | macOS 无 GNU `timeout` | 白等一轮 | 文档/脚本改用 `perl -e alarm` 或直接不套 timeout；`trip` 内置超时 |
| E2 | `trip web` 报 `ModuleNotFoundError: pyproj` | 依赖装在 `.venv`，而 `bin/trip` 默认用系统 `python3`；忘了设 `TRIP_PYTHON` | 一次构建失败 + 排查 | `bin/trip` 检测到同目录 `.venv` 时自动使用；或在 `--help` 顶部打印当前解释器 |
| E3 | `npm` 报 `EPERM mkdir ~/.npm/_cacache` | 沙箱只允许写工作区 | 安装失败 | 文档写明 `npm_config_cache=$PWD/.npm-cache` |
| E4 | Playwright 下载默认落 `~/Library/Caches` | 同上 | 可能失败 | 文档写明 `PLAYWRIGHT_BROWSERS_PATH` |
| E5 | 每次 render 都打印「Matplotlib is building the font cache」 | `MPLCONFIGDIR` 不可写，缓存没落盘 | 每次多等数秒 | 在 `trip` 入口统一设 `MPLCONFIGDIR=<trip>/.cache/mpl` |
| E6 | 无法用 `ps` 看进程 | 沙箱拒绝 `/bin/ps` | 只能靠 `job_output` 猜进度 | 抓取时按节点数**定期打印进度**（osmnx 支持 log 回调） |

### 3.2 数据与几何（最贵的一类）

| # | 现象 | 根因 | 当时的代价 | 建议 |
|---|---|---|---|---|
| G1 | Day 3 路线显示 0.3 公里，实际 2.6 公里 | `fetch_bbox` 北界 36.695，两个图钉在 36.6967 / 36.7203，**在抓取范围外**，吸附到边界同一节点 | **重抓 923 秒** + 全链路重建 | `fetch()` 抓取前断言「所有图钉 ∈ fetch_bbox」，越界直接报错并列出图钉号 |
| G2 | 广源居坐标落到**合肥**、亮亮面馆落到**沧州** | Nominatim 无界回退；小店命中率低 | 数据污染，发现后手改 | `geocode_missing` 加约束：必须落在城市 bbox 内、离其他图钉 < 50 km，否则拒收并打印候选 |
| G3 | 点评门店页拿不到经纬度 | 坐标在 App 端，网页只给 POI id | 只能退到街道级 | 支持高德/百度地理编码（key 走环境变量） |
| G4 | 街道级坐标导致「有趣咖啡 → 百花洲」绕行 5.36 倍 | 坐标落在胡同口，步行网不连通 | 地图上出现一条绕圈路线 | ①同一天内相互距离 < 300 m 的图钉，允许用 `routes.via` 调整；②`validate` 对同日内 < 300 m 的点做连通性检查 |
| G5 | 改 `map.bbox` 后要全量重建 | `fetch`→`render`→`routes`→`web`→`bundle`→`qa` 强耦合 | 每轮 ~20 分钟 | 见 4.1 的增量构建 |

### 3.3 模板与页面行为

| # | 现象 | 根因 | 当时的代价 | 建议 |
|---|---|---|---|---|
| P1 | 竖屏（375×812）Day 2 六个图钉露出三个 | 世界画布 6000×1581（长宽比 3.8:1）太扁；竖屏下 `vh/s > H`，`cover()` 把 `cam.y` 钉死在边界，`applyDay()` 上移无效 | 三轮修改、仍未解决 | 竖屏时**按当天图钉包围盒重算世界高度**（或按天生成独立的投影），不要复用总览画布 |
| P2 | 762×842 下 Day 3 弹卡压住路线 | 弹卡 255×212、自由区约 373×830，路线纵穿整个高度；横向任何位置都覆盖 x≈190 | 三轮修改、仍未解决 | 窄屏（< 900 px）弹卡宽度自适应到自由区 45%、高度 30%；遮挡改为**连续扣分** |
| P3 | 用 `crop_params` / `frame_ll` 修「图钉被卡片挡」无效 | 这两个字段只影响**渲染出的底图**，不影响页面的相机 | 白试两轮 | 在 `itinerary_format.md` 里明确写：`frame_ll` / `crop_params` **不改相机**；相机行为由模板决定 |
| P4 | 弹卡位置打分在矢量层未加载时等于没算 | `popPts` 在 hover 时缓存，若 vec 还没 fetch 完就是空数组 | 一轮无效修改 | 在 `placePop()` 里改为「为空则实时采样」（测试副本里试过，主仓库未采纳，需重新实现）；建议顺手加 `console.warn` 便于排查 |
| P5 | 模板是**共用文件**，改一次影响所有行程 | `tripkit/templates/page.tpl.html` | 每次都要自证无回归 | 改动清单化：每次改模板，先写「改了哪个行为、影响哪些行」，qa 跑全尺寸并在交付说明里列出 |

### 3.4 验收

| # | 现象 | 根因 | 建议 |
|---|---|---|---|
| Q1 | `trip qa` 默认用 `file://`，`day1.vec.json` 加载失败 | Chromium 禁止 file 协议 fetch | 检测到 file:// 时自动起临时 http server 并在结束时关闭；或直接提示 `--url` |
| Q2 | 失败信息「day 3: all pins visible… 1/2」不给定位 | 只报数量 | 输出被挡图钉的序号、屏幕坐标、卡片顶边，方便一眼定位 |
| Q3 | 每次改动都要全尺寸重跑（~2.5 min） | 没有单尺寸开关 | 加 `--only 375x812`，改完先跑单尺寸，最后再全量 |
| Q4 | 临时 http server 需要手动起/kill | 无内建 | 见 Q1 |
| Q5 | 验收报告只在终端，事后难追溯 | 需要 `--out` | 默认写 `trips/<slug>/qa.md` 并附时间戳 |

### 3.5 插画（`art` 阶段）

| # | 现象 | 根因 | 建议 |
|---|---|---|---|
| A1 | 第 1 张直接复制风格母版（厦门栈桥） | 母版牵引过强 | 第一张先做「是否复制母版主体」的人工判断，是则**去掉附件**、只用文字 prompt 重试 |
| A2 | 第 2 张主体对了，但是正面立面、白底、带水面倒影 | 等轴测约束没压住；prompt 里"禁倒影"被忽略 | 把「等轴测 + 透明底 + 无倒影」三条提炼成**首句**，并从 style_prompt 里去掉"厦门"字样 |
| A3 | 出图 → 下载 → 入库链路手工拼 | 没有一条命令 | `trip art grab --from-browser`：截图/下载/命名/落 `art/inbox/` 一步到位 |

---

## 4. 提速方案

### 4.1 增量构建（收益最大）

**现状**：任何数据改动都要走全链路，单轮约 20 分钟（含抓取）。

**建议**：

1. `trip build --days 2,3`：只重跑受影响天的 render / routes / web / bundle。
2. **抓取缓存命中判断**：`fetch()` 先比对 `build/meta.json` 的 bbox 与当前图钉范围，覆盖就跳过（省 9–15 分钟）。
3. `trip build --check`：只做校验（坐标、bbox、绕行、字段完整性），不渲染。
4. `trip web --watch`：改 `itinerary.json` 自动重建 + 自动跑单尺寸 qa。

**预期**：数据层小改从 ~20 min 降到 **1–2 min**。

### 4.2 预检（把环境问题一次问清）

新增 `trip doctor`，输出一张表：

```
python        .venv/bin/python 3.12.2   ✔
deps          osmnx 2.2.0 / geopandas 1.2.0  ✔
MPLCONFIGDIR  trips/<slug>/.cache/mpl    ✔
playwright    chromium-headless 1255     ✔
http server   可自动启动                  ✔
```

**预期**：消掉 E1–E6 这类「白等一轮」。

### 4.3 QA 提速

| 改动 | 收益 |
|---|---|
| `--only 375x812` | 单次 2.5 min → 40 s |
| 内建 http server（自动起停） | 省掉手工起服/kill，消除 file:// 误报 |
| 失败项输出坐标与图钉号 | 定位时间从"再跑一轮量坐标"降到 0 |
| 报告默认落盘带时间戳 | 可对比历史，不用重跑 |

### 4.4 几何自检

新增 `trip map check`（不渲染，纯计算）：

- 每个图钉是否在 `fetch_bbox` 内
- 同日相邻图钉是否落在同一连通分量（发现 G4 那种 5.36 绕行）
- 当天图钉包围盒的长宽比，与目标设备（竖屏/横屏）是否冲突（提前发现 P1 那种必然失败的取景）
- 预估相机范围是否会撞上 `cover()` 边界（P1 的直接原因）

**预期**：把「跑完 QA 才发现取景不对」提前到「渲染前 3 秒」。

---

## 5. 规则优化（可直接进 `docs/RULES.md`）

> 编号沿用 RULES.md 现有分组，不新开命名空间：D=数据、V=视觉与交互、C=协作与交付、A=插画。

- **R-D15**：`fetch_bbox` 必须覆盖全部图钉；`fetch()` 在越界时**直接失败**，不得静默吸附到边界。
- **R-D16**：任何坐标写入前必须校验「城市内 + 距其他图钉 < 50 km」；街道级坐标必须在 `geo_src` 里显式标注「街道级」。
- **R-V13**：`frame_ll` / `crop_params` 只影响底图，**不得用来修页面的相机或图钉遮挡**；这类问题在模板层解决。
> 实现时（2026-12-02）R-V14、R-V15 的最终定义以 `docs/RULES.md` 为准：竖屏改为"露出地图的区域留在地图内、被卡片挡住的部分可超出边界"，窄屏弹卡改为"地图上找不到不压路线的位置时浮到行程卡上"。下面两条是当时的草案。

- **R-V14**：竖屏取景必须按当天图钉包围盒计算，**禁止复用总览画布的世界高度**（P1 的根因）。
- **R-V15**：窄屏弹卡尺寸必须随自由区自适应（宽 ≤ 自由区 45%），且遮挡路线按**连续长度**扣分，不按二值。
- **R-C5**：`trip qa` 必须跑在 http 上；`file://` 下的结果不得作为验收依据（矢量层会缺失）。
- **R-C6**：改动 `tripkit/templates/page.tpl.html` 视为**公共资产变更**，必须单独提交，附「改动行为 / 影响范围 / 全尺寸 qa 结果」。
- **R-A5**：插画第一张必须先做「是否复制母版主体」的判断，确认后再批量。

---

## 6. 网页阶段专用检查清单

- [ ] `trip doctor` 全绿（解释器、依赖、缓存目录、playwright）
- [ ] 所有图钉都在 `fetch_bbox` 内（`trip map check`）
- [ ] 同日相邻图钉在同一连通分量，或已写 `routes.via`
- [ ] 当天图钉包围盒长宽比与目标设备不冲突
- [ ] `trip qa` 跑在 http:// 上，4 个尺寸都有报告
- [ ] 失败项已定位到具体图钉/坐标，不是只有「1/2」
- [ ] 改过模板的话：改动清单 + 全尺寸回归写在交付说明里
- [ ] `dist/*.html` 单文件能离线打开，且矢量层不依赖外部请求

---

## 7. 可复现命令（本次实际用过的）

```bash
# 环境（沙箱内必须把缓存指到工作区）
mkdir -p .cache/mpl
export MPLCONFIGDIR=$PWD/.cache/mpl
export TRIP_PYTHON=$PWD/.venv/bin/python

# 依赖
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
npm_config_cache=$PWD/.npm-cache npm i -D playwright
PLAYWRIGHT_BROWSERS_PATH=$PWD/.pw-browsers npx playwright install chromium

# 构建
./bin/trip map fetch   trips/jinan-2026
./bin/trip map render  trips/jinan-2026
./bin/trip map routes  trips/jinan-2026
./bin/trip web         trips/jinan-2026
./bin/trip bundle      trips/jinan-2026

# 验收（必须跑在 http 上）
(cd trips/jinan-2026/site && python3 -m http.server 8788 &)
PLAYWRIGHT_BROWSERS_PATH=$PWD/.pw-browsers ./bin/trip qa http://127.0.0.1:8788 --out trips/jinan-2026/qa.md
```

---

## 8. 一句话

网页这部分的慢，**不是渲染慢，是返工慢**：抓错范围返工一次 15 分钟，改错图层返工两轮 20 分钟，跑全尺寸 QA 六次 15 分钟。
把这三件事变成「渲染前 3 秒就能发现」（4.4 的自检）和「改一天只重建一天」（4.1 的增量），整体能从 ~2.5 小时压到 30 分钟量级。
