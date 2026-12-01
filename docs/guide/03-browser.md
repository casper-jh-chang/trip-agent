# 03 · 配置浏览器（调研要用）

国内平台的内容大多要登录才能看全，这正是本项目的核心优势。三种方案任选，操作步骤（`skills/trip-browser/references/`）和输出格式都是同一套。

| 方案 | 主要优点 | 主要缺点 |
|---|---|---|
| **Ego Lite（推荐）** | 用你自己的真实登录态，各平台只登录一次；任务空间独立，不打扰你日常浏览；交接扫码和验证码最顺；按页面结构读文字，又快又省 token；任何能跑命令的 agent 都能用 | 要额外安装（macOS / Windows）；工具较新，资料少 |
| **Computer use** | 不用装东西，沿用日常浏览器里的登录态；什么应用都能操作 | 靠截图点坐标，又慢又贵、容易点错；运行时占用你的屏幕；隐私暴露面最大 |
| **内置浏览器 / Playwright / 浏览器扩展** | 最容易获得；能直接读页面结构 | 通常要重新扫码登录；自动化特征明显，更容易触发风控；扩展会和你抢标签页 |

### 5.1 Ego Lite（推荐）
1. 安装 Ego Lite，然后运行 `ego-browser skill` 查看当前版本的用法。
2. 在 Ego Lite 里把**小红书、大众点评、携程**各登录一次。要用 ChatGPT 生成插画的话，也登录一下 ChatGPT。
3. agent 会通过 `ego-browser` 命令行操作，加速脚本在 `skills/trip-browser/scripts/ego-lite/`。遇到验证码时它会把浏览器交给你，你处理完回复"继续"即可。

### 5.2 没有任何浏览器方案时
调研阶段会改成：agent 给出要搜的关键词和要看的信息，你看完把链接和摘要贴回来。其余环节照常自动运行。

完整说明见 [`skills/trip-browser/SKILL.md`](../../skills/trip-browser/SKILL.md)。

---
← [接入你的 agent](./02-connect-your-agent.md) · [目录](./README.md) · [第一次规划：完整走一遍](./04-first-trip.md) →
