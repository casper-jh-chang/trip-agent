# Ego Lite 适配（推荐）

- 安装：见 Ego Lite 官网。装好后运行 `ego-browser skill`，阅读当前版本的用法说明（接口会随版本变化，以它的输出为准）。
- 在 Ego Lite 里把小红书、大众点评、携程（以及要用的话 ChatGPT）各登录一次。
- 脚本从标准输入读取，运行方式：`ego-browser nodejs < script.mjs`，或者 `ego-browser nodejs -e '<code>'`。

## 约定
- 一个目标只用一个任务空间（task space）。第一次运行时打印出 `taskSpaceId`，后续脚本都复用这个编号。
- 遇到登录或验证：调用 `await task.handOff()`，然后结束这一轮。用户回复"继续"后，用 `takeOverTaskSpace(id)` 接回（见 `procedures/login_handoff.md`）。
- 每一轮工作结束时，在单独的一段脚本里调用 `task.finish({ keep: [] })`。
- 读取内容时优先用 `page.snapshot()` 和 `page.evaluate()` 读文字，少截图。

## 脚本
- `read_page.mjs`：打开一个网址，返回标题和正文文字的前 N 个字符，可以用来读小红书笔记、大众点评门店页、携程酒店页。这是最通用的模板。
- `xhs_search.mjs`：用小红书关键词搜索，返回笔记卡片列表（标题、链接、点赞数）。
- `diandian_ask.mjs`：先开点点新对话，再提问、读回答。

各平台的页面结构经常变，所以脚本以"读取页面文字 + 由模型判断"为主，没有写死 CSS 选择器。如果脚本失败，就按 `procedures/` 里的步骤手动操作。
