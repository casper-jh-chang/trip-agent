# trip-agent

[English](./README_en.md) · 中文

**用任何 coding agent，像本地朋友帮你做攻略那样规划一次旅行。**

它在小红书、点点、大众点评、携程上做真实调研，筛掉营销帖和宰客店；帮你选酒店、排路书；最后生成一个翻页地图网页：沿真实街道的路线、可以翻开的景点卡片、手机离线可用，还能一键部署。

效果样例：**[厦门 5 天](https://xiamen-5days.netlify.app)**（源文件在 [`examples/xiamen-2026/`](./examples/xiamen-2026/)）

**和 agent 无关。** Claude Code、Codex、Cursor、Gemini CLI、DeepSeek、Cline、OpenCode……只要能读文件、跑命令，就能做出同样的效果：
- 能力写在 Markdown 里（`skills/`、`agents/`）；
- 确定性的步骤交给脚本（`bin/trip`）；
- 进度保存在文件里（`trips/<slug>/state.json`）。

## 为什么不一样
- **先把你的需求翻译成搜索标准，你确认了才开始搜**：每条标准都写明来自你说的话、默认规则，还是 agent 自己的提议；agent 不会用"榜单排名""不网红""离景点近"这些自己的标准替你做判断。
- **用你自己的浏览器登录态**看国内平台，像真人一样读帖子，也读评论区。
- **两边交叉核实**：小红书上的真实推荐，加上大众点评核实在营业，两边都通过才入选。
- **每条规则都来自真实项目里用户的纠正**：全部写在 [`docs/RULES.md`](./docs/RULES.md)，并由 `trip validate` 和 `trip qa` 自动检查。

## 安装

macOS / Linux：
```bash
git clone https://github.com/casper-jh-chang/trip-agent.git && cd trip-agent
python3 -m venv .venv && .venv/bin/pip install -e .     # Python 3.10+
(cd tripkit/qa && npm i && npx playwright install chromium)   # 可选：网页自动验收
./bin/trip doctor                                        # 检查环境缺什么
```

Windows（PowerShell）：
```powershell
git clone https://github.com/casper-jh-chang/trip-agent.git; cd trip-agent
py -3.12 -m venv .venv; .venv\Scripts\python -m pip install -e .
cd tripkit\qa; npm i; npx playwright install chromium; cd ..\..   # 可选：网页自动验收
bin\trip.cmd doctor                                     # 检查环境缺什么
```
Windows 上把文档里的 `./bin/trip` 换成 `bin\trip.cmd`。每一步的详细说明和常见报错见 [安装教程](./docs/guide/01-install.md)（macOS 和 Windows 分开写）。

不想在电脑上装地图依赖，也可以用 Docker 跑构建步骤，见 [用 Docker 运行](./docs/guide/11-docker.md)。

各 agent 的接入方式见 [`docs/harness/`](./docs/harness/)。调研需要一个带登录态的浏览器，推荐 Ego Lite，见 [`skills/trip-browser`](./skills/trip-browser/SKILL.md)。

## 上手

只要两步：

1. 在仓库目录里打开你的 agent，告诉它：**"请先读 AGENTS.md"**。
2. 说出你的旅行，比如：**"帮我规划 3 月去泉州 4 天，两个人，喜欢老街和小吃，要网页和离线版"**。

agent 会从偏好问卷开始，依次做调研、选酒店、写路书、生成网页，每个确认点都会停下来问你：

```mermaid
flowchart LR
  A[问你的偏好] --> B[定搜索标准<br/>你确认后才开始]
  B --> C[排每天的骨架]
  C --> D[调研和选酒店]
  D --> E[自动检查]
  E --> F[地图网页]
```
第一次用的话，[使用教程](./docs/guide/README.md) 会带你完整走一遍。

## 组成

| | 内容 |
|---|---|
| [`skills/`](./skills/) | 11 个 skill：intake · criteria · research · hotel · planner · map · art · web · qa · deploy · browser |
| [`agents/`](./agents/) | 4 个角色：orchestrator（主控）· researcher · hotel-scout · builder |
| [`tripkit/`](./tripkit/) · [`bin/trip`](./bin/trip) | 地图渲染（maptoposter 风格）、真实路线、网页模板、单文件打包、插画处理、校验、验收、对比 |
| [`examples/`](./examples/) | 厦门样例（黄金标准） |
| [`docs/`](./docs/) | [使用教程](./docs/guide/README.md) · [各 agent 接入](./docs/harness/) · [硬性规则](./docs/RULES.md) · [设计与测试](./docs/design/) |

## 负责任地使用
- 只驱动你自己登录的浏览器账号。不提供任何绕过登录、验证码或风控的能力，遇到这些情况都交给你处理。
- 不点赞、评论、发帖，不下单；引用只保留不超过 15 字的摘录和链接。
- 网页公开部署会暴露你的出行日期和酒店，部署前会征求你的同意。

## 参与贡献与许可
- 欢迎提 Issue 和 PR，做法见 [CONTRIBUTING.md](./CONTRIBUTING.md)，更新记录见 [CHANGELOG.md](./CHANGELOG.md)。
- 许可：MIT。地图主题和道路样式来自 [maptoposter](https://github.com/originalankur/maptoposter)（MIT），地图数据 © OpenStreetMap 贡献者（ODbL）。
