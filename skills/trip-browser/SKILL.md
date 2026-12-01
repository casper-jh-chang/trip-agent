---
name: trip-browser
description: Use whenever a trip-agent step needs a browser with the traveller's own logins (research on Xiaohongshu/点点/Dianping, hotels on Ctrip, ChatGPT image generation, Netlify Drop). Explains the three browser options (Ego Lite recommended, computer use, built-in browser/Playwright) with pros and cons, the login hand-off rule, and per-platform procedures.
---

# trip-browser · 浏览器方案

调研（trip-research）、选酒店（trip-hotel）、`browser` 出图（trip-art）和 Drop 部署（trip-deploy）都要用浏览器。国内平台（小红书、点点、大众点评、抖音、携程）的内容大多要登录才能看全，这正是本项目和其他旅行 AI 拉开差距的地方。

三种方案共用同一套操作步骤（`references/`）和同一份输出格式，产出没有差别，只是效率和需要人工介入的程度不同。**推荐 Ego Lite。**

| 方案 | 怎么接入 | 优点 | 缺点 |
|---|---|---|---|
| **Ego Lite（推荐）** | 安装 Ego Lite，在里面把各个平台各登录一次；agent 通过 `ego-browser` 命令行操作（`scripts/ego-lite/`，说明见 `references/ego-lite.md`） | ① 用的是你自己的真实登录态，各平台只需登录一次；② 每个任务有独立的任务空间，不打扰你日常浏览，你也能随时看到 agent 在做什么；③ 有"交给用户 / 接回控制"的机制，处理扫码登录和验证码最顺；④ 按页面结构读取文字，又快又省 token，适合批量读帖子和评论；⑤ 任何能跑命令的 agent 都能用 | ① 要额外安装，目前支持 macOS 和 Windows；② 工具较新、资料少，接口升级时脚本要跟着改；③ 平台风控依然存在，需要限速 |
| **Computer use（屏幕操控）** | 用 agent 自带的 computer use 能力，直接操作你日常用的浏览器（`references/computer-use.md`） | ① 不用装新工具，直接沿用日常浏览器里已有的登录态；② 什么应用都能操作，包括只有 App 才有的内容 | ① 靠截图和坐标点击，又慢又贵；② 容易点错，批量读帖子和评论很吃力；③ 运行期间占用你的屏幕和鼠标；④ agent 能看到整个屏幕，隐私暴露面最大；⑤ 不是所有 agent 都有这项能力 |
| **内置浏览器 / Playwright / 浏览器扩展** | 用 agent 自带的浏览器（Claude 的内置浏览器或 Chrome 扩展、Cursor 的浏览器、Playwright MCP 等），或者 `references/builtin-playwright.md` | ① 最容易获得；② 能直接读页面结构，比截图快、也更准 | ① 内置浏览器和 Playwright 通常没有你的登录态，要在里面重新扫码登录，有的会话结束后登录就丢了；② 自动化特征明显，更容易触发风控和验证码；③ 浏览器扩展虽然有登录态，但会和你抢标签页；④ 各 agent 的浏览器能力差别大，操作步骤需要按 procedure 逐步执行 |

## 怎么选
- 装了 Ego Lite：用 Ego Lite，体验和厦门这次一致。
- 没装 Ego Lite，agent 有内置浏览器或扩展：用它，先在里面把各平台登录一次。
- 只有 computer use：能做，但会慢，适合少量核实，不适合大批量调研。
- 以上都没有：调研阶段改由用户手动完成。agent 给出要搜的关键词和要看的信息，用户看完把链接和摘要贴回来，其余环节照常自动运行。

## 通用规则（docs/RULES.md · D 组）
- 只用你自己的账号。不替你输入密码；不点赞、评论、关注、发帖；不下单。
- 遇到登录墙、扫码或验证码，立刻停下交给你，等你说"继续"后，在同一个浏览器会话里恢复。
- 限速：每次打开页面之间留出间隔，每个平台每次会话的读取量设上限。
- 只在本地保存短摘录（不超过 15 字）和链接。

## 操作步骤
| 文件 | 用途 |
|---|---|
| `references/login_handoff.md` | 交给用户登录或验证，以及接回控制 |
| `references/xhs_search.md` | 小红书搜索 |
| `references/xhs_read_post.md` | 读帖子正文和评论区 |
| `references/diandian_ask.md` | 向点点提问（第一步就是开新对话） |
| `references/dianping_verify.md` | 在大众点评核实店铺 |
| `references/ctrip_hotel.md` | 在携程查酒店的格局和单家酒店 |
| `references/chatgpt_image.md` | 在 ChatGPT 网页上生成模型图 |
