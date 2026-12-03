# AGENTS.md · trip-agent

这是给所有 coding agent（Claude Code、Codex、Cursor、Gemini CLI、Cline、OpenCode……）的统一入口。

## 核心原则
**把用户的需求清楚地翻译成搜索时的评价标准。** 开始搜索前，先用 trip-criteria 生成每个品类的搜索标准，标明每条来自用户、默认规则还是你自己的提议，请用户确认（R-P9）。搜索和筛选都按这份标准来，不要用你自己的标准（榜单排名、"不网红"、"离景点近"）替用户做判断。

## 你要做什么
用户给出目的地、日期和偏好后，你要：
1. 调研真实的本地推荐（小红书、点点、大众点评、携程）；
2. 选酒店；
3. 排出路书；
4. 做出一个翻页地图网页（真实路线、景点卡片、单文件离线版），用户要的话再部署上线。

效果标准写在 `docs/RULES.md` 和每个 skill 的检查清单里，`trip validate` 和 `trip qa` 会自动检查。按这次用户的需求做，不要照搬别的行程。

## 开始前必读
1. `docs/RULES.md`：硬性规则，每一条都来自真实项目里用户的纠正。
2. `agents/trip-orchestrator.md`：阶段状态机。你就是主控；如果你的工具不支持子 agent，就按顺序依次扮演 researcher、hotel-scout、builder。
3. 每个阶段开始前，读 `skills/<name>/SKILL.md`。

## 运行环境
- **第一次用，先装环境，只跑一条命令**：macOS / Linux 运行 `./bin/setup`，Windows 运行 `bin\setup.cmd`。
  - 还没有仓库时先下载：有 git 就 `git clone https://github.com/casper-jh-chang/trip-agent.git`，放在路径里没有空格和中文的地方（比如 `~/code`、`C:\code`）；没有 git 就下载 `https://github.com/casper-jh-chang/trip-agent/archive/refs/heads/main.zip` 解压。
  - 它会自己装 Python、建 `.venv`、装依赖，国内网络自动换镜像，网页验收用电脑自带的 Edge 或 Chrome，全程不需要用户按键，可以重复运行。不要自己照着文档一步步装，也不要改系统设置。
  - 最后一行是"装好了"就开始干活。有 FAIL 时，把最后 20 行原样告诉用户，再按 `docs/guide/01-install.md` 的排错表处理。
  - 跟用户说人话，比如"正在准备工具，大约 5 分钟"，不要把命令和报错细节甩给用户，除非要用户动手。
- **Windows**：文档和 skill 里的 `./bin/trip <命令>` 一律换成 `bin\trip.cmd <命令>`（PowerShell 和 cmd 都能用；Git Bash 里照写 `./bin/trip`）。不用设置 `PYTHONUTF8` 或 `chcp`，`trip` 读写和输出都固定 UTF-8。macOS 专有的命令（`open`、`cp -r`）换成 PowerShell 的 `start`、`Copy-Item -Recurse`。
- 之后每次开工前运行 `./bin/trip doctor`，缺什么就重跑一次 setup；还缺的东西如实告诉用户，不要编造结果。
- 所有确定性的步骤都通过 `./bin/trip <命令>` 完成，用 `./bin/trip --help` 查看全部命令。同一份数据，不管哪个 agent 来跑，结果都一样。
- 浏览器（调研时需要登录态）：见 `skills/trip-browser/SKILL.md`。推荐 Ego Lite，也可以用 computer use 或你自带的浏览器。
- 状态记录在 `trips/<slug>/state.json`。换一个会话或换一个 agent，先运行 `./bin/trip state trips/<slug>`，再接着做。

## 不可违反
- 不替用户输入密码，不点赞、评论、发帖，不下单；遇到登录或验证码就交给用户（R-D1、R-D2）。
- 不编造数字和链接；拿不准的事实不写（R-D3）。
- 大的改动先复述需求、给出示例，等用户确认后再实施（R-C1）。
- 改完要跑 `trip validate` 和 `trip qa`，并如实汇报结果（R-C2）。
- 公开部署前，必须征得用户明确同意（R-C4）。

## 目录
```
skills/      11 个 skill：intake criteria research hotel planner map art web qa deploy browser
agents/      4 个角色（带 frontmatter，可直接作为子 agent）：orchestrator researcher hotel-scout builder
tripkit/     确定性代码（地图、路线、网页模板、主题、打包、插画、校验、验收、对比）
bin/         trip 命令（Windows 用 trip.cmd）、install-skills
schemas/     数据格式定义
examples/    厦门样例（展示和开发测试用，规划时不用参考）
docs/        guide/ 使用教程 · harness/ 各 agent 接入 · RULES.md 硬性规则 · design/ 设计与测试
trips/       你的行程（已被 gitignore）
```
