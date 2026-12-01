# trip-agent

**用任何 coding agent，规划一次像本地朋友帮你做的旅行**：在小红书、点点、大众点评、携程上做真实调研，筛掉营销帖和宰客店，选好酒店，排出路书，最后生成一个翻页地图网页（真实路线、景点卡片、可离线、可一键部署）。

效果样例：[厦门 5 天](https://xiamen-5days.netlify.app)（`examples/xiamen-2026/`）

> 中心主旨：**和 agent 无关**。Claude Code、Codex、Cursor、Gemini CLI、Cline、OpenCode 等，只要能读文件、跑命令，就能复现同样的效果。
> - 能力写在 Markdown 里（`skills/`、`agents/`）；
> - 确定性的步骤由脚本完成（`./cli/trip`）；
> - 进度保存在文件里（`trips/<slug>/state.json`），换 agent 或换会话都能接着做。

## 为什么和别的旅行 AI 不一样
- **用你自己的浏览器登录态**去看国内平台，像真人做攻略一样读帖子和评论区。
- **两边交叉核实**：小红书上的真实推荐，加上大众点评核实在营业，两个来源都通过才入选；营销帖、翻车店、宰客店都会被排除（`docs/RULES.md` · D 组）。
- **每条规则都来自真实项目里用户的纠正**：从行程逻辑、选酒店，到网页的每一个交互细节。

## 快速开始
```bash
git clone https://github.com/<you>/trip-agent && cd trip-agent
pip install -r requirements.txt                          # Python 3.10+
npm i -D playwright && npx playwright install chromium   # 可选：网页验收
./cli/trip --help
```
然后在仓库根目录打开你的 agent，对它说："帮我规划 12 月去泉州 4 天，两个人，喜欢老街和小吃"。agent 会读取 `AGENTS.md`，从偏好问卷开始，按阶段推进，每个确认点都会停下来问你。

## 浏览器（调研需要登录态）
| 方案 | 适合 | 主要优点 | 主要缺点 |
|---|---|---|---|
| **Ego Lite（推荐）** | 大多数人 | 用你自己的登录态，任务空间独立不打扰你，交接验证码顺手，读得快、省 token | 要额外安装（macOS / Windows），工具较新 |
| Computer use | agent 有屏幕操控能力 | 不用装东西，沿用日常浏览器的登录 | 慢、贵、容易点错，运行时占用你的屏幕，隐私暴露面大 |
| 内置浏览器 / Playwright / 扩展 | 手边就有 | 获取最容易，能直接读页面结构 | 通常要重新登录，更容易触发风控，扩展会和你抢标签页 |

详见 `browser/README.md`。三种方案共用同一套操作步骤，产出格式也一样。

## 景点模型图
四种生成方式：`api`（图像 API，全自动）、`browser`（用你已登录的 ChatGPT 网页）、`manual`（导出 prompt，你自己生成后导入）、`svg`（程序画，兜底）。统一画风提示词和风格母版在 `skills/trip-art/assets/`。

## 结构
| 目录 | 内容 |
|---|---|
| `AGENTS.md` | 所有 agent 的入口（`CLAUDE.md`、`GEMINI.md`、`.cursor/rules` 都指向它） |
| `skills/` | 9 个 skill：intake · research · hotel · planner · map · art · web · qa · deploy |
| `agents/` | 4 个角色：orchestrator · researcher · hotel-scout · builder |
| `tripkit/` + `cli/trip` | 地图渲染（maptoposter 风格）、真实路线、网页模板、单文件打包、插画处理、校验、验收 |
| `browser/` | 浏览器方案、各平台操作步骤、Ego Lite 脚本 |
| `adapters/` | Claude Code / Codex / Cursor / Gemini 的接入说明 |
| `docs/` | `RULES.md`（硬性规则）、`PLAN.md`（全过程复盘）、`SKILLS_AGENTS_PLAN.md`（设计方案）、`TESTING.md`（跨 agent 复现测试，`trip compare`） |

## 负责任地使用
- 只驱动你自己登录的浏览器账号。不提供任何绕过登录、验证码或风控的能力；遇到这些情况都会交给你处理。
- 不点赞、评论、发帖，不下单；引用只保留短摘录和链接。
- 网页公开部署会暴露你的出行日期和酒店，部署前会征求你的同意。

## 许可
MIT。地图主题和道路样式来自 [maptoposter](https://github.com/originalankur/maptoposter)（MIT），地图数据 © OpenStreetMap 贡献者（ODbL）。
