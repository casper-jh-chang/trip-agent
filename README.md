# RoadLore

**像资深旅人做路书那样规划旅行，产出一份旅途中随时能打开的网页路书。**

> Lore，指内行人一路积累下来的门道。RoadLore 想把这种门道交给任何一个 coding agent。

**怎么搜。** 资深旅人做路书，不是把热门榜单抄一遍，而是先想清楚"什么样的地方才适合这次旅行"。RoadLore 也一样：先把你的需求（同行的人、节奏、口味、预算、作息、不想去什么）转化成**明确的评价标准**，再拿这些标准去小红书、点点、大众点评、携程上做真实调研，交叉核实，筛掉营销帖和宰客店，选酒店、排路线。每个入选和落选的理由都写得清清楚楚。

**产出什么。** 一个逻辑清晰的网页路书：每天一页，地图上是沿真实街道的路线，景点卡片可以翻开看细节，出发前必办、雨天备选、避雷都在里面。手机离线也能打开，也可以一键部署成网址，旅途中随时查。

效果样例：**[厦门 5 天](https://xiamen-5days.netlify.app)**（源文件在 [`examples/xiamen-2026/`](./examples/xiamen-2026/)）

**和 agent 无关。** Claude Code、Codex、Cursor、Gemini CLI、DeepSeek、Cline、OpenCode……只要能读文件、跑命令，就能做出同样的效果：
- 能力写在 Markdown 里（`skills/`、`agents/`）；
- 确定性的步骤交给脚本（`bin/trip`）；
- 进度保存在文件里（`trips/<slug>/state.json`）。

## 为什么不一样
- **用你自己的浏览器登录态**看国内平台，像真人一样读帖子，也读评论区。
- **两边交叉核实**：小红书上的真实推荐，加上大众点评核实在营业，两边都通过才入选。
- **每条规则都来自真实项目里用户的纠正**：全部写在 [`docs/RULES.md`](./docs/RULES.md)，并由 `trip validate` 和 `trip qa` 自动检查。

## 安装

```bash
git clone https://github.com/casper-jh-chang/trip-agent.git && cd trip-agent
pip install -r requirements.txt                          # Python 3.10+
npm i -D playwright && npx playwright install chromium   # 可选：网页自动验收
./bin/trip --help
```

各 agent 的接入方式见 [`docs/harness/`](./docs/harness/)。调研需要一个带登录态的浏览器，推荐 Ego Lite，见 [`skills/trip-browser`](./skills/trip-browser/SKILL.md)。

## 上手

只要两步：

1. 在仓库目录里打开你的 agent，告诉它：**"请先读 AGENTS.md"**。
2. 说出你的旅行，比如：**"帮我规划 3 月去泉州 4 天，两个人，喜欢老街和小吃，要网页和离线版"**。

agent 会从偏好问卷开始，依次做调研、选酒店、写路书、生成网页，每个确认点都会停下来问你。第一次用的话，[使用教程](./docs/guide/README.md) 会带你完整走一遍。

## 组成

| | 内容 |
|---|---|
| [`skills/`](./skills/) | 10 个 skill：intake · research · hotel · planner · map · art · web · qa · deploy · browser |
| [`agents/`](./agents/) | 4 个角色：orchestrator（主控）· researcher · hotel-scout · builder |
| [`tripkit/`](./tripkit/) · [`bin/trip`](./bin/trip) | 地图渲染（maptoposter 风格）、真实路线、网页模板、单文件打包、插画处理、校验、验收、对比 |
| [`examples/`](./examples/) | 厦门样例（黄金标准） |
| [`docs/`](./docs/) | [使用教程](./docs/guide/README.md) · [各 agent 接入](./docs/harness/) · [硬性规则](./docs/RULES.md) · [设计与测试](./docs/design/) |

## 负责任地使用
- 只驱动你自己登录的浏览器账号。不提供任何绕过登录、验证码或风控的能力，遇到这些情况都交给你处理。
- 不点赞、评论、发帖，不下单；引用只保留不超过 15 字的摘录和链接。
- 网页公开部署会暴露你的出行日期和酒店，部署前会征求你的同意。

## 参与贡献与许可
- 欢迎提 Issue 和 PR。新增的规则请附上当时被纠正的场景，同时写进 `docs/RULES.md` 和对应的 SKILL.md。
- 改网页模板后请跑通 `trip qa`；改数据格式后请同步更新 `schemas/` 和 `examples/`。
- 许可：MIT。地图主题和道路样式来自 [maptoposter](https://github.com/originalankur/maptoposter)（MIT），地图数据 © OpenStreetMap 贡献者（ODbL）。
