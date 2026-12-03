# 更新记录

## 未发布

### Windows 支持
- 新增 `bin\trip.cmd`（PowerShell 和 cmd 都能用）和 `python -m tripkit`；`bin/trip` 在 Git Bash 里也能找到 Windows 的 `.venv\Scripts\python.exe`，并跳过微软商店的假 `python3`。
- 所有文件读写固定 UTF-8，命令输出固定 UTF-8：以前在中文 Windows（GBK）或英文 Windows（cp1252）上，`trip state`、`validate`、`compare` 打印中文会直接崩溃，部分 JSON 读写也可能乱码。
- matplotlib 缓存目录由 `trip` 自己设置，不管从哪个入口启动都不再每次重建字体缓存。
- `trip doctor` 认得 Windows 的 `.venv\Scripts`，不再误报"没有 .venv"。
- `.gitattributes` 固定换行：`bin/trip` 永远是 LF（CRLF 会让 Git Bash 报错），`.cmd` 是 CRLF。
- 新增 `bin\install-skills.cmd`（用目录联接，不需要管理员权限）。
- 安装教程拆成 macOS 和 Windows 两节，写明每一步、怎么验证和常见报错。
- CI 新增 Windows 任务：测试、各个入口（PowerShell、cmd、Git Bash）和网页验收；新增测试在 macOS / Linux 上模拟非 UTF-8 环境。

## 0.2.0 · 2026-12-02

来自两条输入：对照 [TripStar](https://github.com/1sdv/TripStar)，以及 DeepSeek 跑的济南 4 日真实行程测试（复盘见 `docs/design/`）。大白话版说明见 [`docs/design/PROGRESS-2026-12-01.md`](./docs/design/PROGRESS-2026-12-01.md)。

### 新增
- **搜索标准（R-P9）**：开始搜索前，把用户需求翻译成每类地方的搜索标准，标明来源，用户确认后才搜。命令 `trip criteria draft / render / confirm`，新 skill `trip-criteria`。
- **候选池检查**：`trip validate` 会报出替用户做判断的情况：没问是否第一次来和出片需求、缺近郊或远郊候选、某顿饭没有本地特色、因"网红"或"样本少"排除、酒店只看一个片区等（R-P7、R-P8、R-D11、R-D13、R-D14、R-H4）。
- `trip weather`：出发前 7 天以内用预报，更远用过去 10 年同期均值并注明（R-T7）。
- `trip doctor`：一次检查环境缺什么。
- `trip qa` 自动走本地 http 服务，`--only` 单尺寸检查，失败时写明是哪个图钉。
- `trip build --days`：只重建某几天的地图。
- 结构化预算：每项写数字，合计自动算（R-D17）。
- Docker 镜像（可选的安装方式，暂不发布）。
- 离线测试和 CI：用厦门、济南两份真实行程做回归样本。

### 修复
- 图钉超出地图数据范围时不再悄悄算出错误路线，直接报错并列出图钉（R-D15）。
- 地理编码结果落到别的城市时拒收（R-D16）。
- "不去的地方"区分一个地点和一整片街区，不再按名字一刀切。
- 手机竖屏时图钉被底部卡片挡住；窄屏时介绍卡压住路线（R-V14、R-V15）。
- 地图缓存换了环境读不出来时，给出看得懂的提示并自动重新下载。

### 规则和文档
- 偏好问卷追问跟着回答走，每轮标进度；本地特色按信号判断；"网红"按品类加减分；小吃甜品按酒吧咖啡计分。
- 不拿社媒照片当配图（R-A6）。
- 英文 README、贡献指南、PR 模板。

## 0.1.0 · 2026-12-01
- 第一版：10 个 skill、4 个角色、`tripkit` 和 `bin/trip`、厦门黄金样例、跨 agent 测试方法。
