# 内置浏览器 / Playwright / 浏览器扩展 适配

## 内置浏览器或浏览器扩展（Claude 内置浏览器、Claude in Chrome、Cursor 浏览器、Playwright MCP 等）
- 第一次使用时，先在这个浏览器里把小红书、大众点评、携程各登录一次（扫码登录交给用户）。有些内置浏览器会话结束后登录态就没了，需要重新登录。
- 按 `skills/trip-browser/references/` 里的步骤操作；读取内容时优先用读页面文字的工具（read_page、get_page_text 等），少截图。
- 浏览器扩展操作的是用户正在用的浏览器：新开一个标签页做事，不要动用户已经打开的标签页。

## 独立运行的 Playwright（适合有开发能力的用户）
- `npm i -D playwright && npx playwright install chromium`
- 不带登录态的话，大多数国内平台只能看到有限的内容。可以用 `chromium.launchPersistentContext(<本地目录>, {headless:false})` 打开一个有界面的浏览器，让用户在里面登录一次，之后复用这个目录保存的登录态。
- 自动化特征明显的浏览器更容易触发风控：务必限速，一旦出现验证码就停下交给用户，绝不尝试绕过。

## 验收（trip qa）
网页验收不需要登录态，统一使用 Playwright：`tripkit/qa/run_qa.mjs`。
