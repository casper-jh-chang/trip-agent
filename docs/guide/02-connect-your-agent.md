# 02 · 接入你的 agent

所有 agent 的统一入口都是根目录的 **`AGENTS.md`**。各 agent 怎么接入：

| Agent | 怎么接入 |
|---|---|
| **Claude Code** | 在仓库目录里打开即可（`CLAUDE.md` 会指向 `AGENTS.md`）。可选：`bin/install-skills claude` 把 skills 链接到 `~/.claude/skills/`（Windows 用 `bin\install-skills.cmd claude`）；把 `agents/*.md` 复制或链接到 `.claude/agents/`，就能用子 agent 并行调研 |
| **Codex** | 自动读取 `AGENTS.md`；支持 skills 的版本可以运行 `bin/install-skills codex` |
| **Cursor** | `.cursor/rules/trip-agent.mdc` 会自动生效；用带终端权限的 Agent 模式 |
| **Gemini CLI** | `GEMINI.md` 会指向 `AGENTS.md` |
| **DeepSeek / 其他 harness** | 把工作目录设为仓库根目录，第一句话告诉它"请先读 AGENTS.md，然后按流程执行"。不支持子 agent 也没关系，它会按 `agents/trip-orchestrator.md` 的状态机依次扮演每个角色 |

各 agent 的细节见 [`docs/harness/`](../harness/)。

---
← [安装](./01-install.md) · [目录](./README.md) · [配置浏览器（调研要用）](./03-browser.md) →
