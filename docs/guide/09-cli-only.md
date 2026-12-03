# 09 · 只用命令行构建 · 命令速查

## 自己动手：只用命令行构建

不用 agent，也可以用样例数据直接构建一遍：

```bash
cp -r examples/xiamen-2026/trip trips/xiamen-2026
mkdir -p trips/xiamen-2026/site/art && cp examples/xiamen-2026/site/art/*.webp trips/xiamen-2026/site/art/
./bin/trip map all trips/xiamen-2026
./bin/trip web trips/xiamen-2026 && ./bin/trip bundle trips/xiamen-2026
open trips/xiamen-2026/dist/xiamen-2026.html
```

Windows PowerShell：
```powershell
Copy-Item -Recurse examples\xiamen-2026\trip trips\xiamen-2026
New-Item -ItemType Directory -Force trips\xiamen-2026\site\art | Out-Null
Copy-Item examples\xiamen-2026\site\art\*.webp trips\xiamen-2026\site\art\
bin\trip.cmd map all trips\xiamen-2026
bin\trip.cmd web trips\xiamen-2026; bin\trip.cmd bundle trips\xiamen-2026
start trips\xiamen-2026\dist\xiamen-2026.html
```

要做自己的行程，就按 `skills/trip-planner/references/itinerary_format.md` 写 `itinerary.json`：
- 图钉只写名字时，可以用 `trip geocode` 补坐标；
- 换地图风格，只要改 `map.theme`，可选的主题在 `tripkit/themes/`。整站配色会跟着变。

## 命令速查

| 命令 | 作用 |
|---|---|
| `trip init <dir>` | 新建行程目录 |
| `trip state <dir> [--stage S --note "..."]` | 查看或更新进度 |
| `trip weather <dir>` | 出发前 7 天以内取天气预报，更远的取过去 10 年同期均值并注明（Open-Meteo，免费、不需要密钥） |
| `trip doctor [--online]` | 检查环境：Python、依赖、Playwright、调研浏览器、网络，逐项 PASS / WARN / FAIL 并给出修复方法 |
| `trip qa <dir> [--only 375x812]` | 网页验收；传行程目录时自动起本地 http 服务（R-C5），`--only` 只跑一个尺寸 |
| `trip criteria draft\|render\|confirm <dir>` | 从偏好生成搜索标准草稿、生成确认页 `criteria.md`、用户同意后标记已确认（R-P9） |
| `trip geocode <dir>` | 给没有坐标的图钉补坐标（Nominatim） |
| `trip map fetch / render / routes / all <dir> [--days 1,5]` | 抓取数据 / 渲染地图 / 计算路线 / 全部 |
| `trip art prompts / ingest / post / qc / gallery <dir>` | 插画：导出 prompt / 导入 / 后处理 / 质检 / 审核图库 |
| `trip web <dir>` | 生成网页 |
| `trip bundle <dir>` | 生成离线单文件版 |
| `trip validate <dir>` | 数据一致性检查 |
| `trip compare <dir>` | 按阶段和厦门样例对比 |
| `trip pack <dir>` | 打包部署用的 zip |
| `trip build <dir> [--days 2,3]` | map + art post + web + bundle + validate 一次跑完；改了某几天时加 `--days`，只重画那几天的地图和路线（厦门实测：整份 21 秒，只重建一天 6 秒） |

---
← [修改行程与断点续跑](./08-revise-and-resume.md) · [目录](./README.md) · [常见问题 · 负责任地使用](./10-faq.md) →
