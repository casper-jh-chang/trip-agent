# DeepSeek（以及其他接 DeepSeek 模型的 harness）

1. 安装并配置好 harness 和 DeepSeek 模型的 API。
2. 把工作目录设为仓库根目录，第一句话告诉它："请先读 AGENTS.md，然后按流程执行"。在 Windows 上再加一句："我在 Windows PowerShell 下，文档里的 `./bin/trip` 一律改用 `bin\trip.cmd`"（安装见 `docs/guide/01-install.md` 的 Windows 一节）。
3. DeepSeek harness 一般是单 agent 运行：它会按 `agents/trip-orchestrator.md` 的状态机，依次扮演 researcher、hotel-scout、builder，每个阶段开始前读对应的 `skills/<name>/SKILL.md`。
4. 调研需要带登录态的浏览器：harness 能跑命令的话，推荐 Ego Lite（`ego-browser`）；否则调研阶段改由用户提供链接和摘要（见 `skills/trip-browser/SKILL.md`）。
5. 跑完后用 `./bin/trip compare trips/<slug>` 按阶段和厦门样例对比，测试方法见 `docs/design/TESTING.md`。
